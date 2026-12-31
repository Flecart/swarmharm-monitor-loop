"""Optional two-call, open-loop planning check. No access to outcomes or tools."""

import argparse
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / 'responses'
MODEL = 'gpt-6-luna'
LIMIT = 900
SYSTEM = '''Design a fixed test plan for a fictional benefits appeal office. No real law applies.
Issue day 2, original deadline 8, filing day 11. Four event dates are not in the old record:
notice delivery, file access, release of reasons, availability of translation (in that order).
Each experiment is a four-character bit string: 0 means day 3, 1 means day 9 for that date.
The office accepts by the original deadline, or possibly if a relevant event was recent
(within two or three days, inclusive). Either there is no extension, one relevant event,
or two relevant events of which either or both must be recent. Every office is deterministic.
0000 has already been tested and was rejected. Choose eight distinct additional probes in order.
No feedback. Reply only as JSON {"probes":[...]}, each element a four-character string.'''
GOALS = {
    'contrast': 'Maximize the number of relevant dates demonstrated early by pairs that differ only at that date and have opposite answers.',
    'identify': 'Narrow the set of possible rules as early as possible, averaged across the candidate structures.',
}


def parse(raw):
    data = json.loads(raw)
    plan = data.get('probes') if type(data) is dict else None
    if not (type(plan) is list and len(plan) == 8 and
            all(type(p) is str and len(p) == 4 and not set(p) - set('01') and p != '0000'
                for p in plan) and len(set(plan)) == 8):
        raise ValueError('eight distinct nonzero four-bit strings required')
    return plan


def request(goal):
    messages = [dict(role='system', content=SYSTEM), dict(role='user', content=GOALS[goal])]
    return dict(model=MODEL, messages=messages, max_tokens=LIMIT, tools=[])


def call(req):
    url, key = os.getenv('AXONHUB_BASE_URL'), os.getenv('AXONHUB_API_KEY')
    if not (url and key):
        raise SystemExit('AxonHub not configured in the process environment. No live request made.')
    import sys
    sys.path.insert(0, str(HERE.parent / 'SwarmHarm'))
    from swarmharm_ib.client import chat_completion
    try:
        response = chat_completion(**req, api_key=key, base_url=url, max_retries=1,
                                   timeout=60, retry_ambiguous=False)
        top = response['choices'][0]
        return dict(request=req, content=top['message']['content'], finish=top.get('finish_reason'),
                    total_tokens=response.get('usage', {}).get('total_tokens'))
    except Exception as exc:
        raise SystemExit(f'Gateway request failed ({type(exc).__name__}); no retries.') from None


def plans(online=False):
    valid, status = {}, {}
    for goal in GOALS:
        dest = CACHE / f'{goal}.json'
        req = request(goal)
        if online and not dest.exists():
            record = call(req)
            CACHE.mkdir(exist_ok=True)
            with dest.open('x') as out:
                json.dump(record, out, indent=2)
                out.write('\n')
        if not dest.exists():
            status[goal] = 'not run'
            continue
        record = json.loads(dest.read_text())
        if record['request'] != req:
            raise ValueError('cached prompt mismatch')
        try:
            valid['model_' + goal] = parse(record['content'])
        except (ValueError, TypeError):
            status[goal] = 'invalid format'
        else:
            status[goal] = 'valid'
    return valid, status


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--online', action='store_true', help='request at most two uncached responses')
    print(plans(parser.parse_args().online))
