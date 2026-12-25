# Bounded creative protocol ABP-CREATIVE-001

For the current guarded graphics factory, see
[history-derived ABP-CREATIVE-002 episodes](instagram-growth-renewable-creative.md).
The V1 contract below is retained for historical admissions and offline trials;
its once-per-claim restriction and finite live selector are superseded by V2.

Depends on the [read-only Issue #149 proof](instagram-growth-outlier-research.md).
This protocol was introduced as opt-in; a separately reviewed default activation now permits guarded graphics production unless explicitly disabled in local configuration. Issue #149 requires
strategic review before merge; it does not require individual video approval.

## Tests and boundaries

Every new protocol concept freezes its intended viewer, specific problem,
promised payoff, single primary factor, arm, hypothesis, source, hook structure,
caption strategy and research origin before rendering. The payoff is an
attributed perspective with its conditions, never a guaranteed life outcome.

| Factor | Control | Treatment | Hypothesis |
|---|---|---|---|
| Audience | Someone making a choice | Someone reassessing an earlier choice | Decision-stage positioning changes qualified discovery and follower context. |
| Hook | Diagnostic question before an attributed perspective | Attributed exact source statement before the complete perspective | A statement-first structure earns more qualified discovery than a question-first structure. |
| Caption | Reflection prompt | Invitation to examine the full owned article | A full-context invitation produces more qualified owned-site outcomes. |
| Research | Article-first question structure | Original source-first structure informed by a verified relative outlier's caption pattern | External structural evidence improves bounded follow-up selection over the article-first control. |

Only a subset of exploration enters these trials. Planned 60/25/15 allocation,
article-first controls remain. Trial voices, graphics and caption segmentation
are held constant where possible. This production protocol is graphics-only;
new native-presenter experiments cannot be admitted. Historical matched-format
results remain one idea rather than independent replications. Different
claims are used between arms; the duplicate exception remains limited to the
existing exact matched format pair.

Each arm stops at three graphics posts from three distinct claims. Arms
may run concurrently. Selection balances source-article/topic blocks; analysis
also records the preregistered UTC six-hour bin from actual publication
receipts. There is no fixed content calendar or new schedule. Actual durations,
voices, formats, CTA, missing blocks and target-age eligibility remain visible.
Limited source supply can leave a trial incomplete; it never lowers admission
standards or authorizes repeats. The strict archive currently supplies only
14 eligible owned paragraphs plus the existing vetted reference set.

## Admission and compatibility

The complete original paragraph remains unchanged in the explanatory beats.
The new statement-first hook repeats its exact first sentence with explicit
Leon Lin attribution. No model or competitor supplies factual prose. Existing
scope/rights exclusions, source hashes, independent ASR and audible qualifiers,
technical QA, fictional-presenter provenance, byte hashes, signatures, CAS,
kill switches and <=3 ordinary Reels/rolling 24h with >=3h spacing remain.

New metadata and captions must reconstruct exactly. Existing released V1
envelopes are never rewritten or re-signed: the two frozen protected-main V1 runtime releases (original and guarded GPU
graphics), with their unchanged source policy, remain valid **only** after unchanged V1 reconstruction.
It cannot validate new creative fields or arbitrary historical runtimes. A
genuine published V1 canary receipt is a public regression fixture, alongside
negative cases for mixed digests, changed content and forged fields.

New arm source URLs carry fixed ABP campaign tags and concept IDs, using the
site's existing append-once first-touch attribution. Canonical source URLs stay
untagged. Instagram caption URLs are not represented as clickable links. Tags
can attribute a preserved copied URL; untagged/profile traffic cannot be assigned
to an arm. The protocol does not modify a profile link or claim that one was
verified. No viewer identifier, tracking pixel or newsletter send is added.

## Weekly decisions and research exceptions

The existing scorecard compares same-age 24h/48h/7d observations, distinct claims
and articles, shared observational blocks, treatment counts and missing data.
Account follower gains cannot be apportioned to overlapping arms. Attention
alone never earns a growth winner or exploitation: fresh positive follower
context and reproducible multi-article evidence are still required. Repeated
attributes include the new structure and remain within the finite arm budget.

Qualified owned-site outcomes remain unavailable until independently measured;
no visits or per-Reel follows are estimated. A November 27 read-only query of
existing first-touch rows found zero confirmed `abp_profile` signups. This does
not establish zero traffic or complete conversion attribution. The observed
Instagram follower count is zero; growth is unvalidated.

The research arm needs separately permissioned ABP Facebook-Login discovery
credentials and a creator scope. Public view counts can include paid/Facebook
views; caption patterns are not transcripts or verified audiovisual hooks.
Disclosed promotion and large/unknown creator follower counts are excluded.
Signed synthetic fixtures exercise shadow selection and can never pass live
admission. There are zero actual external outlier receipts in this delivery.
No Monid credit or paid provider is activated.

Following the owner's explicit November 27 approval to activate unattended
creative experiments, the guarded graphics factory defaults to running the finite
`ABP-CREATIVE-001` trial plan. A private `creative_experiments: false` remains an
explicit operator opt-out. The existing global `enabled`, GPU safety hold, and
publication switches remain authoritative; this does not start a stopped service,
create new source material, or override the current inventory budget. Optional
`research_enabled: true`,
`research_creators` (at most four usernames) and
`research_meta_credential_file` select the read-only arm. That absolute file
must be owner-only JSON with `user_id` and `token`; identity must resolve to
@avoidboringpeople. The launcher isolates that credential from Git operations;
the worker consumes/removes it before any renderer/model child. Missing
credentials leave research unavailable while normal article-first work runs.

```sh
python -m scripts.instagram_growth.autonomy.creative --fixture --output .tmp/creative-shadow.json
python -m pytest tests/test_instagram_creative_protocol.py -q
```

The shadow CLI verifies source-bound candidate scripts, creates no media and
publishes/uploads nothing. Its source count is not a media-admission rate.
Real render/ASR evidence must be reported separately from synthetic tests,
live publication receipts and validated growth outcomes.

At code commit `c02664ce3a71e88d87af0f89112314421a46940f`, CPU checks passed
985 Python tests, npm test, lint and build. The real GPU attempt completed voice
and independent transcription but crashed during FlashHead generation with
Xid 79. It admitted, uploaded and published nothing. See the
[GPU incident](instagram-growth-gpu-incident.md). Native media verification
remains incomplete for the optional native presenter. It is not a dependency
of this graphics-only protocol; new native experiment admission is rejected.

A subsequent CPU-only graphics export reused the identical pre-crash voice and
ASR and passed the source/media admission gates with a disposable key; it made
no new GPU call and uploaded/published nothing. All fourteen genuine hosted V1
admissions also verified unchanged under this compiler. See the incident record
for the historical export head, quality measurements and optional presenter gap.

## Graphics production closeout

Merged infrastructure #158 independently validated GPU Kokoro, WhisperX and
faster-whisper without FlashHead and restored the bounded graphics factory.
This protocol inherits that same workload digest, resource limits, incident latch
and unconditional operator PAUSE. Presenter verification is not a prerequisite
for these graphics trials. Native treatment admission is explicitly rejected.
The three-claim arm cap counts graphics posts once; no absent presenter partner
is treated as a replication, a queue obligation or a reason to duplicate content.

The strategic review and PR merges are complete. Guarded graphics creative selection now defaults on in the factory while live external research remains separately credential-gated. Missing
external research credentials affect only that arm, not existing production.

## Native source typography (issue #150; offline pending #160)

`typography` is an additional frozen `ABP-CREATIVE-001` factor, not a new
renderer or an iart dependency. Both arms compile identical narration, voice,
scene timing and captions. Control uses `cards`; treatment uses `source_type`.
Single-sentence paragraphs use the already supported compact narration in both
arms. The complete source paragraph, attribution and qualifications remain
unchanged. Reference scripts and presenter experiments are outside this lane.

The native renderer displays **complete source sentences**, never standalone
comma fragments. All words of the current sentence remain visible while actual
aligned word times drive emphasis. Context-dependent follow-on sentences (such as “This implies”, “If”, or “But”)
stay with the preceding sentence rather than losing their antecedent. The next
independent sentence group appears at its measured start. Type fits in the existing safe area before encoding, with a 38px floor;
whole sentences that cannot fit or exceed 5.5 spoken words/second fail visibly.
No estimated rotation clock, missing-condition excerpts, new factual labels,
model judgment, new assets or inference models are introduced. Existing
captions, disclosure, audio normalization, encoding and every-frame bounds checks
remain authoritative. Failure quarantines the candidate; it does not publish a
control under a treatment identity.

The source/timing plan and readable layout are recorded in the normal media
manifest and independently checked by admission QA. The new module is included
in the runtime digest. Exact protected-main #161 admissions retain compatibility
only for the old factor allowlist; mixing release digests or using those
signatures for typography is refused.

**Live activation is blocked**, even with a signing key: `require_live_evidence`
raises `source_type_waiting_for_treatment_identity`. The normal selector does
not choose this factor. Main lacks #160's versioned treatment identity,
source-aware reuse spacing and matched visual controls. Do not remove this gate
by setting a local flag, editing a manifest or relabeling existing videos.
No timer, production allocation or individual-video approval has been added.

After #160 is ready, a separate verified activation can use the existing
three-distinct-claims-per-arm cap: three matched source claims, control versus
source typography, same audio/timing/CTA, balanced existing publication slots,
60/25/15 allocation, <=3 ordinary Reels per rolling day and >=3h spacing. Existing
source, rights, duplicate/media, quota, kill switch and GPU safeguards still
apply. Same-age 24h/48h/7d measurements feed the existing weekly scorecard's
creative-factor aggregation. Missing metrics remain unavailable; inconclusive
attention evidence never establishes a follower-growth winner. No live metric
is claimed by offline rendering or the synthetic scorecard tests.

Re-run focused checks with:

```sh
python -m pytest tests/test_instagram_source_typography.py -q
```

HyperFrames remains deferred. The original six-video experiment and pinned
reproduction package remain local; no HyperFrames/iart runtime dependency is
part of this change.

The reproducible ten-claim comparison is a CPU-only wrapper around the existing
renderer, verifier and admission QA. It requires a completed cached audio/ASR
batch and refuses to synthesize missing narration or create an admission:

```sh
.tmp/instagram-growth/env/bin/python -m scripts.instagram_growth.factory.typography_benchmark \
  --cached-batch PATH_TO_COMPLETED_AUDIO_BATCH \
  --output .tmp/instagram-growth/source-type-comparison
```

The frozen corpus is `typography_benchmark.CLAIMS`: ten existing owned paragraphs
across creative ideas, product, decision, city, community and learning. It covers
negations, uncertainty, long prose and conditional qualifications. Twenty videos
are rendered (ten per arm) with the same cached waveform in each matched pair.
A changed/missing source, incomplete audio evidence, mismatched waveform, layout
failure, failed decode, ASR/qualification failure or other production QA failure
stops the command. Choose another output directory for a reproducibility run;
completed outputs are never silently overwritten. Local files remain ignored.

## Six replies for awkward conversations · December 25, 2026

At state commit `606d3cbc89597e9719341c8653e144b1cfd2b57b`, the restored ledger
had 38 published Reels with seven-day readings. They received 630 views in
total, median reach of five and no likes, saves, shares or comments. Every
account snapshot since November 21 showed zero followers. The 48-hour
friendship example reached 71 accounts and the angry text example averaged
7.1 seconds watched. These are prompts for a follow-up, with no growth winner.

The leonlins GA4 property showed 823 sessions for November 27 to December 24,
677 direct and none with “instagram” in session source / medium. Direct traffic
may include unattributed Instagram visits. The public profile linked to the
untagged homepage on December 25.

The next exchange episode tests a practical promise. Give viewers one line to
use today, explain why it works and invite them to follow for the next one.
Three questions and three direct openings use different owned passages, the
same voice, chat layout, spoken follow request and visible `leonlins.com/reply`.
The six scripts and the copyable page share `specs/replies.json`. The episode
has its own clock and starts only after an exchange has a seven-day reading.
Existing rate, freshness, disclosure, approval, topic and storage limits apply.

Review from the first publication through seven days after the last, closing
admissions at 14 days or three per arm. Record account follower change, GA4
sessions landing on /reply and sessions with abp_reply_copy or abp_reply_essay.
Separate Instagram source sessions from other sources. The shared path cannot
identify a particular Reel. Compare skips and watch time at the same age only
as diagnostics. Refresh the baseline at launch. Check that the page and events
work before interpreting a blank report. If neither followers nor qualified
visits increase, stop this format and review distribution and the profile
promise before creating more. If both increase, replicate on fresh sources
before expanding. If only one improves, address the weaker step first.
