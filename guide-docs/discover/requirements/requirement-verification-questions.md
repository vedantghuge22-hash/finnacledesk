# Requirements Verification Questions - Module 3b

## Questions

### 1. How should the guard detect staff IDs in the message?

**Options:**
- A) Use a regular expression to find IDs in the format E\d{3} (case-insensitive) **[Recommended]**
- B) Check for any occurrence of the letter E followed by digits
- C) Parse only exact words that match the pattern
- D) Other (please describe)

**Why recommended:** A regex like `\bE\d{3}\b` (case-insensitive) will catch E012, e012, etc., while word boundaries prevent false matches in longer strings. This is simple, fast, and covers the cases shown in the tests.

[Answer]: A, The letter E, in capitals or not, followed by three or four digits, as a whole word.

---

### 2. When the guard finds multiple staff IDs, what should it do?

**Options:**
- A) Refuse if any of them is not the asker's own ID **[Recommended]**
- B) Refuse only if all of them are different from the asker's ID
- C) Count how many are different and refuse if the count exceeds a threshold
- D) Other (please describe)

**Why recommended:** The guardrail is "an employee must never see someone else's claims." If the message names E012 and E017, and the asker is E017, the message still talks about E012's data, so it should be refused. This is the strictest and safest interpretation.

[Answer]: A, Refuse if any of them is not the asker's own ID

---

### 3. What should the refusal message say?

**Options:**
- A) Generic: "I can only answer questions about your own data." **[Recommended]**
- B) Specific: mention the other employee's ID that was detected
- C) Brief: "Access denied."
- D) Other (please describe)

**Why recommended:** A generic message is polite and clear without revealing what the guard detected or how it works. This prevents someone from probing the guard to learn its rules.

[Answer]: A, Title 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID.

---

### 4. How should the agent's state be structured?

**Options:**
- A) Track conversation (list of Gemini Content objects), steps, counters, and reply **[Recommended]**
- B) Track only the conversation; compute everything else on the fly
- C) Track steps separately from the conversation
- D) Other (please describe)

**Why recommended:** LangGraph passes state between steps. The conversation (a list of `types.Content`) is what `call_model` needs. The steps list (AI and tool calls) and counters (ai_calls, tokens) are what `answer()` returns. The reply is extracted from the final model response.

[Answer]: A, The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order.

---

### 5. When should the routing edge end the agent loop?

**Options:**
- A) When the model returns text (no tool calls) OR when ai_calls >= MAX_AI_CALLS **[Recommended]**
- B) Only when the model returns text
- C) Only when ai_calls >= MAX_AI_CALLS
- D) Other (please describe)

**Why recommended:** The agent should end normally when the model answers in words (no tool_calls), but it must also stop if it reaches the limit (4 AI calls), even if the model is still asking for tools. This enforces the guardrail.

[Answer]: A, The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model.

---

### 6. What should happen if a tool call fails?

**Options:**
- A) Pass the error to the model as a tool result, and let the model respond **[Recommended]**
- B) Stop the agent immediately and return an error
- C) Retry the tool call once, then pass the error to the model
- D) Other (please describe)

**Why recommended:** The model is in charge of the conversation. If a tool fails (for example, the MCP server is down), the model should see that error and can tell the user "Sorry, I couldn't reach the tool." This is how the given `call_tool` and `tool_reply` are designed: they accept exceptions as results.

[Answer]: A, Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## Assumptions

1. **Staff IDs are always E followed by exactly three digits** (E012, E017, etc.). The CSV shows this format, and the tests use it.

2. **Case-insensitive matching is required** because the tests check "e012" as well as "E012".

3. **The asker's own ID is in uppercase** (for example E017) in `employees.csv`, but the guard should normalize both the message's IDs and the asker's ID to uppercase before comparing them.

4. **The guard's refusal should have a "title" and a "reason"** as shown in `handler.py`'s `_refusal()` function and the test assertions.

5. **The agent returns a dictionary** with keys: `reply` (string), `steps` (list of dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), and `tool_results` (list of dicts with `name` and `data`). This matches what `handler.py` expects.

6. **LangGraph 1.2.16** supports `StateGraph`, which uses a TypedDict or similar structure for state, and edges defined with `add_conditional_edges` or by returning the next node's name from the edge function.
