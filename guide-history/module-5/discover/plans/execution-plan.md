# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Implement the four empty functions:

1. **`sign(payload: str, key: bytes) -> str`**
   - Import `hmac` and `hashlib` at the top of the file
   - Create HMAC-SHA256 signature of the payload using the key
   - Return as 64 lowercase hexadecimal characters

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Construct the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` to generate the signature
   - Return: `f"{payload}.{signature}"`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Validate token format: split on dots, check for exactly 4 parts
   - Validate each part: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits (1-12 chars), signature is 64 hex chars
   - If format invalid: return `("invalid", "", "")`
   - Recompute signature using `sign()` and compare with `hmac.compare_digest()`
   - If signature doesn't match: return `("invalid", "", "")`
   - Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`
   - Get the row count from the cursor
   - Return `True` if row count is 1, `False` if 0
   - Do not call `commit()` or any transaction control

## Tests to Run

1. **Module 5 tests**: `uv run pytest tests/test_module5.py`
   - Verifies all four functions meet their contracts
   - 10 test cases covering signature generation, token creation, validation, and race conditions

2. **All tests**: `uv run pytest`
   - Ensures earlier modules still work

3. **Integration test**: `uv run approvals.py list` and `uv run approvals.py decide`
   - Tests the full flow through the terminal commands

4. **Code quality**: `uv run check.py`
   - Runs linters and type checking

## What We Will Not Do

- Not changing any other files (approvals.py, approval_pages.py, test_module5.py are locked)
- Not adding logging or print statements in links.py
- Not handling or storing the secret key in links.py (approvals.py owns the key)
- Not adding input validation beyond what's specified in the docstrings (the tests define the contract)
- Not adding extra features like link revocation, usage tracking, or audit logs (those are outside the module scope)
