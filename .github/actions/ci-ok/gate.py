"""Reject incomplete or unsuccessful CI results."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def fail(message):
    print(message)
    return 1


def check_jobs(payload):
    try:
        jobs = json.loads(payload)
    except ValueError:
        return fail("Invalid job results JSON.")
    if not isinstance(jobs, dict) or not jobs:
        return fail("No job results were supplied.")

    failed = []
    for name, job in sorted(jobs.items()):
        status = job.get("result") if isinstance(job, dict) else None
        if status != "success":
            label = json.dumps(status) if status is not None else "missing result"
            failed.append(f"{json.dumps(name)}: {label}")

    if failed:
        return fail("Required jobs did not pass: " + ", ".join(failed))
    print(f"All {len(jobs)} required jobs passed.")
    return 0


def check_junit(filename):
    try:
        root = ElementTree.parse(filename).getroot()
    except (OSError, ElementTree.ParseError):
        return fail("Cannot read JUnit report.")
    if root.tag not in {"testsuite", "testsuites"}:
        return fail("Invalid JUnit root.")
    cases = list(root.iter("testcase"))
    if not cases:
        return fail("No test cases in the JUnit report.")
    counts = {
        tag: sum(case.find(tag) is not None for case in cases)
        for tag in ("failure", "error", "skipped")
    }
    if any(counts.values()):
        return fail(
            f"JUnit: {counts['failure']} failed, {counts['error']} errors, "
            f"{counts['skipped']} skipped."
        )
    print(f"JUnit: {len(cases)} tests passed.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("jobs", "junit"))
    parser.add_argument("input")
    args = parser.parse_args()
    if args.kind == "jobs":
        return check_jobs(args.input)
    return check_junit(Path(args.input))


if __name__ == "__main__":
    raise SystemExit(main())
