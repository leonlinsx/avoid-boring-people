"""Choose bounded follow-ups from immutable publications, never from generated drafts."""
from datetime import timedelta
from statistics import median

from . import policy, renewal, series

BATCH = 6
DAY = timedelta(days=1)


def key(item):
    return renewal.script(item).get('template_parameters', {}).get('series', '')


def path_for(item):
    name = key(item)
    if name in series.REPLIES or name in series.ORIGINAL_REPLIES:
        return '/reply'
    if name.startswith(('try-site-', 'try-follow-', 'try-practice-')):
        return '/try'
    return None


def published(state, previous):
    rows = {}
    for item in previous:
        concept = item['concept_id']
        receipt = state.get('receipts', {}).get(concept, {})
        if receipt.get('status') == 'published' and path_for(item):
            rows[concept] = (renewal.instant(receipt['published_at']), concept, renewal.script(item))
    return sorted(rows.values())


def window(batch):
    start = batch[0][0].date()
    end = (batch[-1][0] + 7 * DAY).date()
    return dict(path=path_for(batch[0][2]), start=str(start), end=str(end),
                baseline_start=str(start - (end-start) - DAY), baseline_end=str(start-DAY))


def website(batch, report):
    """Only use a complete, exact-period comparison. No attribution to a Reel."""
    if not report or not isinstance(report, dict) or report.get('window') != window(batch):
        return 'unknown'
    if report.get('account') != 'avoidboringpeople' or report.get('site') != 'leonlins.com':
        return 'unknown'
    counts = [report.get(k) for k in ('sessions', 'actions', 'prior_sessions', 'prior_actions')]
    if any(type(v) is not int or not 0 <= v <= 10**8 for v in counts):
        return 'unknown'
    visits, actions, before, prior = counts
    if (not visits and actions) or (not before and prior):
        return 'unknown'
    if actions > prior and visits > before:
        return 'qualified_growth'
    return 'visits_only' if visits > before else 'no_lift'


def follower_change(state, batch):
    points = sorted((renewal.instant(r['captured_at']), r['followers_count'])
                    for r in state.get('account_snapshots', {}).values()
                    if r.get('account') == 'avoidboringpeople' and type(r.get('followers_count')) is int)
    first, end = batch[0][0], batch[-1][0] + 7 * DAY
    before = [n for t, n in points if first-DAY <= t <= first]
    after = [n for t, n in points if end <= t <= end+DAY]
    return after[0]-before[-1] if before and after else None


def readings(state, rows):
    for stamp, concept, item in rows:
        obs = state.get('observations', {}).get(concept+'-7d', {})
        age = obs.get('actual_age_hours')
        metrics = obs.get('metrics', {})
        if (obs.get('account') == 'avoidboringpeople' and obs.get('concept_id') == concept
                and obs.get('published_at') and renewal.instant(obs['published_at']) == stamp
                and obs.get('captured_at') and 7*DAY <= renewal.instant(obs['captured_at']) - stamp <= 8*DAY
                and obs.get('window') == '7d' and type(age) in (int, float) and 168 <= age <= 192
                and type(metrics.get('reach')) is int and metrics['reach'] >= 0):
            yield item, metrics


def diagnose(state, rows):
    """Exploratory only. Require two distinct sources on each side to order hooks."""
    measured = list(readings(state, rows))
    reach = [m['reach'] for _, m in measured]
    groups = {}
    for item, metrics in measured:
        groups.setdefault(item['hook_structure'], {})[item['source_url']] = metrics['reach']
    medians = {k: median(v.values()) for k, v in groups.items() if len(v) >= 2}
    preferred = None
    if set(medians) == {'claim', 'question'} and medians['claim'] != medians['question']:
        preferred = max(medians, key=medians.get)
    by_layout = {}
    for item, metrics in measured:
        by_layout.setdefault(item['visual'], []).append(metrics['reach'])
    layout_reach = {k: median(v) for k, v in by_layout.items() if len(v) >= 2}
    # With enough independent examples, use the opening's own skip signal
    # before reach. Do not treat an unshown video as zero skips.
    skips, by_hook = [], {}
    for item, metrics in measured:
        rate = metrics.get('reels_skip_rate')
        if not metrics['reach'] or type(rate) not in (int, float) or not 0 <= rate <= 100:
            continue
        skips.append(rate)
        if metrics['reach'] >= 10:
            by_hook.setdefault(item['hook_structure'], {})[item['source_url']] = rate
    skip_rates = {k: median(v.values()) for k, v in by_hook.items() if len(v) >= 2}
    basis = 'reach' if preferred else None
    if (set(skip_rates) == {'claim', 'question'}
            and abs(skip_rates['claim'] - skip_rates['question']) >= 10):
        preferred = min(skip_rates, key=skip_rates.get)
        basis = 'skip_rate'
    return dict(median_skip=median(skips) if skips else None, hook_skip=skip_rates,
                hook_basis=basis, layout_reach=layout_reach, measured=len(reach),
                median_reach=median(reach) if reach else None,
                low_distribution=len(reach) >= BATCH and median(reach) < 20,
                exploratory_hook=preferred, winner=None)


def decide(state, previous, now, report=None):
    rows = published(state, previous)
    count = len(rows)
    result = dict(published=count, action='pilot', site='unknown', follower_delta=None,
                  **diagnose(state, rows[:BATCH]))
    if count >= 30:
        return dict(result, action='review_channel')
    if count < BATCH:
        return result
    # Always decide from the last completed set, never mix partial cohorts.
    boundary = count // BATCH * BATCH
    batch = rows[boundary-BATCH:boundary]
    result.update(diagnose(state, batch), window=window(batch))
    result['prior_focus'] = sorted({key(m).split('-', 2)[1] for _, _, m in batch if path_for(m) == '/try'})
    end = batch[-1][0] + 7 * DAY
    if now < end:
        return dict(result, action='await_measurement')
    delta = follower_change(state, batch)
    site = website(batch, report)
    result.update(site=site, follower_delta=delta)
    if result['measured'] < BATCH or delta is None:
        return dict(result, action='await_measurement' if now < end+DAY else 'review_missing_data')
    if boundary >= 12:
        recent = rows[boundary-12:boundary]
        interactions = [m.get(k) for _, m in readings(state, recent) for k in ('saved', 'shares')]
        growth = follower_change(state, recent)
        if growth is None or len(interactions) != 24 or any(type(x) is not int or x < 0 for x in interactions):
            return dict(result, action='review_missing_data')
        if not sum(interactions) and growth <= 0:
            return dict(result, action='retire_format')
    # A final partial set could never earn a new decision.
    if count == boundary and len(available([item for _, _, item in rows])) < BATCH:
        return dict(result, action='review_supply')
    if delta <= 0:
        weak = result['median_skip'] is not None and result['median_skip'] >= 65
        return dict(result, action='rotate' if result['low_distribution'] or weak else 'follow')
    # Missing GA data can only drive exploration, never a positive verdict.
    if site == 'unknown':
        # Leave one weekly review opportunity only when followers grew.
        if count == boundary and now < end + 9*DAY:
            return dict(result, action='await_site')
        return dict(result, action='explore')
    if site == 'qualified_growth':
        return dict(result, action='replicate')
    return dict(result, action='site')


def available(previous):
    # A new caption or trial ID cannot replenish supply.
    used = {key(m).split('-', 2)[-1] if key(m).startswith('try-') else key(m)
            for m in previous}
    return [slug for slug in series.NEXT if slug not in used]


def candidates(decision, previous, research_hook=None):
    action = decision['action']
    if action == 'pilot':
        return list(series.REPLIES)
    if action not in ('site', 'follow', 'rotate', 'explore', 'replicate'):
        return []
    recent = [renewal.script(m) for m in previous if path_for(m) == '/try']

    def rank(slug):
        brief = series.BRIEFS[slug]
        hook = 'claim' if brief['arm'] else 'question'
        layout = brief['layout']
        # Cold start prioritizes untested formats. Even a promising format
        # gets at most two slots before other layouts get a turn.
        uses = sum(x['visual'] == layout for x in recent)
        reach = decision['layout_reach'].get(layout)
        return ((uses // 2), action == 'rotate' and reach is not None,
                -(reach or 0) if action == 'replicate' else 0, uses,
                hook != (decision['exploratory_hook'] or research_hook))
    focus = 'site' if action == 'site' else 'follow'
    if focus in decision.get('prior_focus', ()):
        focus = 'practice'
    return ['try-'+focus+'-'+slug for slug in sorted(available(previous), key=rank)]


def closed(item, previous, state, now):
    """An expired draft stays in history but cannot occupy a planning slot."""
    try:
        renewal.writing_window(item, previous, state, now)
    except policy.Quarantine as error:
        if str(error) != 'writing_episode_closed':
            raise
        return True
    return False


def stalled(state, now):
    dates = [renewal.instant(r['published_at']) for r in state.get('receipts', {}).values()
             if r.get('status') == 'published' and r.get('published_at')]
    return (now - max(dates)).days if dates else None
