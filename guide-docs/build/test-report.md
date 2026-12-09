# Test Report - Module 1: The Gemini Call

## Unit Tests (uv run pytest tests/test_module1.py)

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Vedant\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                              
tests\test_module1.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 4.29s =========================
```

**Result:** ✓ All 6 tests passed. The live test was skipped (requires RUN_LIVE=1).

**Tests verified:**
- `test_it_returns_the_answer` - Returns reply from response
- `test_it_returns_the_real_token_counts` - Returns exact token counts from usage_metadata (not estimated)
- `test_it_sends_the_question_and_the_instruction` - Sends correct model, contents, and config
- `test_it_reports_how_long_the_call_took` - Returns duration field as number >= 0
- `test_a_failure_is_retried` - One failure is retried and succeeds on second attempt
- `test_it_gives_up_after_three_attempts` - After 3 failures, raises GeminiAPIError and made exactly 3 calls

## CLI Test (uv run python ask.py)

Command: `uv run python ask.py "Reply with just: ready" --as E012`

```json
{
  "reply": "ready",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 0.96,
      "tokens": 44
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 43,
    "output_tokens": 1,
    "total_tokens": 44,
    "seconds": 0.96
  }
}
```

**Result:** ✓ Printed a reply ("ready") with real token counts all > 0 (input: 43, output: 1, total: 44).

## Full Check (uv run python check.py)

```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================

PASS: All .env settings have values

PASS: GET / returns the chat page

PASS: GET /api/employees returns staff list

PASS: POST /api/chat returns reply, steps, usage

PASS: Gemini answers test question

PASS: LangSmith tracing is configured

PASS: handle() returns a reply

============================================================

Results: 7/7 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ Every line passed (7/7 checks).

## Chat Route Test (POST /api/chat via TestClient)

Request:
```json
{
  "message": "What does FinnacleDesk do?",
  "employee_id": "E012",
  "history": [],
  "image": null,
  "image_mime": null
}
```

Response:
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I help answer your HR, IT, and internal operational questions. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 0.68,
      "tokens": 79
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 45,
    "output_tokens": 34,
    "total_tokens": 79,
    "seconds": 0.68
  }
}
```

**Result:** ✓ Chat endpoint returns reply, steps, and usage with real token counts (45 input, 34 output, 79 total).

## Summary

All requirements met:
- ✓ Gemini returns answers with real token counts read from response
- ✓ Failed calls are retried (max 3 attempts with exponential backoff)
- ✓ After 3 failures, raises GeminiAPIError
- ✓ Handler turns GeminiAPIError into friendly user message
- ✓ All integration points work (CLI, chat endpoint, check script)
- ✓ Token counts are never estimated - always from Gemini's usage_metadata
- ✓ Duration includes retry time

The implementation is complete and verified.
