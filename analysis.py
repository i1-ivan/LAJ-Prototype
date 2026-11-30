
import argparse
import json
from math import isfinite
from pathlib import Path
from statistics import mean

from project_io import (cli_errors, coverage_score, index_records, integer, load_data,
                        record_context, reserve_outputs, write_json)

def calculate_metrics(predictions, ground_truth, *, prediction_source="predictions", truth_source="ground truth"):
    reference = {}
    for jira_id, row in index_records(ground_truth, source=truth_source).items():
        with record_context(truth_source, jira_id):
            reference[jira_id] = coverage_score(row.get("coverage_percentage"))
    predictions = index_records(predictions, source=prediction_source)

    errors = []
    attempts = []
    first_success = 0
    failed = 0

    for jira_id, row in predictions.items():
        with record_context(prediction_source, jira_id):
            if jira_id not in reference:
                raise ValueError(f"No reference in {truth_source}")
            count = integer(row.get("total_attempts"), "total_attempts", 1)
            attempts.append(count)
            status = row.get("status", "completed")
            if status not in ("completed", "failed"):
                raise ValueError("'status' must be 'completed' or 'failed'")
            predicted = row.get("coverage_percentage")
            if status == "failed":
                if predicted is not None and predicted != "":
                    coverage_score(predicted)
                failed += 1
                continue
            errors.append(abs(coverage_score(predicted) - reference[jira_id]))
            if count == 1:
                first_success += 1

    n = len(predictions)
    successful = len(errors)


    # Точность рассчитывается по успешным оцениваниям
    maae = mean(errors) if successful else None

    metrics = {
        "evaluations": n,
        "successful": successful,
        "failed": failed,
        "success_rate": 100 * successful / n,

        "MAAE": maae,
        "APS": 100 - maae if successful else None,

        "PMR": (
            100 * sum(e < 1e-9 for e in errors) / successful
            if successful else None
        ),

        "CMR": (
            100 * sum(e <= 5 + 1e-9 for e in errors) / successful
            if successful else None
        ),

        # Надёжность рассчитывается по всем оцениваниям
        "ECR@1": 100 * first_success / n,
        "mean_attempts": mean(attempts)
    }

    return {
        key: round(value, 4) if value is not None else None
        for key, value in metrics.items()
    }

def main():
    parser = argparse.ArgumentParser(description="Calculate coverage metrics from saved predictions")

    parser.add_argument("--input", required=True)
    parser.add_argument("--truth", required=True)
    parser.add_argument(
        "--output",
        type=Path, default="results/metrics.json"
    )
    parser.add_argument("--overwrite", action="store_true", help="Replace the existing output file")
    parser.add_argument("--input-rate", type=float, help="Price per 1 million input tokens")
    parser.add_argument("--output-rate", type=float, help="Price per 1 million output tokens")

    args = parser.parse_args()

    with cli_errors(parser):
        predictions = load_data(args.input)
        ground_truth = load_data(args.truth)
        metrics = calculate_metrics(predictions, ground_truth, prediction_source=args.input, truth_source=args.truth)
        if args.input_rate is not None or args.output_rate is not None:
            if args.input_rate is None or args.output_rate is None:
                parser.error("Both token rates are required")
            metrics.update(calculate_costs(predictions, metrics, args.input_rate, args.output_rate, source=args.input))
        with reserve_outputs((args.output,), args.overwrite, inputs=(args.input, args.truth)):
            write_json(args.output, metrics, indent=4, overwrite=args.overwrite)
    print(json.dumps(metrics, indent=4))
    print(f"\nResults saved to: {args.output}")

def token_usage(row):
    count = integer(row.get("total_attempts"), "total_attempts", 1)
    source_count = row.get("source_total_attempts")
    source_count = count if source_count in (None, "") else integer(source_count, "source_total_attempts", count)
    attempts = row.get("attempts_log")
    if attempts is None or attempts == "":
        attempts = []
    if not isinstance(attempts, list):
        raise ValueError("'attempts_log' must be an array")
    positions = set()
    for attempt in attempts:
        position = integer(attempt.get("attempt"), "attempt", 1)
        if position > count or position in positions:
            raise ValueError("'attempts_log' contains an invalid or duplicate attempt number")
        positions.add(position)
    # Legacy CSV has only the last attempt's counters. The same counters can
    # fill a missing final entry in JSON without counting that attempt twice.
    final = next((attempt for attempt in attempts if int(attempt["attempt"]) == count), {})
    attempts = [attempt for attempt in attempts if int(attempt["attempt"]) != count]
    attempts.append({field: final.get(field) if final.get(field) not in (None, "") else row.get(field)
                     for field in ("prompt_tokens", "completion_tokens")})
    complete = len(attempts) == source_count
    totals = []
    for field in ("prompt_tokens", "completion_tokens"):
        values = [integer(attempt[field], field, 0) for attempt in attempts if attempt.get(field) not in (None, "")]
        totals.append(sum(values))
        complete = complete and len(values) == source_count
    return totals[0], totals[1], complete


# Расчёт стоимости оценивания по методике статьи
def calculate_costs(predictions, metrics, input_rate, output_rate, *, source="predictions"):
    if any(not isfinite(r) or r < 0
           for r in (input_rate, output_rate)):
        raise ValueError("Invalid token pricing")

    prompt_tokens = completion_tokens = incomplete = 0
    for jira_id, row in index_records(predictions, source=source).items():
        with record_context(source, jira_id):
            prompt, completion, complete = token_usage(row)
        prompt_tokens += prompt
        completion_tokens += completion
        incomplete += not complete
    nominal_cost = ((prompt_tokens * input_rate + completion_tokens * output_rate) / (1000 * len(predictions))
                    if not incomplete else None)
    ecr = metrics["ECR@1"]
    aps = metrics["APS"]
    adjusted_cost = nominal_cost * 100 / ecr if nominal_cost is not None and ecr > 0 else None

    return {
        "token_usage_complete": not incomplete,
        "evaluations_with_incomplete_token_usage": incomplete,
        "known_prompt_tokens": prompt_tokens,
        "known_completion_tokens": completion_tokens,
        "cost_nominal": round(nominal_cost, 6) if nominal_cost is not None else None,
        "cost_adjusted": (
            round(adjusted_cost, 6)
            if adjusted_cost is not None else None
        ),
        "value_nominal": (
            round(aps / nominal_cost, 6)
            if aps is not None and nominal_cost is not None and nominal_cost > 0 else None
        ),
        "value_adjusted": (
            round(aps / adjusted_cost, 6)
            if aps is not None and adjusted_cost is not None
            and adjusted_cost > 0 else None
        )
    }


if __name__ == "__main__":
    main()
