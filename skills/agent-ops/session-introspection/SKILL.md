---
name: session-introspection
description: Review the completed session for verified skill usage, observed instruction problems, and focused evidence-based changes.
disable-model-invocation: true
license: MIT
metadata:
  author: Airton Ponce @tonanywhere
---

# Session Introspection

Review the current session after the user manually invokes this skill. Produce a
concise report. Propose changes, but do not edit skills, prompts, or other files.

## Review

Use the current session transcript and available tool evidence as the source of
truth.

1. Reconstruct the relevant session outcome and decisions.
2. List every skill that was actually used. Include only skills supported by
   direct session evidence, such as an explicit invocation or loaded skill
   instructions. List this section before all findings.
3. Inspect the used skills and prompts against what happened in the session.
4. Report only gaps, inconsistencies, conflicts, or missed instructions that
   the session evidence supports. Do not propose general improvements.
5. For each supported issue, create one ranked recommendation with one action:
   - **Patch** an existing skill or prompt when its guidance caused or allowed
     the issue.
   - **New skill** when the session shows a reusable rule or technique that no
     existing skill covers, such as a correction the user made that would recur
     in other sessions or projects.

Do not infer that a skill was used from the task topic or from behavior alone.
Do not classify missing skills or inferred skills as used skills. If the session
does not provide enough evidence to verify a skill, say so briefly instead of
guessing.

## Output

Render the report as Markdown, not inside a code block. Use this shape:

````markdown
<N> skills used · <M> recommendations

### Skills used

- **<skill-name>**: <one short evidence note>

### Ranked recommendations

#### P1 · <Patch | New skill> · `<target file | proposed skill name>`

**Impact:** High · **Confidence:** High

- **Issue:** <observed problem>
- **Evidence:** <brief session evidence>
- **Why:** <high-level reason the guidance should change>

**Change** (Patch):

```diff
- <current line>
+ <replacement line>
```

**Draft** (New skill):

```markdown
<frontmatter name and "Use when..." description, then the core rule>
```

---
````

Separate cards with `---`. Rank recommendations by expected impact first, then
by confidence. Use lower priority labels when appropriate. Keep the
explanation high level. In a Patch diff, include only the changed lines plus
at most one unchanged line of context before and after.

If no issue has sufficient session evidence, write:

**No evidence-based changes recommended.**

Do not apply any recommendation automatically.

**REQUIRED SUB-SKILL:** When the user approves a recommendation, patch or new
skill, apply it with `writing-skills`.
