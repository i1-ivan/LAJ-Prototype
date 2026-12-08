"""Descriptive rank statistics with explicit ties and undefined coefficients."""
from collections import Counter
from itertools import combinations, product
from math import sqrt

from decision_methods import preference
from ranking import average_ranks

SIGNS = (-1, 0, 1)


def _ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def compare_rankings(first, second):
    """Compare aligned preference keys and return a disjoint 3x3 pair table."""
    if first.keys() != second.keys():
        raise ValueError("Both rankings must contain exactly the same IDs")
    ids = sorted(first)
    counts = Counter(
        (preference(first[a], first[b]), preference(second[a], second[b]))
        for a, b in combinations(ids, 2)
    )
    concordant = counts[-1, -1] + counts[1, 1]
    discordant = counts[-1, 1] + counts[1, -1]
    first_ties = counts[0, -1] + counts[0, 1]
    second_ties = counts[-1, 0] + counts[1, 0]
    strict = concordant + discordant
    total = sum(counts.values())
    tau = _ratio(concordant - discordant, sqrt((strict + first_ties) * (strict + second_ties)))

    x, y = average_ranks(first), average_ranks(second)
    # The mean of midranks is (n+1)/2 in both rankings.
    centered_x = [2 * x[key] - len(ids) - 1 for key in ids]
    centered_y = [2 * y[key] - len(ids) - 1 for key in ids]
    rho = _ratio(sum(a * b for a, b in zip(centered_x, centered_y)),
                 sqrt(sum(a * a for a in centered_x) * sum(b * b for b in centered_y)))

    return {
        "n": len(ids), "pairs": total,
        "spearman": rho, "spearman_status": "defined" if rho is not None else "undefined",
        "kendall_tau_b": tau, "kendall_status": "defined" if tau is not None else "undefined",
        "concordant": concordant, "discordant": discordant,
        "first_only_ties": first_ties, "second_only_ties": second_ties, "both_ties": counts[0, 0],
        "strict_pairs": strict, "strict_agreement": _ratio(concordant, strict),
        "strict_pair_share": _ratio(strict, total),
        **{f"pair_{a:+d}_{b:+d}": counts[a, b] for a, b in product(SIGNS, repeat=2)},
    }


def pareto_agreement(relations, keys):
    """Count strict matches, reversals and ties among strict dominance pairs."""
    counts = Counter(
        direction * preference(keys[a], keys[b])
        for (a, b), direction in relations.items() if direction in (-1, 1)
    )
    total = sum(counts.values())
    return {
        "dominated_pairs": total,
        "strict_match": counts[1], "reversal": counts[-1], "tie": counts[0],
        "strict_match_share": _ratio(counts[1], total), "reversal_share": _ratio(counts[-1], total),
        "tie_share": _ratio(counts[0], total),
    }
