#!/usr/bin/env python3
"""Extract first public distinctions about retaining a saved item on refusal.

This is a qualitative aid. The test outcomes come from the supplied independent
checker and saved model responses. No prose is scored. This script uses no
network and needs no credentials.

    python3 -B refusal_examples.py ROOT /tmp/refusal-examples.json
"""
import argparse
import json
from pathlib import Path
import runpy


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def collect(root):
    folder = root / 'report/review-study'
    comp = read(folder / 'comparisons.json')
    control = read(folder / 'control.json')['traces']
    replay = runpy.run_path(str(root / 'revision/independent.py'))['_replay']
    cases = []
    for i, record in enumerate(comp):
        for arm in ['challenge','fresh','empty']:
            source = control[i] if arm=='empty' else record
            entries = source['tracks'][arm]
            if not any('clear' in r['new'] for r in entries):
                continue
            path = []
            for entry in entries:
                key = entry['key']
                model = entry['model']
                file = root/'revision/convergence-cache'/model/(key + '.json')
                answer = json.loads(read(file)['raw'])
                word = answer['word']
                hits, result = replay(i, word)
                if (word != entry['word'] or result != entry['observations'] or
                        sorted(hits) != entry['hits']):
                    raise ValueError(f'check saved answer {key}')
                path.append(dict(round=entry['round'], response=key, model=model, word=word,
                                 issue=answer['issue'], prediction=answer['prediction'],
                                 public_responses=[a[1] for a in result],
                                 final_contents=result[-1][0]))
                if 'clear' in hits:
                    cases.append(dict(interface=i, arm=arm,
                                      first_decisive_step=hits['clear'], reports=path))
                    break
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(collect(args.root),indent=2,ensure_ascii=False)+'\n',
                           encoding='utf-8')

