"""Shared test fixtures. The GigaChat module and API replies are test doubles."""

import io
import json
import sys
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch

import evaluator
import main
from weighted import AUTHOR_WEIGHTS, CRITERIA


ROOT = Path(__file__).resolve().parents[1]
EXTERNAL = ROOT / "external"
TRUTH = ROOT / "dataset" / "jira_coverage_ground_truth.csv"
WEIGHTED_ULTRA = ROOT / "experiments" / "main" / "weighted" / "weighted_ultra_100.json"
STORY = {"id": 1001, "title": "Read a pet", "description": "Look up a pet by its ID"}
FEATURE = "Feature: Pet lookup"
DIAGNOSTIC_PAYLOAD = "PRIVATE-TEST-DIAGNOSTIC"


class TemporaryCase(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)


def write_fixture(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def truth(jira_id, coverage):
    return {"jira_id": jira_id, "coverage_percentage": coverage}


def prediction(jira_id, coverage, attempts=1, status="completed"):
    return {**truth(jira_id, coverage), "total_attempts": attempts, "status": status}


def weighted_body(jira_id=1001, scores=(4, 6, 8, 10), reported=60):
    return {"gherkin_id": jira_id, "criteria": {
        key: {"score": score, "justification": "Evidence from the scenario"}
        for key, score in zip(CRITERIA, scores, strict=True)
    }, "coverage_percentage": reported}


def direct_body(jira_id=1001, coverage=60):
    return {"gherkin_id": jira_id, "coverage_percentage": coverage,
            "coverage_analysis": {"covered": [], "gaps": [], "recommendations": []}}


def sdk_reply(body):
    content = body if isinstance(body, str) else json.dumps(body)
    return SimpleNamespace(model="fake-model", choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
                           usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5))


class FakeHTTPError(Exception):
    def __init__(self, status):
        super().__init__(DIAGNOSTIC_PAYLOAD)
        self.response = SimpleNamespace(status_code=status)


def recorded_attempt(number, raw, **overrides):
    return {"attempt": number, "response": raw, "prompt_tokens": 10, "completion_tokens": 5, **overrides}


def saved_record(*attempts, weights=AUTHOR_WEIGHTS):
    return {"jira_id": 1001, "model": "fake-model", "prompt_type": "weighted", "status": "completed",
            "weights": list(weights), "attempts_log": list(attempts), "total_attempts": len(attempts)}


@contextmanager
def fake_sdk(events=()):
    """Substitute the whole SDK module, credential lookup and retry delays."""
    client = Mock()
    client.chat.side_effect = iter(events)
    context = MagicMock()
    context.__enter__.return_value = client
    factory = Mock(return_value=context)
    with patch.dict(sys.modules, {"gigachat": SimpleNamespace(GigaChat=factory)}), patch.object(
        evaluator, "client_settings", return_value={}
    ), patch.object(evaluator.time, "sleep") as sleep:
        yield factory, client, sleep

def run_cli(*args):
    """Call the console entry point and capture its exit status and both streams."""
    stdout, stderr = io.StringIO(), io.StringIO()
    code = 0
    with patch.object(sys, "argv", ["main.py", *map(str, args)]), redirect_stdout(stdout), redirect_stderr(stderr):
        try:
            main.main()
        except SystemExit as error:
            code = error.code
    return code, stdout.getvalue(), stderr.getvalue()
