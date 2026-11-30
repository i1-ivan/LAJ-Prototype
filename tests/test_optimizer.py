from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from statistics import mean
from unittest import TestCase

from analysis import calculate_metrics
from tests.support import TemporaryCase, prediction, run_cli, truth, write_fixture
from weight_optimizer import load_split, make_split, optimize, weight_grid
from weighted import CRITERIA


def independent_grid(minimum_units, deviation_units=None):
    """Enumerate unordered multisets of four units, then reverse their order."""
    reference = (8, 6, 4, 2)
    vectors = set()
    for ascending in combinations_with_replacement(range(minimum_units, 21), 4):
        if sum(ascending) != 20:
            continue
        descending = ascending[::-1]
        if deviation_units is None or all(abs(a - b) <= deviation_units for a, b in zip(descending, reference)):
            vectors.add(tuple(Fraction(units, 20) for units in descending))
    return vectors


def scores(jira_id, values, status="completed"):
    return {"jira_id": jira_id, "status": status,
            **{f"{key}_score": value for key, value in zip(CRITERIA, values, strict=True)}}


class GridTests(TestCase):
    def assert_grid(self, vectors, count, minimum_units, deviation_units=None):
        self.assertEqual(len(vectors), count)
        self.assertEqual(len(set(vectors)), count)
        for weights in vectors:
            self.assertEqual(sum(weights), 1)
            self.assertEqual(weights, tuple(sorted(weights, reverse=True)))
            self.assertGreaterEqual(weights[-1], Fraction(minimum_units, 20))
            self.assertTrue(all((weight * 20).denominator == 1 for weight in weights))
            if deviation_units is not None:
                self.assertTrue(all(abs(weight - Fraction(unit, 20)) <= Fraction(deviation_units, 20)
                                    for weight, unit in zip(weights, (8, 6, 4, 2))))

    def test_default_grid(self):
        vectors = list(weight_grid())
        self.assert_grid(vectors, 34, 2)
        self.assertEqual(set(vectors), independent_grid(2))

    def test_legacy_grid(self):
        self.assert_grid(list(weight_grid("0.05")), 64, 1)

    def test_deviation_limited_grid(self):
        vectors = list(weight_grid("0.1", "0.1"))
        self.assert_grid(vectors, 26, 2, 2)
        self.assertEqual(set(vectors), independent_grid(2, 2))

    def test_rejects_invalid_grid_parameters(self):
        for minimum, deviation in (("0.07", None), ("0.3", None), ("0.1", "-0.1"), ("0.1", "1.1")):
            with self.subTest(minimum=minimum, deviation=deviation), self.assertRaises(ValueError):
                list(weight_grid(minimum, deviation))


class OptimizerTests(TestCase):
    def test_report_example_and_lexicographic_tie_break(self):
        inputs = [(8, 6, 7, 5), (6, 8, 7, 9), (9, 7, 8, 6)]
        references = [68, 72, 79]
        author = (Fraction(4, 10), Fraction(3, 10), Fraction(2, 10), Fraction(1, 10))
        exact_fits = {w for w in independent_grid(2) if
                      all(sum(10 * weight * score for weight, score in zip(w, row)) == ref
                          for row, ref in zip(inputs[:2], references[:2]))}
        self.assertEqual(len(exact_fits), 6)
        distances = {w: sum(abs(a - b) for a, b in zip(author, w)) for w in exact_fits}
        self.assertEqual(min(distances.values()), Fraction(1, 10))
        self.assertEqual({tuple(float(x) for x in w) for w, d in distances.items() if d == Fraction(1, 10)},
                         {(0.35, 0.35, 0.2, 0.1), (0.4, 0.3, 0.15, 0.15)})

        summary, rows, grid = optimize([scores(i, row) for i, row in enumerate(inputs, 1)],
                                       [truth(i, ref) for i, ref in enumerate(references, 1)],
                                       {"train_ids": [1, 2], "test_ids": [3]})
        self.assertEqual(summary["weights"]["optimized"], [0.35, 0.35, 0.2, 0.1])
        self.assertEqual((summary["train"]["author_maae"], summary["train"]["optimized_maae"]), (1, 0))
        self.assertEqual((summary["test"]["author_maae"], summary["test"]["optimized_maae"]), (0, 1))
        self.assertEqual([row["author_prediction"] for row in rows], [69, 71, 79])
        self.assertEqual([row["optimized_prediction"] for row in rows], [68, 72, 78])
        self.assertEqual(sum(row["train_maae"] == 0 for row in grid), 6)

    def test_l1_tie_break_prefers_author_weights_to_lexicographic_minimum(self):
        data = [scores(1, (7, 7, 7, 7)), scores(2, (6, 6, 6, 6))]
        report, _, grid = optimize(data, [truth(1, 70), truth(2, 60)], {"train_ids": [1], "test_ids": [2]})
        self.assertTrue(all(candidate["train_maae"] == 0 for candidate in grid))
        self.assertEqual(report["weights"]["optimized"], [0.4, 0.3, 0.2, 0.1])

    def test_exact_comparison_keeps_error_difference_below_float_precision(self):
        data = [scores(1, ("5.000000000000000000000000000001", 5, 5, 5)), scores(2, (5, 5, 5, 5))]
        report, _, _ = optimize(data, [truth(1, 50), truth(2, 50)], {"train_ids": [1], "test_ids": [2]})
        self.assertEqual(report["weights"]["optimized"], [0.25] * 4)
        self.assertEqual(report["train"]["optimized_maae"], 2.5e-30)
        self.assertEqual(report["train"]["author_maae"], 4e-30)

    def test_failed_training_example_is_excluded_from_objective(self):
        data = [scores(1, (7, 7, 7, 7)), {"jira_id": 2, "status": "failed"}, scores(3, (6, 6, 6, 6))]
        split = {"train_ids": [1, 2], "test_ids": [3]}
        report, rows, _ = optimize(data, [truth(1, 80), truth(2, 0), truth(3, 60)], split)
        self.assertEqual(report["train"]["failed_ids"], [2])
        self.assertEqual(report["train"]["optimized_maae"], 10)
        self.assertEqual([row["jira_id"] for row in rows], [1, 3])

    def test_rejects_partitions_without_any_usable_score(self):
        split = {"train_ids": [1], "test_ids": [2]}
        for failed_id in (1, 2):
            predictions = [scores(i, (5, 5, 5, 5), "failed" if i == failed_id else "completed") for i in (1, 2)]
            with self.subTest(failed_id=failed_id), self.assertRaisesRegex(ValueError, "No successful weighted"):
                optimize(predictions, [truth(1, 50), truth(2, 50)], split)


class SplitTests(TemporaryCase):
    def test_random_strategies_preserve_membership_and_counts(self):
        ids = range(1, 101)
        for strategy, counts in (("random70", (70, 30)), ("random50", (50, 50))):
            with self.subTest(strategy=strategy):
                split = make_split(ids, 42, strategy)
                train, test = map(set, (split["train_ids"], split["test_ids"]))
                self.assertEqual((len(train), len(test)), counts)
                self.assertEqual(train | test, set(ids))
                self.assertFalse(train & test)
                self.assertEqual(split, make_split(reversed(ids), 42, strategy))
                self.assertNotEqual(split["test_ids"], make_split(ids, 43, strategy)["test_ids"])

    def test_parity_strategies_choose_the_named_training_ids(self):
        ids = range(1, 8)
        even = make_split(ids, 42, "even-odd")
        odd = make_split(ids, 42, "odd-even")
        self.assertEqual(even["train_ids"], [2, 4, 6])
        self.assertEqual(even["test_ids"], [1, 3, 5, 7])
        self.assertEqual(odd["train_ids"], even["test_ids"])
        self.assertEqual(odd["test_ids"], even["train_ids"])

    def test_five_folds_cover_all_ids_once_including_uneven_partitions(self):
        for size, expected in ((100, [20] * 5), (13, [3, 3, 3, 2, 2])):
            ids = range(1, size + 1)
            counts = []
            test_ids = Counter()
            for fold in range(1, 6):
                with self.subTest(size=size, fold=fold):
                    split = make_split(ids, 42, "random5fold", fold)
                    train, test = split["train_ids"], split["test_ids"]
                    counts.append(len(test))
                    self.assertEqual(len(train), size - len(test))
                    self.assertFalse(set(train) & set(test))
                    self.assertEqual(split, make_split(reversed(ids), 42, "random5fold", fold))
                    test_ids.update(test)
            self.assertEqual(counts, expected)
            self.assertEqual(test_ids, Counter(ids))

    def test_invalid_fold_parameters(self):
        for size, fold in ((4, 1), (10, 0), (10, 6), (10, None), (10, True)):
            with self.subTest(size=size, fold=fold), self.assertRaisesRegex(ValueError, "Five-fold splitting"):
                make_split(range(size), 42, "random5fold", fold)

    def test_saved_split_round_trip_and_overlap_rejection(self):
        reference = write_fixture(self.directory / "truth.json", [truth(i, 50) for i in range(1, 14)])
        output = self.directory / "split.json"
        code, _, errors = run_cli("split", "--truth", reference, "--strategy", "random5fold", "--fold", 4, "--output", output)
        self.assertEqual(code, 0, errors)
        split = load_split(output)
        self.assertEqual((len(split["train_ids"]), len(split["test_ids"])), (11, 2))
        split["train_ids"].append(split["test_ids"][0])
        write_fixture(output, split)
        with self.assertRaisesRegex(ValueError, "split.json:.*overlap"):
            load_split(output)

    def test_pooled_maae_weights_each_fold_by_successful_cases(self):
        references = [truth(i, 0) for i in range(1, 11)]
        all_predictions = []
        folds = []
        for fold, error in enumerate((0, 50, 10, 5, 15), 1):
            first, second = make_split(range(1, 11), 42, "random5fold", fold)["test_ids"]
            batch = [prediction(first, error),
                     prediction(second, None, 3, "failed") if fold in (1, 3) else prediction(second, error)]
            all_predictions.extend(batch)
            folds.append(calculate_metrics(batch, references))
        self.assertEqual([part["successful"] for part in folds], [1, 2, 1, 2, 2])
        weighted = sum(part["successful"] * part["MAAE"] for part in folds) / sum(part["successful"] for part in folds)
        self.assertEqual(weighted, 18.75)
        self.assertEqual(calculate_metrics(all_predictions, references)["MAAE"], 18.75)
        self.assertEqual(mean(part["MAAE"] for part in folds), 16)
