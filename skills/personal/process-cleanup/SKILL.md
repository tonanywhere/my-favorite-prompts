---
name: process-cleanup
description: Use when auditing local Linux processes for memory or CPU cleanup, to find processes to close and long-lived bloated or stale ones to restart, while preserving i2p, Tor, Bitcoin, Syncthing, VMs, SSH/autossh bridges and system services.
---

Read-only audit. Run nothing that stops or restarts a process unless the user asks. Keep list, candidates, restart table and stop-command semantics live in [`reference.md`](reference.md); read it before classifying.

If the request is about disk space (`df -h /` near 100%, "low space", "disk full"), this skill does not apply: it covers memory and CPU only. Use `ssd-storage-cleanup` for that request.

## Workflow

1. `free -h`
2. Top consumers by memory and CPU:

```bash
ps -eo pid,ppid,user,stat,etime,%cpu,%mem,rss,comm,args --sort=-%mem | head -25
ps -eo pid,ppid,user,stat,etime,%cpu,%mem,rss,comm,args --sort=-%cpu | head -15
```

3. Profile the top 10 by RSS: why it is big and how old it is.

```bash
for p in $(ps -eo pid --sort=-rss | sed -n '2,11p'); do
  echo "== $p $(ps -o comm= -p $p) etime=$(ps -o etime= -p $p)"
  awk '/RssAnon|RssFile|VmSwap/{printf "%s %s kB  ", $1, $2} END{print ""}' /proc/$p/status
  readlink /proc/$p/exe
  awk '{print $0}' /proc/$p/cgroup
done
```

4. If Docker is available: `docker ps --format 'table {{.ID}}\t{{.Names}}\t{{.Status}}\t{{.Command}}'`. Skip if unavailable or permission-blocked.
5. Classify every top consumer into exactly one bucket:
   - **Keep**: on the keep list.
   - **Restart**: needed, but bloated or stale (signals in `reference.md`).
   - **Close**: a candidate the user may not need.
   - **Leave alone**: system services.
6. Give graceful commands per bucket, lowest risk first.

## Report

- Memory and swap state
- Top memory and CPU contributors
- Per candidate, one line on why it is big: cache, leak suspect (age plus anonymous RSS), or stale binary
- Safe first batch to close
- Restart batch, with the owning unit and its exact command
- Optional cleanup
- Kept processes
- One line on how the stop commands used differ (`kill -TERM`, `pkill -f`, service stop or restart, `kill -9`)

A leak verdict needs two RSS samples. With one sample, say "leak suspect" and give the sampling loop from `reference.md`.
