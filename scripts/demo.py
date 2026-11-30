"""Demonstrate metrics, weight optimization and replay without API calls."""

from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analysis import calculate_metrics
from cross_validation import PROTECTED_INPUTS
from evaluator import save_results
from project_io import cli_errors, load_data, new_run_directory, write_json
from replay import replay_row
from scripts._common import ROOT, TRUTH, WEIGHTED, output_parser, score_columns, table
from weight_optimizer import OPTIMIZATION_FILES, load_split, optimize, save_optimization
from weighted import CRITERIA


def show_metrics(metrics):
    print(f"  MAAE={metrics['MAAE']:g} п.п.   APS={metrics['APS']:g}   PMR={metrics['PMR']:g}%   CMR={metrics['CMR']:g}%")
    print(f"  ECR@1={metrics['ECR@1']:g}%   SR={metrics['success_rate']:g}%   Среднее число попыток={metrics['mean_attempts']:g}")


def show_scores(rows, fields):
    print("  ID |   q1 |   q2 |   q3 |   q4 | " + " | ".join(fields.values()))
    for row in rows:
        scores = " | ".join(f"{row[f'q{i}']:4g}" for i in range(1, 5))
        print(f"  {row['jira_id']:2} | {scores} | " + " | ".join(f"{row[field]:g}" for field in fields))


def demo_optimization(output):
    inputs = ROOT / "data/illustration"
    scores = load_data(inputs / "predictions.csv")
    summary, predictions, grid = optimize(scores, load_data(inputs / "truth.csv"), load_split(inputs / "split.json"))
    directory = output / "illustration"
    directory.mkdir()
    save_optimization([directory / name for name in OPTIMIZATION_FILES], summary, predictions, grid, False)
    score_by_id = {int(row["jira_id"]): row for row in scores}
    rows = [{**row, **{f"q{i}": float(score_by_id[row["jira_id"]][f"{key}_score"]) for i, key in enumerate(CRITERIA, 1)}}
            for row in predictions]
    table(directory / "illustration.csv", rows)
    for name, weights in (("Исходные веса", summary["weights"]["author"]), ("Подобранные веса", summary["weights"]["optimized"])):
        print(f"  {name}: " + " / ".join(f"{weight:g}" for weight in weights))
    show_scores(rows, {"author_prediction": "Исходный прогноз", "optimized_prediction": "После подбора", "reference": "Эталон"})
    for label, part in (("Обучающая", "train"), ("Проверочная", "test")):
        print(f"  {label} MAAE: {summary[part]['author_maae']:g} → {summary[part]['optimized_maae']:g} п.п.")


def demo_replay(output):
    ids = {1, 2, 3}
    saved = [row for row in load_data(WEIGHTED / "weighted_ultra_100.json") if row["jira_id"] in ids]
    if {row["jira_id"] for row in saved} != ids:
        raise ValueError("The saved Ultra archive must contain demonstration IDs 1–3")
    rows = [replay_row(row) for row in saved]
    truth = load_data(TRUTH)
    metrics = calculate_metrics(rows, truth)
    saved_by_id = {int(row["jira_id"]): float(row["coverage_percentage"]) for row in truth}
    details = []
    for row in rows:
        reference = saved_by_id[row["jira_id"]]
        details.append({"jira_id": row["jira_id"], **score_columns(row), "prediction": row["coverage_percentage"],
                        "reference": reference, "absolute_error": abs(row["coverage_percentage"] - reference)})
    directory = output / "ultra-replay"
    save_results(rows, directory / "replay", weighted=True)
    table(directory / "details.csv", details)
    write_json(directory / "metrics.json", metrics)
    show_scores(details, {"prediction": "Прогноз", "reference": "Эталон", "absolute_error": "Ошибка"})
    show_metrics(metrics)


def main():
    parser = output_parser(__doc__, "demo")
    args = parser.parse_args()
    with cli_errors(parser):
        output = new_run_directory(args.output, PROTECTED_INPUTS)
        print("1. Расчёт метрик на демонстрационных данных")
        data = ROOT / "data"
        metrics = calculate_metrics(load_data(data / "demo_predictions.csv"), load_data(data / "demo_truth.csv"))
        write_json(output / "metrics.json", metrics)
        show_metrics(metrics)
        print("\n2. Подбор коэффициентов на примере из раздела 2.7")
        demo_optimization(output)
        print("\n3. Ultra, ID 1–3. Пересчёт сохранённых ответов без запросов к GigaChat")
        demo_replay(output)
    print(f"\nРезультаты: {output}")


if __name__ == "__main__":
    main()
