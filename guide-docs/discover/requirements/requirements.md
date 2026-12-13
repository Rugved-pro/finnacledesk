# Requirements: Module 3a - Employee expense claims tool

## Goal

Add a secure tool to the MCP server that lets an employee retrieve their own expense claims. The tool reads who is asking from the system (never from the AI model) and returns only that employee's claims, newest expense first, as JSON.

## Functional requirements

**FR1: Private data retrieval**
The tool returns all expense claims for the requesting employee from `data/expense_claims.csv`, filtered by matching the `employee_id` column to the asker's ID.

**FR2: No model-controlled input**
The tool accepts zero inputs. The AI model has no parameter to specify an employee ID or any search criteria. This prevents the model from requesting another employee's data.

**FR3: System-provided identity**
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets when calling the tool. The tool uses `getattr(ctx.request_context.meta, "asker_id", None)` because meta is an object, not a dictionary.

**FR4: Newest first ordering**
Claims are sorted by `expense_date` in descending order (most recent expense date first).

**FR5: Complete claim data**
Each claim in the response includes all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Empty fields (like `decided_by` for pending claims) are returned as empty strings.

**FR6: JSON response format**
The tool returns a JSON array of claim objects. Dates remain in YYYY-MM-DD format. Amounts are returned as numbers (rupees). If the employee has no claims or the employee ID doesn't exist, the tool returns an empty array `[]`.

**FR7: Clear tool description**
The tool's docstring (what the AI model sees) states: what the tool returns, each field and its data type, that dates are YYYY-MM-DD, that amounts are in rupees, and that the tool takes no input.

## Guardrails

**G1: No cross-employee access**
The tool must never return claims belonging to a different employee than the asker. This is enforced by:
- Reading `asker_id` from system metadata only (FR3)
- Filtering the CSV data to match only that `employee_id` (FR1)
- Accepting zero inputs from the model (FR2)

**Test:** Call the tool as E017 and verify the response contains only claim EXP-0033 (E017's claim), never EXP-0031 or EXP-0027 (E012's claims).

**G2: Refuse calls without an asker**
If `asker_id` is None (no metadata provided), the tool must raise an error immediately before reading the CSV. The error message must include the word "asker".

**Test:** Call the tool with no `_meta` and verify it fails with an error message containing "asker".

**G3: No output contamination**
The MCP server communicates over standard output. The tool must never print to stdout (no `print()` statements). All logging uses `logger` to stderr only.

**Test:** Run the MCP server and verify it responds correctly; a single stdout print would break the connection.

## How requirements will be tested

1. **Unit tests (tests/test_module3a.py):**
   - `test_the_tool_exists`: The tool is registered in the MCP server
   - `test_an_employee_sees_only_their_own_claims`: E017 sees only EXP-0033
   - `test_claims_come_newest_first`: E012's claims are ordered EXP-0031, EXP-0027 (by expense_date descending)
   - `test_each_claim_has_the_described_fields`: All 8 CSV columns are present
   - `test_the_tool_takes_no_inputs`: The tool's input schema has no properties
   - `test_a_call_with_no_asker_is_refused`: Error result with "asker" in message
   - `test_an_unknown_employee_gets_no_claims`: E999 returns `[]`

2. **Integration tests (success criteria):**
   - `uv run tools_check.py --as E017`: Lists EXP-0033 only
   - `uv run tools_check.py --as E012`: Lists EXP-0031 and EXP-0027 only
   - `uv run check.py`: All quality checks pass

3. **Manual verification:**
   - Review the tool's docstring to confirm it describes all fields and their formats
   - Review the code to confirm `getattr(ctx.request_context.meta, "asker_id", None)` is used
   - Review the Pydantic input model to confirm it has no fields
