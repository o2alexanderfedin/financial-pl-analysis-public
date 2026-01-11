#!/usr/bin/env python3
"""
Cohort Analysis from PostgreSQL Database
Based on ACTUAL transaction data
"""

import psycopg2
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("COHORT ANALYSIS FROM POSTGRESQL DATABASE")
print("=" * 60)

# Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="revolut_gp_analysis",
    user="alexanderfedin",
    password=""
)

# Load data
query = """
SELECT 
    user_id,
    pnl_date,
    onboarded_date,
    amount_gbp,
    user_country,
    user_type,
    user_plan
FROM transactions
"""
df = pd.read_sql_query(query, conn)
conn.close()

print(f"✓ Loaded {len(df):,} transactions from database")
print(f"✓ {df['user_id'].nunique():,} unique users")

# Convert dates
df['pnl_date'] = pd.to_datetime(df['pnl_date'])
df['onboarded_date'] = pd.to_datetime(df['onboarded_date'])

# Create cohort identifiers
df['cohort_month'] = df['onboarded_date'].dt.to_period('M')
df['transaction_month'] = df['pnl_date'].dt.to_period('M')

# Calculate months since onboarding
df['months_since_onboarding'] = (
    (df['pnl_date'].dt.year - df['onboarded_date'].dt.year) * 12 +
    (df['pnl_date'].dt.month - df['onboarded_date'].dt.month)
)

# COHORT RETENTION ANALYSIS
print("\nCalculating cohort retention...")

# Get cohort sizes (users who onboarded in each month)
cohort_sizes = df.groupby('cohort_month')['user_id'].nunique().reset_index()
cohort_sizes.columns = ['cohort_month', 'cohort_size']

# Calculate active users per cohort per month
cohort_data = df.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
cohort_data = cohort_data.merge(cohort_sizes, on='cohort_month')
cohort_data['retention_rate'] = cohort_data['user_id'] / cohort_data['cohort_size']

# Create retention matrix
retention_matrix = cohort_data.pivot_table(
    index='cohort_month',
    columns='months_since_onboarding',
    values='retention_rate'
)

# === VISUALIZATION 1: COHORT RETENTION HEATMAP ===
print("\nCreating retention heatmap...")

# Select recent cohorts with enough data
latest_date = df['pnl_date'].max()
latest_month = pd.Period(latest_date, freq='M')

# Get cohorts from last 12 months that have at least 3 months of data
valid_cohorts = []
for cohort in retention_matrix.index:
    months_available = (latest_month - cohort).n
    if months_available >= 3 and cohort >= pd.Period('2023-01'):
        valid_cohorts.append(cohort)

# Take last 12 valid cohorts
recent_cohorts = valid_cohorts[-12:] if len(valid_cohorts) >= 12 else valid_cohorts
retention_display = retention_matrix.loc[recent_cohorts, 0:11]

# Create figure
fig, ax = plt.subplots(figsize=(15, 8), facecolor='white')

# Custom colormap (blue gradient)
colors = ['#ffffff', '#e6f3ff', '#cce7ff', '#99cfff', '#66b7ff', '#339fff', '#0080ff']
n_bins = 100
cmap = LinearSegmentedColormap.from_list('retention', colors, N=n_bins)

# Create mask for unavailable data
mask = np.zeros_like(retention_display)
for i, cohort in enumerate(retention_display.index):
    months_available = (latest_month - cohort).n
    if months_available < 12:
        mask[i, months_available:] = True

# Plot heatmap
sns.heatmap(retention_display * 100,
            annot=True,
            fmt='.1f',
            mask=mask,
            cmap=cmap,
            vmin=0,
            vmax=100,
            cbar_kws={'label': 'Retention Rate (%)'},
            linewidths=1,
            linecolor='white',
            square=False,
            ax=ax,
            annot_kws={'fontsize': 9, 'fontweight': 'bold'})

# Customize appearance
ax.set_title('Customer Retention Cohort Analysis (PostgreSQL Data)', fontsize=16, fontweight='bold', pad=20)
ax.set_xlabel('Months since account creation', fontsize=12)
ax.set_ylabel('Cohort', fontsize=12)

# Format y-axis labels
cohort_labels = [str(period) for period in retention_display.index]
ax.set_yticklabels(cohort_labels, rotation=0)

# Add cohort sizes on the left
for i, cohort in enumerate(retention_display.index):
    size = cohort_sizes[cohort_sizes['cohort_month'] == cohort]['cohort_size'].values
    if len(size) > 0:
        ax.text(-0.5, i + 0.5, f'{size[0]:,}', ha='right', va='center', fontsize=9, fontweight='bold')

# Add header for cohort size column
ax.text(-0.5, -0.5, 'Size', ha='right', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('reports/cohort_retention_heatmap_postgres.png', dpi=300, bbox_inches='tight')
print("✓ Cohort retention heatmap saved to reports/cohort_retention_heatmap_postgres.png")

# === VISUALIZATION 2: RETENTION CURVES BY COUNTRY ===
print("\nCreating retention curves by country...")

# Get top 4 countries by user count
top_countries = df.groupby('user_country')['user_id'].nunique().nlargest(4).index.tolist()

fig, axes = plt.subplots(2, 2, figsize=(14, 10), facecolor='white')
axes = axes.flatten()

# Color palette
colors_curves = plt.cm.tab10(np.linspace(0, 1, 10))

for idx, country in enumerate(top_countries):
    ax = axes[idx]
    
    # Filter data for country
    country_df = df[df['user_country'] == country]
    
    # Calculate retention for this country
    country_cohorts = country_df.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
    country_sizes = country_df.groupby('cohort_month')['user_id'].nunique().reset_index()
    country_sizes.columns = ['cohort_month', 'cohort_size']
    
    country_cohorts = country_cohorts.merge(country_sizes, on='cohort_month')
    country_cohorts['retention_rate'] = country_cohorts['user_id'] / country_cohorts['cohort_size']
    
    # Select recent cohorts with enough data
    valid_country_cohorts = []
    for cohort in country_cohorts['cohort_month'].unique():
        months_available = (latest_month - cohort).n
        if months_available >= 3 and cohort >= pd.Period('2023-06'):
            valid_country_cohorts.append(cohort)
    
    recent = valid_country_cohorts[-6:] if len(valid_country_cohorts) >= 6 else valid_country_cohorts
    
    # Plot retention curves
    for i, cohort in enumerate(recent):
        cohort_curve = country_cohorts[
            (country_cohorts['cohort_month'] == cohort) & 
            (country_cohorts['months_since_onboarding'] <= 8) &
            (country_cohorts['months_since_onboarding'] >= 0)
        ].sort_values('months_since_onboarding')
        
        if len(cohort_curve) > 1:
            ax.plot(cohort_curve['months_since_onboarding'], 
                   cohort_curve['retention_rate'],
                   marker='o',
                   markersize=5,
                   linewidth=2,
                   label=str(cohort),
                   color=colors_curves[i % 10],
                   alpha=0.8)
    
    # Formatting
    ax.set_title(country, fontsize=13, fontweight='bold')
    ax.set_xlabel('Months since account creation', fontsize=11)
    ax.set_ylabel('Retention Rate', fontsize=11)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, 8)
    
    # Grid
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Format y-axis as percentage
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
    
    # Legend for first subplot only
    if idx == 0:
        ax.legend(loc='upper right', fontsize=8, framealpha=0.9)

plt.suptitle('Customer Retention Rates by Cohort and Country (PostgreSQL Data)', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('reports/retention_curves_by_country_postgres.png', dpi=300, bbox_inches='tight')
print("✓ Retention curves saved to reports/retention_curves_by_country_postgres.png")

# === COHORT REVENUE ANALYSIS ===
print("\nAnalyzing cohort revenue...")

# Calculate cohort lifetime values
cohort_ltv = df.groupby('cohort_month')['amount_gbp'].agg([
    ('total_revenue', lambda x: x[x > 0].sum()),
    ('total_costs', lambda x: x[x < 0].sum()),
    ('net_ltv', 'sum'),
    ('users', lambda x: df[df['cohort_month'] == x.name]['user_id'].nunique())
]).reset_index()

cohort_ltv['ltv_per_user'] = cohort_ltv['net_ltv'] / cohort_ltv['users']

# Top performing cohorts
print("\nTop 10 Cohorts by LTV per User:")
for _, row in cohort_ltv.nlargest(10, 'ltv_per_user').iterrows():
    print(f"  {row['cohort_month']}: £{row['ltv_per_user']:.2f} per user ({row['users']:,} users)")

# === ANALYSIS SUMMARY ===
print("\n" + "=" * 60)
print("COHORT ANALYSIS SUMMARY")
print("=" * 60)

# Overall retention metrics
avg_1m = cohort_data[cohort_data['months_since_onboarding'] == 1]['retention_rate'].mean()
avg_3m = cohort_data[cohort_data['months_since_onboarding'] == 3]['retention_rate'].mean()
avg_6m = cohort_data[cohort_data['months_since_onboarding'] == 6]['retention_rate'].mean()

print(f"\nOverall Retention Rates:")
print(f"  1-month: {avg_1m:.1%}")
print(f"  3-month: {avg_3m:.1%}")
print(f"  6-month: {avg_6m:.1%}")

# Best performing recent cohorts
recent_3m = cohort_data[
    (cohort_data['months_since_onboarding'] == 3) & 
    (cohort_data['cohort_month'] >= pd.Period('2023-01'))
].nlargest(5, 'retention_rate')

print(f"\nBest Recent Cohorts (3-month retention):")
for _, row in recent_3m.iterrows():
    print(f"  {row['cohort_month']}: {row['retention_rate']:.1%} ({row['user_id']} active of {row['cohort_size']} users)")

# Country comparison
print(f"\nRetention by Country (3-month average):")
for country in top_countries:
    country_df = df[df['user_country'] == country]
    country_cohorts = country_df.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
    country_sizes = country_df.groupby('cohort_month')['user_id'].nunique().reset_index()
    country_sizes.columns = ['cohort_month', 'cohort_size']
    country_cohorts = country_cohorts.merge(country_sizes, on='cohort_month')
    country_cohorts['retention_rate'] = country_cohorts['user_id'] / country_cohorts['cohort_size']
    
    country_3m = country_cohorts[country_cohorts['months_since_onboarding'] == 3]['retention_rate'].mean()
    print(f"  {country}: {country_3m:.1%}")

# Save summary data
summary = {
    'avg_retention_1m': float(avg_1m),
    'avg_retention_3m': float(avg_3m),
    'avg_retention_6m': float(avg_6m) if not np.isnan(avg_6m) else None,
    'total_cohorts': len(cohort_sizes),
    'analysis_date': pd.Timestamp.now().isoformat()
}

import json
with open('analysis/cohort_analysis_results.json', 'w') as f:
    json.dump(summary, f, indent=2)

print(f"\n✓ Cohort analysis complete!")
print(f"✓ Results saved to analysis/cohort_analysis_results.json")