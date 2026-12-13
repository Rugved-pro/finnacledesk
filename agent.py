"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed through the LangGraph nodes."""
    conversation: list  # list of types.Content objects
    reply: str  # the model's final text answer
    steps: list  # what-I-did entries for the UI
    ai_calls: int  # count of AI calls made
    input_tokens: int  # summed input tokens
    output_tokens: int  # summed output tokens
    total_tokens: int  # summed total tokens
    tool_results: list  # list of {"name": str, "data": any}
    tools: list  # MCP tools, fetched once
    session: ClientSession  # the MCP session
    asker_id: str  # who is asking
    last_model_result: dict  # the model's last response


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the conversation and tools."""
    conversation = state["conversation"]
    tools = state["tools"]
    ai_calls = state["ai_calls"]
    
    # Call the model
    result = await call_model(conversation, tools)
    
    # Increment AI call count
    ai_calls += 1
    
    # Add tokens
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Append the model's Content to conversation (Gemini needs its own reply unchanged)
    conversation = conversation + [result["content"]]
    
    # Update reply (overwrite with latest text)
    reply = result["text"]
    
    # Append AI step
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Return updated state
    return {
        **state,
        "conversation": conversation,
        "reply": reply,
        "steps": steps,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "last_model_result": result,
    }


async def tools_step(state: AgentState) -> AgentState:
    """Call the tools the model requested."""
    last_model_result = state["last_model_result"]
    session = state["session"]
    asker_id = state["asker_id"]
    conversation = state["conversation"]
    tool_results = state["tool_results"]
    steps = state["steps"]
    
    tool_calls = last_model_result.get("tool_calls", [])
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Append tool step
        steps = steps + [make_tool_step(call.name, result, seconds)]
        
        # Store tool result
        tool_results = tool_results + [{"name": call.name, "data": result}]
        
        # For tool_reply
        calls_and_results.append((call, result))
    
    # Append tool reply to conversation
    conversation = conversation + [tool_reply(calls_and_results)]
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def routing_edge(state: AgentState) -> str:
    """Decide where to go next: tools_step, or END."""
    # Stop if we've reached the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Go to tools_step if the model asked for tools
    tool_calls = state.get("last_model_result", {}).get("tool_calls", [])
    if tool_calls:
        return "tools_step"
    
    # Otherwise, we're done
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the MCP tools once
    tools = await list_tools(session)
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "last_model_result": {},
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tools_step", tools_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", routing_edge)
    graph.add_edge("tools_step", "model_step")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
