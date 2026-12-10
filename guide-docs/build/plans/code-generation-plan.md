# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` at the top of the file
- [x] Find all staff IDs in the text using `re.findall(r'\bE\d{3,4}\b', text, re.IGNORECASE)`
- [x] Normalize all found IDs to uppercase with a list comprehension
- [x] Normalize the asker_id to uppercase
- [x] Check if any found ID is different from the asker's ID
- [x] If yes, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] If no (empty list or all match), return `None`

## Step 2: Set up imports and constants in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `ClientSession` from `mcp`
- [x] Import the helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from `model_tools`
- [x] Keep `MAX_AI_CALLS = 4` as already defined

## Step 3: Define the State TypedDict
- [x] Create a `State` class inheriting from `TypedDict`
- [x] Add field: `conversation: list[types.Content]`
- [x] Add field: `steps: list[dict]`
- [x] Add field: `ai_calls: int`
- [x] Add field: `input_tokens: int`
- [x] Add field: `output_tokens: int`
- [x] Add field: `total_tokens: int`
- [x] Add field: `tool_results: list[dict]`
- [x] Add field: `reply: str`
- [x] Add field: `tools: list[dict]`

## Step 4: Implement model_step(state)
- [x] Define `async def model_step(state: State) -> State:`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`
- [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`
- [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Return the updated state

## Step 5: Implement call_tools_step(state)
- [x] Define `async def call_tools_step(state: State) -> State:` (needs access to session and asker_id, so we'll use a closure or pass them differently)
- [x] Extract the last message from `state["conversation"]` (it's the model's reply with tool calls)
- [x] Extract `tool_calls` from the last message's parts
- [x] Create an empty list `calls_and_results` for tool_reply()
- [x] For each tool call:
  - [x] Record the start time with `time.time()`
  - [x] Try to call `result = await call_tool(session, tool_call.name, tool_call.args or {}, asker_id)`
  - [x] Catch any exception as `result`
  - [x] Calculate elapsed time
  - [x] Append `tool_step(tool_call.name, result, elapsed)` to `state["steps"]` (using the imported helper)
  - [x] If result is not an exception, append `{"name": tool_call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(tool_call, result)` to `calls_and_results`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the updated state

## Step 6: Implement route_after_model(state)
- [x] Define `def route_after_model(state: State) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`
- [x] If yes, return `END`
- [x] Get the last message from `state["conversation"]`
- [x] Check if it has any tool calls (look for `function_call` in parts)
- [x] If yes, return `"call_tools_step"`
- [x] Otherwise, return `END`

## Step 7: Build the StateGraph in answer()
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Call `tools = await list_tools(session)` to get the available tools
- [x] Initialize the state dictionary with:
  - [x] `conversation`: a list with one `types.Content(role="user", parts=[types.Part(text=text)])`
  - [x] `steps`: empty list
  - [x] `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: 0
  - [x] `tool_results`: empty list
  - [x] `reply`: empty string
  - [x] `tools`: the tools list
- [x] Create closures for `model_step` and `call_tools_step` that capture `session` and `asker_id`
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step_closure)`
- [x] Add nodes: `graph.add_node("call_tools_step", call_tools_step_closure)`
- [x] Add edge from call_tools_step back to model: `graph.add_edge("call_tools_step", "model_step")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Compile the graph: `app = graph.compile()`
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return the result dictionary with keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 8: Verify the implementation
- [x] Run `uv run pytest tests/test_module3b.py` to check all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and verify all checks pass
