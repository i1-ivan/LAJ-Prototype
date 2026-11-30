
import ast
import argparse
import json
import math
import os
import re
import ssl
import time
from pathlib import Path

from functools import lru_cache

from project_io import (cli_errors, coverage_score, csv_text, flush_output, index_records, integer,
                        load_data, publish, record_context, reserve_outputs, staged_text,
                        unique_json_object, write_text)
from weighted import (
    AUTHOR_WEIGHTS, CRITERIA, generate_weighted_prompt, parse_weighted_response,
    validate_weights,
)


# Пути к корпусу и ресурсам относительно каталога программы
ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "assets" / "laj-gherkin"

@lru_cache(maxsize=1)
def load_original_assets():
    try:
        import yaml
    except ImportError as error:
        raise ValueError("PyYAML is required for original and neutral. Install requirements.txt.") from error

    path = SOURCE / "coverage_llm_prompt.yaml"
    try:
        prompts = yaml.safe_load(path.read_text(encoding="utf-8"))["prompts"]
        if any(not isinstance(prompts.get(key), str) for key in ("user_message", "system_message")):
            raise ValueError("Expected text in user_message and system_message")
    except (yaml.YAMLError, KeyError, TypeError, ValueError, AttributeError) as error:
        raise ValueError(f"Invalid prompt template: {path}") from error
    guidelines = (
        SOURCE / "benchmark/guideline/api_standard_testing_guideline.txt"
    ).read_text(encoding="utf-8")
    return prompts, guidelines


def client_settings():
    # Environment settings take precedence over the optional local module.
    if os.environ.get("GIGACHAT_CREDENTIALS"):
        return {}
    if not Path(__file__).with_name("api_keys.py").is_file():
        return {}
    import api_keys

    credentials = getattr(api_keys, "GIGACHAT_CREDENTIALS", None)
    return {"credentials": credentials} if credentials else {}


# Определение идентификатора требования по имени файла
def extract_jira_id(filename):
    match = re.fullmatch(r"(?:(?:jira|ticket|story)[_-]?)?([0-9]+)(?:[_-][^\W\d_].*)?", filename, re.IGNORECASE)
    if not match:
        raise ValueError(f"Cannot find a leading Jira ID in Gherkin name '{filename}'")
    return integer(match[1], "Gherkin Jira ID", 1)


def load_requirements(path):
    stories = index_records(load_data(path), id_field="id", source=path)
    for jira_id, story in stories.items():
        with record_context(path, jira_id):
            for field in ("title", "description"):
                if not isinstance(story.get(field), str) or not story[field].strip():
                    raise ValueError(f"'{field}' must be nonempty text")
    return stories


def find_features(directory):
    directory = Path(directory)
    if not directory.is_dir():
        raise ValueError(f"Gherkin directory does not exist or is not a directory: {directory}")
    features = {}
    for path in sorted(directory.rglob("*.feature")):
        try:
            jira_id = extract_jira_id(path.stem)
        except ValueError as error:
            raise ValueError(f"{path}: {error}") from error
        if jira_id in features:
            raise ValueError(f"Duplicate Gherkin Jira ID {jira_id}: {features[jira_id]} and {path}")
        features[jira_id] = path
    if not features:
        raise ValueError(f"No Gherkin .feature files found in {directory}")
    return features


def generate_prompt(story, gherkin, prompt_type="original", weights=AUTHOR_WEIGHTS):
    if prompt_type == "weighted":
        return generate_weighted_prompt(story, gherkin, validate_weights(weights))

    prompts, guidelines = load_original_assets()

    if prompt_type == "original":
        output_example = json.loads(
            (SOURCE / "benchmark/example_outputs/benchmark_output_example.json")
            .read_text(encoding="utf-8")
        )
    else:
        output_example = json.dumps({
            "gherkin_id": "<test identifier>",
            "coverage_percentage": "<number from 0 to 100>",
            "coverage_analysis": {
                "covered": [],
                "gaps": [],
                "recommendations": []
            }
        })

    prompt = prompts["user_message"].format(
        jira_id=story["id"],
        jira_title=story["title"],
        jira_description=story["description"],
        gherkin_tests=gherkin,
        guidelines=guidelines,
        example_output=output_example
    )

    # Оригинальный промпт авторов
    if prompt_type == "original":
        return prompt

    # Уточнённый нейтральный промпт
    return prompt + (
        "\nIMPORTANT INSTRUCTIONS:\n"
        "Evaluate the entire Gherkin test suite as a whole.\n"
        "Return exactly ONE JSON object for the entire suite.\n"
        "Do not return separate objects for individual scenarios.\n"
        f"Use {story['id']} as the gherkin_id.\n"
        "Calculate one overall coverage percentage "
        "between 0 and 100.\n"
        "Evaluate only the requirements of the given Jira ticket.\n"
        "Apply only relevant HTTP method guidelines.\n"
        "Do not assume untested requirements are covered.\n"
        "Identify actual gaps in test coverage.\n"
        "The example defines the output structure only.\n"
        "Replace all placeholders with actual values.\n"
        "Use double quotes and valid JSON syntax.\n"
        "Do not include comments or additional text."
    )



# Проверка корректности ответа LLM
def parse_response(text, jira_id=None):
    text = text.strip()

    # Удаление Markdown-обрамления JSON
    text = re.sub(r"^```(?:json)?\s*", "", text,
                  flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)

    # Поддержка JSON и формата словаря Python
    try:
        result = json.loads(text, object_pairs_hook=unique_json_object)
    except json.JSONDecodeError:
        try:
            result = ast.literal_eval(text)
        except (ValueError, SyntaxError) as error:
            raise ValueError("Invalid response format") from error

    if not isinstance(result, dict):
        raise ValueError("Invalid response structure")
    if jira_id is not None and integer(result.get("gherkin_id"), "gherkin_id", 1) != jira_id:
        raise ValueError(f"'gherkin_id' does not match Jira ID {jira_id}")

    details = result.get("coverage_analysis", result)

    if not isinstance(details, dict):
        raise ValueError("Invalid coverage analysis")

    score = result.get(
        "coverage_percentage",
        details.get("coverage_percentage")
    )

    score = coverage_score(score)

    for key in ("covered", "gaps", "recommendations"):
        items = details.get(key)
        if not isinstance(items, list):
            raise ValueError(f"Invalid field: {key}")
        if not all(isinstance(item, str) for item in items):
            raise ValueError(f"Invalid items: {key}")

    result["coverage_percentage"] = score
    # Extra fields are preserved in analysis, so they must also be writable as JSON.
    try:
        json.dumps(result, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError("Response contains values that cannot be saved as JSON") from error

    return result


class APIRequestError(ValueError):
    def __init__(self, message, result):
        super().__init__(message)
        self.result = result


def api_failure(error):
    """Classify SDK and transport errors without exposing headers or response bodies."""
    cause = error
    seen = set()
    while cause is not None and id(cause) not in seen:
        if isinstance(cause, ssl.SSLError):
            return "TLS setup or certificate verification failed", False
        seen.add(id(cause))
        cause = cause.__cause__ or cause.__context__

    status = getattr(error, "status_code", None) or getattr(getattr(error, "response", None), "status_code", None)
    if isinstance(status, int) and not isinstance(status, bool):
        return f"GigaChat HTTP {status}", status in (408, 429, 500, 502, 503, 504)

    sdk_or_transport = {cls.__name__ for cls in type(error).__mro__
                        if cls.__module__.split(".")[0] in {"gigachat", "httpx", "httpx2", "httpcore", "httpcore2"}}
    if sdk_or_transport & {"AuthenticationError", "ForbiddenError", "LocalProtocolError", "UnsupportedProtocol", "ProxyError"}:
        return f"GigaChat authorization, access or configuration error ({type(error).__name__})", False
    if isinstance(error, (TimeoutError, ConnectionError, json.JSONDecodeError)) or sdk_or_transport & {
        "TimeoutException", "NetworkError", "RemoteProtocolError", "RateLimitError", "ServerError",
    }:
        return f"Temporary GigaChat error ({type(error).__name__})", True
    return f"GigaChat request failed ({type(error).__name__}). Check API access and client settings.", False


def evaluate(client, story, gherkin, max_attempts, prompt_type, weights=AUTHOR_WEIGHTS, *, model=None):
    if max_attempts < 1:
        raise ValueError("At least one attempt is required")
    jira_id = integer(story["id"], "id", 1)
    weighted = prompt_type == "weighted"
    prompt = generate_prompt(story, gherkin, prompt_type, weights)
    system_message = (
        "You are a QA engineer evaluating Gherkin test coverage. Follow the rubric and return JSON."
        if weighted else load_original_assets()[0]["system_message"]
    )
    metadata = {"prompt_type": "weighted", "weights": list(weights)} if weighted else {}

    start = time.perf_counter()
    attempts_log = []

    def evaluation_result(analysis=None):
        last = attempts_log[-1]
        return {
            **metadata,
            "jira_id": jira_id,
            "coverage_percentage": analysis["coverage_percentage"] if analysis is not None else None,
            "status": "completed" if analysis is not None else "failed",
            "eval_time": round(time.perf_counter() - start, 6),
            "prompt_tokens": last["prompt_tokens"],
            "completion_tokens": last["completion_tokens"],
            "total_attempts": len(attempts_log),
            "model": model,
            "analysis": analysis,
            "attempts_log": attempts_log,
        }

    request = {
        "messages": [{"role": "system", "content": system_message}, {"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": 4096,
    }
    for attempt in range(1, max_attempts + 1):
        entry = {"attempt": attempt, "response": None, "prompt_tokens": None, "completion_tokens": None}
        attempts_log.append(entry)
        try:
            response = client.chat(request)
        except Exception as error:
            message, retry = api_failure(error)
            entry["api_error"] = message
            print(f"Attempt {attempt}: {message}")
            if not retry:
                raise APIRequestError(message, evaluation_result()) from None
            if attempt < max_attempts:
                time.sleep(min(0.5 * 2 ** min(attempt - 1, 3), 4))
            continue

        model = getattr(response, "model", None) or model
        choices = getattr(response, "choices", None)
        raw = getattr(getattr(choices[0], "message", None), "content", None) if choices else None
        usage = getattr(response, "usage", None)
        entry.update(response=raw if isinstance(raw, str) else None,
                     prompt_tokens=getattr(usage, "prompt_tokens", None),
                     completion_tokens=getattr(usage, "completion_tokens", None))
        try:
            if not isinstance(raw, str) or not raw.strip():
                raise ValueError("Empty or invalid response content")
            analysis = parse_weighted_response(raw, jira_id, weights) if weighted else parse_response(raw, jira_id)
        except (ValueError, TypeError, RecursionError) as error:
            entry["validation_error"] = str(error)
            print(f"Attempt {attempt}: {error}")
        else:
            return evaluation_result(analysis)
    return evaluation_result()


def result_paths(filename):
    json_path = Path(filename).with_suffix(".json")
    return json_path, json_path.with_suffix(".csv"), json_path.with_name(f".{json_path.name}.pending")


def save_results(results, filename, weighted=False, *, overwrite=False, inputs=()):
    paths = result_paths(filename)
    with reserve_outputs(paths, overwrite, inputs=inputs):
        persist_results(results, paths, weighted, overwrite)


def persist_results(results, paths, weighted, overwrite):
    """Publish JSON first. A retained marker indicates the CSV may need rebuilding."""
    json_path, csv_path, pending = paths
    csv_content = results_csv(results, weighted)
    with staged_text(json_path, newline="") as (json_tmp, json_file), staged_text(csv_path, newline="") as (csv_tmp, csv_file):
        json.dump(results, json_file, indent=4, ensure_ascii=False, allow_nan=False)
        csv_file.write(csv_content)
        flush_output(json_file)
        flush_output(csv_file)
        write_text(pending, f"Check {json_path.name} and rebuild {csv_path.name} with replay --export-saved.\n", overwrite)
        try:
            publish(json_tmp, json_path, overwrite)
            publish(csv_tmp, csv_path, overwrite)
        except OSError as error:
            raise OSError(f"Could not publish results ({error}). Check {pending}; use the saved JSON to recover the CSV.") from error
        pending.unlink()


def results_csv(results, weighted):

    fields = [
        "jira_id",
        "coverage_percentage",
        "status",
        "eval_time",
        "prompt_tokens",
        "completion_tokens",
        "total_attempts",
        "model"
    ]

    rows = results
    if weighted:
        fields.extend(["prompt_type", "w1", "w2", "w3", "w4",
                       "model_coverage_percentage", "calculation_difference", "calculation_status"])
        if any(row.get("result_origin") == "offline_replay" for row in results):
            fields.extend(["result_origin", "source_total_attempts", "selected_attempt"])
        fields.extend(f"{key}_{suffix}" for key in CRITERIA
                      for suffix in ("score", "justification"))
        rows = []
        for result in results:
            row = dict(result)
            row.update({f"w{i}": value for i, value in enumerate(result["weights"], 1)})
            if result["analysis"]:
                details = result["analysis"]
                row.update({field: details[field] for field in
                            ("model_coverage_percentage", "calculation_difference", "calculation_status")})
                row.update({f"{key}_{field}": value for key, criterion in details["criteria"].items()
                            for field, value in criterion.items()})
            rows.append(row)

    return csv_text(rows, fields)


def main():
    parser = argparse.ArgumentParser(description="Evaluate Jira requirements and Gherkin suites with GigaChat")

    parser.add_argument("--model", default="GigaChat-2")

    parser.add_argument(
        "--input",
        default=str(
            ROOT / "dataset/synthetic-jira-tickets-expanded.csv"
        )
    )

    parser.add_argument(
        "--features",
        default=str(
            ROOT / "dataset/benchmark_feautures"
        )
    )

    parser.add_argument("--limit", type=int, help="Cases to select (default: 1 online, or all with --split or --dry-run)")
    parser.add_argument("--max-attempts", type=int, default=3, help="Maximum attempts per requirement (default: 3)")
    parser.add_argument("--timeout", type=float, help="SDK request timeout in seconds (default: SDK settings)")

    parser.add_argument(
        "--output", help="Base path for output JSON and CSV (default under results/)"
    )
    parser.add_argument("--overwrite", action="store_true", help="Replace existing output JSON and CSV")

    parser.add_argument(
        "--dry-run", action="store_true", help="Show selected IDs without calling the API or writing files"
    )

    parser.add_argument(
        "--prompt",
        choices=["original", "neutral", "weighted"],
        default="original",
        help="Prompt type for coverage evaluation"
    )

    weights_group = parser.add_mutually_exclusive_group()
    weights_group.add_argument("--weights", nargs=4, metavar="W", help="Four nonincreasing weights summing to 1")
    weights_group.add_argument("--weights-from", help="Optimizer summary.json with optimized weights")
    parser.add_argument("--split", help="Frozen split JSON; evaluate all listed IDs by default")
    parser.add_argument("--partition", choices=["all", "train", "test"], default="all")

    args = parser.parse_args()
    with cli_errors(parser):
        run_evaluation(args)


def run_evaluation(args):
    weighted = args.prompt == "weighted"
    if (args.weights or args.weights_from) and not weighted:
        raise ValueError("Custom weights require --prompt weighted")
    if args.partition != "all" and not args.split:
        raise ValueError("--partition requires --split")
    if (args.limit is not None and args.limit < 1) or args.max_attempts < 1:
        raise ValueError("Limit and attempts must be positive")
    if args.timeout is not None and (not math.isfinite(args.timeout) or args.timeout <= 0):
        raise ValueError("--timeout must be a finite positive number")

    weights_report = load_data(args.weights_from) if args.weights_from else None
    if args.weights_from:
        try:
            weights = validate_weights(weights_report["weights"]["optimized"])
        except (TypeError, ValueError, KeyError) as error:
            raise ValueError(f"{args.weights_from}: invalid weights.optimized ({error})") from error
    else:
        weights = validate_weights(args.weights or AUTHOR_WEIGHTS)

    stories = load_requirements(args.input)
    features = find_features(args.features)
    ids = sorted(stories.keys() & features.keys())

    print(f"Requirements: {len(stories)}")
    print(f"Gherkin files: {len(features)}")
    print(f"Matched records: {len(ids)}")

    if args.split:
        from weight_optimizer import load_split

        split = load_split(args.split)
        if weights_report and any(weights_report.get(key) != split[key] for key in ("train_ids", "test_ids")):
            raise ValueError(f"{args.weights_from} and {args.split} use different split IDs")
        partitions = ("train", "test") if args.partition == "all" else (args.partition,)
        selected = sorted(jira_id for part in partitions for jira_id in split[f"{part}_ids"])
        missing = sorted(set(selected) - set(ids))
        if missing:
            raise ValueError(f"{args.split}: no matching requirement and Gherkin file for IDs {missing}")
        ids = selected

    limit = args.limit if args.limit is not None else (len(ids) if args.split or args.dry_run else 1)
    if not ids or len(ids) < limit:
        raise ValueError(f"{args.input} / {args.features}: insufficient matching records (requested limit: {limit}, found: {len(ids)})")
    ids = ids[:limit]

    if args.dry_run:
        for jira_id in ids:
            print(jira_id, features[jira_id].name)
        return

    output = args.output or ("results/weighted_run" if weighted else "results/gigachat_test")
    paths = result_paths(output)
    inputs = [args.input, *(features[jira_id] for jira_id in ids)]
    inputs.extend(path for path in (args.split, args.weights_from) if path is not None)
    with reserve_outputs(paths, args.overwrite, inputs=inputs):
        evaluate_selection(args, stories, features, ids, weights, paths)


def evaluate_selection(args, stories, features, ids, weights, paths):
    try:
        from gigachat import GigaChat
    except ImportError as error:
        raise ValueError("GigaChat SDK is unavailable. Install requirements.txt.") from error

    try:
        settings = client_settings()
        if args.timeout is not None:
            settings["timeout"] = args.timeout
        # Keep one application-level attempt per call, even if the SDK has separate retry settings.
        client = GigaChat(model=args.model, max_retries=0, **settings)
    except Exception as error:
        raise ValueError(f"Could not configure GigaChat ({type(error).__name__}). Check credentials and SDK settings.") from None

    results = []
    weighted = args.prompt == "weighted"
    with client as client:
        for index, jira_id in enumerate(ids, 1):
            print(f"[{index}/{len(ids)}] Jira ID: {jira_id}")
            path = features[jira_id]
            with record_context(path, jira_id):
                gherkin = path.read_text(encoding="utf-8-sig")
            try:
                result = evaluate(client, stories[jira_id], gherkin, args.max_attempts, args.prompt, weights, model=args.model)
            except APIRequestError as error:
                results.append(error.result)
                persist_results(results, paths, weighted, args.overwrite or len(results) > 1)
                raise ValueError(f"Jira ID {jira_id}: {error}. Results through this attempt saved to {paths[0]}") from None
            results.append(result)
            persist_results(results, paths, weighted, args.overwrite or len(results) > 1)
            print(f"Coverage: {result['coverage_percentage']} | Attempts: {result['total_attempts']} | Status: {result['status']}")
    print("Evaluation completed")


if __name__ == "__main__":
    main()
