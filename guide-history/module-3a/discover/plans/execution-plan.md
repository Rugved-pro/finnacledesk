# Execution plan: Module 3a

## Files to add or change

### 1. `finnacle_mcp_server/server.py` (modify)

**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where tools are registered. The module's scope is to add one tool only.

**How:**
1. Create an empty Pydantic model `GetMyExpenseClaimsInput` to enforce zero inputs
2. Define the tool function `get_my_expense_claims` with the `@mcp.tool()` decorator
3. Write a comprehensive docstring explaining what the tool returns, each field's format, and that it takes no input
4. Extract the asker ID using `asker_id_from(ctx)`
5. If no asker, raise ValueError with "asker" in the message
6. Read and parse `data/expense_claims.csv`
7. Filter rows where `employee_id` matches the asker
8. Sort by `expense_date` descending
9. Convert each row to a dictionary with numeric amounts
10. Return as JSON string using `json.dumps()`
11. Log the call to stderr using `logger.info()`

## Tests to write

No new test files needed. The locked test file `tests/test_module3a.py` already has 7 tests that cover:
- Tool existence
- Privacy (employee sees only their claims)
- Sort order (newest first)
- Response schema (all 8 fields present)
- Input validation (no inputs allowed)
- Error handling (missing asker)
- Edge case (unknown employee gets empty list)

## What we will not do

- **No changes to `mcp_runtime.py`:** It already passes `asker_id` in the metadata correctly.
- **No changes to the locked test file:** `tests/test_module3a.py` is given and complete.
- **No changes to data files:** The CSV files are synthetic test data.
- **No validation of CSV data:** We'll assume the CSV is well-formed (per requirements Q2).
- **No new MCP tools:** This module adds only `get_my_expense_claims`.
- **No agent to call the tool:** Module 3b will build that; for now we test with `tools_check.py` and the unit tests.
- **No authentication system:** The desk already provides `asker_id`; we just read it.
- **No database:** We read directly from CSV for simplicity in this learning module.
