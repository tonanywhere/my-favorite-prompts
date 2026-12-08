---
name: grounded-planning
description: Use when the owner asks for an implementation plan, to plan a task or refactor before coding, or to take an architect position and hold the high-level decisions for a change; not for splitting an existing plan into task files.
disable-model-invocation: true
license: MIT
metadata:
  author: Airton Ponce @tonanywhere
---

# Grounded planning

A plan holds the decisions an implementer cannot make alone, and every fact
those decisions rest on, checked. It is read later by an agent that never saw
this chat.

## Process

1. Read the project's rules and glossary. Use the glossary's terms. Decisions
   the owner already approved (in the chat, the design doc, or the input),
   including names and signatures they were shown, are fixed: copy them as
   written. To change one, keep the approved version in the plan and list the
   change in the rundown as an owner decision with your recommendation.
2. Map the code the change touches. Dispatch read-only scouts for unknown
   areas; keep the decisions yourself.
3. List every assumption the plan rests on: API names, signatures and
   features, crate versions and licenses, platform behavior, what a test or
   fixture actually exercises, where something is called from.
4. Check each assumption before you write the plan: compile a throwaway
   probe in `/tmp`, read the dependency's source, read the test. Dispatch
   small parallel subagents for independent checks. A refuted assumption
   changes a decision now, not during implementation. When a check cannot
   run, mark the plan `Status: draft` and list the check as blocking in the
   rundown; the implementer never runs it. When a decision changes after its
   check ran, update the probe to the new decision and run it again; cited
   evidence never shows a shape the plan rejected.
5. Write the plan in the shape below and save it where the project keeps
   agent plans (for example `.agents/plans/<name>.md`). When the work holds
   several independently mergeable tasks, keep one plan and name the tasks in
   Phases. Do not write task files: the owner runs `/task-breakdown` on the
   saved plan.
6. Send the rundown: the path, the decisions in a few lines, and each
   decision the owner must make, with your recommendation. Owner decisions
   are the significant ones: architecture, functionality, UX, performance,
   metrics, and important risks. Names, paths, branch and commit names,
   formatting and other technical details are your calls: state them in the
   plan, never ask. Then end your turn. The plan is not approval to build:
   create no branch and edit no code until the owner explicitly says to
   execute. Answers to rundown questions update the plan only.

## Plan shape

The plan file has these sections, in this order:

1. **Title and branch.**
2. **Scope**: a table of every item in scope and out of scope, with its
   location and replacement. Copy any inventory from the chat into this
   table; the plan names nothing that exists only in the chat or in an agent
   transcript (row numbers, `agent://` links, "the table above").
3. **Outcome**: observable results, and a classification: *pure refactor*,
   or *behavior change* with each change named and its ADR path.
4. **Decisions**: a numbered table of decision and rationale.
5. **Verified facts**: each checked assumption, its result, and its evidence
   (file:line, URL, or probe path).
6. **Phases**: ordered; parallel units list the files each one owns. When
   the change touches a hot loop, allocation, or dependencies, the first
   phase records a performance baseline with fixture-only harnesses and the
   last phase compares against it. The last phase is the project gate, a
   smoke test, and the handoff report.
7. **Risks**: each risk with its mitigation.
8. **Not in this task.**

## Common mistakes

| Mistake | Fix |
|---|---|
| "Rows 1–5", "see the scout report" | Copy the content into Scope |
| Risk row "unverified; check at implementation" | Check it now; record it in Verified facts |
| "Behavior unchanged" with no check | Name each behavior change, or state *pure refactor* |
| Performance asserted ("costs nothing") | Baseline before, compare after |
| A benchmark that needs a real service in the baseline | Fixture-only harnesses; a real service is a live test |
