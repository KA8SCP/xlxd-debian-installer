# Staged clean installation

**Work in progress. Only stages 1 and 2A have been performed on the pilot.** Do not execute the old automated installer for this workflow. Later stages will be documented as they are validated.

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

## Step 2B — Package updates (next; not yet performed)

On the clean pilot, review available package upgrades, then update in a controlled session. These commands are proposed for the next stage, not yet validated on XLX153.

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

Review the upgrade prompt and any restart request. Do not automatically reboot; coordinate a reboot if needed and repeat the baseline checks, including swap. Stop here pending review before installing build dependencies.

## Later stages

The [development plan](DEVELOPMENT.md) defines the remaining gates. Version-specific service paths are tracked in [Compatibility](COMPATIBILITY.md). Exact dependency, build and installation commands will be added only after stage-by-stage validation.
