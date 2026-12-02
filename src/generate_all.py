"""
Orchestrates synthetic dataset generation in dependency order.

By default, existing CSVs in data/raw/ are preserved so that downstream
generators (sessions, product_events, transactions) remain consistent with
committed reference datasets. Pass --force to regenerate all files.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
SRC_DIR = Path(__file__).resolve().parent

# Ordered by foreign-key / input dependencies
PIPELINE_STEPS: list[tuple[str, str]] = [
    ("generate_users.py", "users.csv"),
    ("generate_sessions.py", "sessions.csv"),
    ("generate_subscriptions.py", "subscriptions.csv"),
    ("generate_marketing.py", "marketing_campaigns.csv"),
    ("generate_support.py", "support_tickets.csv"),
    ("generate_events.py", "product_events.csv"),
    ("generate_transactions.py", "transactions.csv"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate missing (or all) synthetic SaaS CSV datasets."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate all CSVs even if they already exist in data/raw/.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned actions without executing generator scripts.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Data directory: {DATA_DIR}")
    for script_name, output_name in PIPELINE_STEPS:
        script_path = SRC_DIR / script_name
        output_path = DATA_DIR / output_name

        if not script_path.exists():
            print(f"[ERROR] Missing generator script: {script_path}", file=sys.stderr)
            return 1

        if output_path.exists() and not args.force:
            size_mb = output_path.stat().st_size / (1024 * 1024)
            print(f"[SKIP] {output_name} already exists ({size_mb:.2f} MB). Use --force to overwrite.")
            continue

        if args.dry_run:
            print(f"[DRY-RUN] Would run {script_name} -> {output_path}")
            continue

        print(f"\n[RUN] Executing {script_name} -> {output_name} ...", flush=True)
        subprocess.run([sys.executable, "-u", str(script_path)], check=True, cwd=str(BASE_DIR))

    print("\nDataset generation pipeline finished.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
