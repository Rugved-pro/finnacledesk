# Requirement Verification Questions: Module 5

## Assumptions

Based on the existing code, tests, and docstrings, I'm making these assumptions:

1. The token format is fixed as `claim_id.decision.expiry.signature` (four parts separated by dots)
2. The signature is computed over exactly the first three parts joined with dots
3. Claim IDs follow the pattern `EXP-\d+` (e.g., EXP-0035)
4. Valid decisions are only "approve" or "reject"
5. The expiry is a Unix timestamp (seconds since 1970, UTC) as a string of 1-12 digits
6. The signature must be exactly 64 lowercase hexadecimal characters
7. `record_decision()` updates only claims with `status = 'manager_review'` and sets `decided_by = 'manager'`
8. The new status values are "approved" or "rejected" (passed in as `new_status` parameter)

## Questions

### Question 1: Error handling in `sign()`
If the payload or key is malformed (e.g., key is not bytes), should `sign()`:

A. Raise an exception and let the caller handle it
B. Return an empty string
C. Return a fixed error signature
D. The docstring guarantees valid inputs, so no error handling is needed ✓ **RECOMMENDED**

**Reason:** The tests and docstring suggest this is an internal function called only by `make_token()` with controlled inputs.

[Answer]:D

### Question 2: Validation order in `check_token()`
When validating a token, which check should fail first if multiple things are wrong?

A. Format validation (count dots, check patterns) before signature ✓ **RECOMMENDED**
B. Signature validation before format checks
C. Expiry check before everything else
D. Other (please describe)

**Reason:** Checking format first avoids timing attacks on malformed tokens and matches the test expectations.

[Answer]:A

### Question 3: What if claim_id doesn't match the pattern?
If a token has a claim_id that doesn't match `EXP-\d+`, should `check_token()`:

A. Return "invalid" ✓ **RECOMMENDED**
B. Return "ok" if the signature is valid (let the database handle it)
C. Check the database to see if the claim exists
D. Other (please describe)

**Reason:** The tests show that `check_token()` validates the token structure, and the docstring specifies "claim IDs look like EXP-0035".

[Answer]:A

### Question 4: Exact timing for expiry check
A token with `expires_at = 1800000000` and `now = 1800000000` (exact match) should be:

A. "expired" ✓ **RECOMMENDED**
B. "ok"
C. Either is acceptable
D. Other (please describe)

**Reason:** The test `test_an_expired_link_is_refused` checks both `NOW - 1` and `NOW` and expects both to be expired. The docstring says "now is at or after the expiry".

[Answer]:A

### Question 5: Transaction handling in `record_decision()`
The function doesn't commit, but should it:

A. Do nothing with transactions, just execute the UPDATE ✓ **RECOMMENDED**
B. Start a new savepoint
C. Set isolation level
D. Other (please describe)

**Reason:** The docstring says "approvals.py runs it inside its own transaction" and shows `approvals.py` manages BEGIN/COMMIT/ROLLBACK itself.

[Answer]:A

### Question 6: Return value when claim doesn't exist
If `record_decision()` is called with a claim_id that doesn't exist in the database, should it:

A. Return False (row count is 0) ✓ **RECOMMENDED**
B. Raise an exception
C. Return True anyway
D. Other (please describe)

**Reason:** The guarded UPDATE will simply match zero rows, returning False naturally. The test `test_a_claim_that_is_not_waiting_is_never_changed` confirms this behavior.

[Answer]:A
