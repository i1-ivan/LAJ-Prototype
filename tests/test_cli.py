import os
import subprocess
import sys

from analysis import load_data
from tests.support import (EXTERNAL, ROOT, TemporaryCase, fake_sdk, run_cli, sdk_reply, truth,
                           weighted_body, write_fixture)


class ConsoleTests(TemporaryCase):
    def test_top_level_and_command_help(self):
        descriptions = {"evaluate": "--timeout", "analyze": "--input-rate", "split": "random5fold",
                        "optimize": "--min-weight", "replay": "--export-saved"}
        code, text, error = run_cli("--help")
        self.assertEqual(code, 0, error)
        for command, option in descriptions.items():
            with self.subTest(command=command):
                self.assertIn(command, text)
                code, help_text, error = run_cli(command, "--help")
                self.assertEqual(code, 0, error)
                self.assertIn(option, help_text)
                self.assertIn("--overwrite", help_text)

    def test_cli_reports_unknown_command_and_argument(self):
        code, text, _ = run_cli("unknown-action")
        self.assertNotEqual(code, 0)
        self.assertIn("Unknown command", text)
        code, _, error = run_cli("evaluate", "--unexpected", "--dry-run")
        self.assertEqual(code, 2)
        self.assertIn("unrecognized arguments: --unexpected", error)
        self.assertNotIn("Traceback", error)

    def test_missing_csv_and_giving_a_directory_path_produce_readable_errors(self):
        for args, filename in ((["evaluate", "--input", self.directory / "absent.csv", "--dry-run"], "absent.csv"),
                               (["evaluate", "--features", self.directory / "absent-features", "--dry-run"], "absent-features")):
            with self.subTest(filename=filename):
                code, _, error = run_cli(*args)
                self.assertEqual(code, 2)
                self.assertIn(filename, error)
                self.assertNotIn("Traceback", error)

    def test_dry_run_limit_is_the_same_with_or_without_split(self):
        reference = write_fixture(self.directory / "truth.json", [truth(i, 50) for i in range(1, 7)])
        split = self.directory / "split.json"
        code, _, error = run_cli("split", "--truth", reference, "--strategy", "even-odd", "--output", split)
        self.assertEqual(code, 0, error)
        for options, expected_ids in (((), [1, 2]), (("--split", split, "--partition", "test"), [1, 3])):
            with self.subTest(options=bool(options)):
                code, text, error = run_cli("evaluate", "--limit", "2", "--dry-run", *options)
                self.assertEqual(code, 0, error)
                self.assertEqual([int(line.split()[0]) for line in text.splitlines()[3:]], expected_ids)

    def test_full_path_works_from_an_unrelated_unicode_working_directory(self):
        folder = self.directory / "Другая папка"
        folder.mkdir()
        env = {key: value for key, value in os.environ.items()
               if not key.upper().startswith("GIGACHAT_") and key.upper() not in {"PYTHONPATH", "PYTHONHOME"}}
        command = [sys.executable, "-S", "-B", "-X", "utf8", str(ROOT / "main.py"), "evaluate", "--dry-run", "--limit", "1"]
        result = subprocess.run(command, cwd=folder, env=env, capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Matched records: 100", result.stdout)
        self.assertEqual(result.stdout.splitlines()[3:], ["1 1_qe_sup-gpt4.1_agent-gpt4.1_1748915835.feature"])
        self.assertEqual(list(folder.iterdir()), [])

    def test_active_input_is_protected_even_with_overwrite(self):
        source = write_fixture(self.directory / "truth.json", [truth(1, 50), truth(2, 50)])
        before = source.read_bytes()
        code, _, error = run_cli("split", "--truth", source, "--output", source, "--overwrite")
        self.assertEqual(code, 2)
        self.assertIn("Output would replace an input file", error)
        self.assertEqual(source.read_bytes(), before)


class OverwriteTests(TemporaryCase):
    def test_evaluate_rejects_conflicts_before_creating_client_in_each_prompt_mode(self):
        stem = self.directory / "run"
        saved = write_fixture(stem.with_suffix(".json"), {"old": True})
        common = ("evaluate", "--input", EXTERNAL / "requirements.json", "--features", EXTERNAL / "features",
                  "--limit", "1", "--output", stem)
        for prompt in ("original", "neutral", "weighted"):
            with self.subTest(prompt=prompt), fake_sdk() as (factory, _, _):
                code, _, error = run_cli(*common, "--prompt", prompt)
                self.assertEqual(code, 2)
                self.assertIn("--overwrite", error)
                factory.assert_not_called()
                self.assertEqual(load_data(saved), {"old": True})

        with fake_sdk([sdk_reply(weighted_body())]) as (factory, _, _):
            code, _, error = run_cli(*common, "--prompt", "weighted", "--overwrite")
            self.assertEqual(code, 0, error)
            factory.assert_called_once()
        self.assertEqual(load_data(saved)[0]["coverage_percentage"], 60)

    def test_all_offline_writers_require_explicit_overwrite(self):
        truth_path = EXTERNAL / "ground_truth.csv"
        preds = ROOT / "experiments" / "additional" / "external" / "ultra" / "weighted_ultra_external_author.json"
        split = self.directory / "split.json"
        metrics = self.directory / "metrics.json"
        export, optimization = (self.directory / name for name in ("export", "optimization"))
        args = {
            "analyze": (("--input", preds, "--truth", truth_path, "--output", metrics), metrics),
            "split": (("--truth", truth_path, "--strategy", "even-odd", "--output", split), split),
            "optimize": (("--truth", truth_path, "--input", preds, "--split", split, "--output", optimization), optimization / "summary.json"),
            "replay": (("--input", preds, "--output", export), export / "replay.json"),
        }
        for command, (options, output) in args.items():
            with self.subTest(command=command):
                code, _, error = run_cli(command, *options)
                self.assertEqual(code, 0, error)
                expected = output.read_bytes()
                marker = b'{"existing": true}\n'
                output.write_bytes(marker)
                code, _, error = run_cli(command, *options)
                self.assertEqual(code, 2)
                self.assertIn("--overwrite", error)
                self.assertEqual(output.read_bytes(), marker)
                code, _, error = run_cli(command, *options, "--overwrite")
                self.assertEqual(code, 0, error)
                self.assertEqual(output.read_bytes(), expected)
