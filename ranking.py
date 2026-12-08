"""Tie-preserving ranks with rank 1 assigned to the highest preference key."""
from fractions import Fraction
from itertools import groupby


def average_ranks(keys):
    """Rank comparable keys in descending order, using midranks within ties."""
    result = {}
    ordered = sorted(keys, key=keys.__getitem__, reverse=True)
    start = 1
    for _, group in groupby(ordered, key=keys.__getitem__):
        tied = list(group)
        end = start + len(tied) - 1
        result.update(dict.fromkeys(tied, Fraction(start + end, 2)))
        start = end + 1
    return result
