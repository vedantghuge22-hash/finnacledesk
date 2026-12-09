# Requirements Questions - Module 1

## Question 1: Empty reply handling
If Gemini returns a response but with no text (empty string), should `call_gemini()` return an empty string in the "reply" field, or should it raise an error or retry?

**Options:**
- A. Return empty string "" in the reply field (let handler.py decide what to show)
- B. Raise GeminiAPIError because an empty reply is considered a failure
- C. Retry the call, treating empty as a temporary issue
- D. Other (please describe)

**Recommended:** A - Return the empty string as-is. The handler already checks for meaningful content, and an empty reply is still a valid response from Gemini's perspective.

[Answer]:  A, Return empty string "" in the reply field (let handler.py decide what to show)


## Question 2: Exception types to retry
Which exceptions should trigger a retry? Should we retry on any exception from `generate_content()`, or only specific ones like network errors and 503 overloaded errors?

**Options:**
- A. Retry on any exception from generate_content() (network, overload, timeout, etc.)
- B. Only retry on specific exceptions (503, network timeouts, connection errors)
- C. Never retry - let all exceptions bubble up as GeminiAPIError immediately
- D. Other (please describe)

**Recommended:** A - Retry on any exception. The tests show RuntimeError("503 The model is overloaded"), but real network issues can appear as various exception types. The 3-attempt limit protects against infinite loops.

[Answer]: A, Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.


## Question 3: Duration measurement across retries
When a call fails and retries, should `duration` include the time spent in failed attempts, or only the successful attempt?

**Options:**
- A. Include all attempts (failed + successful) - shows total time the desk waited
- B. Only the successful attempt - shows how long the actual answer took
- C. Other (please describe)

**Recommended:** A - Include all attempts. The duration field tells us how long the user waited, and from the desk's perspective, retry delays are part of the response time.

[Answer]:  A, Yes: the total time, including the retries and waits, as the docstring says.


## Question 4: Error message in GeminiAPIError
When all 3 attempts fail, what should the error message contain?

**Options:**
- A. Generic message like "Gemini unavailable after 3 attempts"
- B. Include the last exception's message (e.g., "503 The model is overloaded")
- C. Include count of attempts and last error: "Failed after 3 attempts: 503 The model is overloaded"
- D. Other (please describe)

**Recommended:** C - Provide both the attempt count and the actual error. This helps with debugging while keeping the message short, and handler.py will turn it into a friendly message for the user.

[Answer]: C, A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings.


## Assumptions

I'm assuming these points based on the code I read:

1. **The @traceable decorator reads from returned dict**: LangSmith's @traceable will automatically find `usage_metadata` in the returned dict and extract tokens for cost calculation.

2. **Config object is built correctly**: `types.GenerateContentConfig(system_instruction=system_instruction)` is the correct way to pass the system instruction to Gemini's new API.

3. **Response structure matches tests**: The response from `generate_content()` has `.text` for the reply and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count`.

4. **Tenacity parameters are correct**: Using `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` will retry up to 3 times total (not 3 retries after the first attempt), with exponential backoff starting at 1 second, capped at 4 seconds.

5. **MODULE_NAME is valid**: "gemini-3.5-flash-lite" is a real Gemini model name that works with the current API.

Please correct any assumptions that are wrong, and fill in the [Answer]: lines above.
