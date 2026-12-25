"""Finite, versioned illustrations. Never accept prose from the queue."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from . import policy, renewal

TOPICS = {'exchange': 'communication', 'fork': 'choices', 'trace': 'turning points', 'sequence': 'methods'}
BRIEFS = json.loads((Path(__file__).parents[1] / 'specs/visual-series.json').read_text())


REPLIES = json.loads((Path(__file__).parents[1] / 'specs/replies.json').read_text())
REPLY_CONTROL = dict(layout='exchange', structure='question', audience='better_replies')


def control(layout):
    return dict(layout=layout, structure='question', audience='essay_readers')


def build(slug):
    key = slug
    reply = key in REPLIES
    if reply:
        slug = key.removeprefix('reply-')
    if slug not in BRIEFS:
        raise policy.Quarantine('unknown_series_source')
    brief = REPLIES[key] if reply else BRIEFS[slug]
    path = Path(brief['source_file'])
    if not path.is_file() or policy.sha(path.read_bytes()) != brief['source_sha256']:
        raise policy.Quarantine('series_source_changed')
    _, front, body = path.read_text().split('---', 2)
    date = re.search(r'^pubDate:\s*([0-9-]{10})', front, re.M)
    if (not date or date[1] > datetime.now(timezone.utc).date().isoformat()
            or re.search(r'^draft:\s*true', front, re.M) or path.parent.name[11:] != slug):
        raise policy.Quarantine('unpublished_series_source')
    anchor = body.split('\n\n')[brief['paragraph']]
    claim = 'claim-' + policy.sha({'source': str(path), 'paragraph': policy.clean(anchor)})[:24]
    layout, lines, labels = brief['layout'], brief['narration'], brief['labels']
    value = dict(protocol=renewal.PROTOCOL, factor='visual_hook', control=REPLY_CONTROL.copy() if reply else control(layout),
                 arm=brief['arm'], evidence=None)
    structure = renewal.specification(value)['structure']
    topic = TOPICS[layout]
    source = 'https://leonlins.com/writing/' + slug
    item = dict(source_file=str(path), source_sha256=brief['source_sha256'], source_anchor=anchor,
                source_url=source, source_date=date[1], topic=topic, claim_id=claim,
                copyright_basis='owned_nonquoted_commentary', auto_policy=policy.VERSION,
                scenes=[dict(narration=line, headline=head, detail=topic)
                        for line, head in zip(lines, [lines[0], *labels], strict=True)],
                standalone_context=dict(subject=brief['subject'], situation=lines[1], payoff=lines[-1]),
                audience=dict(position='essay_readers', intended_viewer='Readers interested in ' + topic,
                              specific_problem=lines[1], promised_payoff=lines[-1]),
                label=lines[0], graphic_labels=list(labels), visual=layout, presenter=False,
                voice='af_heart', caption_words=5, caption_strategy='source_question',
                hook_type=structure, hook_structure=structure, cta_type='practice',
                experiment_bucket='exploration', pair_role='graphics',
                research_origin='article_first_control', research_evidence_id=None,
                template_parameters=dict(series=key, hook=0),
                creative_trial=dict(owned_site_campaign=None, max_posts_per_arm=renewal.MAX_POSTS,
                                    block=dict(topic=topic, source_article=source),
                                    primary_outcomes=['account_net_followers', 'qualified_owned_site_outcomes']))
    if reply:
        item['audience'].update(position='better_replies', intended_viewer='People looking for words in awkward conversations', promised_payoff=lines[2])
        item['standalone_context']['payoff'] = lines[2]
        item['scenes'][3]['narration'] = brief['why'] + ' ' + lines[3]
        item['cta_type'] = 'follow'
    return policy.validate(renewal.finalize(item, value))
