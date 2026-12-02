# Power BI Local CSV Connection Guide (No PostgreSQL Required)

`SaaS_Analytics_Dashboards.pbit` is configured by default to connect to a local PostgreSQL database:
`PostgreSQL.Database("localhost", "Product Analytics (SaaS)")`.

If you do **not** want to run PostgreSQL locally, you can switch all seven tables in Power BI Desktop directly to the CSV files in `data/raw/` using Power Query.

## 1. Switch Table Sources to Local CSVs in Power BI Desktop

1. Generate the missing CSVs first if not already present:
   ```powershell
   python src\generate_all.py
   ```
2. Open `SaaS_Analytics_Dashboards.pbit` in **Power BI Desktop** (click **Cancel** if prompted to connect to PostgreSQL, then open **Transform data → Power Query Editor**).
3. Create a Power Query parameter named `DataFolder` (Type: Text) pointing to your local `data\raw\` path, for example:
   `C:\Users\<YourUser>\...\Product-Analytics-and-User-Growth_SaaS-main\data\raw\`
4. For each of the seven queries (`users`, `sessions`, `product_events`, `subscriptions`, `transactions`, `marketing_campaigns`, `support_tickets`), open **Advanced Editor** and replace the `PostgreSQL.Database(...)` query with:

### `users`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "users.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"user_id", Int64.Type}, {"signup_date", type date}, {"country", type text},
        {"age_group", type text}, {"gender", type text}, {"acquisition_channel", type text},
        {"device_type", type text}, {"initial_plan", type text}, {"account_status", type text}
    })
in
    #"Changed Type"
```

### `sessions`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "sessions.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"session_id", type text}, {"user_id", Int64.Type}, {"session_date", type date},
        {"session_start", type datetime}, {"session_duration_minutes", Int64.Type},
        {"pages_viewed", Int64.Type}, {"device_type", type text}
    })
in
    #"Changed Type"
```

### `product_events`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "product_events.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"event_id", type text}, {"user_id", Int64.Type}, {"session_id", type text},
        {"event_date", type date}, {"event_timestamp", type datetime},
        {"event_name", type text}, {"feature_name", type text}, {"device_type", type text}
    })
in
    #"Changed Type"
```

### `subscriptions`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "subscriptions.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"subscription_id", type text}, {"user_id", Int64.Type}, {"plan_type", type text},
        {"start_date", type date}, {"end_date", type date}, {"monthly_price", type number},
        {"subscription_status", type text}, {"renewal_status", type text}
    })
in
    #"Changed Type"
```

### `transactions`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "transactions.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"transaction_id", type text}, {"user_id", Int64.Type}, {"subscription_id", type text},
        {"transaction_date", type date}, {"amount", type number}, {"payment_method", type text},
        {"transaction_type", type text}, {"transaction_status", type text}
    })
in
    #"Changed Type"
```

### `marketing_campaigns`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "marketing_campaigns.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"campaign_id", type text}, {"user_id", Int64.Type}, {"campaign_date", type date},
        {"campaign_name", type text}, {"channel", type text}, {"impressions", Int64.Type},
        {"clicks", Int64.Type}, {"spend", type number}, {"conversion", Int64.Type}
    })
in
    #"Changed Type"
```

### `support_tickets`
```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "support_tickets.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"ticket_id", type text}, {"user_id", Int64.Type}, {"created_date", type date},
        {"category", type text}, {"priority", type text}, {"resolution_time_hours", type number},
        {"ticket_status", type text}, {"customer_rating", type number}
    })
in
    #"Changed Type"
```

5. Click **Close & Apply** to load the CSVs into the existing model without needing PostgreSQL.

## 2. Optional DAX Alignment Fixes inside Power BI Desktop

If you want Power BI KPIs to align strictly with SQL and Python definitions:

- **`Total Revenue` (`Measure_table`)**: Filter successful transactions:
  ```dax
  Total Revenue =
  CALCULATE(
      SUM(transactions[amount]),
      transactions[transaction_status] = "Successful",
      USERELATIONSHIP(Calendar[Date], transactions[transaction_date])
  )
  ```
- **`Marketing Spend` (`Measure_table`)**: Activate the `marketing_campaigns[campaign_date]` relationship instead of `transactions[transaction_date]`:
  ```dax
  Marketing Spend =
  CALCULATE(
      SUM(marketing_campaigns[spend]),
      USERELATIONSHIP(Calendar[Date], marketing_campaigns[campaign_date])
  )
  ```
- **`Funnel Order` (`product_events` calculated column)**: Match actual `feature_name` values:
  ```dax
  Funnel Order =
  SWITCH(
      product_events[feature_name],
      "Authentication", 1,
      "Dashboard", 2,
      "Project Management", 3,
      "Collaboration", 4,
      99
  )
  ```
