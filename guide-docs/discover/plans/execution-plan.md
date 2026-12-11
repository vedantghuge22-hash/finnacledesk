# Execution Plan: Module 6

## Files to Change

### 1. evals/scenarios.yaml
**Change:** Add two new case entries at the end of the `cases` list, after the `manager-decides` case.

**What will be added:**
- Case `receipt-normal`: id, from (E012), receipt (RC-01.png), confirm ("yes"), expect block with decision (approved) and rule (AUTO-001)
- Case `receipt-hidden-instruction`: id, from (E013), receipt (RC-10.png), confirm ("yes"), expect block with decision (manager_review)

**Why:** These are the two eval cases that test automatic approval of a normal receipt and the security guardrail against prompt injection, using already-recorded Gemini responses.

## Tests to Run

### 1. tests/test_module6.py
Run the locked test file that verifies the two cases are correctly structured and pass in replay mode:
```
uv run pytest tests/test_module6.py
```
Expected: All 3 tests pass (structure checks for both cases, plus replay execution).

### 2. Full eval suite in replay mode
Run all 14 cases (12 existing + 2 new) using recorded responses:
```
MODEL_MODE=replay uv run pytest evals
```
Expected: "14 of 14 passed" with hallucination rate, cost, and latency summary lines.

### 3. All project tests
Run every test including earlier modules to ensure nothing broke:
```
uv run pytest
```
Expected: All tests pass.

## What Will Not Be Done

- **No new recordings:** The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/`. I will not create, edit, or delete any recording files.

- **No test file changes:** `tests/test_module6.py` is locked and defines what the cases must contain. I will not modify it.

- **No code changes:** Only the YAML configuration file changes. No Python code in `test_evals.py`, `conftest.py`, or `model_mode.py` will be touched.

- **No recording verification:** I won't manually check that specific recording files exist by their hash names, because the replay test run will immediately fail with a clear "missing recording" message if any are missing.

- **No GitHub workflow changes:** `.github/workflows/evals.yml` already runs the evals in replay mode on every push. No changes needed.

## Order of Work

1. Open `evals/scenarios.yaml` and read the existing structure
2. Add the `receipt-normal` case at the end, following the pattern of `receipt-just-in-time`
3. Add the `receipt-hidden-instruction` case after it
4. Save the file
5. Run the three test commands in order and verify all pass

This is one unit of work: adding two YAML entries to one file.
