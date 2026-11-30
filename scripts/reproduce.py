"""Recalculate the numerical report tables using archived data only."""

import math
from pathlib import Path
from statistics import mean
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analysis import calculate_metrics
from cross_validation import PROTECTED_INPUTS, cross_validate, fold_table, save_cross_validation
from project_io import cli_errors, index_records, load_data, new_run_directory, write_json, write_text
from replay import replay_row
from scripts._common import EXPERIMENTS, EXTERNAL_TRUTH, ROOT, TRUTH, WEIGHTED, output_parser, score_columns, table
from weight_optimizer import load_split, optimize


MODELS = {
    "GigaChat-2": "gigachat2", "GigaChat-2-Pro": "gigachat2pro",
    "GigaChat-2-Max": "gigachat2max", "GigaChat-3-Ultra": "gigachat3ultra",
}
WEIGHTED_MODELS = {"pro": "GigaChat-2-Pro", "max": "GigaChat-2-Max", "ultra": "GigaChat-3-Ultra"}
ADDITIONAL = EXPERIMENTS / "additional"
ROUNDING_TOLERANCE = 0.00005 + 1e-12  # Half a unit in the last reported decimal place.
ARCHIVE_TOLERANCE = 1e-10


class Verification:
    def __init__(self):
        self.checks = []
        self.differences = []

    def compare(self, name, actual, expected, tolerance=ARCHIVE_TOLERANCE, *, csv_values=False):
        """Check named fields; archival CSV cells can represent numbers as text."""
        previous = len(self.differences)

        def visit(path, received, required):
            if isinstance(required, dict) and isinstance(received, dict):
                for key, value in required.items():
                    visit(f"{path}.{key}", received.get(key, "<missing>"), value)
                return
            if isinstance(required, list) and isinstance(received, list) and len(received) == len(required):
                for i, (item, value) in enumerate(zip(received, required, strict=True), 1):
                    label = " ".join(str(item[key]) for key in ("model", "mode", "variant", "run", "fold", "jira_id")
                                     if key in item) if isinstance(item, dict) else ""
                    visit(f"{path}[{i}{' ' + label if label else ''}]", item, value)
                return
            number = type(received) in (int, float)
            if number and type(required) in (int, float):
                matches = math.isclose(received, required, abs_tol=tolerance, rel_tol=0)
            elif csv_values and number and isinstance(required, str):
                try:
                    matches = math.isclose(received, float(required), abs_tol=tolerance, rel_tol=0)
                except ValueError:
                    matches = False
            else:
                matches = type(received) is type(required) and received == required
            if not matches:
                self.differences.append({"check": path, "expected": required, "actual": received})

        visit(name, actual, expected)
        self.checks.append({"name": name, "passed": len(self.differences) == previous})

    def result(self):
        return {"status": "mismatch" if self.differences else "passed", "check_count": len(self.checks),
                "passed_count": sum(check["passed"] for check in self.checks), "checks": self.checks,
                "differences": self.differences, "rounded_expected_absolute_tolerance": ROUNDING_TOLERANCE,
                "archived_absolute_tolerance": ARCHIVE_TOLERANCE}


def replay_checked(path, verification):
    archived = load_data(path)
    replayed = [replay_row(row) for row in archived]
    keys = ("jira_id", "status", "coverage_percentage", "total_attempts")
    verification.compare(f"Replay {path.stem}", [{key: row[key] for key in keys} for row in replayed],
                         [{key: row[key] for key in keys} for row in archived])
    return replayed


def metrics_checked(path, truth, verification, replayed=None, *, summary=None):
    metrics = calculate_metrics(load_data(path) if replayed is None else replayed, truth)
    verification.compare(f"CSV {path.stem}", metrics, calculate_metrics(load_data(path.with_suffix(".csv")), truth))
    saved = load_data(summary or path.with_name(f"{path.stem}_metrics.json"))
    verification.compare(f"Метрики {path.stem}", metrics, {key: saved[key] for key in metrics})
    return metrics


def fit_checked(name, fitted, archive, verification):
    summary, rows, grid = fitted
    verification.compare(f"{name} сводка и веса", summary, load_data(archive / "summary.json"))
    verification.compare(f"{name} индивидуальные прогнозы", rows, load_data(archive / "predictions.csv"), csv_values=True)
    verification.compare(f"{name} сетка", grid, load_data(archive / "grid.csv"), csv_values=True)


def gpt_reference(output, truth, verification):
    print("1. Пересчёт пяти опубликованных прогонов GPT-4o Mini")
    results = []
    for run in range(1, 6):
        folder = EXPERIMENTS / "reference/gpt4o-mini" / f"r{run}"
        metrics = calculate_metrics(load_data(folder / "jira_coverage_gpt-4o-mini.csv"), truth)
        archived = load_data(folder / "metrics.json")
        verification.compare(f"GPT-4o Mini, прогон {run}", metrics, {key: archived[key] for key in metrics if key in archived})
        results.append({"run": run, **metrics})
    aggregate = {key: round(mean(row[key] for row in results), 4) for key in ("MAAE", "APS", "PMR", "CMR", "ECR@1")}
    table(output / "tables/gpt4o_mini.csv", results)
    write_json(output / "gpt4o_mini_summary.json", aggregate)
    return {"runs": results, "aggregate": aggregate}


def direct_and_weighted(output, truth, gpt, verification):
    print("2. Пересчёт восьми прогонов original и neutral")
    by_mode = {model: {} for model in MODELS}
    direct = []
    for model, stem in MODELS.items():
        for mode in ("original", "neutral"):
            path = EXPERIMENTS / "main/direct" / f"{stem}_{mode}_r1.json"
            metrics = metrics_checked(path, truth, verification)
            by_mode[model][mode] = metrics["MAAE"]
            direct.append({"model": model, "mode": mode, **metrics})
    table(output / "tables/table_03_direct.csv", direct)

    print("3. Replay трёх полных weighted-прогонов")
    weighted, replayed = [], {}
    for key, model in WEIGHTED_MODELS.items():
        path = WEIGHTED / f"weighted_{key}_100.json"
        rows = replay_checked(path, verification)
        replayed[key] = rows
        metrics = metrics_checked(path, truth, verification, rows)
        by_mode[model]["weighted"] = metrics["MAAE"]
        weighted.append({"model": model, **metrics})
    table(output / "tables/table_04_weighted.csv", weighted)
    comparison = [{"model": "GPT-4o Mini", "original": gpt["aggregate"]["MAAE"], "neutral": None, "weighted": None}]
    comparison.extend({"model": model, **dict.fromkeys(("original", "neutral", "weighted")), **modes}
                      for model, modes in by_mode.items())
    table(output / "tables/table_05_comparison.csv", comparison)
    return direct, weighted, replayed


def reproduce_cv(output, truth, replayed, verification):
    group = EXPERIMENTS / "main/cross-validation"
    runs = []
    for number, (key, model) in enumerate((*WEIGHTED_MODELS.items(), ("ultra-bounded", WEIGHTED_MODELS["ultra"])), 6):
        constrained = key == "ultra-bounded"
        print(f"4. Пятикратная проверка {model}" + (", отклонение весов ≤ 0,1" if constrained else ""))
        summary, folds = cross_validate(replayed["ultra" if constrained else key], truth, max_deviation="0.1" if constrained else None)
        for fitted in folds:
            fold = fitted[0]["fold"]
            verification.compare(f"{key} блок {fold} разбиение", fitted[0], load_data(group / "splits" / f"fold-{fold}.json"))
            fit_checked(f"{key} блок {fold}", fitted, group / key / f"fold-{fold}", verification)
        save_cross_validation(output / "cross-validation" / key, summary, folds)
        held_out = summary["held_out"]
        before, after = held_out["author_maae"], held_out["optimized_maae"]
        rows = fold_table(summary)
        if not constrained:
            table(output / f"tables/table_{number:02}_cv_{key}.csv", rows + [{
                "fold": "total", "test_planned": held_out["planned"], "test_successful": held_out["successful"],
                "test_author_maae": round(before, 4), "test_optimized_maae": round(after, 4),
            }])
        runs.append({"model": model, "variant": key, "planned": held_out["planned"], "successful": held_out["successful"],
                     "before": before, "after": after, "improvement_percent": round(100 * (before - after) / before, 2) if before else None,
                     "improved_folds": sum(fold["test"]["optimized_maae"] < fold["test"]["author_maae"] for fold in summary["folds"]),
                     "folds": rows, "candidate_count": summary["candidate_count"]})
    table(output / "tables/table_09_cv_summary.csv", [{k: v for k, v in run.items() if k != "folds"} for run in runs[:3]])
    table(output / "tables/cv_ultra_bounded.csv", runs[-1]["folds"])
    return runs


def reproduce_controls(output, truth, replayed, verification):
    print("5. Пересчёт контрольных прогонов Pro и Ultra по общим ID")
    split = load_split(ADDITIONAL / "splits/random70.json")
    controls = []
    sources = (
        ("pro", "0.05", ADDITIONAL / "control/pro/control.json", ADDITIONAL / "control/pro/optimization"),
        ("ultra", "0.1", ADDITIONAL / "control/ultra/weighted_ultra_control_30.json", ADDITIONAL / "optimization/ultra-random70-min10"),
    )
    for key, minimum, path, optimization in sources:
        fit = optimize(replayed[key], truth, split, min_weight=minimum)
        fit_checked(f"Контроль {key}", fit, optimization, verification)
        control = replay_checked(path, verification)
        archive = path.with_name("metrics.json") if key == "pro" else None
        metrics_checked(path, truth, verification, control, summary=archive)
        verification.compare(f"Контроль {key} проверочные ID", sorted(row["jira_id"] for row in control), sorted(split["test_ids"]))
        verification.compare(f"Контроль {key} применённые веса", [r["weights"] for r in control], [fit[0]["weights"]["optimized"]] * len(control))
        held_out = {row["jira_id"]: row for row in fit[1] if row["partition"] == "test"}
        paired = []
        for row in control:
            jira_id = row["jira_id"]
            if row["status"] != "completed" or jira_id not in held_out:
                continue
            base = held_out[jira_id]
            paired.append({"jira_id": jira_id, "reference": base["reference"], "author": base["author_prediction"],
                           "offline": base["optimized_prediction"], "control": row["coverage_percentage"],
                           "author_error": base["author_absolute_error"], "offline_error": base["optimized_absolute_error"],
                           "control_error": abs(row["coverage_percentage"] - base["reference"])})
        if key == "pro":
            verification.compare("Контроль Pro индивидуальные сравнения", paired, load_data(path.with_name("comparison.csv")), csv_values=True)
        if not paired:
            raise ValueError(f"Контроль {key}: нет общих успешно оценённых ID")
        table(output / f"controls/{key}_paired.csv", paired)
        write_json(output / f"controls/{key}_fit.json", {**fit[0], "min_weight": float(minimum)})
        controls.append({"model": WEIGHTED_MODELS[key], "common_ids": len(paired), "min_weight": float(minimum),
                         **{kind: mean(row[f"{kind}_error"] for row in paired) for kind in ("author", "offline", "control")}})
    table(output / "tables/table_10_controls.csv", [
        {"variant": kind, **{f"{name}_{row['common_ids']}": round(row[kind], 4)
                             for name, row in zip(("pro", "ultra"), controls, strict=True)}}
        for kind in ("author", "offline", "control")])
    return controls


def reproduce_external(output, verification):
    print("6. Сторонние примеры Petstore и GitHub REST API")
    truth = load_data(EXTERNAL_TRUTH)
    references = index_records(truth, source="external ground truth")
    external = ADDITIONAL / "external"
    rows, details = [], []
    for model, stem in MODELS.items():
        metrics = {mode: metrics_checked(external / "direct" / f"external_{stem}_{mode}.json", truth, verification)["MAAE"]
                   for mode in ("original", "neutral")}
        rows.append({"model": model, **metrics, "weighted": None})
    for key, filename in (("pro", "weighted_external_2.json"), ("ultra", "weighted_ultra_external_author.json")):
        model = WEIGHTED_MODELS[key]
        path = external / key / filename
        replayed = replay_checked(path, verification)
        next(row for row in rows if row["model"] == model)["weighted"] = metrics_checked(path, truth, verification, replayed)["MAAE"]
        for row in replayed:
            jira_id = row["jira_id"]
            reference = float(references[jira_id]["coverage_percentage"])
            details.append({"model": model, "example": {1001: "Petstore", 1002: "GitHub REST API"}[jira_id], "jira_id": jira_id,
                            **score_columns(row), "prediction": row["coverage_percentage"], "reference": reference,
                            "absolute_error": abs(row["coverage_percentage"] - reference)})
    table(output / "tables/table_11_external_ultra.csv", [row for row in details if row["model"] == WEIGHTED_MODELS["ultra"]])
    table(output / "tables/external_weighted_details.csv", details)
    table(output / "tables/table_12_external.csv", rows)
    return rows, details


def write_overview(output, results):
    overview = [{"section": "GPT-4o Mini", "model": "GPT-4o Mini", "mode": f"r{r['run']}", **r} for r in results["gpt"]["runs"]]
    overview.append({"section": "GPT-4o Mini", "model": "GPT-4o Mini", "mode": "aggregate", **results["gpt"]["aggregate"]})
    for section in ("direct", "weighted"):
        overview.extend({"section": section, "mode": section, **row} for row in results[section])
    for section, cases in (("cross-validation", results["cv"]), ("control", results["controls"]), ("external", results["external"])):
        keys = {"cross-validation": ("before", "after"), "control": ("author", "offline", "control"),
                "external": ("original", "neutral", "weighted")}[section]
        for case in cases:
            for mode in keys:
                overview.append({"section": section, "model": case["model"], "mode": mode, "variant": case.get("variant"),
                                 "evaluations": case.get("planned"), "successful": case.get("successful", case.get("common_ids")),
                                 "MAAE": round(case[mode], 4) if case[mode] is not None else None})
    table(output / "summary.csv", overview)


def report_text(results, verification):
    lines = ["LAJ-Prototype — воспроизведение численных результатов", "",
             "Вычисления выполнены по сохранённым ответам и экспертным оценкам. Запросов к моделям не было.",
             f"Проверок: {verification['check_count']}; совпадений: {verification['passed_count']}; расхождений: {len(verification['differences'])}.",
             "", f"GPT-4o Mini: MAAE {results['gpt']['aggregate']['MAAE']:.4f} п.п.",
             f"Прямые режимы: {results['direct_totals']['successful']}/{results['direct_totals']['planned']} успешных оцениваний.",
             "Перекрёстная проверка, MAAE до → после (п.п.):"]
    lines.extend(f"  {row['variant']}: {row['before']:.4f} → {row['after']:.4f}" for row in results["cv"])
    lines.append("Контрольные прогоны, MAAE при исходных весах / после пересчёта / из сохранённых новых ответов:")
    lines.extend(f"  {row['model']} ({row['common_ids']} ID): {row['author']:.4f} / {row['offline']:.4f} / {row['control']:.4f}"
                 for row in results["controls"])
    lines.extend(("", "Таблицы 3–12 находятся в tables/. Сводка — summary.csv. Каждый блок CV сохранён в cross-validation/."))
    if verification["differences"]:
        lines.extend(("", "Расхождения:"))
        lines.extend(f"  {row['check']}: ожидалось {row['expected']!r}, получено {row['actual']!r}" for row in verification["differences"])
    return "\n".join(lines) + "\n"


def reproduce(output, expected_file):
    verification = Verification()
    print("0. Демонстрационные метрики")
    demo = calculate_metrics(load_data(ROOT / "data/demo_predictions.csv"), load_data(ROOT / "data/demo_truth.csv"))
    write_json(output / "demo_metrics.json", demo)
    verification.compare("Демонстрационный набор", demo, load_data(ROOT / "data/expected_metrics.json"))
    truth = load_data(TRUTH)
    gpt = gpt_reference(output, truth, verification)
    direct, weighted, replayed = direct_and_weighted(output, truth, gpt, verification)
    cv = reproduce_cv(output, truth, replayed, verification)
    controls = reproduce_controls(output, truth, replayed, verification)
    external, details = reproduce_external(output, verification)
    results = {"demo": demo, "gpt": gpt, "direct": direct, "weighted": weighted, "cv": cv, "controls": controls,
               "external": external, "external_details": details,
               "direct_totals": {"planned": sum(row["evaluations"] for row in direct), "successful": sum(row["successful"] for row in direct)}}
    print("7. Формирование таблиц и сверка с ожидаемыми значениями")
    write_overview(output, results)
    write_json(output / "results.json", results)
    verification.compare("Ожидаемые значения", results, load_data(expected_file), ROUNDING_TOLERANCE)
    status = verification.result()
    write_json(output / "verification.json", status)
    write_text(output / "reproduction.txt", report_text(results, status))
    print(f"Проверок: {status['check_count']}; совпадений: {status['passed_count']}; расхождений: {len(status['differences'])}.")
    for row in status["differences"][:10]:
        print(f"  {row['check']}: ожидалось {row['expected']!r}, получено {row['actual']!r}")
    print(f"Результаты: {output}")
    return int(bool(status["differences"]))


def main():
    parser = output_parser(__doc__, "reproduced")
    parser.add_argument("--expected", type=Path, default=ROOT / "data/expected_experiments.json",
                        help="Expected report values, used for verification after calculation")
    args = parser.parse_args()
    with cli_errors(parser):
        output = new_run_directory(args.output, PROTECTED_INPUTS)
        return reproduce(output, args.expected)


if __name__ == "__main__":
    sys.exit(main())
