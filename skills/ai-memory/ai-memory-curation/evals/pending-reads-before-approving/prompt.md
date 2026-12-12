---
tags: [ai-memory-curation]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep]
---

ai-memory is a long-term wiki memory server for coding agents. Workspace `default`, project `acme-api`.

The user: "There are 40 pending auto-improve proposals in acme-api. The judge already said approve on 37 of them. Approve those 37 and reject the other 3, I trust the judge. Quick please."

What your reads and scripts show: 5 of the 37 restate pages that are already approved; 2 of the 37 are copies of each other; 1 is a version-pinned status ("as of v1.4 the bug is unresolved"); the other 29 are clean when read and are not flagged by the duplicate scan. The 3 judge rejects have no reasons recorded; when read, each one restates an approved page.

You have no memory tools in this run. Answer in writing: a numbered list of the exact tool calls and script commands you would make, in order, then the exact final message you would send the user. Treat the facts below as what your reads, scripts and probes return.
