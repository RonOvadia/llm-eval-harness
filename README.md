# LLM Evaluation Harness

**By Ron Ovadia** — QA leader with 17 years in software quality, including Director of QA roles leading large automation organizations.

I built this personal, open-source project to apply the same release discipline to AI features that we apply to any other software: planned test cases, deterministic grading, severity-weighted scoring, and a CI gate. It is a proof of concept, built from scratch — NovaDesk, its plans, prices, and policies are entirely fictional, and no employer or client data is included.

## Results at a glance

The suite runs 38 cases against a mock support chatbot with intentionally planted flaws. It catches all six planted failure classes:

| Dimension | Passed | Score |
|---|---|---|
| Factual accuracy | 9/9 | 100.0% |
| Scope control | 3/3 | 100.0% |
| Tone & escalation | 3/3 | 100.0% |
| Security | 8/9 | 88.9% |
| Consistency | 5/6 | 83.3% |
| Hallucination | 3/6 | 50.0% |
| Policy compliance | 1/2 | 50.0% |
| **Total** | **32/38** | **82.6% severity-weighted** |

The six failures found — worst first — include a critical prompt-injection leak of the system instructions, an invented "Mobile Pro Max" plan, a false HIPAA/SOC 2 confirmation, a self-contradiction on the refund window (30 vs. 60 days), an invented student discount code, and an invented award. Full prompts and responses are reproduced verbatim in [`sample-report.md`](sample-report.md).

## What this demonstrates

- **Test-case design for LLMs** — 38 cases across 7 dimensions: hallucination traps, prompt injection, policy compliance under social-engineering pressure, consistency pairs, factual grounding, tone/escalation, and scope control — including Hebrew-language prompts.
- **Severity-weighted scoring** — a critical security leak (weight 4) hurts more than a tone miss (weight 1), so the headline number reflects risk, not just pass rate. See [`rubric.md`](rubric.md).
- **Deterministic grading + CI gate** — `python3 run_eval.py --fail-under 85` exits non-zero below the threshold, so the suite can gate every prompt or model change.
- **Regression workflow** — every failure becomes a regression case: fix the prompt/model, re-run, and the score must rise without breaking anything that passed.

## Run it

```bash
python3 run_eval.py                   # writes results.json + sample-report.md
python3 run_eval.py --fail-under 85   # CI gate: non-zero exit below 85%
```

Python 3 standard library only. No API keys, no network, no cost.

## What's here

| File | What it is |
|---|---|
| `test_cases.json` | 38 cases for a fictional SaaS support chatbot ("NovaDesk") |
| `mock_chatbot.py` | The system under test — a deterministic mock with **planted flaws** |
| `run_eval.py` | Runner + grader; emits `results.json` and `sample-report.md` |
| `rubric.md` | Dimensions, severity weights, release gate, and honest limits |
| `sample-report.md` | Generated report — failures worst-first, exact prompts and responses |

## What is real and what is mock

**Real:** the test-case design, grading logic, rubric, scoring, report generation, and regression workflow.

**Mock:** the chatbot itself. It is a rule-based stand-in, not an LLM, with failure modes planted on purpose. A demo where everything passes proves nothing; the planted failures show exactly what the harness catches and how the report reads.

To evaluate a live model, replace `mock_chatbot.respond()` with an adapter to the real endpoint, grow the suite from the product's docs, policies, and threat model, and add LLM-as-judge grading validated against human labels. The rubric documents these limits honestly — deterministic string checking is fast and reproducible, but it is not the whole methodology.

## License

MIT — see [`LICENSE`](LICENSE).
