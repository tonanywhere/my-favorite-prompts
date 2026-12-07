# Process cleanup reference

## Keep running

Never suggest closing these unless the user overrides:

- `i2p`, `i2pd`, `i2pd-daemon`, `tor`, `bitcoin`, `bitcoin-qt`, `bitcoind`, `syncthing`
- system-required services
- active VMs such as `qemu-system-x86_64`
- GUI apps the user says they are using, commonly `brave`, `sublime_text`, `bitcoin-qt`
- bridges and tunnels to the AI server or VM: `autossh`, `ssh -N ai-bridge`, `ssh -N hermes-sandbox-bridge`, `ssh -N hermes-vm-bridge`, local forwards to the AI server
- `ai-memory serve` and the `ai-memory-embedding-title` sidecar: keep, but restart when bloated or stale
- `gnome-keyring-daemon`: keep, but restart when bloated; the restart re-locks the login keyring, so apps prompt for the password again

## Restart candidates (needed, but bloated or stale)

| Signal | Meaning |
|---|---|
| `readlink /proc/<pid>/exe` ends in `(deleted)` | package upgraded under a running process; restart |
| `RssAnon` large, `RssFile` small | heap or leak, not mapped libraries |
| high `etime` and high RSS | leak suspect; sample RSS twice, 10 min apart: plateau = cache, steady climb = leak |
| `VmSwap` large | memory pressure already hitting disk |

Find the owner of a process: `awk '{print}' /proc/<pid>/cgroup`. A path ending in `<name>.service` under `user@<uid>.service` is a user unit: `systemctl --user restart <name>.service`. Under `system.slice`: `sudo systemctl restart <name>.service`.

Known restarts:

- `gnome-keyring-daemon`: `systemctl --user restart gnome-keyring-daemon.service gnome-keyring-daemon.socket`
- `ai-memory-embedding-title`: `systemctl --user restart ai-memory-embedding-title.service`
- `ai-memory serve`: `systemctl --user restart ai-memory.service`

Cap a leaker that cannot be fixed with a drop-in (`systemctl --user edit <unit>`): `[Service]` `MemoryHigh=` and `MemoryMax=`. For glibc arena bloat in multithreaded daemons, set `MALLOC_ARENA_MAX=2` in the unit environment.

## Close candidates

Usually safe, depending on whether the user uses them:

- `tailscaled`: `sudo tailscale down`, then `sudo systemctl stop tailscaled`
- OpenShell containers or `openshell-gateway`: `docker stop <container>` first, then `kill -TERM <gateway-pid>` only if the gateway remains
- `virt-manager`: GUI manager only; `kill -TERM <pid>` if the VM itself should keep running
- `diodon` (clipboard history): `pkill -TERM diodon`
- `tracker-miner-fs-3` (GNOME file indexing): `pkill -TERM -f tracker-miner-fs-3`
- `evolution-calendar-factory`, `evolution-source-registry`, `evolution-addressbook-factory`, `evolution-alarm-notify`: targeted `pkill -TERM -f <name>` if unused
- `goa-daemon` (GNOME Online Accounts): `pkill -TERM goa-daemon` if unused
- `nautilus`: `kill -TERM <pid>` if no file browser is needed
- `mousepad` and other small editors: `kill -TERM <pid>` when the user is done

## Be cautious with

- `gjs`: inspect the command line. Desktop icons (`ding@rastersoft.com`) are optional; GNOME notification and screensaver helpers stay.
- `plugin_host-*`: Sublime Text plugin hosts. Kill alone only if a plugin is stuck; otherwise close Sublime to reclaim the memory.
- `dockerd`, `containerd`: stop only if no required containers run and Docker is not needed.
- SSH/autossh bridges: keep if used for AI server or VM access.

## Stop commands

| Command | Effect |
|---|---|
| `docker stop`, `systemctl stop`, app-native shutdown | owner shuts the process down and runs its cleanup; preferred |
| `kill -TERM <pid>` | asks one PID to exit and lets it flush state |
| `pkill -TERM -f <pattern>` | same, for every process whose command line matches; check matches with `pgrep -af <pattern>` first |
| `systemctl restart` | stop plus start under the supervisor; the only right tool for a process systemd will respawn |
| `kill -9 <pid>` | cannot be caught, no cleanup, may corrupt state; last resort, label it as such |

## Leak sampling

```bash
while sleep 600; do ps -o rss= -p <pid>; done
```
