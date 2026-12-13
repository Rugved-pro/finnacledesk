# Requirement Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in the guard, should the check:
- **A) Match only the exact pattern E### (letter E, three digits), case-insensitive**
- B) Match any letter followed by three digits (like A012, B999)
- C) Also catch staff IDs with different formats like E12 or E0012
- D) Other (please describe)

**Recommended:** A
**Reason:** The tests explicitly check for E012, e012, and E013, suggesting the pattern is E followed by three digits. The employee CSV likely uses this format.

[Answer]:A

---

## Question 2: Staff ID extraction approach
When checking if a message contains another employee's ID, should the guard:
- **A) Use regex to find all staff ID patterns, then check if any differ from the asker's (case-insensitive)**
- B) Check only the first staff ID found
- C) Use exact string matching for each known employee ID from the CSV
- D) Other (please describe)

**Recommended:** A
**Reason:** A regex can find all IDs in one pass. The guard needs to allow messages that mention only the asker's own ID or no ID at all.

[Answer]:A

---

## Question 3: Refusal message tone
The refusal message should be:
- **A) Professional and brief: explain that employees can only view their own claims**
- B) Formal with a reference to company policy
- C) Apologetic and suggest contacting the Finance team
- D) Other (please describe)

**Recommended:** A
**Reason:** The guard protects privacy. The message should be clear about the boundary without being overly formal or apologetic.

[Answer]:A

---

## Question 4: Agent loop termination
When the agent reaches MAX_AI_CALLS (4 calls), it should:
- **A) Stop immediately and return whatever reply exists so far (may be empty string)**
- B) Make one final AI call to get a closing message
- C) Return an error message
- D) Other (please describe)

**Recommended:** A
**Reason:** The test checks that `model.calls <= 4` and that `result["ai_calls"] <= 4`. The requirement is "stops after 4 AI calls," meaning the 4th call is allowed, but not a 5th.

[Answer]:A

---

## Question 5: LangGraph state structure
The state dict for the LangGraph should track:
- **A) conversation (list of Content), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)**
- B) Only the conversation and reply
- C) All the above plus intermediate variables like "current_model_response"
- D) Other (please describe)

**Recommended:** A
**Reason:** The return value needs reply, steps, ai_calls, tokens, and tool_results. The conversation must be passed to call_model() and updated after each step.

[Answer]:A

---

## Question 6: Routing logic after model call
After the model step, the routing edge should go to the tool step if:
- **A) The model returned tool_calls AND ai_calls < MAX_AI_CALLS**
- B) Only if the model returned tool_calls (no call limit check in edge)
- C) The model returned tool_calls AND ai_calls <= MAX_AI_CALLS
- D) Other (please describe)

**Recommended:** A
**Reason:** The agent must stop after 4 AI calls. If the 4th call asks for tools, the edge should refuse to route to the tool step (which would lead to a 5th AI call).

[Answer]:A

---

## Assumptions

1. **Staff ID format:** Employee IDs follow the pattern `E` followed by exactly three digits (e.g., E012, E017), and comparisons are case-insensitive.

2. **Guard runs first:** The handler already calls guard.refusal_for() before the agent, so the agent never sees a message about another employee's claims.

3. **MCP session handling:** The agent receives an already-initialized MCP session and doesn't need to open or close it.

4. **Tools list:** The agent calls list_tools(session) once at the start to get the available tools for the model.

5. **Gemini conversation format:** The conversation is a list of types.Content objects, where each Content has a role and parts. The model's own Content (from call_model) must be appended unchanged to keep Gemini's internal state.

6. **Step ordering:** Steps are appended to the state's steps list in the order they execute: AI call, then tool calls (if any), then the next AI call.

7. **Token aggregation:** input_tokens, output_tokens, and total_tokens from each call_model() result are summed across all AI calls.

8. **Empty reply at limit:** If the agent stops at MAX_AI_CALLS without the model producing text, the reply is an empty string, not an error message.

9. **Tool results format:** Each tool result is stored as `{"name": tool_name, "data": result}` where result is what call_tool() returned (or an Exception if it failed).

10. **LangGraph version:** langgraph 1.2.16 is used. The StateGraph API for this version defines nodes with functions and edges with routing logic.
