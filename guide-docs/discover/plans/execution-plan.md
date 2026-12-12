# Module 1 Execution Plan

## What changes

| File | Action |
|---|---|
| `gemini_client.py` | Fill the body of `call_gemini()`. Nothing else in the file changes. |

No other file is added or modified.

## Order of work

1. **Write the function body** inside `call_gemini()` in `gemini_client.py`:
   - Record the start time with `time.time()`.
   - Define a small inner function `_call()` that creates the `genai.Client`, calls `generate_content`, and returns the response.
   - Wrap `_call` with tenacity's `retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` at call time (not as a decorator on `call_gemini`), so `@traceable` still wraps the whole operation.
   - On total failure tenacity raises its own `RetryError`; catch it and raise `GeminiAPIError` with a short message.
   - Read `reply` from `response.text` (default `""`).
   - Read token counts from `response.usage_metadata`: `prompt_token_count → input_tokens`, `candidates_token_count → output_tokens`, `total_token_count → total_tokens`.
   - Compute `duration = time.time() - start`.
   - Return the dict.

2. **Run the tests** — `uv run pytest tests/test_module1.py` — and confirm all 6 non-live tests pass, live test skipped.

3. **Run `uv run ask.py "What is FinnacleDesk?" --as E012`** and confirm the reply and token counts above zero appear.

4. **Run `uv run check.py`** and confirm every line is PASS.

## What this plan does not do

- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`.
- No new dependencies added to `pyproject.toml`.
- No conversation history, image handling, or caching — those are future modules.
