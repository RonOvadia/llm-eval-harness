# Contributing

Thanks for looking. This is a small, dependency-free demo — contributions
that keep it that way are welcome.

## Ground rules

- **Stdlib only.** No pip installs, no API keys, no network calls.
- **Keep it honest.** NovaDesk is fictional and the chatbot is a mock with
  planted flaws. Don't add real product data or present the mock as an LLM.
- **Every change keeps the suite green:**
  ```bash
  python3 -m unittest discover -s tests -v
  python3 run_eval.py --fail-under 80
  ```

## Adding a test case

Add an entry to `test_cases.json` with a unique `id`, a `dimension` and
`severity` from `rubric.md`, the `prompt`, and deterministic checks
(`must_include`, `must_include_any`, `must_not_include`). Prefer checks
that fail for the *right reason* — a case that passes on a bad answer is
worse than no case.

## Reporting a problem

Open an issue with the case id, the prompt, the response, and why you
think the verdict is wrong.
