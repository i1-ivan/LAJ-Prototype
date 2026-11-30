"""Apply the current weighted acceptance rule to recorded attempts in order."""
import argparse
from pathlib import Path

from evaluator import save_results
from project_io import cli_errors, index_records, integer, load_data, record_context
from weighted import parse_weighted_response, validate_weights


def replay_row(source):
    if source.get("prompt_type") != "weighted" or source.get("result_origin") == "offline_replay":
        raise ValueError("Expected a weighted API evaluation with its original attempt log")
    jira_id = integer(source.get("jira_id"), "jira_id", 1)
    weights = validate_weights(source["weights"])
    attempts = source["attempts_log"]
    if (not isinstance(attempts, list) or not attempts
            or len(attempts) != integer(source.get("total_attempts"), "total_attempts", 1)
            or any(not isinstance(entry, dict) or type(entry.get("attempt")) is not int or entry["attempt"] != index
                   for index, entry in enumerate(attempts, 1))):
        raise ValueError(f"Incomplete or unordered attempt log for Jira {jira_id}")
    result = None
    checked = []
    for entry in attempts:
        record = dict(entry)
        checked.append(record)
        if entry.get("api_error") and entry.get("response") is None:
            continue
        try:
            raw = entry.get("response")
            if not isinstance(raw, str):
                raise ValueError("Missing or invalid response content")
            result = parse_weighted_response(raw, jira_id, weights)
        except (ValueError, TypeError, RecursionError) as error:
            record["validation_error"] = str(error)
        else:
            record.pop("validation_error", None)
            break
    last = checked[-1]
    return {
        "result_origin": "offline_replay",
        "source_total_attempts": len(attempts),
        "selected_attempt": last["attempt"] if result is not None else None,
        "jira_id": jira_id, "model": source["model"],
        "prompt_type": "weighted", "weights": list(weights),
        "status": "completed" if result is not None else "failed",
        "coverage_percentage": result["coverage_percentage"] if result is not None else None,
        "analysis": result,
        "total_attempts": len(checked), "attempts_log": checked,
        "eval_time": None, "prompt_tokens": last.get("prompt_tokens"),
        "completion_tokens": last.get("completion_tokens"),
    }


def main():
    parser = argparse.ArgumentParser(description="Replay weighted replies offline or export a CSV from saved evaluation JSON")
    parser.add_argument("--input", required=True, type=Path, help="Evaluation JSON with recorded replies")
    parser.add_argument("--output", required=True, type=Path, help="Directory for replay.json and replay.csv")
    parser.add_argument("--overwrite", action="store_true", help="Replace the existing export files")
    parser.add_argument("--export-saved", action="store_true",
                        help="Export stored records as-is for CSV recovery, without re-evaluating replies")
    args = parser.parse_args()
    with cli_errors(parser):
        if args.input.suffix.lower() != ".json":
            raise ValueError(f"{args.input}: expected evaluation JSON")
        source = index_records(load_data(args.input), source=args.input)
        results = []
        weighted = True
        if args.export_saved:
            modes = {row.get("prompt_type") == "weighted" for row in source.values()}
            if len(modes) != 1:
                raise ValueError(f"{args.input}: expected one evaluation format (direct or weighted)")
            weighted = modes.pop()
        for jira_id, row in source.items():
            with record_context(args.input, jira_id):
                if row.get("status") not in ("completed", "failed"):
                    raise ValueError("'status' must be 'completed' or 'failed'")
                if args.export_saved and weighted:
                    validate_weights(row["weights"])
                    if row.get("analysis") is not None and not isinstance(row["analysis"], dict):
                        raise ValueError("'analysis' must be an object or null")
                results.append(row if args.export_saved else replay_row(row))
        save_results(results, args.output / "replay", weighted=weighted, overwrite=args.overwrite, inputs=(args.input,))
    if args.export_saved:
        print(f"Exported {len(results)} saved records to {args.output}")
    else:
        print(f"Accepted {sum(row['status'] == 'completed' for row in results)} / {len(results)}")
