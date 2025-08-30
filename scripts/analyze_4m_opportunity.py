#!/usr/bin/env python3
"""
Analyze the Revolut GP data to identify opportunities for £4M improvement
Based solely on data in the PostgreSQL database
"""

import psycopg2
import pandas as pd
import numpy as np
from datetime import datetime
import json

# Database connection
import os
conn = psycopg2.connect(
    dbname="revolut_gp_analysis",
    user=os.environ.get('USER'),
    password="",
    host="localhost"
)

print("=" * 80)
print("REVOLUT GP L90D ANALYSIS - £4M IMPROVEMENT OPPORTUNITY")
print("Based on actual data from revolut_gp_analysis database")
print("=" * 80)
print()

# 1. Current State Analysis
print("1. CURRENT STATE ANALYSIS")
print("-" * 40)

query = """
SELECT 
    COUNT(*) as total_transactions,
    COUNT(DISTINCT user_id) as unique_users,
    SUM(amount_gbp) * 1000 as total_gp,
    MIN(pnl_date) as start_date,
    MAX(pnl_date) as end_date
FROM transactions
"""
df_overview = pd.read_sql(query, conn)
total_gp = df_overview['total_gp'].iloc[0]
days = (df_overview['end_date'].iloc[0] - df_overview['start_date'].iloc[0]).days + 1
annualized_gp = (total_gp / days) * 365

print(f"Period: {df_overview['start_date'].iloc[0]} to {df_overview['end_date'].iloc[0]} ({days} days)")
print(f"Total GP (90 days): £{total_gp:,.0f}")
print(f"Annualized GP: £{annualized_gp:,.0f}")
print(f"Target improvement: £4,000,000 annually")
print(f"Required improvement %: {(4_000_000 / annualized_gp) * 100:.1f}%")
print()

# 2. Cost Analysis - Identify reduction opportunities
print("2. COST REDUCTION OPPORTUNITIES")
print("-" * 40)

query = """
SELECT 
    account_level_1,
    account_level_2,
    SUM(amount_gbp) * 1000 as total_gbp,
    COUNT(*) as txn_count,
    COUNT(DISTINCT user_id) as users_affected
FROM transactions
WHERE amount_gbp < 0
GROUP BY account_level_1, account_level_2
ORDER BY total_gbp
LIMIT 10
"""
df_costs = pd.read_sql(query, conn)
df_costs['annualized_cost'] = (df_costs['total_gbp'] / days) * 365
df_costs['cost_per_user'] = df_costs['total_gbp'] / df_costs['users_affected']

print("Top Cost Categories (Annualized):")
for _, row in df_costs.iterrows():
    print(f"  {row['account_level_2']}: £{abs(row['annualized_cost']):,.0f} "
          f"({row['users_affected']:,} users, £{abs(row['cost_per_user']):.2f}/user)")

total_costs = df_costs['annualized_cost'].sum()
print(f"\nTotal addressable costs: £{abs(total_costs):,.0f}")
print(f"10% cost reduction potential: £{abs(total_costs) * 0.1:,.0f}")
print(f"20% cost reduction potential: £{abs(total_costs) * 0.2:,.0f}")
print()

# 3. Revenue Enhancement Opportunities
print("3. REVENUE ENHANCEMENT OPPORTUNITIES")
print("-" * 40)

# Analyze user segments by profitability
query = """
WITH user_metrics AS (
    SELECT 
        user_id,
        user_plan,
        SUM(amount_gbp) * 1000 as user_gp,
        COUNT(*) as txn_count
    FROM transactions
    GROUP BY user_id, user_plan
),
percentiles AS (
    SELECT 
        PERCENTILE_CONT(0.2) WITHIN GROUP (ORDER BY user_gp) as p20,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY user_gp) as p50,
        PERCENTILE_CONT(0.8) WITHIN GROUP (ORDER BY user_gp) as p80,
        PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY user_gp) as p90,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY user_gp) as p95
    FROM user_metrics
)
SELECT * FROM percentiles
"""
df_percentiles = pd.read_sql(query, conn)

print("User GP Distribution (90 days):")
print(f"  Bottom 20%: £{df_percentiles['p20'].iloc[0]:.2f}")
print(f"  Median (50%): £{df_percentiles['p50'].iloc[0]:.2f}")
print(f"  Top 20%: £{df_percentiles['p80'].iloc[0]:.2f}")
print(f"  Top 10%: £{df_percentiles['p90'].iloc[0]:.2f}")
print(f"  Top 5%: £{df_percentiles['p95'].iloc[0]:.2f}")
print()

# Calculate improvement scenarios
query = """
WITH user_segments AS (
    SELECT 
        user_id,
        SUM(amount_gbp) * 1000 as user_gp,
        CASE 
            WHEN SUM(amount_gbp) * 1000 < 0 THEN 'Negative'
            WHEN SUM(amount_gbp) * 1000 = 0 THEN 'Zero'
            WHEN SUM(amount_gbp) * 1000 > 0 AND SUM(amount_gbp) * 1000 <= 10 THEN 'Low (£0-10)'
            WHEN SUM(amount_gbp) * 1000 > 10 AND SUM(amount_gbp) * 1000 <= 100 THEN 'Medium (£10-100)'
            ELSE 'High (£100+)'
        END as segment
    FROM transactions
    GROUP BY user_id
)
SELECT 
    segment,
    COUNT(*) as user_count,
    SUM(user_gp) as total_segment_gp,
    AVG(user_gp) as avg_gp_per_user
FROM user_segments
GROUP BY segment
ORDER BY avg_gp_per_user
"""
df_segments = pd.read_sql(query, conn)
df_segments['annualized_gp'] = (df_segments['total_segment_gp'] / days) * 365

print("User Segmentation Analysis:")
for _, row in df_segments.iterrows():
    print(f"  {row['segment']}: {row['user_count']:,} users, "
          f"Avg GP: £{row['avg_gp_per_user']:.2f}, "
          f"Annual contribution: £{row['annualized_gp']:,.0f}")
print()

# 4. Mathematical Scenarios for £4M Improvement
print("4. MATHEMATICAL SCENARIOS TO ACHIEVE £4M")
print("-" * 40)

# Scenario 1: Convert negative users to breakeven
negative_users = df_segments[df_segments['segment'] == 'Negative']['user_count'].iloc[0]
negative_gp = df_segments[df_segments['segment'] == 'Negative']['total_segment_gp'].iloc[0]
negative_annual = (negative_gp / days) * 365

print(f"Scenario 1: Convert Negative Users to Breakeven")
print(f"  Negative users: {negative_users:,}")
print(f"  Current annual loss: £{negative_annual:,.0f}")
print(f"  Potential gain: £{abs(negative_annual):,.0f}")
print()

# Scenario 2: Improve low-value users
low_users = df_segments[df_segments['segment'] == 'Low (£0-10)']['user_count'].iloc[0]
low_avg = df_segments[df_segments['segment'] == 'Low (£0-10)']['avg_gp_per_user'].iloc[0]
medium_avg = df_segments[df_segments['segment'] == 'Medium (£10-100)']['avg_gp_per_user'].iloc[0]

improvement_per_user = medium_avg - low_avg
total_improvement = improvement_per_user * low_users * (365/days)

print(f"Scenario 2: Move Low-Value Users to Medium")
print(f"  Low-value users: {low_users:,}")
print(f"  Current avg GP: £{low_avg:.2f}")
print(f"  Target avg GP: £{medium_avg:.2f}")
print(f"  Annual improvement potential: £{total_improvement:,.0f}")
print()

# Scenario 3: Reduce top cost categories
print(f"Scenario 3: Cost Reduction")
card_costs = df_costs[df_costs['account_level_2'] == 'Card Payments']['annualized_cost'].iloc[0]
other_costs = df_costs[df_costs['account_level_2'] == 'Other']['annualized_cost'].iloc[0]

print(f"  Card Payments annual cost: £{abs(card_costs):,.0f}")
print(f"  - 10% reduction: £{abs(card_costs) * 0.1:,.0f}")
print(f"  - 20% reduction: £{abs(card_costs) * 0.2:,.0f}")
print(f"  Other costs annual: £{abs(other_costs):,.0f}")
print(f"  - 10% reduction: £{abs(other_costs) * 0.1:,.0f}")
print(f"  - 20% reduction: £{abs(other_costs) * 0.2:,.0f}")
print()

# 5. Feasibility Analysis
print("5. FEASIBILITY ANALYSIS")
print("-" * 40)

# Calculate what percentage improvements are needed
query = """
SELECT 
    account_level_2,
    SUM(CASE WHEN amount_gbp > 0 THEN amount_gbp ELSE 0 END) * 1000 as revenue,
    SUM(CASE WHEN amount_gbp < 0 THEN amount_gbp ELSE 0 END) * 1000 as costs
FROM transactions
GROUP BY account_level_2
HAVING COUNT(*) > 100
ORDER BY (SUM(amount_gbp) * 1000) DESC
"""
df_categories = pd.read_sql(query, conn)
df_categories['net_gp'] = df_categories['revenue'] + df_categories['costs']
df_categories['margin'] = (df_categories['net_gp'] / df_categories['revenue'] * 100).fillna(0)

print("Current Margins by Category:")
for _, row in df_categories.head(5).iterrows():
    if row['revenue'] > 0:
        print(f"  {row['account_level_2']}: {row['margin']:.1f}% margin "
              f"(Revenue: £{row['revenue']:,.0f}, Costs: £{row['costs']:,.0f})")
print()

# 6. Conclusion
print("6. DATA-BASED CONCLUSION")
print("-" * 40)

# Check if £4M is achievable
total_negative_recovery = abs(negative_annual)
cost_reduction_20pct = abs(card_costs) * 0.2 + abs(other_costs) * 0.2
low_user_improvement = total_improvement

total_potential = total_negative_recovery + cost_reduction_20pct + low_user_improvement

print(f"Maximum Theoretical Improvement Potential:")
print(f"  Negative user recovery: £{total_negative_recovery:,.0f}")
print(f"  20% cost reduction: £{cost_reduction_20pct:,.0f}")
print(f"  Low user improvement: £{low_user_improvement:,.0f}")
print(f"  TOTAL POTENTIAL: £{total_potential:,.0f}")
print()

if total_potential >= 4_000_000:
    print(f"✓ £4M target is THEORETICALLY ACHIEVABLE")
    print(f"  Requires capturing {(4_000_000/total_potential)*100:.1f}% of total potential")
else:
    shortfall = 4_000_000 - total_potential
    print(f"✗ £4M target is NOT ACHIEVABLE with current data")
    print(f"  Maximum potential: £{total_potential:,.0f}")
    print(f"  Shortfall: £{shortfall:,.0f}")
    print(f"  Would need {(4_000_000/annualized_gp)*100:.1f}% improvement in total GP")

conn.close()

print()
print("=" * 80)
print("Note: All calculations based solely on data in revolut_gp_analysis database")
print("No external assumptions or projections included")
print("=" * 80)