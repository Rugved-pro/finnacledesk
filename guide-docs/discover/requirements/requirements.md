# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that enable the manager to approve or reject claims through secure, signed links. Each link can only be used once, cannot be forged or modified, and expires after 48 hours.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign()` function creates a cryptographic signature of a payload string using a secret key.
- Input: payload (string), key (bytes)
- Output: 64-character lowercase hexadecimal string
- Uses HMAC-SHA256 algorithm from Python's `hmac` and `hashlib` modules

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches the expected HMAC output and that different payloads or keys produce different signatures.

### FR2: Token Creation
The `make_token()` function assembles a signed token with four parts: `claim_id.decision.expiry.signature`.
- Input: claim_id (string like "EXP-0035"), decision ("approve" or "reject"), expires_at (integer Unix timestamp), key (bytes)
- Output: complete token string with signature covering the first three parts
- The signature is computed by calling `sign()` on "claim_id.decision.expires_at"

**Test:** `test_a_good_link_works` confirms the token has the correct format and can be validated.

### FR3: Token Validation
The `check_token()` function validates a token's structure, signature, and expiry.
- Input: token (string), key (bytes), now (integer Unix timestamp)
- Output: tuple of (outcome, claim_id, decision)
- Outcome is "ok", "invalid", or "expired"
- Returns ("invalid", "", "") if the token has wrong format, bad signature, or invalid claim ID pattern
- Returns ("expired", claim_id, decision) if now >= expires_at
- Returns ("ok", claim_id, decision) only when all checks pass
- Signatures are compared using `hmac.compare_digest()` to prevent timing attacks

**Tests:** 
- `test_a_changed_letter_is_refused` verifies any modification invalidates the token
- `test_a_link_signed_with_another_key_is_refused` ensures key validation
- `test_a_badly_formed_token_is_refused` checks format validation
- `test_an_expired_link_is_refused` confirms expiry enforcement (at or after expiry time)

### FR4: First Click Wins
The `record_decision()` function records the manager's decision only if the claim is still waiting.
- Input: database connection, claim_id (string), new_status ("approved" or "rejected")
- Output: boolean (True if this was the first decision, False if already decided)
- Executes one UPDATE: `SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- The WHERE clause ensures only waiting claims are updated
- Returns True if row count is 1 (decision recorded), False if row count is 0 (already decided or claim doesn't exist)
- Does NOT commit; the caller manages the transaction

**Tests:**
- `test_the_first_click_records_the_decision` confirms the first click sets the status and decided_by fields
- `test_a_second_click_changes_nothing` verifies a second click returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed` ensures claims with other statuses are never modified

## Guardrails

### G1: Unforgeability
No one can create a valid token without the secret key.
- **Enforcement:** HMAC-SHA256 is a cryptographic algorithm that requires the secret key. Changing any character in the token (claim ID, decision, expiry) breaks the signature, and `check_token()` rejects it.
- **Test:** `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` confirm this.

### G2: Timing Attack Resistance
Validating a forged signature must not reveal how many characters were correct.
- **Enforcement:** Use `hmac.compare_digest()` instead of `==` for signature comparison. This function takes constant time regardless of where the difference occurs.
- **Code review:** The implementation will be checked to ensure `==` is never used for signature comparison.

### G3: Race Condition Safety
If two people (or the same person twice) click the same decision link at the exact same moment, only one decision is recorded.
- **Enforcement:** The WHERE clause `status = 'manager_review'` ensures the UPDATE only matches rows still waiting. The first UPDATE changes the status, so the second finds zero rows and does nothing. No separate read-then-write means no race condition.
- **Test:** `test_a_second_click_changes_nothing` verifies this behavior.

### G4: Transaction Isolation
The `record_decision()` function does not interfere with the caller's transaction management.
- **Enforcement:** No BEGIN, COMMIT, or ROLLBACK calls in `record_decision()`. The function only executes the UPDATE and returns.
- **Code review:** The implementation will be checked to ensure no transaction control statements.

### G5: Secret Key Protection
The secret key never appears in logs, commits, or console output.
- **Enforcement:** The key is loaded by `approvals.py` only, never by `links.py`. The functions in `links.py` receive the key as a parameter and use it only for cryptographic operations, never printing or logging it. The file `data/approval.key` is already in `.gitignore`.
- **Test:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` confirms no keys are staged, and `git check-ignore data/approval.key` confirms the key file is ignored.

## Success Criteria

The module is complete when:
1. All tests in `tests/test_module5.py` pass
2. All existing tests still pass
3. `uv run approvals.py list` shows waiting claims with Approve and Reject links
4. `uv run approvals.py decide "<link>"` records the decision on the first run and reports "already recorded" on the second
5. `uv run check.py` passes all checks
