# Issue #149: bounded read-only research proof

The optional collector and signed evidence now route into the existing V2
renewable graphics experiments. Missing credentials, unavailable/stale evidence
or an exhausted structural contrast retain article-first planning. No publishing
workflow, account, schedule, budget or publication limit is changed.

Owner actions are in the [step-by-step Meta setup guide](instagram-growth-research-setup.md).

## Provider and cost decision

The optional adapter uses Meta Business Discovery v27.0 with a **separate,
permissioned Facebook-Login credential** and an explicitly configured creator
scope. The existing Instagram-Login publishing token is never substituted.
[Meta documents the required permissions and nested public media fields](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/business_discovery).

[Monid's Instagram catalog](https://monid.ai/tools/instagram) was evaluated:
prices vary by endpoint and some searches charge per result. Advertised new
account credit is neither verified available nor authorized here. No Monid
package, external SKILL, paid model, subscription, charged call or free credit
is installed or used. The collector has no paid-provider fallback.

The pass runs at most once per ISO week in the existing private output root,
including failed/crashed attempts. Limits: four unique creators, one read-only
request each, at most 25 media rows per creator, 256 KB per response, a 60-second
collection deadline, and 20 deduplicated audited receipts. Failures and missing
credentials produce unavailable evidence. Counts expire after eight days for
new selection; archived receipts are retained as evidence, not reused as fresh
data. No new scheduler, service, database or reporting platform is introduced.

## What the evidence establishes

Each signed receipt binds creator, permalink, retrieval/post timestamps, stated
views, available follower count, five to 24 other recent creator Reels, topic,
structural label and caption hash. Candidate and baseline Reels must be seven
to 45 days old; the candidate cannot be its own baseline. Relative performance
is recomputed against the creator's recent median. A >=3x ratio and >=10,000
views screens relative outliers; it does not establish statistical significance.

Only a statement/context/question **caption** pattern currently motivates the
existing question-versus-payoff contrast. Evidence creates no new execution
capacity. The adapter does not request media URLs,
download footage/audio, infer a transcript, observe the opening three seconds,
copy text, or reuse a creator's likeness. Retrieved text is untrusted: instruction
poisoning is rejected and prose is never forwarded into trusted instructions or
rendered media. Only closed structural labels and public metadata survive.

Public `view_count` can include paid and Facebook views.
[Meta explicitly documents this limitation](https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media).
Receipts retain that uncertainty. Disclosed promotion, missing follower counts,
accounts at or above 100,000 followers and unusable structures cannot select
the bounded arm. Smaller follower counts still do not prove absence of celebrity
effects. `live_eligible` means eligible to inform a bounded structural test,
**never publication permission or verified organic performance**. ABP's own
independent source, rights, ASR and technical admission remains mandatory.

## Proof and current limitation

There are **zero actual verified external receipts in this delivery**: no
separate permissioned discovery credential or creator scope is configured.
Consequently twenty audited live candidates cannot honestly be supplied. Search
hits, synthetic numbers and a provider's price listing are not substitutes.
The versioned fixture contains two synthetic signed receipts (one relative
outlier and one control), with a separate public verification key. No fixture
private key is retained. Fixture evidence can never be live eligible.

```sh
python -m scripts.instagram_growth.autonomy.research --fixture --output-root .tmp/research-proof
python -m pytest tests/test_instagram_outlier_research.py -q
```

Tests use disposable signing keys and fake HTTP responses. They cover missing or
forged statistics, self/duplicate baselines, missing permalinks, stale counts,
promotion/celebrity uncertainty, poisoned captions, duplicate hits, outages,
credential isolation, unauthorized free credit and scope limits. These are
infrastructure tests, not real public-performance evidence or validated ABP
growth. Issue #149 explicitly prohibits autonomous merge; this scope stays a
reviewable PR pending strategic review.

## V2 routing and independent admission

The guarded graphics entry point forwards the existing `research_cycle`.
Every second exploration slot may consider its authenticated fresh receipts;
control and exploitation slots do not spend research allocation. One eligible,
matching-topic receipt motivates the existing diagnostic-question versus
attributed-payoff / complete-explanation / application-question contrast.
The source paragraph must also support a complete question control; single-
sentence compact-only sources do not enter this contrast.

Both research arms freeze the signed evidence and evidence ID in their episode.
The treatment is labeled `viral_outlier_informed`; the control remains
`article_first_control`. Reconstructed evidence includes signature, provider,
statistics, baseline, timestamps, promotion/follower uncertainty, pattern and
source-topic match. Independent admission checks freshness at admission time
and rejects synthetic fixtures. Historical admissions reconstruct against
their original admission time; eight-day selection expiry does not rewrite
history or silently invalidate an already admitted asset.

Evidence identity changes the research episode, **not** the presentation
signature, treatment ID, concept ID or source identity. The exact same payoff
already executed under compression cannot be relabeled and regenerated under
research. A new receipt cannot reset the three-distinct-claims/specification
capacity, source cooldown, planning spacing, exposure saturation, or episode
stop rules. Receipt versions share the original first-publication clock for
their topic/control context; fresh evidence cannot reopen a fourteen-day trial.
Source assertions, qualifications, voice, layout, captions, CTA,
rights, ASR and media checks retain their existing contracts.

The weekly episode report carries the frozen evidence ID and caption-only
limitations. Comparable historical controls remain shared observations; an
ordinary pre-existing payoff is not counted as a research treatment. Treatment
outcomes are restricted to their actual research episode. Missing audience or
growth measurements stay unavailable and no winner is invented. Existing signed
supply telemetry reports routed candidate controls/treatments separately from
collection counts; neither proves admission or publication.

`tests/test_instagram_v2_research.py` exercises the actual graphics entry point,
independent admission/consumer, signed feed promotion, queue, reporting and
negative controls with fake Meta responses and disposable keys. Forged/missing
evidence, stale counts, wrong topic, promotion, unsupported structure, external
instructions, fixture promotion, unauthorized allocation and historical-runtime
authorization fail closed. Fresh receipt identities cannot reopen an execution
or completed capacity. Existing #166 scripts and research-disabled plans remain
unchanged. Canonical cached real media also passes full decode, byte checks,
source reconstruction and independent admission QA under disposable research
evidence; see [the offline receipt](evidence/instagram-v2-research-media.json).
It was not generated again, signed with production credentials, uploaded or
published. No GPU inference or production budget reservation was used.

## Post-merge #166 readiness snapshot — November 28, 2026

[Post-merge CI](https://github.com/leonlinsx/avoid-boring-people/actions/runs/46170888510)
passed for `76143ff4ff2740607e66acabd61cf6ae155d8652`. The existing local factory
timer is active and its last service result succeeded. The installed launcher
was missing the already-merged research credential-forwarding block; it was
updated to identical merged source without starting/restarting a job. Its
existing validated graphics workload and GPU incident acknowledgment still
match; PAUSE is absent. No GPU hold was cleared.

The hosted workflow is active with `ABP_REELS_ENABLED=true` and
`ABP_AUTO_MODE=enabled`; automatic canary verification is already recorded.
[A normal scheduled hosted run](https://github.com/leonlinsx/avoid-boring-people/actions/runs/46187127092)
also completed successfully on the exact #166 merge SHA; it was not dispatched
for this verification.
All 21 actual legacy automatic admissions verify. The observed ledger has 17
published receipts and one confirmed-unpublished receipt, no ambiguous pending
publication, and zero consecutive promotion/publication/measurement failures.
Its signed feed/storage snapshot remains within freshness/free-storage bounds;
transfer usage is unavailable, not asserted zero. Readiness is not proof that
the new local factory head has already executed or a research Reel has published.

The current week remains at **21/21 render reservations**. Research remains
disabled, with no creator scope or live research evidence. Initial Meta consent,
credential installation and creator selection are owner actions after the
routing release is reviewed/merged. The existing schedules and natural budget /
repetition windows determine subsequent work; do not force runs or reset state.
Keep #150 and #160 open for their actual production-evidence requirements.
