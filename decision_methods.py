"""Classical preference rules for four benefit criteria."""
from collections.abc import Mapping
from fractions import Fraction
from itertools import combinations
from math import prod

from weighted import AUTHOR_WEIGHTS, aggregate, rational

WEIGHTS = tuple(map(rational, AUTHOR_WEIGHTS))
EXPONENTS = (4, 3, 2, 1)


def _criteria(values):
    """Keep already validated rational input exact and validate all four bounds."""
    scores = tuple(value if isinstance(value, Fraction) else rational(value) for value in values)
    if len(scores) != 4 or any(not 0 <= score <= 10 for score in scores):
        raise ValueError("Require four criterion scores in [0, 10]")
    return scores


def preference(first, second):
    """Return +1 when first is preferred, -1 when second is preferred, 0 for ties."""
    return int(first > second) - int(first < second)


def decision_keys(values):
    """Return sortable keys, using an exact monotone transform for the geometric method."""
    q = _criteria(values)
    return {
        "additive": aggregate(q, WEIGHTS),
        "lexicographic": q,
        "maximin": min(q),
        "leximin": tuple(sorted(q)),
        "multiplicative": prod((score / 10) ** power for score, power in zip(q, EXPONENTS)),
    }


def geometric_score(values):
    """Return the weighted geometric preference score on the 0–100 scale."""
    return 100 * float(decision_keys(values)["multiplicative"]) ** (1 / sum(EXPONENTS))


def _relation(a, b):
    signs = {preference(x, y) for x, y in zip(a, b)}
    if 1 in signs and -1 in signs:
        return None
    return (1 in signs) - (-1 in signs)


def pareto_relation(first, second):
    """Return a strict preference sign, zero for equal vectors, None for incomparability."""
    return _relation(_criteria(first), _criteria(second))


def pareto_analysis(vectors: Mapping):
    """Compare every unique pair and peel fronts from the dominance graph."""
    checked = {key: _criteria(values) for key, values in vectors.items()}
    incoming = dict.fromkeys(checked, 0)
    outgoing = {key: [] for key in checked}
    relations = {}
    for a, b in combinations(sorted(checked), 2):
        relation = _relation(checked[a], checked[b])
        relations[a, b] = relation
        if relation in (1, -1):
            better, worse = (a, b) if relation == 1 else (b, a)
            outgoing[better].append(worse)
            incoming[worse] += 1

    frontier = [key for key, count in incoming.items() if count == 0]
    fronts = {}
    number = 1
    while frontier:
        next_frontier = []
        for better in frontier:
            fronts[better] = number
            for worse in outgoing[better]:
                incoming[worse] -= 1
                if incoming[worse] == 0:
                    next_frontier.append(worse)
        frontier = next_frontier
        number += 1
    return relations, fronts
