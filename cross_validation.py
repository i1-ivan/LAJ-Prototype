"""Five-fold evaluation of the weight optimizer on saved predictions."""

import argparse
from collections import Counter
from math import fsum
from pathlib import Path

from project_io import cli_errors, csv_text, index_records, load_data, new_run_directory, write_json, write_text
from weight_optimizer import DEFAULT_MIN_WEIGHT, OPTIMIZATION_FILES, make_split, optimize, save_optimization


ROOT = Path(__file__).resolve().parent
PROTECTED_INPUTS = tuple(ROOT / name for name in ("experiments", "data", "dataset", "external", "assets"))
FOLD_COUNT = 5


def cross_validate(predictions, truth, seed=42, min_weight=DEFAULT_MIN_WEIGHT, max_deviation=None):
    """Reuse random5fold and fit only on the training IDs of each block."""
    ids = set(index_records(predictions, source="predictions"))
    splits = [make_split(ids, seed, "random5fold", fold) for fold in range(1, FOLD_COUNT + 1)]
    if Counter(jira_id for split in splits for jira_id in split["test_ids"]) != Counter(ids):
        raise ValueError("Held-out blocks must cover each input ID exactly once")
    if any(set(split["train_ids"]) & set(split["test_ids"]) or
           set(split["train_ids"]) | set(split["test_ids"]) != ids for split in splits):
        raise ValueError("Each split must partition all input IDs into disjoint sets")

    folds = []
    for split in splits:
        try:
            summary, predictions_by_id, grid = optimize(predictions, truth, split, min_weight, max_deviation)
        except ValueError as error:
            raise ValueError(f"Fold {split['fold']}: {error}") from error
        counts = {}
        for part in ("train", "test"):
            planned = len(split[f"{part}_ids"])
            counts[part] = {"planned": planned, "successful": planned - len(summary[part]["failed_ids"])}
        folds.append((dict(summary, counts=counts), predictions_by_id, grid))
    held_out = [row for _, rows, _ in folds for row in rows if row["partition"] == "test"]
    successful = len(held_out)
    # Mean over individual successes equals the fold means weighted by their sample sizes.
    pooled = {f"{kind}_maae": fsum(row[f"{kind}_absolute_error"] for row in held_out) / successful
              for kind in ("author", "optimized")}
    first_summary = folds[0][0]
    return {
        "strategy": "random5fold", "seed": seed, "fold_count": FOLD_COUNT,
        "author_weights": first_summary["weights"]["author"],
        "constraints": first_summary.get("constraints", {"min_weight": 0.05, "step": 0.05, "max_deviation": None}),
        "candidate_count": first_summary["candidate_count"],
        "held_out": {"planned": len(ids), "successful": successful, **pooled},
        "folds": [summary for summary, _, _ in folds],
    }, folds


def fold_table(summary):
    rows = []
    for fold in summary["folds"]:
        rows.append({"fold": fold["fold"], **{f"w{i}": weight for i, weight in enumerate(fold["weights"]["optimized"], 1)},
                     **{f"{part}_{key}": value for part, counts in fold["counts"].items() for key, value in counts.items()},
                     **{f"{part}_{key}": round(fold[part][key], 4) for part in ("train", "test")
                        for key in ("author_maae", "optimized_maae")},
                     "candidate_count": fold["candidate_count"]})
    return rows


def save_cross_validation(output, summary, folds):
    for fold, rows, grid in folds:
        directory = output / f"fold-{fold['fold']}"
        directory.mkdir(parents=True, exist_ok=False)
        save_optimization([directory / name for name in OPTIMIZATION_FILES], fold, rows, grid, False)
    table = fold_table(summary)
    write_text(output / "folds.csv", csv_text(table, list(table[0])))
    write_json(output / "summary.json", summary)


def main():
    parser = argparse.ArgumentParser(description="Run the fixed five-fold protocol on saved evaluations, without API calls")
    parser.add_argument("--input", required=True, type=Path, help="Weighted evaluation JSON or CSV")
    parser.add_argument("--truth", required=True, type=Path, help="Expert reference coverage CSV or JSON")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for random5fold (default: 42)")
    parser.add_argument("--min-weight", default=DEFAULT_MIN_WEIGHT, help="Minimum candidate weight (default: 0.1, step: 0.05)")
    parser.add_argument("--max-deviation", help="Maximum absolute deviation per weight from author weights")
    parser.add_argument("--output", required=True, type=Path, help="New directory for the five blocks and the aggregate summary")
    args = parser.parse_args()
    with cli_errors(parser):
        summary, folds = cross_validate(load_data(args.input), load_data(args.truth), args.seed, args.min_weight, args.max_deviation)
        output = new_run_directory(args.output, PROTECTED_INPUTS)
        save_cross_validation(output, summary, folds)
    result = summary["held_out"]
    print(f"Successes: {result['successful']}/{result['planned']}; pooled MAAE "
          f"{result['author_maae']:.4f} -> {result['optimized_maae']:.4f} pp")
    print(f"Results: {output}")
