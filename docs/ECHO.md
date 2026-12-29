# Local echo / parrot — Step 8B

The standard for new fleet installs is Module E. Provide an installer option to disable echo or choose a different valid module. Preserve existing administrator-defined assignments in any future upgrade workflow. The upstream example uses Z, not the fleet default E.

## Implementation candidate

Use the existing [narspt/XLXEcho](https://github.com/narspt/XLXEcho) standalone local peer rather than assuming the reflector has an equivalent built-in feature. Initial source-review pin: [8a54cce](https://github.com/narspt/XLXEcho/tree/8a54cce758cc81ce593822142a32429b07740193). On 2026-12-27 XLX153 successfully fetched, compiled and installed this exact revision; see [Testing](TESTING.md) for the binary checksum. Echo peer activation verified; operator-confirmed D-STAR playback passed on 2026-12-29. Source declares GPL-3.0-or-later; preserve notices and review license requirements before redistribution.

Upstream uses a single C file, built with gcc. The established fleet configuration is:

- Candidate binary: `/xlxd/xlxecho`
- Candidate foreground invocation: `/xlxd/xlxecho ECHO 127.0.0.1`
- Interlink entry: `ECHO 127.0.0.1 E` in `/xlxd/xlxd.interlink` (or the selected configured path).
- Separate `xlxecho.service`, starting after and lifecycle-coupled to `xlxd.service`, with supervised restart and boot enablement. Validate dependency semantics, startup ordering and recovery on the exact XLXD service version; use least privilege where possible.
- Reserve E for testing, avoiding conflicting peer assignments or recurring links. Do not silently overwrite existing interlink entries.

## Working fleet reference: XLX839

Read-only inspection on 2026-12-27 confirmed both XLXD and XLXEcho active and enabled. The operator reports a working Echo installation; the inspection verified running processes and configuration, not a new live audio test.

| Item | Observed |
| --- | --- |
| Interlink | `ECHO 127.0.0.1 E` |
| XLXD socket | Assigned private interface IPv4:10002/UDP |
| XLXEcho socket | 127.0.0.1:10002/UDP |
| Echo process | Running as root, about 14 days uptime |
| Binary | /xlxd/xlxecho, 16,976 bytes |
| SHA-256 | `86370fd808b1df180f074a1f37906719a4c280d015392213d82abb767b4bc672` (reference artifact only) |
| XLXD service | Legacy SysV wrapper via /etc/init.d/xlxd, Type=forking, systemd MainPID=0 |

Observed XLX839 Echo unit (reference, not yet validated on the pilot):

```ini
[Unit]
Description=XLXEcho Service
After=xlxd.service
BindsTo=xlxd.service

[Service]
ExecStart=/xlxd/xlxecho ECHO 127.0.0.1
Restart=always
User=root
WorkingDirectory=/xlxd
StandardOutput=append:/var/log/xlxecho.log
StandardError=append:/var/log/xlxecho.log

[Install]
WantedBy=multi-user.target xlxd.service
```

Use the dependency and binding pattern as the starting point on XLX153, which will have the upstream native systemd XLXD service instead of the SysV wrapper. Test restart ordering and boot recovery rather than assume identical behavior; review least privilege, restart delay and logging/rotation before finalizing the unit. The reference binary checksum is not a required match for a fresh Debian 13 build; its source provenance was not established by this inspection. No XLX839 changes were made, and private addresses and process identifiers are omitted here.

## Important: shared port binding

The pinned [XLXEcho source](https://github.com/narspt/XLXEcho/blob/8a54cce758cc81ce593822142a32429b07740193/xlxecho.c) binds UDP 10002 to the supplied listen address. The pinned XLXD 2.7.2 [UDP socket code](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/src/cudpsocket.cpp) binds sockets to the configured reflector listen address without an evident reuse option. A wildcard reflector bind (`LISTEN_IP=0.0.0.0`) can conflict with Echo's loopback socket. Review this at Step 7 before starting either service. Test binding XLXD to the actual local interface IPv4 address (the private NIC address on NATed cloud instances, not the public NAT address) and Echo to loopback; check protocol and CallingHome behavior before accepting that layout. No additional public firewall port is required for local Echo.

XLXEcho advertises XLX protocol version 2.5.0 and handles 27/45-byte DV frames. Do not infer M17 or P25 codec echo support from normal XLXD support; test each intended mode separately. Keep the standard D-Star echo test as the first gate.

## Pilot service adaptation (verified initial startup)

Keep the verified XLX839 lifecycle pattern (`After`, `BindsTo`, `WantedBy` for both multi-user.target and xlxd.service), but test a dedicated dynamic user (`DynamicUser=yes`, `User=xlxecho`), journal logging and five-second restart delay. The reviewed program only binds an unprivileged UDP port and uses in-memory recording, so root and a writable log file are unnecessary. This is a tested initial-startup hardening adaptation, not a change to the XLX839 reference. Start and confirm the loopback listener before adding the single pilot interlink entry; live reload runs every 30 seconds and peer retry every 5 seconds in the pinned XLXD source. Verify peer in the XML report and logs, then enable the service if successful. No additional public port is needed.

### Tested XLX153 unit

```ini
[Unit]
Description=XLXEcho Service
After=xlxd.service
BindsTo=xlxd.service

[Service]
Type=simple
ExecStart=/xlxd/xlxecho ECHO 127.0.0.1
Restart=always
RestartSec=5
User=xlxecho
DynamicUser=yes
NoNewPrivileges=yes
WorkingDirectory=/xlxd
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target xlxd.service
```

On 2026-12-27, unit verification and startup succeeded. Process ran with a numeric non-root dynamic UID, both UDP 10002 bindings were confirmed, and XLXD connected to the ECHO peer on E after live interlink reload. Logs show connect packet, acknowledgement, peer and client registration; XML reports ECHO, loopback, linked module E, XLX. Both services were enabled and active; no failed systemd units were listed. Dashboard XML/peer verification, controlled XLXD restart and full reboot subsequently passed; Echo automatically restarted and reconnected exclusively on E, and the Module F link also recovered. On 2026-12-29, the operator confirmed an external D-STAR hotspot linked to Module E and heard the recorded playback following directory recovery and hotspot refresh. This is end-to-end operator-confirmed audio evidence, not an independent recording or protocol trace.

## Acceptance tests

- Verify exact source revision, build and service configuration.
- Verify separate XLXD and Echo UDP 10002 bindings, with Echo only on loopback.
- Verify local ECHO peer on Module E in logs and dashboard1.
- Connect an approved D-Star client to E, transmit a brief test, and verify recorded audio playback.
- Verify intended additional modes individually, recording limitations rather than promising unsupported codec behavior.
- Ensure other modules and interlinks behave normally; verify service restart, restart of XLXD, and reboot.
- Confirm disabling Echo or overriding its module is handled safely.
- Compare any future native echo implementation separately before changing the established architecture.
