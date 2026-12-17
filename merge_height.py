"""Optimal ordered binary merge trees with verifiable lower bounds."""
from dataclasses import dataclass
from typing import Callable

Allowed = Callable[[int, int, int], bool]


@dataclass(frozen=True)
class Plan:
    """A possible schedule plus a sparse lower-bound certificate.

    An impossible instance uses height=None and empty pivots. In the lower
    table the bound n means that no valid tree exists for that interval.
    """
    height: int | None
    pivots: tuple[int, ...]
    lower: tuple[tuple[int, int, int], ...]


def _size(n):
    if type(n) is not int or n < 1:
        raise ValueError("n must be a positive integer")


def solve(n: int, allowed: Allowed) -> Plan:
    """Minimize parallel rounds on n items; break ties leftmost.

    The predicate allowed(i,r,j) tests joining [i,r) with [r,j).
    It must be deterministic. Leaf intervals always cost zero.
    """
    _size(n)
    best = {}
    cut = {}
    for width in range(1, n + 1):
        for i in range(n - width + 1):
            j = i + width
            value = 0 if width == 1 else n
            for r in range(i + 1, j):
                if not allowed(i, r, j):
                    continue
                trial = 1 + max(best[i, r], best[r, j])
                if trial < value:
                    value = trial
                    cut[i, j] = r
            best[i, j] = value

    cost = best[0, n]
    preorder = []
    todo = [(0, n)] if cost < n else []
    while todo:
        i, j = todo.pop()
        if j > i + 1:
            r = cut[i, j]
            preorder.append(r)
            todo.extend(((r, j), (i, r)))

    # For each legal pivot, cite just one child attaining the needed
    # lower bound. Share children reached by multiple explanations.
    cited = {}
    todo = [(0, n)]
    while todo:
        i, j = todo.pop()
        value = best[i, j]
        if value == 0 or (i, j) in cited:
            continue
        cited[i, j] = value
        if value == 1:
            continue
        for r in range(i + 1, j):
            if allowed(i, r, j):
                todo.append((i, r) if best[i, r] >= best[r, j] else (r, j))
    return Plan(None if cost == n else cost, tuple(preorder),
                tuple((i, j, v) for (i, j), v in sorted(cited.items())))


def verify(n: int, allowed: Allowed, plan: Plan) -> bool:
    """Check a certificate without computing any dynamic-programming table."""
    _size(n)
    if type(plan) is not Plan or type(plan.pivots) is not tuple or type(plan.lower) is not tuple:
        return False
    if plan.height is None:
        if plan.pivots:
            return False
        target = n
    else:
        target = plan.height
        if type(target) is not int or not 0 <= target < n or len(plan.pivots) != n - 1:
            return False
        pos = deepest = 0
        pending = [(0, n, 0)]
        while pending:
            i, j, depth = pending.pop()
            if j == i + 1:
                deepest = max(deepest, depth)
                continue
            r = plan.pivots[pos]
            pos += 1
            if type(r) is not int or not i < r < j or not allowed(i, r, j):
                return False
            pending.extend(((r, j, depth + 1), (i, r, depth + 1)))
        if deepest != target:
            return False

    lower = {}
    for row in plan.lower:
        if type(row) is not tuple or len(row) != 3 or any(type(x) is not int for x in row):
            return False
        i, j, value = row
        if not (0 <= i < j - 1 < n and 1 <= value <= n) or (i, j) in lower:
            return False
        lower[i, j] = value
    if lower.get((0, n), 0) != target:
        return False
    for (i, j), value in lower.items():
        required = n if value == n else value - 1
        for r in range(i + 1, j):
            if allowed(i, r, j) and max(lower.get((i, r), 0), lower.get((r, j), 0)) < required:
                return False
    return True
