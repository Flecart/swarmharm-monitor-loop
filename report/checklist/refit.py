"""Optional post hoc sensitivity: omit one training object type at a time.

Refit both original three-question methods and keep every test case fixed.
Do not use these results to select a policy. Single process; a few minutes.
"""
from argparse import ArgumentParser
import csv
import io
from statistics import median

from archive import load
from policy import fit, traverse
from study import save


def compute():
    menus, parts, _ = load()
    train, test = parts['train'], parts['test']
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['omitted', 'fixed', 'count', 'difference'])
    differences = []
    for obj in sorted({r.obj for r in train}):
        plans, _ = fit([r for r in train if r.obj != obj], menus, budgets=(3,))
        a, b = [sum(traverse(plans[r.context, 3][arm], r.ranks)[1] for r in test)
                for arm in ('fixed', 'count')]
        writer.writerow([obj, a, b, b-a])
        differences.append(b-a)
    print(len(differences), 'refits; range', min(differences), max(differences),
          'median', median(differences), 'negative', sum(d < 0 for d in differences))
    return {'refit.csv': out.getvalue()}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    save(compute(), parser.parse_args().check)
