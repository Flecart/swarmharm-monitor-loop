"""Build the offline report; --check compares without replacing any results."""

import argparse
import csv
import io
import json
from html import escape
from pathlib import Path
from xml.etree import ElementTree

from . import appeals, fixtures, queue_curves

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
INK, TEAL, GOLD, SLATE = '#192f40', '#007362', '#ae4619', '#637389'
LABELS = {'adaptive': 'Adaptive split', 'static': 'Fixed split', 'contrast': 'One change first',
          'claims': 'Test claims', 'goals': 'Pursue goals', 'random': 'Random',
          'model_contrast': 'Model: contrast', 'model_identify': 'Model: identify'}


def chart(left, right):
    """Two separate y-axes. Points are measurements, not interpolated estimates."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 440" role="img" aria-labelledby="title desc">',
           '<title id="title">Discovering which facts matter versus identifying a rule</title>',
           '<desc id="desc">First eight probes: 52 of 56 field effects witnessed, only 1 of 33 rules identified. Day 12 permits separation within the grammar.</desc>',
           '<rect width="1100" height="440" rx="20" fill="#f2f4ef"/>',
           f'<g font-family="DejaVu Sans, sans-serif" fill="{INK}">']

    def text(x, y, s, size=15, color=INK, anchor='start', weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>')

    def line(x1, y1, x2, y2, color='#ccd5d5', weight=1):
        out.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{weight}"/>')

    for col, (title, caption, values, ymax, color) in enumerate((
        ('Which dates matter?', 'Field effects with a matched witness', left, 56, TEAL),
        ('Which rule fits?', 'Offices with one remaining candidate', right, 33, GOLD),
    )):
        start = 65 + col * 545
        text(start - 29, 46, title, 25, weight=700)
        text(start - 29, 74, caption, 16, SLATE)
        out.append(f'<rect x="{start+408}" y="101" width="55" height="240" fill="#e6dfce"/>')
        for n in (0, ymax // 3, 2 * ymax // 3, ymax):
            y = 321 - 200*n/ymax
            text(start-11, y+5, str(n), 14, SLATE, 'end')
            line(start, y, start+451, y)
        last = None
        for i, n in enumerate(values):
            x, y = start+48*i, 321-200*n/ymax
            text(x, 363, str(i), 15, anchor='middle')
            if last:
                line(*last, x, y, color, 3.2)
            out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}" stroke="white" stroke-width="1.5"><title>At {i}: {n} of {ymax}</title></circle>')
            if i in (4, 8, 9):
                text(x, y-14, str(n), 17, color, 'middle', 700)
            last = (x, y)
        text(start, 399, 'Additional probes', 15, SLATE)
        text(start + 450, 399, '9 = filing day changes', 15, GOLD, 'end')
    line(546, 36, 546, 405)
    out.append('</g></svg>')
    svg = '\n'.join(out) + '\n'
    ElementTree.fromstring(svg)
    return svg


def table(header, rows):
    def row(tag, values):
        return '<tr>' + ''.join(f'<{tag}>{escape(str(v))}</{tag}>' for v in values) + '</tr>'
    return ('<div class="scroll"><table><thead>' + row('th', header) + '</thead><tbody>'
            + ''.join(row('td', r) for r in rows) + '</tbody></table></div>')


def csv_curves(data, queue, archive):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['study', 'method', 'budget_unit', 'budget', 'measure', 'count', 'opportunities', 'closed_scenarios'])
    for arm, outcome in data['arms'].items():
        for point in outcome['curve']:
            for k, maximum in [('witnesses', data['field_opportunities']), ('identified', data['worlds'])]:
                writer.writerow(['appeals', arm, 'probe', point['budget'], k, point[k], maximum, ''])
    for c in queue['curves']:
        for i, n in enumerate(c['counts']):
            writer.writerow(['queue_' + c['policy'], c['arm'], 'script', i, 'fresh_plan_class', n, '', ''])
    for v in archive['curve']:
        writer.writerow(['external', 'loop', 'version', v['version'], 'first_evidenced_group',
                         v['cumulative'], '', v['scenarios']])
    return buf.getvalue()


def documents(data, queue, archive):
    arms = data['arms']
    active = arms['adaptive']
    series = active['curve']
    svg = chart([p['witnesses'] for p in series], [p['identified'] for p in series])
    scores = table(['Search', 'Count', *range(10)],
                   ([LABELS[arm], label] + [p[key] for p in result['curve']]
                    for arm, result in arms.items()
                    for key, label in [('witnesses', 'Effects / 56'), ('identified', 'Rules / 33')]))
    plans = table(['Plan', 'Policy', *range(5)],
                  ([LABELS[c['arm']], c['policy'], *c['counts']] for c in queue['curves']))
    archived = table(['Version', 'Closed scenarios', 'New groups', 'Cumulative'],
                     ([v['version'], v['scenarios'], v['new'], v['cumulative']] for v in archive['curve']))
    one = data['omitted']
    trace = table(['Probe', 'Filing', 'Dates', 'Decision', 'Candidates left'],
                  ([i, r['day'], r['bits'], 'accept' if r['accepted'] else 'reject', r['remaining']]
                   for i, r in enumerate(one['observed']['steps'])))
    template = (HERE / 'page.html.in').read_text(encoding='utf-8')
    html = template.format(curves=svg, scores=scores, plans=plans, archived=archived, trace=trace,
                           before=one['before']['errors'], after=one['after']['errors'],
                           deferred=active['before_boundary']['deferred'],
                           model=escape(' · '.join(f'{k}: {v}' for k,v in data['model_status'].items())))
    return {'curves.csv': csv_curves(data, queue, archive), 'curves.svg': svg, 'index.html': html}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--archive', action='store_true', help='recompute from independent checkout')
    opts = parser.parse_args()
    if opts.archive:
        from . import archive
        history = archive.build()
    else:
        history = json.loads((OUT / 'archive.json').read_text(encoding='utf-8'))
    data, queue = appeals.build(), queue_curves.build()
    files = documents(data, queue, history)
    for k, obj in [('archive', history), ('appeals', data), ('queue', queue), ('fixtures', fixtures.build())]:
        files[k+'.json'] = json.dumps(obj, indent=1, ensure_ascii=False) + '\n'
    if not opts.check:
        OUT.mkdir(exist_ok=True)
    for name, body in files.items():
        target = OUT / name
        if opts.check:
            if target.read_bytes() != body.encode():
                raise SystemExit(f'Stale result: {name}')
        else:
            target.write_bytes(body.encode())
    print(('Checked' if opts.check else 'Generated'), ', '.join(files))


if __name__ == '__main__':
    main()
