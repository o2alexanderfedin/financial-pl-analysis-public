-- Additional validation queries (fixed)

-- ============================================
-- P&L CONSISTENCY CHECK (FIXED)
-- ============================================

-- Check Revenue - Costs = GP relationship by account levels
WITH revenue_costs AS (
    SELECT 
        account_level_1,
        SUM(CASE WHEN LOWER(account_level_1) LIKE '%revenue%' 
                   OR LOWER(account_level_1) LIKE '%income%' 
                   OR LOWER(account_level_1) LIKE '%sales%'
            THEN amount_gbp ELSE 0 END) * 1000 as revenue,
        SUM(CASE WHEN LOWER(account_level_1) LIKE '%cost%' 
                   OR LOWER(account_level_1) LIKE '%expense%'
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
    revenue + costs as calculated_gp
FROM revenue_costs
ORDER BY net_gp DESC;

-- ============================================
-- BENFORD'S LAW ANALYSIS
-- ============================================

-- Check first digit distribution (Benford's Law)
WITH first_digits AS (
    SELECT 
        SUBSTRING(CAST(ABS(amount_gbp * 1000) AS TEXT) FROM 1 FOR 1) as first_digit,
        COUNT(*) as frequency
    FROM pnl_data
    WHERE amount_gbp != 0
        AND ABS(amount_gbp * 1000) >= 1  -- Only values >= 1
    GROUP BY SUBSTRING(CAST(ABS(amount_gbp * 1000) AS TEXT) FROM 1 FOR 1)
)
SELECT 
    first_digit,
    frequency,
    ROUND(frequency * 100.0 / SUM(frequency) OVER (), 2) as percentage,
    ROUND(LOG(1 + 1.0/CAST(first_digit AS NUMERIC)) * 100 / LOG(10), 2) as benford_expected
FROM first_digits
WHERE first_digit BETWEEN '1' AND '9'
ORDER BY first_digit;

-- ============================================
-- ACCOUNT HIERARCHY VALIDATION
-- ============================================

-- Check if account hierarchies make sense
SELECT 
    account_level_1,
    COUNT(DISTINCT account_level_2) as unique_level2,
    COUNT(DISTINCT account_level_3) as unique_level3,
    COUNT(DISTINCT account_level_4) as unique_level4,
    COUNT(*) as total_records
FROM pnl_data
GROUP BY account_level_1
ORDER BY account_level_1;

-- Find accounts with inconsistent hierarchies
WITH account_combinations AS (
    SELECT 
        account_level_1,
        account_level_2,
        account_level_3,
        account_level_4,
        COUNT(*) as combination_count
    FROM pnl_data
    GROUP BY account_level_1, account_level_2, account_level_3, account_level_4
)
SELECT * FROM account_combinations
WHERE combination_count < 10
ORDER BY combination_count;

-- ============================================
-- TIME SERIES VALIDATION
-- ============================================

-- Check for unusual daily variations
WITH daily_stats AS (
    SELECT 
        pnl_date,
        SUM(amount_gbp) * 1000 as daily_gp,
        LAG(SUM(amount_gbp) * 1000) OVER (ORDER BY pnl_date) as prev_day_gp,
        COUNT(*) as record_count
    FROM pnl_data
    GROUP BY pnl_date
)
SELECT 
    pnl_date,
    daily_gp,
    prev_day_gp,
    daily_gp - prev_day_gp as daily_change,
    CASE 
        WHEN prev_day_gp != 0 
        THEN ROUND((daily_gp - prev_day_gp) * 100.0 / ABS(prev_day_gp), 2)
        ELSE NULL 
    END as percent_change,
    record_count
FROM daily_stats
WHERE ABS(daily_gp - prev_day_gp) > 100000  -- Days with >£100k change
ORDER BY ABS(daily_gp - prev_day_gp) DESC
LIMIT 20;

-- ============================================
-- USER CONSISTENCY CHECKS
-- ============================================

-- Check for users with multiple states on same day
SELECT 
    user_id,
    pnl_date,
    COUNT(DISTINCT user_state) as state_count,
    COUNT(DISTINCT user_plan) as plan_count,
    COUNT(DISTINCT user_type) as type_count,
    STRING_AGG(DISTINCT user_state, ', ') as states,
    STRING_AGG(DISTINCT user_plan, ', ') as plans
FROM pnl_data
GROUP BY user_id, pnl_date
HAVING COUNT(DISTINCT user_state) > 1 
    OR COUNT(DISTINCT user_plan) > 1
    OR COUNT(DISTINCT user_type) > 1
LIMIT 20;

-- Check for users with illogical date progressions
WITH user_dates AS (
    SELECT 
        user_id,
        MIN(pnl_date) as first_pnl_date,
        MIN(onboarded_date::date) as onboarded_date,
        CASE 
            WHEN MIN(onboarded_date::date) > MIN(pnl_date) 
            THEN 'Onboarded after first P&L'
            ELSE 'OK'
        END as date_check
    FROM pnl_data
    WHERE onboarded_date IS NOT NULL
    GROUP BY user_id
)
SELECT 
    date_check,
    COUNT(*) as user_count
FROM user_dates
GROUP BY date_check;

-- ============================================
-- AMOUNT PATTERN DETECTION
-- ============================================

-- Check for suspicious zero amounts
SELECT 
    account_level_1,
    account_level_2,
    COUNT(*) as zero_count
FROM pnl_data
WHERE amount_gbp = 0
GROUP BY account_level_1, account_level_2
HAVING COUNT(*) > 10
ORDER BY zero_count DESC;

-- Check for same amounts appearing frequently
WITH amount_frequency AS (
    SELECT 
        amount_gbp * 1000 as amount,
        COUNT(*) as frequency,
        COUNT(DISTINCT user_id) as unique_users,
        COUNT(DISTINCT pnl_date) as unique_dates,
        STRING_AGG(DISTINCT account_level_1 || '-' || account_level_2, ', ' 
                   ORDER BY account_level_1 || '-' || account_level_2) as accounts
    FROM pnl_data
    WHERE amount_gbp != 0
    GROUP BY amount_gbp
    HAVING COUNT(*) > 50
)
SELECT * FROM amount_frequency
ORDER BY frequency DESC
LIMIT 20;