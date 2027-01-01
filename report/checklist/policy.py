"""Finite-population policy fitting. Only train responses enter the optimizer."""
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from math import comb


@dataclass(frozen=True)
class Step:
    ask: int
    # Edges indexed as 0: implausible, 1: after, 2: before.
    edges: tuple


def chain(order, stop):
    node = None
    for j in reversed(order):
        node = Step(j, (node, None if stop else node, node))
    return node


def traverse(node, ranks):
    path, hits = [], 0
    while node is not None:
        q = node.ask
        path.append(q)
        val = ranks[q]
        hits += val > 0
        node = node.edges[1 if val > 0 else 2 if val < 0 else 0]
    return tuple(path), hits


def uniform(n, k, budget):
    """Exact first-hit probability, calls to stop/cap, mean and full-set probability."""
    b = min(n, budget)
    miss = lambda m: comb(n-k, m) / comb(n, m)
    return (1 - miss(b), sum(miss(i) for i in range(b)), b*k/n if n else 0,
            comb(b, k) / comb(n, k))


def optimize(rows, candidates, budget, kind):
    """Maximize *sum* over rows. A state is a subset of rows and unused queries.

    'cover': one binary yes suffices. 'typed': same goal with two kinds of no.
    'count': binary feedback; continue on yes. Return integer value and policy.
    """
    assert kind in ('cover', 'typed', 'count') and rows
    all_rows = (1 << len(rows)) - 1
    packed = {j: (sum(1 << i for i, r in enumerate(rows) if r[j] > 0),
                  sum(1 << i for i, r in enumerate(rows) if r[j] < 0)) for j in candidates}

    @cache
    def solve(s, menu, b):
        if not menu or not b:
            return 0, None
        if not s:  # no training support; this branch contributes zero to fit
            return 0, solve(all_rows, menu, b)[1]
        best, node = (-1, -1, 0), None
        for j in menu:
            pos, neg = packed[j]
            yes = s & pos
            no = s ^ yes
            rest = tuple(q for q in menu if q != j)
            immediate = yes.bit_count()
            value = immediate
            if kind == 'typed':
                v0, zero = solve(no & ~neg, rest, b-1)
                v2, before = solve(no & neg, rest, b-1)
                value += v0 + v2
            else:
                v0, zero = solve(no, rest, b-1)
                before = zero
                value += v0
            after = None
            if kind == 'count':
                v1, after = solve(yes, rest, b-1)
                value += v1
            key = value, immediate, -j
            if key > best:
                best, node = key, Step(j, (zero, after, before))
        return best[0], node

    out = solve(all_rows, tuple(candidates), budget)
    solve.cache_clear()
    return out


def fit_context(rows, first, budget):
    """Build all arms at this context; check empirical values by replay."""
    menu = tuple(j for j in range(len(rows[0])) if j != first)
    order = sorted(menu, key=lambda j: -sum(row[j] > 0 for row in rows))[:budget]
    plans = {'popular': chain(order, True), 'fixed': chain(order, False)}
    for kind in ('cover', 'typed', 'count'):
        value, plans[kind] = optimize(rows, menu, budget, kind)
        assert value == sum(traverse(plans[kind], row)[1] for row in rows)
    values = {k: sum(traverse(p, row)[1] for row in rows) for k, p in plans.items()}
    assert values['typed'] >= values['cover'] >= values['popular']
    assert values['count'] >= values['fixed']
    return plans


def training_pools(train):
    by_context, by_room = defaultdict(list), defaultdict(list)
    for r in train:
        by_context[r.context].append(r.ranks)
        by_room[r.room].append(r.ranks)
    return dict(by_context), dict(by_room)


def fit(train, menus, budgets=(1, 2, 3)):
    """Fit for the entire published menu, without consulting test frequencies."""
    by_context, by_room = training_pools(train)
    plans = {}
    for room, menu in menus.items():
        for first in range(len(menu)):
            key = room, first
            pool = by_context.get(key, by_room[room])
            for b in budgets:
                plans[key, b] = fit_context(pool, first, b)
    return plans, {k: len(v) for k, v in by_context.items()}
