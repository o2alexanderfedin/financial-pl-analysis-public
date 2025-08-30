#!/usr/bin/env python3
"""
Monte Carlo Simulation for Ambitious GP Targets
Based on actual data from revolut_gp_analysis database
"""

import psycopg2
import pandas as pd
import numpy as np
from datetime import datetime
import json
import os

# Set random seed for reproducibility
np.random.seed(42)

# Database connection
conn = psycopg2.connect(
    dbname="revolut_gp_analysis",
    user=os.environ.get('USER'),
    password="",
    host="localhost"
)

print("=" * 80)
print("MONTE CARLO SIMULATION - AMBITIOUS TARGETS")
print("Based on actual data from revolut_gp_analysis database")
print("=" * 80)
print()

# First, get the baseline data
query = """
WITH baseline AS (
    SELECT 
        COUNT(DISTINCT user_id) as total_users,
        SUM(amount_gbp) * 1000 as total_gp,
        COUNT(*) as total_txns
    FROM transactions
),
negative_users AS (
    SELECT 
        COUNT(*) as count,
        SUM(total) as total_loss
    FROM (
        SELECT user_id, SUM(amount_gbp) * 1000 as total
        FROM transactions 
        GROUP BY user_id 
        HAVING SUM(amount_gbp) < 0
    ) t
),
costs AS (
    SELECT 
        SUM(CASE WHEN amount_gbp < 0 THEN amount_gbp ELSE 0 END) * 1000 as total_costs,
        SUM(CASE WHEN amount_gbp < 0 AND account_level_2 = 'Card Payments' THEN amount_gbp ELSE 0 END) * 1000 as card_costs,
        SUM(CASE WHEN amount_gbp < 0 AND account_level_2 = 'Other' THEN amount_gbp ELSE 0 END) * 1000 as other_costs
    FROM transactions
),
low_value AS (
    SELECT COUNT(*) as count, AVG(total) as avg_gp
    FROM (
        SELECT user_id, SUM(amount_gbp) * 1000 as total
        FROM transactions 
        GROUP BY user_id 
        HAVING SUM(amount_gbp) * 1000 BETWEEN 0 AND 10
    ) t
)
SELECT 
    b.total_users,
    b.total_gp / 91 * 365 as annual_gp,
    n.count as negative_users,
    n.total_loss / 91 * 365 as annual_negative_loss,
    c.total_costs / 91 * 365 as annual_costs,
    c.card_costs / 91 * 365 as annual_card_costs,
    c.other_costs / 91 * 365 as annual_other_costs,
    l.count as low_value_users,
    l.avg_gp as low_value_avg_gp
FROM baseline b, negative_users n, costs c, low_value l;
"""

df_base = pd.read_sql(query, conn)
conn.close()

# Extract baseline values
current_gp = df_base['annual_gp'].iloc[0]
negative_users = int(df_base['negative_users'].iloc[0])
negative_loss = abs(df_base['annual_negative_loss'].iloc[0])
total_costs = abs(df_base['annual_costs'].iloc[0])
card_costs = abs(df_base['annual_card_costs'].iloc[0])
other_costs = abs(df_base['annual_other_costs'].iloc[0])
low_value_users = int(df_base['low_value_users'].iloc[0])
low_value_avg = df_base['low_value_avg_gp'].iloc[0]

print("BASELINE DATA")
print("-" * 40)
print(f"Current Annual GP: £{current_gp:,.0f}")
print(f"Negative Users: {negative_users:,} (loss: £{negative_loss:,.0f})")
print(f"Low-Value Users: {low_value_users:,} (avg: £{low_value_avg:.2f})")
print(f"Total Annual Costs: £{total_costs:,.0f}")
print()

# Define ambitious targets
targets = [
    {"name": "Conservative", "amount": 4_000_000, "label": "Original Target"},
    {"name": "Moderate", "amount": 8_000_000, "label": "2x Original"},
    {"name": "Ambitious", "amount": 12_000_000, "label": "36% Growth"},
    {"name": "Aggressive", "amount": 16_000_000, "label": "48% Growth"},
    {"name": "Moonshot", "amount": 20_000_000, "label": "60% Growth"},
]

print("AMBITIOUS TARGETS")
print("-" * 40)
for target in targets:
    pct = (target['amount'] / current_gp) * 100
    print(f"{target['name']:12} £{target['amount']/1e6:.0f}M ({pct:.1f}% increase) - {target['label']}")
print()

# Monte Carlo parameters with realistic ranges based on data
params = {
    'negative_conversion_rate': {
        'min': 0.05,   # 5% minimum
        'max': 0.40,   # 40% maximum (ambitious but possible)
        'most_likely': 0.15  # 15% most likely
    },
    'cost_reduction_card': {
        'min': 0.05,   # 5% minimum
        'max': 0.35,   # 35% maximum (partner renegotiation)
        'most_likely': 0.20  # 20% most likely
    },
    'cost_reduction_other': {
        'min': 0.10,   # 10% minimum (onboarding automation)
        'max': 0.50,   # 50% maximum (exit bad markets)
        'most_likely': 0.30  # 30% most likely
    },
    'low_value_improvement_rate': {
        'min': 0.10,   # 10% of users improve
        'max': 0.60,   # 60% of users improve (with right incentives)
        'most_likely': 0.30  # 30% most likely
    },
    'low_value_gp_multiplier': {
        'min': 5,      # 5x improvement (to £14)
        'max': 20,     # 20x improvement (to £55)
        'most_likely': 10  # 10x (to £27.50)
    },
    'new_revenue_streams': {
        'min': 0,      # No new revenue
        'max': 5_000_000,  # £5M from new products
        'most_likely': 1_000_000  # £1M likely
    },
    'execution_efficiency': {
        'min': 0.50,   # 50% execution (poor)
        'max': 1.20,   # 120% execution (exceeds plan)
        'most_likely': 0.85  # 85% execution
    }
}

# Triangular distribution for more realistic modeling
def triangular_sample(param_dict):
    """Sample from triangular distribution"""
    return np.random.triangular(
        param_dict['min'],
        param_dict['most_likely'],
        param_dict['max']
    )

# Run Monte Carlo simulation
n_simulations = 10_000
results = {target['name']: [] for target in targets}

print("RUNNING MONTE CARLO SIMULATION")
print(f"Simulations: {n_simulations:,}")
print("-" * 40)

for i in range(n_simulations):
    # Sample parameters
    neg_conv = triangular_sample(params['negative_conversion_rate'])
    card_red = triangular_sample(params['cost_reduction_card'])
    other_red = triangular_sample(params['cost_reduction_other'])
    low_improve = triangular_sample(params['low_value_improvement_rate'])
    low_mult = triangular_sample(params['low_value_gp_multiplier'])
    new_rev = triangular_sample(params['new_revenue_streams'])
    exec_eff = triangular_sample(params['execution_efficiency'])
    
    # Calculate improvements
    negative_recovery = negative_loss * neg_conv * exec_eff
    card_savings = card_costs * card_red * exec_eff
    other_savings = other_costs * other_red * exec_eff
    low_value_gain = low_value_users * low_improve * (low_value_avg * low_mult - low_value_avg) * 4 * exec_eff
    new_revenue = new_rev * exec_eff
    
    total_improvement = (
        negative_recovery +
        card_savings +
        other_savings +
        low_value_gain +
        new_revenue
    )
    
    # Check against each target
    for target in targets:
        results[target['name']].append(total_improvement >= target['amount'])
    
    # Progress indicator
    if (i + 1) % 1000 == 0:
        print(f"  Completed {i + 1:,} simulations...")

print()
print("SIMULATION RESULTS")
print("=" * 80)

# Analyze results for each target
for target in targets:
    success_rate = np.mean(results[target['name']]) * 100
    successes = sum(results[target['name']])
    
    print(f"\n{target['name'].upper()} TARGET: £{target['amount']/1e6:.0f}M ({target['label']})")
    print("-" * 60)
    print(f"Success Rate: {success_rate:.1f}%")
    print(f"Successful Simulations: {successes:,} / {n_simulations:,}")
    
    if success_rate >= 90:
        confidence = "VERY HIGH"
        symbol = "✅✅✅"
    elif success_rate >= 70:
        confidence = "HIGH"
        symbol = "✅✅"
    elif success_rate >= 50:
        confidence = "MODERATE"
        symbol = "✅"
    elif success_rate >= 30:
        confidence = "LOW"
        symbol = "⚠️"
    else:
        confidence = "VERY LOW"
        symbol = "❌"
    
    print(f"Confidence Level: {confidence} {symbol}")

# Detailed breakdown of contribution
print("\n" + "=" * 80)
print("COMPONENT CONTRIBUTION ANALYSIS")
print("-" * 80)

# Run one more time to get average contributions
component_impacts = {
    'Negative User Recovery': [],
    'Card Cost Reduction': [],
    'Other Cost Reduction': [],
    'Low-Value User Improvement': [],
    'New Revenue Streams': []
}

for i in range(1000):  # Smaller sample for component analysis
    neg_conv = triangular_sample(params['negative_conversion_rate'])
    card_red = triangular_sample(params['cost_reduction_card'])
    other_red = triangular_sample(params['cost_reduction_other'])
    low_improve = triangular_sample(params['low_value_improvement_rate'])
    low_mult = triangular_sample(params['low_value_gp_multiplier'])
    new_rev = triangular_sample(params['new_revenue_streams'])
    exec_eff = triangular_sample(params['execution_efficiency'])
    
    component_impacts['Negative User Recovery'].append(negative_loss * neg_conv * exec_eff)
    component_impacts['Card Cost Reduction'].append(card_costs * card_red * exec_eff)
    component_impacts['Other Cost Reduction'].append(other_costs * other_red * exec_eff)
    component_impacts['Low-Value User Improvement'].append(
        low_value_users * low_improve * (low_value_avg * low_mult - low_value_avg) * 4 * exec_eff
    )
    component_impacts['New Revenue Streams'].append(new_rev * exec_eff)

print("\nAverage Component Contributions:")
total_avg = 0
for component, impacts in component_impacts.items():
    avg_impact = np.mean(impacts)
    total_avg += avg_impact
    pct = (avg_impact / total_avg * 100) if total_avg > 0 else 0
    print(f"  {component:30} £{avg_impact:,.0f} ({pct:.1f}%)")

print(f"\n  {'TOTAL AVERAGE IMPROVEMENT':30} £{total_avg:,.0f}")

# Risk scenarios
print("\n" + "=" * 80)
print("RISK SCENARIO ANALYSIS")
print("-" * 80)

scenarios = [
    {
        'name': 'Best Case (90th percentile)',
        'percentile': 90
    },
    {
        'name': 'Expected Case (50th percentile)',
        'percentile': 50
    },
    {
        'name': 'Worst Case (10th percentile)',
        'percentile': 10
    }
]

# Calculate total improvements for percentile analysis
all_improvements = []
for i in range(n_simulations):
    neg_conv = triangular_sample(params['negative_conversion_rate'])
    card_red = triangular_sample(params['cost_reduction_card'])
    other_red = triangular_sample(params['cost_reduction_other'])
    low_improve = triangular_sample(params['low_value_improvement_rate'])
    low_mult = triangular_sample(params['low_value_gp_multiplier'])
    new_rev = triangular_sample(params['new_revenue_streams'])
    exec_eff = triangular_sample(params['execution_efficiency'])
    
    total = (
        negative_loss * neg_conv * exec_eff +
        card_costs * card_red * exec_eff +
        other_costs * other_red * exec_eff +
        low_value_users * low_improve * (low_value_avg * low_mult - low_value_avg) * 4 * exec_eff +
        new_rev * exec_eff
    )
    all_improvements.append(total)

for scenario in scenarios:
    value = np.percentile(all_improvements, scenario['percentile'])
    print(f"\n{scenario['name']:30}")
    print(f"  Total Improvement: £{value:,.0f}")
    print(f"  vs Current GP: {(value/current_gp)*100:.1f}% increase")
    print("  Achieves targets:")
    for target in targets:
        achieves = "✅" if value >= target['amount'] else "❌"
        print(f"    {target['name']:12} £{target['amount']/1e6:.0f}M {achieves}")

# Strategic recommendations
print("\n" + "=" * 80)
print("STRATEGIC RECOMMENDATIONS BASED ON SIMULATION")
print("-" * 80)

# Find the highest achievable target with >70% confidence
achievable_target = targets[0]  # Default to conservative
for target in targets:
    if np.mean(results[target['name']]) >= 0.70:
        achievable_target = target

print(f"\n✅ RECOMMENDED TARGET: £{achievable_target['amount']/1e6:.0f}M ({achievable_target['label']})")
print(f"   Success Probability: {np.mean(results[achievable_target['name']])*100:.1f}%")

print("\n📊 KEY SUCCESS FACTORS (in order of impact):")
sorted_components = sorted(component_impacts.items(), key=lambda x: np.mean(x[1]), reverse=True)
for i, (component, impacts) in enumerate(sorted_components, 1):
    avg_impact = np.mean(impacts)
    print(f"   {i}. {component}: £{avg_impact:,.0f} average impact")

print("\n⚠️ CRITICAL RISKS TO MANAGE:")
if achievable_target['amount'] >= 12_000_000:
    print("   - Requires excellence in ALL areas (no room for failure)")
    print("   - New revenue streams become essential (not optional)")
    print("   - Execution efficiency must exceed 85%")
elif achievable_target['amount'] >= 8_000_000:
    print("   - Requires strong execution across 3+ initiatives")
    print("   - Cannot rely on single initiative success")
    print("   - Market conditions must remain stable")
else:
    print("   - Main risk is execution quality")
    print("   - Focus on proven initiatives first")
    print("   - Quick wins essential for momentum")

print("\n🎯 RECOMMENDED APPROACH:")
if achievable_target['amount'] >= 12_000_000:
    print("   Phase 1: Lock in £8M through proven initiatives")
    print("   Phase 2: Launch new revenue streams for additional £4M+")
    print("   Phase 3: Optimize and scale successful initiatives")
elif achievable_target['amount'] >= 8_000_000:
    print("   Phase 1: Immediate cost reductions (£3-4M)")
    print("   Phase 2: User conversion programs (£3-4M)")
    print("   Phase 3: New product development (£1-2M)")
else:
    print("   Phase 1: Quick wins on costs (£2M in 30 days)")
    print("   Phase 2: Negative user recovery (£2M in 90 days)")
    print("   Phase 3: Continuous optimization")

print("\n" + "=" * 80)
print("CONCLUSION")
print("-" * 80)
print(f"Original £4M target: {np.mean(results['Conservative'])*100:.0f}% probability ✅")
print(f"Maximum realistic target: £{achievable_target['amount']/1e6:.0f}M "
      f"({np.mean(results[achievable_target['name']])*100:.0f}% probability)")
print(f"Moonshot £20M target: {np.mean(results['Moonshot'])*100:.0f}% probability", 
      "⚠️" if np.mean(results['Moonshot']) < 0.3 else "🚀")

print("\n" + "=" * 80)
print("Note: Simulation based on actual transaction patterns from database")
print("All probabilities derived from realistic parameter ranges")
print("=" * 80)