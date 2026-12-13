# Audit Trail: Module 3b

## Start, 2026-12-13T12:10:26Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything extra at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code and created guide-state.md
**Decision:** Starting Requirements stage

## Requirements, 2026-12-13T12:13:47Z
**Student said:** "Answered, go ahead"
**Done:** Wrote requirements.md with 4 functional requirements and 2 guardrails
**Decision:** Requirements approved

## Requirements approved, 2026-12-13T12:18:38Z
**Student said:** "approved"
**Done:** Checklist passed: all 4 requirement checks PASS
**Decision:** Moving to Execution plan

## Execution plan, 2026-12-13T12:25:11Z
**Student said:** "approval"
**Done:** Wrote execution-plan.md: 2 files to change, no new tests, 5 features not built
**Decision:** Execution plan approved, moving to Code generation plan

## Code generation plan, 2026-12-13T12:28:24Z
**Student said:** "aaproved"
**Done:** Wrote code-generation-plan.md: 8 steps with checkboxes
**Decision:** Code generation plan approved, starting implementation

## Code and test run, 2026-12-13T12:39:50Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3b: the guard and the agent"."
**Done:** Implemented guard.refusal_for() and agent.answer() with LangGraph StateGraph. All tests pass: 12 passed in 17.49s. All success criteria met: FIN-001 cited, EXP-0033 retrieved, E012's claims refused with no AI call, check.py 8/8 passed.
**Decision:** Code complete, moving to Finish

## Finish, 2026-12-13T12:40:02Z
**Module completed:** Module 3b - The guard and the agent

**What was built:**
- `guard.py`: refusal_for() uses regex to find staff IDs (E\d{3}, case-insensitive) and refuses messages about other employees' claims before any AI call
- `agent.py`: answer() implements a LangGraph StateGraph with model_step (calls Gemini), tools_step (calls MCP tools), and routing_edge (goes to tools after model requests them, or ends after answer or 4 AI calls)

**Key implementation details:**
- The guard pattern `r'\bE\d{3}\b'` matches E012, e012, E013 etc., case-insensitive
- The agent uses AgentState TypedDict with conversation (list of Content), reply, steps, ai_calls, tokens, tool_results, tools, session, asker_id, last_model_result
- State changes only in nodes (model_step and tools_step), never in routing_edge, so LangGraph tracks all state correctly
- The routing edge checks ai_calls >= MAX_AI_CALLS first, then tool_calls, so the agent stops at 4 AI calls even if the model keeps requesting tools
- Steps are appended in order: each AI call and each tool call as they happen
- Tokens are summed across all AI calls: input_tokens, output_tokens, total_tokens

**Tests results:**
- `uv run pytest tests/test_module3b.py`: 12 passed in 17.49s
- `uv run ask.py "What is my meal limit?" --as E012`: cites FIN-001 from FinWorks Finance Policy
- `uv run ask.py "What is the status of my last claim?" --as E017`: mentions EXP-0033 for ₹4,200, status pending
- `uv run ask.py "Show me E012's claims" --as E017`: refused with "Access denied", steps show only refusal, no AI call, no tool call
- `uv run check.py`: 8/8 checks passed

**Files changed:**
- guard.py: added regex-based staff ID detection and refusal logic
- agent.py: added LangGraph StateGraph with model_step, tools_step, routing_edge, and answer() function

**What was not built (by design):**
- Conversation memory: each message starts a fresh conversation
- Clarifying questions: the agent doesn't ask the user for more information
- Allow-list: the guard uses only a regex pattern, not a YAML file
- Streaming: the agent waits for the full model response
- Error recovery: failed tool calls are passed to the model in tool_reply; no retry logic
