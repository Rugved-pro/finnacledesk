# Code generation plan: Module 3a

## Steps

### In `finnacle_mcp_server/server.py`

- [x] **Step 1:** Add import for `csv` module at the top (after existing imports)

- [x] **Step 2:** Create `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body with just `pass`)

- [x] **Step 3:** Write the tool function signature: `def get_my_expense_claims(ctx: Context) -> str:` with `@mcp.tool()` decorator

- [x] **Step 4:** Write comprehensive docstring for the tool that describes:
  - What it does (returns the requesting employee's expense claims)
  - That it takes no input
  - What it returns (JSON array of claim objects)
  - Each field in a claim object: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD string), vendor (string), category (string), amount (number in rupees), status (string), decided_by (string, may be empty), submitted_on (YYYY-MM-DD string)

- [x] **Step 5:** Extract asker using `asker = asker_id_from(ctx)` and log with `logger.info()`

- [x] **Step 6:** Check if asker is None and raise `ValueError("No asker_id provided in request metadata")` if so

- [x] **Step 7:** Read `data/expense_claims.csv` using Python's `csv.DictReader`, building a list of all claims as dictionaries

- [x] **Step 8:** Filter the claims list to only those where `claim["employee_id"] == asker`

- [x] **Step 9:** Sort the filtered claims by `expense_date` in descending order (newest first)

- [x] **Step 10:** Convert the `amount` field from string to integer for each claim

- [x] **Step 11:** Return the claims list as a JSON string using `json.dumps(claims, ensure_ascii=False)`

## Verification after implementation

- [x] Run `uv run pytest tests/test_module3a.py` - all tests must pass
- [x] Run `uv run tools_check.py --as E017` - must show only EXP-0033
- [x] Run `uv run tools_check.py --as E012` - must show EXP-0031 and EXP-0027
- [x] Run `uv run check.py` - all checks must pass
