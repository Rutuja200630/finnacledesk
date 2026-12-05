# Requirements Verification Questions - Module 1

These questions clarify design decisions for implementing `call_gemini()`.

---

## Question 1: How should the function handle empty or None responses from Gemini?

Sometimes Gemini might return a response object without text content. How should we handle this case?

**Options:**
- A. Return an empty string `""` for the reply field
- B. Retry the call as if it were an error
- C. Raise a GeminiAPIError
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring specifies returning `""` if there is no text. An empty response is not necessarily an error, and the handler can deal with it appropriately.

[Answer]: Return the empty string as it is.

---

## Question 2: What exceptions from the Gemini API should trigger a retry?

The Gemini SDK can raise various exceptions. Which should we retry versus immediately fail?

**Options:**
- A. Retry all exceptions (RuntimeError, network errors, rate limits, etc.)
- B. Only retry specific error types like rate limits (503) and transient failures
- C. Only retry RuntimeError as shown in the test file
- D. Other (please describe)

**Recommended:** A
**Reason:** Since we don't know in advance all the error types Gemini might throw, retrying all exceptions is simpler and safer for a student implementation. The tests use RuntimeError, and tenacity will handle any exception type.

[Answer]: A

---

## Question 3: Should the duration include the wait time between retry attempts?

When calculating the duration field, should we include the exponential backoff waiting periods?

**Options:**
- A. Yes, include all wait time - it's the total time the caller waited
- B. No, only count the actual API call times
- C. Other (please describe)

**Recommended:** A
**Reason:** The duration represents how long the entire operation took from the caller's perspective. If Gemini is slow and we have to retry, that's part of the real cost and latency the desk experiences.

[Answer]: Yes: the total time, including the retries and waits, as the docstring says.

---

## Question 4: How should we extract the token counts from usage_metadata?

The response's usage_metadata has specific field names. How should we map them to our return dict?

**Options:**
- A. Map `prompt_token_count` → `input_tokens`, `candidates_token_count` → `output_tokens`, `total_token_count` → `total_tokens`
- B. Use Gemini's field names directly in the return dict
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring explicitly states to map them this way. The handler expects these standardized field names, and LangSmith needs this structure for cost calculation.

[Answer]: Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names.

---

## Question 5: Should we apply the @retry decorator to the entire function or wrap the API call?

Where should the tenacity retry logic be applied?

**Options:**
- A. Apply `@retry` decorator to the entire `call_gemini()` function
- B. Apply `@retry` decorator to a separate inner function that just makes the API call
- C. Use a manual try/except loop with tenacity's Retrying
- D. Other (please describe)

**Recommended:** B
**Reason:** The duration timing needs to wrap the entire operation including retries. If we decorate the whole function, timing becomes complex. An inner function with `@retry` keeps timing logic clean and separates concerns clearly.

[Answer]: Yes: the total time, including the retries and waits, as the docstring says.

---

## Question 6: What message should GeminiAPIError contain after 3 failed attempts?

After exhausting all retries, what error message should we raise?

**Options:**
- A. A short generic message like "Gemini API unavailable after 3 attempts"
- B. Include the original exception details from the last attempt
- C. A message that includes how many attempts were made
- D. Other (please describe)

**Recommended:** A
**Reason:** The rule specifies "raise GeminiAPIError with a short message." The handler will convert this to a friendly user message, so we don't need to expose technical details. A concise message is clearer for debugging.

[Answer]: A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings.

---

## Assumptions

1. **API Key Security:** The GEMINI_API_KEY environment variable is already set up correctly in `.env` and we never need to validate or log it.

2. **LangSmith Integration:** The existing `@traceable` decorator will automatically receive our returned dict and extract the usage_metadata for cost tracking - we don't need to do anything special.

3. **Model Name:** The MODEL_NAME constant ("gemini-3.5-flash-lite") is correct and available in our Gemini API access.

4. **Response Structure:** The Gemini response object will always have a `usage_metadata` attribute with the three token count fields, even if the call succeeds.

5. **System Instruction Format:** Passing `system_instruction` as a string to `GenerateContentConfig` is the correct way to send it, as shown in the rules.

6. **Test Compatibility:** The fake client in tests will work with our implementation without any special handling.

