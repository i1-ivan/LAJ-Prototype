from copy import deepcopy
import json
from unittest import TestCase
from unittest.mock import patch

import evaluator
from analysis import load_data
from replay import replay_row
from tests.support import (TemporaryCase, prediction, recorded_attempt, run_cli, saved_record,
                           weighted_body, write_fixture)


class ReplayTests(TestCase):
    def test_skips_transport_error_and_preserves_source_attempts(self):
        timeout = recorded_attempt(1, None, api_error="Temporary timeout", prompt_tokens=None, completion_tokens=None)
        valid = recorded_attempt(2, json.dumps(weighted_body()))
        source = saved_record(timeout, valid)
        before = deepcopy(source)
        result = replay_row(source)
        self.assertEqual((result["selected_attempt"], result["total_attempts"], result["coverage_percentage"]), (2, 2, 60))
        self.assertEqual(result["attempts_log"], [timeout, valid])
        self.assertEqual(source, before)
        self.assertIsNot(result["attempts_log"][0], source["attempts_log"][0])

    def test_recomputes_with_other_weights_from_a_copy(self):
        source = saved_record(recorded_attempt(1, json.dumps(weighted_body())))
        recomputed = replay_row(dict(source, weights=[0.25] * 4))
        self.assertEqual(recomputed["coverage_percentage"], 70)
        self.assertEqual(recomputed["analysis"]["model_coverage_percentage"], 60)
        self.assertEqual(recomputed["analysis"]["calculation_difference"], 10)
        self.assertEqual(recomputed["analysis"]["calculation_status"], "mismatch")
        self.assertEqual(replay_row(source)["coverage_percentage"], 60)

    def test_rejects_incomplete_and_unordered_journals(self):
        for source in (dict(saved_record(recorded_attempt(1, "{}")), total_attempts=2),
                       saved_record(recorded_attempt(2, "{}"), recorded_attempt(1, "{}")),
                       saved_record(recorded_attempt(True, "{}"))):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "Incomplete or unordered.*1001"):
                replay_row(source)


class ReplayExportTests(TemporaryCase):
    def test_export_uses_saved_weighted_result_even_if_raw_reply_cannot_be_parsed(self):
        result = replay_row(saved_record(recorded_attempt(1, json.dumps(weighted_body()))))
        result["attempts_log"][0]["response"] = "broken archived reply"
        source = write_fixture(self.directory / "saved.json", [result])
        original = source.read_bytes()
        output = self.directory / "export"
        with patch("replay.parse_weighted_response", side_effect=AssertionError("export must not parse raw replies")):
            code, _, error = run_cli("replay", "--export-saved", "--input", source, "--output", output)
        self.assertEqual(code, 0, error)
        self.assertEqual(load_data(output / "replay.json"), [result])
        row, = load_data(output / "replay.csv")
        self.assertEqual((row["coverage_percentage"], row["http_semantics_score"]), ("60.0", "8.0"))
        self.assertEqual(source.read_bytes(), original)

    def test_failed_pair_publication_is_detectable_and_csv_can_be_rebuilt(self):
        stem = self.directory / "direct"
        previous = [prediction(1001, 50)]
        updated = [prediction(1001, 65), prediction(1002, 80, 2)]
        evaluator.save_results(previous, stem)
        csv = stem.with_suffix(".csv")
        json_path = stem.with_suffix(".json")
        old_csv = csv.read_bytes()
        publish = evaluator.publish

        def lose_csv_publication(temporary, destination, overwrite):
            if destination == csv:
                raise OSError("injected CSV publication failure")
            publish(temporary, destination, overwrite)

        with patch.object(evaluator, "publish", side_effect=lose_csv_publication):
            with self.assertRaisesRegex(OSError, "recover the CSV"):
                evaluator.save_results(updated, stem, overwrite=True)
        pending = self.directory / ".direct.json.pending"
        self.assertIn("replay --export-saved", pending.read_text(encoding="utf-8"))
        self.assertEqual(csv.read_bytes(), old_csv)
        self.assertEqual(load_data(json_path), updated)
        self.assertFalse(list(self.directory.glob(".*.tmp")))
        self.assertFalse(list(self.directory.glob(".*.lock")))

        output = self.directory / "recovered"
        original = json_path.read_bytes()
        code, _, error = run_cli("replay", "--export-saved", "--input", json_path, "--output", output)
        self.assertEqual(code, 0, error)
        self.assertEqual([row["coverage_percentage"] for row in load_data(output / "replay.csv")], ["65", "80"])
        self.assertEqual(load_data(output / "replay.json"), updated)
        self.assertEqual(json_path.read_bytes(), original)
        self.assertEqual(csv.read_bytes(), old_csv)
