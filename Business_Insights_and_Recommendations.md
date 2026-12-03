# SaaS Growth and Product Analytics — Business Insights & Recommendations

**Project:** SaaS Growth and Product Analytics  
**Reporting Period:** `2022-01-01` to `2026-08-31` (56 months)  
**Dataset Nature:** Synthetic relational SaaS dataset (`100,000` users across 7 CSV tables, deterministic seed `42`)  
**Verification Engine:** DuckDB `1.5.4` against all 7 generated CSVs in `data/raw/` (`src/run_sql_local.py` and audit queries); static schema/DAX audit of `SaaS_Analytics_Dashboards.pbit`  
**Attribution:** Originally created by Malay Bhunia; reused, modified, and published with permission from the original publisher.

---

## 1. Project Overview and Business Context

**SaaS Growth and Product Analytics** evaluates the end-to-end customer lifecycle of a simulated subscription SaaS platform across acquisition, marketing efficiency, product activation, feature engagement, paid plan conversion, subscription transitions, realized billing revenue, account churn, and customer support operations.

Because the repository contains both SQL queries (`sql queries/Product Analysis (SaaS).sql`), exploratory Python notebooks (`notebooks/EDA.ipynb`), and a Power BI template (`SaaS_Analytics_Dashboards.pbit`), this document serves as the single authoritative reference that:

1. Migrates and validates all 24 original SQL business insights (`Q1`–`Q24`).
2. Reconciles metric discrepancies between SQL queries and Power BI DAX definitions.
3. Separates observed facts and verified DuckDB calculations from hypotheses, strategic recommendations, and unverified dashboard refreshes.
4. Establishes strict, unambiguous KPI definitions supported by the underlying data.

> **Important Disclosure:** All data in this project is **synthetic** (`src/generate_*.py`, `random.seed(42)`, `np.random.seed(42)`). Findings describe simulated distributions and **observed statistical associations only—not causal effects** and **not the financial performance of a real company**.

---

## 2. Executive Summary

Across the 56-month observation window (`2022-01-01` to `2026-08-31`), the simulated platform recorded **100,000 users**, **7,512,229 sessions**, **14,713,576 product events**, **169,981 subscription records**, **445,665 billing transactions**, **100,000 marketing campaign attribution rows**, and **35,673 support tickets**.

### Key Verified Takeaways

- **Consistent Acquisition, Geographically Concentrated:** Monthly signups held steady between **1,563** (Feb 2023) and **1,940** (Nov 2025). **Organic Search** (`25,107` users, `25.11%`) and **Google Ads** (`20,114` users, `20.11%`) drove the largest signup volumes, while **India** (`42,022` users, `42.02%`) and **USA** (`17,973` users, `17.97%`) represented `60.00%` of the user base.
- **Channel Conversion & Retention Uniformity vs. Behavioral Differentiation:** Unique user-to-paid conversion (`39.13%` overall; `38.78%`–`39.54%` across channels) and snapshot retention (`89.72%`–`90.32%`) vary by less than 1 percentage point across acquisition channels. In contrast, **product engagement** strongly differentiates outcomes: High-engagement users (`100+` sessions) converted to paid plans at **43.51%** with **2.18%** snapshot churn, versus **34.54%** conversion and **13.90%** churn among Low-engagement users (`<40` sessions).
- **Primary Funnel Drop-off at Activation:** All `100,000` users logged in and `98,044` reached the dashboard (`1.96%` drop-off), but **20,029 users dropped off between Dashboard and Project Creation (`20.43%`)** and **14,764 dropped off between Project Creation and Collaboration (`18.92%`)**.
- **Realized Revenue vs. Gross Transaction Leakage:** Realized net revenue (`transaction_status = 'Successful'`) totaled **$14,274,643.03** (`$14.27M`), scaling from **$19,052.48** in January 2022 to a peak of **$317,291.78** in January 2026 (`$313,776.69` in August 2026). An additional **$1,270,775.00** (`8.17%` of `$15,545,418.03` gross transaction value) failed (`$794,742.00`) or remained pending (`$476,033.00`), leaving **75 paid-plan users** with `$0` in successful payments.
- **Upgrade-Dominated Lifecycle & Low Concentration Risk:** Out of `12,657` plan transitions, **94.00% (`11,898`) were upgrades** (led by `Free → Basic` at `7,818`) and `6.00%` (`759`) were downgrades. **Pro** generated the highest realized revenue (**$5,621,953.38**), followed by **Basic** (**$4,934,219.51**) and **Enterprise** (**$3,718,470.14**). Top-20 customers accounted for **$101,750.31** (**0.71%** of realized revenue), indicating minimal customer-concentration risk.
- **Support Load Correlates Strongly with Churn:** Overall snapshot churn is **9.98%** (`9,984` users). Churn rises monotonically with ticket volume—from **7.65%** (`0` tickets) to **13.52%** (`1` ticket), **22.45%** (`2` tickets), and **34.64%** (`3+` tickets), reaching **56.00%** among users with `5` tickets. **Technical Issue** (`9,981` tickets; `1,614` churned users) and **Login / Access** (`6,484` tickets; `1,171` churned users) represent the largest problem areas.

---

## 3. Business Questions and Analytical Framework

The project organizes 24 SQL business questions (`Q1`–`Q24`) and supplemental cross-checks into eight analytical pillars:

| Pillar | Core Business Questions | SQL Queries | Primary Datasets |
|---|---|---|---|
| **1. Acquisition & Marketing Efficiency** | Where do users come from, and how efficiently do marketing channels convert clicks and spend? | Q1, Q2, Q3, Q22, Q23 | `users`, `marketing_campaigns` |
| **2. Activation & Product Funnel** | Where do users drop off along the core product adoption path? | Q9, Q10 | `product_events` |
| **3. Product Engagement & Feature Adoption** | How deeply do users engage across plans, devices, and features? | Q5, Q6, Q7 | `users`, `sessions`, `product_events` |
| **4. Paid Conversion & Monetization** | What separates users who convert to paid plans from free-only users? | Q4, Q8, Q11 | `users`, `sessions`, `subscriptions` |
| **5. Revenue Performance** | How does realized revenue grow over time, across plans, and across customers? | Q14, Q15, Q16 | `subscriptions`, `transactions` |
| **6. Subscription & Customer Lifecycle** | How are plans distributed, renewed, upgraded, and downgraded? | Q12, Q13 | `subscriptions` |
| **7. Retention & Churn** | Which user segments, plans, and engagement levels exhibit higher churn? | Q17, Q18, Q19, Q20 | `users`, `sessions`, `subscriptions` |
| **8. Customer Support & Experience** | How do ticket frequency, category, priority, and resolution speed relate to churn and satisfaction? | Q21, Q24 | `support_tickets`, `users` |

---

## 4. KPI Dictionary

Every KPI below is restricted strictly to what the actual schemas and data support. Because the dataset lacks dated churn timestamps, true monthly cohort retention curves, SaaS MRR/ARR waterfall tables, and true paid-subscriber LTV/CAC/ROI cannot be validly calculated and are intentionally omitted.

| KPI Name | Exact Formula (Numerator / Denominator) | Filters / Scope | Business Purpose | Source |
|---|---|---|---|---|
| **Monthly New User Signups** | `COUNT(user_id)` grouped by `DATE_TRUNC('month', signup_date)` | `2022-01-01` to `2026-08-31` | Track acquisition volume and seasonality | Q1 (`users`) |
| **Paid Subscription-to-User Ratio** *(Q4)* | `100.0 * COUNT(CASE WHEN s.monthly_price > 0 THEN s.user_id END) / COUNT(DISTINCT u.user_id)` | Counts **paid subscription rows**, not unique users | Historical Q4 metric; inflated by multi-period subscribers | Q4 (`users`, `subscriptions`) |
| **Unique User-to-Paid Conversion Rate** *(Q11)* | `100.0 * COUNT(DISTINCT CASE WHEN s.monthly_price > 0 THEN u.user_id END) / COUNT(DISTINCT u.user_id)` | Distinct users with `monthly_price > 0` | True proportion of users who ever held a paid plan | Q11 (`users`, `subscriptions`) |
| **Average Sessions per User** | `COUNT(*) / COUNT(DISTINCT user_id)` in `sessions` | All `100,000` users have ≥1 session | Overall platform usage intensity | Q5 (`sessions`) |
| **Average Session Duration (Min)** | `AVG(session_duration_minutes)` | Integer minutes bounded `[1, 120]` | Depth of individual user sessions | Q6, Q20 (`sessions`) |
| **Average Pages per Session** | `AVG(pages_viewed)` | Integer pages bounded `[1, 40]` | Navigation breadth per session | Q6, Q20 (`sessions`) |
| **Feature Usage Share (%)** | `100.0 * COUNT(*) / SUM(COUNT(*)) OVER ()` per `feature_name` | `product_events` | Relative event volume by product capability | Q7 (`product_events`) |
| **Funnel Stage Reach** | `COUNT(DISTINCT user_id) FILTER (WHERE event_name = <stage>)` | Stages: `login`, `dashboard_view`, `project_created`, `team_invited` | Cumulative unique users reaching each milestone | Q9 (`product_events`) |
| **Stage-to-Stage Funnel Drop-off (%)** | `100.0 * (prev_stage_users - next_stage_users) / NULLIF(prev_stage_users, 0)` | Based on unique users per stage (non-sequential aggregate) | Identifies largest adoption bottlenecks | Q10 (`product_events`) |
| **Realized Net Revenue (USD)** | `SUM(amount)` | `transaction_status = 'Successful'` (includes negative refunds) | True collected subscription revenue net of refunds | Q14, Q15, Q16 (`transactions`) |
| **Gross All-Status Transaction Value (USD)** | `SUM(amount)` | No status filter (`Successful` + `Failed` + `Pending`) | Matches Power BI `Total Revenue` unadjusted definition; **not** realized revenue | Power BI `Total Revenue` (`transactions`) |
| **Snapshot Customer Churn Rate (%)** | `100.0 * COUNT(*) FILTER (WHERE account_status = 'Churned') / COUNT(DISTINCT user_id)` | Current `account_status` snapshot in `users` | Share of user base currently marked Churned | Q17, Q18, Q21 (`users`) |
| **Snapshot Retention Rate (%)** | `100.0 * COUNT(*) FILTER (WHERE account_status != 'Churned') / COUNT(DISTINCT user_id)` | Counts `Active` + `Inactive` as non-churned | Complement of snapshot churn (`100% - Churn Rate`) | Q19 (`users`) |
| **Marketing CTR (%)** | `100.0 * SUM(clicks) / NULLIF(SUM(impressions), 0)` | `marketing_campaigns` | Click efficiency of campaign impressions | Q22 (`marketing_campaigns`) |
| **Marketing Click-to-Conversion Rate (%)** | `100.0 * SUM(conversion) / NULLIF(SUM(clicks), 0)` | `conversion` = campaign-level conversion count | Post-click campaign conversion efficiency | Q22 (`marketing_campaigns`) |
| **Cost per Recorded Marketing Conversion (USD)** | `SUM(spend) / NULLIF(SUM(conversion), 0)` | Uses `marketing_campaigns.conversion` (NOT paid subscribers) | Unit spend per attributed campaign conversion event | Q23 (`marketing_campaigns`) |
| **Average Support Resolution Time (Hours)** | `AVG(resolution_time_hours)` | Bounded `[0.5, 168]` hours | Support responsiveness | Q24 (`support_tickets`) |
| **Average Customer Support Rating** | `AVG(customer_rating)` | Excludes `NULL` ratings on `Open` / `Pending` tickets (`7,125` rows) | Post-resolution CSAT proxy (`1.0`–`5.0`) | Q24 (`support_tickets`) |

---

## 5. Detailed Business Insights

### 5.1 Acquisition and Marketing Efficiency (`Q1`, `Q2`, `Q3`, `Q22`, `Q23`)

#### Q1. Monthly New User Signups
- **Business Question:** How many new users signed up each month?
- **KPI & Calculation:** `COUNT(user_id)` grouped by `DATE_TRUNC('month', signup_date)::date`.
- **Verified Numerical Result:** Across 56 months (`2022-01` to `2026-08`), total signups equal **100,000** (`~1,786` per month). Monthly volume ranged from a low of **1,563** (`2023-02`) to a high of **1,940** (`2025-11`). Yearly totals: `2022: 21,405`, `2023: 21,204`, `2024: 21,505`, `2025: 21,594`, and `2026 (Jan–Aug): 14,292`. *(Exact match to old `Business_Insights.md` Q1.)*
- **Business Interpretation:** User acquisition is stable and uniform over time, with February dips driven primarily by shorter 28/29-day calendar length rather than seasonal collapse.
- **Why It Matters:** Steady signup inflow provides a predictable top-of-funnel baseline, meaning long-term revenue expansion in this dataset comes from compounding active paid subscribers rather than accelerating signup volume.
- **Practical Recommendation:** Track normalized daily signup rate (`signups / days_in_month`) alongside monthly totals to avoid misinterpreting short months like February.
- **Source & Limitations:** `Q1` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`. Simulated uniform date draw (`random.randint(0, date_range_days)`).

#### Q2. User Acquisition by Channel
- **Business Question:** Which acquisition channels bring the highest number of users?
- **KPI & Calculation:** `COUNT(user_id)` grouped by `acquisition_channel`.
- **Verified Numerical Result:**
  - `Organic Search`: **25,107** (`25.11%`)
  - `Google Ads`: **20,114** (`20.11%`)
  - `Facebook Ads`: **14,926** (`14.93%`)
  - `Instagram`: **11,926** (`11.93%`)
  - `Email`: **9,996** (`10.00%`)
  - `Referral`: **9,955** (`9.96%`)
  - `LinkedIn`: **7,976** (`7.98%`)
  *(Exact match to old `Business_Insights.md` Q2.)*
- **Business Interpretation:** Organic Search and Google Ads together generate **45.22%** of all users, while LinkedIn contributes the fewest signups (`7.98%`).
- **Why It Matters:** Channel volume establishes where top-of-funnel exposure currently lives and contextualizes spend efficiency in Q23.
- **Practical Recommendation:** Protect SEO/Organic Search landing flows while benchmarking paid channel ROI on downstream paid conversion rather than signup volume alone.
- **Source & Limitations:** `Q2` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`. Single-touch `acquisition_channel` string without multi-touch attribution.

#### Q3. User Distribution by Country
- **Business Question:** Which countries contribute the most users?
- **KPI & Calculation:** `COUNT(user_id)` grouped by `country`.
- **Verified Numerical Result:** `India`: **42,022** (`42.02%`), `USA`: **17,973** (`17.97%`), `UK`: **10,116** (`10.12%`), `Canada`: **6,953** (`6.95%`), `Australia`: **6,076** (`6.08%`), `Germany`: **6,034** (`6.03%`), `UAE`: **5,866** (`5.87%`), `Singapore`: **4,960** (`4.96%`). *(Exact match to old `Business_Insights.md` Q3.)*
- **Supplemental Check:** Paid conversion (`38.58%` in Germany to `39.49%` in UK) and snapshot churn (`9.53%` in USA to `10.32%` in Germany) are virtually flat across all 8 countries.
- **Business Interpretation:** India and the USA represent nearly 60% of the user base, with uniform monetization and churn behavior across geographies in the synthetic data.
- **Why It Matters:** In a real SaaS equivalent, regional concentration of this magnitude warrants localized pricing (e.g., INR/UPI support, which already accounts for `25.08%` of successful transactions) and timezone-aligned support coverage.
- **Practical Recommendation:** Prioritize localization and regional payment optimization for top-volume markets (`India`, `USA`, `UK`).
- **Source & Limitations:** `Q3` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`. Country weights were independently sampled.

#### Q22 & Q23. Marketing Channel Performance & Cost per Marketing Conversion
- **Business Question:** Which marketing channels have the best CTR, click-to-conversion performance, and lowest cost per conversion?
- **KPI & Calculation:**
  - `CTR_pct = 100.0 * SUM(clicks) / SUM(impressions)`
  - `conversion_rate_pct = 100.0 * SUM(conversion) / SUM(clicks)`
  - `acquisition_cost = SUM(spend) / SUM(conversion)`
- **Verified Numerical Result (`marketing_campaigns.csv`, `100,000` rows, total spend `$34,261,614.56`, `4,128,641` campaign conversions):**

| Channel | Impressions | Clicks | Campaign Conversions | Total Spend (USD) | CTR (%) | Click→Conv (%) | Cost / Conv (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Referral** | 7,707,559 | 1,538,308 | 264,428 | $276,553.54 | **19.96%** | **17.19%** | $1.05 |
| **Email** | 25,704,625 | 4,210,107 | 585,119 | $165,615.55 | 16.38% | 13.90% | **$0.28** |
| **Organic Search** | 256,475,001 | 17,981,170 | 1,869,828 | $2,233,321.66 | 7.01% | 10.40% | $1.19 |
| **Google Ads** | 206,491,767 | 11,386,919 | 785,527 | $18,763,077.88 | 5.51% | 6.90% | $23.89 |
| **LinkedIn** | 82,024,071 | 2,666,948 | 261,876 | $7,341,501.54 | 3.25% | 9.82% | **$28.03** |
| **Facebook Ads** | 152,280,226 | 4,550,449 | 209,460 | $3,391,012.88 | 2.99% | 4.60% | $16.19 |
| **Instagram** | 121,332,195 | 3,334,301 | 152,403 | $2,090,531.51 | **2.75%** | **4.57%** | $13.72 |

  *(Exact match to old `Business_Insights.md` Q22 and Q23.)*
- **Business Interpretation:** Owned and organic channels (**Email** `$0.28`, **Referral** `$1.05`, **Organic Search** `$1.19`) deliver dramatically lower cost per campaign conversion and higher CTR/click-conversion than paid social/search (**LinkedIn** `$28.03`, **Google Ads** `$23.89`). Together, **Google Ads** and **LinkedIn** consume **$26.10M (`76.19%`)** of the **$34.26M** marketing budget while delivering only `28.09%` of signed-up users (`28,090` of `100,000`) and `25.37%` of campaign conversions (`1,047,403` of `4,128,641`).
- **Why It Matters:** Paid acquisition costs ~20x–100x more per campaign conversion without delivering superior downstream paid subscriber conversion (`39.54%` LinkedIn vs. `39.38%` Referral in Q11).
- **Practical Recommendation:** Test shifting incremental acquisition budget from high-cost paid ads (`LinkedIn`, `Google Ads` display/remarketing) toward **Referral** incentives and **Email** lifecycle nurturing, while auditing campaign spend against *unique paying subscribers* rather than campaign-level `conversion` counts.
- **Source & Limitations:** `Q22`, `Q23` in `sql queries/Product Analysis (SaaS).sql`; `marketing_campaigns.csv`. **Critical caveat:** `conversion` (`4,128,641`) is a campaign-level click conversion metric—NOT signed-up users (`100,000`) or paying subscribers (`39,125`). Old `Business_Insights.md` labeled Q23 `"acquisition cost"`; the precise label is **Cost per Recorded Marketing Conversion**.

---

### 5.2 Activation and Product Funnel (`Q9`, `Q10`)

#### Q9 & Q10. Product Funnel Overview & Drop-off Analysis
- **Business Question:** How many users move through each core product stage, and where is the biggest drop-off?
- **KPI & Calculation:**
  - Stage users: `COUNT(DISTINCT user_id) FILTER (WHERE event_name = '<event>')`
  - Stage drop-off: `100.0 * (prev_users - curr_users) / prev_users`
- **Verified Numerical Result:**
  - `login`: **100,000** (`100.00%`)
  - `dashboard_view`: **98,044** (`98.04%` of login; **1.96% drop-off** from login)
  - `project_created`: **78,015** (`78.02%` of login; **20.43% drop-off** from dashboard)
  - `team_invited`: **63,251** (`63.25%` of login; **18.92% drop-off** from project)
  *(Exact match to old `Business_Insights.md` Q9 and Q10.)*
- **Power BI Supplemental Journey Reconciliation (`User Journeys` table):**
  - DuckDB confirms the exact distinct user counts across all features in `product_events.csv`: `Authentication: 100,000`, `Dashboard: 98,044`, `Search: 92,985`, `Notifications: 91,701`, `Reporting: 82,701`, `File Management: 78,038`, `Project Management: 78,015`, `Collaboration: 63,251`, `Integrations: 63,250`.
  - This explains why `page_2.png` (`Top User Journey`) shows `-0.03%` for `Project → File Management`: slightly more users triggered `file_uploaded` (`78,038`) than `project_created` (`78,015`) because high/medium-engagement events are selected independently in `generate_events.py`.
- **Business Interpretation:** Almost every user reaches the dashboard (`98.04%`), yet **more than 1 in 5 (`20.43%`)** fail to create a project—the largest single friction point in the tracked product funnel—followed closely by **18.92%** failing to invite a teammate.
- **Why It Matters:** Without creating a project or collaborating, users are unlikely to embed the SaaS tool into daily team workflows.
- **Practical Recommendation:** Introduce guided first-project templates during dashboard onboarding and add an optional team-invite prompt immediately after first project creation.
- **Source & Limitations:** `Q9`, `Q10` in `sql queries/Product Analysis (SaaS).sql`; `product_events.csv`. **Important limitation:** Q9/Q10 measure distinct users who *ever* fired each event across the 56-month period, **not** strict sequential timestamps (`login` before `dashboard_view` before `project_created`). Notice also the SQL comment in Q9 (`Signup → Login → Core Feature → Trial → Paid`) does not match the actual query stages (`login → dashboard_view → project_created → team_invited`).

---

### 5.3 Product Engagement and Feature Adoption (`Q5`, `Q6`, `Q7`)

#### Q5. Average Sessions per User
- **Business Question:** What is the average number of sessions per user?
- **KPI & Calculation:** `COUNT(*) / COUNT(DISTINCT user_id)` in `sessions`.
- **Verified Numerical Result:** **7,512,229** total sessions across **100,000** active-session users = **75.12** average sessions per user. Mean session duration is **16.16 minutes** (`std 11.67`, median `14.0`, max `120.0`) and mean pages viewed is **3.41** (`std 2.78`, median `3.0`, max `40.0`). *(Exact match to old `Business_Insights.md` Q5.)*
- **Supplemental Device Split (`sessions.csv`):** `Desktop` accounts for **3,773,828** sessions (`50.24%`), `Mobile` **3,130,486** (`41.67%`), and `Tablet` **607,915** (`8.09%`).
- **Business Interpretation:** The platform sees multi-year repeat usage across desktop and mobile (~42% mobile share).
- **Why It Matters:** Mobile represents over two-fifths of all sessions, making mobile UX parity critical for engagement and conversion.
- **Practical Recommendation:** Audit key activation workflows (`project_created`, `team_invited`) on mobile viewports to ensure mobile users face no usability penalty.
- **Source & Limitations:** `Q5` in `sql queries/Product Analysis (SaaS).sql`; `sessions.csv`; `EDA.ipynb` Cell 12.

#### Q6. Product Engagement by Initial Subscription Plan
- **Business Question:** How does user engagement vary by subscription plan?
- **KPI & Calculation:** `COUNT(DISTINCT u.user_id)`, `COUNT(s.session_id)`, `AVG(s.session_duration_minutes)`, `AVG(s.pages_viewed)` from `users u LEFT JOIN sessions s` grouped by `u.initial_plan`.
- **Verified Numerical Result:**
  - `Free`: **70,074** users, **5,264,270** sessions (`70.08%`), **16.15** min/session, **3.41** pages/session
  - `Basic`: **19,876** users, **1,492,988** sessions (`19.87%`), **16.19** min/session, **3.42** pages/session
  - `Pro`: **8,018** users, **603,181** sessions (`8.03%`), **16.23** min/session, **3.43** pages/session
  - `Enterprise`: **2,032** users, **151,790** sessions (`2.02%`), **16.20** min/session, **3.42** pages/session
  *(Exact match to old `Business_Insights.md` Q6.)*
- **Business Interpretation:** Average session duration (`16.15–16.23` min) and pages/session (`3.41–3.43`) are nearly identical across initial plan tiers; Free accounts for `5.26M` sessions solely due to user volume (`70.07%` of users).
- **Why It Matters:** Higher-tier plans do not exhibit deeper per-session usage in this simulation, suggesting plan tier alone is not driving session length.
- **Practical Recommendation:** Encourage Pro and Enterprise adoption via team/workflow value triggers (Collaboration, Integrations, Reporting) rather than expecting organic session-length differences.
- **Source & Limitations:** `Q6` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`, `sessions.csv`. **Correction/clarification:** Q6 groups by `u.initial_plan` (from `users`), *not* active/subsequent `subscriptions.plan_type`.

#### Q7. Product Feature Usage
- **Business Question:** Which product features are used most frequently?
- **KPI & Calculation:** `COUNT(*)` in `product_events` grouped by `feature_name`.
- **Verified Numerical Result (`14,713,576` total events; `1.96` events/session):**
  - `Authentication`: **7,512,229** (`51.06%`)
  - `Dashboard`: **3,736,325** (`25.39%`)
  - `Search`: **950,779** (`6.46%`)
  - `Notifications`: **748,786** (`5.09%`)
  - `Reporting`: **587,820** (`4.00%`)
  - `File Management`: **385,819** (`2.62%`)
  - `Project Management`: **384,355** (`2.61%`)
  - `Collaboration`: **203,833** (`1.39%`)
  - `Integrations`: **203,630** (`1.38%`)
  *(Exact match to old `Business_Insights.md` Q7 and `page_2.png` after excluding `Authentication`.)*
- **Business Interpretation:** Over three-quarters (`76.45%`) of all logged events are `Authentication` (fired on every session) and `Dashboard`. High-value sticky SaaS capabilities (`Project Management`, `File Management`, `Collaboration`, `Integrations`) account for a combined `8.00%` of event volume.
- **Why It Matters:** Users frequently open the app and view dashboards without progressing into collaborative or integrated workflows.
- **Practical Recommendation:** Surface contextual quick-actions for `Project Management`, `Collaboration`, and `Integrations` directly on the `Dashboard`.
- **Source & Limitations:** `Q7` in `sql queries/Product Analysis (SaaS).sql`; `product_events.csv`. Note `EDA.ipynb` Cell 12 analyzes only the first `100,000` rows of `product_events.csv`, whereas Q7 analyzes all `14,713,576` events.

---

### 5.4 Paid Conversion and Monetization (`Q4`, `Q8`, `Q11`)

#### Q4 vs. Q11 Reconciliation — Paid Conversion by Acquisition Channel
- **Business Question:** Which acquisition channels generate users who become paying customers?
- **KPI & Calculation Discrepancy Confirmed:**
  - **Q4 (`Paid Subscription-to-User Ratio`):** `100.0 * COUNT(CASE WHEN s.monthly_price > 0 THEN s.user_id END) / COUNT(DISTINCT u.user_id)` — **lacks `DISTINCT` in the numerator**, counting all `62,798` paid subscription *records* across `100,000` users (`62.80%` aggregate).
  - **Q11 (`Unique User-to-Paid Conversion Rate`):** `100.0 * COUNT(DISTINCT CASE WHEN s.monthly_price > 0 THEN u.user_id END) / COUNT(DISTINCT u.user_id)` — **uses `DISTINCT`**, counting the `39,125` unique users who ever held a paid subscription (`39.13%` aggregate).
- **Verified Numerical Comparison:**

| Acquisition Channel | Total Users | Q4 Paid Sub Rows | Q4 Ratio (%) *(Sub Rows / Users)* | Q11 Unique Paid Users | Q11 True Conversion (%) |
|---|---:|---:|---:|---:|---:|
| **LinkedIn** | 7,976 | 5,003 | 62.73% | 3,154 | **39.54%** |
| **Instagram** | 11,926 | 7,571 | **63.48%** | 4,709 | 39.49% |
| **Referral** | 9,955 | 6,212 | 62.40% | 3,920 | 39.38% |
| **Email** | 9,996 | 6,259 | 62.62% | 3,915 | 39.17% |
| **Google Ads** | 20,114 | 12,697 | 63.13% | 7,865 | 39.10% |
| **Facebook Ads** | 14,926 | 9,436 | 63.22% | 5,826 | 39.03% |
| **Organic Search** | 25,107 | 15,620 | **62.21%** | 9,736 | **38.78%** |
| **Total** | **100,000** | **62,798** | **62.80%** | **39,125** | **39.13%** |

- **Business Interpretation:** Q4 and Q11 are **not equivalent**. Q4 mixes renewal frequency into conversion rate (which even reverses the top-ranking channel from LinkedIn to Instagram), whereas **Q11 is the analytically valid user-level conversion rate**. Across channels, unique user-to-paid conversion spans a narrow `0.76` percentage-point band (`38.78%`–`39.54%`), showing virtually identical monetization across acquisition sources.
- **Why It Matters:** Misreading Q4 (`~63%`) as user conversion overstates monetization by ~24 percentage points.
- **Practical Recommendation:** Retire or rename Q4 to `Paid Subscription Periods per User` and standardize on **Q11 (`39.13%` overall)** for acquisition ROI decisions.
- **Source & Limitations:** `Q4`, `Q11` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`, `subscriptions.csv`. Note that `75` of the `39,125` paid-subscription users had `$0` in successful payments (`39,050` users with `Successful` transactions = `39.05%` realized paid conversion).

#### Q8. Engagement Level and Paid Conversion
- **Business Question:** Are highly engaged users more likely to become paying customers?
- **KPI & Calculation:** User session counts grouped into `High Engagement` (`>= 100` sessions), `Medium Engagement` (`40–99` sessions), and `Low Engagement` (`< 40` sessions, written `<= 40` in Q8 after `>= 40` catches `40`); `100.0 * COUNT(DISTINCT paying_user_id) / COUNT(DISTINCT user_id)`.
- **Verified Numerical Result:**
  - `High Engagement` (`100+` sessions): **28,803** users, **12,533** paying → **43.51%** paid conversion *(plus **2.18%** churn)*
  - `Medium Engagement` (`40–99` sessions): **35,365** users, **14,217** paying → **40.20%** paid conversion *(plus **12.37%** churn)*
  - `Low Engagement` (`<40` sessions): **35,832** users, **12,375** paying → **34.54%** paid conversion *(plus **13.90%** churn)*
  *(Exact match to old `Business_Insights.md` Q8 and Power BI `page_2.png`.)*
- **Business Interpretation:** High-engagement users convert to paid plans **8.97 percentage points higher** than low-engagement users (`43.51%` vs. `34.54%`).
- **Why It Matters:** Engagement intensity is one of the strongest behavioral correlates of monetization in the dataset.
- **Practical Recommendation:** Target Medium-engagement (`40–99` sessions) and active Free users (`70,074` initial Free users) with contextual in-app upgrade nudges rather than discounting uniformly.
- **Source & Limitations:** `Q8` in `sql queries/Product Analysis (SaaS).sql`; `sessions.csv`, `subscriptions.csv`. **Correlation caveat:** In `generate_sessions.py`, `Active` users accumulate ~3x more sessions/month than `Inactive` users, and longer-tenured signups naturally accumulate more total sessions (`100+`), creating tenure and status confounding—correlation does not prove engagement *causes* conversion. Also, Q8's `WHEN COUNT(*) <= 40` should be `< 40` for clarity (though `40` is captured by `>= 40` above it).

---

### 5.5 Revenue Performance (`Q14`, `Q15`, `Q16`)

#### Revenue Definition Reconciliation (SQL vs. Power BI)
DuckDB audit of all `445,665` rows in `transactions.csv` resolves the revenue discrepancy across deliverables:

| Transaction Status | Transaction Type | Rows | Gross / Net Amount (USD) | Included in SQL Q14/Q15/Q16 & EDA? | Included in Power BI `.pbit` `Total Revenue`? |
|---|---|---:|---:|---|---|
| **Successful** | Subscription Payment | 403,995 | $14,439,825.00 | Yes | Yes |
| **Successful** | Refund | 6,135 | -$165,181.97 | Yes | Yes |
| **Subtotal: Realized Net Revenue** | **All Successful** | **410,130** | **$14,274,643.03** | **Yes** | Yes |
| **Failed** | Subscription Payment | 22,258 | $794,742.00 | No (excluded) | **Yes (included in error)** |
| **Pending** | Subscription Payment | 13,277 | $476,033.00 | No (excluded) | **Yes (included in error)** |
| **Gross All-Status Total** | **All Transactions** | **445,665** | **$15,545,418.03** | No | **Yes ($15.55M on screenshots)** |

- **Key Finding:** Unsuccessful transactions (`Failed` + `Pending`) total **$1,270,775.00** (`8.17%` of gross transaction value), causing Power BI's unadjusted `Total Revenue` (`$15.55M`) to overstate realized net revenue (`$14.27M`) by **$1.27M (`8.90%`)**.

#### Q14. Monthly Revenue Trend
- **Business Question:** How has monthly realized revenue changed over time?
- **KPI & Calculation:** `SUM(amount)` grouped by `DATE_TRUNC('month', transaction_date)::date` where `transaction_status = 'Successful'`.
- **Verified Numerical Result:** Realized monthly revenue grew 16.5x across the 56 months, starting at **$19,052.48** (`2022-01`), peaking at **$317,291.78** (`2026-01`), and ending at **$313,776.69** (`2026-08`). *(Exact match to old `Business_Insights.md` Q14.)*
  - Yearly Realized (`Successful`) Revenue: `2022: $1,349,300.34`, `2023: $3,026,535.60`, `2024: $3,641,522.81`, `2025: $3,762,612.09`, `2026 (Jan–Aug): $2,494,672.19`.
  - Yearly All-Status Transaction Value (reconciling Power BI `page_3.png`): `2022: $1,469,903.34` (`1.47M`), `2023: $3,294,731.60` (`3.29M`), `2024: $3,966,234.81` (`3.97M`), `2025: $4,097,261.09` (`4.1M`), `2026: $2,717,287.19` (`2.72M`).
- **Business Interpretation:** Revenue expanded rapidly through 2022–2024 as cumulative active subscriptions stacked, plateauing around ~$307K–$317K/month in 2025–2026 as new cohort additions balanced expiring/ending periods.
- **Why It Matters:** Plateauing monthly revenue alongside steady signup volume signals that further growth requires higher conversion, tier upgrades, or lower churn/payment failures.
- **Practical Recommendation:** Implement automated dunning/retry workflows for the `$794,742.00` in Failed payments (`4.99%` of transactions) and follow up on the `75` paid-plan users with zero successful transactions.
- **Source & Limitations:** `Q14` in `sql queries/Product Analysis (SaaS).sql`; `transactions.csv`.

#### Q15. Revenue by Subscription Plan
- **Business Question:** Which subscription plans generate the most realized revenue?
- **KPI & Calculation:** `SUM(t.amount)` joined on `s.subscription_id = t.subscription_id` where `t.transaction_status = 'Successful'`, grouped by `s.plan_type`.
- **Verified Numerical Result:**
  - `Pro` (`$49/mo`): **$5,621,953.38** (`39.38%` of realized revenue) — *(Power BI all-status: `$6,125,526.38` / `6.1M`)*
  - `Basic` (`$19/mo`): **$4,934,219.51** (`34.57%`) — *(Power BI all-status: `$5,372,131.51` / `5.4M`)*
  - `Enterprise` (`$149/mo`): **$3,718,470.14** (`26.05%`) — *(Power BI all-status: `$4,047,760.14` / `4.0M`)*
  - `Free` (`$0/mo`): **$0.00** (no billing transactions generated)
  *(Exact match to old `Business_Insights.md` Q15 and `EDA.ipynb` Cell 14 8.5.)*
- **Business Interpretation:** `Pro` is the top revenue engine despite having less than half as many subscriptions as `Basic` (`17,980` vs. `40,899`), while `Enterprise` contributes over a quarter of total revenue (`26.05%`) from just `3,919` subscriptions (`2.31%` of total records).
- **Why It Matters:** Moving customers up one plan tier (`Basic → Pro` or `Pro → Enterprise`) yields disproportionate revenue leverage (`2.58x` and `3.04x` monthly price jumps).
- **Practical Recommendation:** Focus expansion playbooks on `Basic → Pro` and `Pro → Enterprise` upgrade triggers (e.g., Collaboration & Reporting quotas).
- **Source & Limitations:** `Q15` in `sql queries/Product Analysis (SaaS).sql`; `subscriptions.csv`, `transactions.csv`.

#### Q16. Top Customers by Revenue
- **Business Question:** Which individual customers contribute the most realized revenue?
- **KPI & Calculation:** `SUM(amount)` where `transaction_status = 'Successful'` grouped by `user_id`, `ORDER BY total_revenue DESC LIMIT 20`.
- **Verified Numerical Result:**
  - #1 customer (`user_id = 109166`): **$5,848.12**
  - #2 customer (`user_id = 112161`): **$5,811.00**
  - #3 customer (`user_id = 148167`): **$5,364.00**
  - Top 20 customers range from **$4,783.68** to **$5,848.12**, totaling **$101,750.31** (**0.71%** of `$14,274,643.03` realized revenue).
  - Across all **39,050** users with successful transactions: mean = **$365.55**, median = **$209.00**, 90th percentile = **$784.00**.
  *(Exact match to old `Business_Insights.md` Q16 top figures; **corrected context** regarding revenue concentration.)*
- **Business Interpretation:** Unlike B2B enterprise models with heavy whale risk, revenue is broadly distributed across tens of thousands of mid- and small-value accounts; the top 20 accounts represent under 1% of total revenue.
- **Why It Matters:** Churn of a few top accounts does not pose existential concentration risk, so retention strategies must scale programmatically across the broader paid base.
- **Practical Recommendation:** Use automated lifecycle triggers rather than high-touch manual account management for the median `$209`–`$784` customer segment, reserving dedicated support for Enterprise accounts (`$149/mo`).
- **Source & Limitations:** `Q16` in `sql queries/Product Analysis (SaaS).sql`; `transactions.csv`. Payment method distribution (`Credit Card 35.05%`, `UPI 25.08%`, `Debit Card 19.93%`, `PayPal 11.98%`, `Bank Transfer 7.97%`) shows broad payment diversity.

---

### 5.6 Subscription and Customer Lifecycle (`Q12`, `Q13`)

#### Q12. Subscription Plan Distribution
- **Business Question:** How are subscriptions distributed across Free, Basic, Pro, and Enterprise plans?
- **KPI & Calculation:** `COUNT(DISTINCT user_id)` and `COUNT(*)` in `subscriptions` grouped by `plan_type`.
- **Verified Numerical Result (`169,981` total subscription periods across `100,000` distinct users):**
  - `Free`: **70,551** distinct users, **107,183** records (`63.06%`)
  - `Basic`: **27,791** distinct users, **40,899** records (`24.06%`)
  - `Pro`: **11,728** distinct users, **17,980** records (`10.58%`)
  - `Enterprise`: **2,438** distinct users, **3,919** records (`2.31%`)
  *(Exact match to old `Business_Insights.md` Q12 numbers; **factual wording corrected**.)*
- **Correction to Old Document:** Old `Business_Insights.md` stated *"Free is the most widely held initial plan with 70,551 users"*. In fact, **70,074** users started on `initial_plan = 'Free'` (`users.csv`), while **70,551** users *ever* held a `Free` record in `subscriptions.csv` (including `477+` users who downgraded from Basic to Free). The sum of distinct users across plans (`112,508`) exceeds `100,000` because plan-switchers appear in multiple tiers.
- **Subscription & Renewal Status Breakdown:** `Ended/Renewed: 79,934`, `Active/Renewed: 53,452`, `Expired/Not Renewed: 17,529`, `Active/Pending: 9,642`, `Cancelled/Cancelled: 9,424`.
- **Source & Limitations:** `Q12` in `sql queries/Product Analysis (SaaS).sql`; `subscriptions.csv`.

#### Q13. Subscription Plan Transitions
- **Business Question:** How many users upgrade or downgrade between subscription plans?
- **KPI & Calculation:** `LAG(plan_type) OVER (PARTITION BY user_id ORDER BY start_date)` in `subscriptions` where `previous_plan IS NOT NULL AND previous_plan != plan_type`. *(Verified zero same-day duplicate `start_date` rows per user, so ordering is deterministic.)*
- **Verified Numerical Result (`69,981` subsequent subscription periods: `57,324` same-plan renewals + `12,657` plan transitions):**
  - **Upgrades (`11,898` total, `94.00%` of transitions):**
    - `Free → Basic`: **7,818**
    - `Basic → Pro`: **2,266**
    - `Free → Pro`: **1,408**
    - `Pro → Enterprise`: **406**
  - **Downgrades (`759` total, `6.00%` of transitions):**
    - `Basic → Free`: **585**
    - `Pro → Basic`: **130**
    - `Enterprise → Pro`: **44**
  *(Exact match to old `Business_Insights.md` Q13.)*
- **Business Interpretation:** Expansion motion strongly outweighs contraction (`15.7` upgrades per downgrade), led by `Free → Basic` (`61.77%` of all transitions).
- **Why It Matters:** Free accounts serve as an effective feeder pipeline into Basic and Pro when retained across multiple billing periods.
- **Practical Recommendation:** Target `Basic` users approaching renewal (`53,452` active/renewed records) with Pro-tier feature trials to accelerate the `Basic → Pro` (`2,266`) upgrade path.
- **Source & Limitations:** `Q13` in `sql queries/Product Analysis (SaaS).sql`; `subscriptions.csv`.

---

### 5.7 Retention and Churn (`Q17`, `Q18`, `Q19`, `Q20`)

#### Q17. Overall Customer Churn Rate
- **Business Question:** What is the overall customer churn rate?
- **KPI & Calculation:** `100.0 * COUNT(*) FILTER (WHERE account_status = 'Churned') / COUNT(DISTINCT user_id)` in `users`.
- **Verified Numerical Result:** **9,984** churned users out of **100,000** = **9.98%** (`Active: 71,942` / `71.94%`, `Inactive: 18,074` / `18.07%`). *(Exact match to old `Business_Insights.md` Q17.)*
- **Source & Limitations:** `Q17` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`. Snapshot status only; does not represent monthly or annual churn rate.

#### Q18. Churn by Subscription Plan (Reconciled with Power BI)
- **Business Question:** Which subscription plans have the highest churn?
- **KPI & Calculation:**
  - **SQL Q18 (`subscriptions.plan_type`):** `100.0 * COUNT(DISTINCT CASE WHEN u.account_status = 'Churned' THEN u.user_id END) / COUNT(DISTINCT u.user_id)` grouped by `s.plan_type`.
  - **Power BI Page 3 (`users.initial_plan`):** Snapshot churn grouped by `users[initial_plan]`.
- **Verified Numerical Comparison:**

| Plan Tier | SQL Q18 Distinct Users (`subscriptions.plan_type`) | SQL Q18 Churn (%) | Power BI `users.initial_plan` Users | Power BI `initial_plan` Churn (%) |
|---|---:|---:|---:|---:|
| **Free** | 70,551 | **10.06%** | 70,074 | **10.09%** (`10.1%` in `page_3.png`) |
| **Basic** | 27,791 | 8.64% | 19,876 | 9.83% (`9.8%` in `page_3.png`) |
| **Pro** | 11,728 | **8.44%** | 8,018 | 9.70% (`9.7%` in `page_3.png`) |
| **Enterprise** | 2,438 | 8.82% | 2,032 | **9.01%** (`9.0%` in `page_3.png`) |

- **Supplemental Finding (Ever-Paid vs. Free-Only Users):** Users who never held a paid subscription (`60,875` Free-only users) show **10.75%** churn (`6,544` churned) and `69.30%` Active status, whereas users who ever held a paid plan (`39,125` users) show **8.79%** churn (`3,440` churned) and `76.05%` Active status.
- **Business Interpretation:** Free-tier users exhibit the highest churn (`10.06%`–`10.75%`), while paid subscribers—especially `Pro` (`8.44%` in Q18)—are more retained. Note that Q18 appears lower for Basic/Pro/Enterprise (`8.44%–8.82%`) than `initial_plan` (`9.01%–9.83%`) because `Active` users had more subscription periods (`1–4` vs. `1–3` for `Churned`) and therefore greater opportunity to upgrade into Basic/Pro/Enterprise.
- **Source & Limitations:** `Q18` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`, `subscriptions.csv`.

#### Q19. Customer Retention by Acquisition Channel
- **Business Question:** Which acquisition channels have the best customer retention?
- **KPI & Calculation:** `100.0 * COUNT(*) FILTER (WHERE account_status != 'Churned') / COUNT(DISTINCT user_id)` grouped by `acquisition_channel`.
- **Verified Numerical Result:** Retention spans a narrow `0.60` percentage-point range: `Instagram: 90.32%`, `Facebook Ads: 90.25%`, `Google Ads: 90.22%`, `Email: 89.95%`, `LinkedIn: 89.89%`, `Referral: 89.82%`, `Organic Search: 89.72%`. *(Exact match to old `Business_Insights.md` Q19.)*
- **Business Interpretation:** Retention does not meaningfully differ by acquisition channel in this synthetic dataset.
- **Source & Limitations:** `Q19` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`. Treats `Inactive` (`18,074` users) as retained (`account_status != 'Churned'`); if strictly counting `Active` (`account_status = 'Active'`), overall active rate is `71.94%`.

#### Q20. Product Engagement vs. Customer Churn
- **Business Question:** How does product engagement differ between active, inactive, and churned users?
- **KPI & Calculation:** `AVG(session_duration_minutes)` and `AVG(pages_viewed)` grouped by `u.account_status`.
- **Verified Numerical Result:**
  - `Active` (`71,942` users, `6,522,405` sessions, `90.66` sessions/user): **17.10** min/session, **3.58** pages/session
  - `Churned` (`9,984` users, `445,336` sessions, `44.60` sessions/user): **10.31** min/session, **2.39** pages/session
  - `Inactive` (`18,074` users, `544,488` sessions, `30.13` sessions/user): **9.73** min/session, **2.30** pages/session
  *(Exact match to old `Business_Insights.md` Q20.)*
- **Business Interpretation:** Active users average ~2x–3x as many total sessions per user, ~70% longer sessions, and ~50% more pages per session than Churned and Inactive accounts. Notably, `Inactive` users (`18.07%` of the user base) exhibit even lower per-user session volume (`30.13`) and duration (`9.73` min) than `Churned` users—representing a large latent churn risk.
- **Practical Recommendation:** Monitor drops below `12` minutes/session or `3` pages/session and re-engage `Inactive` accounts before they formally cancel.
- **Source & Limitations:** `Q20` in `sql queries/Product Analysis (SaaS).sql`; `users.csv`, `sessions.csv`.

---

### 5.8 Customer Support and Experience (`Q21`, `Q24`)

#### Q21. Support Activity and Churn
- **Business Question:** Is higher support activity associated with higher customer churn?
- **KPI & Calculation:** `COUNT(*)` in `support_tickets` per `user_id` joined (`RIGHT JOIN`) to `users`, computing `100.0 * COUNT(*) FILTER (WHERE u.account_status = 'Churned') / COUNT(*)`.
- **Verified Numerical Result:**
  - `No Ticket`: **71,987** users, **5,505** churned → **7.65%** churn
  - `1 Ticket`: **22,002** users, **2,974** churned → **13.52%** churn
  - `2 Tickets`: **4,735** users, **1,063** churned → **22.45%** churn
  - `3+ Tickets`: **1,276** users, **442** churned → **34.64%** churn *(granularity: `3`: `31.80%`, `4`: `39.91%`, `5`: `56.00%`)*
  *(Exact match to old `Business_Insights.md` Q21.)*
- **Business Interpretation:** Churn rate scales sharply with ticket frequency—users with 3+ tickets churn at **4.5x** the rate of zero-ticket users (`34.64%` vs. `7.65%`).
- **Why It Matters:** Repeat support contacts are an immediate, actionable early-warning signal for customer health teams.
- **Practical Recommendation:** Trigger proactive customer success outreach whenever a user opens a **2nd** support ticket (`22.45%` churn risk) rather than waiting for a 3rd escalation.
- **Source & Limitations:** `Q21` in `sql queries/Product Analysis (SaaS).sql`; `support_tickets.csv`, `users.csv`. Simulated ticket generation (`expected_tickets = 0.55` for Churned vs. `0.25` for Active) produces this association; association is non-causal.

#### Q24. Support Ticket Categories and Customer Outcomes
- **Business Question:** Which support-ticket categories are most common, and how do resolution time, rating, and churn compare?
- **KPI & Calculation:** Ticket counts, distinct affected users, `AVG(resolution_time_hours)`, `AVG(customer_rating)`, and distinct churned users grouped by `category`.
- **Verified Numerical Result (`35,673` total tickets across `28,013` affected users; overall mean resolution `22.47` hrs, mean rating `3.94` across `28,548` rated tickets):**

| Category | Tickets | Share (%) | Affected Users | Avg Resolution (Hrs) | Avg Rating | Churned Users | Churned / Affected (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Technical Issue** | 9,981 | 27.98% | 9,255 | 22.45 | 3.94 | **1,614** | 17.44% |
| **Login / Access** | 6,484 | 18.18% | 6,196 | 22.63 | 3.94 | 1,171 | **18.90%** |
| **Billing** | 5,289 | 14.83% | 5,099 | 22.35 | 3.94 | 939 | 18.42% |
| **Performance** | 4,182 | 11.72% | 4,059 | 22.49 | 3.95 | 741 | 18.26% |
| **Feature Request** | 3,599 | 10.09% | 3,493 | 22.30 | 3.95 | 609 | 17.43% |
| **Account Issue** | 3,261 | 9.14% | 3,195 | 22.57 | 3.93 | 594 | 18.59% |
| **Integration** | 2,877 | 8.06% | 2,813 | 22.52 | 3.94 | 501 | 17.81% |

  *(Exact match to old `Business_Insights.md` Q24.)*
- **Supplemental Priority & Rating Check:** Resolution time and rating vary strongly by priority (`Urgent`: `7.89h` / `4.29` rating; `High`: `12.12h` / `4.19`; `Medium`: `19.96h` / `4.00`; `Low`: `35.66h` / `3.62`). Meanwhile, **7,125 tickets (`19.97%`)** are `Open` (`3,568`) or `Pending` (`3,557`) and carry `NULL` `customer_rating` by design.
- **Business Interpretation:** `Technical Issue` (`27.98%`), `Login / Access` (`18.18%`), and `Billing` (`14.83%`) account for **60.98% (`21,754`)** of all support volume and the majority of ticket-associated churn (`18.90%` churned-to-affected ratio on `Login / Access`). Slower resolution on `Low` (`35.66h`) and `Medium` (`19.96h`) priority queues corresponds to lower CSAT (`3.62` and `4.00`).
- **Practical Recommendation:** Invest in self-service SSO/password recovery (`Login / Access`), automated billing retries/receipt clarity (`Billing`), and in-app diagnostics (`Technical Issue`) to deflect the top 61% of ticket volume.
- **Source & Limitations:** `Q24` in `sql queries/Product Analysis (SaaS).sql`; `support_tickets.csv`, `users.csv`.

---

## 6. Strategic Business Recommendations

*(Note: Expected impact directions below are **analytical hypotheses** grounded in observed repository data—no financial projections or fabricated improvement percentages are claimed.)*

### 6.1 Marketing Acquisition
- **Supporting Evidence:** `LinkedIn` (`$28.03`/conv) and `Google Ads` (`$23.89`/conv) consume **$26.10M (`76.19%`)** of total marketing spend (`$34.26M`), yet unique user-to-paid conversion (`39.54%` and `39.10%`) is virtually identical to `Referral` (`39.38%`, `$1.05`/conv) and `Email` (`39.17%`, `$0.28`/conv) (Q11, Q22, Q23).
- **Business Problem:** Heavy spend concentration in high-cost paid channels without incremental paid conversion lift or retention lift (Q19).
- **Proposed Action:** Rebalance acquisition testing toward Referral programs and Email capture/nurture flows while auditing paid search/LinkedIn sub-campaigns against downstream paid subscriber conversion.
- **Expected Direction of Impact:** *Hypothesis:* Lower blended acquisition spend per paying user while maintaining or improving signup quality.
- **KPI to Monitor:** True Cost per Paying Subscriber (`channel_spend / unique_paid_users`), Q11 User-to-Paid Conversion Rate, Marketing CTR/CVR.
- **Experiment / Validation Needed:** Controlled geo- or channel-level holdout/incrementality test reallocating marginal LinkedIn/Google Ads spend to Referral incentives and measuring 60-day paid conversion.
- **Priority & Rationale:** **High** — addresses `76%` of marketing spend with immediate efficiency opportunity.

### 6.2 Funnel Optimization
- **Supporting Evidence:** Core funnel drop-off is **20.43%** (`20,029` users) between `dashboard_view` (`98,044`) and `project_created` (`78,015`), and **18.92%** (`14,764` users) between `project_created` and `team_invited` (`63,251`) (Q9, Q10).
- **Business Problem:** One in five users reaches the product dashboard but never creates a project, blocking core workflow adoption.
- **Proposed Action:** Add role-based quick-start project templates on first dashboard load and a 1-click teammate invite prompt immediately after project creation.
- **Expected Direction of Impact:** *Hypothesis:* Increased `dashboard → project_created` completion rate and downstream multi-user collaboration.
- **KPI to Monitor:** Dashboard-to-Project Conversion (`project_users / dashboard_users`), Project-to-Collaboration Conversion (`collaboration_users / project_users`), Time-to-First-Project.
- **Experiment / Validation Needed:** A/B test guided empty-state checklist vs. current dashboard experience for newly signed-up users, tracking sequential event timestamps.
- **Priority & Rationale:** **High** — targets the largest numerical drop-off (`20,029` users) in the core product funnel.

### 6.3 Product Engagement
- **Supporting Evidence:** `Authentication` (`51.06%`) and `Dashboard` (`25.39%`) represent `76.45%` of all `14.71M` events, while sticky capabilities (`Project Management` `2.61%`, `Collaboration` `1.39%`, `Integrations` `1.38%`) remain low-frequency; `Mobile` (`41.67%`) and `Tablet` (`8.09%`) represent nearly half of all `7.51M` sessions (Q7, Device split).
- **Business Problem:** Most sessions stay surface-level (`login` + `dashboard_view`) without deeper workflow adoption.
- **Proposed Action:** Embed feature-discovery prompts for `Reporting`, `Collaboration`, and `Integrations` inside dashboard workflows and ensure full mobile-web parity for project actions.
- **Expected Direction of Impact:** *Hypothesis:* Higher feature breadth per active user and migration of Low/Medium users toward High engagement.
- **KPI to Monitor:** Weekly active feature breadth per user, `%` of sessions triggering ≥1 core feature beyond `Authentication`/`Dashboard`, Mobile vs. Desktop activation parity.
- **Experiment / Validation Needed:** Feature-nudge experiment measuring whether prompting `Integrations`/`Reporting` increases 30-day session retention and paid upgrades.
- **Priority & Rationale:** **Medium** — reinforces both activation and long-term retention.

### 6.4 Paid Conversion
- **Supporting Evidence:** High-engagement users (`100+` sessions) convert at **43.51%** vs. **34.54%** for Low-engagement users (`<40` sessions) (Q8), and **70,074** users start on `Free` with **7,818** `Free → Basic` and **2,266** `Basic → Pro` upgrades recorded (Q12, Q13).
- **Business Problem:** `60,875` users remain Free-only (`10.75%` churn), and `Inactive` accounts (`18,074`) average only `30.13` sessions and `9.73` min/session.
- **Proposed Action:** Implement usage-triggered upgrade prompts (when Free users create projects, hit reporting needs, or invite collaborators) and target Medium-engagement Free users (`40–99` sessions) with time-boxed Pro trials.
- **Expected Direction of Impact:** *Hypothesis:* Higher `Free → Basic` / `Free → Pro` upgrade velocity among engaged Free users.
- **KPI to Monitor:** Unique User-to-Paid Conversion Rate (Q11), Upgrade Transition Count (`Free → Basic`, `Free → Pro`, `Basic → Pro`), Trial-to-Paid Rate.
- **Experiment / Validation Needed:** Triggered paywall/trial A/B test comparing engagement-based upgrade prompts against static pricing banners.
- **Priority & Rationale:** **High** — `Pro` (`$49/mo`) and `Basic` (`$19/mo`) account for `73.95%` of realized revenue.

### 6.5 Revenue Optimization & Payment Recovery
- **Supporting Evidence:** **$794,742.00** in `Failed` payments (`22,258` rows) and **$476,033.00** in `Pending` payments (`13,277` rows) account for **8.17% (`$1.27M`)** of gross transaction value; **75 paid-plan users** have `$0` in successful transactions; `Pro` generates the highest realized revenue (**$5.62M**, `39.38%`), while refunds represent `$165,181.97` (`1.14%` of successful gross payments) (Q15, Reconciliation 3A/3B).
- **Business Problem:** Involuntary payment failures and unresolved pending transactions create silent revenue leakage and mask true collection performance when dashboards fail to filter `transaction_status = 'Successful'`.
- **Proposed Action:** Deploy automated smart payment retries, pre-expiration card update reminders, and backup payment prompts (`UPI`/`PayPal`/`Credit Card`), and standardize all reporting on `transaction_status = 'Successful'`.
- **Expected Direction of Impact:** *Hypothesis:* Recovery of a meaningful portion of failed/pending subscription charges and fewer involuntary cancellations.
- **KPI to Monitor:** Payment Failure Rate (`Failed / Total Transactions`), Recovery Rate on Retried Payments, Realized Net Revenue (`Successful`), Net Refunds (`$`).
- **Experiment / Validation Needed:** A/B test multi-day dunning + email/in-app retry reminders on failed renewals vs. standard single-attempt billing.
- **Priority & Rationale:** **High** — directly targets `$1.27M` of non-collected billing without needing new user acquisition.

### 6.6 Retention
- **Supporting Evidence:** `Inactive` accounts (`18,074` users, `18.07%` of user base) show lower session duration (`9.73` min) and pages (`2.30`) than `Churned` users (`10.31` min, `2.39`), while `Active` users average `17.10` min and `3.58` pages (Q20). Free-only users churn at **10.75%** vs. **8.79%** for ever-paid users, and Low-engagement users churn at **13.90%** vs. **2.18%** for High-engagement users.
- **Business Problem:** Nearly one-fifth of the user base is already `Inactive` with severely depressed engagement, while snapshot `account_status` prevents proactive time-windowed cohort alerts.
- **Proposed Action:** Instrument dated status-transition logging (`churn_date`, `last_active_date`) and build an automated reactivation campaign when active users' trailing 30-day session duration or frequency drops below engagement thresholds.
- **Expected Direction of Impact:** *Hypothesis:* Earlier interception of slipping accounts and measurable cohort retention tracking.
- **KPI to Monitor:** Trailing 30-day Active Rate, Reactivation Rate of `Inactive` users, Dated 30/60/90-day Cohort Retention.
- **Experiment / Validation Needed:** Lifecycle email + in-app workflow nudge test for users entering 14+ days of inactivity.
- **Priority & Rationale:** **Medium–High** — protects both the `71,942` Active base and the `18,074` at-risk Inactive cohort.

### 6.7 Customer Support
- **Supporting Evidence:** Users with `0` tickets churn at **7.65%**, `1` ticket **13.52%**, `2` tickets **22.45%**, `3+` tickets **34.64%**, and `5` tickets **56.00%** (Q21). `Technical Issue` (`9,981` tickets, `1,614` churned), `Login / Access` (`6,484`, `1,171` churned), and `Billing` (`5,289`, `939` churned) make up **60.98%** of all tickets, and **7,125 (`19.97%`)** tickets remain `Open`/`Pending` without CSAT ratings (Q24).
- **Business Problem:** High ticket burden in repeatable operational areas (`Login / Access`, `Billing`, `Technical Issue`) and slow turnaround on `Low` (`35.66h`, rating `3.62`) / `Medium` (`19.96h`, rating `4.00`) priorities coincide with steep churn escalation.
- **Proposed Action:** Build self-service SSO/password recovery (`Login / Access`), transparent billing/invoice portals (`Billing`), automated escalation for any user opening a **2nd ticket**, and SLA targets to clear the `7,125` `Open`/`Pending` backlog.
- **Expected Direction of Impact:** *Hypothesis:* Reduced repeat ticket volume (`2+` tickets), faster median resolution times, and higher CSAT.
- **KPI to Monitor:** Repeat Ticket Rate (`% users with 2+ tickets`), Backlog Share (`(Open + Pending) / Total Tickets`), Median Resolution Time by Priority, Post-Resolution Rating.
- **Experiment / Validation Needed:** Self-service login/billing deflection rollout measuring ticket volume per 1,000 active users and 60-day post-ticket churn rate.
- **Priority & Rationale:** **High** — targets the strongest observable churn risk gradient in the dataset (`7.65% → 34.64%+`).

---

## 7. Business Questions Requiring Further Investigation

1. **Sequential Funnel Ordering & Time-to-Activate:** With timestamped ordering of `login → dashboard_view → project_created → team_invited`, what percentage of users complete activation within their first 7 days vs. over months?
2. **True Cohort Retention & Churn Hazard:** If dated `churn_date` and `inactive_date` logs were captured, how does Month-1/Month-3/Month-12 retention differ across signup cohorts and subscription tiers?
3. **True Paid-Subscriber CAC & Payback Period:** What portion of the `$34.26M` marketing spend maps to actual unique user acquisitions (`100,000`) and paying subscribers (`39,125`) once simulated impression-level conversions are replaced by real ad-account billing?
4. **Causal Impact of Support vs. Product Friction:** Do support tickets *cause* churn (e.g., unresolved `Technical Issue` / `Login / Access`), or do dissatisfied users file tickets shortly before cancelling?
5. **Failed Payment Recovery Behavior:** Of the `$794,742.00` in `Failed` transactions (`22,258` rows) and `$476,033.00` in `Pending` transactions (`13,277` rows), how many users subsequently recover vs. churn?

---

## 8. Data Quality, Limitations and Assumptions

### 8.1 Verified Dataset Audit (`2022-01-01` to `2026-08-31`)

All 7 CSVs in `data/raw/` were verified via `verify_all_datasets.py` and DuckDB `1.5.4`:

| Dataset | Rows | Distinct Users | Primary Key Unique | Foreign Keys Valid | Actual Date Coverage | Missing Values |
|---|---:|---:|---|---|---|---|
| `users.csv` | 100,000 | 100,000 | Yes (`user_id`) | — | `2022-01-01` .. `2026-08-31` | 0 |
| `sessions.csv` | 7,512,229 | 100,000 | Yes (`session_id`) | `user_id` → `users`: Yes | `2022-01-01` .. `2026-08-31` | 0 |
| `product_events.csv` | 14,713,576 | 100,000 | Yes (`event_id`) | `user_id` → `users`, `session_id` → `sessions`: Yes | `2022-01-01` .. `2026-08-31` | 0 |
| `subscriptions.csv` | 169,981 | 100,000 | Yes (`subscription_id`) | `user_id` → `users`: Yes | `start`: `2022-01-01`..`2026-08-31`; `end`: `2022-02-01`..`2026-08-31` | 0 |
| `transactions.csv` | 445,665 | 39,125 | Yes (`transaction_id`) | `user_id` → `users`, `subscription_id` → `subscriptions`: Yes | `2022-01-01` .. `2026-08-31` | 0 |
| `marketing_campaigns.csv` | 100,000 | 100,000 | Yes (`campaign_id`) | `user_id` → `users`: Yes | `2022-01-01` .. `2026-08-31` | 0 |
| `support_tickets.csv` | 35,673 | 28,013 | Yes (`ticket_id`) | `user_id` → `users`: Yes | `2022-01-09` .. `2026-08-31` | `customer_rating`: 7,125 (`Open` + `Pending`) |

### 8.2 Power BI Template Discrepancies (`SaaS_Analytics_Dashboards.pbit` Static Audit)

Static inspection of `DataModelSchema` and `Report/definition/` inside `SaaS_Analytics_Dashboards.pbit` (32 visible measures, 2 calculated columns, 15 non-hidden relationships, 3 pages) identified the following discrepancies. **Note:** `SaaS_Analytics_Dashboards.pbit` has **not** been refreshed or tested live in Power BI Desktop in this workspace; its screenshots (`assets/Dashboards/*.png`) reflect the original author's PostgreSQL export:

1. **`Total Revenue` & Downstream Revenue Measures (Unfiltered Status):** `Total Revenue` evaluates `SUM(transactions[amount])` without filtering `transactions[transaction_status] = "Successful"`, causing `Total Revenue` (`$15.55M`), `Previous Month Revenue`, `MoM Revenue Growth %`, `Cumulative Revenue`, `Yearly Revenue Trend`, and `Revenue by Subscription Plan` (`Pro $6.1M`, `Basic $5.4M`, `Enterprise $4.0M` in `page_3.png`) to include `$1.27M` of `Failed` and `Pending` transactions.
2. **`Marketing Spend` Date-Relationship Mismatch:** `Marketing Spend` invokes `USERELATIONSHIP(Calendar[Date], transactions[transaction_date])` instead of `marketing_campaigns[campaign_date]`, so `Date Range` slicers on Page 3 do not filter `Marketing Spend` or `Cost per Conversion`.
3. **`Funnel Order` Calculated Column Labels:** `product_events[Funnel Order]` maps `"Login"` and `"Project"`, which do not exist in `product_events[feature_name]` (`"Authentication"` and `"Project Management"`), causing those two stages to default to `99`. (The funnel visual itself sorts by `[Funnel Users]` descending, so `page_2.png` still displays properly.)
4. **Inactive `sessions[user_id] → users[user_id]` Relationship:** `sessions` links actively to `Calendar[Date]`, while `sessions[user_id] → users[user_id]` and `product_events[session_id] → sessions[session_id]` are inactive. As a result, user-attribute slicers on Page 2 (`users[country]`, `users[account_status]`, `users[initial_plan]`) do not directly filter session metrics (`total_sessions`, `Avg Duration Time`, `Avg page per session`, `Sessions Trend by Device Type`).
5. **`User Journeys` Duplicate Row & Negative Drop-off:** `User Journeys` defines both `"Dashboard → Project"` and `"Dashboard → Project Management"` (both querying `feature_name = "Project Management"`), and `"Project → File Management"` shows `-0.03%` (`78,015` vs. `78,038` distinct users) because feature events are sampled independently.
6. **Power BI Connection Dependency:** `.pbit` partitions point to `PostgreSQL.Database("localhost", "Product Analytics (SaaS)")` and drop FK navigation columns (`Table.RemoveColumns(..., {"public.users", ...})`). See [powerbi/csv_power_query_setup.md](powerbi/csv_power_query_setup.md) for local CSV Power Query expressions and exact DAX alignment fixes.

### 8.3 Analytical Assumptions & Synthetic Data Boundaries

- **Independent Attribute Sampling in `users.csv`:** `country`, `age_group`, `gender`, `acquisition_channel`, `device_type`, `initial_plan`, and `account_status` were sampled independently (`np.random.choice`), explaining why paid conversion and retention vary by `<1` percentage point across channels and countries.
- **Non-Causal Associations:** Behavioral correlations (e.g., engagement vs. conversion/churn; support tickets vs. churn) are engineered patterns in the synthetic generators (`generate_sessions.py`, `generate_support.py`) and **do not establish causation**.
- **2026 Partial Calendar Year:** The dataset ends on `2026-08-31` (8 months of 2026 vs. 12 months in 2022–2025), so annual 2026 totals (`14,292` signups, `$2.49M` realized revenue) must not be compared directly to full-year 2025 without annualizing or comparing Jan–Aug YoY.

---

## 9. Analytical Methodology and Reproducibility

- **Synthetic Data Generation:** `python src\generate_all.py` generates `sessions.csv`, `product_events.csv`, and `transactions.csv` deterministically (`seed=42`) while preserving the 4 committed CSVs (`--force` regenerates all 7).
- **Local SQL Verification (DuckDB — Primary Workflow):** `python src\run_sql_local.py` registers all 7 CSVs as DuckDB views and executes all 24 SQL queries directly from `sql queries/Product Analysis (SaaS).sql` with zero database server setup.
  - All `24/24` queries executed cleanly in DuckDB `1.5.4` (Python `3.14.6`) against the full generated CSVs.
- **Python Exploratory Data Analysis:** `notebooks/EDA.ipynb` validates schemas, missing values, foreign keys, and plots across `users`, `sessions`, `subscriptions`, `transactions`, `marketing_campaigns`, `support_tickets`, and a `100,000`-row sample of `product_events`.
  - All 8 code cells executed sequentially in Python `3.11.9` (`pandas 3.0.5`, `MPLBACKEND=Agg`, 14 plots rendered); `.venv` execution via `jupyter nbconvert` was blocked on this host by Windows Application Control on newly installed `.pyd` files (`ops_dispatch`).
- **PostgreSQL & Power BI Desktop Status:** Live PostgreSQL server execution and live Power BI Desktop `.pbit` refresh were **not executed** because PostgreSQL is omitted per zero-infrastructure workflow and Power BI Desktop requires interactive GUI authentication/refresh.

---

## 10. Final Business Takeaways

1. **Separating Realized Revenue from Gross Billing Matters:** Filtering `transactions` to `transaction_status = 'Successful'` reduces reported revenue from **$15.55M** (Power BI unadjusted) to **$14.27M** realized net revenue, exposing **$1.27M (`8.17%`)** in Failed/Pending payment leakage—a top operational priority.
2. **Focus Funnel Fixes Where Volume Drops Most:** Dashboard-to-Project (**20.43% drop**) and Project-to-Collaboration (**18.92% drop**) represent the largest user-adoption losses across the 100,000-user base.
3. **Use Unique Paying Users (`Q11`), Not Subscription Row Counts (`Q4`):** True user-to-paid conversion is **39.13%** (`39.05%` realized), not the `62.80%` subscription-row ratio reported by Q4.
4. **Prioritize Owned Channels & Repeat-Ticket Deflection:** Email (`$0.28`/conv) and Referral (`$1.05`/conv) vastly outperform LinkedIn (`$28.03`/conv) and Google Ads (`$23.89`/conv) on campaign efficiency, while proactive intervention at `2+` support tickets (`22.45%`–`56.00%` churn) and self-service deflection for `Technical Issue` / `Login / Access` / `Billing` (`60.98%` of tickets) directly address the highest-risk user segments.
