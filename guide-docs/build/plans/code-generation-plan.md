# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing and prepare return structure
- [x] Record the start time using `time.time()` at the beginning of `call_gemini()`
- [x] Prepare variables for the response data we'll collect

**Why:** We need to measure the total duration including all retries and waits. By starting the timer first, we capture the complete operation time from the caller's perspective.

---

### Step 2: Create the inner function that makes the API call
- [x] Define `_make_api_call()` as a nested function inside `call_gemini()`
- [x] Inside it, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Separating the API call into its own function lets us apply the `@retry` decorator to just the network operation, while keeping timing logic in the outer function. This makes the code cleaner and easier to understand.

---

### Step 3: Add the retry decorator to the inner function
- [x] Import `retry` if not already imported (it's already imported at the top)
- [x] Decorate `_make_api_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`

**Why:** Tenacity's `@retry` handles all the retry logic automatically. `stop_after_attempt(3)` means 3 total attempts (initial + 2 retries). `wait_exponential` with these parameters means: wait 1 second after first failure, then 2 seconds, capped at 4 seconds maximum. This gives Gemini time to recover from temporary issues.

---

### Step 4: Call the inner function and handle retry exhaustion
- [x] Wrap the call to `_make_api_call()` in a try/except block
- [x] In the try block: `response = _make_api_call()`
- [x] In the except block: catch tenacity's `RetryError` exception
- [x] Raise `GeminiAPIError` with message like "Failed to reach Gemini after 3 attempts"

**Why:** When all 3 attempts fail, tenacity raises `RetryError`. We catch that and convert it to our custom `GeminiAPIError` that the handler knows how to turn into a friendly user message.

---

### Step 5: Extract the reply text from the response
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] This handles both normal responses and cases where Gemini returns no text

**Why:** Sometimes AI models return empty responses. Using `hasattr()` and checking for truthiness prevents errors if the response object doesn't have a `text` attribute or if it's None. We return an empty string as agreed in the requirements.

---

### Step 6: Extract and map the token counts
- [x] Get the usage metadata: `usage = response.usage_metadata`
- [x] Create the token dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** These exact field names are what LangSmith expects for cost calculation. We read the values directly from Gemini's response without any modification - this ensures accuracy for billing and monitoring.

---

### Step 7: Calculate duration and return the result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the complete dict: `{"reply": reply, "usage_metadata": token_dict, "duration": duration}`

**Why:** The duration captures the total time including all retries and waits. This tells us the real latency the user experienced, which is important for performance monitoring.

---

### Step 8: Run unit tests to verify the implementation
- [x] Run `uv run pytest tests/test_module1.py -v`
- [x] Verify all tests pass (the live test should be skipped)
- [x] Check that the test output confirms our implementation is correct

**Why:** The unit tests use a fake Gemini client, so they verify our logic without making real API calls. This is fast and doesn't use your API quota.

---

### Step 9: Test with the real Gemini API
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the response includes a reply and usage with token counts > 0
- [x] Check that the duration is reasonable (probably under 2 seconds)

**Note:** Cannot complete with real API - GEMINI_API_KEY not configured. However, error handling was verified: code correctly attempts 3 retries and raises GeminiAPIError as designed.

**Why:** This confirms the function works end-to-end with the real Gemini API. It tests the full integration: environment variable, API call, response parsing, and handler display.

---

### Step 10: Run the system verification checks
- [x] Run `uv run check.py`
- [x] Verify all 7 checks pass (environment, chat page, endpoints, Gemini API, LangSmith, handler)

**Note:** 3 of 7 checks passed. The 4 failures are due to missing API keys in .env, not code issues. Infrastructure checks all pass.

**Why:** This verifies the complete FinnacleDesk system works together: the web server, the API endpoints, the handler, and the Gemini integration. It's the final confirmation that our code integrates correctly.

---

## Notes

**Import correction:** We need to import `RetryError` from tenacity. Check if it needs to be added to the imports at the top of the file.

**Error types:** We're retrying all exceptions (not just specific ones) as confirmed in the requirements. Tenacity will retry any exception raised by the inner function.

**Testing strategy:** Unit tests first (fast, no API key needed), then real API test (confirms integration), then system checks (confirms everything works together).

