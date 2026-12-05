# Requirements - Module 1: Gemini API Call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send user messages to Google's Gemini API and return the response with accurate token usage data for cost tracking.

## Functional Requirements

### FR1: Send message to Gemini and return response
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` ("gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (desk's personality)
- Return a dict with three fields: `reply`, `usage_metadata`, and `duration`
- **Test:** `test_it_returns_the_answer()` verifies the reply text is returned
- **Test:** `test_it_sends_the_question_and_the_instruction()` verifies correct parameters are sent

### FR2: Extract and map real token counts
- Read token counts from the response's `usage_metadata` object:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- Never estimate or invent these numbers - LangSmith cost calculation depends on accuracy
- **Test:** `test_it_returns_the_real_token_counts()` verifies the exact mapping with values 12, 5, 17

### FR3: Measure call duration including retries
- Track the total time from when the function starts until it returns
- Include all retry attempts and exponential backoff wait times
- Return duration in seconds as a float
- **Test:** `test_it_reports_how_long_the_call_took()` verifies duration is a non-negative number

### FR4: Retry failed calls with exponential backoff
- If a call fails with any exception, retry automatically
- Maximum 3 attempts total (initial call + 2 retries)
- Wait between retries grows exponentially: `wait_exponential(multiplier=1, min=1, max=4)`
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)`
- **Test:** `test_a_failure_is_retried()` verifies a single failure triggers one retry
- **Test:** `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts, then raises error

### FR5: Raise GeminiAPIError after exhausting retries
- If all 3 attempts fail, raise `GeminiAPIError` with a short message
- Example message: "Failed to reach Gemini after 3 attempts"
- The handler converts this to a user-friendly message
- **Test:** `test_it_gives_up_after_three_attempts()` verifies GeminiAPIError is raised

### FR6: Handle empty responses gracefully
- If Gemini returns a response without text, return `""` for the reply field
- This is not an error - return normally with the token counts
- **Test:** Integration test through `uv run ask.py` will verify end-to-end behavior

## Guardrails

### G1: API Key Security
**What must never happen:** The GEMINI_API_KEY must never be printed, logged, or written to any file.

**How code enforces it:**
- Key is read once from environment variable using `os.getenv("GEMINI_API_KEY")`
- No logging statements print the key value
- Key is passed directly to the Gemini client, never stored in a variable we could accidentally print
- The existing logging configuration filters out sensitive HTTP details

**Test:** Manual verification during Finish stage - grep staged files for key patterns

### G2: Accurate Token Reporting
**What must never happen:** Token counts must never be estimated, rounded, or made up.

**How code enforces it:**
- Token counts come directly from `response.usage_metadata` fields
- No calculations or transformations applied to the values
- The `@traceable` decorator receives the raw usage_metadata dict
- Tests verify exact token values (12, 5, 17) with assertion message warning against making them up

**Test:** `test_it_returns_the_real_token_counts()` with exact value assertions

### G3: Preserve Existing Integration Points
**What must never happen:** The `@traceable` decorator, library versions, or other given files must not be modified.

**How code enforces it:**
- Only the body of `call_gemini()` is implemented
- The `@traceable` line above the function remains untouched
- No changes to `pyproject.toml`, `handler.py`, `main.py`, `ask.py`, `check.py`, or test files
- Function signature matches the docstring exactly

**Test:** Code review during execution plan stage, verified in final git diff

## Success Criteria

The implementation is complete when:

1. **All unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped)
2. **CLI works with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with token counts > 0
3. **All system checks pass:** `uv run check.py` shows PASS for all 7 checks
4. **No keys in staged files:** Key grep command returns no matches

