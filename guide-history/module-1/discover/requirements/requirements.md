# Module 1 Requirements — `call_gemini()`

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can ask Gemini a question and get a reply, with real token counts and reliable retries.

---

## Functional requirements

### FR-1 — Make a Gemini call and return the reply
`call_gemini` must call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
It must return a dict with:
- `reply`: the answer text from the response (`""` if the response has no text).
- `usage_metadata`: `{"input_tokens": <prompt_token_count>, "output_tokens": <candidates_token_count>, "total_tokens": <total_token_count>}`, read from `response.usage_metadata`. Never estimated or invented.
- `duration`: total wall-clock seconds the call took (a float ≥ 0), including any retry waits.

**Tested by:** `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_sends_the_question_and_the_instruction`, `test_it_reports_how_long_the_call_took`.

### FR-2 — Retry up to 3 attempts on any failure
If `generate_content` raises any `Exception`, the function must try again. It may try at most 3 times in total (not 3 retries on top of the first attempt). The wait between attempts must grow: tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. After 3 failures it must raise `GeminiAPIError` with a short message.

Tenacity is applied inside the function body (not as an extra decorator on `call_gemini`), so `@traceable` wraps the whole operation including retries.

**Tested by:** `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.

---

## Guardrails — what must never happen

| Rule | How the code enforces it |
|---|---|
| The API key must never be printed, logged, or written to any file. | The key is read only via `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client`. It is never stored in a variable that is logged or returned. |
| Token counts must never be invented. | They are read from `response.usage_metadata` only. No fallback arithmetic. |
| The `@traceable` decorator and all given imports must stay unchanged. | Only the function body changes; nothing above the `def` line is touched. |
| No other file changes. | `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are not modified. |

---

## How each requirement will be tested

| Requirement | Test | Method |
|---|---|---|
| FR-1: reply text | `test_it_returns_the_answer` | FakeClient returns `"Hello from Gemini."` |
| FR-1: real token counts | `test_it_returns_the_real_token_counts` | FakeClient sets `prompt_token_count=12, candidates_token_count=5, total_token_count=17` |
| FR-1: correct arguments | `test_it_sends_the_question_and_the_instruction` | Checks `client.calls[0]` for `model`, `contents`, `config.system_instruction` |
| FR-1: duration ≥ 0 | `test_it_reports_how_long_the_call_took` | Checks `isinstance(duration, (int, float)) and duration >= 0` |
| FR-2: retry on failure | `test_a_failure_is_retried` | FakeClient plan: `[RuntimeError, "ok"]`; asserts 2 calls and correct reply |
| FR-2: give up after 3 | `test_it_gives_up_after_three_attempts` | FakeClient plan: 5 × `RuntimeError`; asserts `GeminiAPIError` and exactly 3 calls |
| FR-1 live: real Gemini | `test_live_gemini_answers` (skipped unless `RUN_LIVE=1`) | Calls real API; asserts non-empty reply and `total_tokens > 0` |
