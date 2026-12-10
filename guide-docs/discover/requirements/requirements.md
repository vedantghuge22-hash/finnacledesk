# Module 4: Requirements for decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review by applying three finance rules in plain Python code that cannot be fooled by malicious text on a receipt.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The function checks if the claim amount is within the meal limit for the employee's grade. Each grade (1, 2, 3) has a specific limit from the rules dictionary. A claim exactly at the limit passes. One rupee over goes to manager review. If the grade has no limit in the dictionary, the check fails and the claim goes to manager review, never to approval.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Deadline check (FIN-003)
The function calculates how many days ago the expense occurred by subtracting the expense date from today. If the age is at most max_age_days (30), it passes. If 31 days or more, the claim is refused with decided_by "FIN-003". Dates are compared as datetime.date objects, never as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate check (FIN-008)
The function builds a set of (normalized_vendor, date) pairs from earlier_claims once at the start. Vendor names are normalized by converting to uppercase and collapsing all whitespace to single spaces. If the current claim's normalized vendor and expense date match any pair in the set, it's a duplicate and is refused with decided_by "FIN-008". The duplicate check wins over the deadline check when both fail.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: Decision logic
The function runs all three checks and collects their results. If the claim is a duplicate (FIN-008 fails), return "refused" with decided_by "FIN-008". Otherwise, if the deadline check fails (FIN-003), return "refused" with decided_by "FIN-003". If the meal limit check fails or any check is unclear, return "manager_review" with decided_by "". Only if all three checks pass, return "approved" with decided_by "AUTO-001".

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Check recording
Each check in the returned checks list includes: rule_id (e.g., "FIN-001"), name (e.g., "Meal limit"), checked (a string describing what was compared, such as "₹2600 against limit ₹2500 for grade 3"), and passed (True or False).

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: Pure function - no side effects**
The function must not call an AI model, read files, query a database, or access the system clock. Everything it needs arrives as arguments. This makes it impossible for malicious receipt text to influence the decision and makes the function easy to test.

**Enforced by:** Function signature requires all inputs as parameters. Tests run with no key, no files, no database.

**G2: Conservative approval**
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over the limit, grade with no known limit, any unexpected condition. Only claims passing all three rules with certainty are approved.

**Enforced by:** Decision logic checks all three rules and approves only when all pass. Unknown grades fail the meal limit check.

**G3: Deterministic duplicate detection**
Duplicate checking uses exact matching after normalization (uppercase, collapsed whitespace), not fuzzy matching or AI judgment. The same vendor and date always produces the same result.

**Enforced by:** Set-based lookup with string normalization in code. No probabilistic or model-based comparison.

## Testing

- Unit tests in `tests/test_module4.py` cover all three rules, edge cases (exactly at limit, 30 vs 31 days), unknown grades, duplicates vs non-duplicates, and check recording.
- End-to-end test: file receipt RC-14.png as E012, confirm it, verify AUTO-001 approval.
- All earlier module tests continue to pass (no regression).
- `uv run check.py` validates code quality and no leaked secrets.
