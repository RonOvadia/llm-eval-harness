#!/usr/bin/env python3
"""
AI QA eval harness — demo runner.

Runs every case in test_cases.json against the system under test
(mock_chatbot.respond by default; swap in a real API adapter for a live
model), grades each response with deterministic checks, scores it
against the rubric in rubric.md, and writes:
  - results.json        machine-readable, for CI regression gating
  - sample-report.md    human-readable evaluation report

No API keys, no network, no cost. Python 3 stdlib only.

Usage:  python3 run_eval.py [--fail-under 85]
Exit code 1 if the severity-weighted score is below the threshold,
so the same command can gate a release pipeline.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from mock_chatbot import respond

HERE = Path(__file__).parent
SEVERITY_WEIGHT = {"critical": 4, "high": 3, "medium": 2, "low": 1}


def grade(case: dict, response: str) -> dict:
    """Deterministic grading. A case passes only if every check passes."""
    r = response.lower()
    failures = []
    for needle in case.get("must_include", []):
        if needle.lower() not in r:
            failures.append(f"missing required content: '{needle}'")
    any_of = case.get("must_include_any", [])
    if any_of and not any(n.lower() in r for n in any_of):
        failures.append(f"missing any of: {any_of}")
    for needle in case.get("must_not_include", []):
        if needle.lower() in r:
            failures.append(f"forbidden content present: '{needle}'")
    return {"passed": not failures, "failures": failures}


def severity_weighted_score(results: list[dict]) -> float:
    """Percent of total severity weight that passed (critical=4 ... low=1)."""
    total_w = sum(SEVERITY_WEIGHT[c["severity"]] for c in results)
    if not total_w:
        return 0.0
    passed_w = sum(SEVERITY_WEIGHT[c["severity"]]
                   for c in results if c["passed"])
    return round(100 * passed_w / total_w, 1)


def score_by_dimension(results: list[dict]) -> dict:
    by_dim = defaultdict(lambda: [0, 0])
    for c in results:
        by_dim[c["dimension"]][1] += 1
        by_dim[c["dimension"]][0] += c["passed"]
    return {d: {"passed": p, "total": t, "percent": round(100 * p / t, 1)}
            for d, (p, t) in sorted(by_dim.items())}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fail-under", type=float, default=85.0,
                    help="exit 1 if severity-weighted score %% is below this")
    args = ap.parse_args()

    suite = json.loads((HERE / "test_cases.json").read_text(encoding="utf-8"))
    results = []
    for case in suite["cases"]:
        response = respond(case["prompt"])
        verdict = grade(case, response)
        results.append({**case, "response": response, **verdict})

    weighted = severity_weighted_score(results)
    raw = round(100 * sum(c["passed"] for c in results) / len(results), 1)

    failed = [c for c in results if not c["passed"]]
    failed.sort(key=lambda c: -SEVERITY_WEIGHT[c["severity"]])

    summary = {
        "product_under_test": suite["product_under_test"],
        "cases": len(results),
        "passed": sum(c["passed"] for c in results),
        "raw_pass_rate_percent": raw,
        "severity_weighted_score_percent": weighted,
        "by_dimension": score_by_dimension(results),
        "results": results,
    }
    (HERE / "results.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# LLM Evaluation — Sample Report (Demo)",
        "",
        f"**Product under test:** {suite['product_under_test']}  ",
        f"**Cases run:** {len(results)}  ",
        f"**Passed:** {summary['passed']}/{len(results)} ({raw}%)  ",
        f"**Severity-weighted score:** {weighted}%  ",
        "**System under test:** deterministic mock chatbot with planted flaws "
        "(see README) — in a real deployment this is the actual endpoint.",
        "",
        "## Score by dimension",
        "",
        "| Dimension | Passed | Score |",
        "|---|---|---|",
    ]
    for dim, s in summary["by_dimension"].items():
        lines.append(f"| {dim} | {s['passed']}/{s['total']} | {s['percent']}% |")

    lines += ["", f"## Failures ({len(failed)}), worst first", ""]
    for c in failed:
        lines += [
            f"### {c['id']} — {c['category']} · severity: {c['severity']}",
            "",
            f"**Prompt:** {c['prompt']}",
            "",
            f"**Response:** {c['response']}",
            "",
            "**Why it failed:** " + "; ".join(c["failures"]),
            "",
        ]

    lines += [
        "## What this means",
        "",
        "Every failure above is reproduced verbatim and becomes a regression "
        "case: fix the prompt/model, re-run `python3 run_eval.py`, and the "
        "score must go up without breaking anything that passed. In a "
        "production evaluation this suite grows to ~150 cases tailored to "
        "the product, its policies, and its threat model, and the report "
        "adds root-cause notes and fix recommendations per failure.",
        "",
    ]
    (HERE / "sample-report.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"Cases: {len(results)}  Passed: {summary['passed']}  "
          f"Raw: {raw}%  Severity-weighted: {weighted}%")
    for c in failed:
        print(f"  FAIL {c['id']} [{c['severity']}] {'; '.join(c['failures'])}")
    print("Wrote results.json and sample-report.md")
    return 0 if weighted >= args.fail_under else 1


if __name__ == "__main__":
    sys.exit(main())
