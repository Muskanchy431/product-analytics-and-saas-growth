"""
Loads the SaaS Analytics CSV datasets into PostgreSQL in foreign-key order.

Supports either psycopg (v3) / psycopg2 or the `psql` CLI tool.
Defaults target the exact database expected by SaaS_Analytics_Dashboards.pbit:
  Database: "Product Analytics (SaaS)"
  Host:     localhost
  Port:     5432
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
SCHEMA_FILE = BASE_DIR / "sql queries" / "01_schema.sql"

DEFAULT_DB = "Product Analytics (SaaS)"

# Ordered to satisfy FOREIGN KEY constraints
LOAD_ORDER: list[tuple[str, str]] = [
    ("users", "users.csv"),
    ("sessions", "sessions.csv"),
    ("subscriptions", "subscriptions.csv"),
    ("marketing_campaigns", "marketing_campaigns.csv"),
    ("support_tickets", "support_tickets.csv"),
    ("product_events", "product_events.csv"),
    ("transactions", "transactions.csv"),
]


def load_dotenv_if_present() -> None:
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create schema and load CSV files into PostgreSQL."
    )
    parser.add_argument("--host", default=os.environ.get("PGHOST", "localhost"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PGPORT", "5432")))
    parser.add_argument("--user", default=os.environ.get("PGUSER", "postgres"))
    parser.add_argument("--password", default=os.environ.get("PGPASSWORD", ""))
    parser.add_argument("--database", default=os.environ.get("PGDATABASE", DEFAULT_DB))
    parser.add_argument(
        "--create-db",
        action="store_true",
        help="Create the target database if it does not already exist.",
    )
    parser.add_argument(
        "--truncate",
        action="store_true",
        help="Truncate all target tables before loading CSVs.",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Verify required CSVs and schema file exist without connecting to PostgreSQL.",
    )
    return parser.parse_args()


def verify_inputs() -> list[Path]:
    missing: list[Path] = []
    if not SCHEMA_FILE.exists():
        missing.append(SCHEMA_FILE)
    for _, csv_name in LOAD_ORDER:
        p = DATA_DIR / csv_name
        if not p.exists():
            missing.append(p)
    return missing


def try_load_with_psycopg(args: argparse.Namespace) -> bool:
    driver = None
    try:
        import psycopg  # type: ignore

        driver = ("psycopg3", psycopg)
    except ImportError:
        try:
            import psycopg2  # type: ignore

            driver = ("psycopg2", psycopg2)
        except ImportError:
            return False

    name, mod = driver
    print(f"Using Python driver: {name}")

    if args.create_db:
        conn_kwargs = dict(
            host=args.host,
            port=args.port,
            user=args.user,
            password=args.password,
            dbname="postgres",
        )
        conn = mod.connect(**conn_kwargs)
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (args.database,))
            if cur.fetchone() is None:
                safe_db = args.database.replace('"', '""')
                cur.execute(f'CREATE DATABASE "{safe_db}"')
                print(f'Created database "{args.database}".')
            else:
                print(f'Database "{args.database}" already exists.')
        conn.close()

    conn = mod.connect(
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password,
        dbname=args.database,
    )
    try:
        schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")
        with conn.cursor() as cur:
            cur.execute(schema_sql)
            if args.truncate:
                cur.execute(
                    "TRUNCATE TABLE transactions, product_events, support_tickets, "
                    "marketing_campaigns, subscriptions, sessions, users CASCADE;"
                )
        conn.commit()

        for table, csv_name in LOAD_ORDER:
            csv_path = DATA_DIR / csv_name
            print(f"Loading {csv_name} -> {table} ...")
            copy_sql = f"COPY {table} FROM STDIN WITH (FORMAT csv, HEADER true)"
            with conn.cursor() as cur:
                if name == "psycopg3":
                    with open(csv_path, "rb") as f:
                        with cur.copy(copy_sql) as copy:
                            while chunk := f.read(1024 * 1024):
                                copy.write(chunk)
                else:
                    with open(csv_path, "r", encoding="utf-8") as f:
                        cur.copy_expert(copy_sql, f)
            conn.commit()
    finally:
        conn.close()

    print("All 7 tables loaded successfully into PostgreSQL.")
    return True


def load_with_psql(args: argparse.Namespace) -> int:
    psql = shutil.which("psql")
    if not psql:
        print(
            "[ERROR] Neither psycopg/psycopg2 nor `psql` CLI was found.\n"
            "Install PostgreSQL client tools or run: pip install psycopg2-binary",
            file=sys.stderr,
        )
        return 1

    env = os.environ.copy()
    if args.password:
        env["PGPASSWORD"] = args.password

    base_cmd = [psql, "-h", args.host, "-p", str(args.port), "-U", args.user, "-v", "ON_ERROR_STOP=1"]

    if args.create_db:
        check_cmd = base_cmd + ["-d", "postgres", "-tAc", f"SELECT 1 FROM pg_database WHERE datname = '{args.database.replace(chr(39), chr(39)*2)}'"]
        res = subprocess.run(check_cmd, env=env, capture_output=True, text=True, check=True)
        if res.stdout.strip() != "1":
            safe_db = args.database.replace('"', '""')
            subprocess.run(base_cmd + ["-d", "postgres", "-c", f'CREATE DATABASE "{safe_db}"'], env=env, check=True)

    subprocess.run(base_cmd + ["-d", args.database, "-f", str(SCHEMA_FILE)], env=env, check=True)

    if args.truncate:
        subprocess.run(
            base_cmd + ["-d", args.database, "-c",
                        "TRUNCATE TABLE transactions, product_events, support_tickets, marketing_campaigns, subscriptions, sessions, users CASCADE;"],
            env=env,
            check=True,
        )

    for table, csv_name in LOAD_ORDER:
        csv_path = (DATA_DIR / csv_name).as_posix()
        print(f"Loading {csv_name} -> {table} via psql \\copy ...")
        cmd = base_cmd + [
            "-d",
            args.database,
            "-c",
            f"\\copy {table} FROM '{csv_path}' WITH (FORMAT csv, HEADER true)",
        ]
        subprocess.run(cmd, env=env, check=True)

    print("All 7 tables loaded successfully via psql.")
    return 0


def main() -> int:
    load_dotenv_if_present()
    args = parse_args()
    missing = verify_inputs()
    if missing:
        print("[ERROR] Missing required files:", file=sys.stderr)
        for p in missing:
            print(f"  - {p}", file=sys.stderr)
        print("\nRun `python src/generate_all.py` first to generate missing CSVs.", file=sys.stderr)
        return 1

    if args.check_only:
        print("All required schema and CSV files are present.")
        return 0

    if try_load_with_psycopg(args):
        return 0
    return load_with_psql(args)


if __name__ == "__main__":
    raise SystemExit(main())
