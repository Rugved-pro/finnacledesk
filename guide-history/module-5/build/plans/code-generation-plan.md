# Code Generation Plan: Module 5

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` (for validating claim_id pattern)

## Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Convert payload string to bytes using UTF-8 encoding
- [x] Create HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest as a lowercase string using `.hexdigest()`

## Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement `check_token()` function - Format validation
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token on dots: `parts = token.split(".")`
- [x] Check if exactly 4 parts: if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits
- [x] Validate signature is exactly 64 hexadecimal characters (all in `0-9a-f`)
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement `check_token()` function - Signature validation
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement `check_token()` function - Expiry validation
- [x] Convert expiry_str to integer: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 7: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor result from execute
- [x] Check the row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do NOT call `commit()` anywhere in this function

## Step 8: Run module 5 tests
- [x] Execute `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass

## Step 9: Run all tests
- [x] Execute `uv run pytest`
- [x] Verify all tests from earlier modules still pass

## Step 10: Run integration tests
- [x] Execute `uv run approvals.py list`
- [x] Verify a waiting claim is shown with Approve and Reject links
- [x] Copy one of the links (Approve link)
- [x] Execute `uv run approvals.py decide "<link>"`
- [x] Verify output is "Decision recorded: approved"
- [x] Execute the same command again
- [x] Verify output is "Decision already recorded"

## Step 11: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
