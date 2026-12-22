# Product Kata

Use the steps that inform the current decision. For deep analysis, cover all
five, marking future work as planned. Revisit earlier steps when evidence
changes. A plan for a measurement is distinct from an observed result.

## 1. Set direction and establish a baseline

- Identify the affected group, frequency of the problem and cost per occurrence.
  Estimate the burden for that group using observed time, money or lost
  opportunities. State assumptions and uncertainty. Avoid extrapolating to
  everyone. If data is missing, describe how to collect a baseline.
- Choose a lens when useful. AARRR covers acquisition, activation (first
  value), retention, referral and revenue. HEART covers happiness, engagement,
  adoption, retention and task success. Choose only the relevant dimensions.
- Define a leading measure for the option and a lagging outcome for the
  initiative. Pair the target with a guardrail that would reveal harmful
  optimization. For each measure identify the event, population, unit or
  denominator, observation window, data source, baseline and decision threshold.
  Mark missing values unknown. Label proposed thresholds until agreed.
- State the option in one sentence. For a defined group facing a specific
  problem, describe the current situation and the leading measure expected
  to move without breaching the guardrail.

Example for vacancy screening. Compare median minutes to review a comparable
batch of openings. Track later invitations to suitable interviews over an
agreed window. Audit the share of genuinely suitable openings missed, using
an independently reviewed sample that includes rejected openings. Reviewing
only selected openings hides false negatives.

## 2. Establish the problem

Observe a recent attempt from trigger to outcome. Trace each step with people
who use, design and build the workflow. Use quantitative evidence to locate
friction and open questions to explore why it happens. Ask what prompted the
request, why the current workaround fails and why that matters. Stop once
the underlying need is clear.

Write a solution-free job story using “When [context], I want [goal], so I
can [benefit].” Check the suspected cause with a manual walkthrough or a small
sample of real behavior. Identify competing explanations. A request to rank
vacancies might reflect duplicate listings, unclear criteria or too many
irrelevant results. Each calls for a different test.

## 3. Test the riskiest assumption cheaply

Specify what observation would change the decision before building anything.

| Uncertainty | Smallest useful test |
| --- | --- |
| A well-understood change | Check the behavior directly and measure its effect. |
| Demand for an idea | Show a sketch or prototype. Seek a voluntary commitment of time or effort, such as trying it on the next search. |
| How people complete a task | Run a concierge test. Perform the work manually with the user's knowledge and observe corrections. |
| Behavior in a realistic workflow | Use a short Wizard of Oz simulation with manual steps, informed participation and clear data boundaries. |
| Relative performance of two credible options | Consider an A/B test only with a clear direction, adequate traffic and a defensible comparison. For one person, try comparable tasks and describe the limitations. |

For a capability outside the core product, compare building, partnering and
buying. Try the workflow with users before committing to a vendor. Include
internal users where relevant.

Specify the sample, comparison, end date, success and stop criteria, owner,
and what participants will be told when the test ends. If a date or threshold
is unknown, identify who will resolve it before launch. Discard experimental
code unless its production use has been separately justified and agreed.

## 4. Scope the first release

Write a short North Star summary of the problem, vision, intended outcomes
and conditions for success. Map the steps from user intent through completion.
Pick the smallest complete journey that delivers credible value. Weigh the
cost of delay against effort, user harm and lost alternatives. Spell out what
is excluded and which quality, privacy and accuracy checks must pass.

Before release, agree on the decision thresholds and rollback path. Test that
events or manual logs can capture the baseline, exposure, adoption, outcome
and guardrail from day one. Use a sample observation to check the calculation.
Leave readiness open when a required measure cannot be observed.

## 5. Review the outcome

Plan a review 2–4 weeks after release, with an owner and time for iteration.
Use a later follow-up for slower outcomes. If the release date is unknown,
keep the review relative to it. A review plan is not a scheduled reminder.

Measure adoption among eligible users, then outcomes among those who tried
the feature. Compare with the baseline and guardrail, report sample sizes,
and check for selection effects or changes in the market. Separate missing
data from a negative result. Do not infer causation from a small comparison.

Apply agreed decision rules as written. If a guardrail fails, report the
breach even when the target improves. Give the observed value, limit and
implication for the current version. Revisit a limit only if the user
requests a change or new evidence calls its applicability into question.
Keep that assessment separate from permission to roll back a release.

Recommend keeping, changing, testing again, rolling back or retiring the feature.
Record the evidence, user decision and next check. Keep delivery status separate
from whether the original problem improved.
