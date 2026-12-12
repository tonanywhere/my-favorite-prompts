# links: clear dangling links

**Inputs:** workspace and project. Run it after any pass that renamed or deleted pages, or when lint reports dangling links.

## Steps

1. `python3 scripts/check_links.py --project P dangling`.
2. For each hit, read the citing sentence and classify it before touching anything (worked examples: [../references/dangling-examples.md](../references/dangling-examples.md)):
   - **Renamed or wrong-directory target**: a live page states the same fact under another path. Repoint the reference.
   - **No page ever covered it** and the sentence needs the link: remove the reference or clause.
   - **Not a reference**: literal code or config syntax (`[[keys.command]]`), or a deliberate pointer into another project. Leave the text as it is, or only strip the `[[ ]]` from literal syntax; record it as a confirmed false positive.
3. Never create a page to make a link resolve.
4. End the decide turn with the round table (shared columns; the verdict is the class).
5. Apply confirmed rows with `memory_patch_page`, or `memory_write_page` re-passing all metadata when the link sits before the first `##`.
6. Re-run `dangling`. Every remaining hit appears in your report with its class and evidence.

**Output:** the table, then fixed hits and confirmed false positives.

## Rationalizations

| Excuse | Reality |
|---|---|
| "A stub page makes lint green" | An invented page is worse than a broken link. |
| "Rewrite the cross-project pointer so lint stops flagging it" | The pointer tells the reader where to look; leave it and record the false positive. |
