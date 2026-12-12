# stale: correct or retire pages the code no longer supports

**Inputs:** workspace, project, and the repository checkout the pages describe.

## Steps

1. Find candidates: `python3 scripts/find_stale_refs.py --project P --repo DIR` (repo paths that no longer exist, dated wording), `ai-memory lint --dry-run --no-llm` (`code_stale`, `feedback_flagged`), and any page the user names.
2. Verify every claim of each candidate against the code: paths, function names, signatures, constants, error text, defaults, ordering. A renamed file rarely keeps the same functions, so a path swap without reading the code is not a fix. Above about 10 pages, fan out to read-only subagents; each returns, per page, a verdict and the full replacement body of every section to change.
3. Classify each page:
   - **current**: nothing to do.
   - **fix**: rewrite only the stale claims. Keep history lines as they are: evidence quotes, "the former `src/tasks.ts`", "was then", what a past session changed.
   - **obsolete**: what it describes no longer exists. Run `check_links.py inbound`, name the doc or page that now covers it, recommend delete.
   - **history page** (`decisions/`, pinned): keep its text. If it no longer holds, recommend marking it superseded.
4. End the decide turn with the round table (shared columns, plus what changes).
5. Apply confirmed rows. Section changes: `memory_patch_page` `replace_section` with the section's `sha256` from `memory_read_page`. A false H1 or a change before the first `##`: `memory_write_page` re-passing all metadata. Obsolete: repoint inbound links, then delete.
6. Verify: re-run `find_stale_refs.py`; every remaining hit must be a history line you can name. Re-run lint and `check_links.py dangling`.

**Output:** the table, then changed, deleted and kept pages with the checks you ran and their results.

## Rationalizations

| Excuse | Reality |
|---|---|
| "It's just a path rename, no need to read the code" | Functions, defaults and behavior move with files. Verify each claim. |
| "Update the decision's paths too" | Decisions record the past; their paths stay. |
| "I'll say I rewrote it or flagged it" | Report what you did and observed, nothing conditional. |
| "The user can run lint to confirm" | You run it and report the result. |
