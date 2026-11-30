from analysis import load_data
from tests.support import (EXTERNAL, ROOT, TRUTH, WEIGHTED_ULTRA, TemporaryCase, fake_sdk, prediction, run_cli,
                           sdk_reply, truth, weighted_body, write_fixture)


class WorkflowTests(TemporaryCase):
    def execute(self, *args):
        code, text, error = run_cli(*args)
        self.assertEqual(code, 0, error)
        return text

    def test_demo_files_metrics_and_expected_json(self):
        data = ROOT / "data"
        output = self.directory / "Метрики примера.json"
        with fake_sdk() as (factory, _, _):
            self.execute("analyze", "--input", data / "demo_predictions.csv", "--truth", data / "demo_truth.csv", "--output", output)
            factory.assert_not_called()
        self.assertEqual(load_data(output), load_data(data / "expected_metrics.json"))

    def test_split_then_optimize_and_publish_outputs(self):
        predictions = write_fixture(self.directory / "rubric.json", [
            dict(prediction(1, 79), analysis=weighted_body(1, (9, 7, 8, 6))),
            dict(prediction(2, 69), analysis=weighted_body(2, (8, 6, 7, 5))),
            dict(prediction(3, 40), analysis=weighted_body(3, (4, 4, 4, 4))),
            dict(prediction(4, 71), analysis=weighted_body(4, (6, 8, 7, 9))),
        ])
        reference = write_fixture(self.directory / "truth.json", [truth(1, 79), truth(2, 68), truth(3, 40), truth(4, 72)])
        split = self.directory / "split.json"
        output = self.directory / "fit"
        with fake_sdk() as (factory, _, _):
            self.execute("split", "--truth", reference, "--strategy", "even-odd", "--output", split)
            self.execute("optimize", "--input", predictions, "--truth", reference, "--split", split, "--output", output)
            factory.assert_not_called()
        self.assertEqual(load_data(split), {"strategy": "even-odd", "train_ids": [2, 4], "test_ids": [1, 3]})
        summary = load_data(output / "summary.json")
        self.assertEqual(summary["weights"]["optimized"], [0.35, 0.35, 0.2, 0.1])
        self.assertEqual((summary["train"]["optimized_maae"], summary["test"]["optimized_maae"]), (0, 0.5))
        rows = load_data(output / "predictions.csv")
        self.assertEqual([(row["jira_id"], row["optimized_prediction"]) for row in rows],
                         [("2", "68.0"), ("4", "72.0"), ("1", "78.0"), ("3", "40.0")])
        self.assertEqual(len(load_data(output / "grid.csv")), 34)
        self.assertIn("<svg", (output / "maae.svg").read_text(encoding="utf-8"))
        self.assertIn("<svg", (output / "weights.svg").read_text(encoding="utf-8"))

    def test_replay_archived_subset_then_analyze_against_expert_truth(self):
        original = WEIGHTED_ULTRA.read_bytes()
        rows = load_data(WEIGHTED_ULTRA)[:3]
        source = write_fixture(self.directory / "subset.json", rows)
        before = source.read_bytes()
        output = self.directory / "replay"
        measurement = self.directory / "metrics.json"
        with fake_sdk() as (factory, _, _):
            text = self.execute("replay", "--input", source, "--output", output)
            self.execute("analyze", "--input", output / "replay.csv", "--truth", TRUTH, "--output", measurement)
            factory.assert_not_called()
        self.assertIn("Accepted 3 / 3", text)
        replayed = load_data(output / "replay.json")
        self.assertEqual([(r["jira_id"], r["coverage_percentage"], r["selected_attempt"]) for r in replayed],
                         [(1, 87, 1), (2, 89, 1), (3, 89, 1)])
        metrics = load_data(measurement)
        self.assertEqual((metrics["MAAE"], metrics["APS"], metrics["CMR"], metrics["ECR@1"]), (7, 93, 33.3333, 100))
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual(WEIGHTED_ULTRA.read_bytes(), original)

    def test_main_corpus_matches_all_100_ids_in_csv_and_json_modes(self):
        for opts in ((), ("--input", ROOT / "dataset" / "synthetic-jira-tickets-expanded.json")):
            with self.subTest(using_json=bool(opts)), fake_sdk() as (factory, _, _):
                text = self.execute("evaluate", "--limit", "100", "--dry-run", *opts)
                factory.assert_not_called()
                header = text.splitlines()[:3]
                self.assertEqual(header, ["Requirements: 200", "Gherkin files: 100", "Matched records: 100"])
                self.assertEqual([int(line.split()[0]) for line in text.splitlines()[3:]], list(range(1, 101)))

    def test_external_examples_match_two_gherkin_files_without_client(self):
        with fake_sdk() as (factory, _, _):
            text = self.execute("evaluate", "--input", EXTERNAL / "requirements.json", "--features", EXTERNAL / "features", "--dry-run")
            factory.assert_not_called()
        self.assertEqual(text.splitlines(), ["Requirements: 2", "Gherkin files: 2", "Matched records: 2",
                                             "1001 jira_1001.feature", "1002 jira_1002.feature"])

    def test_evaluates_with_fake_sdk_saves_and_analyzes_both_formats(self):
        output = self.directory / "fake evaluation"
        replies = [sdk_reply(weighted_body()), sdk_reply(weighted_body(1002, (9,) * 4, 90))]
        with fake_sdk(replies) as (factory, client, _):
            self.execute("evaluate", "--prompt", "weighted", "--input", EXTERNAL / "requirements.json",
                         "--features", EXTERNAL / "features", "--limit", "2", "--output", output)
            factory.assert_called_once()
            self.assertEqual(client.chat.call_count, 2)
            results = []
            for extension in ("json", "csv"):
                metrics = self.directory / f"{extension}-metrics.json"
                self.execute("analyze", "--input", output.with_suffix(f".{extension}"), "--truth", EXTERNAL / "ground_truth.csv", "--output", metrics)
                results.append(load_data(metrics))
            factory.assert_called_once()  # The offline analyze commands did not construct another client.
        self.assertEqual([row["coverage_percentage"] for row in load_data(output.with_suffix(".json"))], [60, 90])
        self.assertEqual(results[0], results[1])
        self.assertEqual((results[0]["MAAE"], results[0]["ECR@1"], results[0]["success_rate"]), (22.5, 100, 100))
