# Reuse the CI merge check

Keep the repository's own test commands and runner choices. Add a `ci-ok` job
that depends on exactly the jobs that must pass, and pass their results to
`m2moiz/gh-actions-base/.github/actions/ci-ok@<full-commit-SHA>` as
`needs-json: ${{ toJSON(needs) }}`. Use `if: ${{ always() }}` on the job so
a failed, cancelled, or skipped dependency cannot turn into a skipped gate.
Don't put advisory jobs in its dependency list. This action reads job outcomes;
the test job must separately prove that tests actually ran.

Run the new check on a passing and a failing PR before changing required
checks. Adding the action does not change any branch rules. Do not remove
existing required checks until you have verified that their replacements
enforce the same policy.
