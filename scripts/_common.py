import argparse
from pathlib import Path

from cross_validation import ROOT
from project_io import csv_text, write_text
from weighted import CRITERIA


TRUTH = ROOT / "dataset/jira_coverage_ground_truth.csv"
EXTERNAL_TRUTH = ROOT / "external/ground_truth.csv"
EXPERIMENTS = ROOT / "experiments"
WEIGHTED = EXPERIMENTS / "main/weighted"


def output_parser(description, default_directory):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--output", type=Path, default=ROOT / "runs" / default_directory,
                        help=f"New output directory (default: runs/{default_directory} under the project)")
    return parser


def table(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_text(path, csv_text(rows, list(dict.fromkeys(key for row in rows for key in row))))


def score_columns(row):
    scores = row["analysis"]["criteria"]
    return {f"q{i}": scores[key]["score"] for i, key in enumerate(CRITERIA, 1)}
