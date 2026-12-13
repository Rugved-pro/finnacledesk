# Requirements verification questions: Module 3a

## Questions

### 1. CSV column handling
The expense_claims.csv has columns including `decided_by` which can be empty (like for pending claims). Should all columns be returned in the JSON response, including empty ones?

**Options:**
A. Return all columns as-is, with empty strings for blank fields (recommended)
B. Return all columns, converting empty strings to `null`
C. Only return non-empty fields (varying response shape)
D. Other (please describe)

**Why I recommend A:** Consistent response shape makes the tool easier for the model to understand and use. Empty strings match the CSV format.

[Answer]:A

---

### 2. Date field format in CSV vs JSON
The CSV already has dates in YYYY-MM-DD format (like "2026-12-07"). Should the tool validate these dates or pass them through as-is?

**Options:**
A. Pass through as-is from CSV (recommended)
B. Parse and validate, raising an error if invalid
C. Parse and validate, logging warning but continuing if invalid
D. Other (please describe)

**Why I recommend A:** The data is synthetic and controlled. Validation adds complexity for no real benefit in this learning environment.

[Answer]:A

---

### 3. Amount field representation
Amounts in the CSV are integers (like 650, 4200). Should they be returned as numbers or strings in the JSON?

**Options:**
A. Return as numbers (recommended)
B. Return as strings with currency formatting (like "₹4,200")
C. Return as strings without formatting (like "4200")
D. Other (please describe)

**Why I recommend A:** The tool description says "amounts in rupees" - returning numeric values lets the model or UI decide formatting.

[Answer]:A

---

### 4. Sorting "newest first"
The task says "newest first". Should this be based on `expense_date` (when the expense occurred) or `submitted_on` (when the claim was filed)?

**Options:**
A. Sort by `expense_date` descending (recommended)
B. Sort by `submitted_on` descending
C. Sort by `claim_id` descending (assuming sequential IDs)
D. Other (please describe)

**Why I recommend A:** "Newest" typically refers to when the expense happened. The test checks claim order but doesn't specify the field, so I'll verify after your answer.

[Answer]:A

---

### 5. Error handling for missing asker
When `asker_id` is None, what should the error message say?

**Options:**
A. "No asker_id provided in request metadata" (recommended)
B. "Authentication required"
C. "Cannot determine who is asking"
D. Other (please describe)

**Why I recommend A:** It's specific and helps with debugging. The test just checks that "asker" appears in the error message.

[Answer]:A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **File location:** The CSV files are at `data/expense_claims.csv` and `data/employees.csv` relative to the project root.

2. **CSV format:** The CSV is well-formed, has headers, and uses standard comma delimiters.

3. **Employee matching:** Claims are matched to the asker by exact string match on `employee_id` column.

4. **Empty result:** If the asker has no claims (or doesn't exist as an employee), return an empty JSON array `[]`.

5. **Tool implementation pattern:** Follow the same pattern as `search_handbook`: use `@mcp.tool()` decorator, Pydantic model for input validation (empty in this case), extract asker with `asker_id_from(ctx)`, and return JSON string.

6. **Logging:** Use `logger.info()` to stderr for who called the tool, like `search_handbook` does.

Are these assumptions correct?
