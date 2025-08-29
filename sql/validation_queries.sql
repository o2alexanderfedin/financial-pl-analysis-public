-- Comprehensive Financial Data Validation Queries
-- Database: revolut_analysis
-- Table: pnl_data

-- ============================================
-- 1. STRUCTURE AND SCHEMA VALIDATION
-- ============================================

-- Check table structure and data types
SELECT 
    column_name,
    data_type,
    is_nullable,
    character_maximum_length
FROM information_schema.columns
WHERE table_name = 'pnl_data'
ORDER BY ordinal_position;

-- Count total records and verify against expected
SELECT 
    COUNT(*) as total_records,
    COUNT(DISTINCT user_id) as unique_users,
    MIN(pnl_date) as earliest_date,
    MAX(pnl_date) as latest_date,
    MAX(pnl_date) - MIN(pnl_date) + 1 as days_span,
    COUNT(DISTINCT pnl_date) as unique_dates
FROM pnl_data;

-- ============================================
-- 2. DATA COMPLETENESS ASSESSMENT
-- ============================================

-- Check for NULL values in each column
SELECT 
    COUNT(*) - COUNT(user_id) as null_user_id,
    COUNT(*) - COUNT(pnl_date) as null_pnl_date,
    COUNT(*) - COUNT(user_city) as null_user_city,
    COUNT(*) - COUNT(user_country) as null_user_country,
    COUNT(*) - COUNT(account_level_1) as null_account_level_1,
    COUNT(*) - COUNT(account_level_2) as null_account_level_2,
    COUNT(*) - COUNT(account_level_3) as null_account_level_3,
    COUNT(*) - COUNT(account_level_4) as null_account_level_4,
    COUNT(*) - COUNT(amount_gbp) as null_amount_gbp,
    COUNT(*) - COUNT(user_type) as null_user_type,
    COUNT(*) - COUNT(age_group) as null_age_group,
    COUNT(*) - COUNT(onboarded_date) as null_onboarded_date,
    COUNT(*) - COUNT(user_state) as null_user_state,
    COUNT(*) - COUNT(user_plan) as null_user_plan,
    COUNT(*) - COUNT(is_nap) as null_is_nap,
    COUNT(*) - COUNT(pnl_month) as null_pnl_month
FROM pnl_data;

-- Check for empty strings (different from NULL)
SELECT 
    SUM(CASE WHEN user_city = '' THEN 1 ELSE 0 END) as empty_user_city,
    SUM(CASE WHEN user_country = '' THEN 1 ELSE 0 END) as empty_user_country,
    SUM(CASE WHEN account_level_1 = '' THEN 1 ELSE 0 END) as empty_account_level_1,
    SUM(CASE WHEN account_level_2 = '' THEN 1 ELSE 0 END) as empty_account_level_2,
    SUM(CASE WHEN account_level_3 = '' THEN 1 ELSE 0 END) as empty_account_level_3,
    SUM(CASE WHEN account_level_4 = '' THEN 1 ELSE 0 END) as empty_account_level_4,
    SUM(CASE WHEN user_type = '' THEN 1 ELSE 0 END) as empty_user_type,
    SUM(CASE WHEN age_group = '' THEN 1 ELSE 0 END) as empty_age_group,
    SUM(CASE WHEN user_state = '' THEN 1 ELSE 0 END) as empty_user_state,
    SUM(CASE WHEN user_plan = '' THEN 1 ELSE 0 END) as empty_user_plan
FROM pnl_data;

-- ============================================
-- 3. P&L CONSISTENCY VALIDATION
-- ============================================

-- Verify total GP matches expected value (£8,343,889.13)
SELECT 
    SUM(amount_gbp) as total_gp_thousands,
    SUM(amount_gbp) * 1000 as total_gp_actual,
    ROUND(SUM(amount_gbp) * 1000, 2) as total_gp_rounded,
    ABS(ROUND(SUM(amount_gbp) * 1000, 2) - 8343889.13) as difference_from_expected
FROM pnl_data;

-- Check Revenue - Costs = GP relationship by account levels
WITH revenue_costs AS (
    SELECT 
        account_level_1,
        SUM(CASE WHEN account_level_1 IN ('Revenue', 'Income', 'Sales') 
            THEN amount_gbp ELSE 0 END) * 1000 as revenue,
        SUM(CASE WHEN account_level_1 IN ('Costs', 'Expenses', 'Cost of Sales', 'Operating Expenses') 
            THEN amount_gbp ELSE 0 END) * 1000 as costs,
        SUM(amount_gbp) * 1000 as net_gp
    FROM pnl_data
    GROUP BY account_level_1
)
SELECT 
    account_level_1,
    revenue,
    costs,
    net_gp,
    revenue + costs as calculated_gp,
    ABS((revenue + costs) - net_gp) as difference
FROM revenue_costs
ORDER BY ABS(difference) DESC;

-- Analyze account hierarchy and amounts
SELECT 
    account_level_1,
    account_level_2,
    COUNT(*) as record_count,
    SUM(amount_gbp) * 1000 as total_amount,
    AVG(amount_gbp) * 1000 as avg_amount,
    MIN(amount_gbp) * 1000 as min_amount,
    MAX(amount_gbp) * 1000 as max_amount
FROM pnl_data
GROUP BY account_level_1, account_level_2
ORDER BY account_level_1, account_level_2;

-- ============================================
-- 4. STATISTICAL ANOMALY DETECTION
-- ============================================

-- Calculate distribution statistics
WITH stats AS (
    SELECT 
        AVG(amount_gbp) as mean_amount,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount_gbp) as median_amount,
        STDDEV(amount_gbp) as std_dev,
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY amount_gbp) as q1,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY amount_gbp) as q3
    FROM pnl_data
    WHERE amount_gbp IS NOT NULL
)
SELECT 
    mean_amount * 1000 as mean_gbp,
    median_amount * 1000 as median_gbp,
    std_dev * 1000 as std_dev_gbp,
    q1 * 1000 as q1_gbp,
    q3 * 1000 as q3_gbp,
    (q3 - q1) * 1000 as iqr_gbp,
    (q1 - 1.5 * (q3 - q1)) * 1000 as lower_fence,
    (q3 + 1.5 * (q3 - q1)) * 1000 as upper_fence,
    (mean_amount - 3 * std_dev) * 1000 as lower_3sigma,
    (mean_amount + 3 * std_dev) * 1000 as upper_3sigma
FROM stats;

-- Identify outliers beyond 3 standard deviations
WITH stats AS (
    SELECT 
        AVG(amount_gbp) as mean_amount,
        STDDEV(amount_gbp) as std_dev
    FROM pnl_data
)
SELECT 
    user_id,
    pnl_date,
    account_level_1,
    account_level_2,
    amount_gbp * 1000 as amount_actual,
    (amount_gbp - s.mean_amount) / NULLIF(s.std_dev, 0) as z_score
FROM pnl_data p, stats s
WHERE ABS((amount_gbp - s.mean_amount) / NULLIF(s.std_dev, 0)) > 3
ORDER BY ABS((amount_gbp - s.mean_amount) / NULLIF(s.std_dev, 0)) DESC
LIMIT 20;

-- Check for suspicious round numbers
SELECT 
    amount_gbp * 1000 as amount,
    COUNT(*) as frequency
FROM pnl_data
WHERE MOD(amount_gbp * 1000, 1000) = 0  -- Exactly divisible by 1000
    AND amount_gbp != 0
GROUP BY amount_gbp
HAVING COUNT(*) > 5
ORDER BY COUNT(*) DESC;

-- ============================================
-- 5. BUSINESS RULES VALIDATION
-- ============================================

-- Check if costs are negative and revenue is positive
SELECT 
    account_level_1,
    CASE 
        WHEN LOWER(account_level_1) LIKE '%cost%' OR 
             LOWER(account_level_1) LIKE '%expense%' OR
             LOWER(account_level_1) LIKE '%charge%'
        THEN 'Cost Account'
        WHEN LOWER(account_level_1) LIKE '%revenue%' OR 
             LOWER(account_level_1) LIKE '%income%' OR
             LOWER(account_level_1) LIKE '%fee%' OR
             LOWER(account_level_1) LIKE '%sales%'
        THEN 'Revenue Account'
        ELSE 'Other'
    END as account_type,
    COUNT(*) as record_count,
    SUM(CASE WHEN amount_gbp > 0 THEN 1 ELSE 0 END) as positive_count,
    SUM(CASE WHEN amount_gbp < 0 THEN 1 ELSE 0 END) as negative_count,
    SUM(CASE WHEN amount_gbp = 0 THEN 1 ELSE 0 END) as zero_count,
    MIN(amount_gbp) * 1000 as min_amount,
    MAX(amount_gbp) * 1000 as max_amount,
    SUM(amount_gbp) * 1000 as total_amount
FROM pnl_data
GROUP BY account_level_1
ORDER BY account_level_1;

-- Validate user plan progression logic
SELECT 
    user_id,
    user_plan,
    MIN(pnl_date) as first_date,
    MAX(pnl_date) as last_date,
    COUNT(DISTINCT user_plan) as plan_changes
FROM pnl_data
GROUP BY user_id, user_plan
HAVING COUNT(DISTINCT user_plan) > 1
ORDER BY plan_changes DESC
LIMIT 20;

-- Check user state transitions
WITH user_states AS (
    SELECT 
        user_id,
        pnl_date,
        user_state,
        LAG(user_state) OVER (PARTITION BY user_id ORDER BY pnl_date) as prev_state
    FROM pnl_data
)
SELECT 
    prev_state,
    user_state,
    COUNT(*) as transition_count
FROM user_states
WHERE prev_state IS NOT NULL 
    AND prev_state != user_state
GROUP BY prev_state, user_state
ORDER BY transition_count DESC;

-- ============================================
-- 6. DUPLICATE AND SUSPICIOUS PATTERN DETECTION
-- ============================================

-- Find exact duplicate records
SELECT 
    user_id,
    pnl_date,
    account_level_1,
    account_level_2,
    account_level_3,
    account_level_4,
    amount_gbp,
    COUNT(*) as duplicate_count
FROM pnl_data
GROUP BY user_id, pnl_date, account_level_1, account_level_2, 
         account_level_3, account_level_4, amount_gbp
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC
LIMIT 20;

-- Find near-duplicates (same user, date, amount but different accounts)
WITH potential_dups AS (
    SELECT 
        user_id,
        pnl_date,
        amount_gbp,
        COUNT(*) as occurrence_count,
        STRING_AGG(DISTINCT account_level_1 || '-' || account_level_2, ', ') as accounts
    FROM pnl_data
    WHERE amount_gbp != 0
    GROUP BY user_id, pnl_date, amount_gbp
    HAVING COUNT(*) > 1
)
SELECT * FROM potential_dups
ORDER BY occurrence_count DESC
LIMIT 20;

-- Check for test data patterns
SELECT 
    user_id,
    COUNT(*) as record_count,
    COUNT(DISTINCT pnl_date) as days_count,
    MIN(pnl_date) as first_date,
    MAX(pnl_date) as last_date
FROM pnl_data
WHERE LOWER(user_id) LIKE '%test%' 
   OR LOWER(user_id) LIKE '%demo%'
   OR LOWER(user_id) LIKE '%sample%'
GROUP BY user_id;

-- ============================================
-- 7. DATA DISTRIBUTION ANALYSIS
-- ============================================

-- Daily GP trend analysis
SELECT 
    pnl_date,
    COUNT(*) as record_count,
    COUNT(DISTINCT user_id) as unique_users,
    SUM(amount_gbp) * 1000 as daily_gp,
    AVG(amount_gbp) * 1000 as avg_transaction
FROM pnl_data
GROUP BY pnl_date
ORDER BY pnl_date;

-- Check for missing dates in the range
WITH date_range AS (
    SELECT generate_series(
        (SELECT MIN(pnl_date) FROM pnl_data),
        (SELECT MAX(pnl_date) FROM pnl_data),
        '1 day'::interval
    )::date as expected_date
)
SELECT 
    expected_date,
    CASE 
        WHEN p.pnl_date IS NULL THEN 'Missing'
        ELSE 'Present'
    END as data_status
FROM date_range d
LEFT JOIN (SELECT DISTINCT pnl_date FROM pnl_data) p 
    ON d.expected_date = p.pnl_date
WHERE p.pnl_date IS NULL
ORDER BY expected_date;

-- User distribution analysis
SELECT 
    user_type,
    user_plan,
    user_state,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(*) as record_count,
    SUM(amount_gbp) * 1000 as total_gp,
    AVG(amount_gbp) * 1000 as avg_amount
FROM pnl_data
GROUP BY user_type, user_plan, user_state
ORDER BY total_gp DESC;

-- Age group analysis
SELECT 
    age_group,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(*) as record_count,
    SUM(amount_gbp) * 1000 as total_gp,
    AVG(amount_gbp) * 1000 as avg_amount,
    MIN(amount_gbp) * 1000 as min_amount,
    MAX(amount_gbp) * 1000 as max_amount
FROM pnl_data
GROUP BY age_group
ORDER BY age_group;