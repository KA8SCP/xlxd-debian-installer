# Compatibility and upstream changes

Target upstream: [MW0MWZ/xlxd](https://github.com/MW0MWZ/xlxd), not simply a repository substitution in the old installer.

| Platform | XLXD | Current evidence |
| --- | --- | --- |
| Debian 13 x86-64 | 2.7.2 | OS baseline and swap only; XLXD untested |
| Debian 13 x86-64 | 2.8.x | Source changes identified; installation untested |
| Debian 12 x86-64 | 2.7.x / 2.8.x | Not tested |
| Other architectures/distributions | 2.7.x / 2.8.x | Not tested |

## Version-specific implementation checkpoints

| Area | 2.7.2 test candidate | 2.8.x planned review |
| --- | --- | --- |
| Configuration | INI configuration; use upstream template | Recheck against exact selected revision |
| Service command | `/xlxd/xlxd /xlxd/xlxd.ini` for proposed install layout | Recheck shipped systemd unit and arguments |
| Service identity | Review root-based service and G3 raw ICMP requirements | Upstream introduces unprivileged `xlxd` service user; review capabilities and permissions |
| PID file | `/var/log/xlxd.pid` | `/run/xlxd/xlxd.pid` |
| XML report | `/var/log/xlxd.xml` | `/run/xlxd/xlxd.xml` |
| Dashboard | dashboard1 (2.4.7 in candidate source), XML path must match | Validate path, web-user read access and recreation on reboot |
| Runtime directory | Legacy log-path arrangement | Review `RuntimeDirectory`, ownership, service unit and permissions |

The values above are source-review checkpoints, not successful test results; use the actual selected commit and any corresponding build/configuration options. Avoid carrying old daemon invocation, source edits, service permissions or dashboard settings forward blindly.

## Source references

- [2.7.0 source change](https://github.com/MW0MWZ/xlxd/commit/caf910d10aa7e41fdfd0473f94a968fcbeafead1).
- [Pinned 2.7.2 test candidate](https://github.com/MW0MWZ/xlxd/tree/f1169095d2b6358179ef953b58876b20b23d1d7f).
- [Later access-list, JSON and build hardening](https://github.com/MW0MWZ/xlxd/commit/fd87a94c1005fd9eec08b8329194649927909ee6) — review before selecting a production pin.
- [2.8.0 privilege/runtime changes](https://github.com/MW0MWZ/xlxd/commit/f0a7c69fa25bb2ed150051d8a7451eb0a5c46271) — separate validation track.

The proposed 2.7.2 INI configuration must be based on the pinned upstream template, with reflector identity intentionally set. Review network bindings, keep the JSON feed disabled unless explicitly needed, and use loopback for a local transcoder. AMBEd installation is optional and requires its own validation. Never expose private cloud addresses in public directory advertisements; verify the CallingHome configuration independently.

We will record actual compiler, PHP, dependency, daemon and dashboard versions once installed.
