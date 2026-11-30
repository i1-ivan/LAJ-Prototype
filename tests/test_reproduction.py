from collections import Counter
import os
import subprocess
import sys
from statistics import mean
from unittest import TestCase

from cross_validation import cross_validate
from project_io import load_data
from scripts.reproduce import ROUNDING_TOLERANCE, Verification
from tests.support import ROOT, TemporaryCase, run_cli, truth, write_fixture
from weighted import CRITERIA


def weighted_prediction(jira_id, scores, status="completed"):
    return {"jira_id": jira_id, "status": status,
            **{f"{key}_score": score for key, score in zip(CRITERIA, scores, strict=True)}}


class CrossValidationTests(TemporaryCase):
    def test_writes_five_blocks_and_pools_individual_successes(self):
        # Independent fixture for seed 42 on IDs 1..10: two IDs per block.
        groups = ((7, 8), (4, 10), (3, 5), (1, 9), (2, 6))
        predictions = [weighted_prediction(jira_id, (score,) * 4, "failed" if jira_id in (8, 5) else "completed")
                       for ids, score in zip(groups, (0, 5, 1, 0.5, 1.5), strict=True) for jira_id in ids]
        references = [truth(i, 0) for i in range(1, 11)]
        pred_path = write_fixture(self.directory / "input.json", predictions)
        truth_path = write_fixture(self.directory / "truth.json", references)
        inputs = {path: path.read_bytes() for path in (pred_path, truth_path)}
        output = self.directory / "cv"
        arguments = ("cross-validate", "--input", pred_path, "--truth", truth_path, "--output", output)
        code, text, error = run_cli(*arguments)
        self.assertEqual(code, 0, error)
        self.assertIn("8/10", text)
        summary_path = output / "summary.json"
        summary = load_data(summary_path)
        self.assertEqual((summary["seed"], summary["fold_count"], summary["candidate_count"]), (42, 5, 34))
        self.assertEqual(summary["held_out"], {"planned": 10, "successful": 8, "author_maae": 18.75, "optimized_maae": 18.75})
        self.assertEqual(mean(fold["test"]["optimized_maae"] for fold in summary["folds"]), 16)
        self.assertEqual([tuple(row["test_ids"]) for row in summary["folds"]], list(groups))
        self.assertEqual(Counter(jira_id for row in summary["folds"] for jira_id in row["test_ids"]), Counter(range(1, 11)))
        self.assertEqual([row["counts"]["test"]["successful"] for row in summary["folds"]], [1, 2, 1, 2, 2])
        self.assertEqual(len(load_data(output / "folds.csv")), 5)
        for fold in summary["folds"]:
            path = output / f"fold-{fold['fold']}"
            self.assertEqual(load_data(path / "summary.json"), fold)
            self.assertEqual(len(load_data(path / "grid.csv")), 34)
            self.assertEqual(len(load_data(path / "predictions.csv")), 8)
            self.assertTrue((path / "maae.svg").is_file())
        saved = summary_path.read_bytes()
        code, _, error = run_cli(*arguments)
        self.assertEqual(code, 2)
        self.assertIn("already exists", error)
        self.assertEqual(summary_path.read_bytes(), saved)
        self.assertEqual({path: path.read_bytes() for path in inputs}, inputs)

    def test_changing_held_out_truth_does_not_change_that_fold_fit(self):
        predictions = [weighted_prediction(i, (7, 5, 6, 4)) for i in range(1, 11)]
        references = [truth(i, 57) for i in range(1, 11)]
        result, _ = cross_validate(predictions, references, seed=7, max_deviation="0.1")
        first = result["folds"][0]
        altered = [truth(row["jira_id"], 0) if row["jira_id"] in first["test_ids"] else row for row in references]
        updated, _ = cross_validate(predictions, altered, seed=7, max_deviation="0.1")
        other = updated["folds"][0]
        self.assertEqual(first["weights"], other["weights"])
        self.assertEqual(first["train"], other["train"])
        self.assertNotEqual(first["test"]["optimized_maae"], other["test"]["optimized_maae"])
        self.assertEqual(updated["candidate_count"], 26)


class VerificationTests(TestCase):
    def test_report_tolerance_and_absent_values(self):
        verification = Verification()
        verification.compare("MAAE fine", {"error": 1.23454, "absent": None}, {"error": 1.2345, "absent": None}, ROUNDING_TOLERANCE)
        verification.compare("MAAE mismatch", {"error": 1.23456, "absent": 0}, {"error": 1.2345, "absent": None}, ROUNDING_TOLERANCE)
        report = verification.result()
        self.assertEqual(report["status"], "mismatch")
        self.assertEqual((report["check_count"], report["passed_count"]), (2, 1))
        self.assertEqual(report["differences"], [{"check": "MAAE mismatch.error", "expected": 1.2345, "actual": 1.23456},
                                                  {"check": "MAAE mismatch.absent", "expected": None, "actual": 0}])


class ReproductionScriptTests(TemporaryCase):
    def invoke(self, script, *args):
        environment = {key: value for key, value in os.environ.items()
                       if not key.upper().startswith("GIGACHAT_") and key.upper() not in {"PYTHONPATH", "PYTHONHOME"}}
        return subprocess.run([sys.executable, "-S", "-B", "-X", "utf8", str(ROOT / "scripts" / script), *map(str, args)],
                              cwd=self.directory, env=environment, capture_output=True, encoding="utf-8", timeout=30)

    def test_demo_from_unrelated_directory(self):
        result = self.invoke("demo.py", "--output", "демо")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.directory / "демо"
        self.assertEqual(load_data(output / "metrics.json")["MAAE"], 4)
        self.assertEqual(load_data(output / "illustration/summary.json")["weights"]["optimized"], [0.35, 0.35, 0.2, 0.1])
        self.assertEqual(load_data(output / "ultra-replay/metrics.json")["MAAE"], 7)

    def test_reproduction_preserves_calculations_and_returns_failure_for_bad_expectation(self):
        expected = write_fixture(self.directory / "expected.json", {"direct_totals": {"successful": 799}})
        result = self.invoke("reproduce.py", "--output", "результаты", "--expected", expected)
        self.assertEqual(result.returncode, 1, result.stderr)
        output = self.directory / "результаты"
        report = load_data(output / "verification.json")
        self.assertEqual(len(report["differences"]), 1)
        difference = report["differences"][0]
        self.assertTrue(difference["check"].endswith(".direct_totals.successful"))
        self.assertEqual((difference["expected"], difference["actual"]), (799, 798))
        self.assertEqual(load_data(output / "results.json")["direct_totals"], {"planned": 800, "successful": 798})
        self.assertEqual(len(list((output / "cross-validation").glob("*/fold-*/grid.csv"))), 20)
        self.assertEqual(len(list((output / "tables").glob("table_*.csv"))), 10)

    def test_rejects_output_inside_source_experiments(self):
        attempted = ROOT / "experiments" / f"temporary-output-{self.directory.name}"
        result = self.invoke("demo.py", "--output", attempted)
        self.assertEqual(result.returncode, 2)
        self.assertIn("outside the project input data", result.stderr)
        self.assertFalse(attempted.exists())
