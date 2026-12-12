# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What changes:** Fill the `split_into_rules(text)` function (currently raises NotImplementedError)

**Why:** This function parses the cleaned handbook text and extracts each rule as a separate passage. It uses the given `RULE_ID_PATTERN` regex to find headings like `### FIN-001 Meals`, then captures the text between that heading and the next one.

**What it does:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- For each match, extract: rule_id (group 1), title (group 2)
- Extract text from the end of the heading line to the start of the next heading (or end of file)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

### 2. `handbook_search.py` - Implement `search()`
**What changes:** Fill the `search(question)` function (currently raises NotImplementedError)

**Why:** This function performs semantic search over the handbook. It converts the question to a vector, queries Chroma for the closest passages, and calculates similarity scores.

**What it does:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract the results (ids, distances, metadatas)
- For each result, build a dict with: rule_id, title, text, source (from metadata), and score = max(0.0, min(1.0, 1 - distance))
- Return the list of passage dicts (already sorted best-first by Chroma)

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What changes:** Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError)

**Why:** This function filters out hallucinated rule IDs. Gemini might mention FIN-099 in its reply, but if the search never found that rule, we don't show it as a source.

**What it does:**
- Build a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Keep only IDs that are in found_ids, preserving first-mention order
- Return a deduplicated list

## Tests to Run

### During development:
- `uv run pytest tests/test_module2.py -v` - Run all unit tests (fake embedder, no API key needed)
- `RUN_LIVE=1 uv run pytest tests/test_module2.py::test_live_the_meal_question_finds_fin_001 -v` - Run the live test (requires API key and real index)

### After implementation:
- `uv run build_index.py` - Build the full index (should output "Rules indexed: 12")
- `uv run ask.py "What is my meal limit?" --as E012` - Test real citation (should cite FIN-001)
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Test hallucination filtering (should show no citation for FIN-099)
- `uv run check.py` - Run all system checks

## What We Will Not Do

- **Not changing given code:** The download, cleaning, embedding, and Chroma storage in `build_index.py` are given and working. The `open_collection()` and `embed_question()` helpers in `handbook_search.py` are given. `handler.py` and `main.py` don't change.

- **Not changing the test file:** `tests/test_module2.py` is locked. If we want additional tests, we'd create a new file like `tests/test_module2_extra.py`.

- **Not changing dependencies:** `chromadb` stays at 1.5.9 as pinned in the project.

- **Not adding features:** This module implements only the three functions. No UI changes, no additional API endpoints, no configuration options.

- **Not touching .env:** Keys stay in `.env` and are never printed or logged.

## Implementation Order

1. **First:** `split_into_rules()` - This is the foundation. We need to split the handbook before we can embed and index it.
2. **Second:** `search()` - Once the index is built, we need to query it.
3. **Third:** `found_rule_ids()` - Finally, we filter the citations based on what the search found.

## Estimated Work
One unit of work: three simple functions, approximately 40-50 lines of code total, with five tests verifying them.
