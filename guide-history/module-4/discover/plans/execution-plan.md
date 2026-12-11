# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the body of `decide_claim()` with the three rules: FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate. The function signature, imports, and docstring stay as they are.

**Changes:**
- Build a set of (normalized_vendor, date) pairs from earlier_claims for duplicate detection
- Parse the expense_date string to a datetime.date object
- Check FIN-001: compare amount against the meal limit for the grade
- Check FIN-003: calculate (today - expense_date).days and compare to max_age_days
- Check FIN-008: look up (normalized_vendor, expense_date) in the duplicate set
- Build the checks list with rule_id, name, checked, and passed for each rule
- Determine decision and decided_by based on which checks passed
- Return the result dictionary

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module4.py` - all 11 tests for decide_claim
- `uv run pytest` - all tests including earlier modules (regression check)

### End-to-end test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` - read the receipt
- `uv run ask.py "Yes, file it" --as E012` - confirm and file, expect AUTO-001 approval

### Code quality
- `uv run check.py` - validate code quality, no secrets leaked

## What We Will Not Do

- **Not changing any given files**: `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`, `tests/test_module4.py` are all given and locked.
- **Not adding AI calls**: decide_claim stays pure, no model interaction.
- **Not adding database calls**: all data comes through arguments.
- **Not adding fuzzy matching**: vendor comparison uses simple uppercase and whitespace normalization, not similarity scoring.
- **Not adding new rules**: only FIN-001, FIN-003, and FIN-008 as specified.
- **Not adding logging**: the function returns its decision and checks; the caller handles any logging.
