# Development plan

## Scope

- Installer fork: [KA8SCP/xlxd-debian-installer](https://github.com/KA8SCP/xlxd-debian-installer), derived from N5AMD.
- Development branch: `development/xlxd-2.7-2.8`. Keep `master` and operational reflectors untouched during development.
- First candidate: MW0MWZ XLXD 2.7.2 at [f1169095](https://github.com/MW0MWZ/xlxd/commit/f1169095d2b6358179ef953b58876b20b23d1d7f), pinned for repeatability. This is a test target, not a recommendation to deploy an older revision publicly. Review subsequent fixes before deciding the release pin.
- Second target: 2.8.x, including its changed service privilege and runtime-file handling. Do not assume that a 2.7.x service or dashboard configuration is valid for 2.8.x.
- Clean Debian 13 x86-64 first; Debian 12 and other architectures require their own validation.
- Install `dashboard1` only. Include configurable Let's Encrypt HTTPS using Debian's Certbot Apache plugin; enable it on XLX153. Optional remote or local AMBE transcoding is a separate test case.
- Include the existing standalone narspt/XLXEcho local peer, enabled by default on Module E for new installs; allow module override or disabling. Preserve existing assignments if a future migration workflow is developed.
- Interactive CallingHome setup must ask whether registration is new, existing/rebuild, or deferred. For existing ID, request the key with hidden input and confirmation, validate pinned-format syntax, preserve existing key by default, and verify ownership/acceptance through directory registration (format alone is not proof). For unattended installs, accept a protected key-file path rather than a command-line secret. Never register a known existing identity with a newly generated key without deliberate operator approval.
- Existing-fleet upgrades and migrations are outside this clean-install test project. Support secure recovery of an operator-provided existing CallingHome key for a rebuilt reflector; never automatically overwrite an existing key, including during any future upgrade path.

## Milestones

| Stage | Work | State |
| --- | --- | --- |
| 1 | Clean OS baseline and preliminary cloud firewall | Baseline verified; firewall connectivity pending |
| 2A | Prepare persistent swap on low-memory VM | Configured, active |
| 2B | Update Debian packages; verify OS health | Verified; no upgrades required |
| 3 | Install reviewed reflector build dependencies | Verified |
| 4 | Fetch and verify pinned XLXD source; record provenance | Verified |
| 5 | Build with memory-appropriate parallelism | Verified |
| 6 | Review and install binary, configuration and required data | Verified |
| 7 | Configure reflector identity, modules and network settings | Verified; runtime binding subsequently observed |
| 8A | Configure version-specific systemd service; validate startup | Initial startup, permission correction, restart and reboot verified |
| 8B.1 | Build and install pinned XLXEcho binary | Verified |
| 8B.2 | Activate local XLXEcho peer on Module E; validate sockets | Verified |
| 8B.3 | Verify D-Star Echo audio playback | Passed by operator report on 2026-12-29 after directory recovery and hotspot refresh |
| 9A.1 | Deploy dashboard1, Apache/PHP and XML access | Local HTTP verified |
| 9A.2 | Configure CallingHome | Local configuration and state verified; registration unverified |
| 9A.3 | Establish periodic CallingHome trigger | Verified initial service and timer state |
| 9A.4 | Independently verify directory registration | Original key restored; directory recheck pending |
| 9B | Obtain Let's Encrypt certificate using Certbot; verify HTTPS and renewal | Local TLS, renewal dry run and local advertised URL update verified; external HTTPS pending; see [HTTPS](HTTPS.md) |
| 9C | Recheck central directory after key restoration and HTTPS advertisement | HTTP 200 with Wrong Hash confirmed on 2026-12-29; later green registry status reported and three public Pi-Star host files updated, consistent with timeout recovery |
| 10 | Validate DNS, firewall, protocol links and two-way audio | Live interlink reload verified; authorized Module F peer connected; Module C peer awaiting acknowledgment; Echo retained on E and D-STAR playback verified by operator; other protocol audio pending |
| 11 | Verify restart/reboot, persistence and log handling | Controlled restart and reboot passed; configuration and key unchanged, swap, permissions, services/timers, local HTTPS and E/F links verified; longer-term logging review pending |
| 12A | Read-only preflight and configuration review | Implemented; eight local unit tests pass; clean-VM validation pending |
| 12B–E | Convert confirmed manual steps into guarded installation stages; test failure handling and reruns on a fresh VM | Pending; see [preflight](PREFLIGHT.md) |
| 13 | Review documentation, licensing, compatibility and release readiness | Pending |

## Workflow

Preserve evidence at each stage and stop when a check fails. Record exact command results, package versions and source commits. Back up existing files before writes; reject non-clean installations rather than silently overwriting them. Use a separate throwaway VM or snapshot for testing installer reruns, rollbacks and the 2.8.x path.

Never publish passwords, API keys, cloud identifiers, machine identifiers, private IPs, SSH material or unredacted production logs. Record only non-sensitive test observations.

Before release, review later upstream security and stability fixes, reconcile version-specific upstream requirements, obtain licensing clarity, and pass the acceptance checklist. Do not tag a release or merge to master until the maintainer approves.

Installer configuration review (2026-12-28): collect public dashboard support email separately from Certbot contact; validate dashboard metadata and optional module labels. Preserve the complete pinned INI template, standard port defaults, restart/live reload semantics and JSON-off security defaults; provide advanced options separately and report the effective listener/firewall checklist. Do not assume IPv6 reflector support from dual-stack Apache or cloud networking.
