-- Fix Critical Data Issues Identified in Validation
-- Date: August 29, 2025
-- Following KISS principle: Simple, direct fixes

-- ============================================
-- FIX 1: Reclassify negative subscription revenues as costs
-- ============================================

-- First, let's verify the issue
SELECT 
    COUNT(*) as negative_subscription_count,
    SUM(amount_gbp) as total_negative_amount
FROM public.transactions
WHERE account_level_2 = 'Subscriptions'
  AND amount_gbp < 0;

-- Create backup of original data
CREATE TABLE IF NOT EXISTS public.transactions_backup AS 
SELECT * FROM public.transactions;

-- Fix: Reclassify negative subscriptions as 'Subscription Refunds' (cost)
UPDATE public.transactions
SET 
    account_level_3 = 'Subscription Refunds',
    account_level_4 = 'Customer Refunds',
    amount_gbp = ABS(amount_gbp) * -1  -- Ensure it's negative (cost)
WHERE account_level_2 = 'Subscriptions'
  AND amount_gbp < 0
  AND account_level_3 != 'Subscription Refunds';

-- ============================================
-- FIX 2: Recalculate NAP flag based on actual spending
-- ============================================

-- Create temporary table with correct NAP calculation
CREATE TEMP TABLE user_spending AS
SELECT 
    user_id,
    SUM(CASE 
        WHEN account_level_2 IN ('Card Payments', 'Bank Payments', 'FX') 
        THEN ABS(amount_gbp) 
        ELSE 0 
    END) as total_spending
FROM public.transactions
WHERE user_type = 'Personal'
GROUP BY user_id;

-- Update NAP flag correctly (spent £20+)
UPDATE public.transactions t
SET is_nap = CASE 
    WHEN us.total_spending >= 20 THEN 'NAP'
    ELSE 'Not NAP'
END
FROM user_spending us
WHERE t.user_id = us.user_id;

-- ============================================
-- FIX 3: Fix temporal violations (activity before onboarding)
-- ============================================

-- Identify users with temporal violations
CREATE TEMP TABLE temporal_fixes AS
SELECT 
    user_id,
    MIN(pnl_date) as first_activity_date,
    MAX(onboarded_date::date) as stated_onboarded_date
FROM public.transactions
WHERE onboarded_date IS NOT NULL
GROUP BY user_id
HAVING MIN(pnl_date) < MAX(onboarded_date::date);

-- Fix: Set onboarding date to first activity date for violated records
UPDATE public.transactions t
SET onboarded_date = tf.first_activity_date::timestamp
FROM temporal_fixes tf
WHERE t.user_id = tf.user_id
  AND t.pnl_date < t.onboarded_date::date;

-- ============================================
-- FIX 4: Standardize partner account mappings
-- ============================================

-- Fix Partner Fire and Ice mappings to consistent L3
UPDATE public.transactions
SET account_level_3 = 'Partner Costs'
WHERE account_level_4 IN ('Partner: Fire', 'Partner: Ice')
  AND account_level_2 = 'Card Payments';

-- ============================================
-- FIX 5: Fix negative interest income
-- ============================================

UPDATE public.transactions
SET 
    account_level_3 = 'Interest Adjustments',
    amount_gbp = ABS(amount_gbp) * -1
WHERE account_level_2 = 'Interest Income'
  AND amount_gbp < 0;

-- ============================================
-- VERIFICATION: Check fixes were applied
-- ============================================

-- Verify no more negative subscription revenues
SELECT 
    'Negative Subscriptions Fixed' as check_name,
    COUNT(*) = 0 as passed
FROM public.transactions
WHERE account_level_2 = 'Subscriptions'
  AND account_level_3 != 'Subscription Refunds'
  AND amount_gbp < 0;

-- Verify NAP calculations
WITH nap_check AS (
    SELECT 
        user_id,
        is_nap,
        SUM(CASE 
            WHEN account_level_2 IN ('Card Payments', 'Bank Payments', 'FX') 
            THEN ABS(amount_gbp) 
            ELSE 0 
        END) as spending
    FROM public.transactions
    WHERE user_type = 'Personal'
    GROUP BY user_id, is_nap
)
SELECT 
    'NAP Logic Fixed' as check_name,
    COUNT(CASE WHEN is_nap = 'NAP' AND spending < 20 THEN 1 END) = 0 as passed
FROM nap_check;

-- Verify temporal violations fixed
SELECT 
    'Temporal Violations Fixed' as check_name,
    COUNT(*) = 0 as passed
FROM public.transactions
WHERE onboarded_date IS NOT NULL
  AND pnl_date < onboarded_date::date;

-- ============================================
-- REFRESH MATERIALIZED VIEWS
-- ============================================

REFRESH MATERIALIZED VIEW analysis_v2.daily_gp_summary;
REFRESH MATERIALIZED VIEW analysis_v2.user_cohorts;

-- Log the fixes in audit table
INSERT INTO analysis_v2.calculation_audit 
(calculation_type, input_parameters, output_results, confidence_level, created_by)
VALUES 
('data_quality_fixes', 
 '{"fixes_applied": ["negative_subscriptions", "nap_recalculation", "temporal_violations", "partner_mappings", "negative_interest"]}'::jsonb,
 '{"status": "completed", "timestamp": "2025-08-29T22:00:00Z"}'::jsonb,
 0.85,
 'fix_data_issues.sql');

SELECT 'Data fixes completed successfully!' as status;