# HTTPS for dashboard1 — proposed Step 9B

Requested for the XLX153 pilot on 2026-12-27. This is a planned feature, not a completed certificate installation. Make HTTPS configurable in the revised installer, using the operator-provided public FQDN and ACME contact email rather than hard-coded values. Require explicit agreement to the ACME terms; do not commit personal contact details, credentials, private keys or certificate account material.

## Prerequisites

- Step 9A complete: working Apache virtual host and dashboard1 over HTTP, with matching ServerName and successful Apache configuration test.
- Public DNS A and any published AAAA record resolve to the intended server, and the HTTP virtual host is externally reachable.
- Inbound TCP 80 reachable for HTTP-01 validation and future renewals, inbound TCP 443 for HTTPS, outbound TCP 443 for ACME. Check host and cloud firewalls; never silently change them.
- Back up Apache configuration before Certbot changes it.

## Proposed implementation

Use Debian packages `certbot` and `python3-certbot-apache`. Verify availability via APT before installing. Use the Apache plugin to request and configure a Let's Encrypt certificate for the explicitly selected FQDN, after DNS and HTTP validation. Offer an HTTP-to-HTTPS redirect, recommended for normal public dashboard use, but verify that monitors and dashboard integrations continue to work before enforcing it. Do not automatically add unrelated domain names or issue duplicate certificates on reruns. Keep existing HTTP service recoverable if issuance fails; record HTTPS as incomplete and allow a controlled retry.

Certbot's renewal mechanism and Apache configuration must be checked rather than assumed. Do not weaken certificate permissions or TLS verification. Retain TCP 80 for HTTP-01 even if redirecting visitors to HTTPS.

## Acceptance (pending)

- Apache config test succeeds before and after certificate installation.
- Certificate subject alternative name matches configured FQDN; trusted chain and expiry verified externally without bypassing certificate verification.
- Dashboard1 works over HTTPS, including XML-backed data and monitoring clients.
- Confirm HTTP redirect behavior if selected.
- Verify the Certbot renewal timer/schedule and run `certbot renew --dry-run`.
- Verify HTTPS after reboot and document safe retry and renewal failure handling.

The certificate affects web traffic only; reflector UDP protocols are unaffected by enabling dashboard TLS.

## References

- [Debian trixie Apache plugin](https://packages.debian.org/trixie/python3-certbot-apache)
- [Let's Encrypt HTTP-01 challenge](https://letsencrypt.org/docs/challenge-types/)
- [Let's Encrypt integration guidance](https://letsencrypt.org/docs/integration-guide/)
- [Certbot](https://certbot.eff.org/)
