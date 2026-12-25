from collections import Counter
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from scripts.instagram_growth import reel_pilot, scorecard
from scripts.instagram_growth.autonomy import admission, policy, renewal, series, worker
from tests.test_instagram_auto_policy import city, keys, metadata


def test_four_bounded_episodes_with_independent_sources():
    items = [series.build(slug) for slug in series.BRIEFS]
    assert len({i['source_file'] for i in items}) == len({i['claim_id'] for i in items}) == 24
    assert Counter((i['visual'], i['hook_structure']) for i in items) == {
        (layout, hook): 3 for layout in series.TOPICS for hook in ('claim', 'question')}
    for i in items:
        assert policy.verify_script(i)['source_fidelity'] == 'FIXED_ESSAY_ILLUSTRATION'
        assert i['label'].endswith('?') == (i['hook_structure'] == 'question')
        assert i['concept_id'] not in renewal.HELD_DRAFTS
    report = scorecard.renewable_results([], items, {}, datetime.now(timezone.utc))
    assert len(report['episodes']) == 4
    for episode in report['episodes']:
        assert all(a['admitted_claims'] == 3 for a in episode['arms'].values())
        assert episode['winner'] is None
    with pytest.raises(policy.Quarantine):
        policy.compile_script(city(), creative=items[0]['template_parameters']['creative'])


def test_no_replay_backlog_or_expired_episode(monkeypatch):
    monkeypatch.setattr(policy, 'discover', lambda: ([], []))
    now = datetime.now(timezone.utc)
    state = {'receipts': {}}
    history = []
    for layout in ('exchange', 'fork', 'trace'):
        item, = worker.series_plan(state, history, (), now)[0]
        assert item['visual'] == layout
        history.append(dict(item, video_sha256=item['concept_id']))
    assert not worker.series_plan(state, history, (), now)[0]
    state['receipts'][history[0]['concept_id']] = dict(status='published', published_at=now.isoformat())
    later = now + timedelta(days=14)
    assert worker.series_plan(state, history, (), later)[0][0]['visual'] == 'sequence'
    with pytest.raises(policy.Quarantine, match='episode_closed'):
        renewal.exposure(series.build('friends'), history, state, now=later)


def test_require_bound_copy_media_and_meta_disclosure(tmp_path, monkeypatch):
    item = series.build('nonviolent')
    key = keys(tmp_path, monkeypatch)
    meta = metadata(item)
    meta.update(concept=item, captions=dict(model_revision='fixture', words=[dict(end=2)] * 6))
    signed = admission.admit(item, meta, item['text'], key)
    admission.verify_manifest(signed)
    assert signed['ai_generated'] is True and 'AI-generated narration' in signed['caption']
    payload = {}

    def capture(url, data, **kwargs):
        payload.update(data)
        return SimpleNamespace(status_code=200, json=lambda: {'id': 'test'})

    monkeypatch.setattr(reel_pilot.requests, 'post', capture)
    reel_pilot.create_reel_container(signed, 'fixture', 'fixture')
    assert payload['is_ai_generated'] == 'true'
    for field in (False, None):
        with pytest.raises(policy.Quarantine, match='missing_ai_disclosure'):
            admission.verify_manifest(admission.seal(dict(signed, ai_generated=field), key))
    stale = deepcopy(signed)
    stale['admission'].update(policy_digest='46cf724bc5b501fbe1b8a84b8adf55c877c64d065a6ea04655d61b40617bbf58',
                              runtime_digest='0ec4728c1d8f6c5151b1c8c31a4d855bef4e18cb0f9430c064b63e789cec4bfb')
    with pytest.raises(policy.Quarantine):
        admission.verify_manifest(admission.seal(stale, key))
    meta['captions']['words'][-1]['end'] = 3.1
    with pytest.raises(policy.Quarantine):
        admission.qa_check(item, meta, item['text'])
    item['graphic_labels'][0] = 'Invented'
    with pytest.raises(policy.Quarantine):
        policy.verify_script(item)


def test_replies_follow_measured_exchange_with_separate_clock_and_fixed_copy(tmp_path, monkeypatch):
    from scripts.instagram_growth.autonomy import creative
    monkeypatch.setattr(policy, 'discover', lambda: ([], []))
    old = series.build('friends')
    now = datetime.now(timezone.utc)
    state = {'receipts': {old['concept_id']: dict(status='published', published_at=(now-timedelta(days=20)).isoformat())},
             'observations': {old['concept_id']+'-7d': {}}}
    history = [dict(old, video_sha256=old['concept_id'])]
    replies = [series.build(key) for key in series.REPLIES]
    assert len({x['source_file'] for x in replies}) == 6
    assert Counter(x['hook_structure'] for x in replies) == {'question': 3, 'claim': 3}
    for index, item in enumerate(replies):
        at = now + timedelta(days=index*2)
        assert worker.series_plan(state, history, (), at)[0] == [item]
        policy.verify_script(item)
        assert item['label'].endswith('?') == (item['hook_structure'] == 'question')
        assert item['scenes'][2]['narration'] in creative.caption(item)
        assert 'leonlins.com/reply' in creative.caption(item)
        assert item['scenes'][3]['narration'].endswith('Follow for more ways to answer awkward messages.')
        history.append(dict(item, video_sha256=item['concept_id']))
        state['receipts'][item['concept_id']] = dict(status='published', published_at=at.isoformat())
    report = scorecard.renewable_results([], history, state, now+timedelta(days=11))
    episode, = [e for e in report['episodes'] if e['episode_id'] == replies[0]['creative_trial']['episode_id']]
    assert episode['status'] == 'arm_complete' and episode['winner'] is None
    assert all(a['published_claims'] == 3 for a in episode['arms'].values())
    with pytest.raises(policy.Quarantine, match='episode_closed'):
        renewal.exposure(replies[-1], history, state, now=now+timedelta(days=14))

    key = keys(tmp_path, monkeypatch)
    item = replies[0]
    meta = metadata(item)
    meta.update(concept=item, captions=dict(model_revision='fixture', words=[dict(end=2)] * 6))
    signed = admission.admit(item, meta, item['text'], key)
    admission.verify_manifest(signed)
    signed['admission']['runtime_digest'] = 'e3d9e4320b4894cdff8752d9484e653836e1f0ed6deccf872cd8a4c79b824751'
    with pytest.raises(policy.Quarantine, match='stale_or_changed'):
        admission.verify_manifest(admission.seal(signed, key))
