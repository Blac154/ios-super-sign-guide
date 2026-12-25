#!/usr/bin/env python3
"""Batch-check iOS provisioning profile (.mobileprovision) expiry.

Usage:
    python3 profile_expiry.py profile1.mobileprovision [profile2 ...]
    python3 profile_expiry.py --days 30 ./profiles/

Prints name, App ID, device count, expiry date and days remaining.
Exits 1 if any profile is expired or expires within --days (default 30),
so it can run in CI / cron as an early-warning check. No dependencies.
"""
import argparse
import plistlib
import sys
from datetime import datetime, timezone
from pathlib import Path


def parse_profile(path: Path) -> dict:
    data = path.read_bytes()
    start = data.find(b"<?xml")
    end = data.rfind(b"</plist>")
    if start < 0 or end < 0:
        raise ValueError("no embedded plist found (not a .mobileprovision?)")
    return plistlib.loads(data[start:end + len(b"</plist>")])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", help=".mobileprovision files or folders")
    ap.add_argument("--days", type=int, default=30,
                    help="warn if expiring within this many days (default 30)")
    args = ap.parse_args()

    files: list[Path] = []
    for p in map(Path, args.paths):
        files += sorted(p.rglob("*.mobileprovision")) if p.is_dir() else [p]
    if not files:
        print("no .mobileprovision files found", file=sys.stderr)
        return 2

    now = datetime.now(timezone.utc)
    bad = 0
    for f in files:
        try:
            prof = parse_profile(f)
        except Exception as e:  # noqa: BLE001 - report and continue batch
            print(f"[ERROR] {f.name}: {e}")
            bad += 1
            continue
        expiry = prof.get("ExpirationDate")
        if expiry is not None and expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        days = (expiry - now).days if expiry else None
        devices = len(prof.get("ProvisionedDevices") or [])
        app_id = (prof.get("Entitlements") or {}).get("application-identifier", "?")
        status = "OK"
        if days is None or days < 0:
            status, bad = "EXPIRED", bad + 1
        elif days <= args.days:
            status, bad = f"EXPIRING<={args.days}d", bad + 1
        print(f"[{status}] {prof.get('Name', f.name)} | AppID {app_id} | "
              f"devices {devices} | expires {expiry:%Y-%m-%d} ({days} days left)"
              if expiry else f"[{status}] {f.name}: no ExpirationDate")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
