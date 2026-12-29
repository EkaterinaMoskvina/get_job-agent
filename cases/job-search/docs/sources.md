# Where to find fully remote openings

Reviewed first-party documentation on 2026-12-27. Start the pilot with
[Jobicy](https://jobicy.com/jobs-rss-feed) and [Himalayas](https://himalayas.app/api).
Both explicitly support search applications and AI workflows. Jobicy supplies
publication dates and bulk status checks. Himalayas adds time zone and engagement
filters. This order reflects integration readiness. The number of suitable
openings, overlap and review time remain unmeasured.

## Start one manual search

1. From the repository root, install `python -m pip install -r requirements.txt`
   in the project virtual environment. Run `python start.py` and wait for the local
   server on port 8000. Playwright uses a fresh HTTP request context per source.
   It needs no browser installation, session, API key or login.
2. Open [Find openings](http://127.0.0.1:8000/jobs/find) from **Мои вакансии**.
   Enter public keywords such as `data analyst`. Leave both location fields
   empty for all regions. For Canada, enter `canada` for Jobicy and `CA` for
   Himalayas. Only enter public filters. The two providers receive the query,
   their respective location filter and, for Jobicy, the page size.
3. Choose **Начать поиск**. Keep the page open. The local page requests one
   source at a time. If interrupted, return to that page and choose
   **Продолжить поиск**. Use **Остановить поиск** to discard outstanding results
   and skip further requests. Each saved opening commits separately.
4. Check the counts for new, duplicate, skipped and failed items or requests.
   Each source contributes at most ten records from its first page. A failed
   source does not block the other. The same filters have a one-hour cooldown
   per source across restarts. HTTP 429 or 503 pauses the provider across queries
   for `Retry-After` or one hour if unavailable. There are no automatic retries.
5. Open **Мои вакансии**. Verify the opening against the linked post before
   applying. The pilot treats both feeds as remote and skips explicit signs
   of hybrid or office work. Check ambiguous wording manually. The app removes
   expired feed content at startup and when reading openings, retaining a local
   placeholder for application history. It cannot detect early closure between
   checks. Visit the posting for current status.
6. To verify offline, install `python -m pip install -r requirements-test.txt`
   and run `python -m pytest -q cases/job-search/test_feeds.py`. Expect passing
   HTTP tests with synthetic provider responses and local PostgreSQL.

## Review a search

Use [D1–D7 and D25–D34](../PRODUCT.md) to compare occupations, industries,
mobility and engagement terms. Check location, required hours, credentials,
contract, payment and registration against the
[hiring feasibility statuses](../PRODUCT.md#hiring-feasibility-checks-for-d35).
A [fully remote opening](../GLOSSARY.md#work-arrangements) can be limited to
one country. Hiring in several countries leaves permission to travel unknown.

The pilot deduplicates by Jobicy ID, Himalayas GUID or identical posting URL.
Reconcile across sites by verified employer posting URL or ID manually.
Treat a similar title at the same employer as a possible match for review.

### Search paths and priority

These are proposed search terms. For each path, keep the query, source and
reason for inclusion. Search in English and Russian where the directory supports
those languages. Check the source-specific access rules below before collection.

| When to search | Where to start | What to look for |
| --- | --- | --- |
| Every run, including unfamiliar titles | Jobicy and Himalayas, then relevant employer boards | Preferred occupation, transferable duties, data quality, testing, analytics, pipelines, implementation, technical consulting. Compare the employer's industry with the work itself under [D28–D29](../PRODUCT.md). |
| Separate domain search every run | Both APIs, then specialist employers, Outlier and Mindrift | Combine the candidate's field with data validation, terminology, workflow analysis, domain expert, AI trainer, model evaluation and annotation. Include non-coding evaluation. Exclude direct practice and consultations under [D30–D32](../PRODUCT.md). |
| AI safety and model testing | Both APIs, then METR and 80,000 Hours | AI safety, model risk, model evaluator, safety analyst and quality reviewer. Separate testing model outputs from operational work unrelated to technology. |
| Part-time, freelance and project work | Himalayas employment filters and Jobicy job types, then FL.ru, eligible Upwork projects and Mindrift | Run separate queries for part-time, contractor, temporary, fixed-term, B2B, freelance, per-task and consulting work. Keep full-time results too. Confirm actual terms under [D33–D35](../PRODUCT.md). |
| Russian-language coverage check | Habr Career and hh.ru for employment, FL.ru for projects | Try “качество данных”, “аналитик”, “тестирование”, “внедрение”, “эксперт по предметной области”, “оценка ответов ИИ”, “разметка”, “проектная работа” and “частичная занятость”. Verify the actual work location independently of language. |

## Provider contracts and future extensions

The pilot stops after the first page. Full pagination, separate status requests,
scheduled collection under [D46](../PRODUCT.md), and notifications remain future work.
Use these provider rules when evaluating an extension.

### Jobicy

Use the [directory](https://jobicy.com/jobs) for manual review. The
[public Jobs API guide](https://jobicy.com/jobs-rss-feed) documents these steps.

1. Start a new traversal with `GET https://jobicy.com/api/jobs?count=100`.
   No key is required. Optional filters include `geo`, `industry` and `tag`.
   Inspect `jobGeo`, `jobType` and the description. The feed covers seven days
   with a three-hour delay. Record `pubDate` as original publication and
   `expiryDate` as scheduled expiry when present.
2. Follow `nextCursor` sequentially with unchanged filters until null, at most
   100 jobs per page. Cursors expire after 24 hours. Start fresh each run.
   Space starts at least one hour apart, choose a consistent minute 01–59
   and stay below the shared 30 requests per second per IP. Cache results and
   honor `Retry-After` on 429. See [pagination and fair use](https://jobicy.com/jobs-rss-feed).
3. Recheck up to 100 IDs per `GET https://jobicy.com/api/jobs/status?ids=...`.
   Keep active jobs, hide closed jobs and recheck unknown ones. A job that
   has aged out of the feed can still be open. See [batch status](https://jobicy.com/jobs-rss-feed).
4. Credit Jobicy visibly and preserve the free API's Jobicy application URL.
   [Fair use and FAQ](https://jobicy.com/jobs-rss-feed) allow storage and AI
   analysis without a fixed retention period. Keep saved closed items clearly
   marked unavailable and out of active results.

### Himalayas

Use the [directory](https://himalayas.app/jobs) for manual review. Follow the
[API guide](https://himalayas.app/api) and [terms, clause 113](https://himalayas.app/terms).

1. Request `GET https://himalayas.app/jobs/api/search` from the backend.
   Use `q` for keywords and separate passes for `employment_type`, `country`,
   `worldwide` or `timezone` when needed. Inspect `locationRestrictions` and
   `timezoneRestrictions`. Page until an empty result, even after a short
   page. Deduplicate by `guid`. The unfiltered browse endpoint `/jobs/api`
   uses cursors and at most 20 jobs per page. See [endpoint differences](https://himalayas.app/api).
2. Record `pubDate` as the last update in Unix seconds. The provider caches
   responses for at least an hour. No exact publication delay was established.
   Anonymous access has lower unspecified limits. A free key allows 60 requests
   per minute and 10,000 per UTC day across the account. Keep keys server-side
   and respect 429 and any `Retry-After` value. See [API limits](https://himalayas.app/api).
3. Before showing a job, insert `/jobs/api` after the domain of its `guid` and
   request that path. The [status check](https://himalayas.app/api) caches
   answers for about 15 minutes. A 200 confirms open, 410 means remove and
   404 leaves the path unresolved. Remove expired jobs by `expiryDate` even
   if no later scheduled search has run.
4. Cache where possible. Show a visible source link, keep every `applicationLink`
   unchanged and display jobs only in applications the operator controls.
   [Clause 113](https://himalayas.app/terms) prohibits onward distribution and
   requires removal on expiry. Keep aggregate counts for the pilot and delete
   expired listing content from caches and storage.

## Additional sources

For a known employer, verify an opening at its own board first. For a gap in
coverage, try the specialist directory for that search path. For delayed
cross-employer discovery, test Remotive after the first two APIs. Treat latency,
request quotas and storage rights absent from the cited guidance as unknown.

### Employer boards and optional feed

| Source and manual reference | Documented access | Decision for the pilot |
| --- | --- | --- |
| [Greenhouse example at GitLab](https://job-boards.greenhouse.io/gitlab) | [Job Board API](https://docs.greenhouse.io/job-board.html) supports unauthenticated `GET https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true`. Requests can be rate limited. | Check location and description. Record `updated_at` as an update. Verify each employer's reuse terms before storing data. |
| [Lever example board](https://jobs.lever.co/lever) | [Postings API](https://github.com/lever/postings-api) documents published postings at `https://api.lever.co/v0/postings/{site}?mode=json` and the EU host `api.eu.lever.co`. Browser cross-origin access is restricted. | Check `workplaceType` after retrieval. Confirm permission for retention and redistribution separately. |
| [Ashby example board](https://jobs.ashbyhq.com/Ashby) | [Job Postings API](https://developers.ashbyhq.com/docs/public-job-posting-api) uses `https://api.ashbyhq.com/posting-api/job-board/{JOB_BOARD_NAME}`. | Exclude `isListed=false` from discovery. Check `workplaceType=Remote` because `isRemote` includes hybrid. Verify reuse rights per employer. |
| [Remotive](https://remotive.com/remote-jobs) | [Public API](https://remotive.com/remote-jobs/api) delays listings by 24 hours. [Documentation](https://github.com/remotive-com/remote-jobs-api) recommends at most four requests daily to `https://remotive.com/api/remote-jobs` and blocks over two per minute. | Check `candidate_required_location`. Credit and link to Remotive. Do not send jobs to third-party boards or require signup to view them. Clarify retention before archiving. |

### Manual discovery and restricted access

Manual discovery means reading a source directly. For an opening worth pursuing,
look for an independent employer posting or use candidate-authored notes that
can be shared. Pasting a link into Get Job does not grant permission to fetch
or copy its contents. No automatic import or archival rights are assumed here.

| Source | Why check it | Access or eligibility check |
| --- | --- | --- |
| [Habr Career](https://career.habr.com/vacancies) | Technical roles, analytics and remote filters | Use manual search pending verification of collection and storage rights under the [agreement](https://career.habr.com/info/legal/agreement). |
| [hh.ru](https://hh.ru/search/vacancy) | Broader Russian-language roles, including remote work | The [developer agreement](https://dev.hh.ru/admin/developer_agreement) requires registration and an API key. Verify search use, candidate-facing terms and retention before enabling an integration. |
| [FL.ru](https://www.fl.ru/projects/) | Russian-language freelance projects and [one-off assignments](https://www.fl.ru/projects/page-0/) | Review the client's timeline, payment, contract and location. No collection permission established. |
| [Upwork analysis projects](https://www.upwork.com/freelance-jobs/data-analysis/) | Freelance analytics and consulting | Check [geographic eligibility](https://support.upwork.com/hc/en-us/articles/211067778-Who-s-eligible-to-join-and-use-Upwork) first. Operations in [Russia and Belarus](https://support.upwork.com/hc/en-us/articles/5691956088339-Suspended-operations-in-Russia-and-Belarus) are suspended. [API approval](https://support.upwork.com/hc/en-us/articles/43342677368467-Use-bots-and-other-automation-properly) does not authorize scraping. |
| [Outlier](https://outlier.ai/) | Domain expertise and feedback on model outputs | Check identity, project availability and [travel or relocation limits](https://outlier.ai/legal/flexible-working-guidelines). Enrollment alone is not an opening. |
| [Mindrift](https://mindrift.ai/project/annotation) | Per-task annotation, output review and [project-based agent evaluation](https://mindrift.ai/project/agent) | Check [terms §§1–2](https://mindrift.ai/legal/terms) for residence, access and payout restrictions. Task automation requires explicit task permission. Exclude prohibited automation from savings estimates. |
| [METR](https://metr.org/careers) and [80,000 Hours](https://jobs.80000hours.org/) | Direct AI evaluation research and broader [safety and evaluation roles](https://app.80000hours.org/explore-jobs?toggle%5Bhighlighted%5D=true) | Check required attendance and country on each employer page. Count only concrete openings. |
| [Wellfound](https://wellfound.com/remote) | Startup and technology openings | [Talent terms](https://wellfound.com/terms) restrict copying and even manual harvesting. Keep discovery on the site. |
| [We Work Remotely](https://weworkremotely.com/100-percent-remote-jobs) | Worldwide category for manual checks | The [RSS page](https://weworkremotely.com/remote-job-rss-feed) allows credited feed use. [API guidelines](https://weworkremotely.com/api-terms-and-guidelines) bar using any WWR data to build a job search service. Resolve applicability before integrating. |

### Browser automation

Exclude LinkedIn from automated collection, including Playwright, extensions and
AI agents. [LinkedIn's policy](https://www.linkedin.com/help/linkedin/answer/a1341387/prohibited-software-and-extensions)
prohibits unauthorized automation and copying.

For any other source, use Playwright only when the operator explicitly allows
the proposed browser collection. Record the permission URL, allowed pages, rate,
storage and reuse conditions before enabling it. Stop at an access denial,
login requirement outside the approved scope or challenge. Use the documented
API when available. This review established no need for browser control on
the first two sources.

## Evaluate the pilot

1. Compare at least three manual runs as a proposed first check. Use the
   first as baseline and measure additions separately. Use the same role,
   domain and engagement searches in each run. Record incomplete pagination,
   outages and throttling separately from successful empty searches.
2. For each source and search path, count reviewed openings, duplicates, unique
   eligible matches, matches unavailable elsewhere, unresolved hiring cases,
   confirmed closures and review minutes. Keep manual and automated effort
   separate. Report the sample size alongside each proportion.
3. Measure time from original publication to first observation only when the
   publication timestamp is known. For shared openings compare first observation
   times across sources. Keep update timestamps separate. An opening may appear
   and close between manual runs.
4. Compare unique eligible matches per review hour and coverage of paths missed
   by the first integrations. Report zero denominators as unavailable. Expand
   a source when it adds verified matches or reduces review effort. Repeat
   inconclusive comparisons before setting priorities.

For example, if both APIs surface one employer posting, count one opening and
two source observations. If Jobicy reports publication on Monday and Himalayas
reports an update on Wednesday, use Monday to calculate publication age.
Neither timestamp establishes when the other source first displayed it.
