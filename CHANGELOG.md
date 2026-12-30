# Changelog

## Unreleased — development/xlxd-2.7-2.8

### 2026-12-30

- Step 12A: introduced a read-only clean-host guard and interactive configuration preview for Debian 13 x86-64; eight local unit tests, CLI help and non-root refusal passed. No apply mode, secret entry, production changes or release. Real fresh-VM preflight and subsequent installation phases pending.

### 2026-12-29

- Identified recurring unauthorized Module A requests as consistent with stale retired XLX351 DNS and remote peer configuration after AWS static-IP reuse. Operator screenshot confirmed duplicate host address; Gatekeeper correctly denied misdirected requests. Added pre-reuse DNS and peer audit requirement; operator deleted obsolete DNS record and remote administrator confirmed duplicate DNS. No further rejected attempts in the supplied log for over four minutes after 19:19:55 EST; remote file removal not independently confirmed.

- Step 10B / 8B.3 passed: operator explicitly confirmed successful D-STAR connection to XLX153E and recorded Echo playback. Alpine Pi-Star D-STAR JSON records updated; DMR files remained stale. The live DStarGateway process was supervised by pistar-mcp, not OpenRC; controlled hotspot reboot recommended, no reflector change required. Other modes and openSPOT remain untested.

- Step 9C.4: operator reported green registry status; independent Pi-Star DMR_Hosts, XLXHosts and DCS_Hosts checks verified new IPv4. Recovery is consistent with administrator-described timeout; no further manual reset or key change was reported. Exact timeout duration/start not established. Local hotspot refresh and audio remain pending.

- Operator-supplied XLX forum screenshot records LX1IQ's guidance: a changed hash causes red status; leave the reflector online and the Selfcare database updates automatically once its timeout elapses. The question referenced 48 hours, but exact duration and start event were not confirmed in the reply. Preserve the key and wait/recheck rather than immediately request a reset; durable hash storage must be configured before first CallingHome.

- Step 9C.3 captured the master API's application response `Wrong Hash` despite HTTP 200 after more than 24 hours of stale registration. The normal POST reached the registry; key format was valid but identity rejected. Local Echo should remain intact despite separate directory interlink warning. Recover the exact registered key or coordinate an authorized reset; installer must distinguish application rejection from transport success. No local configuration or secrets changed.

### 2026-12-28

- Identified dashboard1 `ContactEmail` placeholder on pilot and documented public support email prompt, independently of ACME email and CallingHome comment; documented advanced INI configuration and standard port preservation. Step 11C correction verified: backup, PHP lint, HTTPS mailto footer and operator screenshot confirmed; no XLXD restart.

### 2026-12-27

- Steps 11A and 11B.1–3 passed: controlled restart and full reboot confirmed, automatic startup/reconnection of Echo E and authorized Module F interlink, unchanged configuration and CallingHome key checksums, persistent 2 GiB swap, correct runtime/state permissions, verified local HTTPS, active/enabled services and timers, no failed units. Core manual pilot installation/lifecycle validation complete. Installer implementation, separate clean-VM test, central registration, public HTTPS and audio tests remain pending.

- Step 9C.1 confirmed API DNS and PHP public directory GET as www-data; no matching CallingHome errors, protected files and active/enabled timer. Operator elected to allow directory time to update; POST acceptance still unverified.
- Step 10A verified live interlink reload with automatic Gatekeeper authorization of the approved Module F peer; Echo remained linked on E. Historical Module C peer configured but had not acknowledged within the test window. No remote systems changed, no service failures.

- Verified Step 9B.2: local CallingHome HTTPS advertisement, protected config backup, syntax tests, local HTTPS trigger and state permissions; no failed units.
- Step 9C: central record remained stale despite successful local timer invocation; pinned dashboard code does not validate upstream response body or propagate result to the HTTP client. Preserve registration key and investigate without exposing it.
- Operator selected exclusive local Echo Module E and approved historical Module C and Module F (DVBot) interlinks for later restoration; installer import/review requirements noted.

- Verified Step 9B: Certbot 4.0.0 issued and deployed trusted HTTPS certificate; Apache syntax, local TLS dashboard, scheduled renewal and renewal dry run succeeded. Public HTTPS, advertised URL and reboot checks pending.
- Observed remote XLX connection attempts on Modules A and F; Gatekeeper refused unconfigured peers as expected. This is inbound reachability evidence only; no peers automatically added.

- Established the modernization workstream in KA8SCP's fork of the N5AMD Debian installer.
- Documented the target MW0MWZ XLXD 2.7.2 candidate and separate planned 2.8.x validation; dashboard1 only.
- Recorded clean XLX153 Debian 13 baseline and successful activation of 2 GiB persistent swap; reboot verification remains pending.
- Verified Step 2B: Debian package indexes refreshed; no upgrades required, package checks clean, no failed services, and swap remains active.
- Verified Step 4: cloned and pinned MW0MWZ XLXD 2.7.2, confirmed origin/version/required files and clean working tree.
- Verified Step 8B.1: pinned narspt/XLXEcho built and installed; binary checksum and library resolution verified; activation subsequently verified. Step 8A.1R subsequently verified.
- Verified Step 8A initial service startup: native systemd, PID/XML, interface binding, disabled JSON, remote ID databases and boot enablement. World-writable XML report corrected in follow-up.
- Verified Step 8A.1R: initial Echo safety gate stopped without changes because permission drop-in was absent; corrected current XML/PID modes to 0644, created and verified drop-in, and confirmed XLXD active. Restart persistence pending.
- Verified Step 7: backed up pristine INI and set XLX153 callsign and assigned local interface listen address; JSON disabled and daemon stopped.
- Verified Step 6: upstream install target completed; installed binary checksum and five config files match the source, INI is mode 0600, and XLXD remains stopped.
- Verified Step 5: XLXD compiled successfully using one build job; binary format, SHA-256 and shared-library resolution recorded, no warnings reported by the log scan or tracked source changes.
- Verified Step 3: build dependencies installed and versioned; package checks clean, no failed units, swap active.
- Deferred live Echo playback at operator request; prioritized dashboard1/CallingHome and directory propagation after hotspot host-record/DNS address discrepancy.
- Verified Step 9A.1: Apache 2.4.72, PHP 8.4.29 and dashboard1 2.4.7 local HTTP render; PHP and Apache syntax, XML/PID access and service state passed. Public IPv4 agrees with hotspot DNS; registration pending.
- Added requested installer prompt design for new/existing/deferred CallingHome registration, hidden validated key input and protected-file automation; preserve existing state and test central acceptance separately. Implementation pending.
- Verified Step 9A.4R local restoration of operator-provided original CallingHome key; generated key backed up, protected atomic replacement and local trigger succeeded. Preserve existing key as installer requirement; directory acceptance pending.
- Verified Step 9A.3: local CallingHome service and timer active/enabled; public HTTP dashboard rendered. Step 9A.4 registry entry still stale (previous URL/comment and last contact), registration investigation pending.
- Verified Step 9A.2/R local CallingHome configuration and state generation after retry; protected registration files, corrected two deployed dashboard permission statements and preserved upstream source. Directory acceptance remains unverified.
- Added planned optional Certbot/Let's Encrypt HTTPS for dashboard1, enabled for the pilot, including renewal and firewall acceptance gates.
- Verified Step 8B.2: native dynamic-user XLXEcho service and separate loopback binding; live Module E interlink confirmed in XML/logs; both services active/enabled, no failed units. Playback and restart tests pending.
- Added planned standalone XLXEcho echo/parrot support, enabled by default on Module E for fresh installs; documented socket binding and service lifecycle validation.
- Documented the read-only XLX839 working Echo reference: Module E, separate UDP 10002 socket bindings, active/enabled services and lifecycle configuration; native systemd adaptation subsequently verified, pilot playback still pending.
- Added installation, firewall, compatibility, testing and development documentation.
- Preserved the original installer and templates. No revised executable installer, production deployment, or release has been approved.
