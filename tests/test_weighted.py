import csv
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from analysis import calculate_metrics, load_data
from evaluator import evaluate, extract_jira_id, generate_prompt, parse_response, save_results
from replay import replay_row
from tests.support import weighted_body
from weighted import AUTHOR_WEIGHTS, CRITERIA, aggregate, criterion_scores, parse_weighted_response, rational, validate_weights
from weight_optimizer import load_split, make_split, optimize, weight_grid

STORY = {"id": 1001, "title": "Example", "description": "Retrieve a pet"}


def response(jira_id=1001, total=60):
    return {
        "gherkin_id": jira_id,
        "criteria": {key: {"score": score, "justification": "Scenario evidence"}
                     for key, score in zip(CRITERIA, (4, 6, 8, 10))},
        "coverage_percentage": total,
    }


class WeightedTests(unittest.TestCase):
    def test_prompt_and_programmatic_aggregation(self):
        prompt = generate_prompt(STORY, "Feature: Pet", "weighted")
        self.assertIn("0.4*q1 + 0.3*q2 + 0.2*q3 + 0.1*q4", prompt)
        self.assertTrue(all(key in prompt for key in CRITERIA))
        result = parse_weighted_response(json.dumps(response(total=60.01)), 1001, AUTHOR_WEIGHTS)
        self.assertEqual(result["coverage_percentage"], 60)
        self.assertEqual(result["calculation_difference"], 0.01)
        self.assertEqual(result["calculation_status"], "match")

    def test_total_is_diagnostic(self):
        for value, expected in [(61, "mismatch"), ("6.00", "mismatch"), ("60", "match"),
                                ("n/a", "invalid"), (101, "invalid"), (True, "invalid"),
                                (None, "missing")]:
            with self.subTest(value=value):
                reply = response(total=value)
                if value is None:
                    del reply["coverage_percentage"]
                result = parse_weighted_response(json.dumps(reply), 1001, AUTHOR_WEIGHTS)
                self.assertEqual(result["coverage_percentage"], 60)
                self.assertEqual(result["calculation_status"], expected)
                if expected in ("missing", "invalid"):
                    self.assertIsNone(result["calculation_difference"])
                elif value == "6.00":
                    self.assertEqual(result["model_coverage_percentage"], 6)
                    self.assertEqual(result["calculation_difference"], 54)

    def test_rejects_bad_responses(self):
        wrong_score = response()
        wrong_score["criteria"][next(iter(CRITERIA))]["score"] = True
        missing_evidence = response()
        missing_evidence["criteria"][next(iter(CRITERIA))]["justification"] = " "
        for invalid in (wrong_score, missing_evidence, response(jira_id=1002)):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                parse_weighted_response(json.dumps(invalid), 1001, AUTHOR_WEIGHTS)

    def test_weight_rules(self):
        self.assertEqual(validate_weights((0.25,) * 4), (0.25,) * 4)
        for invalid in ((0.3, 0.4, 0.2, 0.1), (0.5, 0.3, 0.2, 0), (0.4,) * 4):
            with self.assertRaises(ValueError):
                validate_weights(invalid)

    def test_external_examples_with_fake_client(self):
        root = Path(__file__).resolve().parents[1] / "external"
        stories = load_data(root / "requirements.json")
        truth = load_data(root / "ground_truth.csv")
        self.assertEqual(len(stories), 2)
        results = []
        for story in stories:
            path = root / "features" / f"jira_{story['id']}.feature"
            self.assertEqual(extract_jira_id(path.stem), story["id"])
            replies = iter([response(story["id"], 61)])
            def chat(request):
                self.assertIn(story["title"], request["messages"][1]["content"])
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(next(replies))))],
                    usage=SimpleNamespace(prompt_tokens=10, completion_tokens=20),
                    model="fake",
                )
            results.append(evaluate(SimpleNamespace(chat=chat), story, path.read_text(encoding="utf-8"),
                                    2, "weighted"))
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "external"
            save_results(results, output, weighted=True)
            as_csv = load_data(output.with_suffix(".csv"))
            self.assertEqual(calculate_metrics(as_csv, truth)["MAAE"], 37.5)
            self.assertEqual(as_csv[0]["scenario_completeness_score"], "4.0")
            self.assertEqual(as_csv[0]["scenario_completeness_justification"], "Scenario evidence")
            self.assertEqual(as_csv[0]["calculation_status"], "mismatch")
            self.assertEqual(load_data(output.with_suffix(".json"))[1]["total_attempts"], 1)

    def test_replay_chooses_first_eligible_attempt(self):
        replies = ["{", json.dumps(response(total="6")), json.dumps(response())]
        source = {"jira_id": 1001, "model": "fake", "prompt_type": "weighted",
                  "weights": AUTHOR_WEIGHTS, "total_attempts": 3,
                  "attempts_log": [{"attempt": i, "response": raw, "prompt_tokens": 2,
                                    "completion_tokens": 5} for i, raw in enumerate(replies, 1)]}
        row = replay_row(source)
        self.assertEqual((row["selected_attempt"], row["source_total_attempts"]), (2, 3))
        self.assertEqual(len(row["attempts_log"]), 2)
        self.assertEqual(row["analysis"]["calculation_status"], "mismatch")
        self.assertNotIn("validation_error", source["attempts_log"][0])
        for attempt in source["attempts_log"]:
            attempt["response"] = "{"
        row = replay_row(source)
        self.assertIsNone(row["selected_attempt"])
        self.assertEqual(row["status"], "failed")
        self.assertTrue(all("validation_error" in entry for entry in row["attempts_log"]))

    def test_legacy_prompts_and_schema(self):
        template = {"user_message": "{jira_id}|{jira_title}|{jira_description}|{gherkin_tests}|{guidelines}|{example_output}"}
        with patch("evaluator.load_original_assets", return_value=(template, "rules")), tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            example = source / "benchmark/example_outputs/benchmark_output_example.json"
            example.parent.mkdir(parents=True)
            example.write_text('{"known": "example"}', encoding="utf-8")
            with patch("evaluator.SOURCE", source):
                self.assertTrue(generate_prompt(STORY, "test").endswith("|{'known': 'example'}"))
                self.assertIn('Return exactly ONE JSON object', generate_prompt(STORY, "test", "neutral"))
            data = parse_response('{"coverage_percentage":50,"covered":[],"gaps":[],"recommendations":[]}')
            output = source / "legacy"
            save_results([{"jira_id": 1001, **data}], output)
            with output.with_suffix(".csv").open(newline="", encoding="utf-8") as file:
                self.assertEqual(next(csv.reader(file)), [
                    "jira_id", "coverage_percentage", "status", "eval_time", "prompt_tokens",
                    "completion_tokens", "total_attempts", "model",
                ])


class OptimizationTests(unittest.TestCase):
    def test_split_reproducibility_and_grid(self):
        split = make_split(range(1, 101), 42)
        self.assertEqual(split, make_split(range(100, 0, -1), 42))
        self.assertEqual((len(split["train_ids"]), len(split["test_ids"])), (70, 30))
        self.assertFalse(set(split["train_ids"]) & set(split["test_ids"]))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "split.json"
            path.write_text(json.dumps(split), encoding="utf-8")
            self.assertEqual(load_split(path), split)
        valid = {weights for weights in weight_grid(0.05)}
        brute_force = {(a, b, c, 20 - a - b - c)
                       for a in range(1, 21) for b in range(1, 21) for c in range(1, 21)
                       if a >= b >= c >= 20 - a - b - c >= 1}
        self.assertEqual({tuple(w * 20 for w in weights) for weights in valid}, brute_force)

    def test_holdout_has_no_effect_on_weights_and_csv_matches_json(self):
        split = make_split(range(1, 101), 42)
        predictions = [
            {"jira_id": i, "status": "completed", "analysis": response(i)}
            for i in range(1, 101)
        ]
        predictions[split["test_ids"][0] - 1]["status"] = "failed"
        truth = [{"jira_id": i, "coverage_percentage": 50} for i in range(1, 101)]
        report, rows, _ = optimize(predictions, truth, split, min_weight=0.05)
        csv_data = [
            {"jira_id": row["jira_id"], "status": row["status"],
             **{f"{key}_score": str(item["score"])
                for key, item in row["analysis"]["criteria"].items()}}
            for row in predictions
        ]
        self.assertEqual(report, optimize(csv_data, truth, split, min_weight=0.05)[0])
        for jira_id in split["test_ids"]:
            truth[jira_id - 1]["coverage_percentage"] = 100
        changed = optimize(predictions, truth, split, min_weight=0.05)[0]
        self.assertEqual(report["weights"], changed["weights"])
        self.assertEqual(report["train"], changed["train"])
        self.assertNotEqual(report["test"], changed["test"])
        self.assertEqual(len(rows), 99)
        self.assertEqual(report["train"]["optimized_maae"], 0)
        self.assertEqual(report["test"]["failed_ids"], [split["test_ids"][0]])


class WeightedBoundaryTests(unittest.TestCase):
    def test_author_coefficients_and_range_of_aggregation(self):
        self.assertEqual(AUTHOR_WEIGHTS, (0.4, 0.3, 0.2, 0.1))
        weights = tuple(map(rational, AUTHOR_WEIGHTS))
        self.assertEqual(sum(weights), 1)
        self.assertEqual(weights, tuple(sorted(weights, reverse=True)))
        self.assertEqual(aggregate((0,) * 4, weights), 0)
        self.assertEqual(aggregate((10,) * 4, weights), 100)

    def test_equal_scores_hold_for_different_normalized_weights(self):
        for vector in (AUTHOR_WEIGHTS, (0.25,) * 4, (0.7, 0.1, 0.1, 0.1)):
            with self.subTest(vector=vector):
                weights = tuple(map(rational, validate_weights(vector)))
                self.assertEqual(aggregate(criterion_scores((6.25,) * 4), weights), Fraction(125, 2))

    def test_fractional_scores_and_model_total(self):
        payload = weighted_body(scores=(8.5, 6.25, 4.125, 2.75), reported=63.75)
        parsed = parse_weighted_response(json.dumps(payload), 1001, AUTHOR_WEIGHTS)
        self.assertEqual(parsed["coverage_percentage"], 63.75)
        self.assertEqual(parsed["calculation_status"], "match")
        self.assertEqual(parsed["criteria"]["http_semantics"]["score"], 4.125)

    def test_invalid_numeric_criterion_scores(self):
        for score in (-0.1, 10.1, True, float("nan"), float("inf"), float("-inf"), "5", None):
            with self.subTest(score=score), self.assertRaises(ValueError):
                payload = weighted_body(scores=(score, 6, 8, 10))
                parse_weighted_response(json.dumps(payload), 1001, AUTHOR_WEIGHTS)

    def test_rejects_negative_and_nonfinite_weights(self):
        for weight in (-0.1, float("nan"), float("inf"), True):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                validate_weights((0.5, 0.3, 0.2, weight))

    def test_requires_exact_criterion_keys_and_textual_justification(self):
        for defect in ("missing criterion", "extra criterion", "missing justification", "numeric justification"):
            payload = weighted_body()
            criteria = payload["criteria"]
            key = "scenario_completeness"
            if defect == "missing criterion":
                del criteria[key]
            elif defect == "extra criterion":
                criteria["extra"] = criteria[key]
            elif defect == "missing justification":
                del criteria[key]["justification"]
            else:
                criteria[key]["justification"] = 42
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                parse_weighted_response(json.dumps(payload), 1001, AUTHOR_WEIGHTS)


if __name__ == "__main__":
    unittest.main()
