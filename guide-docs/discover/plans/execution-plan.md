# Execution Plan: Module 5

## Files to change

**Only one file will change:**
- `links.py` — fill in the four functions: `sign()`, `make_token()`, `check_token()`, and `record_decision()`

## Implementation order

### 1. `sign(payload, key)` 
Create the HMAC-SHA256 signature using Python's `hmac` and `hashlib` modules. Return 64 lowercase hexadecimal characters.

### 2. `make_token(claim_id, decision, expires_at, key)`
Assemble the token by joining the first three parts with dots, then append the signature from `sign()`.

### 3. `check_token(token, key, now)`
Validate the token in this order:
- Check it's not empty or whitespace
- Split by dots and verify exactly 4 parts
- Validate each part's format (claim ID pattern, decision value, expiry digits, signature hex)
- Recompute the signature and compare with `hmac.compare_digest`
- Check expiry against `now`
- Return the appropriate tuple based on validation results

### 4. `record_decision(conn, claim_id, new_status)`
Execute one UPDATE statement with `WHERE claim_id = ? AND status = 'manager_review'`. Check the row count to determine if this was the first click. Don't commit.

## Tests to run

1. `uv run pytest tests/test_module5.py` — the locked tests for this module
2. `uv run pytest` — all tests including earlier modules
3. `uv run approvals.py list` — verify a waiting claim shows with links
4. `uv run approvals.py decide "<approve link>"` — test the full workflow twice
5. `uv run check.py` — verify code quality

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- No new files except optional extra test files
- No logging or printing of the secret key
- No changes to database schema or `.gitignore` (already configured)
