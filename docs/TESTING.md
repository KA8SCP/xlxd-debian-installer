# Pilot results and acceptance tests

## XLX153 — 2026-12-27

A previous exploratory install using the N5AMD workflow with only the XLXD repository source changed was abandoned. Its instance was removed and a fresh Debian 13 instance provisioned. Failure logs from the previous attempt were not provided; no specific root cause is asserted.

| Check | Observed |
| --- | --- |
| OS | Debian GNU/Linux 13.8 (trixie) |
| Kernel | 6.12.122+deb13-cloud-amd64 |
| Architecture / CPU | x86-64, 2 vCPU |
| Memory | 939 MiB visible |
| Disk | 40 GB filesystem, initially 37 GB available |
| Initial swap | None |
| Initial tools | git, gcc, g++, make, Apache and PHP absent; Python 3 present |
| Initial services | No XLXD/AMBEd/web service reported; no failed systemd units |
| Initial network | SSH and baseline system listeners; local hostname lookup returned private address |
| Step 2A | 2 GiB swapfile created (0600), fstab backed up and updated |
| fstab validation | 0 parse errors, 0 errors, 1 warning about regular-file swap source |
| Post-swap | 2.0 GiB swap active, 0 used; 702 MiB available memory; 35 GB disk available |
| Step 2B | All package indexes refreshed; 0 upgraded, 0 installed, 0 removed, 0 not upgraded |
| Post-update health | Package checks clean; no reboot-required flag; no failed systemd units |
| Post-update resources | 650 MiB available RAM, 2 GiB swap active and unused, 35 GB disk available |
| Firewall | Cloud rules reported configured; external connectivity not verified |

**Current stopping point: Step 2B complete; Step 3 and reboot persistence pending.** No XLXD build, daemon, protocol, dashboard or audio test has occurred on this fresh instance.

The summarized results omit instance identifiers, network addresses and other sensitive host information.

## Acceptance checklist

- [x] Capture clean OS baseline
- [x] Configure and activate swap
- [x] Complete package updates and verify OS health
- [ ] Verify swap persistence following reboot
- [ ] Record exact upstream revision and dependencies
- [ ] Compile and verify version, binary and required runtime libraries
- [ ] Validate INI configuration and systemd unit without exposing secrets
- [ ] Verify daemon starts, stops and restarts cleanly; no unexpected failures
- [ ] Verify PID/XML files, permissions and dashboard1 data refresh under web user
- [ ] Confirm public DNS and appropriate CallingHome listing; no unintended address override
- [ ] Verify each enabled protocol using an actual remote link and bidirectional audio test
- [ ] Validate peering and optional AMBE transcoding separately, as applicable
- [ ] Verify allowed and disallowed network exposure, including optional services
- [ ] Verify restart and reboot behavior, logs, runtime files and swap persistence
- [ ] Test revised installer on another clean VM; check guarded reruns and failure recovery
- [ ] Evaluate 2.8.x separately and record any unsupported paths
- [ ] Obtain review of installer licensing and release documentation

A checked box denotes observed evidence, not merely an intended command. Record failures and corrective actions chronologically and do not claim readiness until applicable gates pass.
