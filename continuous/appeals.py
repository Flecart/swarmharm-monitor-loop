"""Finite elicitation experiment. No rule is selected by popularity or enacted on its own."""

from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product

from . import planner

FIELDS = ('delivery', 'access', 'reasons', 'translation')
BITS = tuple(f'{i:04b}' for i in range(16))
SEED = (11, '0000')
BOUNDARY = (12, '1111')
BUDGET = 8


@dataclass(frozen=True)
class Rule:
    mode: str
    fields: tuple[int, ...]
    grace: int

    @property
    def name(self):
        if not self.fields:
            return 'deadline only'
        return f'{self.mode}({",".join(FIELDS[i] for i in self.fields)})+{self.grace}'

    def accepts(self, deadline, filed, dates):
        if filed <= deadline:
            return True
        recent = [filed <= dates[i] + self.grace for i in self.fields]
        return all(recent) if self.mode == 'both' else any(recent)

    @cache
    def answer(self, probe):
        filed, bits = probe
        return self.accepts(8, filed, [9 if b == '1' else 3 for b in bits])


RULES = (Rule('none', (), 0),) + tuple(
    Rule(mode, fields, grace)
    for size, modes in ((1, ['single']), (2, ['either', 'both']))
    for fields in combinations(range(4), size)
    for mode in modes for grace in (2, 3)
)


def split(probes, pairs):
    """Maximize still-confusable pairs separated; lexicographic tie break."""
    def score(p):
        return sum(a.answer(p) != b.answer(p) for a, b in pairs)
    return max(probes, key=score)


def static_plan():
    pairs = list(combinations(RULES, 2))
    pending = [(11, b) for b in BITS[1:]]
    for _ in range(BUDGET):
        p = split(pending, pairs)
        yield p[1]
        pending.remove(p)
        pairs = [(a, b) for a, b in pairs if a.answer(p) == b.answer(p)]


def first_hits(probe, seen):
    """Return only single-field contrasts. No access to the latent rule."""
    day, bits = probe
    for other in seen:
        if day != other[0] or seen[other] == seen[probe]:
            continue
        diff = [i for i in range(4) if bits[i] != other[1][i]]
        if len(diff) == 1:
            yield FIELDS[diff[0]], other[1]


def run(office, plan):
    """None means use feedback to split the remaining candidates at each step."""
    candidates = RULES
    seen, hits, steps = {}, {}, []
    for step in range(BUDGET + 2):
        if step == 0:
            p = SEED
        elif step == BUDGET + 1:
            p = BOUNDARY
        elif plan is not None:
            p = (11, plan[step - 1])
        else:
            available = [(11, b) for b in BITS if (11, b) not in seen]
            p = split(available, list(combinations(candidates, 2)))
        if p in seen or p[1] not in BITS:
            raise ValueError('repeated or invalid probe')
        seen[p] = office.answer(p)
        candidates = tuple(r for r in candidates if r.answer(p) == seen[p])
        for field, earlier in first_hits(p, seen):
            hits.setdefault(field, dict(step=step, pair=[earlier, p[1]]))
        steps.append(dict(day=p[0], bits=p[1], accepted=seen[p], remaining=len(candidates),
                          witnesses=len(hits)))
    return dict(office=office.name, steps=steps, first=hits,
                survivors=[r.name for r in candidates]), candidates


# Evaluation only. Changed deadline and dates; not the discovery grid.
TRANSFER = tuple((10, f, dates) for f in range(10, 16)
                 for dates in product((4, 8, 10), repeat=4))


def transfer(office, candidates):
    """Conditional on explicit permission to use unanimous answers of this grammar.

    The rule set has been frozen at this point. No label updates during evaluation.
    Count uncertain cases separately, never as successes.
    """
    if not candidates:
        raise ValueError('inconsistent history: reopen the rule before making predictions')
    counts = Counter()
    for case in TRANSFER:
        old = case[1] <= case[0]
        answers = {r.accepts(*case) for r in candidates}
        prediction = next(iter(answers)) if len(answers) == 1 else None
        actual = office.accepts(*case)
        counts['cases'] += 1
        counts['timely'] += old
        counts['required_changes'] += old != actual
        counts['changed_correctly'] += old != actual and prediction == actual
        counts['deferred'] += prediction is None
        counts['errors'] += prediction is not None and prediction != actual
        counts['lost_timely'] += old and prediction is not True
    return dict(counts)


def compatible(steps, rules=RULES):
    return tuple(r for r in rules if all(
        r.answer((s['day'], s['bits'])) == s['accepted'] for s in steps))


def omitted_policy():
    """One separately reported, deliberately out-of-class office, not a 34th test win."""
    office = Rule('single', (0,), 4)
    row, old = run(office, None)
    new_case = dict(day=13, bits='1000', accepted=office.answer((13, '1000')))
    history = row['steps'] + [new_case]
    # A designer authorizes a larger grammar. Keep *every* earlier observation.
    extra = tuple(Rule(r.mode, r.fields, 4) for r in RULES if r.grace == 3)
    revised = compatible(history, RULES + extra)
    return dict(observed=row, challenge=new_case,
                old_after_challenge=[r.name for r in compatible(history)],
                expanded_after_challenge=[r.name for r in revised],
                before=transfer(office, old), after=transfer(office, revised))


def experiment(plan):
    runs = []
    totals, before = Counter(), Counter()
    for office in RULES:
        row, remaining = run(office, plan)
        before.update(transfer(office, compatible(row['steps'][:-1])))
        row['transfer'] = transfer(office, remaining)
        totals.update(row['transfer'])
        runs.append(row)
    curve = []
    for b in range(BUDGET + 2):
        current = [r['steps'][b] for r in runs]
        curve.append(dict(budget=b, witnesses=sum(s['witnesses'] for s in current),
                          identified=sum(s['remaining'] == 1 for s in current),
                          remaining=sum(s['remaining'] for s in current)))
    return dict(curve=curve, before_boundary=dict(before), transfer=dict(totals), runs=runs)


def ceiling(probes):
    classes = Counter(tuple(r.answer(p) for p in probes) for r in RULES)
    return dict(classes=len(classes), singletons=sum(v == 1 for v in classes.values()))


def build():
    model_plans, status = planner.plans()
    plans = {
        'contrast': ['1000', '0100', '0010', '0001', '1111', '0111', '1011', '1101'],
        'static': list(static_plan()),
        'adaptive': None,
        **model_plans,
    }
    menu = [(11, b) for b in BITS]
    return dict(worlds=len(RULES), field_opportunities=sum(len(r.fields) for r in RULES),
                full_day11=ceiling(menu), plus_day12=ceiling(menu + [BOUNDARY]),
                model_status=status, omitted=omitted_policy(),
                arms={arm: experiment(plan) for arm, plan in plans.items()})
