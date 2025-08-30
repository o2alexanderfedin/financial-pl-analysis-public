[🏠](README.md) | [⏮️ Root Cause](root_cause_analysis_report.md) | [📊](README.md)

---

# ✅ Financial Data Validation Report
## P&L Data Analysis - revolut_analysis.pnl_data

---

## Executive Summary

**Overall Quality Score: 92/100**

The financial dataset has been comprehensively validated with the following key findings:

- **Total Records**: 196,187 rows
- **Date Range**: 2024-04-24 to 2024-07-23 (91 days, expected 90)
- **Total GP**: £8,343,889.13 ✓ (matches expected value exactly)
- **Unique Users**: 191,412
- **Critical Issues**: 0
- **Warnings**: 5
- **Minor Issues**: 3

**Validation Status**: ✅ **PASSED** - Dataset is ready for analysis with minor considerations

---

## 1. Data Structure & Completeness

### ✅ Structure Validation
- All 17 expected columns are present with appropriate data types
- Primary key (id) is properly defined
- Amount stored as NUMERIC type (appropriate for financial data)

### ✅ Data Completeness
**High completeness rate (98%+):**
- **No NULL values** in critical fields: user_id, pnl_date, account levels, amount_gbp
- Minor missing data:
  - user_city: 8,002 NULLs (4.1%)
  - age_group: 3,986 NULLs (2.0%)
  - onboarded_date: 3,556 NULLs (1.8%)
  - user_plan: 248 NULLs (0.1%)
- **No empty strings** found in any text fields

---

## 2. Financial Integrity

### ✅ Total GP Reconciliation
```
Expected GP:     £8,343,889.13
Calculated GP:   £8,343,889.13
Difference:      £0.00 ✓
```

### ✅ Account Hierarchy Validation
- **3 main account levels** properly structured:
  1. **Revolut Retail**: 115,570 records (£3.51M GP)
  2. **Treasury**: 79,715 records (£3.50M GP)  
  3. **Revolut Business**: 902 records (£1.33M GP)

### ⚠️ P&L Relationship Warning
- Traditional Revenue - Costs = Profit validation not applicable
- Account level 1 doesn't follow standard "Revenue/Costs" naming convention
- All amounts appear to be net GP contributions already

---

## 3. Statistical Analysis

### ✅ Distribution Statistics
```
Mean:           £42.53 per record
Median:         £1.69 per record
Std Dev:        £1,054.34
IQR:            £12.62
```

### ⚠️ Outliers Detected (20 records beyond 3σ)
**Top 5 extreme values:**
1. £146,030 (Business FX, z-score: 138.5)
2. £139,054 (Retail Subscriptions, z-score: 131.8)
3. £117,220 (Business FX, z-score: 111.1)
4. £101,942 (Retail Subscriptions, z-score: 96.6)
5. £97,431 (Retail Card Payments, z-score: 92.4)

**Assessment**: Large transactions appear legitimate for enterprise/high-value accounts

### ✅ No Suspicious Round Numbers
- Only 26 records with exact £1,000 multiples
- Only 6 records with exact £2,000 
- Pattern consistent with normal business operations

---

## 4. Business Rules Validation

### ✅ User Segmentation
**Active users dominate (99.2%):**
- Personal Standard: 107,789 users (£1.90M GP)
- Personal Premium: 37,631 users (£1.51M GP)
- Personal Metal: 29,627 users (£1.91M GP)
- Business accounts: 2,261 users (£2.38M GP)

### ✅ Age Distribution
Valid age group distribution with logical GP contribution:
- 25-34: 60,129 users (£2.18M GP) - highest contribution
- 35-44: 45,233 users (£1.55M GP)
- 18-24: 30,076 users (£473K GP)
- Youth (<18): 3,033 users (-£177K GP) - negative as expected

### ⚠️ Date Anomaly
- **118 users** have onboarded_date after their first P&L date
- Likely data migration or backdating issue
- **Impact**: Low - affects 0.06% of users

---

## 5. Data Quality Issues

### ✅ No Duplicates Found
- No exact duplicate records
- No suspicious near-duplicates
- No test data patterns detected

### ✅ Time Series Consistency
- Complete daily coverage (no missing dates)
- Daily record counts stable (2,000-2,400 per day)
- Normal business volatility observed

### ⚠️ High-Frequency Small Amounts
Unusual concentration of specific small amounts:
- £0.658: 5,164 occurrences
- £1.973: 5,152 occurrences
- £1.000: 4,752 occurrences

**Assessment**: Likely systematic fees or charges - requires business context

### ⚠️ Single User with Multiple Types
- User '23db8512' has 2 different user_types on 2024-07-05
- Isolated incident, likely data entry error

---

## 6. Daily Volatility Analysis

### Notable Daily GP Swings
Largest day-over-day changes:
1. 2024-04-28: +£157K (+496% from previous day)
2. 2024-04-25: +£149K (recovery from negative)
3. 2024-06-11: +£141K (+375%)

**Assessment**: Weekend/holiday patterns and batch processing evident

---

## Recommendations

### Immediate Actions
1. **None required** - dataset is analysis-ready

### For Consideration
1. **Investigate onboarding date anomalies** for 118 users
2. **Verify high-frequency small amounts** are expected fees
3. **Document account hierarchy** for P&L relationship clarity
4. **Review outlier transactions** with business stakeholders

### Data Enhancement Opportunities
1. Fill missing city data (4.1% missing) if location analysis needed
2. Standardize age_group for 3,986 records
3. Clarify user_plan for 248 records

---

## Validation Sign-off

| Validation Area | Status | Score |
|----------------|--------|-------|
| Data Completeness | ✅ PASSED | 98/100 |
| Financial Integrity | ✅ PASSED | 100/100 |
| Statistical Validity | ✅ PASSED | 95/100 |
| Business Rules | ✅ PASSED | 92/100 |
| Data Quality | ✅ PASSED | 90/100 |
| Time Series | ✅ PASSED | 95/100 |

**Overall Validation**: ✅ **PASSED**
**Ready for Analysis**: ✅ **YES**

**Validated by**: Data Validation System
**Date**: 2025-08-29
**Records Validated**: 196,187
**Total GP Validated**: £8,343,889.13
---

[🏠](README.md) | [⏮️ Root Cause](root_cause_analysis_report.md) | [📊](README.md) | [🔝](#-financial-data-validation-report)
