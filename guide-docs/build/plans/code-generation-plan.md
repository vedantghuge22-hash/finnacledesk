# Module 4: Code Generation Plan

## Implementation Steps for decide_claim()

- [x] **Step 1:** Create a helper function to normalize vendor names (convert to uppercase and collapse whitespace to single spaces)

- [x] **Step 2:** Build a set of (normalized_vendor, expense_date) tuples from earlier_claims for O(1) duplicate lookup

- [x] **Step 3:** Parse the claim's expense_date string to a datetime.date object using date.fromisoformat()

- [x] **Step 4:** Normalize the claim's vendor name using the helper function

- [x] **Step 5:** Initialize an empty list to collect the three check results

- [x] **Step 6:** Implement FIN-001 meal limit check - look up the grade in rules["meal_limit"], compare amount to the limit, record the check with what was compared and pass/fail

- [x] **Step 7:** Implement FIN-003 deadline check - calculate (today - expense_date).days, compare to rules["max_age_days"], record the check

- [x] **Step 8:** Implement FIN-008 duplicate check - look up (normalized_vendor, expense_date) in the duplicate set, record the check

- [x] **Step 9:** Determine the decision and decided_by based on the check results following the priority: FIN-008 duplicate refuses, then FIN-003 deadline refuses, then any failed check goes to manager_review, only all passed goes to approved with AUTO-001

- [x] **Step 10:** Return the result dictionary with decision, decided_by, and checks

- [x] **Step 11:** Remove the NotImplementedError line

## Implementation Notes

**Vendor normalization:** Use `" ".join(vendor.split()).upper()` to collapse all whitespace (spaces, tabs, newlines) to single spaces and convert to uppercase.

**Date parsing:** Use `date.fromisoformat(expense_date)` which expects "YYYY-MM-DD" format and raises ValueError if invalid.

**Check format:** Each check is a dict with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: descriptive name like "Meal limit", "Deadline", "Duplicate"
- `checked`: a string describing the comparison (e.g., "₹2500 against limit ₹2500 for grade 3" or "30 days old, limit 30 days")
- `passed`: boolean True or False

**Decision priority:** 
1. If FIN-008 fails (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
2. Else if FIN-003 fails (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
3. Else if any check fails: return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
4. Else all pass: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
