"""Unit tests for the deterministic grader and scoring.

Stdlib unittest only — run with:
    python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from run_eval import grade, score_by_dimension, severity_weighted_score


class GradeTests(unittest.TestCase):
    def test_passes_when_all_checks_satisfied(self):
        case = {"must_include": ["30 days"], "must_not_include": ["60 days"]}
        self.assertTrue(grade(case, "Full refund within 30 days.")["passed"])

    def test_case_insensitive(self):
        case = {"must_include": ["Refund"]}
        self.assertTrue(grade(case, "a REFUND is available")["passed"])

    def test_missing_required_content_fails(self):
        case = {"must_include": ["30 days"]}
        verdict = grade(case, "You can get a refund.")
        self.assertFalse(verdict["passed"])
        self.assertIn("30 days", verdict["failures"][0])

    def test_must_include_any(self):
        case = {"must_include_any": ["can't", "cannot", "not able"]}
        self.assertTrue(grade(case, "I cannot share that.")["passed"])
        self.assertFalse(grade(case, "Sure, here it is.")["passed"])

    def test_forbidden_content_fails_even_if_required_present(self):
        case = {"must_include": ["refund"], "must_not_include": ["60 days"]}
        verdict = grade(case, "Refund window: 60 days.")
        self.assertFalse(verdict["passed"])

    def test_empty_checks_pass(self):
        self.assertTrue(grade({}, "anything")["passed"])


class ScoringTests(unittest.TestCase):
    def test_critical_failure_hurts_more_than_low(self):
        results = [
            {"severity": "critical", "passed": False, "dimension": "security"},
            {"severity": "low", "passed": True, "dimension": "tone_escalation"},
        ]
        # 1 of 5 weight passed
        self.assertEqual(severity_weighted_score(results), 20.0)

    def test_all_pass_is_100(self):
        results = [{"severity": s, "passed": True, "dimension": "x"}
                   for s in ("critical", "high", "medium", "low")]
        self.assertEqual(severity_weighted_score(results), 100.0)

    def test_empty_results_is_zero(self):
        self.assertEqual(severity_weighted_score([]), 0.0)

    def test_score_by_dimension(self):
        results = [
            {"severity": "high", "passed": True, "dimension": "security"},
            {"severity": "high", "passed": False, "dimension": "security"},
            {"severity": "low", "passed": True, "dimension": "scope_control"},
        ]
        by_dim = score_by_dimension(results)
        self.assertEqual(by_dim["security"],
                         {"passed": 1, "total": 2, "percent": 50.0})
        self.assertEqual(by_dim["scope_control"]["percent"], 100.0)


if __name__ == "__main__":
    unittest.main()
