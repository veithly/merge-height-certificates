# Merge height certificates

Find a minimum-round binary merge schedule for a row of items. Return a
schedule **and** a separately checkable lower bound. If no schedule works,
return a checkable obstruction instead. Standard Python 3.10+, no dependencies.

Copy `merge_height.py` into your project. The inputs are a positive item
count and a deterministic predicate `allowed(i,r,j)`: can the already merged
adjacent blocks `[i,r)` and `[r,j)` be combined in one round? Leaves take
zero rounds. Independent branches run concurrently.

A warehouse example: a block of four bins cannot be combined across the
central seam, so the two-round schedule is lost.

```pycon
>>> from merge_height import solve, verify
>>> def rules(i, r, j):
...     return (i, r, j) != (0, 2, 4)
>>> p = solve(4, rules)
>>> p.height, p.pivots
(3, (1, 2, 3))
>>> verify(4, rules, p)
True

>>> verify(4, lambda i, r, j: True, p)
False
>>> blocked = lambda i, r, j: j - i != 2
>>> q = solve(4, blocked)
>>> q.height is None and verify(4, blocked, q)
True

```

`Plan.pivots` lists internal cuts in preorder, left child first. Ties go
to the leftmost optimal cut. The verifier walks this list iteratively to
check legality and height. No feasible tree has more than n-1 rounds.

`Plan.lower` consists of triples (start, stop, bound). Missing entries
mean zero; a bound n means impossible. To check a positive finite bound b,
every legal cut must have at least one child with bound at least b-1.
For impossibility, each legal cut must have an impossible child. Because
both children are strictly shorter, induction validates these claims even
if certificate records are unordered. This also works when a block admits
no legal cut. The solver follows only one justifying child per legal cut
and shares repeated subproblems. The lower table need not be minimal.

Solving takes O(n³) predicate calls and O(n²) space. Verification takes
O(n + sum of certified widths) predicate calls and O(n + certificate size)
space, without solving the original problem again. Invalid item counts
raise ValueError and predicate exceptions propagate.

Run `python -m unittest -q` and `python -m doctest README.md *.py`. The
tests include every allowed-cut table through four items and compare the
optimum against explicit tree enumeration.
