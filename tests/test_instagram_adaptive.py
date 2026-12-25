from datetime import datetime, timezone

import pytest

from scripts.instagram_growth.autonomy import admission, learning, outcomes, policy, series, worker
from tests.test_instagram_auto_policy import keys, metadata

DAY = learning.DAY
START = datetime(2027, 1, 1, tzinfo=timezone.utc)
ACCOUNT = 'avoidboringpeople'


def cohort(count=6, followers=0, reach=5):
    state = dict(receipts={}, observations={}, account_snapshots={})
    names = list(series.REPLIES) + ['try-follow-'+s for s in series.NEXT]
    history = []
    for i, slug in enumerate(names[:count]):
        item = series.build(slug)
        concept = item['concept_id']
        history.append(dict(item, video_sha256=concept))
        stamp = START + (i + 7*(i//6))*DAY
        state['receipts'][concept] = dict(status='published', published_at=stamp.isoformat())
        state['observations'][concept+'-7d'] = dict(
            concept_id=concept, account=ACCOUNT, window='7d', published_at=stamp.isoformat(),
            captured_at=(stamp+7*DAY).isoformat(), actual_age_hours=168,
            metrics=dict(reach=reach, saved=0, shares=0))
        for date, n in [(stamp, 0), (stamp+7*DAY, followers)]:
            state['account_snapshots'][str(date)] = dict(account=ACCOUNT, captured_at=date.isoformat(),
                                                         followers_count=n)
    return state, history, stamp + 9*DAY


def test_low_reach_rotates_without_selecting_winner(monkeypatch):
    state, history, now = cohort()
    monkeypatch.setattr(policy, 'discover', lambda: ([], []))
    assert not worker.series_plan(state, history, (), now-3*DAY)[0]
    plan, _, slots = worker.series_plan(state, history, (), now)
    assert slots['learning']['action'] == 'rotate'
    assert slots['learning']['winner'] is None
    assert learning.key(plan[0]).startswith('try-follow-')
    assert plan[0]['visual'] != 'exchange'
    del state['receipts'][history[-1]['concept_id']]
    assert not worker.series_plan(state, history, (), now)[0]


@pytest.mark.parametrize('followers,counts,action', [
    (0, (5, 2, 1, 0), 'follow'),
    (1, (5, 2, 1, 0), 'replicate'),
    (1, (5, 0, 1, 0), 'site'),
    (1, (0, 0, 0, 0), 'site'),
])
def test_site_is_strictly_secondary(tmp_path, followers, counts, action):
    state, history, now = cohort(followers=followers, reach=35)
    rows = learning.published(state, history)
    period = learning.window(rows)
    assert period == dict(path='/reply', start='2027-01-01', end='2027-01-13',
                          baseline_start='2026-12-19', baseline_end='2026-12-31')
    with pytest.raises(ValueError):
        outcomes.record(tmp_path, rows, now-DAY, period, counts)
    with pytest.raises(ValueError):
        outcomes.record(tmp_path, rows, now, period, (0, 3, 1, 1))
    outcomes.record(tmp_path, rows, now, period, counts)
    report = outcomes.read(tmp_path)
    decision = learning.decide(state, history, now, report)
    assert decision['action'] == action
    assert learning.candidates(decision, history)[0].startswith('try-site-' if action == 'site' else 'try-follow-')
    report['window']['path'] = '/try'
    assert learning.website(rows, report) == 'unknown'


def test_missing_is_never_zero_and_late_site_does_not_block_forever():
    state, history, now = cohort(followers=1)
    assert learning.decide(state, history, now)['action'] == 'await_site'
    assert learning.decide(state, history, now+8*DAY)['action'] == 'explore'
    point = next(iter(state['observations'].values()))
    point['actual_age_hours'] = 193
    assert learning.decide(state, history, now)['action'] == 'review_missing_data'
    point['actual_age_hours'] = 168
    state['account_snapshots'].clear()
    assert learning.decide(state, history, now)['action'] == 'review_missing_data'


def test_retirement_and_supply():
    state, history, now = cohort(12)
    decision = learning.decide(state, history, now)
    assert decision['action'] == 'retire_format'
    assert not learning.candidates(decision, history)
    first = next(iter(state['observations'].values()))['metrics']
    first['saved'] = None
    assert learning.decide(state, history, now)['action'] == 'review_missing_data'
    first['saved'] = 1
    choices = learning.candidates(learning.decide(state, history, now), history)
    assert choices[0].startswith('try-practice-')
    assert 'try-practice-microwave' not in choices
    assert learning.decide(*cohort(18, followers=1))['action'] == 'review_supply'


@pytest.mark.parametrize('name', ['reply-feedback', 'try-follow-microwave', 'try-site-microwave', 'try-practice-microwave'])
def test_earlier_runtime_cannot_sign_new_series(tmp_path, monkeypatch, name):
    key = keys(tmp_path, monkeypatch)
    item = series.build(name)
    meta = metadata(item)
    meta.update(concept=item, captions=dict(model_revision='fixture', words=[dict(end=2)] * 10))
    signed = admission.admit(item, meta, item['text'], key)
    admission.verify_manifest(signed)
    signed['admission']['runtime_digest'] = '5804f85290e77a51ca8145823f474b3ef171ea15063a58954e15f7da7ca5c86f'
    historical = admission.seal(signed, key)
    if name.startswith('reply-'):
        admission.verify_manifest(historical)
    else:
        with pytest.raises(policy.Quarantine, match='stale_or_changed'):
            admission.verify_manifest(historical)


def test_reach_can_order_openings_but_never_declare_a_winner():
    state, history, now = cohort()
    for hook in ('claim', 'question'):
        for m in history:
            state['observations'][m['concept_id']+'-7d']['metrics']['reach'] = 30 if m['hook_structure'] == hook else 20
        decision = learning.decide(state, history, now)
        assert decision['winner'] is None
        assert decision['exploratory_hook'] == hook
        assert series.build(learning.candidates(decision, history)[0])['hook_structure'] == hook


def test_expired_draft_cannot_consume_slot():
    state, history, now = cohort()
    del state['receipts'][history[-1]['concept_id']]
    assert learning.closed(history[-1], history, state, now)
    assert not learning.closed(history[-1], history, state, now-DAY)


def test_skip_rate_guides_openings_only_with_repeated_exposure():
    state, history, now = cohort()
    for m in history:
        point = state['observations'][m['concept_id']+'-7d']['metrics']
        claim = m['hook_structure'] == 'claim'
        point.update(reach=35 if claim else 20, reels_skip_rate=90 if claim else 55)
    decision = learning.decide(state, history, now)
    assert decision['hook_basis'] == 'skip_rate'
    assert decision['exploratory_hook'] == 'question' and decision['winner'] is None
    for point in state['observations'].values():
        point['metrics']['reach'] //= 4
    decision = learning.decide(state, history, now)
    assert decision['hook_basis'] == 'reach' and not decision['hook_skip']


def test_older_runtime_cannot_admit_new_rehearsal(tmp_path, monkeypatch):
    key = keys(tmp_path, monkeypatch)
    for name in ('reply-feedback', 'reply-live-feedback'):
        item = series.build(name)
        meta = metadata(item)
        meta.update(concept=item, captions=dict(model_revision='fixture', words=[dict(end=2)] * 10))
        signed = admission.admit(item, meta, item['text'], key)
        signed['admission']['runtime_digest'] = 'e79550ec5d8647f732164676a8c72683f4298c27e99c06ddce6f7efb530e8cae'
        historical = admission.seal(signed, key)
        if name.startswith('reply-live-'):
            with pytest.raises(policy.Quarantine, match='stale_or_changed'):
                admission.verify_manifest(historical)
        else:
            admission.verify_manifest(historical)


def test_recovery_skips_retired_exchange_and_exhausted_attempts(tmp_path, monkeypatch):
    import json
    run = tmp_path/'runs'/'fixture'
    run.mkdir(parents=True)
    previous = series.build('friends')
    state = dict(auto_inventory={'prior': dict(manifest=previous)},
                 observations={previous['concept_id']+'-7d': {}})
    old = series.build('no')
    blocked, fresh = [series.build(k) for k in list(series.REPLIES)[:2]]
    for i, item in enumerate([old, blocked, fresh]):
        pending = dict(concept_id=item['concept_id'], script=item)
        (run/f'{i}-upload.json').write_text(json.dumps(dict(manifest=pending)))
    recovered = []
    monkeypatch.setattr(worker, 'finish_upload', lambda root, path: recovered.append(path.name) or True)
    assert worker.recover(tmp_path, None, {}, None, 1, state=state,
                          blocked=[blocked['concept_id']]) == [fresh['concept_id']]
    assert recovered == ['2-upload.json']
