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
| Step 3 | git 1:2.47.3-0+deb13u1; ca-certificates 20250419+deb13u1; build-essential 12.12; gcc and g++ 4:14.2.0-1; libc6-dev:amd64 2.41-12+deb13u6; make 4.4.1-2 |
| Tool versions | Git 2.47.3; GCC and G++ 14.2.0 (Debian 14.2.0-19); GNU Make 4.4.1 |
| Post-dependencies | Package checks clean; no failed units; 667 MiB available RAM; 2 GiB swap active (256 KiB used); 34 GB disk available |
| Step 4 | MW0MWZ/xlxd origin verified; exact commit f1169095d2b6358179ef953b58876b20b23d1d7f checked out in detached HEAD; source version 2.7.2 |
| Source inspection | Required src, config, scripts, dashboard1 directories and makefile, INI and service files present; clean working tree; checkout 9.6 MiB as reported by du -sh |
| Step 5 | Single-job build completed; 1.9 MiB executable, ELF64 x86-64 PIE, all shared libraries resolved; compiler warning/error scan empty; tracked source unchanged |
| Build SHA-256 | `d5af7db44679469c4c88850ce3d1767111388534ad0dcc1a3f169ea5f25ecd50` (pilot artifact only) |
| Post-build resources | 607 MiB available RAM; 2 GiB swap active, 256 KiB used; 34 GB disk available |
| Step 6 | Upstream make install completed; binary and five configuration files installed in /xlxd and compared byte-for-byte with sources; SHA-256 matched build |
| Installed permissions | xlxd executable mode 0755; INI mode 0600; other four configs mode 0644; root-owned |
| Installed defaults | XLX999; wildcard binding; loopback transcoder endpoint; JSON disabled; 26 modules; DMR/YSF/NXDN remote ID retrieval enabled |
| Post-install state | No XLXD process running; /xlxd 1.9 MiB as reported by du -sh; 34 GB free disk |
| Step 7 | Pristine INI backed up; only callsign and listen address changed. Callsign XLX153; route-selected assigned non-loopback interface IPv4; JSON disabled, local transcoder endpoint unchanged; mode 0600 root-owned |
| Post-configuration | No active interlink entries; no XLXD process; runtime socket validation pending |
| Step 8A | Native systemd unit verified, started successfully and enabled; MainPID matched PID file; no restarts or failed units |
| Runtime | XLXD 2.7.2 XML report present; protocol sockets bound to assigned IPv4, JSON UDP 10001 absent, local transcoder client bound to 127.0.0.2:10100 (not proof that AMBEd is running) |
| Remote ID databases | 304,045 DMR IDs; 8,704 YSF nodes; 21,113 NXDN IDs retrieved from XLX API |
| Post-start resources | systemd reported 67.1 MiB service memory (peak 67.5 MiB); 583 MiB available RAM; 2 GiB swap active, 256 KiB used |
| Step 8A.1R permission follow-up | Initial XML mode 0666, PID 0644. Both root-owned; corrected to 0644; missing systemd drop-in created and loaded; both modes verified after 12-second wait; XLXD remains active. Restart/reboot persistence subsequently verified in Step 11. |
| Step 8B.1 | Verified narspt/XLXEcho commit 8a54cce758cc81ce593822142a32429b07740193; compiled successfully, ELF64 x86-64 PIE, libc resolved; installed 16,968-byte binary mode 0755, root-owned; compared equal with build; XLXD remains active |
| Echo build SHA-256 | `fdc4357d3e022b36939f4463dbfc2b830072962c471a3904bbab709405d50113` (pilot artifact only) |
| Step 8B.2 | Native XLXEcho systemd unit validated; dynamic non-root UID observed; both services active and enabled; no failed units |
| Echo runtime | XLXD on local interface:10002/UDP and Echo on 127.0.0.1:10002/UDP; backed up interlink, appended ECHO 127.0.0.1 E; live reload without XLXD restart; XML/logs confirm connect/ack, peer and client on Module E |
| Step 9A.1 | Apache 2.4.72, PHP 8.4.29, dashboard1 installed; all PHP syntax checks clean; Apache config test passed; XML and PID readable by www-data; local HTTP title XLX153 and versions 2.7.2/2.4.7 verified |
| Web status | Apache, XLXD and XLXEcho active/enabled; inspected Apache error log empty; no failed units; external HTTP and registration pending |
| Step 9A.2/R | CallingHome Active=true, blank IP override, 600 sec PushDelay, USA and configured public dashboard URL; protected www-data state directory 0700. Two bad permission statements in deployed index.php corrected to 0600; backups made, PHP lint passed. Initial request did not generate state; retry HTTP 200 with correct title, both state files generated 0600, no reported CallingHome errors. Directory acceptance not yet verified. |
| Step 9A.3 | CallingHome one-shot service test returned result success/exit 0; five-minute systemd timer active/enabled, next run listed. Public dashboard renders on operator browser (HTTP). |
| Step 9A.4 | XLX153 existing registry entry returned former HTTPS URL and former comment, lastcontact 2026-12-27 13:47:52 EST, several hours before new pilot startup; no IP field returned. New registration unconfirmed, investigate. |
| Step 9A.4R | Operator supplied prior registration key privately; generated key backed up, original syntax checked and atomically restored mode 0600 www-data; forced local request returned successfully; timer active. Central directory recheck pending. |
| Firewall | Cloud rules reported configured; external connectivity not verified |

| Step 9B | Certbot 4.0.0; Let's Encrypt certificate issued/deployed, expiry 2027-03-27; Apache syntax passed, TCP 443 listening, local HTTPS dashboard rendered with certificate verification, renewal timer scheduled, dry run succeeded; all five checked services/timers active. External HTTPS and reboot pending. |
| Step 10 (partial) | Two remote XLX peer attempts received on Modules A and F; Gatekeeper denied unconfigured peers. No interlinks changed. Authorized remote links and audio pending. |

| Step 9B.2 | HTTPS advertised URL set in dashboard config; protected backup; PHP and Apache syntax passed; reload and local forced request succeeded; state files 0600, all five checked units active, no failures. |
| Step 9C | At 19:20 EST, central record still had old comment and 13:47:52 last contact; no public IP field. Timer active with successful local service result. Registration acceptance remains unverified. |

| Step 9C.1 | API DNS, PHP public directory retrieval under www-data, allow_url_fopen, protected files and active/enabled timer verified; no matching CallingHome connection errors. Central POST acceptance still unconfirmed; operator elected to wait. |
| Step 10A | Backed up interlink configuration and added only approved peers; Gatekeeper automatically reloaded three entries after about 26 seconds, authorized Module F peer acknowledged and appeared in XML, local Echo on E retained. Module C peer did not acknowledge within 60-second observation window. Five units active, no failures. |

| Step 11A | Controlled restart passed; new XLXD main PID, Echo automatically restarted, zero unexpected restarts, E/F peers recovered within eight seconds, XML/PID 0644 and registration files 0600, separate UDP 10002 bindings and no UDP 10001 listener; local HTTPS verified; no failed units. |
| Step 11B.1–3 | Full reboot verified at 19:33 EST: changed boot ID, unchanged private checksums for INI/interlink/dashboard config/registration key, 2 GiB swap active, five units active and enabled, XML/PID 0644 and registration files 0600, E/F reconnected, local HTTPS working and both timers scheduled, zero failed units; about 595 MiB available RAM and zero swap used. |

| Step 11C | Dashboard ContactEmail placeholder replaced with operator-approved support address; configuration backup, PHP syntax and local HTTPS mailto link verified, operator screenshot confirms corrected footer. No daemon restart. |

| Step 9C.3 | 2026-12-29: self-registration host file still stale, red directory status. One normal POST using deployed dashboard classes captured HTTP 200 and application answer `Wrong Hash`; key format valid but server rejected identity. ECHO reported invalid as registry peer name; remote interlink save messages separate. No key printed, no local config changed. Registration recovery pending; operator-supplied forum administrator guidance says changed key may be accepted automatically after the Selfcare timeout while online. Exact interval/start not confirmed. |

| Step 9C.4 | 2026-12-29 operator reported green central indicator; independent public DMR, XLX and DCS Pi-Star host-file checks confirmed new IPv4. Consistent with automatic timeout recovery; exact elapsed time unconfirmed. Local hotspot refresh/openSPOT and audio tests pending. |

| Step 10B / 8B.3 | 2026-12-29: D-STAR JSON aliases updated on Alpine Pi-Star; DMR files still stale. Read-only inspection established live dstargateway parent pistar-mcp despite OpenRC stopped status; controlled reboot recommended. Operator confirmed successful connection on XLX153E and heard recorded playback. No independent recording or traffic trace. |

| Step 10 follow-up | 2026-12-29: remote operator packet capture and interlink list, plus pilot operator DynDNS screenshot, identified retired XLX351 hostname pointing at same reused AWS static IP as pilot. Gatekeeper rejected misdirected Module A requests as designed. Operator deleted retired DNS record; remote administrator independently confirmed duplicate resolution. Last rejected attempt 19:19:55 EST, none through 19:24:15 EST in supplied log; other protocol traffic continued. Remote file removal not independently confirmed. |

**Current stopping point: Core staged manual installation and controlled restart/full reboot verification passed on XLX153, retaining the original registration key. Step 12 installer implementation and separate fresh-VM testing are next.** Central registration recovered later on 2026-12-29 after the `Wrong Hash` observation; the three published Pi-Star host files show the new address. D-STAR hotspot connection and Echo audio playback passed by operator report. Public HTTPS browser validation, DMR/openSPOT refresh, Module C acknowledgment, other protocol audio tests, longer-term log review and release/security/license gates remain open.

The summarized results omit instance identifiers, network addresses and other sensitive host information.

On 2026-12-27, a connection attempt from the operator's Alpine-based hotspot failed. Read-only checks found DCS153, XLX153, REF153 and XRF153 host records all pointed to a different IPv4 address from hostname DNS. Subsequent outbound public IPv4 check on XLX153 confirmed the DNS result, not the address in the hotspot's host records. The operator chose to prioritize dashboard1 and CallingHome registration before retrying Echo playback. No hotspot host files were changed; the discrepancy is evidence of a likely connection issue, not yet a verified root cause.

## Existing fleet reference (not a pilot test)

Read-only XLX839 checks on 2026-12-27 verified both services enabled and active, ECHO on Module E, separate UDP 10002 bindings to the local interface and loopback, and the existing Echo unit's dependency/restart configuration. XLX839 uses a legacy SysV XLXD wrapper; the pilot will use the native systemd unit. See [Echo reference](ECHO.md#working-fleet-reference-xlx839). Live D-STAR playback on XLX153 subsequently passed by operator report.

## Acceptance checklist

- [x] Capture clean OS baseline
- [x] Configure and activate swap
- [x] Complete package updates and verify OS health
- [x] Verify swap persistence following reboot
- [x] Install and record reflector build dependencies
- [x] Verify and record checked-out upstream revision
- [x] Compile and verify source version, binary format and required runtime libraries
- [x] Install and verify binary and pristine configuration files
- [x] Verify INI configuration changes and permissions
- [x] Validate native systemd unit and initial startup without exposing secrets
- [x] Correct and validate generated XML/PID permissions during runtime
- [x] Verify generated XML/PID permissions after service restart and reboot
- [x] Verify initial daemon startup
- [x] Verify daemon stops and restarts cleanly; no unexpected failures
- [x] Build and verify installed pinned XLXEcho binary
- [x] Verify local XLXEcho socket binding and peer on Module E
- [x] Verify Echo service and local peer recover after XLXD restart and reboot; authorized Module F peer also recovered
- [x] Verify recorded D-STAR Echo audio playback (operator-confirmed)
- [ ] Verify non-Echo modules unaffected during additional audio testing
- [x] Verify PID/XML read access and dashboard1 initial local HTTP render under web user
- [x] Verify public HTTP dashboard render
- [ ] Verify dashboard refresh behavior and public HTTPS from a remote client
- [x] Issue trusted HTTPS certificate, test local dashboard over HTTPS, verify Certbot renewal schedule and dry run
- [x] Update local CallingHome advertised URL to HTTPS and verify local HTTPS request
- [x] Verify central registration acceptance through operator-reported green status and independent published Pi-Star host files
- [ ] Evaluate redirects against monitors before changing HTTP behavior
- [ ] Confirm public DNS and appropriate CallingHome listing; no unintended address override
- [ ] Test installer CallingHome identity prompt: new key, existing key recovery, preserve present key, malformed/mismatch rejection, defer choice, protected-file automation and no secret disclosure; verify actual API acceptance separately
- [ ] Verify each enabled protocol using an actual remote link and bidirectional audio test
- [ ] Validate peering and optional AMBE transcoding separately, as applicable
- [ ] Verify allowed and disallowed network exposure, including optional services
- [x] Verify restart/reboot behavior, runtime files, protected configuration/key integrity, timers and swap persistence
- [ ] Review longer-term logging and rotation
- [ ] Test revised installer on another clean VM; check guarded reruns and failure recovery
- [ ] Evaluate 2.8.x separately and record any unsupported paths
- [ ] Obtain review of installer licensing and release documentation

A checked box denotes observed evidence, not merely an intended command. Record failures and corrective actions chronologically and do not claim readiness until applicable gates pass.
