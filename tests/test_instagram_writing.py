from copy import deepcopy
from datetime import datetime, timedelta, timezone

import pytest

from scripts.instagram_growth.autonomy import admission, policy, renewal, worker
from tests.test_instagram_auto_policy import city, keys, metadata


def test_writing_episode_preserves_reservations_and_deadline(tmp_path, monkeypatch):
    now = datetime.now(timezone.utc)
    record = next(r for r in policy.discover()[0] if r['claim_id'] == renewal.WRITING_CLAIM)
    monkeypatch.setattr(policy, 'discover', lambda: ([record], []))
    pending = dict(policy.compile_script(record), video_sha256='b' * 64)
    state = {'receipts': {}}
    assert not worker.writing_plan(state, [pending], (), now)[0]
    treatment, = worker.writing_plan(state, [], (), now)[0]
    assert treatment['creative_trial']['arm'] == 'treatment'
    assert not worker.writing_plan(state, [dict(treatment, video_sha256='a' * 64)], (), now)[0]
    key = keys(tmp_path, monkeypatch)
    meta = metadata(treatment)
    meta.update(concept=treatment, captions={'model_revision':'fixture', 'words':[{'end':2.1}] * 7})
    signed = admission.admit(treatment, meta, treatment['text'], key)
    assert admission.verify_manifest(signed) == signed
    old = deepcopy(signed)
    old['admission']['runtime_digest'] = '80be8a2b28d1bb5d1e15007685109cd0e4eacf793a7fe292bdf7c5cf62536733'
    old['admission']['policy_digest'] = admission.EDITORIAL002_POLICY_DIGEST
    with pytest.raises(policy.Quarantine):
        admission.verify_manifest(admission.seal(old, key))
    meta['captions']['words'][-1]['end'] = 3.1
    with pytest.raises(policy.Quarantine):
        admission.qa_check(treatment, meta, treatment['text'])
    state['receipts'][signed['concept_id']] = {'status':'published', 'published_at':now.isoformat()}
    assert not worker.writing_plan(state, [signed], (), now + timedelta(days=9))[0]
    control, = worker.writing_plan(state, [signed], (), now + timedelta(days=10))[0]
    assert control['scenes'][1:] == treatment['scenes'][1:]
    assert control['creative_trial']['episode_id'] == treatment['creative_trial']['episode_id']
    assert not worker.writing_plan(state, [signed], (), now + timedelta(days=14))[0]
    with pytest.raises(policy.Quarantine):
        renewal.exposure(control, [signed], state, now=now + timedelta(days=14))
    with pytest.raises(policy.Quarantine):
        policy.compile_script(city(), creative=control['template_parameters']['creative'])
    edited = deepcopy(control)
    edited['scenes'][1]['narration'] = 'Writing always takes an hour.'
    with pytest.raises(policy.Quarantine):
        policy.verify_script(edited)


def test_editorial_hold_preserves_receipts_and_blocks_queue(monkeypatch, tmp_path):
    from scripts.instagram_growth import rolling_queue, scorecard
    now = datetime.now(timezone.utc)
    held = 'abpa-ab6f0a346969817eeb72867a'
    previous = [{'concept_id':held, 'claim_id':renewal.WRITING_CLAIM}]
    state = {'receipts': {}}
    record = next(r for r in policy.discover()[0] if r['claim_id'] == renewal.WRITING_CLAIM)
    renewal.exposure(dict(record, concept_id='candidate'), previous, state, now=now)
    assert scorecard.inventory(previous, state, now)['approved_unpublished'] == 0
    queue = tmp_path/'queue'
    queue.mkdir()
    (queue/'held.json').write_text('{}')
    monkeypatch.setattr(rolling_queue.pilot, 'load_manifest', lambda path: previous[0])
    assert rolling_queue.choose(queue, tmp_path, now)[0] is None
    for status in ('reserved', 'publish_attempted', 'published'):
        state['receipts'][held] = {'status':status, 'published_at':now.isoformat()}
        with pytest.raises(policy.Quarantine, match='claim_cooldown_or_pending'):
            renewal.exposure(dict(record, concept_id='candidate'), previous, state, now=now)


def test_writing_only_has_no_legacy_fallback(monkeypatch):
    from types import SimpleNamespace
    from scripts.instagram_growth import hosted
    monkeypatch.setenv('ABP_REELS_PUBLISH', 'enabled')
    monkeypatch.setenv('ABP_WRITING_EXPERIMENT', 'true')
    monkeypatch.setattr(hosted.promotion, 'eligible', lambda *args, **kwargs: [{'concept_id':'older'}])
    store = SimpleNamespace(state={'receipts':{}, 'pilot_verified':True})
    hosted.publish_one(store)
    assert not store.state['receipts']
