# Execution Plan: Module 4 — Claim Decision Rules

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError()` line in `decide_claim()` with the implementation of the three rules:

- Parse the expense_date from string to `datetime.date`
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: compare amount against the meal limit for the employee's grade
- Check FIN-003: calculate age as `(today - expense_date).days` and compare against 30
- Check FIN-008: check if (normalized_vendor, expense_date) is in the duplicate set
- Return the decision dict with decision, decided_by, and checks list

**What stays the same:** The function signature, the docstring, and the import of `datetime.date` at the top.

## Tests to run

### 1. Module 4 tests
Run `uv run pytest tests/test_module4.py` to confirm all 11 tests pass:
- Meal limit boundaries (exactly at limit, one over, by grade)
- Unknown grade handling
- Age deadline (30 days passes, 31 fails)
- Duplicate detection with vendor normalization
- Rule priority
- All rules pass → approved
- Check details

### 2. All project tests
Run `uv run pytest` to confirm earlier modules' tests still pass.

### 3. End-to-end test with a receipt
Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to read the receipt, then `uv run ask.py "Yes, file it" --as E012` to file it. The response should say "Approved automatically (AUTO-001)".

We use RC-14, not RC-01, because RC-01 is kept for the student's own done checks. Filing it now would make their check fail with a duplicate.

### 4. Code quality
Run `uv run check.py` to confirm every line passes ruff and mypy.

## What we will not do

This module only implements the three rules in `decide_claim()`. We will not:

- Change the given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Change the locked test file `tests/test_module4.py`
- Add validation for malformed inputs (e.g., invalid date strings, missing dict keys) — the tests assume well-formed inputs
- Add logging or debug output — the function is pure and returns all information in its result dict
- Add extra rules beyond FIN-001, FIN-003, and FIN-008 — the desk's AUTO-001 guardrails are already in `claim_decision.py`
