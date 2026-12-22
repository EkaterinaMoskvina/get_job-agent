# Project instructions

This repository is for building an agent that finds relevant job openings
and tailors a candidate's resume to each opening using their actual experience.

## Language and audience

- Communicate with the user in Russian and use the informal singular form of address.
  This includes questions, progress updates, explanations, and final answers.
  Switch languages only when the user explicitly asks.
- Write project documentation in English, including this file, the README,
  specifications, issue descriptions, case glossaries, and architecture decision records.
  When discussing an English document with the user, summarize it in Russian.

## Confirm tasks that change the project

For every task that changes project files, Git history, or GitHub project
state, confirm your understanding before making any change. You may first
inspect the project in read-only mode. Answer questions and perform read-only
reviews directly.

Summarize these four points in Russian, even for a simple or unambiguous task.

1. **Task** — restate the request in your own words.
2. **Expected result** — describe what the user will be able to verify.
3. **Scope** — state what you will change and what you will leave untouched.
4. **Plan** — list the main steps in order, including how you will verify the result.

Ask whether you understood correctly and wait for explicit confirmation.
Silence is not confirmation. If the user corrects the summary, revise it and
wait for confirmation of the updated version. Proceed within the confirmed
scope. If the task expands, confirm the revised scope and plan before proceeding.

## Writing for agents

Write project documentation primarily for coding agents. Give steps in execution
order, use exact paths and commands, and state how to verify the result.

Before creating or editing any document that agents use, read and apply
[writing-for-agents](.agents/skills/writing-for-agents/SKILL.md).
This includes `AGENTS.md`, shared and case-specific documentation, and
project copies of skills under `.agents/skills/`, including their reference files.

For skill changes, also apply [skill mechanics](.agents/skills/writing-for-agents/SKILL-MECHANICS.md).
After editing, verify that each instruction says when it applies and that
relative links resolve from the file containing them.

## Repository layout

- **Shared across cases.** Keep project-wide instructions in `AGENTS.md`,
  reusable skills in [.agents/skills/](.agents/skills/), and shared workflows
  in [docs/agents/](docs/agents/). Record project-wide architecture decisions
  in `docs/adr/`. The root [glossary map](GLOSSARY-MAP.md) indexes case
  glossaries and describes how cases relate.
- **Specific to one case.** Keep the case's implementation, tests, and local
  guidance in `cases/<case>/`. Its `GLOSSARY.md` defines terms for that case.
  Its `docs/adr/` holds decisions that apply only to that case.

## Agent skills

When using a project skill, read its `.agents/skills/<skill>/SKILL.md`.
Use the following guides for repository-specific workflows.

### Product decisions

Apply [product-discovery](.agents/skills/product-discovery/SKILL.md) when
designing or changing features, setting priorities, planning experiments,
deciding what to launch or retire, or reviewing outcomes. Start before
choosing a solution or drafting a specification. Follow the
[product workflow](docs/agents/product-discovery.md) for case history and
handoffs. Routine technical work that preserves agreed behavior can proceed
without discovery.

### Issue tracker

Before reading or publishing issues and specifications, managing dependencies,
or using `wayfinder`, read [the GitHub Issues workflow](docs/agents/issue-tracker.md).

### Triage labels

When classifying an issue or changing its triage label, use
[the label mapping](docs/agents/triage-labels.md).

### Domain docs

Before exploring the codebase or proposing changes, read the
[domain documentation rules](docs/agents/domain.md) and follow the glossary
map to the relevant cases. Use the same rules when moving case folders or
updating the map.

Before adding or revising a glossary entry, or whenever an existing term
is ambiguous, [check its meaning and usage](docs/agents/domain.md#check-terms)
and ask the user about unresolved distinctions before writing.
