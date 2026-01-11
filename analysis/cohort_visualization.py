#!/usr/bin/env python3
"""
Cohort Retention Visualizations - Professional Style
Based on actual transaction data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
import warnings
warnings.filterwarnings('ignore')

print("Loading data for cohort analysis...")

# Load actual data
df = pd.read_csv('data/home_task_vf 2/dataset.csv')
df['pnl_date'] = pd.to_datetime(df['pnl_date'])
df['onboarded_date'] = pd.to_datetime(df['onboarded_date'], format='mixed')

# Create cohort identifiers
df['cohort_month'] = df['onboarded_date'].dt.to_period('M')
df['transaction_month'] = df['pnl_date'].dt.to_period('M')

# Calculate months since onboarding
df['months_since_onboarding'] = (
    (df['pnl_date'].dt.year - df['onboarded_date'].dt.year) * 12 +
    (df['pnl_date'].dt.month - df['onboarded_date'].dt.month)
)

# Filter for cohorts with sufficient data
analysis_df = df[df['cohort_month'] >= '2019-04'].copy()

print(f"Analyzing {analysis_df['user_id'].nunique():,} users across {analysis_df['cohort_month'].nunique()} cohorts")

# === VISUALIZATION 1: COHORT RETENTION HEATMAP ===

# Calculate cohort sizes
cohort_sizes = analysis_df.groupby('cohort_month')['user_id'].nunique().reset_index()
cohort_sizes.columns = ['cohort_month', 'cohort_size']

# Calculate retention
cohort_data = analysis_df.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
cohort_data = cohort_data.merge(cohort_sizes, on='cohort_month')
cohort_data['retention_rate'] = cohort_data['user_id'] / cohort_data['cohort_size']

# Create retention matrix
retention_matrix = cohort_data.pivot_table(
    index='cohort_month',
    columns='months_since_onboarding',
    values='retention_rate'
)

# Select recent cohorts for visualization (like in the example)
recent_cohorts = retention_matrix.index[-12:]  # Last 12 cohorts
retention_display = retention_matrix.loc[recent_cohorts, 0:11]  # First 12 months

# Create figure
fig, ax = plt.subplots(figsize=(15, 8), facecolor='white')

# Custom colormap (blue gradient)
colors = ['#ffffff', '#e6f3ff', '#cce7ff', '#99cfff', '#66b7ff', '#339fff', '#0080ff']
n_bins = 100
cmap = LinearSegmentedColormap.from_list('retention', colors, N=n_bins)

# Create mask for triangular display
mask = np.zeros_like(retention_display)
for i in range(len(retention_display)):
    # Calculate how many months of data we should have
    cohort_date = pd.Period(retention_display.index[i])
    months_available = (pd.Period('2024-07') - cohort_date).n  # Latest data is July 2024
    if months_available < 12:
        mask[i, months_available:] = True

# Plot heatmap
sns.heatmap(retention_display * 100,
            annot=True,
            fmt='.0f',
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
ax.set_title('Customer Retention Cohort Analysis', fontsize=16, fontweight='bold', pad=20)
ax.set_xlabel('Months since account creation', fontsize=12)
ax.set_ylabel('Subscription', fontsize=12)

# Format y-axis labels to show month names
cohort_labels = [str(period).split('-')[0] + ' ' + str(period).split('-')[1] for period in retention_display.index]
ax.set_yticklabels(cohort_labels, rotation=0)

# Add cohort sizes on the left
for i, cohort in enumerate(retention_display.index):
    size = cohort_sizes[cohort_sizes['cohort_month'] == cohort]['cohort_size'].values
    if len(size) > 0:
        ax.text(-0.5, i + 0.5, f'{size[0]:,}', ha='right', va='center', fontsize=9, fontweight='bold')

# Add header for cohort size column
ax.text(-0.5, -0.5, 'Size', ha='right', va='center', fontsize=10, fontweight='bold')

# Style improvements
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(True)
ax.spines['left'].set_visible(True)

plt.tight_layout()
plt.savefig('reports/cohort_retention_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Cohort retention heatmap saved")

# === VISUALIZATION 2: RETENTION CURVES BY COUNTRY ===

# Get top 4 countries by user count
top_countries = analysis_df.groupby('user_country')['user_id'].nunique().nlargest(4).index.tolist()

fig, axes = plt.subplots(2, 2, figsize=(14, 10), facecolor='white')
axes = axes.flatten()

# Color palette for different cohorts
colors = plt.cm.tab10(np.linspace(0, 1, 10))

for idx, country in enumerate(top_countries):
    ax = axes[idx]
    
    # Filter data for country
    country_df = analysis_df[analysis_df['user_country'] == country]
    
    # Calculate retention for this country
    country_cohorts = country_df.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
    country_sizes = country_df.groupby('cohort_month')['user_id'].nunique().reset_index()
    country_sizes.columns = ['cohort_month', 'cohort_size']
    
    country_cohorts = country_cohorts.merge(country_sizes, on='cohort_month')
    country_cohorts['retention_rate'] = country_cohorts['user_id'] / country_cohorts['cohort_size']
    
    # Select recent cohorts with enough data
    recent = country_cohorts['cohort_month'].unique()[-9:]
    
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
                   label=f"{str(cohort).replace('Period(', '').replace(', freq=', '')}",
                   color=colors[i % 10],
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

plt.suptitle('Customer Retention Rates by Month and Country', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('reports/retention_curves_by_country.png', dpi=300, bbox_inches='tight')
print("✓ Retention curves by country saved")

# === ANALYSIS SUMMARY ===
print("\n" + "="*60)
print("COHORT RETENTION ANALYSIS SUMMARY")
print("="*60)

# Overall metrics
avg_3m = cohort_data[cohort_data['months_since_onboarding'] == 3]['retention_rate'].mean()
avg_6m = cohort_data[cohort_data['months_since_onboarding'] == 6]['retention_rate'].mean()

print(f"\nOverall Retention Rates:")
print(f"  3-month average: {avg_3m:.1%}")
print(f"  6-month average: {avg_6m:.1%}")

# Best performing cohorts
best_3m = cohort_data[cohort_data['months_since_onboarding'] == 3].nlargest(3, 'retention_rate')
print(f"\nBest Performing Cohorts (3-month retention):")
for _, row in best_3m.iterrows():
    print(f"  {row['cohort_month']}: {row['retention_rate']:.1%} ({row['user_id']} active of {row['cohort_size']} users)")

# Country comparison
print(f"\nRetention by Country (3-month average):")
for country in top_countries:
    country_ret = cohort_data[
        cohort_data['cohort_month'].isin(
            analysis_df[analysis_df['user_country'] == country]['cohort_month'].unique()
        ) & (cohort_data['months_since_onboarding'] == 3)
    ]['retention_rate'].mean()
    
    print(f"  {country}: {country_ret:.1%}")

print("\n✓ All cohort visualizations complete!")