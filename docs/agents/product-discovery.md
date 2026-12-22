# Product decisions in get_job-agent

## Find prior evidence

Use the [case map](../../GLOSSARY-MAP.md) and [domain rules](domain.md).
Read existing `cases/<case>/PRODUCT.md` files for affected cases. Identify the
last agreed decision, failed tests and unresolved assumptions. With no record,
start from the user's account. For cross-case changes, check whether a gain
in one step hurts the next, such as faster screening hiding suitable openings.

For a personal search, use the user's priorities, such as time saved or
suitable interviews. Use revenue only for an actual commercial goal.

## Protect the candidate

Use synthetic examples or anonymized findings in this public repository and
GitHub Issues. Keep real resumes, contacts, messages and raw observations
in local `private/`. Treat invented experience and unintended applications
as harms. Test with drafts or simulations first.

Apply [project confirmation rules](../../AGENTS.md#confirm-tasks-that-change-the-project).
Discussion alone authorizes no writes, employer contact, live tests or
scheduling. Confirm separate actions within their actual scope.

## Record an authorized finding or decision

1. Identify the owning case. Resolve uncertain ownership before filing.
   For its first substantive entry, adapt the [template](product-template.md)
   to `cases/<case>/PRODUCT.md`. Link related cases rather than copying history.
2. Update the summary and append dated evidence, decisions and reviews.
   Keep stable case-local IDs for hypotheses, experiments and decisions.
   Preserve failed tests, rejected options and previous conclusions.
   Link a reversal to the decision it supersedes and explain what changed.
3. Verify that every agreed decision traces to user confirmation, supporting
   evidence or explicit assumptions, remaining risk and a next check.
   Verify links and remove private details before sharing.

## Hand off agreed work

- **Evidence gap.** Use `research` for external facts or `prototype` for a disposable test when appropriate.
- **New terminology or design decision.** Follow the domain rules for glossary entries and architecture records.
- **Requested specification or tickets.** Pass the agreed outcome, scope, exclusions, success check and guardrail to `to-spec` or `to-tickets` when invoked. Identify experiments as experiments. Follow the [issue workflow](issue-tracker.md) before publication.
- **Approved implementation.** Continue with the agreed scope and tests. Reopen discovery only if evidence or proposed behavior changes the decision.
