# GitHub Issues workflow

Use the GitHub CLI (`gh`) to manage tasks and specifications as issues in
`EkaterinaMoskvina/get_job-agent`. Run commands from the repository root.

## Before publishing

1. Before the first write in a session, run `gh repo view --json nameWithOwner --jq .nameWithOwner`.
   If the result differs from `EkaterinaMoskvina/get_job-agent`, confirm the target with the user.
2. This repository is public. Keep resumes, contact details, and API keys out
   of issue titles, bodies, comments, and attachments. Use synthetic examples.

## Read and update issues

Replace angle-bracket placeholders with actual values. Use issue numbers for
`<n>`, `<parent>`, `<child>`, and `<blocker>`.

| Action | Command |
| --- | --- |
| List open issues | `gh issue list --state open` |
| Filter by label | `gh issue list --state open --label "<label>"` |
| Read an issue and its discussion | `gh issue view <n> --json number,title,body,labels,comments` |
| Create an issue or specification | `gh issue create --title "<title>" --body "<body>"` |
| Create a sub-issue | `gh issue create --parent <parent> --title "<title>" --body "<body>"` |
| Attach an existing sub-issue | `gh issue edit <parent> --add-sub-issue <child>` |
| Record a dependency | `gh issue edit <child> --add-blocked-by <blocker>` |
| Add a label | `gh issue edit <n> --add-label "<label>"` |
| Remove a label | `gh issue edit <n> --remove-label "<label>"` |

For long bodies, replace `--body "<body>"` with `--body-file "<path>"`.
Use the [triage label mapping](triage-labels.md) when classifying issues.

## Check dependencies and close work

Before starting an issue, count its open blockers. Start only when the result is `0`.

```sh
gh api "repos/{owner}/{repo}/issues/<n>" --jq .issue_dependencies_summary.blocked_by
```

When the work is complete, explain the outcome with
`gh issue comment <n> --body "<outcome>"`, then run `gh issue close <n>`.
Verify the result with `gh issue view <n> --json state --jq .state`. Expect `CLOSED`.

## Pull requests

**PRs as a request surface: no.**

Keep external pull requests out of the issue triage queue.

## Wayfinder

1. Use one issue labeled `wayfinder:map` for notes, decisions, and open questions.
2. Link each ticket as a sub-issue and classify it with `wayfinder:research`,
   `wayfinder:prototype`, `wayfinder:grilling`, or `wayfinder:task`.
3. In map order, pick the first open ticket with no assignee and zero open blockers.
4. Claim it with `gh issue edit <n> --add-assignee @me`.
5. After closing the ticket, add a short outcome and a link to the ticket
   under `## Decisions so far` in the map issue.
