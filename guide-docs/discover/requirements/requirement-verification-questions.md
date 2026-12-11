# Requirement Verification Questions: Module 5

## Question 1: Signature algorithm details
The module specifies HMAC-SHA256 for the signature. Should the signature output be:
- A) **64 lowercase hexadecimal characters (recommended)** — matches the test pattern and is standard for web tokens
- B) 64 uppercase hexadecimal characters
- C) Base64 encoded string
- D) Other (please describe)

**Why A is recommended:** The test file checks that all characters are in "0123456789abcdef", and lowercase hex is the standard format for HMAC signatures in tokens.

[Answer]: A,  64 lowercase hexadecimal characters - matches the test pattern and is standard for web tokens

---

## Question 2: Token validation strictness
When checking a token's format, the claim ID must match the pattern EXP-NNNN (letters EXP, hyphen, digits). Should `check_token()`:
- A) **Accept only uppercase EXP with 4 digits (recommended)** — matches the given examples and maintains consistency
- B) Accept any number of digits after EXP-
- C) Accept case-insensitive claim IDs (exp-0035, Exp-0035, etc.)
- D) Other (please describe)

**Why A is recommended:** All examples in the tests and given files use uppercase EXP with exactly 4 digits, and strict validation prevents ambiguity.

[Answer]: A, Accept only uppercase EXP with 4 digits - matches the given examples and maintains consistency

---

## Question 3: Timestamp validation range
The expiry timestamp in a token is seconds since 1970 (Unix epoch). The docstring says it should be "digits". Should we:
- A) **Accept 1 to 12 digits (recommended)** — matches the TOKEN_PATTERN regex in approvals.py and covers timestamps from 1970 to year 5138
- B) Accept exactly 10 digits (current timestamps are 10 digits, but will become 11 in 2286)
- C) Accept any positive integer
- D) Other (please describe)

**Why A is recommended:** The TOKEN_PATTERN in approvals.py explicitly uses `\d{1,12}`, so our validation should match that.

[Answer]:  A, Accept 1 to 12 digits  matches the TOKEN_PATTERN regex in approvals.py and covers timestamps from 1970 to year 5138

---

## Question 4: Empty or whitespace-only tokens
When `check_token()` receives an empty string or only whitespace:
- A) **Return ("invalid", "", "") immediately (recommended)** — fastest path for obviously invalid input
- B) Try to parse it and fail naturally
- C) Raise an exception
- D) Other (please describe)

**Why A is recommended:** Empty tokens can't be valid, and failing fast is clearer than attempting to parse them.

[Answer]:  A, Return ('invalid', '', '')

---

## Question 5: Database constraint on record_decision
The WHERE clause must include `status = 'manager_review'`. Should the UPDATE also check that the claim exists:
- A) **Just check status = 'manager_review' (recommended)** — the status value already implies the claim exists and is in the right state
- B) Add an explicit existence check in the WHERE clause
- C) Check that decided_by is empty
- D) Other (please describe)

**Why A is recommended:** If status is 'manager_review', the claim necessarily exists. Adding redundant checks makes the query more complex without adding safety.

[Answer]:  A, record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't.

---

## Question 6: Signature comparison timing safety
The module requires `hmac.compare_digest` for signature comparison. Should we:
- A) **Use hmac.compare_digest directly on hex strings (recommended)** — the standard library function handles string comparison safely
- B) Convert hex strings to bytes first, then compare
- C) Use hmac.compare_digest on the payload and separately check the hex signature
- D) Other (please describe)

**Why A is recommended:** `hmac.compare_digest` accepts strings and performs constant-time comparison, which is exactly what we need.

[Answer]: A, Use hmac.compare_digest directly on hex strings - the standard library function handles string comparison safely, Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never ==.

---

## Assumptions

1. **The secret key is always 32 bytes** — `approvals.py` creates it with `secrets.token_bytes(32)`, so we can assume it's the correct length.

2. **The decision value is always 'approve' or 'reject'** — the DECISIONS dict in approvals.py only maps these two values, so these are the only valid decisions.

3. **Token parsing can fail gracefully** — if a token has the wrong number of parts (not exactly 4 when split by '.'), we return "invalid" rather than raising an exception.

4. **The database connection is valid** — `record_decision()` receives an open connection from `approvals.py`, so we don't need to validate it.

5. **Timestamps are always in UTC** — `approvals.py` uses `datetime.now(timezone.utc)`, so all timestamp comparisons are in UTC.

6. **The claim_id in the database uses a TEXT column** — the schema uses TEXT, so we don't need to convert types.

