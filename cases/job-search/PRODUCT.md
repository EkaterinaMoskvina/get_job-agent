# Job search

## Current position

The candidate wants to find suitable openings across occupations and see which
additional skills would make promising roles accessible. D1 through D48 record
confirmed preferences. The [first release](#first-release-d48) covers the
entire path from search to interview preparation. Search quality and time
savings remain unmeasured.

Use the [glossary](GLOSSARY.md) to distinguish office attendance from permission
to work across borders. For this personal search, read the local preferences
in `private/job-search-preferences.md` from the repository root when available.
Keep personal choices out of shared defaults.

## Decision history

| ID and date | Decision confirmed in the candidate interview | Risk and next check |
| --- | --- | --- |
| D1 · 2026-12-23 | Prioritize the preferred role while considering any occupation supported by transferable skills. | A title filter could hide relevant work. Check whether a synthetic opening with a different title and matching responsibilities remains visible. |
| D2 · 2026-12-23 | Include promising roles within the candidate's preparation horizon. Identify missing skills and provide a learning plan. | Estimated study time depends on availability. Ask about weekly study time before estimating readiness. |
| D3 · 2026-12-23 | Assess career prospects using earning potential, demand growth, resilience to AI displacement, international demand and remote opportunities. | Relative priorities remain open. Check a trade-off with the candidate before weighting these factors. |
| D4 · 2026-12-23 | Require fully remote work. Prioritize freedom to work across countries. Treat the specified single-country exception as a last resort. | A remote label alone leaves geography unknown. D5 addresses partial restrictions. Clarify when to activate the fallback. |
| D5 · 2026-12-23 | Include fully remote roles that allow free movement across a broad list of permitted countries, even if some countries are excluded. | Hiring in many countries does not establish permission to move between them. Check the travel policy before confirming mobility. |
| D6 · 2026-12-23 | Prefer flexible hours when other conditions are equal. Keep fixed schedules eligible even if they involve evening or overnight work. | Remote work alone does not establish schedule flexibility. Compare two otherwise identical remote openings and verify that both appear with the flexible one first. |
| D7 · 2026-12-23 | Require at least one engagement arrangement accepted by the candidate. | A generic contractor label leaves the specific arrangement unverified. Check whether the employer supports one of the requested arrangements. |
| D8 · 2026-12-23 | Seek openings whose duties can be fully automated. When the candidate's automation threshold is met, pay does not affect eligibility. See D12 for ranking. | Task counts and time saved can differ. D9 defines the measure. D10 covers lower estimates. Handling unknown estimates remains open. |
| D9 · 2026-12-23 | Use the [automation rate](GLOSSARY.md) for D8. For positive baseline hours, calculate `100 * (1 - remaining hours / baseline hours)` over the same period. | Omitting oversight inflates savings. Check that 3 hours of work plus 1 hour of review against 40 hours yields 90%. |
| D10 · 2026-12-23 | Keep attractive openings below the D8 threshold eligible. The candidate selected all three examples in the interview. | The examples establish neither a minimum automation rate nor a pay floor. D11 addresses the relationship between pay and remaining work time. |
| D11 · 2026-12-23 | Calculate [effective hourly earnings](GLOSSARY.md) for each opening with sufficient data and use the estimate as a ranking factor. | D12 and D13 cover both sides of the D8 threshold. |
| D12 · 2026-12-23 | At or above the D8 threshold, keep both openings eligible regardless of pay. With other criteria equal, rank higher effective hourly earnings first. | The candidate chose B over A at equal hours. Verify the pair below. At zero remaining hours the ratio is undefined and ordering remains open. |
| D13 · 2026-12-24 | Below the D8 threshold, keep all otherwise suitable openings without a minimum effective hourly earnings requirement. Rank lower earnings per personal hour below higher ones when other factors are equal. | Check that two equivalent openings at 50% automation paying USD 25 and USD 50 per personal hour both appear, with USD 50 first. See D14 for undisclosed pay. |
| D14 · 2026-12-24 | Keep openings with undisclosed pay. Estimate a range from comparable market data, employer, country and role seniority. Label the estimate and show sources and confidence. | Estimates can be mistaken for employer disclosures. Check that the source of each range is visible. See D15 for the first ranking example. |
| D15 · 2026-12-24 | With other conditions equal, the candidate ranked B (estimated USD 4,000-8,000) above A (employer-stated USD 5,000) for the same pay period. | Both the midpoint and upper bound exceed the stated amount. D16 tests the case where only the upper bound exceeds it. |
| D16 · 2026-12-24 | Keeping B and all other conditions from D15 unchanged, the candidate still ranked B above A when the employer stated USD 6,500. | Ranking by midpoint alone would reverse this choice. Verify both pairs when testing a ranking rule. The examples leave the weight of confidence open. |
| D17 · 2026-12-24 | Include a preliminary automation plan for each opening in search results. For each duty, estimate the time savings, describe the method and tools, and identify setup time and employer restrictions. | A posting may omit workload or tool policies. Check the plan against the example below. See D18 for setup time in ranking. |
| D18 · 2026-12-25 | Estimate how long it takes to recover automation setup time and factor the result into ranking. | D19 distinguishes the two comparisons. |
| D19 · 2026-12-25 | Calculate both the [automation payback period and workload crossover point](GLOSSARY.md). Compare cumulative personal hours over time. | The preferred opening can change with the comparison period. D20 sets the primary comparison period. |
| D20 · 2026-12-25 | Use six months as the primary period for ranking openings by the D19 comparison, including setup and ongoing personal time. | The period can exceed a fixed contract term. Clarify how to compare shorter engagements. Check the six-month example below. |
| D21 · 2026-12-25 | Use [earnings after automation costs](GLOSSARY.md) to compare openings over the D20 period. Deduct each setup expense once and each recurring charge at its billing frequency. | D22 covers unknown reimbursement. Verify the example below. |
| D22 · 2026-12-25 | When employer reimbursement is unconfirmed, assume the candidate pays all automation costs for both the displayed estimate and ranking. | Label the assumption so the candidate can distinguish it from a stated employer policy. Verify that unknown coverage gives the same result as self-funding. |
| D23 · 2026-12-25 | When employer policy on AI or external tools is unknown, compare a plan using external tools if approved with a local plan that keeps data in the employer environment. Show the difference in earnings per personal hour over six months. | Local tools may also require approval. Mark permissions as unverified for both plans. See D24 for ranking. |
| D24 · 2026-12-25 | When tool permissions are unknown and both D23 estimates are available, use their arithmetic mean as the hourly earnings input to ranking. Keep both estimates visible. | Equal weights express a ranking preference. They do not predict employer approval. Verify the example below. |
| D25 · 2026-12-25 | With other conditions equal, the candidate ranked the preferred role at USD 100 per personal hour first, ahead of two alternatives at USD 130 and USD 180. | Verify that the preferred role comes first in this example. The other two positions remain unordered. D26 clarifies the role preference. |
| D26 · 2026-12-25 | Treat the preferred role as a relative ranking preference. Other factors can outweigh it. The candidate also identified a preferred industry. | D25 provides one comparison. No earnings cutoff was set. D27 compares role and industry preferences. |
| D27 · 2026-12-25 | At equal pay, conditions and automation potential, rank B (same occupation without the senior title in the preferred industry), then C (a target growth role in that industry), then A (preferred senior role elsewhere). | Check the order B, C, A for this example. D29 distinguishes the work from the employer. |
| D28 · 2026-12-25 | Give all nine selected areas an industry preference, including consulting assignments for organizations in the preferred industry. | Check one otherwise comparable opening per area against an unrelated role. See D29 for the employer-only case. |
| D29 · 2026-12-25 | Evaluate the work and the employer separately. With other conditions equal, rank C (both match the preferred industry) above B (work alone matches), then A (employer alone matches). | Verify C, B, A using the duties in each opening. This comparison leaves the position of A relative to a role with neither match open. |
| D30 · 2026-12-25 | Run a separate search for openings where prior professional training complements technical skills, including roles the candidate has never held. | A matching employer industry alone is insufficient. Verify that a synthetic role valuing both backgrounds appears even under an unfamiliar title. Check any mandatory credentials independently. |
| D31 · 2026-12-25 | Limit D30 to technology or analytics projects. Exclude openings that require practicing the prior profession, including remote appointments. | Check duties before relying on a title. In the same industry, retain a data quality role and exclude a role that requires direct professional consultations. |
| D32 · 2026-12-25 | Include roles using domain expertise for AI training, output evaluation, safety testing and data annotation even when programming is optional or absent. | Check that reviewing synthetic model outputs qualifies under D31 while a role requiring direct consultations remains excluded. |
| D33 · 2026-12-25 | Consider full-time, part-time, freelance, fixed-term, project-based, technology consulting and per-task work. Apply the fully remote requirement (D4) and check the contracting arrangement (D7) separately for each. | Check that a fully remote per-task assignment with an accepted contract remains eligible and a hybrid assignment fails D4. D34 extends the accepted arrangements. |
| D34 · 2026-12-25 | Extend D7 to independent contractor, B2B and freelance agreements, international contractor platforms, and arrangements requiring registration as a sole proprietor or company abroad. | Willingness to register does not establish an existing entity. Verify that a B2B opening requiring new registration shows that prerequisite. |
| D35 · 2026-12-25 | Assess [hiring feasibility](GLOSSARY.md) for each international opening. Check citizenship and residence restrictions, work location, contract options, payment methods, registration abroad, setup fees and ongoing costs. | Missing evidence can lead to incorrect exclusions. Test all four statuses below. |
| D36 · 2026-12-25 | Consider relocating before the start date for a sufficiently attractive fully remote offer. Flag the move when the current location is excluded. | Verify that a feasible move appears as an additional step under D35. Willingness to move alone does not establish eligibility. See D37 for the relocation criteria. |
| D37 · 2026-12-25 | Assess relocation using income, one-time moving costs, local living costs, automation potential and career prospects. | Compare two destinations for the same opening. Verify that moving costs are counted once and recurring living costs cover the comparison period. Relative weights remain open. |
| D38 · 2026-12-25 | Consider relocation destinations worldwide without a candidate-imposed country or region filter. Apply D35 to each opening and destination before comparing options under D37. | Verify that a destination outside familiar regions is considered and that a location excluded by the employer is never marked available. |
| D39 · 2026-12-25 | Use the current relocation preferences for both one-time moving costs and ongoing living costs under D37. | Check that a solo estimate includes one fare and one insurance policy and excludes additional traveler and pet expenses. |
| D40 · 2026-12-25 | Apply the selected standard of living consistently across destinations in D37. | Compare two destinations using equivalent housing and expense categories. Flag missing estimates and count the move separately from personal travel. |
| D41 · 2026-12-25 | Prefer higher monthly savings after taxes, automation expenses and living costs at the chosen standard. Apply no minimum savings amount or percentage. | Compare two otherwise equal offers. Keep both eligible and rank higher savings first. See D42 for a trade-off with personal time. |
| D42 · 2026-12-26 | At equal career prospects, rank A (USD 2,000 monthly savings, 3 hours per week) ahead of B (USD 4,000, 10 hours), then C (USD 7,000, 30 hours). | Verify A, B, C on this example. Both shorter hours and greater savings per hour predict this order. D43 tests a case where they disagree. |
| D43 · 2026-12-26 | In the revised comparison, rank B (USD 6,000 monthly savings, 6 hours per week) ahead of A (USD 2,000, 3 hours). | Using four weeks for this example, verify USD 250 versus about USD 167 saved per hour. This pair rules out always preferring fewer hours but leaves the exact weights open. |
| D44 · 2026-12-26 | At equal pay, rank C (12 hours of work per week, fully flexible) above B (8 hours per week, 2 hours of required availability daily), then A (3 hours per week, 8 hours of required availability daily). | Verify C, B, A. Distinguish [required availability](GLOSSARY.md) from active work. D45 defines the two rates. |
| D45 · 2026-12-26 | Show [effective hourly earnings and earnings per hour of required availability](GLOSSARY.md) separately, using the same earnings and period for both. | For USD 4,000 over four weeks with 5 active hours inside 40 required hours per week, verify USD 200 per active hour and USD 25 per required hour. |
| D46 · 2026-12-26 | Run the vacancy search automatically once every three days. | Check the interval across month boundaries. A simulated first run on January 30 should be followed by runs on February 2 and February 5. |
| D47 · 2026-12-26 | Notify the candidate of new openings through a Telegram bot. Provide ranked results, filters and full analysis in a personal web dashboard. | Simulate a search with new openings. Check that the notification and dashboard refer to the same results and the candidate can filter and inspect each opening. |
| D48 · 2026-12-26 | The candidate chose option 3 for the first release. Cover search, application and interview preparation in one working flow, then deepen each stage incrementally. | A handoff could lose the selected opening or use the wrong resume. Check one opening across all three stages as described below. |

## First release (D48)

The decision sets the breadth of the first release. The following walkthrough
proposes a minimum acceptance check. Earlier decisions remain in effect as
each stage develops. The exact feature set for each increment remains open.

Use a synthetic profile that documents pipeline design and an opening that
also requires implementation. Add a second opening with a similar title at
a different employer. Simulate notifications, delivery and invitations.

1. Run a search. Verify that both suitable remote openings remain visible,
   the ranking has an explanation and the candidate can select one opening.
   Check the location constraints, estimated automation rate and any missing
   evidence before carrying the selection forward.
2. Follow [job application D2](../job-application/PRODUCT.md). Check that the
   tailored resume and cover letter describe design experience accurately.
   Edit the draft and verify that only approval of the revised version triggers
   simulated delivery to the selected employer.
3. Simulate an invitation for that opening. Follow
   [interview preparation D1 and D2](../interview-preparation/PRODUCT.md).
   Verify that the plan uses the same opening, the approved resume and time
   remaining. Expect a practice question and an exercise on implementation.
   The suggested answer must distinguish experience from the skill gap.

Pass when the candidate can complete all three stages for the selected
opening without an unintended submission or an invented qualification.
Record any failure at the step where it occurs.

## Proposed check for D4 and D5

Compare five otherwise identical synthetic postings. A mandatory office day
fails the attendance requirement. Explicit worldwide permission meets the
mobility preference. A remote posting with no location details leaves mobility
unverified. The designated single-country exception belongs only in the fallback.
Include a role that permits free movement across 100 named countries and
show its location restrictions.

## Proposed check for D10 and D11

Assume all three synthetic openings satisfy the other requirements. Use a
40-hour baseline and verify that the shortlist contains all three. The amounts
are examples, not salary thresholds. For this example only, use four weeks per
month. Divide monthly pay by four times the weekly hours remaining.

| Role | Hours remaining per week | Automation rate | Monthly pay (USD) | Effective hourly earnings (USD) |
| --- | ---: | ---: | ---: | ---: |
| Data Quality Engineer | 2 | 95% | 1,500 | 187.50 |
| Senior Data Quality Engineer | 10 | 75% | 6,000 | 150.00 |
| AI Security Engineer | 20 | 50% | 8,000 | 100.00 |

## Proposed check for D12

Use two otherwise identical openings at 95% automation with eight personal hours
per month. A pays USD 1,500 per month (USD 187.50 per hour). B pays USD 3,000
(USD 375 per hour). Verify that both appear and B ranks above A.

## Proposed check for D17

Use a synthetic opening that requires weekly reports and client calls. The
posting prohibits external processing of client data and gives no call duration.
Verify that the search result covers both duties, respects the restriction,
and flags missing inputs. Keep one-time setup hours separate from recurring
review time. Apply D9 to total working hours when the estimates support it.

## Comparison for D18 through D20

Assume equal pay, a 40-hour manual week and constant savings after setup.
A requires 100 hours of setup and 2 hours per week. B requires 10 hours of
setup and 6 hours per week. Against manual work, A recovers setup time in
100 / 38 weeks and B in 10 / 34 weeks. Comparing total personal hours across
the two openings gives equality after (100 - 10) / (6 - 2) = 22.5 weeks.
Verify that B takes fewer hours after 13 weeks (88 versus 126) and A takes
fewer hours after 26 weeks (152 versus 166). For this example, 26 weeks approximates
six months. With equal pay and other conditions, A saves 14 hours and ranks first.

## Proposed check for D21 and D22

Assume monthly pay of USD 3,000, monthly automation expenses of USD 300 and
a one-time setup fee of USD 600, all expenses paid by the candidate. Verify
that six months of pay (USD 18,000) less USD 1,800 in recurring expenses and
USD 600 in setup costs leaves USD 15,600. With 120 personal hours including
setup, effective hourly earnings after these costs equal USD 130.
Repeat with reimbursement unspecified. Expect the same amounts and ranking,
with candidate payment identified as an assumption.

## Proposed check for D23 and D24

Assume USD 18,000 in pay over six months and unknown tool permissions and
reimbursement. Include setup and recurring work in both time and cost totals.
With external tools, USD 2,400 in costs and 120 hours yield USD 130 per hour.
With local tools, USD 900 in costs and 190 hours yield USD 90 per hour.
Verify that both estimates appear with a USD 40 hourly difference and that
neither plan is presented as approved.
Verify that the hourly earnings value used for ranking is (130 + 90) / 2 = USD 110.

## Hiring feasibility checks for D35

For each international opening, record the supporting facts, any missing
information and the next step. Use the following synthetic cases to check
the status independently of the candidate's qualifications.

| Status | Example with expected outcome |
| --- | --- |
| Available | A supported contract and payment method are confirmed for the candidate's circumstances and no additional setup is required. |
| Additional steps required | A feasible contract requires a new business registration. Identify the step and any known setup and recurring costs. |
| Unavailable | A confirmed restriction rules out every accepted arrangement for the candidate. Identify the restriction. |
| Insufficient information | The employer lists remote work but gives no indication whether it can contract with or pay the candidate in the intended location. Identify the missing evidence. |
