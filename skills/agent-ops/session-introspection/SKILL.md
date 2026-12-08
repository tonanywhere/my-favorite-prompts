---
name: session-introspection
description: Review the completed session for evidence-based feedback on the skills, memories, and prompts that guided it.
disable-model-invocation: true
license: MIT
metadata:
  author: Airton Ponce @tonanywhere
---

# Session Introspection

Review the current session after the user manually invokes this skill. Produce a
concise feedback report. Propose changes, but do not edit skills, memories,
prompts, or other files.

## Review

Use the current session transcript and available tool evidence as the source of
truth.

1. Reconstruct the relevant session outcome and decisions.
2. Review every source below that guided the session. Each source is optional:
   skip one only when the session holds no evidence of it, and review the
   remaining sources in full.
3. Compare the sources against what happened and against each other. A
   conflict between two sources is a finding.
4. Report only gaps, conflicts, wrong information, or missed instructions that
   the session evidence supports. Do not propose general improvements.

Do not infer that a skill or memory was used from the task topic or from
behavior alone. If the session does not provide enough evidence to verify one,
say so briefly instead of guessing.

## Sources

### Skills

- **Used:** explicitly invoked, or its instructions were loaded into context.
- **Check:** guidance that caused or allowed an issue, or instructions the
  agent missed.
- **Actions:** **Patch** the skill file. **New skill** when the session shows a
  reusable rule or technique that no existing skill covers, such as a user
  correction that would recur in other sessions or projects.

### Memories

- **Used:** pages injected into context, returned by a memory query, or read.
- **Changed:** pages written, patched, or deleted during the session.
- **Check:** pages that contradict a skill, a prompt, another memory, or the
  user's corrections; changes that recorded wrong or conflicting information.
- **Action:** **Patch memory**, naming the page path.

### Prompts

- **Used:** the invoking prompt, prompt fragments, and context files such as
  `AGENTS.md`.
- **Check:** wording that misguided the agent, or that conflicts with a skill
  or memory.
- **Action:** **Patch** the prompt file.

## Output

Render the report as Markdown, not inside a code block. Omit the inventory line
of a source with nothing used. Use this shape:

````markdown
<N> skills · <K> memories · <P> prompts · <M> recommendations

### Inventory

- **Skills:** **<skill-name>** (<one short evidence note>), ...
- **Memories:** **<page path>** (read | changed: <short evidence note>), ...
- **Prompts:** **<prompt or file>** (<one short evidence note>), ...

### Ranked recommendations

#### P1 · [Skill | Memory | Prompt] <Patch | Patch memory | New skill> · `<target>`

**Impact:** High · **Confidence:** High

- **Issue:** <observed problem>
- **Evidence:** <brief session evidence>
- **Why:** <high-level reason the guidance should change>

**Change:**

```diff
- <current line>
+ <replacement line>
```

---
````

For a New skill, replace the diff with a ` ```markdown ` block holding the
frontmatter name, a "Use when..." description, and the core rule.

Separate cards with `---`. Rank all recommendations in one list by expected
impact first, then by confidence. Use lower priority labels when appropriate.
Keep the explanation high level. In a diff, include only the changed lines plus
at most one unchanged line of context before and after.

If no issue has sufficient session evidence, write:

**No evidence-based changes recommended.**

Do not apply any recommendation automatically.

**REQUIRED SUB-SKILL:** When the user approves a recommendation, apply a skill
or prompt change with `writing-skills`, and a memory patch with
`ai-memory-durable-pages`.
