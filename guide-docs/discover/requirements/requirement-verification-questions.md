# Module 4: Requirement Verification Questions

Please answer each question below. Mark your choice (A, B, C, D, or Other) and fill in the [Answer]: line.

---

## Question 1: Duplicate vendor matching strategy

When comparing vendor names for duplicates, how should we normalize them?

A. Convert to uppercase and collapse all whitespace to single spaces (recommended)
B. Convert to lowercase and remove all whitespace entirely
C. Keep original case but trim leading/trailing spaces only
D. Use fuzzy string matching (e.g., Levenshtein distance)

**Recommendation:** A - Converting to uppercase and collapsing whitespace is simple, predictable, and matches the test case ("Cafe  Aroma" vs "CAFE AROMA"). Option D adds complexity we don't need.

[Answer]: A, Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

---

## Question 2: What happens when expense_date format is invalid?

If a claim's expense_date can't be parsed as a date, what should decide_claim() do?

A. Let the exception bubble up (recommended)
B. Return manager_review with a specific error
C. Assume it's invalid and refuse the claim
D. Treat it as today's date

**Recommendation:** A - The docstring says expense_date is "YYYY-MM-DD", so an invalid format is a programming error in the caller, not a business rule failure. Let it fail fast.

[Answer]: A,  Let the exception bubble up

---

## Question 3: Order of rule checking

The docstring says "in this order" for the three rules. Should we:

A. Check all three rules and return results for all checks (recommended)
B. Stop checking after the first failure
C. Only check rules until we can make a decision
D. Check them in parallel

**Recommendation:** A - The return value includes all checks with their pass/fail status. The tests expect to see all three checks even when one fails. This also gives the employee complete feedback.

[Answer]: A, Check all three rules and return results for all checks, Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008.

---

## Question 4: When a grade has no meal limit

If the employee's grade is not in the meal_limit dictionary (e.g., grade is "4" or ""), what should FIN-001's result be?

A. Mark FIN-001 as failed and send to manager_review (recommended)
B. Mark FIN-001as passed (skip the check)
C. Refuse the claim with FIN-001
D. Use the highest available limit

**Recommendation:** A - The docstring says "anything not clearly fine goes to a person, never to approval" and explicitly mentions "no limit known for the grade" as an example. The check should fail and trigger manager_review.

[Answer]: A, A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card. Neither is ever approved. A claim exactly at the limit passes, and one rupee over goes to the manager.

---

## Question 5: Date comparison for the 30-day deadline

The deadline check says "30 days passes, 31 fails". Should we:

A. Calculate (today - expense_date).days and compare to max_age_days (recommended)
B. Use calendar month boundaries
C. Use business days only
D. Add 30 days to expense_date and compare to today

**Recommendation:** A - The rule is "max_age_days" with value 30 in the CSV. A simple day difference (today - expense_date).days is clear and matches the test: expense on 2026-11-09 with today 2026-12-09 is exactly 30 days and passes.

[Answer]: A, oday (the course date) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003.

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **All inputs are valid types**: claim is a dict with the keys the docstring specifies, rules is a dict with the structure shown, earlier_claims is a list of dicts, and today is a datetime.date.

2. **Earlier claims are already filed**: The earlier_claims list contains only claims that have been successfully stored, so we don't need to filter them.

3. **Vendor and date fields exist in earlier_claims**: Each dict in earlier_claims has "vendor" and "expense_date" keys.

4. **expense_date values are strings in YYYY-MM-DD format**: We'll parse them with datetime.date.fromisoformat() which raises ValueError if the format is wrong.

5. **The three checks always appear in the result**: Even if a claim is refused by FIN-008, we still run and report FIN-001 and FIN-003 so the employee sees the full picture.

Please confirm these assumptions are correct, or let me know what needs to change.
