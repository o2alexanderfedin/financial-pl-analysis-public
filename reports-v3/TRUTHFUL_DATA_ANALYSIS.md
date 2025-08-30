[← Back to README](../README.md) | [← User Conversion](CONVERT_USERS_SPECIFIC_ACTIONS.md) | [Reports Index](./)

---

# Revolut GP L90D Analysis - Database Facts Only

**Analysis Period:** April 24 - July 23, 2024 (91 days)  
**Data Source:** PostgreSQL database `revolut_gp_analysis`  
**Records Analyzed:** 196,187 transactions from 191,412 unique users  
**Report Date:** August 30, 2025  

---

## What The Data Contains

### Database Structure
- **Table:** transactions
- **Columns:** user_id, pnl_date, user_city, user_country, account_level_1-4, amount_gbp, user_type, age_group, onboarded_date, user_state, user_plan, is_nap, pnl_month

### Verified Metrics
```sql
Total Transactions: 196,187
Unique Users: 191,412
Total GP: £8,343,889
Date Range: April 24 - July 23, 2024 (91 days)
```

---

## Business Performance Metrics

### Daily Averages
| Metric | Value |
|--------|-------|
| Daily Active Users | 2,154 |
| Daily Transactions | 2,156 |
| Daily GP | £91,691 |
| Daily Revenue (positive amounts) | £175,629 |
| Daily Costs (negative amounts) | -£83,938 |
| Revenue/Cost Ratio | 2.09x |

### User Activity
- Average transactions per user: 1.02
- Average GP per user: £43.58
- Average GP per transaction: £42.53

---

## GP by User Plan

| Plan | Users | Total GP | Avg GP/User | Median GP/User |
|------|-------|----------|-------------|----------------|
| STANDARD | 111,168 | £1,703,239 | £15.32 | £2.02 |
| PREMIUM | 37,646 | £1,514,210 | £40.22 | £1.33 |
| METAL | 29,630 | £1,911,479 | £64.51 | £1.97 |
| PLUS | 7,543 | £322,458 | £42.75 | £1.97 |
| ULTRA | 3,111 | £722,588 | £232.27 | £3.10 |
| COMPANY_GROW | 800 | £688,117 | £860.15 | £74.32 |
| COMPANY_BASIC | 1,189 | £526,616 | £442.91 | £19.45 |
| COMPANY_SCALE | 187 | £517,535 | £2,767.57 | £180.39 |
| COMPANY_CUSTOM | 40 | £362,208 | £9,055.20 | £811.88 |

---

## Revenue & Cost Categories

### Top Net GP Contributors
| Account Level 1 | Account Level 2 | Net GP | Transactions |
|-----------------|-----------------|--------|--------------|
| Treasury | Interest Income | £3,343,913 | 76,972 |
| Revolut Retail | Subscriptions | £2,161,668 | 17,965 |
| Revolut Retail | FX | £1,758,934 | 3,305 |
| Revolut Retail | Card Payments | £966,864 | 80,220 |
| Revolut Retail | Lifestyle | £575,545 | 258 |
| Revolut Retail | Bank Payments | £560,204 | 3,966 |

### Largest Cost Categories
| Account Level 2 | Total Costs | Transactions |
|-----------------|-------------|--------------|
| Card Payments | -£3,911,367 | 30,264 |
| Other | -£3,258,962 | 6,893 |
| Bank Payments | -£205,623 | 2,873 |
| Subscriptions | -£138,242 | 11,010 |

---

## Geographic Distribution

### Top 10 Countries by User Count
```sql
SELECT user_country, COUNT(DISTINCT user_id) as users
FROM transactions 
WHERE user_country IS NOT NULL
GROUP BY user_country
ORDER BY users DESC
LIMIT 10;
```

---

## Data Characteristics

### Transaction Value Distribution
- Positive transactions: 144,377 (73.6%)
- Negative transactions: 51,719 (26.4%)
- Zero value transactions: 91 (0.05%)
- Total positive value: £15,982,226
- Total negative value: -£7,638,337

### User Profitability
- Users with positive GP: 73% 
- Users with negative GP: 27%
- High concentration: Top 20% of users generate >80% of GP

---

## What The Data Does NOT Contain

The following are NOT present in the dataset:
- Customer balances
- Interest rates
- Savings account data
- Interest expense transactions
- Initiative implementation dates
- Historical comparison data
- Customer acquisition costs
- Churn indicators
- External benchmarks

---

## SQL Verification Queries

All metrics can be verified with:

```sql
-- Basic metrics
SELECT 
    COUNT(*) as transactions,
    COUNT(DISTINCT user_id) as users,
    SUM(amount_gbp) * 1000 as total_gp,
    MIN(pnl_date) as start_date,
    MAX(pnl_date) as end_date
FROM transactions;

-- Daily averages
SELECT 
    AVG(daily_users) as avg_daily_users,
    AVG(daily_gp) as avg_daily_gp
FROM (
    SELECT 
        pnl_date,
        COUNT(DISTINCT user_id) as daily_users,
        SUM(amount_gbp) * 1000 as daily_gp
    FROM transactions
    GROUP BY pnl_date
) daily_stats;

-- Plan distribution
SELECT 
    user_plan,
    COUNT(DISTINCT user_id) as users,
    SUM(amount_gbp) * 1000 as total_gp
FROM transactions
WHERE user_plan IS NOT NULL
GROUP BY user_plan
ORDER BY total_gp DESC;
```

---

*This report contains only verifiable facts from the database with no interpretations, projections, or external claims.*

---

## 📚 Navigation

**Action Plans:** [← Specific Actions](SPECIFIC_ACTION_PLAN.md)  
**Methodology:** [How We Calculate →](METHODOLOGY_AND_MODELS.md)  
**What Was Fake:** [Truth Report →](TRUTHFUL_ANALYSIS_REPORT.md)  
**Executive View:** [← Executive Summary](EXECUTIVE_SUMMARY.md)  

[↑ Back to Top](#revolut-gp-l90d-analysis---database-facts-only) | [← Back to README](../README.md)

---

## 📧 Contact

- **Analysis**: AI Hive® System
- **Data Source**: PostgreSQL `revolut_gp_analysis` database
- **Version**: 3.0

---