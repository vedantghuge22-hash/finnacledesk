# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send questions to Google's Gemini AI and get answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini with question and instruction
`call_gemini()` creates a Gemini client using the API key from the environment (`GEMINI_API_KEY`), then calls `generate_content()` with:
- The model name from `MODEL_NAME` constant
- The user's message text as `contents`
- The system instruction wrapped in `types.GenerateContentConfig`

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` verifies the correct model, contents, and config are passed.

### FR2: Return answer with real token counts
The function returns a dict with `reply` (the answer text or empty string), `usage_metadata` (a dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `prompt_token_count`, `candidates_token_count`, and `total_token_count`), and `duration` (total seconds including retries).

Token counts must come from Gemini's response, never estimated or invented. LangSmith reads these for cost calculation.

**Test:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, and `test_it_reports_how_long_the_call_took` verify all three fields.

### FR3: Retry failed calls with exponential backoff
If `generate_content()` raises any exception, retry the call. Make at most 3 attempts total, waiting 1 second then 2 seconds between attempts. After 3 failures, raise `GeminiAPIError` with a short message. Use tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` verifies a failure is retried. `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` after 3 failures.

## Guardrails

### G1: API key stays in .env
The API key is read from `GEMINI_API_KEY` environment variable only. Never printed, logged, or written to files.

**Enforcement:** Code uses `os.getenv("GEMINI_API_KEY")` only. At Finish stage, the key check command verifies no keys leaked to staged files.

### G2: Preserve tracing setup
The `@traceable` line above `call_gemini()` remains unchanged so LangSmith can read `usage_metadata` from the returned dict.

**Enforcement:** Code review confirms @traceable line unchanged and returned dict includes proper `usage_metadata`.

### G3: Use exact library versions
Library versions in `pyproject.toml` are locked and unchanged.

**Enforcement:** Code review verifies `pyproject.toml` unchanged.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module1.py` - all tests pass (live test skipped without RUN_LIVE=1)
2. **CLI test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` - prints a reply with usage showing real token counts > 0
3. **Full check:** Run `uv run check.py` - every check passes, including the Gemini API check and handler function check
4. **Key safety:** Run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files - prints nothing
