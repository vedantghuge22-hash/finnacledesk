# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Add retry decorator and timing setup
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the function body (after the existing `@traceable` line)
- [x] Inside the function, record start time with `start_time = time.time()`

**Why:** The retry decorator automatically handles the 3-attempt limit and exponential backoff. Recording start time at the beginning captures the total duration including all retries.

### Step 2: Create Gemini client and call API
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why:** This follows the exact API pattern specified in the requirements and docstring. The client needs the API key from environment, and the config object wraps the system instruction.

### Step 3: Extract reply text from response
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`

**Why:** Gemini might return a response with no text. We return empty string and let handler.py decide what to show the user. Using `hasattr` and checking truthiness prevents errors if the response object doesn't have text or it's None.

### Step 4: Extract token counts from response metadata
- [x] Read usage metadata from response: `usage = response.usage_metadata`
- [x] Build usage dict mapping to expected field names:
  ```python
  usage_metadata = {
      "input_tokens": usage.prompt_token_count,
      "output_tokens": usage.candidates_token_count,
      "total_tokens": usage.total_token_count
  }
  ```

**Why:** LangSmith's @traceable decorator looks for these exact field names in the returned dict. We read the actual counts from Gemini's response, never estimate or invent them.

### Step 5: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict:
  ```python
  return {
      "reply": reply,
      "usage_metadata": usage_metadata,
      "duration": duration
  }
  ```

**Why:** Duration includes the total time from start to finish, including any retries. The returned dict has the exact structure that handler.py and LangSmith expect.

### Step 6: Add error handling for retry failures
- [x] Wrap the entire function body (steps 1-5) in a try-except block
- [x] Catch any exception that escapes retries: `except Exception as e:`
- [x] Raise GeminiAPIError: `raise GeminiAPIError(f"Failed to reach Gemini after 3 attempts: {str(e)}")`

**Why:** If all 3 retry attempts fail, tenacity will raise the last exception. We catch it and raise our custom GeminiAPIError so handler.py can turn it into a friendly message. The error message includes the underlying problem for debugging.

## Verification After Each Step

After completing all steps:
1. Check that `@retry` decorator is correctly placed and `@traceable` remains unchanged
2. Verify no print statements or logging of the API key
3. Confirm all imports are already present (genai, types, time, os, tenacity, GeminiAPIError)
4. Run `uv run pytest tests/test_module1.py` to verify all tests pass

## Notes

- The function body is currently `raise NotImplementedError(...)` - replace that entire line with the new implementation
- All imports, constants, and the @traceable decorator are already in place - don't modify them
- The locked tests use a fake client, so they verify the structure without needing a real API key
