# Staged clean installation

**Work in progress. Stages 1, 2A, 2B, 3, 4, 5, 6, 7, 8A, 8A.1R, 8B.1 and 8B.2 have been performed on the pilot.** Do not execute the old automated installer for this workflow. Later stages will be documented as they are validated.

## Prerequisites

Provision a fresh Debian 13 x86-64 VM with SSH access, a unique reflector callsign/number, and a planned public DNS name. The pilot uses a 2-vCPU, nominal 1 GiB RAM, 40 GB cloud instance. This is a test configuration, not a proven production capacity recommendation. Ensure you have console access and a snapshot or other recoverable backup. Review the [firewall policy](FIREWALL.md) before exposing services; do not expose unused ports.

## Step 1 — Clean baseline (verified)

Run as an administrator and inspect the output:

```bash
(
  export LC_ALL=C
  export SYSTEMD_PAGER=cat
  date
  hostnamectl
  cat /etc/os-release
  uname -a
  nproc
  free -h
  swapon --show
  df -h /
  ip -br address
  getent ahostsv4 "$(hostname -f)" || true
  for cmd in git gcc g++ make apache2 php python3; do
      command -v "$cmd" || echo "$cmd: not installed"
  done
  systemctl list-unit-files --no-pager | grep -Ei 'xlxd|ambed|apache2|nginx|php' || true
  ss -lntup
  systemctl --failed --no-pager
)
```

Check that the system is clean, has adequate disk space, no conflicting listener or existing XLXD/dashboard deployment, and no failed services. A local hostname lookup may resolve the private instance address; separately verify public DNS from outside the VM before protocol testing. Redact identifiers and addresses when sharing output.

## Step 2A — Persistent swap (verified)

For a low-memory pilot without existing swap, the following reproduces the procedure. Do not run it on an existing swap configuration or rerun it blindly. Review available disk space first. Requires root.

```bash
(
  set -Eeuo pipefail
  export LC_ALL=C
  umask 077
  if [ "$(id -u)" -ne 0 ]; then echo "Root required"; exit 1; fi
  free -h
  df -h /
  swapon --show
  if [ -e /swapfile ] || [ -L /swapfile ] ||
     grep -Eq '^[[:space:]]*/swapfile[[:space:]]' /etc/fstab ||
     [ -n "$(swapon --noheadings --show=NAME)" ]; then
      echo "Existing swap configuration; stop and inspect."
      exit 1
  fi
  backup="/etc/fstab.pre-xlxd-$(date +%Y%m%d-%H%M%S)"
  cp -a /etc/fstab "$backup"
  echo "Backup: $backup"
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  printf '\n/swapfile none swap sw 0 0\n' >> /etc/fstab
  systemctl daemon-reload
  findmnt --verify --verbose
  ls -l /swapfile
  swapon --show
  free -h
  df -h /
)
```

Expected: 2 GiB swap active, mode 0600, and a valid fstab. The pilot's fstab check reported zero errors and one warning concerning the regular-file swap source; this warning was reviewed with swap active. If there is a genuine error, stop and inspect the backup and new entry before rebooting. Reboot verification passed in Step 11B.3. A 2 GiB swapfile is a pilot choice; it is not a universal requirement.

## Step 2B — Package updates (verified)

On the clean pilot, review available package upgrades, then update in a controlled session. The following is a reproducible equivalent of the package preparation performed on XLX153.

```bash
(
  set -Eeuo pipefail
  export LC_ALL=C
  export SYSTEMD_PAGER=cat
  apt-get update
  apt list --upgradable
  apt-get upgrade
  dpkg --audit
  apt-get check
  systemctl --failed --no-pager
  free -h
  swapon --show
  df -h /
)
```

Review the upgrade prompt and any restart request. Do not automatically reboot; coordinate a reboot if needed and repeat the baseline checks, including swap. On 2026-12-27, all configured package indexes refreshed successfully. There were zero upgrades, installs, removals or held-back upgrades; package checks returned without errors, no reboot-required flag was present, and no failed units were listed. Swap remained active. Reboot persistence subsequently passed in Step 11B.3.

## Step 3 — Build prerequisites (verified)

Review the pinned upstream [installation instructions](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/README.md#installation) and [reflector makefile](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/src/makefile). The reflector makefile uses g++, C++11 and pthreads without a separate third-party link-library flag. Begin with git, ca-certificates and build-essential; defer Apache/PHP and optional AMBEd-specific dependencies until their respective stages. Review the APT transaction before installing and record installed versions. The pilot installed git, ca-certificates and build-essential after reviewing the APT transaction. Verified GCC/G++ 14.2.0, Git 2.47.3 and GNU Make 4.4.1; package checks were clean and no failed systemd units were present. See [Testing](TESTING.md) for exact package versions. No build has yet been attempted.

## Step 4 — Source retrieval (verified)

Retrieve MW0MWZ/xlxd at the pinned 2.7.2 commit and verify the checked-out revision. The pilot successfully cloned into /usr/local/src/xlxd, checked out the exact commit in detached HEAD state, confirmed 2.7.2 in src/main.h, verified the origin and required source files, and found no working-tree changes.

Reproduce on a fresh system after ensuring the destination does not already exist:

```bash
(
  set -Eeuo pipefail
  SOURCE=/usr/local/src/xlxd
  COMMIT=f1169095d2b6358179ef953b58876b20b23d1d7f
  test ! -e "$SOURCE" && test ! -L "$SOURCE" || exit 1
  mkdir -p /usr/local/src
  git clone --no-checkout https://github.com/MW0MWZ/xlxd.git "$SOURCE"
  cd "$SOURCE"
  git checkout --detach "$COMMIT"
  test "$(git rev-parse HEAD)" = "$COMMIT"
  git log -1 --format=fuller
  git remote -v
  grep -E '^#define VERSION_(MAJOR|MINOR|REVISION)' src/main.h
  ls -ld src config scripts dashboard1
  ls -l src/makefile config/xlxd.ini scripts/xlxd.service
  test -z "$(git status --porcelain)"
  du -sh "$SOURCE"
)
```

## Step 5 — Compile reflector (verified)

For the low-memory pilot, use a single build job (`make -j1` in `src`) and capture complete output with pipefail. Confirm the exact commit and clean source before starting. Verify the resulting binary and shared-library resolution without starting it. The pilot successfully built with the proposed single-job command on Debian 13.8; no compiler warnings were reported by the log scan, no tracked source changes were found, and all shared libraries resolved. The resulting 1.9 MiB ELF64 x86-64 PIE binary checksum was recorded in [Testing](TESTING.md). The daemon has not been executed.

## Step 6 — Install binary and default files (verified)

The pinned upstream `src/makefile` install target copies the binary and default blacklist, whitelist, interlink, terminal and INI files to `/xlxd`. Only run it after confirming the exact reviewed commit and binary checksum and verifying that `/xlxd` does not exist on the clean pilot. Protect the INI with mode 0600. Compare installed files with their sources, and do not install/enable/start the systemd unit yet. The source uses remote DMR, YSF and NXDN ID databases by default; no manual local ID database downloads are needed for this build layout. Runtime retrieval must still be tested. The bundled defaults identify XLX999 and use a wildcard listen address; do not start before configuring the correct identity and the Echo-compatible network binding at Step 7.

On the pilot, the upstream install target executed successfully after checking its preview. All six files were verified against their source; the binary checksum matched the build, the INI is root-owned mode 0600, and the four other configuration files are root-owned mode 0644. No XLXD process was running.

## Step 7 — Reflector identity and network binding (verified configuration)

Back up the pristine INI. Set `CALLSIGN` to the intended unique reflector identifier. For the default local Echo feature, select the actual assigned non-loopback IPv4 address on the intended interface, rather than the wildcard or external NAT address; verify the address locally before editing. Keep the JSON feed disabled and leave the local transcoder endpoint as provided unless a transcoder is explicitly configured. Preserve other template settings for now. Add the Echo interlink at its installation stage after service/network requirements are validated. Check the resulting diff and root-only INI permissions; do not start XLXD until the service stage. Verify the chosen binding and address persistence after reboot.

On the pilot the route-selected IPv4 was verified as assigned to the local interface, the original INI was backed up, and the only changes were `CALLSIGN=XLX153` and the interface-specific `LISTEN_IP`. The file remains root-owned mode 0600; JSON remains disabled, transcoder endpoint remains loopback and no active interlink entries exist. No XLXD process was running. Actual address omitted from public documentation.

## Step 8A — Native systemd service (initial startup verified)

Review the pinned upstream unit at `scripts/xlxd.service`. It uses `Type=forking`, `PIDFile=/var/log/xlxd.pid`, `ExecStart=/xlxd/xlxd /xlxd/xlxd.ini`, root service identity, and `Restart=on-abnormal`; ensure the configured PID path matches. Install the unit only after checking for existing units and stale PID files. Verify with systemd-analyze, reload and start under controlled test-only network exposure, then check actual MainPID, PID file, UDP listeners, XML report and logs. Enable only after initial verification. A running process is not proof of working network/protocol connections. Review newer upstream fixes before making this pinned test version publicly available.

Initial native startup succeeded on XLX153: PID file matched systemd MainPID, the configured local interface had the expected protocol listeners, the JSON port had no listener, and XML reported 2.7.2. All three remote ID databases loaded. Enabled at boot; restart/reboot subsequently passed in Step 11. Protocol audio tests remain pending. The generated XML report was mode 0666; this is unnecessarily writable by other local users. The pinned daemon calls umask(0) after forking and rewrites XML using a truncating stream. Plan to tighten the existing report file to root-owned 0644 and ensure it is precreated with that mode by the service at startup; check PID-file permissions and verify persistence before accepting the fix. Preserve the upstream unit and use a version-specific drop-in, not a source edit.

## Step 8A.1R — Report file permissions (verified during runtime)

The first Step 8B.2 safety check stopped before any Echo changes because the report permission drop-in was missing. The recovery step found XML mode 0666 and PID mode 0644, verified both files were root-owned regular files, corrected both to 0644, and created `/etc/systemd/system/xlxd.service.d/10-file-permissions.conf`. The upstream unit is unchanged.

```ini
[Service]
UMask=0022
ExecStartPre=/usr/bin/install -o root -g root -m 0644 /dev/null /var/log/xlxd.xml
```

Systemd reload and unit verification succeeded. Both modes remained 0644 after waiting 12 seconds for the XML refresh, and systemd listed the drop-in. XLXD remained active and was not restarted. Steps 11A and 11B.3 subsequently verified both file modes remained 0644 following controlled restart and full reboot. For reruns, inspect any existing drop-in and stop if its contents differ; do not overwrite unrelated settings.

## Step 8B.1 — Build and install Echo/parrot (verified)

The pilot cloned narspt/XLXEcho to `/usr/local/src/XLXEcho`, verified commit `8a54cce758cc81ce593822142a32429b07740193`, built with `gcc -o xlxecho xlxecho.c`, verified ELF64 PIE and linked libraries, and installed `/xlxd/xlxecho` with mode 0755 and root ownership. The installed binary equals the build artifact; XLXD remained active.

## Step 8B.2 — Echo service and Module E interlink (verified)

Step 8A.1R was verified at runtime; retain the permission safety gate before Echo activation. Follow the [Echo plan](ECHO.md) for the local peer, and confirm the interface-specific XLXD socket leaves loopback UDP 10002 available. Proposed service retains XLX839 lifecycle dependencies, but uses a dedicated dynamic unprivileged service user and systemd journal because the pinned program needs neither root nor write access to files. Test that adaptation; do not silently add a peer to an existing interlink configuration. Start Echo locally and verify the socket before adding `ECHO 127.0.0.1 E`. Wait for live interlink reload and verify peer/Module E in logs and report before enabling at boot. On XLX153 the adapted unit started successfully with a non-root dynamic UID; the two UDP 10002 listeners coexisted. The interlink file was backed up and the ECHO entry appended; gatekeeper picked it up without restarting XLXD. The connect/ack, peer and client entries for E were observed in logs and XML. Both services were enabled and active and no failed units were listed. See [ECHO.md](ECHO.md) for the tested unit.

## Step 8B.3 — D-Star Echo playback (passed by operator report)

Use an authorized remote test client with correct public DNS and restricted test firewall access. Connect to XLX153 Module E, transmit a brief identified test message, unkey, and listen for the returned audio. Confirm playback by operator report and review timestamped XLXD logs for the test. Peer connection alone is not proof of playback. Restart/reboot and other protocol tests are separate.

## Step 9A.1 — dashboard1 HTTP (verified locally)

Install Apache, PHP with the Apache module/CLI and cURL support, and curl for local HTTP checks. Deploy only the pinned `dashboard1` tree into `/var/www/xlxd`, root-owned, with read-only web access. Add a matching ServerName virtual host, disable directory listing and deny web access to the bundled legacy `log` directory (its PHP page has a hard-coded password and reads host logs). Do not grant Apache access to system logs. Check configuration syntax, PHP syntax, local web access, XML/PID read access and dashboard version/peer data. Keep CallingHome disabled until the local dashboard and public DNS are verified.

Pilot results: Apache 2.4.72, PHP 8.4.29, all PHP files lint clean; Apache config test passed, web user reads XML/PID, local HTTP displayed XLX153 2.7.2 and dashboard1 2.4.7; no errors in the inspected Apache error log. All three services active/enabled, no failed units. Public outbound IPv4 confirmed to match hotspot hostname DNS; external HTTP reachability is not yet verified.

## Step 9A.2 — CallingHome (local configuration verified)

The hotspot's four XLX153 alias records contained an address differing from the hostname's DNS result. Operator deferred Echo playback until dashboard registration and address propagation. Confirm the new public IP externally, configure dashboard1 CallingHome with blank `OverrideIPAddress` (server-side autodetection), correct dashboard URL, country and comment. Never publish the private interface address as the public reflector address. Keep hash and last-sync state in a dedicated non-web-accessible directory, protect the hash, and never expose it in logs or GitHub. The pinned index.php triggers CallingHome on dashboard requests, subject to PushDelay (600 seconds by default), so arrange a periodic local trigger and verify successful registration independently of the timestamp. Check directory results, then hotspot/vendor refresh; independent lists may not update immediately. Verify existing hash ownership/registration behavior if the prior installation's identity was lost. The supplied upstream endpoint uses HTTP; review transport and avoid undocumented endpoint substitutions. If HTTPS is subsequently enabled, update the advertised URL.

Pilot configured Active=true, 600-second PushDelay, USA, public HTTP dashboard URL, generic reflector comment, blank OverrideIPAddress, and Module E label. The protected state directory is `/var/lib/xlxd-dashboard`, mode 0700 and owned by www-data. Both invalid `@chmod($HashFile, 0777);` statements in the deployed index.php were replaced with explicit 0600 permissions for the configured hash file and last-call file respectively. The original config and index were backed up outside the web root; the source checkout was not edited. PHP lint passed. Initial request did not create state, but the retry after 51 seconds returned HTTP 200 and generated both state files with mode 0600; effective config confirmed, Apache error log showed no reported CallingHome failures. Cause of first missing state files is unconfirmed. Never regenerate an existing hash or display it.

## Step 9A.3 — Periodic CallingHome (verified initial scheduling)

Use a systemd one-shot service and timer to request the local dashboard every five minutes, leaving the upstream 600-second push limiter intact (no forced registration on every timer tick). Configure local host resolution for HTTP and later HTTPS; do not bypass TLS verification. Verify timer scheduling and a successful local request, then independently inspect the XLX directory record and last contact/address if exposed. The dashboard writes the timestamp before attempting the outbound API request, so neither local HTTP 200 nor the timestamp alone proves accepted registration. Check directory/host propagation separately.

The pilot installed `xlxd-callinghome.service` and `xlxd-callinghome.timer`. The one-shot local request returned Result=success / ExecMainStatus=0; timer is active/enabled and scheduled every five minutes. It requests the dashboard without forced registration and resolves the configured FQDN to loopback for HTTP and HTTPS. The timer remained active and scheduled after HTTPS migration and reboot in Steps 9B.2 and 11B.3. The operator also confirmed the public HTTP dashboard rendered in a browser.

## Step 9A.4 — Public directory verification (stale record)

The XLX API returned an existing XLX153 record with the former HTTPS URL/comment and lastcontact epoch 1798397272 (2026-12-27 13:47:52 EST), several hours before the new pilot startup. No IP field was exposed by the returned directory record. At the time of the check, the new CallingHome configuration was not reflected centrally. Investigate API response and prior registration hash ownership without exposing or recreating the hash; coordinate recovery with the upstream registry operator if necessary. Do not equate successful local HTTP request with accepted registration or claim propagation.

## Step 9A.4R — Restore existing directory identity (local restore verified)

The operator located the prior XLX153 CallingHome key. The new generated file was backed up outside the web root, mode 0600; the original 16-character alphanumeric key was entered privately with echo disabled, written to a protected temporary file, PHP linted, and atomically installed as `/var/lib/xlxd-dashboard/callinghome.php` owned by www-data mode 0600. A forced local CallingHome request returned successfully and the timer remained active. No key was displayed or committed. Directory acceptance and vendor propagation remain unverified; the operator reports that new-key propagation has previously taken up to 24 hours. Preserve keys across upgrades/rebuilds, offer an explicit recovery option, and never silently create or replace an existing registered key. Securely back up the key separately from the public repository.

## Planned installer prompt — CallingHome identity

Before enabling CallingHome or making the first registration request, ask the operator to select: (1) new reflector registration; generate a new key only if none exists, (2) restore existing reflector registration; prompt for the known key with echo disabled and confirm it, or accept a protected key file, or (3) defer CallingHome configuration, keeping it disabled. If a key is already present, preserve it unless the operator explicitly authorizes replacement and a protected backup is made. Existing-key input for the pinned format must be exactly 16 alphanumeric characters; confirm that the key belongs to the chosen reflector with the operator. Format validation cannot prove API acceptance; independently verify directory response and registration after initial contact. For automation, prefer a protected key-file path, never raw key in arguments, logs or environment dumps. Install the state file atomically with mode 0600 owned by www-data in the private state directory. On invalid, missing or mismatched confirmation, reprompt or leave CallingHome disabled; never silently generate a replacement. Initial implementation and installer tests are pending.

## Step 9B — HTTPS (issuance and local verification passed)

After the Apache dashboard1 HTTP virtual host works, follow the [HTTPS plan](HTTPS.md) to obtain a trusted certificate and verify automatic renewal. HTTPS is a configurable installer feature planned for implementation. On the pilot, Certbot 4.0.0 installed a Let's Encrypt certificate using the Apache plugin without enforcing a redirect. Apache syntax passed, TCP 443 listened, a hostname-verified local HTTPS request rendered the dashboard, certbot.timer was scheduled, and `certbot renew --dry-run` succeeded. Certificate expiry is 2027-03-27. Step 9B.2 backed up dashboard config outside the web root, changed the advertised URL to HTTPS, passed PHP and Apache syntax checks, reloaded Apache and triggered CallingHome over verified local HTTPS. Both registration files remained mode 0600; all five checked services/timers active and no failed units. Public HTTPS validation remains pending; local HTTPS passed following restart and reboot in Step 11.

## Step 9C — Directory recheck (still stale)

At 19:20 EST the public directory still showed the original comment and last contact of 13:47:52 EST, before the restored key and new installation; the response provided no IP field. The local timer ran successfully. Pinned dashboard1 `pgs/class.reflector.php` logs `CallHome connection failed` for transport failure but returns true for any successfully retrieved response without validating its body. `index.php` ignores that return value and writes the scheduled attempt timestamp before the outbound call. Therefore neither a local dashboard HTTP 200 nor the systemd service exit status demonstrates acceptance by the registry. Preserve the original key; inspect only non-secret diagnostic output and contact the registry operator if the record remains stale. Do not automatically regenerate a key or publish it in logs. Step 9C.1 confirmed API DNS resolution, PHP `allow_url_fopen` enabled and public directory GET under www-data, no matching CallingHome error messages, protected state and active/enabled timer. GET success is not proof of registration POST acceptance. The operator elected to leave CallingHome running while continuing pilot tests.

On 2026-12-29, after more than 24 hours, the self-registration host file still had the old address and the directory indicator remained red. Step 9C.3 used the pinned dashboard classes as www-data to prepare the normal registration POST; it validated key format privately and captured only a redacted response. HTTP 200 contained `Wrong Hash`, proving the submitted credential did not match the registry's expectation. The response separately reported the local ECHO interlink dropped as an invalid reflector name and the two historical remote interlinks saved; those messages are not proof of identity acceptance. Local Echo remains valid and must not be removed to fix registration. Recover the exact registered key or coordinate an authorized key reset with the registry operator. Do not generate replacements repeatedly, publish secrets, or treat syntactic key validation or HTTP 200 as acceptance. The installer must report rejected identity explicitly, and independently verify directory timestamp/host list after an accepted submission. The operator-provided registry management URL is `http://xlxapi.rlx.lu/admin/index.php?reflector=<ID>`; confirm a trusted secure channel before submitting secrets.

### Registry timeout guidance

An operator-supplied screenshot of the [XLX forum discussion, “XLX155 New Hash”](https://xlxbbs.epf.lu/viewtopic.php?p=3697&hilit=hash#p3697) shows site administrator LX1IQ explaining on 2026-11-01 that a changed hash produces a red thumb and that the reflector may remain online while the Selfcare database waits for its timeout and then updates automatically. The question referred to 48 hours; the administrator did not explicitly specify the exact duration or its starting event. This provides a plausible recovery path without manual reset or shutdown: retain the current key, leave normal CallingHome enabled, recheck the public directory and host files after the timeout. Confirm actual acceptance before calling the registration successful; if still rejected after a reasonable interval, coordinate with the registry operator. Configure durable registration storage before first enabling CallingHome. The forum text was reviewed from the supplied screenshot, not a directly retrieved page.

### Step 9C.4 — Registry recovery verified

Later on 2026-12-29 the operator reported the central reflector indicator green. Independent checks of Pi-Star's [DMR_Hosts.txt](https://www.pistar.uk/downloads/DMR_Hosts.txt), [XLXHosts.txt](https://www.pistar.uk/downloads/XLXHosts.txt) and [DCS_Hosts.txt](https://www.pistar.uk/downloads/DCS_Hosts.txt) all showed the new public IPv4 address for the pilot, replacing the old one. This is evidence of recovered directory registration and published host-file propagation, consistent with the forum timeout guidance. No further key replacement, manual registry reset or local restart was reported. Exact acceptance time and timeout start/duration remain unknown. Confirm local hotspot refresh and audio separately; do not impose a fixed timeout or automatically replace the credential in the installer.

### Step 10B — Hotspot refresh and D-STAR Echo validation

On 2026-12-29, the Alpine-based Pi-Star hotspot's DStar_Hosts.json had updated at 17:37 EST and all four aliases (DCS, XLX, REF, XRF) contained the new address; DMR_Hosts.txt and XLXHosts.txt still showed the old address and Dec 23 timestamps. The DStarGateway INI documented a default 72-hour host reload interval. OpenRC reported dstargateway stopped even though the live process was a child of pistar-mcp; do not manually start/restart an independently supervised gateway through OpenRC. A controlled hotspot reboot was recommended when idle, rather than editing downloaded host files. The operator then confirmed successful XLX153E connectivity and explicitly confirmed hearing recorded Echo audio playback. No reflector changes were required. Operator confirmation is the audio evidence; no independent audio recording or protocol trace was collected. DMR and openSPOT refresh/playback remain unverified.

## Step 10 — Initial remote peer evidence

Two remote XLX peers requested Modules A and F. The reflector logged Gatekeeper denials, consistent with its current Echo-only interlink list. This establishes inbound XLX packet reachability from those peers, not successful authorized links, other protocol reachability or audio. Restore only operator-approved interlinks with matching remote configuration; do not disable Gatekeeper or automatically import peers on clean installs. The operator chose to reserve Module E for local Echo and retain the prior Module F DVBot link and Module C peer, pending activation. Offer explicit interlink import with a review for overlapping Echo modules; preserve existing authorized interlinks on upgrades.

Step 10A: the pilot backed up the Echo-only interlink file and atomically installed two operator-approved historical peers (C and F), leaving Echo exclusively on E. DNS resolved both remote hostnames. Gatekeeper loaded three entries automatically approximately 26 seconds after the file update, without daemon restart; the Module F peer acknowledged and appeared in XML while Echo remained linked. The Module C peer was repeatedly contacted but did not acknowledge within the 60-second observation window. Do not infer the cause from this observation; check remote authorization and compatibility separately. All five checked units remained active and no failed units were reported. No remote systems were changed.

### Reused static IP and retired DNS records

On 2026-12-29, recurring unauthorized Module A XLX connection requests were traced to a remote reflector configured to peer with the retired XLX351 identity, not the pilot identity. The remote administrator supplied its interlink list and packet capture showing periodic XLX connect requests (39-byte payload) and negative acknowledgments (10 bytes). The operator's DynDNS screenshot confirmed the retired hostname and the pilot hostname still mapped to the same reused AWS static IP. This explains why neither active interlink file explicitly listed the other reflector. Preserve Gatekeeper policy; coordinate removal of obsolete remote interlinks and review/deactivate retired DNS records only after confirming decommissioning. Before reusing a static IP, audit DNS A/AAAA records, remote peer references, registry identities, certificates and monitoring. The remote administrator independently confirmed identical DNS resolution; the pilot operator deleted the retired DynDNS record. The supplied logs show the last rejected attempt at 19:19:55 EST and no further such attempts through 19:24:15 EST, while ordinary YSF enquiries and a short DMR MMDVM login/disconnect continued. This supports resolution without a reflector restart or access-policy changes. Remote interlink removal has not been independently confirmed. Verify stale traffic ceases after cleanup; do not automatically delete DNS records or change remote peers in the installer.

## Step 11 — Controlled restart and full reboot (passed)

On 2026-12-27, Step 11A restarted XLXD; a new main PID and automatically restarted Echo service were verified, both with zero unexpected restarts. ECHO on E and the authorized Module F peer reconnected within eight seconds, both UDP 10002 sockets were correct, UDP 10001 remained closed locally, XML version was 2.7.2, PID/XML modes were 0644, CallingHome state files were 0600, local HTTPS rendered, and no systemd failures were reported. The Module C peer remained unacknowledged; unauthorized peer denial continued.

Step 11B.1 recorded boot ID and checksums privately under `/root/xlxd-pre-reboot-checks` (directory 0700), verified five units enabled/active, swap configuration and system health. After a deliberate reboot, Step 11B.3 confirmed a changed boot ID and matching checksums for INI, interlink, dashboard config and original registration key without exposing the key. Persistent 2 GiB swap activated, all five services/timers were active/enabled, runtime and registration permissions remained correct, expected ECHO and Module F links reappeared, HTTPS rendered with normal certificate validation, UDP 10001 remained disabled, both timers were scheduled and no units failed. The pilot had approximately 595 MiB available RAM and unused swap shortly after boot. This verifies core lifecycle persistence on this VM; directory acceptance, public HTTPS browser test, Module C acknowledgment, end-to-end audio and longer-term log handling remain separate tests.

## Step 12 — Installer implementation (next)

Convert the verified clean-install procedure into a separate guarded candidate, preserving the original installer until license and release review are resolved. Use the pinned tested revision specifically for reproducibility, with a separate review of subsequent upstream fixes before release. Prompt for reflector identity, local interface, dashboard metadata, optional HTTPS, existing/new/deferred CallingHome identity, and optional approved interlink import. Enable Module E Echo by default with alternate module selection. Keep secrets private, reject existing installations by default, provide backups and verification gates, and do not automatically reboot or alter remote peers/cloud firewalls. Test on a separate clean Debian 13 VM using a non-conflicting test identity; do not rerun an untested installer against XLX153 or another existing fleet system.

### Dashboard identity and advanced settings

The 2.7.2 [dashboard1 configuration](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/dashboard1/pgs/config.inc.php#L18) defines `$PageOptions['ContactEmail']`, defaulting to `your_email`. The dashboard footer renders this value as a mailto link. Prompt for a public support address independently of the ACME account contact, and validate/escape it when writing PHP. Optionally expose module labels and the custom header. The support address is separate from the CallingHome comment; neither is an INI option. On 2026-12-28 the pilot dashboard displayed the stock placeholder. Step 11C backed up the dashboard configuration, replaced only ContactEmail with the operator's existing public support address, passed PHP lint and reloaded Apache. The local HTTPS response showed the correct mailto link and the operator confirmed the corrected dashboard footer in a screenshot. XLXD remained running; no CallingHome identity changes were made.

Preserve the full, version-pinned [xlxd.ini template](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/config/xlxd.ini) with its comments. Present standard network settings by default and advanced configuration separately: transcoder, DSCP, DPlus peer login, protocol listener ports, YSF/IMRS autolink, gains, file paths and opt-in authenticated JSON monitoring. Do not expose the JSON API key in summaries or logs; default JSON off and local-only. Respect per-setting live reload versus restart requirements. Standard protocol ports should remain unchanged unless explicitly approved, since clients expect them; the pinned template notes that changing listener ports does not change outbound peer destination ports. Keep UDP 10002 compatible with the pinned Echo binary; changing it requires separate verification. Report effective UDP listeners and matching host/cloud firewall recommendations, without modifying firewall policy automatically. Apache dual-stack and IPv4-specific XLXD binding are separate: verify published A/AAAA records and web reachability independently.

## Later stages

The [development plan](DEVELOPMENT.md) defines the remaining gates. Version-specific service paths are tracked in [Compatibility](COMPATIBILITY.md). Exact dependency, build and installation commands will be added only after stage-by-stage validation.
