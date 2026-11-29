# One-time Meta setup for ABP's optional research arm

This is for **@avoidboringpeople only**. The existing article-first factory,
publisher, measurement and weekly review continue without research credentials.
Do not change publication credentials, schedules, budgets, GPU recovery or
`ABP_REELS_ENABLED` / `ABP_AUTO_MODE` to configure this optional arm.

Initial consent/account configuration needs Leon. No routine Reel approval is
introduced. A Facebook User token is not permanent: Meta documents a roughly
60-day life for long-lived User tokens, and revocation/permission changes can
invalidate them earlier. Future reauthorization is a credential exception;
research becomes unavailable while article-first production continues. This
setup does not install a second token-refresh service or promise perpetual access.
[Meta token lifecycle](https://developers.facebook.com/documentation/facebook-login/guides/access-tokens/get-long-lived).

## 1. Confirm ABP account and Page access — owner

Use the existing Meta developer app if it supports **Instagram API with Facebook
Login**. This route differs from the Instagram Login credential used by the
publisher. ABP must be a professional Instagram Business/Creator account linked
to a Facebook Page, and your Facebook developer user must have the required Page
access/tasks. Confirm the Page is linked to `avoidboringpeople`, not `leon.lin.s`.
If the app lacks this product/access, configure it in Meta first; do not change
or replace the existing publishing integration.
[Meta setup prerequisites](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/get-started).

## 2. Authorize the research permissions — owner

Open [Graph API Explorer](https://developers.facebook.com/tools/explorer/) in your
own signed-in Meta session and select your app. Obtain a **Facebook User token**
with `instagram_basic`, `instagram_manage_insights`, `pages_read_engagement`.
If your Page role was granted through Business Manager, Meta additionally
requires `ads_read` or `ads_management`; prefer the read permission when sufficient.
`pages_show_list` is also useful for the one-time Page/IG ID discovery in step 3,
but is not an extra collector requirement once the correct IG ID is known.

Confirm grants and expiry privately in [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/).
Standard/Advanced Access and App Review depend on your app/user roles. If Meta
requires review/business verification, complete that authorization rather than
trying to bypass it with local flags. No paid API/provider is needed.
[Business Discovery permissions](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/business_discovery).

## 3. Identify ABP's Facebook-Login IG User ID — owner

In Graph API Explorer, using the same app/token:

1. `GET /me/accounts?fields=id,name,tasks` — identify the Page linked to ABP.
   This avoids requesting or printing Page access tokens.
2. `GET /PAGE_ID?fields=instagram_business_account` — obtain its connected IG ID.
3. `GET /IG_ID?fields=username` — require exactly `avoidboringpeople`.

The credential file's `user_id` is this **Instagram User ID**, not your Facebook
User ID, Page ID, or an assumed interchangeable Instagram-Login publishing ID.
Leave the existing publisher's secret untouched.
[Meta's Page-to-IG discovery steps](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/get-started).

For unattended collection obtain a long-lived **User** token through Meta's
[documented exchange](https://developers.facebook.com/documentation/facebook-login/guides/access-tokens/get-long-lived),
using your app ID/secret privately. Store the resulting token, not your app
secret. Do not paste tokens into this chat, GitHub, a shell command argument,
shared logs or an issue. Do not substitute a Page token merely because its
expiration behavior differs: this collector follows the documented User-token
Business Discovery contract.

## 4. Choose a small creator scope — owner

Choose one to four exact lowercase usernames (no `@`, URL, wildcards or search queries).
Prefer public, non-age-gated professional creators with English nonfiction
captions relevant to existing ABP topics: choices, learning, work/product,
friendship/community, cities, creativity or time with loved ones. Avoid celebrity,
giveaway and predominantly sponsored accounts. This is a finite permissioned
API scope, not unrestricted discovery or scraping.

Useful accounts have at least six recent Reels aged 7–45 days in the latest 25
media objects: a candidate plus at least five other Reels for a creator median.
The collector requires available follower count below 100,000, candidate views
at least 10,000 and at least three times the recent median, no disclosed
promotion, and a statement/context/question caption pattern with a matching ABP
topic. These are screens, not proof of organic performance or a guarantee any
account will yield evidence. Public counts can include paid and Facebook views.
No caption is treated as a transcript and no external footage/audio is fetched.

The owner chooses the accounts; the software verifies the returned receipts.
There is no need to approve individual clips, handpick claimed viral numbers,
copy media or grant publication rights to outside content. Empty results are an
honest outcome; do not weaken the screens or buy a fallback service.

## 5. Save the credential privately — owner

Run this in a private local terminal. It prompts without echoing the token and
creates an owner-only file. It refuses to overwrite an existing credential.

```sh
python3 - <<'PY'
import getpass, json, os, re
from pathlib import Path
path = Path.home() / '.config/abp-instagram/research-meta.json'
token = getpass.getpass('Long-lived Facebook User token: ').strip()
ig_id = getpass.getpass('Verified ABP Instagram User ID (hidden): ').strip()
if not token or not re.fullmatch(r'[0-9]{5,32}', ig_id):
    raise SystemExit('Token and a verified numeric ABP IG User ID are required')
path.parent.mkdir(parents=True, exist_ok=True)
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w') as output:
    json.dump({'token': token, 'user_id': ig_id}, output)
    output.write('\n')
print('Saved owner-only research credential; no token printed.')
PY
```

For an existing credential, replace it through your private credential workflow,
preserving owner-only permissions. Never print it to inspect it. No credential
or app secret belongs in repository files, `.env` tracked by Git, hosted
publishing secrets, public manifests or media.

## 6. Configure the existing factory — owner

Edit `~/.config/abp-instagram/auto.json`, preserving every existing setting.
Set only these research fields (replace the path/usernames with your own):

```json
{
  "research_meta_credential_file": "/absolute/path/to/research-meta.json",
  "research_creators": ["chosen_creator_one", "chosen_creator_two"],
  "research_enabled": true
}
```

The path must be absolute and the credential file owner-only. The factory
can also report the verified User-token expiry in weekly telemetry.
Set `research_token_expires_at` in `auto.json` to the timezone-aware ISO timestamp
shown by the token debugger, and update or remove that setting whenever the
research credential changes. The report reflects operator-supplied metadata
and the signed producer snapshot. It does not make extra Meta requests.

The installed launcher reads the credential after its public Git operations, forwards the research token
and IG ID to the worker, and the worker removes those variables before recovery,
rendering, storage or other child processes. It does not forward the publishing
credential. The stale installed launcher found during this verification was
updated to the identical already-merged launcher code; no service was started.

The V2 routing change must be merged before expecting research-origin V2
candidates. Do not put an unreviewed branch into the production launcher.

## 7. Let the existing schedule run — no manual production run

No restart, new timer, workflow dispatch, quota reset or forced generation is
needed. The launcher reads configuration on its next normal scheduled execution.
The collector makes at most one attempt per ISO week, including failed attempts;
a previously cached unavailable cycle waits for the next week. Do not delete the
weekly cache to force another attempt. Research can be collected even while the
normal render budget is exhausted, but it cannot refill that budget.

After a scheduled run, inspect **only safe report fields**, for example:

```sh
python3 - <<'PY'
import json
from pathlib import Path
config = json.loads((Path.home()/'.config/abp-instagram/auto.json').read_text())
status = json.loads((Path(config['root'])/'status.json').read_text())
print(json.dumps({k: status.get(k) for k in ('head','research','creative_supply')}, indent=2))
PY
```

`research.status`, `calls`, receipt count, `actual_live_eligible` and a sanitized
`reason` distinguish disabled/unavailable evidence from valid collection.
`creative_supply.research_routing` shows how many V2 candidates and treatments
were routed; collection alone is not proof of admission, publication or growth.
Existing signed inventory and weekly episode reports retain origin, evidence
identity, actual admission/publication/measurement receipts and uncertainty.
Valid evidence still needs an unused structural execution, correct source topic,
exploration allocation, repetition windows, GPU/render budget, media QA, signed
admission and all normal publication gates. Already-executed payoffs cannot be
reposted merely because a new research receipt exists.

If a token expires, access is refused, the API cannot supply comparable counts,
or no eligible structure is found, the collector reports unavailable evidence
and V2 retains the article-first candidate plan. Token errors never justify
changing the publisher or creating manual Reel approvals. Check exceptions in
the existing weekly review; renewing consent, choosing a new permitted creator
scope or leaving research disabled are owner decisions.
