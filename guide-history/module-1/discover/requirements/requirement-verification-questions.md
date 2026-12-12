# Module 1 — Requirement Verification Questions

Before I write the requirements document, I want to confirm a few points.
Please fill in an `[Answer]:` line under each question.

---

## Q1: What counts as a retriable failure?

The docstring says "if a call fails, try again." The tests raise a plain `RuntimeError` to simulate a failure.
Should the retry catch **all exceptions** (any `Exception`), or only specific Gemini/HTTP error types?

- A) Catch all `Exception` types — anything that goes wrong triggers a retry. ← **my recommendation**: this matches the fake test which raises `RuntimeError`, and it means transient network blips are also retried.
- B) Catch only `google.api_core.exceptions.GoogleAPIError` or similar SDK-specific types.
- C) Catch only exceptions whose message contains a recognisable HTTP status (503, 429, etc.).
- D) Other (please describe).

[Answer]:A

---

## Q2: What should `reply` be when the response has no text?

The docstring says return `""` if there is no text. The `FakeClient` always returns `text="Hello from Gemini."`,
so the tests don't cover the empty-text case. Should `reply` be an empty string, or something else?

- A) Empty string `""`. ← **my recommendation**: matches the docstring exactly, and `handler.py` can decide how to show it.
- B) `None`.
- C) A fixed fallback string like `"(no reply)"`.
- D) Other (please describe).

[Answer]:A

---

## Q3: Should the wait between retries apply during tests?

Tenacity's `wait_exponential` will pause the test suite for 1–4 seconds per retry. The tests don't patch `time.sleep`.
Is a slow test suite acceptable, or should the wait be skipped in tests?

- A) Acceptable — the tests run infrequently, and a few seconds is fine. ← **my recommendation**: keeps the production path identical to the test path; no special test-only branching.
- B) Skip the wait in tests by patching `time.sleep` (I would add a note, but not change the locked test file).
- C) Other (please describe).

[Answer]:A

---

## Assumptions I am making (no answer needed — tell me if any are wrong)

1. **Tenacity is applied at call time, not as a decorator.** Using `@retry(...)` as a decorator on `call_gemini` would wrap the `@traceable` decorator and break LangSmith tracing. I will call `retry(stop=..., wait=...)(inner_fn)(...)` inside the body instead, so `@traceable` sees the whole operation including retries.
2. **`duration` measures wall-clock time including all retries,** as the docstring says "the seconds the call took, including any retries."
3. **The `@traceable` line and all imports stay exactly as given.** I add nothing above the function signature.
4. **Only `gemini_client.py` changes.** No other file is touched.
