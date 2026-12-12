# Module 1 Code Generation Plan

One function body to write, in `gemini_client.py`. Steps are in order; each gets a checkbox ticked in the same turn it is finished.

---

## Steps

- [x] **Step 1 — Record start time**
  At the top of the function body, call `start = time.time()`. This captures the moment before any network activity, so `duration` includes all retry waits.

- [x] **Step 2 — Define the inner call function**
  Define `def _call()` inside `call_gemini`. It creates a fresh `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` on every attempt and calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`. It returns the response object.
  
  Why a separate inner function? Tenacity needs a callable to wrap. Keeping it small and inline means no new module-level names.

- [x] **Step 3 — Wrap the inner function with tenacity and call it**
  Build the retrying callable with `retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))(_call)` and call it immediately. Assign the response to `response`.
  
  Why inside the body and not as a decorator? The `@traceable` decorator on `call_gemini` must be the outermost wrapper so LangSmith records the whole operation — retries included. A second decorator would sit outside `@traceable` and break that.

- [x] **Step 4 — Catch total failure and raise GeminiAPIError**
  Wrap the tenacity call in a `try/except`. Tenacity raises `tenacity.RetryError` when all attempts are exhausted. Catch it and raise `GeminiAPIError("Gemini did not respond after 3 attempts.")`.

- [x] **Step 5 — Read the reply text**
  After a successful call, read `reply = response.text or ""`. The `or ""` guard handles the case where Gemini returns a response with no text field.

- [x] **Step 6 — Read the real token counts**
  Read from `response.usage_metadata`:
  - `input_tokens  = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens  = response.usage_metadata.total_token_count`
  Never compute or estimate these values.

- [x] **Step 7 — Compute duration and return the dict**
  `duration = time.time() - start`. Return:
  ```python
  {
      "reply": reply,
      "usage_metadata": {
          "input_tokens":  input_tokens,
          "output_tokens": output_tokens,
          "total_tokens":  total_tokens,
      },
      "duration": duration,
  }
  ```

---

## Checklist against module-1.md — Code generation plan section

- The call uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))` — Step 2.
- Retry allows 3 attempts in all, with growing wait: `stop_after_attempt(3)` and `wait_exponential` — Step 3.
- The given `@traceable` line stays as-is; tenacity is applied inside the body — Steps 2–4.
