-- =====================================================
-- PRODUCT ANALYTICS AND SAAS GROWTH — PSQL DATA LOADER
-- =====================================================
-- Run from the repository root after generating all CSVs:
--   psql -h localhost -U postgres -d "Product Analytics (SaaS)" -v ON_ERROR_STOP=1 -f "sql queries/01_schema.sql"
--   psql -h localhost -U postgres -d "Product Analytics (SaaS)" -v ON_ERROR_STOP=1 -f "sql queries/02_load_data.sql"
-- =====================================================

\copy users FROM 'data/raw/users.csv' WITH (FORMAT csv, HEADER true)
\copy sessions FROM 'data/raw/sessions.csv' WITH (FORMAT csv, HEADER true)
\copy subscriptions FROM 'data/raw/subscriptions.csv' WITH (FORMAT csv, HEADER true)
\copy marketing_campaigns FROM 'data/raw/marketing_campaigns.csv' WITH (FORMAT csv, HEADER true)
\copy support_tickets FROM 'data/raw/support_tickets.csv' WITH (FORMAT csv, HEADER true)
\copy product_events FROM 'data/raw/product_events.csv' WITH (FORMAT csv, HEADER true)
\copy transactions FROM 'data/raw/transactions.csv' WITH (FORMAT csv, HEADER true)
