# Requirements: Module 3b

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that answers questions using an AI-tool loop but stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

**FR1: Privacy guard**
The guard checks every message for staff IDs (pattern: E followed by three digits, case-insensitive). If the message contains a staff ID other than the asker's own, the guard returns a refusal. If the message contains no staff IDs, or only the asker's own ID, it returns None and the message goes to the agent.

**FR2: Agent loop**
The agent uses a LangGraph StateGraph with three parts: a model step that calls Gemini, a tool step that calls MCP tools, and a routing edge. The model step calls Gemini with the conversation and available tools. If Gemini asks for tools, the routing edge sends the work to the tool step (which calls each tool and adds results to the conversation), then back to the model step. If Gemini returns text, or if 4 AI calls have been made, the routing edge ends the loop.

**FR3: Call limit**
The agent counts AI calls. After the 4th call, the routing edge must end the loop even if Gemini asked for more tools. This prevents a confused model from looping indefinitely and spending money.

**FR4: Return format**
The agent returns a dict with: reply (the model's final text, or empty string if stopped at the limit), steps (one entry per AI call and tool call, in the order they happened), ai_calls (total number of AI calls), token counts (input, output, total, summed across all AI calls), and tool_results (what each tool returned).

## Guardrails (what must never happen, and how code enforces it)

**G1: No questions about other employees' claims reach the AI**
The guard runs before the agent. If a message names another employee's ID, the guard returns a refusal, and `handler.py` returns that refusal without calling the agent. The AI model never sees the message. This is enforced by: guard.refusal_for() uses regex to find all staff IDs in the message, compares them (case-insensitive) to the asker's ID, and returns a refusal if any differ.

**G2: The agent stops after 4 AI calls**
The routing edge checks the ai_calls count after every model step. If ai_calls >= MAX_AI_CALLS (4), the edge ends the loop. This is enforced by: the routing function compares state["ai_calls"] to MAX_AI_CALLS and returns END when the limit is reached, even if the model asked for tools.

## How each requirement will be tested

**FR1:** The locked test `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" (when the asker is E017) returns a refusal with a title and reason. The test `test_the_guard_lets_through_no_id_or_the_askers_own` checks that messages with no ID or the asker's own ID return None. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms that a refused message never reaches the AI: the fake model's call count stays at 0.

**FR2:** The test `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for the claims tool once, then returns text. It checks that the reply is present, that 2 AI calls were made (one to request the tool, one to answer), and that the tool ran and returned the expected claim ID.

**FR3:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools (never stops). It confirms that the model was called at most 4 times, and that result["ai_calls"] <= 4.

**FR4:** The test `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a one-tool-call scenario. The test `test_the_tokens_are_added_up` checks that input, output, and total tokens are summed correctly across two AI calls. The success criteria checks include manual runs of `ask.py` to verify the agent cites handbook rules and returns claim data.
