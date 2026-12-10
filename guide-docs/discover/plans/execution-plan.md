# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**Change:** Implement `refusal_for(text, asker_id)`

The function will:
- Use `re.findall(r'\bE\d{3,4}\b', text, re.IGNORECASE)` to find all staff IDs in the message
- Normalize all found IDs to uppercase with `.upper()`
- Normalize the asker's ID to uppercase
- Compare each found ID to the asker's ID
- Return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}` if any ID is different from the asker's
- Return `None` otherwise (no IDs found, or all IDs are the asker's own)

**Lines of code:** About 10 lines (import re, find IDs, normalize, compare, return)

### 2. `agent.py`
**Change:** Implement `answer(session, text, asker_id)`

The function will:
- Import `TypedDict`, `StateGraph`, `END` from `langgraph`, and the helpers from `model_tools`
- Define a state TypedDict with fields: `conversation` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str), and `tools` (list)
- Define a `model_step(state)` async function that:
  - Calls `await call_model(state["conversation"], state["tools"])`
  - Appends the model's `content` to `conversation`
  - Increments `ai_calls` by 1
  - Adds the usage tokens to the counters
  - Appends `ai_step(ai_calls, result)` to `steps`
  - Updates `reply` if the model returned text
  - Returns the updated state
- Define a `tool_step(state)` async function that:
  - For each tool call in the last message, calls `await call_tool(session, name, arguments, asker_id)` (catching exceptions)
  - Appends `tool_step(name, result, seconds)` to `steps` for each tool
  - Collects tool results as `{"name": name, "data": result}` in `tool_results`
  - Appends `tool_reply(calls_and_results)` to `conversation`
  - Returns the updated state
- Define a `route_after_model(state)` function that:
  - Returns `"tool_step"` if the last message has tool calls and `ai_calls < MAX_AI_CALLS`
  - Returns `END` otherwise
- Build the graph:
  - `graph = StateGraph(State)`
  - `graph.add_node("model_step", model_step)`
  - `graph.add_node("tool_step", tool_step)`
  - `graph.add_edge("tool_step", "model_step")` (always go back to model after tools)
  - `graph.add_conditional_edges("model_step", route_after_model)` (route based on tool calls and limit)
  - `graph.set_entry_point("model_step")`
- Initialize state with the user's message, list the tools, and invoke the graph
- Extract and return the result dictionary with all required fields

**Lines of code:** About 80-100 lines (state definition, two steps, routing edge, graph setup, invocation)

## Tests

The locked test file `tests/test_module3b.py` has 7 tests:
1. `test_the_guard_refuses_another_employees_id` - parametrized with 3 messages
2. `test_the_guard_lets_through_no_id_or_the_askers_own` - parametrized with 3 messages
3. `test_a_refused_message_makes_no_ai_call_and_no_tool_call`
4. `test_the_agent_calls_the_tool_then_answers`
5. `test_the_steps_are_in_the_order_they_happened`
6. `test_the_tokens_are_added_up`
7. `test_the_agent_stops_after_four_ai_calls`
8. `test_two_messages_in_a_row_through_the_chat_page`

All tests use a fake model that simulates Gemini's behavior (asking for tools, then answering). They run `uv run pytest tests/test_module3b.py`.

Additionally, manual tests through `ask.py`:
- `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
- `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033 only)
- `uv run ask.py "Show me E012's claims" --as E017` (should be refused with no AI or tool call)

And system check:
- `uv run check.py` (should pass all lines)

## What We Will Not Do

As stated in the module prompt:
- **No conversation memory** (keeping earlier messages in the conversation for context) - the full build has this, not this module
- **No questions back to the user** (asking the user for clarification when the question is unclear) - the full build has this
- **No YAML allow-list** (a file listing which tools each employee category can use) - the full build has this
- **No retries or exponential backoff for tool calls** - the given `call_tool` already handles retries internally
- **No logging of refusals** - the handler already logs them
- **No new test file** - the locked tests are sufficient; we won't add extra tests

## Order of Work

1. Implement `guard.refusal_for()` in `guard.py` (simple, no dependencies)
2. Implement `agent.answer()` in `agent.py` (uses the given helpers and LangGraph)
3. Run the tests and verify all pass
4. Run the manual checks through `ask.py`
5. Run `check.py` to verify no style or import errors
