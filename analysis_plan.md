# Revolut GP L90D Analysis Plan

## Executive Summary
The team needs to increase Gross Profit Last 90 Days (GP L90D) by £4 million in the next 6-12 months. This analysis will identify root causes of current profitability challenges and provide actionable recommendations based on data-driven insights.

## Analysis Objectives
1. **Primary Goal**: Identify opportunities to increase GP L90D by £4M
2. **Secondary Goals**:
   - Assess impact of 17 recent initiatives on profitability
   - Identify root causes of GP deterioration
   - Provide prioritized, actionable recommendations

## Data Understanding
### Dataset Structure
- **Time Period**: Last 90 days of user-level revenue & cost data
- **Key Metric**: GP = Revenue - Cost of Sales (in £1,000s)
- **Granularity**: User-level daily P&L data
- **Key Dimensions**:
  - User segmentation (type, plan, geography, age, state)
  - P&L hierarchy (4 account levels)
  - Time (daily granularity)

## Analysis Framework

### Phase 1: Data Exploration & Quality Assessment
1. **Data Loading & Preprocessing**
   - Load CSV dataset into PostgreSQL
   - Check data quality (missing values, anomalies, data consistency)
   - Convert data types appropriately (dates, decimals, categoricals)
   - Validate amount_gbp units (confirmed in £1,000s)
   - Add derived metrics (e.g., GP by period, cohorts, user tenure)

2. **Initial Profiling**
   - **Total GP L90D calculation**: Baseline metric establishment
   - **Data volume**: Total records, unique users, date range validation
   - **Distribution analysis** across all dimensions
   - **Identify data patterns** and statistical outliers
   - **Tip validation**: Confirm "charge" = cost, "fee" = revenue in account names

### Phase 2: Deep Dive Analysis

#### A. Overall GP Performance Analysis
1. **Temporal Analysis**
   - Daily/weekly/monthly GP trends
   - Identify inflection points
   - Seasonality patterns

2. **Segmentation Analysis**
   - By user type (Personal, Business, Youth)
   - By plan type (Standard, Plus, Premium, Metal, Ultra, Business plans)
   - By geography (country/city)
   - By account state (Active vs Inactive)
   - By user cohorts (onboarding date)

#### B. P&L Account Level Analysis
1. **Level 1 Analysis** (Treasury, Revolut Business, Revolut Retail)
   - Contribution to total GP
   - Growth/decline patterns

2. **Level 2-4 Deep Dive**
   - Revenue drivers vs Cost drivers
   - Identify problem areas:
     - Card Payments (ATM, POS, Interchange, Top-up)
     - FX (Spread, Fees, Mark-up)
     - Subscriptions
     - Credit products
     - Savings products
     - Lifestyle services
     - Bank Payments

#### C. Initiative Impact Assessment
Map each of the 17 initiatives to measurable impacts with specific hypotheses:

**High Impact Expected** (Direct P&L Impact):
1. **Loan interest rate reduction** (Romania, Germany, Lithuania)
   - Hypothesis: Lower Credit revenue in these countries
   - Measurement: Credit GP by country over time
2. **Increased savings interest rates** (Metal & Ultra plans)
   - Hypothesis: Higher Savings costs for premium users
   - Measurement: Savings GP by plan type
3. **Stays cashback reduction** (30% decrease)
   - Hypothesis: Improved Lifestyle GP margins
   - Measurement: Stays GP trend analysis
4. **Card payment vendor cost changes** (All personal customers)
   - Hypothesis: Increased ATM/Top-up costs
   - Measurement: Card Payments cost breakdown
5. **New card vendor** (100% volume migration)
   - Hypothesis: Changed cost structure for card operations
   - Measurement: Card-related GP components
6. **HUF/RON pricing changes** (2 free transfers for Premium)
   - Hypothesis: Reduced Bank Payments revenue in Hungary/Romania
   - Measurement: Bank Payments GP by country and plan
7. **Loan provisions increase** (Germany: 5% → 10%)
   - Hypothesis: Doubled provision costs for German loans
   - Measurement: Credit provisions in Germany

**Medium Impact Expected**:
8. E-sims launch
9. Vending machine campaign (NAP acquisition)
10. New subscription benefits (Plus & Ultra)
11. Business onboarding simplification
12. New offline payment terminal
13. Money Market Funds (Business)
14. Scale plan launch (Business)

**Low/Operational Impact**:
15. Refund speed improvement (UK/Ireland)
16. Legal process streamlining
17. In-house SMS system

### Phase 3: Root Cause Analysis

#### Problem Decomposition Framework
1. **Revenue Deterioration Analysis**
   - **Volume metrics**: Transaction counts, active user trends, new user acquisition
   - **Rate/margin compression**: Average revenue per transaction, pricing effectiveness
   - **Product mix shifts**: Movement between plans, product adoption rates
   - **Customer behavior changes**: Usage patterns, engagement metrics

2. **Cost Escalation Analysis**
   - **Partner/vendor costs**: Card vendors, payment processors, SMS costs
   - **Interest costs**: Savings account interest payments
   - **Provisions**: Loan loss provisions (especially Germany)
   - **Regulatory/compliance**: New requirements impacting costs

3. **Strategic Misalignment Identification**
   - **Cannibalization**: Free features reducing paid revenue
   - **Unprofitable growth**: NAP acquisition costs vs lifetime value
   - **Pricing inefficiencies**: Misaligned pricing vs costs
   - **Product portfolio gaps**: Missing high-margin opportunities

#### Critical Questions to Answer
1. What is the actual GP L90D baseline and how much has it declined?
2. Which account levels contribute most to the GP shortfall?
3. Are we seeing user growth but margin compression, or user decline?
4. Which initiatives correlate with the steepest GP declines?
5. What are the top 5 loss-making segments we can address?

### Phase 4: Opportunity Identification

#### Opportunity Sizing Matrix
| Impact | Effort | Priority |
|--------|--------|----------|
| High (>£1M) | Low | Quick Wins |
| High (>£1M) | High | Strategic Initiatives |
| Low (<£500K) | Low | Incremental Improvements |
| Low (<£500K) | High | Deprioritize |

### Phase 5: Recommendations Development

#### Recommendation Framework
1. **Immediate Actions** (0-3 months)
   - Pricing optimizations
   - Cost reduction opportunities
   - Quick product fixes

2. **Short-term Initiatives** (3-6 months)
   - Product enhancements
   - Partnership renegotiations
   - Customer retention programs

3. **Long-term Strategy** (6-12 months)
   - New revenue streams
   - Market expansion
   - Platform improvements

## Technical Approach

### Tools & Technologies
- **Database**: PostgreSQL (Docker container) for efficient data processing
  - Handles large-scale financial data efficiently
  - Enables complex aggregations and window functions
  - Better performance for multi-dimensional analysis
- **Data Processing**: 
  - SQL for heavy lifting (aggregations, joins, filtering)
  - Python (pandas, psycopg2) for connection and final transformations
- **Statistical Analysis**: scipy, statsmodels
- **Visualization**: matplotlib, seaborn, plotly for interactive dashboards
- **Output**: PDF report with embedded visualizations

### Architecture Benefits
1. **Performance**: PostgreSQL handles large datasets without memory constraints
2. **Scalability**: SQL aggregations are optimized for financial analysis
3. **Reproducibility**: SQL queries provide clear audit trail
4. **Flexibility**: Combine SQL's power with Python's visualization capabilities

### Code Structure
```
/analysis/
  ├── 00_database_setup.sql      # Schema creation and data import
  ├── 01_data_loading.py          # Load CSV to PostgreSQL
  ├── 02_sql_queries/             # Modular SQL analysis queries
  │   ├── exploratory.sql
  │   ├── segmentation.sql
  │   ├── initiative_impact.sql
  │   └── root_cause.sql
  ├── 03_analysis_pipeline.py     # Execute SQL and process results
  ├── 04_visualizations.py        # Generate charts and graphs
  ├── 05_recommendations.py       # Synthesize findings
  └── 06_report_generation.py     # Create final PDF
```

### Database Schema Design
```sql
-- Main fact table
CREATE TABLE pnl_data (
    user_id VARCHAR(50),
    pnl_date DATE,
    user_city VARCHAR(100),
    user_country VARCHAR(100),
    account_level_1 VARCHAR(100),
    account_level_2 VARCHAR(100),
    account_level_3 VARCHAR(100),
    account_level_4 VARCHAR(100),
    amount_gbp DECIMAL(20,10),
    user_type VARCHAR(50),
    age_group VARCHAR(20),
    onboarded_date TIMESTAMP,
    user_state VARCHAR(20),
    user_plan VARCHAR(50),
    is_nap VARCHAR(20),
    pnl_month VARCHAR(10)
);

-- Indexes for performance
CREATE INDEX idx_pnl_date ON pnl_data(pnl_date);
CREATE INDEX idx_user_type ON pnl_data(user_type);
CREATE INDEX idx_account_levels ON pnl_data(account_level_1, account_level_2);
CREATE INDEX idx_user_country ON pnl_data(user_country);
CREATE INDEX idx_user_plan ON pnl_data(user_plan);
```

## Deliverables

### 1. Executive Presentation (PDF, max 10 pages)
- **Page 1**: Executive Summary & Key Findings
- **Page 2-3**: Current State Analysis (GP performance overview)
- **Page 4-5**: Root Cause Analysis (problem decomposition)
- **Page 6-7**: Initiative Impact Assessment
- **Page 8-9**: Recommendations & Expected Impact
- **Page 10**: Implementation Roadmap

### 2. Supporting Analysis
- Detailed code with documentation
- Interactive visualizations
- Assumptions documentation
- Sensitivity analysis

## Key Assumptions
1. Data represents a typical 90-day period
2. External market conditions remain stable
3. Implementation capacity exists for recommendations
4. No major regulatory changes expected
5. Competitive landscape remains similar

## Success Metrics
- Identify opportunities totaling at least £6M in potential GP improvement
- Provide at least 10 actionable recommendations
- Clear linkage between insights and recommendations
- Implementation roadmap with measurable milestones

## Key SQL Analysis Queries

### Core Analysis Queries

```sql
-- 1. Overall GP L90D Baseline
SELECT 
    SUM(amount_gbp * 1000) as total_gp_gbp,  -- Convert from thousands
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(*) as total_transactions,
    MIN(pnl_date) as start_date,
    MAX(pnl_date) as end_date
FROM pnl_data;

-- 2. GP Breakdown by Account Levels
WITH gp_hierarchy AS (
    SELECT 
        account_level_1,
        account_level_2,
        account_level_3,
        SUM(amount_gbp * 1000) as gp_gbp,
        COUNT(DISTINCT user_id) as users,
        AVG(amount_gbp * 1000) as avg_gp_per_record
    FROM pnl_data
    GROUP BY account_level_1, account_level_2, account_level_3
)
SELECT *, 
       gp_gbp / SUM(gp_gbp) OVER() * 100 as pct_of_total
FROM gp_hierarchy
ORDER BY ABS(gp_gbp) DESC;

-- 3. Initiative Impact: Loan Interest Reduction
WITH loan_trends AS (
    SELECT 
        DATE_TRUNC('week', pnl_date) as week,
        user_country,
        SUM(CASE WHEN account_level_2 = 'Credit' THEN amount_gbp * 1000 END) as credit_gp,
        COUNT(DISTINCT CASE WHEN account_level_2 = 'Credit' THEN user_id END) as credit_users
    FROM pnl_data
    WHERE user_country IN ('Romania', 'Germany', 'Lithuania')
    GROUP BY DATE_TRUNC('week', pnl_date), user_country
)
SELECT *,
       AVG(credit_gp) OVER (PARTITION BY user_country ORDER BY week ROWS 3 PRECEDING) as ma_4week
FROM loan_trends;

-- 4. User Segmentation Performance
SELECT 
    user_type,
    user_plan,
    user_state,
    COUNT(DISTINCT user_id) as users,
    SUM(amount_gbp * 1000) as total_gp,
    AVG(amount_gbp * 1000) as avg_gp_per_transaction,
    SUM(amount_gbp * 1000) / NULLIF(COUNT(DISTINCT user_id), 0) as gp_per_user
FROM pnl_data
GROUP BY user_type, user_plan, user_state
ORDER BY total_gp DESC;
```

### PostgreSQL Advantages for This Analysis
1. **Window Functions**: Perfect for calculating running totals, moving averages, and period-over-period comparisons
2. **CTEs (Common Table Expressions)**: Ideal for complex multi-step financial calculations
3. **Materialized Views**: Can pre-aggregate frequently used metrics for faster analysis
4. **JSON Support**: If needed for storing initiative metadata or flexible attributes
5. **Parallel Query Execution**: Faster processing of large-scale aggregations

## Timeline
1. **Database Setup & Data Loading**: 30 minutes
2. **SQL Query Development & Analysis**: 2-3 hours
3. **Root Cause Investigation**: 1-2 hours
4. **Recommendation Development**: 1 hour
5. **Visualization & Report Creation**: 1 hour
6. **Total**: ~5-6 hours

## Risk Factors & Mitigation
1. **Data Quality Risk**: Missing or incorrect data
   - Mitigation: Thorough validation and outlier analysis
2. **Initiative Timing Risk**: Unclear when initiatives launched
   - Mitigation: Look for trend changes, use statistical changepoint detection
3. **Attribution Risk**: Multiple initiatives affecting same metrics
   - Mitigation: Multivariate analysis and controlled comparisons
4. **Implementation Risk**: Recommendations may not be feasible
   - Mitigation: Focus on data-driven, actionable insights with clear business cases

## Expected Outcomes
1. **Clear diagnosis** of GP L90D performance issues
2. **Quantified impact** of each major initiative
3. **Prioritized list** of 10+ opportunities totaling >£6M
4. **Implementation roadmap** with quick wins and strategic initiatives
5. **Executive-ready presentation** with compelling visualizations

## Next Steps
1. Set up PostgreSQL database and load data
2. Execute exploratory analysis queries
3. Deep dive into problem areas identified
4. Quantify improvement opportunities
5. Build executive presentation with clear recommendations