---
name: product-discovery
description: "Evaluate feature proposals, changes, priorities, experiments, launches, outcomes and retirement. Skip implementation that preserves agreed behavior."
---

# Product discovery

## Frame the decision

1. Read the [project workflow](../../../docs/agents/product-discovery.md) for
   case history and privacy. Identify the user, current difficulty, desired
   outcome and owner benefit. Treat the requested solution as a hypothesis.
2. Before recommending among options, ask only for missing goals, priorities
   or constraints that could change the choice. Wait for those answers.
   For missing evidence, label the unknown, propose a way to learn it and
   continue independent analysis. Keep conclusions conditional.
3. Identify the strongest reason the proposal might fail. Separate observations
   from assumptions. Never invent measurements or report planned work as done.

## Choose a path

For mixed tasks, analyze only the open product decision. For experiments
use [test design](PRODUCT-KATA.md#3-design-the-smallest-informative-test).
For launch decisions check [release readiness](PRODUCT-KATA.md#4-scope-the-first-release).
For reviews and retirement start with [observed outcomes](PRODUCT-KATA.md#5-review-outcomes).
Revisit earlier stages only for gaps affecting the decision.

Choose the highest applicable depth by uncertainty, reach,
cost of error and reversibility.

- **Deep** — costly, widespread or irreversible effects, consequential
  uncertainty, personal data exposure or actions on someone's behalf.
  Check [strategic fit](STRATEGY.md). For new bets cover all five
  [Product Kata steps](PRODUCT-KATA.md), including stop and rollback conditions.
- **Standard** — new workflow, competing priorities or uncertain benefit.
  Compare the current approach and alternatives on the same criteria.
  Use [Product Kata](PRODUCT-KATA.md) for the baseline, target,
  guardrail and cheapest test of the riskiest assumption.
- **Light** — low-risk, reversible adjustment to a known problem.
  Give the observed problem, expected benefit and one check with a clear
  pass or fail condition. End there for a simple design question.

## Consult only relevant references

- Unclear value, evidence, demand or automation potential → [mental models](MENTAL-MODELS.md).
- Priorities, investment trade-offs or competing bets → [strategy](STRATEGY.md).
- Stakeholder pressure, disagreement or team ownership → [PM leadership](PM-LEADERSHIP.md).
- Roadmaps, commitments, review cadence, incentives or funding → [organization](ORGANIZATION.md).

## Close the decision

Before investment, handoff or review, apply the relevant [checks](CHECKLIST.md).
If a choice is blocked, ask the question that would unblock it. Otherwise,
state your recommendation, its main risk, and when and how to reassess it.
Distinguish your proposal from a user-confirmed decision and a measured result.
Follow the project workflow for any authorized record or handoff.
