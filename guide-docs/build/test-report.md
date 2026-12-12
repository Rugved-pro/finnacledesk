# Test Report - Module 2

**Date:** 2026-12-12T16:29:29Z

## Summary
All tests passed successfully. The three RAG functions (split_into_rules, search, found_rule_ids) work correctly with both fake and real data. The desk now answers from the handbook with verified citations.

## Test Results

### 1. Unit Tests (uv run pytest tests/test_module2.py -v)
**Result:** ✓ PASS

```
============================================================= test session starts =============================================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Rugved\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                                                                             collected 7 items                                                                                                                              
tests\test_module2.py ......s                                                                                                            [100%]
======================================================== 6 passed, 1 skipped in 1.59s =========================================================
```

**What passed:**
- `test_the_handbook_splits_into_its_12_rules` - Confirmed 12 rules extracted with valid IDs
- `test_each_rule_has_its_id_title_and_text` - FIN-001 has correct title "Meals", includes "2,500", doesn't include next rule
- `test_the_closest_rule_comes_first` - Best match (FIN-003) comes first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Passages sorted descending by score, all scores in [0,1], all fields present
- `test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered out when not in passages
- `test_a_made_up_rule_is_never_shown_as_a_source` - End-to-end test: reply mentions FIN-099 but only FIN-001 appears in citations

**What skipped:**
- `test_live_the_meal_question_finds_fin_001` - Live test (requires RUN_LIVE=1)

### 2. Build Index (uv run build_index.py)
**Result:** ✓ PASS

**Output (last lines):**
```
2026-12-12 16:24:52,156 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:24:52,156 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:24:52,156 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:24:52,156 - __main__ - INFO -   - Rules indexed: 12
```

**Verified:** Handbook downloaded, 12 rules split and embedded, ChromaDB index created at `chroma_data/`

### 3. Meal Limit Query (uv run ask.py "What is my meal limit?" --as E012)
**Result:** ✓ PASS

**Key parts of output:**
```json
{
  "reply": "Based on the FinWorks handbook, your meal limit depends on your grade, as set out in rule FIN-001:\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal\n\nYour specific grade is set out in HR-017 (FIN-001).",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only...",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Verified:**
- Reply cites FIN-001 (correct rule for meal limits)
- Citations array contains only FIN-001 (even though reply also mentions HR-017, which wasn't in search results)
- Confidence level is "verified" (score 0.71 ≥ 0.7)

### 4. Hallucination Filter (uv run ask.py "What does rule FIN-099 say?" --as E012)
**Result:** ✓ PASS

**Key parts of output:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verified:**
- Reply correctly states FIN-099 is not covered
- **No `citations` field** in response (hallucinated ID filtered out)
- Confidence is "unsure" because no rule was cited

### 5. System Check (uv run check.py)
**Result:** ✓ PASS

**Output:**
```
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**All checks:**
1. All .env settings have values - PASS
2. GET / returns the chat page - PASS
3. GET /api/employees returns staff list - PASS
4. POST /api/chat returns reply, steps, usage - PASS
5. Gemini answers test question - PASS
6. LangSmith tracing is configured - PASS
7. handle() returns a reply - PASS
8. Handbook index exists - PASS

## Issues Found and Resolved
None. All tests passed on first run.

## Success Criteria Met

✓ 1. `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)

✓ 2. `uv run build_index.py` ends with "Rules indexed: 12"

✓ 3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and citations list only FIN-001

✓ 4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099

✓ 5. `uv run check.py` passes every line (8/8)
