# Code Generation Plan: Module 4 — Claim Decision Rules

## Steps

### Step 1: Parse the expense date
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `date.fromisoformat()`
- [x] This lets us calculate age with date arithmetic instead of text comparison

### Step 2: Build the duplicate detection set
- [x] Create an empty set to hold (normalized_vendor, date) pairs
- [x] Loop through `earlier_claims` and for each claim:
  - [x] Normalize the vendor: `" ".join(vendor.upper().split())` to handle capitals and extra spaces
  - [x] Parse the expense_date to a date object
  - [x] Add `(normalized_vendor, date)` to the set
- [x] This gives O(1) lookup instead of O(n) for each duplicate check

### Step 3: Normalize the current claim's vendor
- [x] Normalize `claim["vendor"]` the same way: `" ".join(claim["vendor"].upper().split())`
- [x] We'll use this to check for duplicates

### Step 4: Check FIN-001 (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade is not in the dict (returns None), mark FIN-001 as failed with a "checked" message like "No meal limit found for grade ''"
- [x] Otherwise, compare `claim["amount"] <= limit`
- [x] Create the check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<amount> against the grade <grade> limit of <limit>", "passed": <bool>}`

### Step 5: Check FIN-003 (age deadline)
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Get max age from `rules["max_age_days"]`
- [x] Check `age_days <= max_age_days` (30 days passes, 31 fails)
- [x] Create the check dict: `{"rule_id": "FIN-003", "name": "Within deadline", "checked": "<age_days> days old, deadline is <max_age_days> days", "passed": <bool>}`

### Step 6: Check FIN-008 (duplicate)
- [x] Check if `(normalized_vendor, expense_date)` is in the duplicate set
- [x] A duplicate means `passed: False`
- [x] Create the check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "vendor '<vendor>' on <date> against <n> earlier claims", "passed": <bool>}`

### Step 7: Decide the outcome based on the three checks
- [x] If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- [x] Else if FIN-003 failed (past deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- [x] Else if FIN-001 failed (over limit or no known limit), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- [x] Else all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

### Step 8: Run the module 4 tests
- [x] Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass

### Step 9: Run all project tests
- [x] Run `uv run pytest` and confirm earlier modules' tests still pass

### Step 10: Run the end-to-end test
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Run `uv run ask.py "Yes, file it" --as E012`
- [x] Confirm the response says "Approved automatically (AUTO-001)"

### Step 11: Run code quality checks
- [x] Run `uv run check.py` and confirm every line passes
