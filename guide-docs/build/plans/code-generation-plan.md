# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` (word boundary, E, three digits, word boundary)
- [x] Use `re.findall(pattern, text, re.IGNORECASE)` to extract all staff IDs from the message
- [x] Convert extracted IDs and asker_id to uppercase for case-insensitive comparison
- [x] Check if any extracted ID differs from the asker's ID
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no (all IDs match the asker's, or no IDs found), return `None`

## Step 2: Import required modules in agent.py
- [x] Import `TypedDict` from `typing` for state type definition
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define the state TypedDict in agent.py
- [x] Create `AgentState(TypedDict)` with fields:
  - `conversation`: list (list of types.Content objects)
  - `reply`: str (the model's final text answer)
  - `steps`: list (what-I-did entries for the UI)
  - `ai_calls`: int (count of AI calls made)
  - `input_tokens`: int (summed input tokens)
  - `output_tokens`: int (summed output tokens)
  - `total_tokens`: int (summed total tokens)
  - `tool_results`: list (list of {"name": str, "data": any})
  - `tools`: list (MCP tools, fetched once)
  - `session`: ClientSession (the MCP session, passed through state)
  - `asker_id`: str (who is asking, for tool calls)
  - `last_model_result`: dict (the model's last response, to extract tool_calls)

## Step 4: Implement model_step function in agent.py
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Extract `conversation`, `tools`, `ai_calls` from state
- [x] Call `result = await call_model(conversation, tools)`
- [x] Increment `ai_calls` by 1
- [x] Add `result["usage_metadata"]` tokens to `input_tokens`, `output_tokens`, `total_tokens`
- [x] Append `result["content"]` to `conversation` (Gemini's own Content object)
- [x] Update `reply` to `result["text"]` (overwrite, not append, so only the last text is kept)
- [x] Append `ai_step(ai_calls, result)` to `steps`
- [x] Store `result` in `last_model_result` for the routing edge to access tool_calls
- [x] Return the updated state

## Step 5: Implement tool_step function in agent.py
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Extract `last_model_result`, `session`, `asker_id`, `conversation`, `tool_results`, `steps` from state
- [x] Get `tool_calls = last_model_result.get("tool_calls", [])`
- [x] Create an empty list `calls_and_results` for tool_reply()
- [x] For each `call` in `tool_calls`:
  - Use a try/except block
  - In try: `result = await call_tool(session, call.name, call.args, asker_id)`
  - In except: `result = Exception(str(e))`
  - Measure the time taken (store start time, calculate seconds after)
  - Append `tool_step(call.name, result, seconds)` to `steps`
  - Append `{"name": call.name, "data": result}` to `tool_results`
  - Append `(call, result)` to `calls_and_results`
- [x] Append `tool_reply(calls_and_results)` to `conversation` (the user message with tool results)
- [x] Return the updated state

## Step 6: Implement routing_edge function in agent.py
- [x] Define `def routing_edge(state: AgentState) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return `END`
- [x] Check if `state.get("last_model_result", {}).get("tool_calls", [])`: if yes (and limit not reached), return `"tool_step"`
- [x] Otherwise (no tool calls, or limit reached), return `END`

## Step 7: Build and invoke the StateGraph in answer()
- [x] In `async def answer(session, text, asker_id)`:
- [x] Call `tools = await list_tools(session)` to get the MCP tools once
- [x] Create initial state: `{"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "reply": "", "steps": [], "ai_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "tool_results": [], "tools": tools, "session": session, "asker_id": asker_id, "last_model_result": {}}`
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", routing_edge)`
- [x] Add edge: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required fields from final_state: `{"reply": final_state["reply"], "steps": final_state["steps"], "ai_calls": final_state["ai_calls"], "input_tokens": final_state["input_tokens"], "output_tokens": final_state["output_tokens"], "total_tokens": final_state["total_tokens"], "tool_results": final_state["tool_results"]}`

## Step 8: Handle tool timing
- [x] In tool_step, import `time` module
- [x] Before each `call_tool()`, record `start = time.time()`
- [x] After the call (or exception), calculate `seconds = round(time.time() - start, 2)`
- [x] Pass `seconds` to `tool_step()` helper
