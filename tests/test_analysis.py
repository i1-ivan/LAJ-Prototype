from analysis import calculate_costs, calculate_metrics, load_data
from evaluator import save_results
from tests.support import ROOT, TemporaryCase, prediction, recorded_attempt, run_cli, truth


class MetricTests(TemporaryCase):
    def test_demo_metrics_using_saved_input(self):
        data = ROOT / "data"
        actual = calculate_metrics(load_data(data / "demo_predictions.csv"), load_data(data / "demo_truth.csv"))
        self.assertEqual(actual, {"evaluations": 5, "successful": 5, "failed": 0, "success_rate": 100,
                                  "MAAE": 4, "APS": 96, "PMR": 40, "CMR": 80, "ECR@1": 80, "mean_attempts": 1.2})

    def test_perfect_scores(self):
        solved = [prediction(1, 0), prediction(2, 100)]
        metrics = calculate_metrics(solved, [truth(1, 0), truth(2, 100)])
        self.assertEqual((metrics["MAAE"], metrics["APS"], metrics["PMR"], metrics["CMR"]), (0, 100, 100, 100))

    def test_failure_and_coverage_boundary_use_different_denominators(self):
        results = [prediction(1, 95), prediction(2, 95, 2), prediction(3, 94), prediction(4, None, 3, "failed")]
        metrics = calculate_metrics(results, [truth(i, score) for i, score in enumerate((95, 90, 100, 99), 1)])
        self.assertEqual(metrics, {"evaluations": 4, "successful": 3, "failed": 1, "success_rate": 75,
                                   "MAAE": 3.6667, "APS": 96.3333, "PMR": 33.3333, "CMR": 66.6667,
                                   "ECR@1": 50, "mean_attempts": 1.75})

    def test_no_success_leaves_accuracy_undefined(self):
        results = [prediction(1, None, 3, "failed"), prediction(2, None, 1, "failed")]
        metrics = calculate_metrics(results, [truth(1, 70), truth(2, 90)])
        self.assertEqual([metrics[k] for k in ("MAAE", "APS", "PMR", "CMR")], [None] * 4)
        self.assertEqual([metrics[k] for k in ("successful", "success_rate", "ECR@1", "mean_attempts")], [0, 0, 0, 2])

    def test_rejects_duplicate_records_and_missing_reference(self):
        row = prediction(1, 95)
        reference = truth(1, 95)
        for predictions, references, message in (([row, dict(row, jira_id="1")], [reference], "predictions.*duplicate.*1"),
                                                   ([row], [reference, dict(reference, jira_id="1")], "ground truth.*duplicate.*1"),
                                                   ([row], [truth(2, 95)], "Jira ID 1.*No reference")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                calculate_metrics(predictions, references)

    def test_reports_invalid_percentages_for_both_input_types(self):
        for score in (None, False, "", "not numeric", -1, 101, float("nan"), float("inf")):
            with self.subTest(score=score):
                with self.assertRaisesRegex(ValueError, "predictions.*Jira ID 1.*coverage_percentage"):
                    calculate_metrics([prediction(1, score)], [truth(1, 50)])
                with self.assertRaisesRegex(ValueError, "ground truth.*Jira ID 1.*coverage_percentage"):
                    calculate_metrics([prediction(1, 50)], [truth(1, score)])

    def test_metrics_match_for_equivalent_csv_and_json(self):
        stem = self.directory / "results"
        save_results([prediction(1, 50), prediction(2, None, 2, "failed")], stem)
        expected = [truth(1, 55), truth(2, 90)]
        results = [calculate_metrics(load_data(stem.with_suffix(extension)), expected) for extension in (".csv", ".json")]
        self.assertEqual(results[0], results[1])
        self.assertEqual((results[0]["MAAE"], results[0]["CMR"], results[0]["successful"]), (5, 100, 1))


class CostTests(TemporaryCase):
    def test_full_attempt_log_includes_every_attempt_once(self):
        rows = [dict(prediction(1, 50, 2), prompt_tokens=11, completion_tokens=7, attempts_log=[
            recorded_attempt(1, "reply", prompt_tokens=3, completion_tokens=2),
            recorded_attempt(2, "reply", prompt_tokens=11, completion_tokens=7),
        ]), dict(prediction(2, 60), prompt_tokens=4, completion_tokens=1)]
        metrics = calculate_metrics(rows, [truth(1, 50), truth(2, 60)])
        cost = calculate_costs(rows, metrics, 2, 3)
        self.assertTrue(cost["token_usage_complete"])
        self.assertEqual((cost["known_prompt_tokens"], cost["known_completion_tokens"]), (18, 10))
        self.assertEqual((cost["cost_nominal"], cost["cost_adjusted"]), (0.033, 0.066))

    def test_reports_incomplete_usage_for_legacy_counts_and_truncated_logs(self):
        base = dict(prediction(1, 50, 2), prompt_tokens=5, completion_tokens=3)
        metrics = calculate_metrics([base], [truth(1, 50)])
        for fields in ({}, {"attempts_log": [recorded_attempt(1, None, prompt_tokens=None, completion_tokens=None)]},
                       {"source_total_attempts": 3, "attempts_log": [recorded_attempt(1, "reply"), recorded_attempt(2, "reply")]}):
            with self.subTest(fields=fields):
                cost = calculate_costs([dict(base, **fields)], metrics, 2, 3)
                self.assertFalse(cost["token_usage_complete"])
                self.assertEqual(cost["evaluations_with_incomplete_token_usage"], 1)
                self.assertIsNone(cost["cost_nominal"])
                self.assertIsNone(cost["cost_adjusted"])

    def test_cost_without_a_successful_evaluation(self):
        rows = [dict(prediction(1, None, 1, "failed"), prompt_tokens=15, completion_tokens=8)]
        cost = calculate_costs(rows, calculate_metrics(rows, [truth(1, 50)]), 2, 3)
        self.assertTrue(cost["token_usage_complete"])
        self.assertEqual(cost["cost_nominal"], 0.054)
        self.assertTrue(all(cost[key] is None for key in ("cost_adjusted", "value_nominal", "value_adjusted")))

    def test_cli_produces_no_pricing_with_unset_rates(self):
        data = ROOT / "data"
        output = self.directory / "metrics.json"
        args = ("analyze", "--input", data / "demo_predictions.csv", "--truth", data / "demo_truth.csv", "--output", output)
        code, _, error = run_cli(*args, "--input-rate", "2")
        self.assertEqual(code, 2)
        self.assertIn("Both token rates are required", error)
        self.assertFalse(output.exists())
        code, _, error = run_cli(*args)
        self.assertEqual(code, 0, error)
        self.assertFalse(any(key.startswith(("cost_", "value_")) for key in load_data(output)))
