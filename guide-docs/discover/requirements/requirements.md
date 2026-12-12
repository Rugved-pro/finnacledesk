# Requirements - Module 2: RAG over the Handbook

## Goal
Make FinnacleDesk answer finance questions from the company handbook instead of from Gemini's training data. The desk searches the handbook for rules similar to the question, gives those passages to Gemini as context, and shows as citations only the rules the search actually found—never IDs that Gemini invents.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into 12 separate passages, one per rule. Each passage contains:
- **rule_id**: The rule identifier (e.g., "FIN-001", "AUTO-001")
- **title**: The rule's title (e.g., "Meals")
- **text**: The rule's content, from the end of its heading to the start of the next heading, stripped of leading/trailing whitespace
- **full_content**: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

A rule's text must not include the next rule's heading or content.

**How tested:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has "Meals" as title, includes "2,500" in text, and doesn't include "FIN-003".

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most similar handbook passages, ranked best-match first. Each passage includes the rule's metadata plus a **score** from 0.0 (unrelated) to 1.0 (identical meaning).

The score is calculated as: `score = max(0.0, min(1.0, 1 - cosine_distance))`

The search uses:
- Gemini's embedding model (gemini-embedding-2) with task type RETRIEVAL_QUERY
- The Chroma collection storing rule embeddings (task type RETRIEVAL_DOCUMENT)
- Cosine distance metric

**How tested:** `test_the_closest_rule_comes_first()` checks that the best match has the highest score (> 0.99 for a nearly identical vector). `test_passages_are_best_first_with_all_their_fields()` verifies passages are sorted by descending score, all scores are in [0, 1], and each passage has rule_id, title, text, source, and score.

### FR3: Show only real rule IDs as sources
When Gemini's reply mentions rule IDs, only the IDs that appeared in the search results are shown as citations. Made-up IDs (like FIN-099 when only FIN-001 and FIN-003 were found) are filtered out.

The function returns rule IDs in the order the reply first mentions them, deduplicated (each ID appears once).

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099" is filtered out when only FIN-001 and FIN-003 were in the search results. `test_a_made_up_rule_is_never_shown_as_a_source()` runs an end-to-end check: when the reply mentions both FIN-001 (found) and FIN-099 (not found), only FIN-001 appears in citations.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** The desk must never show a rule ID as a citation if that rule was not in the search results.

**How enforced:** The `found_rule_ids()` function checks every ID the reply mentions against the `passages` list. Only IDs with `passage["rule_id"] == mentioned_id` are returned. The handler uses this filtered list to build citations.

**How verified:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` has the LLM reply mentioning "FIN-099" but only FIN-001 in the search results. The test asserts that citations contain only ["FIN-001"].

### G2: Rule boundaries are preserved
**What must never happen:** One rule's text must not include the next rule's heading or content.

**How enforced:** `split_into_rules()` uses regex to find each heading's position, then extracts text from the end of one heading to the start of the next.

**How verified:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text includes "2,500" (its own content) but does not include "FIN-003" (the next rule's ID).

### G3: Score range is bounded
**What must never happen:** Similarity scores must not be negative or above 1.0.

**How enforced:** The score calculation uses `max(0.0, min(1.0, 1 - distance))` to clamp values.

**How verified:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## Testing Strategy

**Unit tests (no API key needed):**
- Saved handbook, fake embedder (returns fixed vector [0.05, 1.0, 0.0]), throwaway Chroma collection
- Tests: rule splitting (12 rules, correct IDs/titles/text), search ranking (best first), score calculation (in range 0-1), and ID filtering (only found IDs kept)

**Integration test (requires API key, runs only with RUN_LIVE=1):**
- Real Gemini embeddings, real Chroma index
- Test: "What is my meal limit?" finds FIN-001 in top 3 results

**End-to-end via CLI:**
- `uv run build_index.py` outputs "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
- `uv run check.py` passes all checks
