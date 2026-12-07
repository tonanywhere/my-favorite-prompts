# Dangling-link classification: worked examples

Three classes, decided by reading the citing sentence — never by the scan output alone.
The scan reports "path text or wikilink that resolves to no page"; that is a hypothesis,
not a verdict.

## Class 1 — renamed or wrong-directory target: repoint

The scan hit is a real cross-reference; the target page exists under a different path.

Scan hit:

```
concepts/gguf-model-skills-workflow.md -> [[_rules/load-on-startup-default-false]]
```

Search the project's pages for the fact, not the string. A page exists:
`_rules/router-new-entries-load-on-startup-defaults-false.md`, titled "New router
entries default to load-on-startup=false". Same fact, renamed.

Action: repoint the wikilink to the new path through `memory_write_page`, re-passing
`kind`, `tier`, `tags`, `pinned`, `entities`, `abstract`. Then re-run `dangling`.

Wrong-directory variant: scan hit `concepts/ai-server-memory-diagnostics-runs-as-a-skill.md`;
the live page is `decisions/ai-server-memory-diagnostics-runs-as-a-skill.md`. Same rule —
fix the directory, keep the reference.

## Class 2 — no page ever covered the target: remove

The scan hit is a real cross-reference, but no page states the fact under any path.
The sentence only makes sense with the link ("Pairs with X and Y (the reason ...)").

Action: remove the reference or the whole clause. Do not create a page to make the
link resolve — an orphan page invented to satisfy a scan is worse than the broken link.

## Class 3 — not a reference at all: leave and record as false positive

Two sub-forms, both confirmed in real passes:

**Literal syntax mis-transcribed as a wikilink.** The citing sentence is about shell
configuration, and the "target" is a config key that was inside backticks in the
source material:

```
decisions/launch-wrapping-must-stay-transparent.md:
  manually `source`-ing the plugin via a [[keys.command]] keybinding
```

`keys.command` is zsh syntax, not a page. Action: strip the `[[ ]]` so the text reads
as literal code (or leave the sentence untouched if already backticked), record the hit
as a confirmed false positive. Never create a `keys.command` page.

**Deliberate cross-project pointer.** The citing page names the target project:

```
concepts/pi-agent-omlx-provider-config.md:
  `concepts/ai-bridge-ssh-tunnel-topology.md` in the dotfiles project memory covers ...
```

The page exists — in another project. `check_links.py` resolves within one project, so
this reads as dangling. Action: leave the text as-is (it correctly tells the reader
where to look), record it as a confirmed false positive.

## Reporting rule

After the pass, re-run `dangling`. Every remaining hit must appear in your report with
its class and the evidence that classified it. A hit you cannot classify is not done —
read the citing page in full before deciding.