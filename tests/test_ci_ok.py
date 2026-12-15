"""Exercise the same CLI that the merge check runs in GitHub Actions."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

GATE = Path(__file__).resolve().parents[1] / ".github/actions/ci-ok/gate.py"


def run_gate(kind, argument):
    return subprocess.run(
        [sys.executable, str(GATE), kind, str(argument)],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    ("payload", "passes", "message"),
    [
        ({"lint": {"result": "success"}, "test": {"result": "success"}}, True, "2"),
        ({"test": {"result": "failure"}}, False, "failure"),
        ({"test": {"result": "cancelled"}}, False, "cancelled"),
        ({"test": {"result": "skipped"}}, False, "skipped"),
        ({"test": {}}, False, "missing"),
        ({}, False, "No job results"),
        ([], False, "No job results"),
        ("not JSON", False, "Invalid job results"),
    ],
)
def test_required_job_results(payload, passes, message):
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    result = run_gate("jobs", raw)
    assert (result.returncode == 0) is passes
    assert message in result.stdout


@pytest.mark.parametrize(
    ("report", "passes", "message"),
    [
        ("<testsuite><testcase name='works'/></testsuite>", True, "1"),
        ("<testsuites><testsuite><testcase name='works'/></testsuite></testsuites>", True, "1"),
        ("<testsuite/>", False, "No test cases"),
        ("<testsuite><testcase><skipped/></testcase></testsuite>", False, "skipped"),
        ("<testsuite><testcase><failure/></testcase></testsuite>", False, "failed"),
        ("<testsuite><testcase><error/></testcase></testsuite>", False, "error"),
        ("<other><testcase/></other>", False, "Invalid JUnit root"),
        ("<testsuite>", False, "Cannot read JUnit"),
        (None, False, "Cannot read JUnit"),
    ],
)
def test_required_test_evidence(tmp_path, report, passes, message):
    path = tmp_path / "junit.xml"
    if report is not None:
        path.write_text(report)
    result = run_gate("junit", path)
    assert (result.returncode == 0) is passes
    assert message in result.stdout
