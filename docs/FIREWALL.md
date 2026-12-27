# Firewall requirements and exposure policy

Reference: [MW0MWZ/xlxd 2.7.2 — Firewall Settings](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/README.md#firewall-settings).

The following is the upstream inbound port inventory, not a mandate to expose every listed port. Configure the cloud firewall/security group and any host firewall consistently; stateful firewalls normally allow return traffic. Confirm IPv4/IPv6 policy independently. The installer should not silently open ports or change an existing firewall.

| Port | Transport | Function | Recommended exposure |
| --- | --- | --- | --- |
| 22 | TCP | SSH | Trusted administrator source addresses only |
| 80 | TCP | Dashboard HTTP / ACME HTTP-01 | Public if intended; required inbound for planned HTTP-01, including renewals |
| 443 | TCP | Dashboard HTTPS | Required for HTTPS-enabled dashboard |
| 8080 | TCP | RepNet | Optional; only if enabled and needed |
| 10001 | UDP | JSON monitor feed | Closed by default; restrict to authorized monitor/VPN if enabled |
| 10002 | UDP | XLX interlink | As required by peering policy |
| 17000 | UDP | M17 | Only if supported and enabled |
| 42000 | UDP | YSF | Only if needed |
| 30001 | UDP | DExtra | As required |
| 20001 | UDP | DPlus | As required |
| 30051 | UDP | DCS | As required |
| 8880 | UDP | DMR+ | Only if needed |
| 62030 | UDP | MMDVM | Only if needed |
| 10100 | UDP | AMBE controller | Remote transcoder only; restrict peer addresses |
| 10101–10199 | UDP | AMBE transcoding | Remote transcoder only; restrict peer addresses |
| 12345–12346 | UDP | Icom Terminal | If G3/terminal service required |
| 40000 | UDP | Icom Terminal DV | If G3/terminal service required |
| 21110 | UDP | Yaesu IMRS | Only if needed |

The bundled dashboard reads XML, not the UDP JSON feed. The JSON feed is off by default; for an authorized remote monitor, review the upstream authentication guidance and use a VPN/tunnel because its key and data travel in plaintext. Local monitor and transcoder traffic need no public ingress. Do not assume NXDN/P25 peer-specific ports are universal inbound requirements; check the actual upstream revision and peering configuration.

For Certbot HTTP-01, retain public inbound TCP 80 and allow outbound TCP 443 for ACME; public TCP 443 serves HTTPS. Verify public A/AAAA records before requesting a certificate. See [HTTPS](HTTPS.md).

## XLX153 pilot

The operator reported configuring cloud firewall entries based on MW0MWZ's port reference. Screenshots were reviewed for coverage, but this does not establish that a service is listening, that DNS is correct, that a port is reachable, or that exposure is suitably restricted. Before live use, narrow SSH and remove or restrict unused optional ports (particularly JSON and AMBE).

## Acceptance checks (pending)

- Compare enabled protocols against cloud and host rules.
- Check listeners with `ss -lntup` after XLXD starts.
- Verify public DNS independently of the VM's local name resolution.
- Test approved services and actual protocol connections from an authorized remote client. Generic UDP port probes alone are not proof of functionality.
- Validate links and two-way audio separately for each enabled mode, then recheck following restart.
