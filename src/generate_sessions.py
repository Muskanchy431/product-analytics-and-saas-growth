import csv
import random
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd


# =========================================================
# 1. Configuration
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "raw" / "users.csv"
OUTPUT_DIR = BASE_DIR / "data" / "raw"
OUTPUT_FILE = OUTPUT_DIR / "sessions.csv"

END_DATE = pd.Timestamp("2026-08-31")

random.seed(42)
np.random.seed(42)


# =========================================================
# 2. Load users.csv
# =========================================================

print("Loading users.csv...")

users = pd.read_csv(INPUT_FILE)

users["signup_date"] = pd.to_datetime(users["signup_date"])

print(f"Users loaded: {len(users):,}")


# =========================================================
# 3. Validate input
# =========================================================

required_columns = [
    "user_id",
    "signup_date",
    "device_type",
    "account_status"
]

missing_columns = [
    col for col in required_columns
    if col not in users.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns in users.csv: {missing_columns}"
    )

if not users["user_id"].is_unique:
    raise ValueError("user_id contains duplicates.")

if users["signup_date"].isna().any():
    raise ValueError("signup_date contains missing values.")


# =========================================================
# 4. Generate & stream sessions to CSV (low-memory)
# =========================================================

print("Generating and streaming sessions.csv...")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
if OUTPUT_FILE.exists():
    OUTPUT_FILE.unlink()

HOUR_POPULATION = list(range(6, 24))
HOUR_WEIGHTS = [
    1, 1, 2, 3, 4, 5,
    6, 7, 8, 9, 10, 9,
    8, 8, 9, 10, 8, 6
]
END_DATE_PY = END_DATE.to_pydatetime().date()

total_sessions = 0
unique_session_users = 0
total_duration = 0
total_pages = 0
status_stats: dict[str, list] = {}
sample_rows: list[list] = []

session_id = 1
users_processed = 0

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "session_id",
        "user_id",
        "session_date",
        "session_start",
        "session_duration_minutes",
        "pages_viewed",
        "device_type",
    ])

    batch_rows: list[list] = []

    for row in users.itertuples(index=False):
        user_id = row.user_id
        signup_date = row.signup_date
        signup_dt = signup_date.to_pydatetime()
        signup_d = signup_dt.date()
        account_status = row.account_status
        device_type = row.device_type

        lifetime_days = (END_DATE - signup_date).days
        if lifetime_days < 0:
            users_processed += 1
            continue

        lifetime_months = max(0.5, lifetime_days / 30)

        if account_status == "Active":
            sessions_per_month = 3.0
        elif account_status == "Inactive":
            sessions_per_month = 1.0
        elif account_status == "Churned":
            sessions_per_month = 1.5
        else:
            sessions_per_month = 1.5

        activity_factor = np.random.lognormal(mean=0, sigma=0.35)
        expected_sessions = lifetime_months * sessions_per_month * activity_factor

        n_sessions = np.random.poisson(max(1, expected_sessions))
        n_sessions = max(1, n_sessions)

        unique_session_users += 1
        st = status_stats.setdefault(account_status, [0, 0, 0])  # [sessions, unique_users, sum_duration]
        st[1] += 1

        for _ in range(n_sessions):
            if lifetime_days == 0:
                session_date = signup_dt
            else:
                days_after_signup = random.randint(0, lifetime_days)
                session_date = signup_dt + timedelta(days=days_after_signup)

            hour = random.choices(
                population=HOUR_POPULATION,
                weights=HOUR_WEIGHTS,
                k=1
            )[0]
            minute = random.randint(0, 59)
            second = random.randint(0, 59)

            session_start = session_date + timedelta(
                hours=hour,
                minutes=minute,
                seconds=second
            )

            if account_status == "Active":
                duration = np.random.gamma(shape=2.2, scale=8)
            elif account_status == "Inactive":
                duration = np.random.gamma(shape=1.7, scale=6)
            elif account_status == "Churned":
                duration = np.random.gamma(shape=1.8, scale=6)
            else:
                duration = np.random.gamma(shape=2.0, scale=7)

            session_duration = int(max(1, min(duration, 120)))

            expected_pages = max(1, session_duration / 5)
            pages_viewed = int(np.random.poisson(expected_pages))
            pages_viewed = max(1, min(pages_viewed, 40))

            s_date = session_start.date()
            if s_date < signup_d:
                raise ValueError("Some sessions occur before user signup.")
            if s_date > END_DATE_PY:
                raise ValueError("Some sessions occur after END_DATE.")
            if session_duration <= 0:
                raise ValueError("Invalid session duration found.")
            if pages_viewed <= 0:
                raise ValueError("Invalid pages_viewed found.")

            rec = [
                f"S{session_id:09d}",
                user_id,
                s_date.isoformat(),
                session_start.strftime("%Y-%m-%d %H:%M:%S"),
                session_duration,
                pages_viewed,
                device_type,
            ]
            batch_rows.append(rec)
            if len(sample_rows) < 10:
                sample_rows.append(rec)

            total_sessions += 1
            total_duration += session_duration
            total_pages += pages_viewed
            st[0] += 1
            st[2] += session_duration

            session_id += 1

        if len(batch_rows) >= 100_000:
            writer.writerows(batch_rows)
            batch_rows.clear()

        users_processed += 1
        if users_processed % 20_000 == 0:
            print(f"Processed {users_processed:,} / {len(users):,} users ({total_sessions:,} sessions)...")

    if batch_rows:
        writer.writerows(batch_rows)
        batch_rows.clear()

if total_sessions == 0:
    raise ValueError("No sessions were generated.")


# =========================================================
# 5. Summary
# =========================================================

print("\n" + "=" * 55)
print("SESSION DATASET GENERATED SUCCESSFULLY")
print("=" * 55)
print(f"Total users           : {len(users):,}")
print(f"Total sessions        : {total_sessions:,}")
print(f"Unique users          : {unique_session_users:,}")
print(f"Average sessions/user : {total_sessions / len(users):.2f}")
print(f"Average duration      : {total_duration / total_sessions:.2f} min")
print(f"Average pages/session : {total_pages / total_sessions:.2f}")
print(f"Output file           : {OUTPUT_FILE}")

status_summary = pd.DataFrame([
    {
        "account_status": k,
        "total_sessions": v[0],
        "unique_users": v[1],
        "avg_duration": v[2] / v[0] if v[0] else 0.0,
    }
    for k, v in sorted(status_stats.items())
])

print("\nSessions by account status:")
print(status_summary.to_string(index=False))

print("\nSample data:")
sample_df = pd.DataFrame(
    sample_rows,
    columns=[
        "session_id",
        "user_id",
        "session_date",
        "session_start",
        "session_duration_minutes",
        "pages_viewed",
        "device_type",
    ],
)
print(sample_df.to_string(index=False))
