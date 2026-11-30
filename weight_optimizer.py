import argparse
import json
import random
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

from project_io import (cli_errors, coverage_score, csv_text, index_records, load_data,
                        record_context, reserve_outputs, write_json, write_text)
from weighted import AUTHOR_WEIGHTS, CRITERIA, aggregate, criterion_scores, rational


DEFAULT_MIN_WEIGHT = "0.1"
SPLIT_STRATEGIES = ("random70", "random50", "even-odd", "odd-even", "random5fold")
OPTIMIZATION_FILES = ("summary.json", "predictions.csv", "grid.csv", "maae.svg", "weights.svg")


def index_references(rows, source):
    references = {}
    for jira_id, row in index_records(rows, source=source).items():
        with record_context(source, jira_id):
            value = rational(row.get("coverage_percentage"))
            if not 0 <= value <= 100:
                raise ValueError("'coverage_percentage' must be a number from 0 to 100")
            references[jira_id] = value
    return references


def make_split(ids, seed, strategy="random70", fold=None):
    ids = sorted(set(ids))
    if len(ids) < 2:
        raise ValueError("At least two IDs are required")
    if strategy in ("even-odd", "odd-even"):
        if fold is not None:
            raise ValueError("--fold is only valid with random5fold")
        parity = 0 if strategy == "even-odd" else 1
        train = [i for i in ids if i % 2 == parity]
        test = [i for i in ids if i % 2 != parity]
        if not train or not test:
            raise ValueError("Both parity groups must be nonempty")
        return {"strategy": strategy, "train_ids": train, "test_ids": test}
    if strategy == "random5fold":
        if type(seed) is not int or type(fold) is not int or not 1 <= fold <= 5 or len(ids) < 5:
            raise ValueError("Five-fold splitting requires an integer seed, fold 1..5 and at least five IDs")
        random.Random(seed).shuffle(ids)
        test = ids[fold - 1::5]
        test_set = set(test)
        return {"strategy": strategy, "seed": seed, "fold": fold,
                "train_ids": sorted(i for i in ids if i not in test_set), "test_ids": sorted(test)}
    if fold is not None:
        raise ValueError("--fold is only valid with random5fold")
    if strategy not in ("random70", "random50"):
        raise ValueError(f"Unknown split strategy: {strategy}")
    random.Random(seed).shuffle(ids)
    cutoff = min(len(ids) - 1, max(1, (7 * len(ids) // 10 if strategy == "random70" else len(ids) // 2)))
    split = {"seed": seed, "train_ids": sorted(ids[:cutoff]), "test_ids": sorted(ids[cutoff:])}
    # Preserve the exact legacy 70/30 JSON schema.
    if strategy != "random70":
        split["strategy"] = strategy
    return split


def load_split(path):
    split = load_data(path)
    if not isinstance(split, dict):
        raise ValueError(f"{path}: expected a split JSON object")
    train, test = split.get("train_ids"), split.get("test_ids")
    if any(not isinstance(ids, list) or not ids or
           any(type(i) is not int or i < 1 for i in ids) or len(set(ids)) != len(ids)
           for ids in (train, test)):
        raise ValueError(f"{path}: expected nonempty lists of unique positive integer train and test IDs")
    if set(train) & set(test):
        raise ValueError(f"{path}: train and test IDs overlap")
    strategy = split.get("strategy", "random70")
    seed = split.get("seed")
    if strategy in ("random70", "random50") and type(seed) is not int:
        raise ValueError(f"{path}: expected an integer seed for random splitting")
    try:
        expected = make_split(train + test, seed, strategy, split.get("fold"))
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    if expected != split:
        raise ValueError(f"{path}: split does not match the specified strategy")
    return split


def weight_grid(min_weight=DEFAULT_MIN_WEIGHT, max_deviation=None):
    # Work in integer units of 0.05 to compare candidates exactly.
    lower = rational(min_weight)
    units = lower * 20
    if units.denominator != 1 or not 1 <= units <= 5:
        raise ValueError("min_weight must be 0.05, 0.10, 0.15, 0.20 or 0.25")
    deviation = rational(max_deviation) if max_deviation is not None else None
    if deviation is not None and not 0 <= deviation <= 1:
        raise ValueError("max_deviation must be between 0 and 1")
    author = tuple(map(rational, AUTHOR_WEIGHTS))
    for fourth in range(int(units), 6):
        for third in range(fourth, (20 - fourth) // 3 + 1):
            for second in range(third, (20 - fourth - third) // 2 + 1):
                first = 20 - second - third - fourth
                weights = tuple(Fraction(value, 20) for value in (first, second, third, fourth))
                if deviation is None or all(abs(w - a) <= deviation for w, a in zip(weights, author)):
                    yield weights


def collect(ids, predictions, truth, source):
    cases, skipped = [], []
    for jira_id in ids:
        prediction = predictions[jira_id]
        if prediction.get("status") == "failed":
            skipped.append(jira_id)
            continue
        with record_context(source, jira_id):
            analysis = prediction.get("analysis")
            values = (analysis["criteria"][key]["score"] if analysis else prediction[f"{key}_score"]
                      for key in CRITERIA)
            cases.append((jira_id, criterion_scores(values), truth[jira_id]))
    if not cases:
        raise ValueError("No successful weighted evaluations in a partition")
    return cases, skipped


def maae(cases, weights):
    return sum(abs(aggregate(scores, weights) - reference)
               for _, scores, reference in cases) / len(cases)


def optimize(predictions, truth, split, min_weight=DEFAULT_MIN_WEIGHT, max_deviation=None, *,
             prediction_source="predictions", truth_source="ground truth"):
    predictions = index_records(predictions, source=prediction_source)
    truth = index_references(truth, truth_source)
    for jira_id, row in predictions.items():
        with record_context(prediction_source, jira_id):
            status = row.get("status")
            if status not in ("completed", "failed"):
                raise ValueError("'status' must be 'completed' or 'failed'")
            value = row.get("coverage_percentage")
            if "coverage_percentage" in row and (status == "completed" or value not in (None, "")):
                coverage_score(value)
    train_ids, test_ids = set(split["train_ids"]), set(split["test_ids"])
    if train_ids & test_ids:
        raise ValueError("Train and test IDs overlap")
    ids = train_ids | test_ids
    for source, available in ((prediction_source, predictions), (truth_source, truth)):
        missing = sorted(ids.difference(available))
        if missing:
            raise ValueError(f"{source}: missing records for Jira IDs {missing}")
    train, train_failed = collect(split["train_ids"], predictions, truth, prediction_source)
    author = tuple(map(rational, AUTHOR_WEIGHTS))
    # Resolve equal objectives by distance to the author weights, then lexicographically.
    candidates = sorted((maae(train, weights),
                         sum(abs(a - b) for a, b in zip(author, weights)), weights)
                        for weights in weight_grid(min_weight, max_deviation))
    if not candidates:
        raise ValueError("No feasible weight vectors")
    best = candidates[0][2]
    test, test_failed = collect(split["test_ids"], predictions, truth, prediction_source)
    summary = {
        **split,
        "weights": {"author": list(AUTHOR_WEIGHTS), "optimized": list(map(float, best))},
        "train": {"author_maae": float(maae(train, author)),
                  "optimized_maae": float(candidates[0][0]), "failed_ids": train_failed},
        "test": {"author_maae": float(maae(test, author)),
                 "optimized_maae": float(maae(test, best)), "failed_ids": test_failed},
        "candidate_count": len(candidates),
    }
    if rational(min_weight) != Fraction(1, 20) or max_deviation is not None:
        summary["constraints"] = {"min_weight": float(rational(min_weight)), "step": 0.05,
                                  "max_deviation": None if max_deviation is None else float(rational(max_deviation))}
    rows = []
    for partition, cases in (("train", train), ("test", test)):
        for jira_id, scores, reference in cases:
            author_score, best_score = aggregate(scores, author), aggregate(scores, best)
            rows.append({
                "partition": partition, "jira_id": jira_id, "reference": float(reference),
                "author_prediction": float(author_score), "optimized_prediction": float(best_score),
                "author_absolute_error": float(abs(author_score - reference)),
                "optimized_absolute_error": float(abs(best_score - reference)),
            })
    grid = [{"train_maae": float(error), **{f"w{i}": float(w) for i, w in enumerate(weights, 1)}}
            for error, _, weights in candidates]
    return summary, rows, grid


def chart_svg(title, groups):
    width, height = 650, 110 + 65 * len(groups)
    scale = 330 / (max(value for _, pairs in groups for _, value in pairs) or 1)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="sans-serif" fill="#18263a">',
             f'<text x="24" y="34" font-size="21">{escape(title)}</text>']
    colors = ("#245b91", "#137e69")
    for index, (label, pairs) in enumerate(groups):
        y = 70 + index * 65
        parts.append(f'<text x="24" y="{y + 16}">{escape(label)}</text>')
        for series, (_, value) in enumerate(pairs):
            shift = y + series * 20
            length = value * scale
            parts.append(f'<rect x="165" y="{shift}" width="{length:.2f}" height="15" fill="{colors[series]}"/>')
            parts.append(f'<text x="{172 + length:.2f}" y="{shift + 13}" font-size="13">{value:.4g}</text>')
    for index, (label, _) in enumerate(groups[0][1]):
        x = 24 + 250 * index
        y = height - 27
        parts.append(f'<rect x="{x}" y="{y}" width="14" height="14" fill="{colors[index]}"/>')
        parts.append(f'<text x="{x + 21}" y="{y + 12}" font-size="14">{escape(label)}</text>')
    parts.append("</g></svg>")
    return "\n".join(parts)


def split_main():
    parser = argparse.ArgumentParser(description="Freeze a random or parity-based split before evaluation")
    parser.add_argument("--truth", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--overwrite", action="store_true", help="Replace the existing split file")
    parser.add_argument("--strategy", choices=SPLIT_STRATEGIES, default="random70",
                        help="Random 70/30 or 50/50, even or odd IDs for training, or one of five random folds (default: random70)")
    parser.add_argument("--fold", type=int, choices=range(1, 6), help="Fold 1..5 for random5fold")
    args = parser.parse_args()
    with cli_errors(parser):
        split = make_split(index_references(load_data(args.truth), args.truth), args.seed, args.strategy, args.fold)
        with reserve_outputs((args.output,), args.overwrite, inputs=(args.truth,)):
            write_json(args.output, split, overwrite=args.overwrite)
    print(f"Train: {len(split['train_ids'])}; test: {len(split['test_ids'])}. Saved to {args.output}")


def main():
    parser = argparse.ArgumentParser(description="Fit weights on train IDs and compare on held-out IDs offline")
    parser.add_argument("--input", required=True)
    parser.add_argument("--truth", required=True)
    parser.add_argument("--split", required=True)
    parser.add_argument("--output", type=Path, required=True, help="Directory for the summary, prediction and grid tables, and charts")
    parser.add_argument("--overwrite", action="store_true", help="Replace the existing optimization files in the output directory")
    parser.add_argument("--min-weight", default=DEFAULT_MIN_WEIGHT,
                        help="Minimum candidate weight, in steps of 0.05 (default: 0.1, 34 candidates; use 0.05 for the historical 64)")
    parser.add_argument("--max-deviation", help="Maximum absolute deviation per weight from author weights (e.g. 0.1, 26 candidates with the default minimum)")
    args = parser.parse_args()
    with cli_errors(parser):
        split = load_split(args.split)
        summary, rows, grid = optimize(load_data(args.input), load_data(args.truth), split, args.min_weight,
                                       args.max_deviation, prediction_source=args.input, truth_source=args.truth)
        paths = [args.output / name for name in OPTIMIZATION_FILES]
        with reserve_outputs(paths, args.overwrite, inputs=(args.input, args.truth, args.split)):
            save_optimization(paths, summary, rows, grid, args.overwrite)
    print(json.dumps(summary, indent=2))


def save_optimization(paths, summary, rows, grid, overwrite):
    summary_path, predictions_path, grid_path, maae_path, weights_path = paths
    maae_chart = chart_svg("Средняя абсолютная ошибка (п. п.)", [
        (label, [("Авторские", summary[part]["author_maae"]),
                 ("Подобранные", summary[part]["optimized_maae"])])
        for part, label in (("train", "Подбор"), ("test", "Проверка"))
    ])
    weights_chart = chart_svg("Веса критериев", [
        (f"Критерий {i}", [("Авторские", a), ("Подобранные", b)])
        for i, (a, b) in enumerate(zip(AUTHOR_WEIGHTS, summary["weights"]["optimized"]), 1)
    ])
    write_text(predictions_path, csv_text(rows, list(rows[0])), overwrite)
    write_text(grid_path, csv_text(grid, list(grid[0])), overwrite)
    write_text(maae_path, maae_chart, overwrite)
    write_text(weights_path, weights_chart, overwrite)
    write_json(summary_path, summary, overwrite=overwrite)


if __name__ == "__main__":
    main()
