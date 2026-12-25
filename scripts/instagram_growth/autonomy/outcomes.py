"""Private, aggregate-only website observations for the current completed batch."""
import argparse
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import tempfile

import requests
from scripts.instagram_growth import retention
from . import learning

FILE = 'reader-outcomes.json'


def read(root):
    try:
        path = root / FILE
        if path.stat().st_size > 2048:
            return None
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def record(root, batch, now, window, values):
    if len(batch) != learning.BATCH or window != learning.window(batch):
        raise ValueError('Mismatched publication period')
    if now.date() < datetime.fromisoformat(window['end']).date() + timedelta(days=2):
        raise ValueError('Wait for complete Analytics days')
    data = dict(account='avoidboringpeople', site='leonlins.com', window=window,
                captured_at=now.isoformat(), **dict(zip(
                    ('sessions', 'actions', 'prior_sessions', 'prior_actions'), values, strict=True)))
    if learning.website(batch, data) == 'unknown':
        raise ValueError('Incomplete aggregate counts')
    with tempfile.NamedTemporaryFile('w', dir=root, delete=False) as f:
        json.dump(data, f)
    Path(f.name).replace(root / FILE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--window', nargs=5, metavar=('PATH','START','END','PRIOR_START','PRIOR_END'))
    parser.add_argument('--counts', nargs=4, type=int, metavar=('SESSIONS','ACTIONS','PRIOR_SESSIONS','PRIOR_ACTIONS'))
    args = parser.parse_args()
    if bool(args.window) != bool(args.counts):
        parser.error('supply window and counts together')
    root = Path(json.loads((Path.home()/'.config/abp-instagram/auto.json').read_text())['root'])
    response = requests.get('https://api.github.com/repos/leonlinsx/avoid-boring-people/contents/instagram-state.json',
                            params={'ref':'abp-instagram-state'}, headers={'Accept':'application/vnd.github.raw+json',
                            'Cache-Control':'no-cache'}, timeout=30)
    response.raise_for_status()
    state, _ = retention.restore(response.json(), retention.public_read)
    if state['account'] != 'avoidboringpeople':
        raise ValueError('Wrong account')
    items = [r['manifest'] for r in state.get('auto_inventory', {}).values()]
    rows = learning.published(state, items)
    n = len(rows) // learning.BATCH * learning.BATCH
    now = datetime.now(timezone.utc)
    if args.counts:
        batch = rows[n-learning.BATCH:n]
        window = dict(zip(('path','start','end','baseline_start','baseline_end'), args.window, strict=True))
        record(root, batch, now, window, args.counts)
    decision = learning.decide(state, items, now, read(root))
    decision['days_since_post'] = learning.stalled(state, now)
    ledger = root / f'usage-{now:%Y-%m}.json'
    usage = json.loads(ledger.read_text()) if ledger.exists() else {}
    decision['operations_reserved'] = usage.get('operations_reserved', 0)
    decision['last_upload_attempt_day'] = usage.get('last_attempt_day')
    decision['upload_review'] = [k for k, n in usage.get('attempts', {}).items() if n >= 2]
    print(json.dumps(decision, indent=2))


if __name__ == '__main__':
    main()
