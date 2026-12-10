# Requirements - Module 3b: The Guard and the Agent

## Goal

Add two functions to FinnacleDesk: a guard that refuses messages about other employees' claims before any AI call, and an agent that uses LangGraph to decide which tool to call, calls it, and answers from the results. The agent runs a loop: the AI model asks for tools, the desk calls them, and the model answers. Two guardrails protect against misuse and cost overruns.

## Functional Requirements

### FR1: Guard detects and refuses questions about other employees

The guard function `guard.refusal_for(text, asker_id)` searches the message for staff IDs in the format E followed by three or four digits (for example E012, e012, E0123), case-insensitive, as whole words. If the message names any staff ID other than the asker's own, the guard returns a refusal dictionary with:
- `title`: "Only your own claims"
- `reason`: "You can only see your own expense claims. Other employees' claims are private."

If the message names no staff ID, or only the asker's own ID (case-insensitive comparison), the guard returns `None` and the message continues to the agent.

**How tested:** The locked test `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when the asker is E017. The test `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID (E017, e017).

### FR2: Refused messages make no AI call and no tool call

A message refused by the guard must never reach the AI model or any MCP tool. The handler already calls the guard before the agent, but the test verifies that a refused message makes zero AI calls and has only one step of kind "refusal".

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, counts the fake model's calls (must be 0), and checks that the steps list is `["refusal"]` only.

### FR3: Agent runs a model-tool loop with LangGraph

The agent function `agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with three parts:
- A model step (node) that calls `call_model()` with the conversation and the available tools, appends the model's reply to the conversation, increments `ai_calls`, adds up tokens, appends an `ai_step()` to the steps list, and updates the reply if the model returned text.
- A tool step (node) that calls each tool the model asked for (using `call_tool()`), appends a `tool_reply()` message to the conversation, appends a `tool_step()` for each tool to the steps list, and collects the tool results.
- A routing edge after the model step that decides: if the model asked for tools and `ai_calls < MAX_AI_CALLS`, go to the tool step; otherwise end. After the tool step, always go back to the model step.

The agent starts the conversation with the user's message as a `types.Content` object, invokes the graph, and returns a dictionary with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`.

**How tested:** `test_the_agent_calls_the_tool_then_answers` runs "What is the status of my last claim?" as E017 with a fake model that asks for `get_my_expense_claims` once, then answers. The test checks that `ai_calls == 2`, the reply mentions EXP-0033, and the tool results contain the claims.

### FR4: Steps are returned in the order they happened

The agent's returned steps list must show each AI call and each tool call in the exact order they occurred, so a student can trace the agent's work. AI steps use `ai_step(number, result)`; tool steps use `tool_step(name, result, seconds)`.

**How tested:** `test_the_steps_are_in_the_order_they_happened` checks that the kinds list is `["ai", "tool", "ai"]` for a one-tool-call conversation.

### FR5: Tokens are summed across all AI calls

The agent tracks `input_tokens`, `output_tokens`, and `total_tokens` from every `call_model()` and returns their sums, so the usage is complete for one message.

**How tested:** `test_the_tokens_are_added_up` checks that two AI calls (the fake model returns 100 input, 20 output, 120 total per call) sum to `(200, 40, 240)`.

## Guardrails

### G1: The agent stops after at most 4 AI calls

A confused or adversarial model might keep asking for tools in a loop, spending money and time. The agent enforces `MAX_AI_CALLS = 4` in code: after the fourth `call_model()`, the routing edge ends the graph, even if the model is still asking for tools. The reply may be empty if the model never returned text, but the loop terminates.

**How enforced in code:** The model step increments `state["ai_calls"]` before returning. The routing edge reads `state["ai_calls"]` and returns `END` (the LangGraph constant for ending) if `ai_calls >= MAX_AI_CALLS`.

**How tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. The test checks that the real `model.calls <= 4` and `result["ai_calls"] <= 4`.

### G2: Questions about other employees' claims are refused before any AI call

An employee must never see another employee's claims. The guardrail is enforced by the guard, which runs before the agent. If the message names another staff ID, it is refused with a clear reason, and the AI model never sees the message.

**How enforced in code:** `handler.handle()` calls `guard.refusal_for(text, asker_id)` and returns a refusal response if the guard says so. The agent is not called. The guard uses a regex to find staff IDs and compares them (case-insensitive) to the asker's ID.

**How tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` and the success criterion "Show me E012's claims" --as E017 must be refused with no AI call and no tool call.

## Success Criteria

1. `uv run pytest tests/test_module3b.py` passes all tests, including two messages in a row through the chat page's route (testing that each message gets its own MCP connection).
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (the handbook search works through the agent).
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (the claims tool works through the agent).
4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call (the guard works).
5. `uv run check.py` passes every line (no style or import errors).
