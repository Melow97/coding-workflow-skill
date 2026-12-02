# Coding Workflow Skill

A reusable AI coding workflow for **investigating a bug, making a scoped patch and verifying the result**. An agent uses the repository's existing tools and tests, then hands back the observed outcomes.

| Step | Evidence |
| --- | --- |
| Investigate | Reproduction or observed failure, affected entry point, acceptance criteria |
| Change | Focused patch, targeted regression check where needed |
| Verify | Before/after results, exact commands, final diff review and known limitations |

[Read the skill](skills/coding-workflow/SKILL.md) · [Check runner](skills/coding-workflow/scripts/run_check.py) · [Tests](tests/test_runner.py)

## Try it on a repository

Give the agent the skill file and a bounded task. For example:

> Use Coding Workflow to investigate why the support triage API rejects a sample ticket. Reproduce the issue locally, make the smallest fix, and show me the before-and-after test results.

Use the whole skill folder with agents that load Agent Skills so the runner is available. The instructions use the `SKILL.md` format supported by Codex and Claude Code. The included OpenAI metadata configures the skill name and suggested prompt in Codex.

Run a local test and emit its observed result as JSON. No third-party Python packages are needed.

```sh
python skills/coding-workflow/scripts/run_check.py --label runner-tests -- python -m unittest discover -s tests -v
```

A successful run produces a record such as:

```json
{"label":"runner-tests","status":"passed","exit_code":0,"elapsed_ms":1240.5}
```

The runner writes command logs to stderr. A failing command keeps its exit status in the record. A timeout and a command that fails to start are reported separately. The runner executes an explicit command using the supplied working directory and timeout.

## How AI fits

The agent investigates, proposes and implements the change. The runner measures the test result outside the model. This makes the final handoff useful even when a test fails or the local environment is incomplete.

For a concrete example, the runner was used to verify the 13 tests in [Support Triage API](https://github.com/Melow97/support-triage-api). The tests in this repository validate the runner itself. They do not measure how often a model chooses the right code change.
