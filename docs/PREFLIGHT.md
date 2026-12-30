# Step 12A — read-only installer preflight

Development candidate only. **This is not an installer and cannot install or upgrade XLXD.**
Run on a separate clean Debian 13 x86-64 VM, not on XLX153 or an existing fleet reflector.

```bash
sudo python3 installer/xlxd-preflight.py --check
sudo python3 installer/xlxd-preflight.py --plan
```

The checks inspect OS, architecture, root access, expected paths, existing systemd services,
processes, occupied standard ports, assigned IPv4, memory, swap and available disk. They deliberately
reject an existing web server or reflector. They do not prove public reachability, DNS correctness,
package health, or clean-host status outside the inspected paths. The 5 GiB disk reserve is a
conservative development choice, not a measured minimum. An interactive plan is not saved to disk.

The plan selects a callsign, public dashboard hostname, assigned non-loopback IPv4,
public support email, separate Certbot contact, optional HTTPS (default yes), CallingHome
registration mode (default deferred), country/comment, and optional XLX interlink file. Echo
defaults to exclusive Module E, can be disabled or moved, and uses its own loopback socket.
On a VM with at most 1 GiB RAM and no swap, the default proposal is 2 GiB persistent swap.
The tool rejects conflicting Echo assignments, duplicate or self peers, and unsupported
interlink records rather than silently discarding them. The import preview does not modify files.
The plan pins both source revisions, selects dashboard1 and one build job, leaves JSON disabled
and the public IPv4 override blank. No secret is requested in this phase; the Certbot email is
not included in the summary.

Before applying in a future stage, check public A/AAAA records and matching cloud addresses,
retired DNS aliases (particularly reused static IPs), expected cloud firewall rules, and peer
authorization. The future registration workflow must import the exact old key securely before
enabling CallingHome for a rebuilt reflector, or obtain explicit confirmation of a new identity.
HTTP 200 alone does not establish acceptance; check the upstream application response and directory.
Do not publish plan output or secret material in GitHub issues.

## Local tests

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Eight local unit tests passed (input validation, Echo defaults, interlink conflicts,
unsupported OS and existing-install refusal). CLI help and non-root refusal were also checked.
The real root/systemd preflight and full interactive workflow still need a freshly provisioned
Debian 13 test VM.

## Next implementation gates

1. Step 12B: guarded OS/swap preparation, dependencies, pinned source and build verification.
2. Step 12C: version-specific install, native systemd, permissions and Echo lifecycle.
3. Step 12D: dashboard1, protected registration, Certbot and CallingHome acceptance.
4. Step 12E: independent fresh-VM install, failure/rerun testing, reboot, and protocol acceptance.

No existing reflector changes, upgrade implementation, release tag or merge to master.
