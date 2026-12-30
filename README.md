# XLXD Debian installer — modernization project

**Development only. Not a released or validated installer.**

This is KA8SCP's fork of [N5AMD's XLXD Debian installer](https://github.com/n5amd/xlxd-debian-installer). The project is adapting the installation workflow to [MW0MWZ/xlxd](https://github.com/MW0MWZ/xlxd), starting with XLXD 2.7.2 on a clean Debian 13 system and subsequently evaluating 2.8.x separately. Dashboard scope is exclusively `dashboard1`.

The original installer and templates remain unchanged on this branch. **Do not run the legacy script expecting support for XLXD 2.7 or 2.8.** Merely replacing its source repository URL is not a complete migration.

## Development status — 2026-12-27

- XLX153 is the clean-install pilot, separate from the existing production fleet.
- Step 1: clean Debian 13 baseline verified.
- Step 2A: 2 GiB persistent swap configured and verified after reboot.
- Step 2B: operating-system package preparation verified; no upgrades required.
- Step 3: build dependencies verified.
- Step 4: exact MW0MWZ XLXD 2.7.2 revision checked out and verified.
- Step 5: build succeeded with GCC 14.2.0; ELF64 PIE binary and runtime library resolution verified.
- Step 6: binary and all five default configuration files installed and verified; daemon remains stopped.
- Step 7: XLX153 callsign and assigned interface IPv4 configured; JSON remains disabled.
- Step 9A.1: Apache/PHP and dashboard1 HTTP working locally and confirmed externally; versions verified. Public IPv4 agrees with hotspot DNS; CallingHome enabled; protected state generated on retry, periodic trigger verified; prior registration key restored; directory acceptance is unverified.
- Step 9B: Certbot 4.0.0 issued and deployed a trusted Let's Encrypt certificate; local HTTPS and simulated renewal verified. Step 9B.2 updated the local CallingHome URL to HTTPS; Step 9C still returned the old directory last contact and comment. Step 9C.3 on 2026-12-29 captured HTTP 200 with application response `Wrong Hash`, confirming rejected identity rather than merely delayed propagation. Later on 2026-12-29 the operator reported green registry status; the three Pi-Star published host files independently showed the new address. Recovery is consistent with the forum administrator's timeout guidance. Exact acceptance time and timeout duration are not independently confirmed. Local D-STAR hotspot refresh and Module E audio playback subsequently passed by operator confirmation; openSPOT, other protocols and independent external HTTPS verification remain pending.
- Step 8A: native systemd service active/enabled, PID and XML verified, ID databases retrieved. XML and PID permissions tightened to 0644 and service drop-in verified after restart and reboot.
- Step 8B.1: pinned XLXEcho built and installed; Module E service activation verified in Step 8B.2; end-to-end D-STAR recorded playback confirmed by operator on 2026-12-29. Echo will be enabled by default and configurable.
- Echo playback initially deferred while directory records were stale; after public directory recovery and hotspot refresh, D-STAR Echo playback passed. Incoming remote XLX peer requests reached UDP 10002 and were denied by Gatekeeper as expected with the Echo-only interlink configuration. The operator-approved XLX839 Module F link was established after a live reload; Module E Echo stayed linked. The configured Module C peer did not acknowledge within the test window. Other protocol audio tests remain pending. Steps 11A and 11B: successful controlled restart and cold boot verification, including exclusive Echo E, automatic Module F link, unchanged protected registration key/configuration, swap, HTTPS, scheduled timers and no failed units. The manual core is verified; automated installer implementation and fresh-VM testing are next.

## Step 12A — read-only preflight (2026-12-30)

The first new code is a planning utility, not an installer. See [preflight and configuration review](docs/PREFLIGHT.md). Eight local unit tests passed; real clean-VM validation and the installation runner remain pending. The legacy script remains unchanged.

## Documentation

| Document | Purpose |
| --- | --- |
| [Development plan](docs/DEVELOPMENT.md) | Scope, milestones and release gates |
| [Installation](docs/INSTALLATION.md) | Reproducible staged installation and current stopping point |
| [Echo / Parrot](docs/ECHO.md) | Planned Module E echo peer and service validation |
| [HTTPS / Certbot](docs/HTTPS.md) | Dashboard certificate and renewal workflow |
| [Firewall](docs/FIREWALL.md) | Upstream port reference and exposure policy |
| [Compatibility](docs/COMPATIBILITY.md) | Version-specific differences and test matrix |
| [Testing](docs/TESTING.md) | Pilot evidence and acceptance checklist |
| [Changelog](CHANGELOG.md) | Development history |

## Attribution and legacy workflow

Original installer: N5AMD, based on [LX3JL/xlxd](https://github.com/LX3JL/xlxd). Modern XLXD source: MW0MWZ. The [original README and Debian 10/11 instructions](https://github.com/KA8SCP/xlxd-debian-installer/blob/af97b48cf93d7ae9dcd8d08d226c8308bfb003ae/README.md) remain available in the original commit. The legacy installation is not the recommended workflow for this development project.

No explicit installer license was identified in the original fork root or GitHub license metadata at initialization; clarify licensing with the original author before distributing a revised installer. XLXD's own licensing is separate; retain upstream notices.
