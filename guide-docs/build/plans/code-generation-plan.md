# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (returns Match objects with position and groups)
- [x] Convert matches to a list to allow indexing for "next heading" position
- [x] Loop through matches with enumeration to get current and next positions
- [x] For each match:
  - Extract `rule_id` from group(1) and `title` from group(2)
  - Find text start: `match.end()` (end of heading line)
  - Find text end: `next_match.start()` if there's a next match, else `len(text)`
  - Extract text slice: `text[start:end].strip()`
  - Build `full_content = f"{rule_id} {title}\n\n{text}"`
  - Append dict with keys: rule_id, title, text, full_content
- [x] Return the list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `query_embedding = embed_question(question)` to convert question to vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `results = collection.query(query_embeddings=[query_embedding], n_results=TOP_K)`
- [x] Extract from results: `ids[0]`, `distances[0]`, `metadatas[0]` (Chroma wraps in lists)
- [x] Loop through results using `zip(ids, distances, metadatas)`:
  - Calculate `score = max(0.0, min(1.0, 1.0 - distance))` (clamp to [0, 1])
  - Build passage dict with: rule_id, title, text, source (from metadata), score
- [x] Return list of passage dicts (already sorted by Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of found IDs: `found = {p["rule_id"] for p in passages}`
- [x] Find all IDs mentioned in reply: `mentioned = RULE_ID.findall(reply)` (uses the given regex)
- [x] Filter and deduplicate while preserving order:
  - Create empty result list and seen set
  - Loop through mentioned IDs
  - If ID is in found set and not in seen set: add to result, mark as seen
- [x] Return the filtered list

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (the live test should be skipped automatically)
- [x] If any test fails, debug and fix before proceeding

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Test with real queries
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response includes FIN-001 in citations
- [x] Verify citations list only contains rule IDs mentioned in the reply
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (hallucination filtered)

## Step 7: Run full system check
- [x] Execute `uv run check.py`
- [x] Verify all checks pass (8/8)
- [x] Note any failures for fixing

## Step 8: Write test report
- [x] Document test results with quoted output from each command
- [x] Confirm all success criteria are met
- [x] List any issues found and resolved
