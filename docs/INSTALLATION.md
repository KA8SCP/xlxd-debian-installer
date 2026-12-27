# Staged clean installation

**Work in progress. Stages 1, 2A, 2B and 3 have been performed on the pilot.** Do not execute the old automated installer for this workflow. Later stages will be documented as they are validated.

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

Expected: 2 GiB swap active, mode 0600, and a valid fstab. The pilot's fstab check reported zero errors and one warning concerning the regular-file swap source; this warning was reviewed with swap active. If there is a genuine error, stop and inspect the backup and new entry before rebooting. Reboot verification is still pending. A 2 GiB swapfile is a pilot choice; it is not a universal requirement.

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

Review the upgrade prompt and any restart request. Do not automatically reboot; coordinate a reboot if needed and repeat the baseline checks, including swap. On 2026-12-27, all configured package indexes refreshed successfully. There were zero upgrades, installs, removals or held-back upgrades; package checks returned without errors, no reboot-required flag was present, and no failed units were listed. Swap remained active. Reboot persistence is still pending.

## Step 3 — Build prerequisites (verified)

Review the pinned upstream [installation instructions](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/README.md#installation) and [reflector makefile](https://github.com/MW0MWZ/xlxd/blob/f1169095d2b6358179ef953b58876b20b23d1d7f/src/makefile). The reflector makefile uses g++, C++11 and pthreads without a separate third-party link-library flag. Begin with git, ca-certificates and build-essential; defer Apache/PHP and optional AMBEd-specific dependencies until their respective stages. Review the APT transaction before installing and record installed versions. The pilot installed git, ca-certificates and build-essential after reviewing the APT transaction. Verified GCC/G++ 14.2.0, Git 2.47.3 and GNU Make 4.4.1; package checks were clean and no failed systemd units were present. See [Testing](TESTING.md) for exact package versions. No build has yet been attempted.

## Step 4 — Source retrieval (next; pending)

Retrieve MW0MWZ/xlxd at the pinned 2.7.2 commit and verify the checked-out revision. Do not build or install until source provenance and nominal version are confirmed.

## Step 8B — Echo/parrot (planned)

Once the version-specific XLXD network binding and service have been designed and tested, follow the [Echo plan](ECHO.md) for the local XLXEcho peer. Module E is the default for new installs. Review the shared UDP 10002 socket before choosing the reflector's INI listen address at Step 7. Do not add a second public listener for Echo.

## Step 9B — HTTPS (planned)

After the Apache dashboard1 HTTP virtual host works, follow the [HTTPS plan](HTTPS.md) to obtain a trusted certificate and verify automatic renewal. HTTPS is requested for the XLX153 pilot and will be a configurable installer feature.

## Later stages

The [development plan](DEVELOPMENT.md) defines the remaining gates. Version-specific service paths are tracked in [Compatibility](COMPATIBILITY.md). Exact dependency, build and installation commands will be added only after stage-by-stage validation.
