-- Create analysis_v2 schema with proper structure
-- Following SOLID principles: Single Responsibility for each table/view
-- Date: August 29, 2025

-- Create schema if not exists
CREATE SCHEMA IF NOT EXISTS analysis_v2;

-- Set search path
SET search_path TO analysis_v2, public;

-- ============================================
-- AUDIT AND TRACKING TABLES (Single Responsibility)
-- ============================================

-- Calculation audit table for full traceability
CREATE TABLE IF NOT EXISTS analysis_v2.calculation_audit (
    audit_id SERIAL PRIMARY KEY,
    calculation_type VARCHAR(100) NOT NULL,
    input_parameters JSONB,
    output_results JSONB,
    confidence_level NUMERIC(3,2) CHECK (confidence_level >= 0 AND confidence_level <= 1),
    error_margin NUMERIC(10,4),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100) DEFAULT 'ai_agent',
    CONSTRAINT valid_confidence CHECK (confidence_level IS NULL OR (confidence_level >= 0 AND confidence_level <= 1))
);

-- Data quality metrics table
CREATE TABLE IF NOT EXISTS analysis_v2.data_quality_metrics (
    metric_id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL UNIQUE,
    metric_value NUMERIC,
    metric_details JSONB,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Statistical baseline storage
CREATE TABLE IF NOT EXISTS analysis_v2.statistical_baseline (
    baseline_id SERIAL PRIMARY KEY,
    metric_name VARCHAR(100) NOT NULL,
    mean_value NUMERIC,
    median_value NUMERIC,
    std_deviation NUMERIC,
    percentile_25 NUMERIC,
    percentile_75 NUMERIC,
    min_value NUMERIC,
    max_value NUMERIC,
    sample_size INTEGER,
    calculation_date DATE DEFAULT CURRENT_DATE,
    metadata JSONB
);

-- Initiative timeline mapping
CREATE TABLE IF NOT EXISTS analysis_v2.initiative_timeline (
    initiative_id INTEGER PRIMARY KEY,
    initiative_name VARCHAR(500) NOT NULL,
    initiative_category VARCHAR(100),
    announced_date DATE,
    implementation_start DATE,
    implementation_end DATE,
    affected_segments TEXT[],
    expected_impact_gbp NUMERIC,
    confidence_level NUMERIC(3,2),
    notes TEXT
);

-- ============================================
-- MATERIALIZED VIEWS FOR PERFORMANCE (DRY Principle)
-- ============================================

-- Daily GP summary with proper aggregation
CREATE MATERIALIZED VIEW IF NOT EXISTS analysis_v2.daily_gp_summary AS
SELECT 
    pnl_date,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(*) as transaction_count,
    SUM(amount_gbp) as total_gp_gbp,
    AVG(amount_gbp) as avg_gp_per_transaction,
    STDDEV(amount_gbp) as gp_std_dev,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY amount_gbp) as gp_p25,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY amount_gbp) as gp_median,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY amount_gbp) as gp_p75,
    MIN(amount_gbp) as min_gp,
    MAX(amount_gbp) as max_gp,
    -- Account level breakdowns
    SUM(CASE WHEN account_level_1 = 'Revolut Retail' THEN amount_gbp ELSE 0 END) as retail_gp,
    SUM(CASE WHEN account_level_1 = 'Revolut Business' THEN amount_gbp ELSE 0 END) as business_gp,
    SUM(CASE WHEN account_level_1 = 'Treasury' THEN amount_gbp ELSE 0 END) as treasury_gp
FROM public.transactions
GROUP BY pnl_date
ORDER BY pnl_date;

-- User cohorts for segmentation analysis
CREATE MATERIALIZED VIEW IF NOT EXISTS analysis_v2.user_cohorts AS
WITH user_metrics AS (
    SELECT 
        user_id,
        user_type,
        user_plan,
        user_country,
        COUNT(*) as transaction_count,
        SUM(amount_gbp) as total_gp,
        AVG(amount_gbp) as avg_gp,
        MIN(pnl_date) as first_transaction,
        MAX(pnl_date) as last_transaction,
        COUNT(DISTINCT pnl_date) as active_days
    FROM public.transactions
    GROUP BY user_id, user_type, user_plan, user_country
)
SELECT 
    user_id,
    user_type,
    user_plan,
    user_country,
    transaction_count,
    total_gp,
    avg_gp,
    active_days,
    CASE 
        WHEN total_gp < -1 THEN 'high_cost'
        WHEN total_gp BETWEEN -1 AND 0 THEN 'moderate_cost'
        WHEN total_gp BETWEEN 0 AND 1 THEN 'breakeven'
        WHEN total_gp > 1 THEN 'profitable'
    END as profitability_segment,
    CASE
        WHEN transaction_count >= 100 THEN 'power_user'
        WHEN transaction_count >= 20 THEN 'regular_user'
        WHEN transaction_count >= 5 THEN 'occasional_user'
        ELSE 'rare_user'
    END as activity_segment,
    CASE
        WHEN user_plan IN ('Metal', 'Ultra') THEN 'premium'
        WHEN user_plan IN ('Plus', 'Premium') THEN 'paid'
        ELSE 'free'
    END as cohort_type
FROM user_metrics;

-- ============================================
-- INDEXES FOR PERFORMANCE (YAGNI - only what we need)
-- ============================================

CREATE INDEX IF NOT EXISTS idx_daily_gp_date 
ON analysis_v2.daily_gp_summary(pnl_date);

CREATE INDEX IF NOT EXISTS idx_user_cohorts_user 
ON analysis_v2.user_cohorts(user_id);

CREATE INDEX IF NOT EXISTS idx_audit_created_at 
ON analysis_v2.calculation_audit(created_at DESC);

CREATE INDEX IF NOT EXISTS idx_audit_calc_type 
ON analysis_v2.calculation_audit(calculation_type);

-- ============================================
-- INITIAL DATA POPULATION
-- ============================================

-- Insert data quality metrics
INSERT INTO analysis_v2.data_quality_metrics (metric_name, metric_value, metric_details)
VALUES 
    ('total_records', 196187, '{"source": "public.transactions", "validated": true}'::jsonb),
    ('date_range_days', 91, '{"start": "2024-04-24", "end": "2024-07-23"}'::jsonb),
    ('unique_users', (SELECT COUNT(DISTINCT user_id) FROM public.transactions), '{"calculated": "2025-08-29"}'::jsonb)
ON CONFLICT (metric_name) 
DO UPDATE SET 
    metric_value = EXCLUDED.metric_value,
    metric_details = EXCLUDED.metric_details,
    last_updated = CURRENT_TIMESTAMP;

-- Insert 17 initiatives with proper timeline
INSERT INTO analysis_v2.initiative_timeline (initiative_id, initiative_name, initiative_category, announced_date, implementation_start)
VALUES 
    (1, 'Credit team reduced interest rates on loans (Romania, Germany, Lithuania)', 'Credit', '2024-03-01', '2024-04-01'),
    (2, 'Savings team increased interest rates for Metal & Ultra', 'Savings', '2024-03-15', '2024-04-01'),
    (3, 'Lifestyle team launched E-sims with third-party vendor', 'Lifestyle', '2024-04-01', '2024-04-15'),
    (4, 'New Pricing system reducing Stays cashback by 30%', 'Lifestyle', '2024-04-01', '2024-04-01'),
    (5, 'Bank Payments in HUF and RON - first 2 transfers free for Premium', 'Payments', '2024-03-20', '2024-04-01'),
    (6, 'Growth team vending machine campaign', 'Growth', '2024-05-01', '2024-05-15'),
    (7, 'Subscription team new benefits in Plus & Ultra plans', 'Subscriptions', '2024-04-15', '2024-05-01'),
    (8, 'Card payment vendors cost structure changes', 'Payments', '2024-04-01', '2024-04-01'),
    (9, 'New vendor for card creation and shipping', 'Operations', '2024-03-01', '2024-04-01'),
    (10, 'Business team simplified onboarding journey', 'Business', '2024-03-15', '2024-04-01'),
    (11, 'Acquiring team launched new terminal for offline payments', 'Business', '2024-05-01', '2024-06-01'),
    (12, 'Business team launched Money Market Funds', 'Business', '2024-04-15', '2024-05-01'),
    (13, 'Business team launched Scale plan for larger businesses', 'Business', '2024-03-01', '2024-03-01'),
    (14, 'Card Payments improved refund settlement speed (UK, Ireland)', 'Payments', '2024-04-01', '2024-04-15'),
    (15, 'Legal team streamlined initiative launch process', 'Operations', '2024-02-01', '2024-03-01'),
    (16, 'New loan provisions regulation in Germany (10% vs 5%)', 'Regulatory', '2024-01-01', '2024-01-01'),
    (17, 'In-house SMS notification system', 'Operations', '2024-04-01', '2024-05-01')
ON CONFLICT (initiative_id) DO NOTHING;

-- Refresh materialized views
REFRESH MATERIALIZED VIEW analysis_v2.daily_gp_summary;
REFRESH MATERIALIZED VIEW analysis_v2.user_cohorts;

-- ============================================
-- FUNCTIONS FOR CLEAN CODE (DRY Principle)
-- ============================================

-- Function to log calculations with automatic audit
CREATE OR REPLACE FUNCTION analysis_v2.log_calculation(
    p_calc_type VARCHAR,
    p_input JSONB,
    p_output JSONB,
    p_confidence NUMERIC DEFAULT NULL,
    p_error NUMERIC DEFAULT NULL
) RETURNS INTEGER AS $$
DECLARE
    v_audit_id INTEGER;
BEGIN
    INSERT INTO analysis_v2.calculation_audit 
    (calculation_type, input_parameters, output_results, confidence_level, error_margin)
    VALUES (p_calc_type, p_input, p_output, p_confidence, p_error)
    RETURNING audit_id INTO v_audit_id;
    
    RETURN v_audit_id;
END;
$$ LANGUAGE plpgsql;

-- Function to refresh all materialized views
CREATE OR REPLACE FUNCTION analysis_v2.refresh_all_views() 
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW analysis_v2.daily_gp_summary;
    REFRESH MATERIALIZED VIEW analysis_v2.user_cohorts;
    
    -- Log the refresh
    PERFORM analysis_v2.log_calculation(
        'view_refresh',
        '{"action": "refresh_all"}'::jsonb,
        '{"status": "success", "timestamp": "' || CURRENT_TIMESTAMP || '"}'::jsonb
    );
END;
$$ LANGUAGE plpgsql;

-- Grant appropriate permissions
GRANT USAGE ON SCHEMA analysis_v2 TO alexanderfedin;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA analysis_v2 TO alexanderfedin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA analysis_v2 TO alexanderfedin;