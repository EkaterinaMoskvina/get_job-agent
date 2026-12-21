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

## Check terms

Use the case's vocabulary in issues, proposals, and tests. Run this check
before adding, renaming, or redefining a term. Also run it whenever you
notice ambiguity while reading or using an existing term.

1. Identify the case and what the term denotes there. Look for examples in
   the conversation, specifications, tests, or code. For each example,
   distinguish the concept from the action, actor, or stage of work.
2. Read the entries in the case glossary and the related glossaries linked
   from the map. Compare names, aliases, definitions, and actual usage.
   Look for different names for the same concept, the same name for different
   concepts, and definitions that overlap only in some situations.
3. Check whether the same definition fits each use without changing what
   qualifies as an instance of the concept. Different examples alone do
   not imply different meanings. For example, an agent can find a vacancy
   and a candidate can save it. Both uses can refer to the same job opening.
   Reuse the term when its meaning holds across those uses.
4. If two meanings seem possible, hold the situation fixed. Would the same
   item qualify under one definition but fail the other? Identify the
   criterion that changes the answer. Preserve agreed differences between
   cases by naming the relevant case.
5. If the meaning is still unclear or usage conflicts with a definition,
   tell the user immediately in Russian. Identify the terms and their source
   cases, show the competing meanings with one example, and ask one focused
   question. Wait for the answer before changing the affected entries or
   relying on a disputed meaning.

For a distinct concept, use `domain-modeling` to record the agreed meaning
in the case glossary using the [glossary format](../../.agents/skills/domain-modeling/GLOSSARY-FORMAT.md).
Create the glossary with the first agreed term. Verify that the definition
makes clear which examples it covers and how it differs from nearby terms.

## Maintain the map

- When creating a glossary, add one entry under `Contexts` in the same change.
  Link the case name to `./cases/<case>/GLOSSARY.md` and describe its scope.
- Under `Relationships`, record confirmed interactions between cases.
  Identify both cases and describe the shared concept or direction of exchange.
- When moving, renaming, or removing a case or glossary, update its entry
  and affected relationships in the same change.
- Verify that each case glossary is linked exactly once under `Contexts`
  and every glossary link resolves to an existing file.
