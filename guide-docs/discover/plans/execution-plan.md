# Execution Plan: Module 3b

## Files to change (in order)

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`. This function:
- Uses regex to find all staff IDs in the text (pattern: `E\d{3}`, case-insensitive)
- Compares each found ID to the asker's ID (case-insensitive)
- Returns `{"title": "...", "reason": "..."}` if any ID differs from the asker's
- Returns `None` if no IDs are found, or all found IDs match the asker's

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`. This function:
- Defines a TypedDict or dict for the LangGraph state with fields: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- Creates a StateGraph with two nodes: `model_step` and `tool_step`
- **model_step**: calls `list_tools(session)` on first run (or stores tools in state), calls `call_model(state["conversation"], tools)`, increments `ai_calls`, adds tokens, appends the model's Content to the conversation, extracts text to `reply`, appends an AI step, and returns updated state
- **tool_step**: iterates over tool_calls from the last model response, calls `call_tool(session, name, args, asker_id)` for each, appends tool steps, stores tool results, appends a tool_reply Content to the conversation, and returns updated state
- Adds a conditional edge from `model_step`: if tool_calls exist and `ai_calls < MAX_AI_CALLS`, go to `tool_step`; otherwise END
- Adds an edge from `tool_step` back to `model_step`
- Sets `model_step` as the entry point
- Compiles and invokes the graph with initial state (conversation starts with the user's message)
- Returns the final state as a dict with reply, steps, ai_calls, tokens, and tool_results

## Tests to write

No new tests. The module uses only the locked tests in `tests/test_module3b.py`. These tests cover:
- Guard refuses messages with another employee's ID
- Guard allows messages with no ID or the asker's own ID
- Refused messages make no AI call and no tool call
- Agent calls a tool then answers
- Steps are in the correct order
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page route

## What will not be done

- **Conversation memory**: the agent starts each message with a fresh conversation (only the current user message, no history)
- **Clarifying questions**: if the model can't answer, it returns what it has; it doesn't ask the user for more information
- **Allow-list**: the guard uses only a regex pattern, not a YAML file of allowed phrases
- **Streaming**: the agent waits for the full model response before continuing
- **Error recovery**: if a tool call fails, the error is passed to the model in the tool_reply; the agent doesn't retry

These features are in the full build that the facilitator demonstrates. This module keeps to the core agent loop and guardrails.
