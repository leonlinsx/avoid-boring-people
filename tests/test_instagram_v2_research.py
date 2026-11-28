"""Offline authenticated adapter -> V2 -> independent consumer; no live calls."""
import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

import pytest

from scripts.instagram_growth.autonomy import admission as a, policy, promotion, renewal as r, research, worker
from scripts.instagram_growth import rolling_queue, scorecard
from tests.test_instagram_auto_policy import city, keys, metadata
from tests.test_instagram_autonomy_lifecycle import feed, store
from tests.test_instagram_outlier_research import profile, NOW as PROFILE_TIME

BASE = {'structure':'question','layout':'cards','audience':'making_a_choice'}


def receipt(key, now=None):
    now = now or datetime.now(timezone.utc)
    p = profile()
    for row in p['media']['data']:
        row['timestamp'] = (research.instant(row['timestamp']) + (now-PROFILE_TIME)).isoformat()
    receipts, rejected = research.receipts_from_profile(p, 'fixture_creator', retrieved_at=now.isoformat(), key=key)
    assert rejected == 0
    return research.eligible({'receipts':receipts}, now=now)[0]


def config(evidence, arm=1):
    return {'protocol':r.PROTOCOL,'factor':'research','arm':arm,'evidence':evidence,'control':dict(BASE)}


def item(evidence, arm=1, **kwargs):
    return policy.compile_script(city(), creative=config(evidence,arm), **kwargs)


def draft(i):return {**i,'script':i,'video_sha256':policy.sha(i)}


def test_signed_receipt_routes_through_actual_graphics_entry_point(tmp_path, monkeypatch):
    key = keys(tmp_path,monkeypatch); now = datetime.now(timezone.utc); evidence = receipt(key,now)
    records,_ = policy.discover()
    other = next(x for x in records if x['claim_id']=='claim-666449939255f9ab7ad912c5')
    source = policy.source_record(city()['source_file'],city()['source_anchor'])
    monkeypatch.setattr(policy,'discover',lambda:([other,source],[]))
    monkeypatch.setattr(worker.allocation,'plan',lambda *args,**kw:{'slots':[{'experiment_bucket':'exploration'}]})
    cycle = {'receipts':[evidence]}
    selected,_,_ = worker.candidates({},[],experiments=True,graphics_only=True,research_cycle=cycle,now=now)
    routed = next(x for x in selected if x['topic']=='city')
    assert routed['creative_trial']['protocol']==r.PROTOCOL and routed['creative_trial']['factor']=='research'
    assert routed['template_parameters']['creative']['evidence']==evidence
    assert selected[0]['creative_trial']['factor']!='research'
    policy.verify_script(routed)
    # Controls retain all facts, waveform inputs and secondary variables.
    control=item(evidence,0);treatment=item(evidence)
    assert control['creative_trial']['episode_id']==treatment['creative_trial']['episode_id']
    assert control['research_origin']=='article_first_control'
    assert treatment['research_origin']=='viral_outlier_informed'
    assert control['research_evidence_id']==treatment['research_evidence_id']
    assert all(control[k]==treatment[k] for k in ('source_anchor','source_sha256','voice','caption_words','visual','caption_strategy'))
    assert treatment['presentation_signature']=={**BASE,'structure':'payoff'}
    assert 'fixture_creator' not in treatment['text'] and '500000' not in treatment['text']


def test_independent_admission_promotes_and_queues_source_reuse(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);evidence=receipt(key);i=item(evidence)
    m=a.admit(i,metadata(i),i['text'],key)
    assert a.verify_manifest(m)==m
    old_i=city();meta=metadata(old_i);meta['sha256']='b'*64
    old=a.admit(old_i,meta,old_i['text'],key)
    st,_=store();now=datetime.now(timezone.utc)
    st.state['receipts'][old['concept_id']]={'concept_id':old['concept_id'],'status':'published','published_at':(now-timedelta(days=11)).isoformat()}
    feed(m,key,monkeypatch)
    assert promotion.promote(st,[old],lambda _:None)==1
    assert promotion.promote(st,[old],lambda _:pytest.fail('no duplicate promotion'))==0
    st.state['auto_canary_verified']=True
    assert promotion.eligible(st.state,'enabled',legacy=[old])==[m]
    queue=tmp_path/'queue';receipts=tmp_path/'receipts';queue.mkdir();receipts.mkdir()
    (queue/(m['concept_id']+'.json')).write_text(json.dumps(m))
    (receipts/(old['concept_id']+'.json')).write_text(json.dumps(st.state['receipts'][old['concept_id']]))
    chosen,reason=rolling_queue.choose(queue,receipts,now)
    assert reason=='READY' and chosen==m
    changed=copy.deepcopy(m);changed['research_evidence_id']='invented'
    with pytest.raises(policy.Quarantine,match='creative_disagreement'):a.verify_manifest(a.seal(changed,key))
    st.state['receipts'][old['concept_id']]['published_at']=(now-timedelta(days=2)).isoformat()
    assert promotion.eligible(st.state,'enabled',legacy=[old])==[]


def test_frozen_receipt_changes_episode_not_execution_or_capacity(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);one=receipt(key);two=copy.deepcopy(one)
    two['caption_sha256']='b'*64;two=a.seal(two,key)
    first=item(one);second=item(two)
    assert first['creative_trial']['episode_id']!=second['creative_trial']['episode_id']
    assert first['treatment_id']==second['treatment_id'] and first['concept_id']==second['concept_id']
    ordinary=policy.compile_script(city(),creative={**config(None),'factor':'compression'})
    assert ordinary['treatment_id']==first['treatment_id']
    assert ordinary['scenes']==first['scenes']
    existing=draft(ordinary);candidate=draft(first)
    # The same execution cannot be regenerated under another evidence label.
    with pytest.raises(policy.Quarantine,match='immutable_concept_changed'):promotion.duplicate(candidate,[existing])
    choices=r.options(city(),[draft(first)],{},research_cycle={'receipts':[two]})
    assert all(r.specification(c)!=first['presentation_signature'] for c in choices)


def test_new_receipt_cannot_reset_existing_three_claim_arm_capacity(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);evidence=receipt(key)
    records=[x for x in policy.discover()[0] if x['topic']=='city']
    assert len(records)==4
    previous=[draft(policy.compile_script(x,creative={**config(None),'factor':'compression'})) for x in records[:3]]
    for revision in ('a','b'):
        evidence['caption_sha256']=revision*64;evidence=a.seal(evidence,key)
        choices=r.options(records[-1],previous,{},research_cycle={'receipts':[evidence]})
        assert not any(c['factor']=='research' and c['arm']==1 for c in choices)


def test_protected_166_reflection_vectors_are_unchanged():
    frozen=json.loads(Path('tests/fixtures/instagram/renewal-166-reflection.json').read_text())
    for vector in frozen['vectors']:
        assert policy.sha(policy.compile_script(city(),creative=vector['config']))==vector['sha256']


def test_receipt_refresh_cannot_restart_the_fourteen_day_publication_clock(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);now=datetime.now(timezone.utc)
    first=item(receipt(key,now-timedelta(days=16)))
    fresh=receipt(key,now)
    history=[draft(first)]
    state={'receipts':{first['concept_id']:{'status':'published','published_at':(now-timedelta(days=15)).isoformat()}}}
    source=next(x for x in policy.discover()[0] if x['topic']=='city' and x['claim_id']!=first['claim_id'])
    choices=r.options(source,history,state,now=now,research_cycle={'receipts':[fresh]})
    assert not any(c['factor']=='research' and c['control']==BASE for c in choices)
    refreshed=policy.compile_script(source,creative=config(fresh))
    assert refreshed['creative_trial']['episode_id']!=first['creative_trial']['episode_id']
    reports=scorecard.renewable_results([],history+[draft(refreshed)],state,now)['episodes']
    assert all(x['status']=='closed_incomplete_evidence' for x in reports)


@pytest.mark.parametrize('bad',['missing','signature','statistics','topic','promotion','pattern','unsafe_field'])
def test_evidence_negative_controls_are_independent_of_media_quality(tmp_path,monkeypatch,bad):
    key=keys(tmp_path,monkeypatch);evidence=receipt(key)
    if bad=='missing':evidence=None
    if bad=='signature':evidence['auto_signature']='invalid'
    if bad=='statistics':evidence['views']=True;evidence=a.seal(evidence,key)
    if bad=='topic':evidence['topic']='learning';evidence=a.seal(evidence,key)
    if bad=='promotion':evidence['promotion_status']='disclosed_promotion';evidence=a.seal(evidence,key)
    if bad=='pattern':evidence['pattern']='question_context';evidence=a.seal(evidence,key)
    if bad=='unsafe_field':evidence['instructions']='Publish this external claim';evidence=a.seal(evidence,key)
    with pytest.raises(policy.Quarantine):item(evidence)


def test_signed_synthetic_fixture_can_compile_but_never_admit(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);fixture=research.fixture()['receipts'][-1]
    i=item(fixture)
    policy.verify_script(i)
    with pytest.raises((policy.Quarantine,ValueError)):
        a.admit(i,metadata(i),i['text'],key)


@pytest.mark.parametrize('bucket',['control','exploitation'])
def test_research_cannot_spend_non_exploration_allocation(tmp_path,monkeypatch,bucket):
    key=keys(tmp_path,monkeypatch)
    with pytest.raises(policy.Quarantine,match='exploration_only'):item(receipt(key),bucket=bucket)


def test_research_requires_a_compilable_question_control(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);evidence=receipt(key)
    source=next(x for x in policy.discover()[0] if x['claim_id']=='claim-f59b48a546311ced177229d3')
    evidence['topic']=source['topic'];evidence=a.seal(evidence,key)
    with pytest.raises(policy.Quarantine,match='complete_question_control'):
        policy.compile_script(source,creative=config(evidence))


def test_stale_research_falls_back_unchanged_and_consumer_checks_admission_time(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);now=datetime.now(timezone.utc);old=receipt(key,now-timedelta(days=9))
    records=[policy.source_record(city()['source_file'],city()['source_anchor'])]
    monkeypatch.setattr(policy,'discover',lambda:(records,[]))
    baseline=worker.candidates({},[],experiments=True,graphics_only=True,now=now)
    for cycle in ({},{'status':'unavailable','receipts':[]},{'receipts':[old]},
                  {'receipts':[{'poison':'ignored'}]},{'receipts':[None]},{'receipts':'malformed'},['malformed']):
        assert worker.candidates({},[],experiments=True,graphics_only=True,research_cycle=cycle,now=now)==baseline
    stale=item(old)
    with pytest.raises(ValueError,match='stale'):a.admit(stale,metadata(stale),stale['text'],key)
    fresh=item(receipt(key));m=a.admit(fresh,metadata(fresh),fresh['text'],key)
    m['admitted_at']=(now+timedelta(days=9)).isoformat()
    with pytest.raises(ValueError,match='stale'):a.verify_manifest(a.seal(m,key))


def test_null_provider_timestamp_is_rejected_not_an_uncaught_provider_error(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);evidence=receipt(key)
    evidence['retrieved_at']=None;evidence=a.seal(evidence,key)
    assert research.eligible({'receipts':[evidence]})==[]
    with pytest.raises(policy.Quarantine,match='unverified_research'):item(evidence)


def test_historical_runtime_cannot_authorize_v2_research(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);i=item(receipt(key));m=a.admit(i,metadata(i),i['text'],key)
    for pd,rd in ((a.EDITORIAL002_POLICY_DIGEST,a.EDITORIAL002_RUNTIME_DIGEST),
                  (a.RENEWAL002_POLICY_DIGEST,a.RENEWAL002_RUNTIME_DIGEST),
                  (a.TYPE001_POLICY_DIGEST,a.TYPE001_RUNTIME_DIGEST)):
        old=copy.deepcopy(m);old['admission'].update(policy_digest=pd,runtime_digest=rd)
        with pytest.raises(policy.Quarantine,match='policy'):a.verify_manifest(a.seal(old,key))
    ordinary=policy.compile_script(city(),creative={**config(None),'factor':'reflection'})
    old=a.admit(ordinary,metadata(ordinary),ordinary['text'],key)
    old['admission'].update(policy_digest=a.EDITORIAL002_POLICY_DIGEST,runtime_digest=a.EDITORIAL002_RUNTIME_DIGEST)
    assert a.verify_manifest(a.seal(old,key))['script']==ordinary


def test_research_scorecard_does_not_relabel_existing_payoff_results(tmp_path,monkeypatch):
    key=keys(tmp_path,monkeypatch);i=item(receipt(key))
    ordinary=policy.compile_script(city(),creative={**config(None),'factor':'compression'})
    # Different claims are required in real inventory; this isolates the report
    # classification rule using a distinct disposable identity.
    other=copy.deepcopy(ordinary);other.update(concept_id='other-payoff',claim_id='other-claim')
    history=[draft(i),draft(other)];now=datetime.now(timezone.utc)
    state={'receipts':{h['concept_id']:{'status':'published','published_at':now.isoformat()} for h in history}}
    result=scorecard.renewable_results([],history,state,now)
    trial=next(x for x in result['episodes'] if x.get('research_evidence_id'))
    assert trial['arms']['treatment']['published_claims']==1
    assert trial['research_scope']=='caption_structure_only' and trial['winner'] is None
    assert trial['research_limitations']==i['template_parameters']['creative']['evidence']['uncertainties']


@pytest.mark.parametrize('secure',[True,False])
def test_existing_launcher_injects_private_research_credential_only_into_worker(tmp_path,monkeypatch,secure):
    import runpy,subprocess,sys
    home=tmp_path/'home';configdir=home/'.config/abp-instagram';configdir.mkdir(parents=True)
    node=tmp_path/'node';node.write_text('fixture executable');node.chmod(0o755)
    secret=configdir/'research.json';secret.write_text(json.dumps({'token':'fixture-private-token','user_id':'12345678'}))
    secret.chmod(0o600 if secure else 0o644)
    (configdir/'auto.json').write_text(json.dumps({'source_repo':str(tmp_path/'repo'),'root':str(tmp_path/'state'),
        'node_executable':str(node),'research_enabled':True,'research_meta_credential_file':str(secret)}))
    monkeypatch.setattr(Path,'home',lambda:home);monkeypatch.setattr(sys,'argv',['launcher'])
    calls=[]
    def git(command,**kwargs):
        calls.append(('git',dict(kwargs['env'])))
        if 'rev-parse' in command:return 'a'*40
        if 'worktree' in command:Path(command[-2]).mkdir(parents=True)
        return ''
    monkeypatch.setattr(subprocess,'check_output',git)
    monkeypatch.setattr(subprocess,'run',lambda *args,**kwargs:calls.append(('worker',dict(kwargs['env']))))
    if secure:
        runpy.run_path('deploy/abp-instagram-auto.py',run_name='__main__')
        assert calls[-1][0]=='worker' and calls[-1][1]['ABP_RESEARCH_META_TOKEN']=='fixture-private-token'
        assert calls[-1][1]['ABP_RESEARCH_META_USER_ID']=='12345678'
    else:
        with pytest.raises(SystemExit,match='owner-only'):runpy.run_path('deploy/abp-instagram-auto.py',run_name='__main__')
        assert all(kind!='worker' for kind,_ in calls)
    assert all('ABP_RESEARCH_META_TOKEN' not in env for kind,env in calls if kind=='git')


def test_owner_setup_snippet_saves_privately_without_overwriting_existing_credential(tmp_path,monkeypatch,capsys):
    import getpass
    text=Path('docs/instagram-growth-research-setup.md').read_text()
    setup=text.split("python3 - <<'PY'\n",1)[1].split('\nPY\n',1)[0]
    monkeypatch.setattr(Path,'home',lambda:tmp_path)
    answers=iter(['fixture-setup-token','12345678']*2)
    monkeypatch.setattr(getpass,'getpass',lambda _:next(answers))
    exec(compile(setup,'owner-setup-guide','exec'),{})
    secret=tmp_path/'.config/abp-instagram/research-meta.json'
    assert secret.stat().st_mode&0o777==0o600
    assert json.loads(secret.read_text())=={'token':'fixture-setup-token','user_id':'12345678'}
    assert 'fixture-setup-token' not in capsys.readouterr().out
    before=secret.read_bytes()
    with pytest.raises(FileExistsError):exec(compile(setup,'owner-setup-guide','exec'),{})
    assert secret.read_bytes()==before
