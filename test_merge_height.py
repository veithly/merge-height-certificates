from dataclasses import replace
from itertools import combinations
from unittest import TestCase

from merge_height import Plan, solve, verify


def all_heights(i, j, allowed):
    if i + 1 == j:
        yield 0
    for r in range(i + 1, j):
        if allowed(i, r, j):
            for left in all_heights(i, r, allowed):
                for right in all_heights(r, j, allowed):
                    yield 1 + max(left, right)


def free(i, r, j):
    return True


class Tests(TestCase):
    def test_all_rules_through_four(self):
        for n in range(1, 5):
            options = list(combinations(range(n + 1), 3))
            for bits in range(1 << len(options)):
                rules = {x for index, x in enumerate(options) if bits >> index & 1}
                allowed = lambda i, r, j: (i, r, j) in rules
                p = solve(n, allowed)
                self.assertEqual(p.height, min(all_heights(0, n, allowed), default=None))
                self.assertTrue(verify(n, allowed, p))

    def test_unrestricted(self):
        for n in range(1, 24):
            p = solve(n, free)
            self.assertEqual(p.height, (n - 1).bit_length())
            self.assertTrue(verify(n, free, p))
        self.assertEqual(solve(3, free).pivots, (1, 2))

    def test_skew(self):
        def skew(i, r, j):
            return r == j - 1
        p = solve(25, skew)
        self.assertEqual(p.height, 24)
        self.assertTrue(verify(25, skew, p))

    def test_nested_failure(self):
        def allowed(i, r, j):
            return i == 0 and j > 2 and r == j - 1
        p = solve(8, allowed)
        self.assertIsNone(p.height)
        self.assertTrue(verify(8, allowed, p))
        self.assertEqual(len(p.lower), 7)
        self.assertFalse(verify(8, allowed, replace(p, lower=p.lower[1:])))
        self.assertFalse(verify(8, free, p))

    def test_feasible_but_not_optimal(self):
        # A chain exists, but the root cut 2 gives a shorter schedule.
        cheat = Plan(3, (1, 2, 3), ((0, 4, 3), (1, 4, 2), (2, 4, 1)))
        self.assertFalse(verify(4, free, cheat))

    def test_malformed(self):
        p = solve(4, free)
        for bad in [
                replace(p, height=None), replace(p, height=True), replace(p, height=1),
                replace(p, pivots=(2, 3, 1)), replace(p, pivots=(2, True, 3)),
                replace(p, pivots=[2, 1, 3]), replace(p, pivots=(1, 2)),
                replace(p, lower=()), replace(p, lower=p.lower * 2),
                replace(p, lower=p.lower + ((0, 1, 1),)), replace(p, lower=((0, 4, True),)),
                replace(p, lower=((0, 4),)), Plan(None, (), ((0, 4, 4),)), None]:
            self.assertFalse(verify(4, free, bad))

    def test_bad_size(self):
        for n in [0, -1, True, 3.5]:
            with self.assertRaises(ValueError):
                solve(n, free)
            with self.assertRaises(ValueError):
                verify(n, free, None)
