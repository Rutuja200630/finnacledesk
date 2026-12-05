# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Fill in the body of the `call_gemini()` function

**Current state:** Function raises `NotImplementedError("Module 1: fill in call_gemini()")`

**After changes:**
- Create an inner function `_make_api_call()` decorated with `@retry` from tenacity
- Inside inner function: create Gemini client, call `generate_content()`, return response
- Outer function: track start time, call inner function, calculate duration
- Extract reply text from response (empty string if None)
- Map token counts from `usage_metadata` to our return dict format
- Return dict with `reply`, `usage_metadata`, and `duration` fields
- If retries exhausted, catch tenacity's exception and raise `GeminiAPIError`

**Lines affected:** Approximately lines 32-34 (the function body only)

**What stays unchanged:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

## Tests to Write

**No new test files needed.** The existing `tests/test_module1.py` contains all necessary tests:
- `test_it_returns_the_answer()` - verifies reply text
- `test_it_returns_the_real_token_counts()` - verifies token mapping
- `test_it_sends_the_question_and_the_instruction()` - verifies API call parameters
- `test_it_reports_how_long_the_call_took()` - verifies duration field
- `test_a_failure_is_retried()` - verifies retry on first failure
- `test_it_gives_up_after_three_attempts()` - verifies 3 attempts max
- `test_live_gemini_answers()` - live test with real API (runs only with RUN_LIVE=1)

All tests use a `FakeClient` that simulates Gemini's behavior, so no API key is needed for unit tests.

## What I Will NOT Do

1. **Not modify any given files:** No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, or `pyproject.toml`

2. **Not modify the locked test file:** `tests/test_module1.py` remains unchanged - it's the contract our code must satisfy

3. **Not change imports or structure in `gemini_client.py`:** Keep all existing imports, constants, and the `@traceable` decorator exactly as given

4. **Not add logging for the API key:** The key is read from environment and passed directly to the client - never logged or printed

5. **Not add extra error handling beyond retries:** The retry logic handles all exceptions; we don't need special cases for specific error types

6. **Not modify token counts:** Return the exact values from Gemini's `usage_metadata` - no rounding, estimation, or calculation

7. **Not add extra features:** This module implements only the core `call_gemini()` function - no caching, no history handling, no image support (those come in later modules)

## Implementation Order

1. **Write the core function structure** with timing and return dict
2. **Add the inner function** with Gemini API call
3. **Add the retry decorator** to the inner function with tenacity settings
4. **Add error handling** to catch retry exhaustion and raise GeminiAPIError
5. **Test with unit tests** to verify all test cases pass
6. **Test with real API** using `ask.py` to verify end-to-end behavior
7. **Run system checks** with `check.py` to verify integration

## Why This Approach

**Inner function with @retry:** Separating the API call into an inner function keeps the timing logic clean. The outer function can track the total duration (including retries) while the inner function focuses solely on making the call and handling Gemini's response.

**Simple exception handling:** By retrying all exceptions (as your answer confirmed), we don't need complex error type checking. Tenacity handles the retry logic, and we only need to convert the final failure into a `GeminiAPIError`.

**Direct token mapping:** The token count mapping is straightforward - we read three fields from `usage_metadata` and put them into our dict with standardized names. No calculations means no chance of errors.

This is a small, focused change: about 25-30 lines of code in one function body. The tests are already written, the integration points are defined, and the requirements are clear.

