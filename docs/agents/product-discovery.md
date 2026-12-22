# Product decisions in get_job-agent

## Start with the case

1. Follow [project instructions](../../AGENTS.md) on confirmation, language,
   and writing for agents. Discussion and read-only analysis can proceed directly.
   Confirm the actual scope of changes before writing. A design discussion
   grants no permission to contact employers, publish data, or schedule work.
2. Use the [domain rules](domain.md) and [glossary map](../../GLOSSARY-MAP.md)
   to locate relevant cases. Read each existing `cases/<case>/PRODUCT.md`,
   including past decisions, failed tests and unresolved assumptions. If no
   record exists, use available evidence and discuss the problem first.
3. Apply [product-discovery](../../.agents/skills/product-discovery/SKILL.md).
   For a cross-case decision, identify the affected cases, the end-to-end user
   outcome, and any trade-off between steps. Link related records instead of
   copying their history. If ownership is unclear, resolve it before filing.

## Keep the evidence useful

For a personal job search, value can mean time saved, fewer missed opportunities,
or better-fit interviews. Determine the user's priority. A business metric such
as revenue is relevant only when the project actually has that objective.
A single user's repeated tasks can support a manual comparison. Report counts
and limitations. Distinguish an early signal from an effect on interview rates.

Keep real resumes, contacts, private correspondence and raw observations out of
this public repository and GitHub Issues. Use local `private/` for sensitive
working material when needed. Record anonymized findings or synthetic examples.
Treat unsupported resume claims and unintended submissions as harms. Test risky
actions with drafts or simulations before considering a live trial.

## Record the decision

- When authorized to record the first substantive finding or decision, use the
  [case template](product-template.md) to create `cases/<case>/PRODUCT.md`.
  For a light decision, keep the current problem, check and dated decision.
  Include other sections as evidence becomes available. Avoid empty case folders.
- Give hypotheses and experiments stable IDs within the case. Refresh the
  current summary, then append dated changes with their evidence and rationale.
  Keep rejected alternatives, failed experiments and prior decisions. When a
  conclusion changes, reference the entry it supersedes and explain why.
- Record a proposal as proposed until the user decides. If only discussion was
  requested, present the proposed entry in chat and leave files untouched.
- Check that another agent can trace the current decision to evidence, identify
  the remaining risk, and find the next check. Verify relative links and remove
  any private details before sharing.

## Hand off only the agreed work

| Trigger | Next step |
| --- | --- |
| An assumption needs investigation | Use `research` for external facts or `prototype` for a disposable test when appropriate. Keep untested claims explicit. |
| Terms or architecture change | Follow [domain rules](domain.md). Keep definitions in the case glossary and technical decisions in ADRs. |
| The user requests a specification or tickets | Give `to-spec` or `to-tickets` the agreed outcome, scope, exclusions, success check and guardrail. Follow the [issue workflow](issue-tracker.md). Keep an experiment distinct from a commitment to implement. |
| Implementation is already agreed | Use the approved scope and tests. Reopen discovery only when new evidence or a change in behavior affects the decision. |
| Results are available | Compare actual outcomes and harms against the original criteria. Append the review and the next decision to the case record when authorized. |

Respect each skill's invocation settings. A handoff does not itself publish an
issue, start a live experiment, or create a reminder.
