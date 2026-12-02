"""
Runs the 24 business queries from `sql queries/Product Analysis (SaaS).sql`
locally against the CSV files in `data/raw/` using DuckDB — no PostgreSQL
server required.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
SQL_FILE = BASE_DIR / "sql queries" / "Product Analysis (SaaS).sql"

TABLES = [
    "users",
    "sessions",
    "product_events",
    "subscriptions",
    "transactions",
    "marketing_campaigns",
    "support_tickets",
]


def parse_queries(sql_text: str) -> list[tuple[str, str]]:
    """Extract Q1..Q24 titles and SQL statements from Product Analysis (SaaS).sql."""
    # Split into statements on semicolons, keeping preceding `-- Q<n>. ...` header comment
    raw_chunks = sql_text.split(";")
    queries: list[tuple[str, str]] = []
    for chunk in raw_chunks:
        lines = chunk.splitlines()
        title_lines = [
            line.strip().lstrip("-").strip()
            for line in lines
            if re.match(r"^\s*--\s*Q\d+\.", line)
        ]
        sql_lines = [line for line in lines if not line.strip().startswith("--")]
        stmt = "\n".join(sql_lines).strip()
        if not stmt:
            continue
        if re.match(r"^\s*CREATE\s+TABLE\b", stmt, flags=re.IGNORECASE):
            continue
        title = title_lines[-1] if title_lines else f"Query {len(queries) + 1}"
        queries.append((title, stmt))
    return queries


def adapt_pg_for_duckdb(sql: str) -> str:
    """Adjust minor PostgreSQL syntax differences for DuckDB compatibility if needed."""
    # DuckDB supports DATE_TRUNC('month', ...)::DATE, ::NUMERIC, FILTER(WHERE ...), LAG() OVER (...)
    return sql


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Execute all 24 SaaS analytics SQL queries locally via DuckDB."
    )
    parser.add_argument(
        "--query",
        help="Optional query prefix to run a single query (e.g. Q14).",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=15,
        help="Maximum rows to print per query (default: 15).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        import duckdb  # type: ignore
    except ImportError as exc:
        print(
            f"[ERROR] DuckDB is required for local SQL execution: {exc}\n"
            "Install with: python -m pip install duckdb",
            file=sys.stderr,
        )
        return 1

    missing = [t for t in TABLES if not (DATA_DIR / f"{t}.csv").exists()]
    if missing:
        print(
            f"[ERROR] Missing CSV files in {DATA_DIR}: {missing}\n"
            "Run `python src/generate_all.py` first.",
            file=sys.stderr,
        )
        return 1

    sql_text = SQL_FILE.read_text(encoding="utf-8")
    queries = parse_queries(sql_text)
    if args.query:
        prefix = args.query.strip().upper()
        queries = [(t, q) for t, q in queries if t.upper().startswith(prefix + ".")]
        if not queries:
            print(f"[ERROR] No query found matching {args.query}", file=sys.stderr)
            return 1

    con = duckdb.connect(database=":memory:")
    for table in TABLES:
        csv_path = (DATA_DIR / f"{table}.csv").as_posix()
        con.execute(
            f"CREATE VIEW {table} AS SELECT * FROM read_csv_auto('{csv_path}', header=true);"
        )

    print(f"Connected to DuckDB {duckdb.__version__}. Registered {len(TABLES)} CSV views.")
    print(f"Running {len(queries)} queries from {SQL_FILE.name}...\n")

    for title, stmt in queries:
        adapted = adapt_pg_for_duckdb(stmt)
        rel = con.execute(adapted)
        cols = [d[0] for d in rel.description]
        rows = rel.fetchall()
        print("=" * 72)
        print(f"{title}  (rows: {len(rows)})")
        print("-" * 72)
        print(" | ".join(cols))
        for row in rows[: args.max_rows]:
            print(" | ".join(str(v) for v in row))
        if len(rows) > args.max_rows:
            print(f"... ({len(rows) - args.max_rows} more rows)")
        print()

    con.close()
    print(f"Completed {len(queries)}/{len(queries)} SQL queries successfully via DuckDB.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
