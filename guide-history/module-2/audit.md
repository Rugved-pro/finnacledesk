# Audit Trail: Module 2

## Start, 2026-12-12T16:09:02Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md, read the existing code and test files  
**Decision:** Ready to proceed to Requirements stage

## Requirements, 2026-12-12T16:16:56Z
**Student said:** "I have answered, go ahead"
**Done:** Wrote requirement-verification-questions.md and requirements.md (goal, 3 functional requirements with tests, 3 guardrails with enforcement)
**Decision:** Waiting for approval of requirements.md

## Requirements Approval, 2026-12-12T16:17:56Z
**Student said:** "approved"
**Done:** Requirements approved
**Decision:** Moving to Execution Plan

## Execution Plan, 2026-12-12T16:19:26Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md (3 files to change, tests to run, what we won't do, implementation order)
**Decision:** Moving to Code Generation Plan

## Code Generation Plan, 2026-12-12T16:21:38Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md (8 steps with checkboxes: implement 3 functions, run tests, build index, test queries, system check, report)
**Decision:** Starting code implementation

## Code and Test Run, 2026-12-12T16:29:29Z
**Student said:** (continuing from approved plan)
**Done:** Implemented split_into_rules(), search(), found_rule_ids(); all tests pass (6/6 unit, 8/8 system check), index built with 12 rules, queries cite only real IDs
**Decision:** Waiting for student to run done checks and approve for Finish

## Finish Approval, 2026-12-12T16:40:22Z
**Student said:** "Proceed with finishing stage"
**Done:** Student approved, moving to Finish stage
**Decision:** Writing Finish entry in audit.md, then staging files for commit

## Finish, 2026-12-12T16:40:49Z
**What was built:** Module 2 - RAG over the handbook

**Three functions implemented:**
1. `split_into_rules()` in build_index.py - Parses the handbook into 12 separate rules using RULE_ID_PATTERN regex, extracting rule_id, title, text, and full_content for each
2. `search()` in handbook_search.py - Embeds the question with Gemini, queries Chroma for the TOP_K (5) closest passages, calculates similarity scores (1 - cosine_distance, clamped to [0,1])
3. `found_rule_ids()` in handbook_search.py - Filters rule IDs mentioned in Gemini's reply to only those that the search actually found, preventing hallucinated citations

**How RAG works in this system:**
- When a user asks a question, the desk converts it to a vector (embedding)
- Chroma finds the 5 most similar rule vectors using cosine distance
- Those passages are given to Gemini as context (not its training memory)
- Gemini answers based only on the provided passages
- Only rule IDs that were in the search results appear as citations, never made-up IDs like FIN-099

**All success criteria met:**
1. ✓ Unit tests: `6 passed, 1 skipped in 1.59s`
2. ✓ Index build: `Rules indexed: 12`
3. ✓ Meal limit query: Cites FIN-001, citations list only FIN-001 (HR-017 filtered out)
4. ✓ FIN-099 query: No citation for hallucinated rule (confidence "unsure", no citations field)
5. ✓ System check: `8/8 checks passed`

**Files changed:**
- build_index.py (split_into_rules implementation)
- handbook_search.py (search and found_rule_ids implementations)
- guide-docs/ (all planning and audit documents)

**Files created:**
- chroma_data/ (vector database with 12 rule embeddings)

**Ready for commit.**

## Commit, 2026-12-12T16:43:09Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 2: answers from the handbook"."
**Done:** Updated guide-state.md and audit.md, preparing to stage all files and run key check
**Decision:** Staging files, running key check, then committing
