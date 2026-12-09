# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
**What:** Implement the complete function body inside `call_gemini(message_text, system_instruction)`.

**Why:** This is the only missing piece. Everything else (imports, constants, error class, tracing decorator) is already in place.

**How:** 
- Add the `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Track start time for duration calculation
- Create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with `MODEL_NAME`, `message_text`, and `types.GenerateContentConfig(system_instruction=system_instruction)`
- Extract reply text from `response.text` (or "" if none)
- Extract token counts from `response.usage_metadata` and map to dict with `input_tokens`, `output_tokens`, `total_tokens`
- Calculate duration from start time
- Return the dict with all three fields
- If all retries fail, tenacity will raise the last exception; wrap in try/except to catch and raise `GeminiAPIError` with descriptive message

**Lines changed:** Approximately 20-25 lines inside the function body only.

## Files That Will Not Change

- `handler.py` - Already handles `GeminiAPIError` and formats the response
- `main.py` - Already sets up the FastAPI server and routes
- `ask.py` - Already provides the CLI interface
- `check.py` - Already has all validation checks
- `ui/` - The chat page UI is complete
- `tests/test_module1.py` - Locked test file
- `pyproject.toml` - Library versions are locked
- `.env` - Keys stay there, never touched by code changes

## Tests to Write

No new test files needed. The locked tests in `tests/test_module1.py` cover all requirements:
- `test_it_returns_the_answer` - verifies reply field
- `test_it_returns_the_real_token_counts` - verifies token counts from response
- `test_it_sends_the_question_and_the_instruction` - verifies correct API call
- `test_it_reports_how_long_the_call_took` - verifies duration field
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit and GeminiAPIError

The student can add extra tests in a new file if desired, but it's not required for this module.

## Testing Approach

1. **Unit tests first:** Run `uv run pytest tests/test_module1.py` to verify the implementation works with the fake Gemini client
2. **CLI test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real Gemini API
3. **Full validation:** Run `uv run check.py` to verify all integration points work
4. **Key safety check:** Verify no keys leaked before commit

## What This Module Will Not Do

- **No conversation history:** Module 1 sends only the current message. History handling comes in Module 3.
- **No image support:** Already handled by `handler.py` with a polite refusal message.
- **No streaming:** The desk waits for the complete response before showing it.
- **No prompt engineering:** Uses the simple system instruction from `handler.py`.
- **No custom error messages per exception type:** All failures after 3 attempts get the same `GeminiAPIError`.

## Summary

This is a one-file, one-function change. Fill in `call_gemini()` with retry logic, Gemini API call, and response parsing. The locked tests define the exact contract, and the existing handler integrates it into the desk.
