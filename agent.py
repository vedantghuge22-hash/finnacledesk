"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The state passed between graph nodes."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str
    tools: list[dict]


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
    tools = await list_tools(session)
    
    # Define the model step (calls the AI model)
    async def model_step(state: State) -> State:
        result = await call_model(state["conversation"], state["tools"])
        state["conversation"].append(result["content"])
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        state["steps"].append(ai_step(state["ai_calls"], result))
        if result["text"]:
            state["reply"] = result["text"]
        return state
    
    # Define the tool step (calls the tools the model asked for)
    async def call_tools_step(state: State) -> State:
        # Get the last message (the model's response with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        for tool_call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, tool_call.name, tool_call.args or {}, asker_id)
            except Exception as e:
                result = e
            elapsed = time.time() - start
            
            state["steps"].append(tool_step(tool_call.name, result, elapsed))
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": tool_call.name, "data": result})
            calls_and_results.append((tool_call, result))
        
        # Add the tool results as the next message in the conversation
        state["conversation"].append(tool_reply(calls_and_results))
        return state
    
    # Define the routing edge (decides where to go after the model step)
    def route_after_model(state: State) -> str:
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the model asked for tools
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls:
            return "call_tools_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("call_tools_step", call_tools_step)
    graph.add_edge("call_tools_step", "model_step")
    graph.add_conditional_edges("model_step", route_after_model)
    graph.set_entry_point("model_step")
    
    # Initialize state and run the graph
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "tools": tools,
    }
    
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
