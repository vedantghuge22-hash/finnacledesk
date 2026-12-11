# Requirements: Module 5 — Signed approval links with "first click wins"

## Goal
Implement four functions in `links.py` that secure manager approval links with HMAC-SHA256 signatures and enforce "first click wins" logic, so links cannot be forged and decisions cannot be changed once recorded.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates a signature for a given payload using HMAC-SHA256 with a secret key, returning 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies that the same payload with the same key produces a known signature, different payloads produce different signatures, and the output is exactly 64 lowercase hex characters.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** `test_a_good_link_works()` checks that the token has exactly four dot-separated parts starting with the claim ID and decision, and that `check_token()` accepts it.

### FR3: Validate token format and signature
`check_token(token, key, now)` returns `("ok", claim_id, decision)` for a valid unexpired token, `("invalid", "", "")` for a malformed or forged token, or `("expired", claim_id, decision)` for an expired token. Validation checks that:
- The token has four parts: `EXP-dddd.decision.expiry.signature`
- Claim ID matches pattern `EXP-` followed by exactly 4 digits
- Decision is `approve` or `reject`
- Expiry is 1 to 12 digits
- Signature is 64 lowercase hex characters
- The signature matches the HMAC-SHA256 of the first three parts
- The current time (`now`) is before the expiry timestamp

Signatures are compared using `hmac.compare_digest`, never `==`, so comparison time doesn't reveal how many characters matched.

**How tested:** `test_a_changed_letter_is_refused()` verifies that changing any character invalidates the token. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` check that wrong keys and malformed tokens are rejected. `test_an_expired_link_is_refused()` confirms expiry checks work.

### FR4: Record manager decisions atomically
`record_decision(conn, claim_id, new_status)` records a manager's decision only if the claim's status is still `manager_review`. It returns `True` if this click was first (the status was updated), or `False` if the claim was already decided (no change). The function uses one UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'` and checks the row count. It does not commit; the caller owns the transaction.

**How tested:** `test_the_first_click_records_the_decision()` checks that the first call sets the status to the new value and sets `decided_by` to `'manager'`. `test_a_second_click_changes_nothing()` verifies that a second call returns `False` and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` confirms claims with other statuses are never modified.

## Guardrails

### GR1: Links cannot be forged
The HMAC-SHA256 signature is created with a secret key that only the desk holds. Changing any character in the claim ID, decision, or expiry breaks the signature, and `check_token()` returns "invalid". This is enforced by computing the HMAC of the first three parts and comparing it with `hmac.compare_digest` to the signature in the token.

**How enforced:** The `sign()` function uses Python's `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`, and `check_token()` recomputes the signature and compares with `hmac.compare_digest(expected, actual)`.

### GR2: Only the first decision is recorded
Two concurrent clicks on different decisions cannot both succeed. The UPDATE statement's WHERE clause includes `status = 'manager_review'`, so only the first UPDATE that finds this status will change a row. The second UPDATE finds the status already changed and updates zero rows. This is enforced at the database level by the WHERE clause, not by application logic.

**How enforced:** `record_decision()` runs `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and returns whether `cursor.rowcount == 1`. No separate read happens first.

### GR3: The secret key never leaks
The key in `data/approval.key` is never printed, logged, or committed to version control. `approvals.py` loads it; `links.py` only receives it as a parameter.

**How enforced:** The functions in `links.py` accept `key` as a bytes parameter but never print or log it. `data/approval.key` is already in `.gitignore`. The done checks include a grep command that searches staged files for key patterns.

