# Code Generation Plan: Module 5

## Implementation steps

### Step 1: Import required modules at the top of links.py
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`
- [x] Import `re` for pattern matching claim IDs

### Step 2: Implement sign(payload, key)
- [x] Create HMAC object with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest (64 lowercase hex characters)
- [x] Verify with test: `test_the_signature_is_hmac_sha256_in_hex()`

### Step 3: Implement make_token(claim_id, decision, expires_at, key)
- [x] Join first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` on that payload with the key
- [x] Return the full token: `f"{payload}.{signature}"`
- [x] Verify with test: `test_a_good_link_works()`

### Step 4: Implement check_token(token, key, now) - validation logic
- [x] Handle empty/whitespace tokens: return `("invalid", "", "")`
- [x] Split token by dots, check for exactly 4 parts
- [x] Extract claim_id, decision, expires_at_str, signature from parts
- [x] Validate claim_id matches pattern `^EXP-\d{4}$` using regex
- [x] Validate decision is either `"approve"` or `"reject"`
- [x] Validate expires_at_str matches `^\d{1,12}$` and convert to int
- [x] Validate signature is exactly 64 lowercase hex characters (matches `^[0-9a-f]{64}$`)
- [x] If any validation fails, return `("invalid", "", "")`

### Step 5: Implement check_token(token, key, now) - signature verification
- [x] Recompute expected signature: call `sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare with `hmac.compare_digest(expected_signature, signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

### Step 6: Implement check_token(token, key, now) - expiry check
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Verify with tests: `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, `test_an_expired_link_is_refused()`

### Step 7: Implement record_decision(conn, claim_id, new_status)
- [x] Execute UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Get cursor from execute and check `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` otherwise
- [x] Do NOT call `conn.commit()` — caller owns the transaction
- [x] Verify with tests: `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, `test_a_claim_that_is_not_waiting_is_never_changed()`

### Step 8: Run all tests
- [x] Run `uv run pytest tests/test_module5.py` — verify all module 5 tests pass
- [x] Run `uv run pytest` — verify all tests including earlier modules pass
- [x] Run `uv run check.py` — verify code quality checks pass

### Step 9: Integration testing
- [x] Run `uv run approvals.py list` — verify waiting claim shows with links
- [x] Run `uv run approvals.py decide "<approve link>"` — verify "Decision recorded: approved"
- [x] Run the same decide command again — verify "Decision already recorded"

