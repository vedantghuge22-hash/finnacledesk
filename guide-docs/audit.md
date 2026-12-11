# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-11T12:49:19Z
**Student said:** 
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the project structure, existing code, and test files. Created guide-state.md and audit.md.
**Decision:** Starting Module 6 — adding two eval cases to scenarios.yaml.

## Requirements, 2026-12-11T12:56:27Z
**Student said:** "Approved and continue"
**Done:** Asked verification questions, received approval on all six recommendations, wrote requirements.md covering the two cases, their expected behavior, guardrails, and test approach.
**Decision:** Requirements approved; waiting for student approval to proceed to execution plan.

## Requirements verification, 2026-12-11T12:59:55Z
**Student said:** "Approved and continue"
**Done:** Verified requirements.md names both cases and states evals run in replay mode.
**Decision:** Requirements approved; proceeding to execution plan.

## Execution plan, 2026-12-11T13:01:38Z
**Student said:** "Approved and continue"
**Done:** Wrote execution-plan.md identifying the one file to change (scenarios.yaml), the two cases to add, the three test commands, and what will not be done (no recordings changed, no test file changed).
**Decision:** Execution plan approved; proceeding to code generation plan.

## Code generation plan, 2026-12-11T13:03:41Z
**Student said:** "Approved and continue"
**Done:** Wrote code-generation-plan.md with 8 steps listing the exact fields for both cases. Verified both cases' expectations match the prompt.
**Decision:** Code generation plan approved; proceeding to code and test run.

## Code and test run, 2026-12-11T14:30:05Z
**Student said:** (continuing after approval)
**Done:** Added both cases to scenarios.yaml. Ran tests: test_module6.py shows "3 passed in 1.46s", replay evals show "14 of 14 passed" with hallucination rate 0%, cost $0.0090, latency median 3.73s, and uv run pytest shows "62 passed in 24.32s". Wrote test-report.md.
**Decision:** All success criteria met; ready for Finish stage.
