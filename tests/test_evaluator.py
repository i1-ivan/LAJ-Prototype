import json
import ssl
from unittest import TestCase
from unittest.mock import call, patch

import evaluator
from analysis import load_data
from tests.support import (DIAGNOSTIC_PAYLOAD, EXTERNAL, FEATURE, STORY, FakeHTTPError, TemporaryCase,
                           direct_body, fake_sdk, run_cli, sdk_reply, weighted_body, write_fixture)


class RequirementsTests(TemporaryCase):
    def test_valid_requirements_from_both_supported_formats(self):
        csv_path = self.directory / "requirements.csv"
        csv_path.write_text("id,title,description\n1001,Retrieve pet,Use its ID\n", encoding="utf-8")
        json_path = write_fixture(self.directory / "requirements.json",
                                  [{"id": 1001, "title": "Retrieve pet", "description": "Use its ID"}])
        for path in (csv_path, json_path):
            with self.subTest(format=path.suffix):
                stories = evaluator.load_requirements(path)
                self.assertEqual(list(stories), [1001])
                self.assertEqual(stories[1001]["description"], "Use its ID")

    def test_rejects_absent_or_invalid_required_fields(self):
        for row, field in (({"title": "t", "description": "d"}, "id"),
                           ({"id": 1001, "description": "d"}, "title"),
                           ({"id": 1001, "title": "t", "description": "  "}, "description"),
                           ({"id": 1001, "title": "t", "description": 123}, "description")):
            path = write_fixture(self.directory / "req.json", [row])
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, rf"req\.json.*'{field}'"):
                evaluator.load_requirements(path)

    def test_rejects_invalid_and_duplicate_requirement_ids(self):
        path = self.directory / "req.json"
        for value in (False, 0, -1, 1001.0, "one hundred"):
            write_fixture(path, [dict(STORY, id=value)])
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, r"req\.json.*row 1.*'id'"):
                evaluator.load_requirements(path)
        write_fixture(path, [STORY, dict(STORY, id="1001")])
        with self.assertRaisesRegex(ValueError, r"req\.json.*duplicate Jira ID 1001"):
            evaluator.load_requirements(path)

    def test_feature_names_require_a_leading_id(self):
        for name, expected in (("1_qe_sup-gpt4.1_agent-gpt4.1_1748915835", 1), ("jira_1001", 1001),
                               ("ticket-1002", 1002), ("story003_пример", 3), ("42", 42)):
            with self.subTest(name=name):
                self.assertEqual(evaluator.extract_jira_id(name), expected)
        for bad_name in ("release_2026_report", "test of 1001", "jira_0"):
            with self.subTest(name=bad_name), self.assertRaises(ValueError):
                evaluator.extract_jira_id(bad_name)

    def test_rejects_duplicate_gherkin_files_and_names_both(self):
        for name in ("jira_1001.feature", "ticket-1001.feature"):
            (self.directory / name).write_text(FEATURE, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, r"Duplicate Gherkin Jira ID 1001.*jira_1001\.feature.*ticket-1001\.feature"):
            evaluator.find_features(self.directory)


class ResponseTests(TestCase):
    def test_successful_first_attempt_uses_the_given_prompt(self):
        with fake_sdk([sdk_reply(weighted_body())]) as (_, client, sleep):
            result = evaluator.evaluate(client, STORY, FEATURE, 3, "weighted")
        self.assertEqual((result["status"], result["coverage_percentage"], result["total_attempts"]), ("completed", 60, 1))
        self.assertEqual(result["attempts_log"][0]["prompt_tokens"], 10)
        self.assertIn(FEATURE, client.chat.call_args.args[0]["messages"][1]["content"])
        sleep.assert_not_called()

    def test_malformed_response_is_retried_and_recorded(self):
        with fake_sdk([sdk_reply("{"), sdk_reply(weighted_body())]) as (_, client, sleep), patch("builtins.print"):
            result = evaluator.evaluate(client, STORY, FEATURE, 3, "weighted")
        self.assertEqual((result["status"], result["total_attempts"]), ("completed", 2))
        self.assertIn("validation_error", result["attempts_log"][0])
        self.assertEqual(result["attempts_log"][0]["response"], "{")
        sleep.assert_not_called()

    def test_direct_modes_retry_missing_and_wrong_ids(self):
        prompts = {"system_message": "test system", "user_message": "{jira_id} {jira_title} {gherkin_tests}"}
        missing = direct_body()
        del missing["gherkin_id"]
        for mode in ("original", "neutral"):
            replies = [sdk_reply(missing), sdk_reply(direct_body(1002)), sdk_reply(direct_body("1001"))]
            with self.subTest(mode=mode), fake_sdk(replies) as (_, client, _), patch(
                "evaluator.load_original_assets", return_value=(prompts, "test guidelines")
            ), patch("builtins.print"):
                result = evaluator.evaluate(client, STORY, FEATURE, 3, mode)
                self.assertEqual((result["status"], result["total_attempts"]), ("completed", 3))
                self.assertIn("gherkin_id", result["attempts_log"][0]["validation_error"])
                self.assertIn("does not match Jira ID 1001", result["attempts_log"][1]["validation_error"])
                self.assertEqual(result["analysis"]["gherkin_id"], "1001")

    def test_direct_answers_require_a_valid_structure_and_numeric_score(self):
        for result in ([], dict(direct_body(), coverage_analysis=[]),
                       dict(direct_body(), coverage_analysis={"covered": [3], "gaps": [], "recommendations": []}),
                       direct_body(coverage=True), direct_body(coverage=101)):
            with self.subTest(result=result), self.assertRaises(ValueError):
                evaluator.parse_response(json.dumps(result), 1001)

    def test_direct_answer_with_unsavable_metadata_is_retried(self):
        raw = json.dumps(dict(direct_body(), extra=float("nan")))
        prompts = {"system_message": "test system", "user_message": "{jira_title}"}
        with fake_sdk([sdk_reply(raw), sdk_reply(direct_body(coverage=63))]) as (_, client, _), patch(
            "evaluator.load_original_assets", return_value=(prompts, "test guidelines")
        ), patch("builtins.print"):
            result = evaluator.evaluate(client, STORY, FEATURE, 3, "neutral")
        self.assertEqual((result["total_attempts"], result["coverage_percentage"]), (2, 63))
        self.assertIn("validation_error", result["attempts_log"][0])
        json.dumps(result, allow_nan=False)


class TransportTests(TemporaryCase):
    def test_retryable_http_statuses_then_a_valid_reply(self):
        for status in (408, 429, 500, 502, 503, 504):
            with self.subTest(status=status), fake_sdk([FakeHTTPError(status), sdk_reply(weighted_body())]) as (
                _, client, sleep
            ), patch("builtins.print"):
                result = evaluator.evaluate(client, STORY, FEATURE, 3, "weighted")
                self.assertEqual((result["status"], result["total_attempts"]), ("completed", 2))
                self.assertIn(f"HTTP {status}", result["attempts_log"][0]["api_error"])
                self.assertIsNone(result["attempts_log"][0]["prompt_tokens"])
                sleep.assert_called_once()

    def test_critical_access_and_tls_fail_without_retry(self):
        tls = ConnectionError(DIAGNOSTIC_PAYLOAD)
        tls.__cause__ = ssl.SSLCertVerificationError(DIAGNOSTIC_PAYLOAD)
        for event, expected in ((FakeHTTPError(401), "HTTP 401"), (FakeHTTPError(403), "HTTP 403"), (tls, "TLS")):
            with self.subTest(expected=expected), fake_sdk([event]) as (_, client, sleep), patch("builtins.print"):
                with self.assertRaisesRegex(evaluator.APIRequestError, expected) as caught:
                    evaluator.evaluate(client, STORY, FEATURE, 3, "weighted")
                result = caught.exception.result
                self.assertEqual((result["status"], result["total_attempts"]), ("failed", 1))
                self.assertNotIn(DIAGNOSTIC_PAYLOAD, json.dumps(result))
                client.chat.assert_called_once()
                sleep.assert_not_called()

    def _evaluate_args(self, output):
        return ("evaluate", "--prompt", "weighted", "--input", EXTERNAL / "requirements.json",
                "--features", EXTERNAL / "features", "--limit", "2", "--output", output)

    def test_exhausted_timeout_and_connection_failures_do_not_stop_the_batch(self):
        out = self.directory / "evaluation"
        events = [TimeoutError(), ConnectionError(), FakeHTTPError(503), sdk_reply(weighted_body(1002))]
        with fake_sdk(events) as (factory, client, sleep):
            code, _, errors = run_cli(*self._evaluate_args(out), "--timeout", "2.5")
        self.assertEqual(code, 0, errors)
        first, second = load_data(out.with_suffix(".json"))
        self.assertEqual((first["status"], first["total_attempts"], first["coverage_percentage"]), ("failed", 3, None))
        self.assertEqual((second["jira_id"], second["status"], second["total_attempts"]), (1002, "completed", 1))
        self.assertEqual([entry["attempt"] for entry in first["attempts_log"]], [1, 2, 3])
        self.assertEqual(sleep.call_args_list, [call(0.5), call(1.0)])
        self.assertEqual(client.chat.call_count, 4)
        factory.assert_called_once_with(model="GigaChat-2", max_retries=0, timeout=2.5)

    def test_critical_error_saves_attempt_and_previous_result_without_sensitive_details(self):
        out = self.directory / "evaluation"
        with fake_sdk([sdk_reply(weighted_body()), FakeHTTPError(401)]) as (_, client, _):
            code, stdout, stderr = run_cli(*self._evaluate_args(out))
        self.assertEqual(code, 2)
        self.assertIn("HTTP 401", stderr)
        self.assertEqual(client.chat.call_count, 2)
        saved = load_data(out.with_suffix(".json"))
        self.assertEqual([row["status"] for row in saved], ["completed", "failed"])
        self.assertEqual([row["total_attempts"] for row in saved], [1, 1])
        self.assertEqual(len(load_data(out.with_suffix(".csv"))), 2)
        self.assertNotIn(DIAGNOSTIC_PAYLOAD, stdout + stderr + json.dumps(saved))

    def test_keyboard_interrupt_keeps_already_saved_results(self):
        out = self.directory / "evaluation"
        with fake_sdk([sdk_reply(weighted_body()), KeyboardInterrupt()]), self.assertRaises(KeyboardInterrupt):
            run_cli(*self._evaluate_args(out))
        self.assertEqual([row["jira_id"] for row in load_data(out.with_suffix(".json"))], [1001])
        self.assertEqual([row["jira_id"] for row in load_data(out.with_suffix(".csv"))], ["1001"])
        self.assertFalse(list(self.directory.glob(".*.lock")))
