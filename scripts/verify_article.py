"""Verify the four article tables from saved observations, without network access."""
import csv
import json
from collections import defaultdict
from math import isclose
from pathlib import Path
from statistics import mean, stdev

from decision_methods import decision_keys, pareto_analysis
from ranking_metrics import compare_rankings, pareto_agreement
from weighted import CRITERIA

ROOT = Path(__file__).resolve().parents[1] / "article"
FIRST = ROOT / "huang"
SECOND = ROOT / "deininger-slany"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(actual, expected):
    if not isclose(actual, float(expected), abs_tol=1e-10, rel_tol=0):
        raise ValueError(f"Calculated {actual}, saved {expected}")


def check_first_sample():
    observations = read(FIRST / "joined.csv")
    predictions = read(FIRST / "cv_predictions.csv")
    for model in ("pro", "max", "ultra"):
        rows = {r["id"]: r for r in observations if r["model"] == model}
        vectors = {i: tuple(int(r[c]) for c in CRITERIA) for i, r in rows.items()}
        joint = {i: float(r["joint"]) for i, r in rows.items()}
        expert = {i: float(r["expert"]) for i, r in rows.items()}
        keys = {i: decision_keys(v) for i, v in vectors.items()}
        for r in read(FIRST / "methods.csv"):
            if r["model"] != model:
                continue
            method = r["method"]
            scores = joint if method == "joint" else {i: k[method] for i, k in keys.items()}
            check(len(scores), r["n"])
            check(compare_rankings(scores, expert)["kendall_tau_b"], r["tau_expert"])
            if r["tau_joint"]:
                check(compare_rankings(scores, joint)["kendall_tau_b"], r["tau_joint"])

        relations, _ = pareto_analysis(vectors)
        counts = pareto_agreement(relations, joint)
        saved = next(r for r in read(FIRST / "pareto.csv")
                     if r["model"] == model and r["reference"] == "joint")
        for field in counts:
            check(counts[field], saved[field])

        # Average errors within each held-out fold before taking the sample SD.
        for r in read(FIRST / "cv_summary.csv"):
            if r["model"] != model:
                continue
            blocks = defaultdict(list)
            for pred in predictions:
                if pred["model"] == model:
                    blocks[pred["fold"]].append(abs(float(pred[r["method"]]) - float(pred["expert"])))
            check(len(blocks), 5)
            errors = list(map(mean, blocks.values()))
            check(mean(errors), r["mean_maae_pp"])
            check(stdev(errors), r["sd_maae_pp"])


def check_second_sample():
    labels = {(r["rating_id"], r["annotator"]): 100 * int(r["human_covered"]) / int(r["human_total"])
              for r in read(SECOND / "human_labels_SEPARATE.csv")}
    for family, model in (("pro", "GigaChat-2-Pro"), ("max", "GigaChat-2-Max"), ("ultra", "GigaChat-3-Ultra")):
        rows = {r["rating_id"]: r for r in read(SECOND / f"{family}.csv")}
        check(len(rows), 72)
        for saved in read(SECOND / "overall_common.csv"):
            if saved["model"] != model or saved["method"] == "constant_100":
                continue
            method = saved["method"]
            # Ordinal methods compare the ordered criterion vectors, preserving ties.
            parse = json.loads if method in ("lexicographic", "leximin") else float
            scores = {i: parse(r[method]) for i, r in rows.items()}
            human = {i: labels[i, saved["annotator"]] for i in rows}
            check(len(scores), saved["n"])
            check(compare_rankings(scores, human)["kendall_tau_b"], saved["tau_b"])


if __name__ == "__main__":
    check_first_sample()
    check_second_sample()
    print("OK: article tables 1-4 match the saved observations.")
