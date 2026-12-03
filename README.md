# Product Analytics and SaaS Growth

**End-to-end SaaS product, revenue, retention, and marketing analytics using Python, DuckDB, PostgreSQL SQL, and Power BI.**

---

## Project Overview

This project analyzes the full SaaS customer lifecycle—acquisition, product engagement, feature adoption, conversion funnel drop-offs, subscription transitions, recurring revenue, churn, marketing efficiency, and customer support.

### Business Questions

1. Which acquisition channels drive the highest user volume, paid conversion, and retention?
2. Which product features are used most frequently, and where do users drop off in the core funnel?
3. How do subscription plans contribute to revenue, and how do users upgrade or downgrade between plans?
4. How do product engagement and support-ticket activity relate to paid conversion and churn?
5. Which marketing channels deliver conversions most efficiently relative to spend?

---

## Technology Stack

| Layer | Tools | Purpose |
|---|---|---|
| **Data Generation** | Python (`pandas`, `numpy`, `csv`) | Deterministic synthetic dataset pipeline (seed `42`) |
| **Exploratory Analysis** | Python, Jupyter Notebook (`matplotlib`, `seaborn`, `scipy`) | Quality validation, distributions, and trend plots |
| **SQL Analytics (Zero-Server Default)** | **DuckDB** (`src/run_sql_local.py`) | Executes all 24 SQL queries directly against local CSVs—no DB server needed |
| **SQL Deliverables (PostgreSQL)** | PostgreSQL DDL & queries (`sql queries/`) | Relational schema with FKs, `psql` loader, and 24 business queries |
| **BI Reporting** | Power BI Desktop (`SaaS_Analytics_Dashboards.pbit`) | 3-page dashboard template with 32 DAX measures (CSV guide in `powerbi/`) |

---

## Datasets & Provenance

All seven datasets are **synthetic**, generated reproducibly (`random.seed(42)`, `np.random.seed(42)`) by the scripts in `src/`. To keep the GitHub repository within file-size limits, the four smaller CSVs are committed while the three large-volume CSVs (`sessions.csv`, `product_events.csv`, `transactions.csv`) are excluded via `.gitignore` and generated locally in one command.

| Dataset | Path | GitHub Status | Rows | Description |
|---|---|---|---:|---|
| `users.csv` | `data/raw/users.csv` | Included | 100,000 | User profiles, signup dates, acquisition channels, status |
| `subscriptions.csv` | `data/raw/subscriptions.csv` | Included | 169,981 | Subscription plans, pricing, statuses, plan changes |
| `marketing_campaigns.csv` | `data/raw/marketing_campaigns.csv` | Included | 100,000 | Impressions, clicks, conversions, campaign spend |
| `support_tickets.csv` | `data/raw/support_tickets.csv` | Included | 35,673 | Ticket categories, priorities, resolution hours, ratings |
| `sessions.csv` | `data/raw/sessions.csv` | Generate locally | 7,512,229 | Session activity, device types, duration, pages viewed |
| `product_events.csv` | `data/raw/product_events.csv` | Generate locally | 14,713,576 | Feature-level product interaction events |
| `transactions.csv` | `data/raw/transactions.csv` | Generate locally | 445,665 | Monthly billing transactions and refunds |

---

## Repository Structure

```text
product-analytics-and-saas-growth/
├── assets/Dashboards/
│   ├── overview.png                  # Executive Overview dashboard
│   ├── page_2.png                    # Product & User Engagement dashboard
│   └── page_3.png                    # Revenue, Retention, & Churn dashboard
├── data/raw/                         # Committed + locally generated CSV datasets
├── notebooks/EDA.ipynb               # Exploratory Data Analysis notebook
├── powerbi/csv_power_query_setup.md  # Guide to connect Power BI directly to CSVs
├── sql queries/
│   ├── 01_schema.sql                 # PostgreSQL DDL (tables + foreign keys)
│   ├── 02_load_data.sql              # psql \copy script (FK-safe order)
│   └── Product Analysis (SaaS).sql   # DDL + 24 PostgreSQL business queries
├── src/
│   ├── generate_users.py             # Generates users.csv
│   ├── generate_sessions.py          # Generates sessions.csv (low-memory streaming)
│   ├── generate_events.py            # Generates product_events.csv (chunked)
│   ├── generate_subscriptions.py     # Generates subscriptions.csv
│   ├── generate_transactions.py      # Generates transactions.csv
│   ├── generate_marketing.py         # Generates marketing_campaigns.csv
│   ├── generate_support.py           # Generates support_tickets.csv
│   ├── generate_all.py               # Runs missing generators in dependency order
│   ├── run_sql_local.py              # Runs all 24 SQL queries locally via DuckDB
│   └── load_postgres.py              # Optional PostgreSQL schema + CSV loader
├── Product_Analytics_and_SaaS_Growth_Executive_Brief.pdf  # Executive Brief & Decision Readout PDF
├── SaaS_Analytics_Dashboards.pbit    # 3-page Power BI template
├── requirements.txt                  # Python dependencies
├── .env.example                      # Optional PostgreSQL environment template
└── .gitignore                        # Excludes large generated CSVs, .env, .venv
```

---

## Installation & Execution (Windows / Cross-Platform)

### 1. Clone and install Python dependencies

```powershell
git clone https://github.com/Muskanchy431/product-analytics-and-saas-growth.git
cd product-analytics-and-saas-growth

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

> **Windows Smart App Control note:** Always use `python -m pip` and `python -m jupyter` rather than calling `pip` or `jupyter` `.exe` stubs directly if Windows Application Control blocks newly created `.venv\Scripts\*.exe` launchers.

### 2. Generate the missing datasets

Generates `sessions.csv`, `product_events.csv`, and `transactions.csv` while preserving the four committed CSVs (pass `--force` to regenerate all seven):

```powershell
python src\generate_all.py
```

### 3. Run all 24 SQL business queries locally (DuckDB — no database server needed)

```powershell
python src\run_sql_local.py
```

Run a single query (e.g., Q14):

```powershell
python src\run_sql_local.py --query Q14
```

### 4. Run the Jupyter EDA notebook

```powershell
python -m jupyter notebook notebooks\EDA.ipynb
```

### 5. Power BI Dashboard (`SaaS_Analytics_Dashboards.pbit`)

- **Option A — Local CSVs (no PostgreSQL required):** Follow [powerbi/csv_power_query_setup.md](powerbi/csv_power_query_setup.md) to point the seven Power Query tables to your local `data\raw\` CSV files inside Power BI Desktop.
- **Option B — PostgreSQL (`localhost`, database `"Product Analytics (SaaS)"`):** Install `psycopg2-binary`, copy `.env.example` to `.env`, run `python src\load_postgres.py --create-db --truncate`, and refresh `SaaS_Analytics_Dashboards.pbit` in Power BI Desktop.

---

## Power BI Dashboards

### 1. Executive Overview
![Executive Overview dashboard](assets/Dashboards/overview.png)

### 2. Product & User Engagement
![Product & User Engagement dashboard](assets/Dashboards/page_2.png)

### 3. Revenue, Retention, & Churn
![Revenue, Retention, & Churn dashboard](assets/Dashboards/page_3.png)

---

## Key Analytical Findings

All findings are from the **synthetic** dataset and reflect observed associations rather than causal relationships. See the [Product Analytics and SaaS Growth Executive Brief (PDF)](Product_Analytics_and_SaaS_Growth_Executive_Brief.pdf) for the executive readout, key tables, measurement caveats, and decision priorities.

| Area | Verified Finding |
|---|---|
| **User Base & Sessions** | 100,000 users generated 7,512,229 sessions (75.12 sessions/user; 16.16 min avg duration; 3.41 pages/session). |
| **Acquisition** | Organic Search acquired the most users (25,107), followed by Google Ads (20,114); India is the largest market (42,022). |
| **Product Funnel** | 100,000 login → 98,044 dashboard (1.96% drop) → 78,015 project creation (20.43% drop) → 63,251 collaboration (18.92% drop). |
| **Engagement & Conversion** | High-engagement users (100+ sessions) converted to paid at 43.51% vs. 34.54% for low-engagement users. |
| **Revenue** | Successful transactions totaled **$14.27M** (Pro **$5.62M**, Basic **$4.93M**, Enterprise **$3.72M**); gross transaction value across all statuses was **$15.55M**. |
| **Churn & Support** | Overall snapshot churn is **9.98%** (9,984 users); users with 3+ support tickets had **34.64%** churn vs. **7.65%** for users with no tickets. |
| **Marketing Efficiency** | Email cost **$0.28**/conversion, Referral **$1.05**, Organic Search **$1.19**, while LinkedIn cost **$28.03**/conversion. |

---

## Limitations & Technical Caveats

- **Synthetic data:** Simulated distributions for portfolio demonstration; correlations do not imply causation.
- **Snapshot churn:** `users.account_status` captures current status without historical churn-event timestamps.
- **SQL Q4 vs. Q11:** Q4 counts paid subscription rows per channel (`COUNT(...)`, ~62–63%), while Q11 counts distinct paying users (`COUNT(DISTINCT ...)`, ~39%).
- **Power BI template caveats (preserved in `.pbit`; optional DAX updates documented in [powerbi/csv_power_query_setup.md](powerbi/csv_power_query_setup.md)):**
  - `Total Revenue` sums all `transactions[amount]` (`$15.55M`) rather than filtering `transaction_status = "Successful"` (`$14.27M`).
  - `Marketing Spend` references `transactions[transaction_date]` in `USERELATIONSHIP` instead of `marketing_campaigns[campaign_date]`.
  - `product_events[Funnel Order]` maps `"Login"` / `"Project"` instead of `"Authentication"` / `"Project Management"` (the funnel visual sorts by `[Funnel Users]`, so it still renders properly).
  - `sessions[user_id] -> users[user_id]` is inactive (while `Calendar[Date] -> sessions[session_date]` is active), so user slicers on Page 2 do not directly filter session metrics.

---


