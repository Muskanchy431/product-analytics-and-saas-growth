-- =====================================================
-- PRODUCT ANALYTICS AND SAAS GROWTH — POSTGRESQL SCHEMA
-- =====================================================
-- Target database name expected by SaaS_Analytics_Dashboards.pbit:
--   "Product Analytics (SaaS)"
--
-- Foreign keys are required because Power Query in
-- SaaS_Analytics_Dashboards.pbit drops the generated
-- navigation columns (e.g. "public.users").
-- =====================================================

CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT PRIMARY KEY,
    signup_date DATE NOT NULL,
    country VARCHAR(50),
    age_group VARCHAR(20),
    gender VARCHAR(20),
    acquisition_channel VARCHAR(50),
    device_type VARCHAR(20),
    initial_plan VARCHAR(30),
    account_status VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(20) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    session_date DATE NOT NULL,
    session_start TIMESTAMP NOT NULL,
    session_duration_minutes INTEGER NOT NULL,
    pages_viewed INTEGER NOT NULL,
    device_type VARCHAR(20),
    CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS product_events (
    event_id VARCHAR(20) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    session_id VARCHAR(20) NOT NULL,
    event_date DATE NOT NULL,
    event_timestamp TIMESTAMP NOT NULL,
    event_name VARCHAR(50) NOT NULL,
    feature_name VARCHAR(50) NOT NULL,
    device_type VARCHAR(20),
    CONSTRAINT fk_events_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_events_session FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

CREATE TABLE IF NOT EXISTS subscriptions (
    subscription_id VARCHAR(20) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    plan_type VARCHAR(30) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    monthly_price NUMERIC(10,2) NOT NULL,
    subscription_status VARCHAR(30),
    renewal_status VARCHAR(30),
    CONSTRAINT fk_subscriptions_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id VARCHAR(20) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    subscription_id VARCHAR(20) NOT NULL,
    transaction_date DATE NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    payment_method VARCHAR(30),
    transaction_type VARCHAR(30),
    transaction_status VARCHAR(30),
    CONSTRAINT fk_transactions_user FOREIGN KEY (user_id) REFERENCES users(user_id),
    CONSTRAINT fk_transactions_subscription FOREIGN KEY (subscription_id) REFERENCES subscriptions(subscription_id)
);

CREATE TABLE IF NOT EXISTS marketing_campaigns (
    campaign_id VARCHAR(20) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    campaign_date DATE NOT NULL,
    campaign_name VARCHAR(100),
    channel VARCHAR(50),
    impressions BIGINT NOT NULL,
    clicks BIGINT NOT NULL,
    spend NUMERIC(14,2) NOT NULL,
    conversion INTEGER NOT NULL,
    CONSTRAINT fk_marketing_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS support_tickets (
    ticket_id VARCHAR(20) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    created_date DATE NOT NULL,
    category VARCHAR(50),
    priority VARCHAR(20),
    resolution_time_hours NUMERIC(10,2),
    ticket_status VARCHAR(30),
    customer_rating NUMERIC(3,1),
    CONSTRAINT fk_support_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);
