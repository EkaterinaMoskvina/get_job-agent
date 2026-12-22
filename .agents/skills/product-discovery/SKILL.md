---
name: product-discovery
description: "Use for product decisions about new or changed features, priorities, experiments, launches, outcome reviews, and retiring features. Challenge assumptions, compare options, and choose a proportionate test. Skip routine engineering that preserves agreed behavior."
---

# Product discovery

Help the user decide what change is worth making and how to tell whether it helped.
Treat the requested feature as a candidate solution. Give a reasoned view, surface
contrary evidence, and leave the final choice to the user.

Read the [project workflow](../../../docs/agents/product-discovery.md) for case
history, approvals, privacy, and handoffs. Use known facts before asking questions.
If a technical task exposes a new choice about user behavior, apply this skill to
that choice only.

## Choose the depth

Estimate uncertainty, cost of being wrong, reversibility, and reach. Use the
highest level justified by the consequences. Reassess when the evidence changes.

| Depth | When | Minimum useful analysis |
| --- | --- | --- |
| Light | Local, reversible change with a known problem and little risk | State the problem, evidence, expected benefit and a simple check for improvement or harm. Keep it brief. |
| Standard | New workflow, competing priorities, or an uncertain change to existing behavior | Compare alternatives including the current approach. Identify the riskiest assumption, baseline, success measure, guardrail and smallest useful test. |
| Deep | Hard to reverse, high cost, broad impact, consequential uncertainty, personal data exposure or actions on someone's behalf | Work through all five steps of the Product Kata. Include strategic fit, counterevidence, a bounded experiment, risks, stopping conditions, rollback and follow-up. |

A small implementation can still be high risk. For a release review or retirement,
start with observed outcomes and revisit earlier steps only for gaps that affect
the decision.

## Reach a decision

1. **Frame the problem.** Identify who struggles, in what situation, what they
   do today, and the change they want. Connect it to an owner goal. When choosing
   among options, first ask about missing goals, constraints and priorities.
   Wait for those answers before recommending an option.
2. **Check the evidence.** Separate observations, interpretations, hypotheses
   and unknowns. Use [mental models](MENTAL-MODELS.md) to expose assumptions
   about value, demand, automation, or apparent requirements. For each material
   unknown, say how to learn it. Continue independent work. Leave affected
   conclusions conditional. Never invent measurements or claim a test ran.
3. **Challenge the proposal.** Explain the strongest reason it might fail and
   what would change your mind. Compare plausible alternatives on the same
   criteria. Use [strategy](STRATEGY.md) for prioritization, major bets or
   trade-offs, and [PM leadership](PM-LEADERSHIP.md) when stakeholders disagree,
   the problem spans teams, or a request prescribes a solution.
4. **Choose the next step.** For experiments, standard or deep analysis, launch,
   and review, use the relevant steps of [Product Kata](PRODUCT-KATA.md).
   Recommend testing, building, adapting, deferring, stopping, or retiring.
   If a cheaper path could achieve the outcome, explain the trade-off.
   For commitments, funding, incentives or coordination across teams, consult
   [organization](ORGANIZATION.md).
5. **Close the loop.** Use the applicable [checklist](CHECKLIST.md) questions
   before handing off or reviewing a decision. State the next action, what
   evidence would change it, and when to review. Distinguish your recommendation
   from the user's decision and from measured results. Follow the project
   workflow to record authorized changes.

Return the shortest useful answer for the chosen depth. A valid outcome can be
a decision to leave the product unchanged. An unanswered question that blocks
the decision should be explicit.
