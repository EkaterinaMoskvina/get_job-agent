# Case glossaries and architecture decisions

The repository root holds the [glossary map](../../GLOSSARY-MAP.md).
Each case owns its terms in `cases/<case>/GLOSSARY.md`, where `<case>`
is the case directory name. Keep definitions in the case glossaries.

## Before exploring the codebase

1. Match the task to the case descriptions in the map. Read each relevant
   glossary. For work across cases, also read their relationships.
2. If a case has no entry yet, check its directory for an existing glossary.
   Continue if none exists. If the task could refer to different cases and
   the distinction affects the work, ask the user which case applies.
3. Read relevant architecture decision records (ADRs) in `docs/adr/` and
   `cases/<case>/docs/adr/` when present. If a proposal conflicts with an
   ADR, cite its number, identify the conflict, and explain why the decision
   merits reconsideration.

## Use and define terms

- Use the relevant case's vocabulary in issues, proposals, and test names.
  When the same word has different meanings across cases, name the case
  alongside the term.
- Check existing definitions before adding a term. When the first term for
  a case is agreed, use `domain-modeling` to create its glossary following
  the [glossary format](../../.agents/skills/domain-modeling/GLOSSARY-FORMAT.md).
  Add subsequent terms to that file.

## Maintain the map

- When creating a glossary, add one entry under `Contexts` in the same change.
  Link the case name to `./cases/<case>/GLOSSARY.md` and describe its scope.
- Under `Relationships`, record confirmed interactions between cases.
  Identify both cases and describe the shared concept or direction of exchange.
- When moving, renaming, or removing a case or glossary, update its entry
  and affected relationships in the same change.
- Verify that each case glossary is linked exactly once under `Contexts`
  and every glossary link resolves to an existing file.
