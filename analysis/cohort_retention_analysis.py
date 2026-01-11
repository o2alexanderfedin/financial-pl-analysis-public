"""
Cohort Retention Analysis with Professional Visualizations
Matching the style of provided examples
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Professional styling
plt.rcParams['figure.figsize'] = (15, 10)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.dpi'] = 100

# Load the data
print("Loading dataset for cohort analysis...")
df = pd.read_csv('data/home_task_vf 2/dataset.csv')

# Data preprocessing
df['pnl_date'] = pd.to_datetime(df['pnl_date'])
df['onboarded_date'] = pd.to_datetime(df['onboarded_date'], format='mixed')

# Create cohort month
df['cohort_month'] = df['onboarded_date'].dt.to_period('M')
df['transaction_month'] = df['pnl_date'].dt.to_period('M')

# Calculate months since onboarding
df['months_since_onboarding'] = ((df['pnl_date'].dt.year - df['onboarded_date'].dt.year) * 12 + 
                                  (df['pnl_date'].dt.month - df['onboarded_date'].dt.month))

# Filter for relevant cohorts (those with enough data)
recent_cohorts = df[df['cohort_month'] >= '2019-01'].copy()

print(f"Analyzing cohorts from {recent_cohorts['cohort_month'].min()} to {recent_cohorts['cohort_month'].max()}")

# === COHORT RETENTION ANALYSIS ===

# Calculate unique users per cohort
cohort_sizes = recent_cohorts.groupby('cohort_month')['user_id'].nunique().reset_index()
cohort_sizes.columns = ['cohort_month', 'cohort_size']

# Calculate retention by cohort and month
retention_data = recent_cohorts.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
retention_data = retention_data.merge(cohort_sizes, on='cohort_month')
retention_data['retention_rate'] = retention_data['user_id'] / retention_data['cohort_size']

# Filter for visualization (0-12 months)
retention_matrix = retention_data[retention_data['months_since_onboarding'] <= 12].pivot_table(
    index='cohort_month',
    columns='months_since_onboarding',
    values='retention_rate'
)

# === VISUALIZATION 1: Cohort Retention Heatmap ===
fig, ax = plt.subplots(figsize=(14, 10))

# Create custom colormap (blue gradient like in example)
from matplotlib.colors import LinearSegmentedColormap
colors = ['#ffffff', '#e6f2ff', '#cce5ff', '#99ccff', '#6699ff', '#3366ff', '#0033cc']
n_bins = 100
cmap = LinearSegmentedColormap.from_list('retention', colors, N=n_bins)

# Prepare data for visualization
retention_display = retention_matrix.copy()
retention_display = retention_display.fillna(0)

# Select recent cohorts for better visibility
recent_display = retention_display.tail(24)  # Last 24 months

# Create the heatmap with triangular mask
mask = np.zeros_like(recent_display)
for i in range(len(recent_display)):
    remaining_months = len(recent_display.columns) - i
    if remaining_months < len(recent_display.columns):
        mask[-(i+1), remaining_months:] = True

# Plot with percentages
sns.heatmap(recent_display * 100, 
            annot=True, 
            fmt='.0f',
            mask=mask,
            cmap=cmap,
            vmin=0,
            vmax=100,
            cbar_kws={'label': 'Retention Rate (%)'},
            linewidths=0.5,
            linecolor='white',
            square=False,
            ax=ax)

# Customize
ax.set_title('Customer Retention Cohort Analysis', fontsize=14, fontweight='bold', pad=20)
ax.set_xlabel('Months Since Account Creation', fontsize=12)
ax.set_ylabel('Subscription Cohort', fontsize=12)

# Format y-axis labels
y_labels = [str(period).replace('Period(', '').replace(", 'M')", '') for period in recent_display.index]
ax.set_yticklabels(y_labels, rotation=0)

# Add cohort sizes on the left
for i, (cohort, size) in enumerate(cohort_sizes.tail(24).values):
    ax.text(-1.5, i + 0.5, f'{size:,}', ha='right', va='center', fontsize=9)

ax.text(-1.5, -1, 'Cohort\nSize', ha='right', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('reports/cohort_retention_heatmap.png', dpi=300, bbox_inches='tight')
plt.show()

print("Cohort retention heatmap saved to reports/cohort_retention_heatmap.png")

# === VISUALIZATION 2: Retention Curves by Country ===

# Get top 4 countries by user count
top_countries = recent_cohorts.groupby('user_country')['user_id'].nunique().nlargest(4).index

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

for idx, country in enumerate(top_countries):
    ax = axes[idx]
    
    # Filter data for country
    country_data = recent_cohorts[recent_cohorts['user_country'] == country]
    
    # Get retention by cohort for this country
    country_retention = country_data.groupby(['cohort_month', 'months_since_onboarding'])['user_id'].nunique().reset_index()
    country_cohort_sizes = country_data.groupby('cohort_month')['user_id'].nunique().reset_index()
    country_cohort_sizes.columns = ['cohort_month', 'cohort_size']
    
    country_retention = country_retention.merge(country_cohort_sizes, on='cohort_month')
    country_retention['retention_rate'] = country_retention['user_id'] / country_retention['cohort_size']
    
    # Select specific cohorts to show (like in the example image)
    selected_cohorts = country_retention['cohort_month'].unique()[-9:]  # Last 9 cohorts
    
    # Plot retention curves
    for cohort in selected_cohorts:
        cohort_data = country_retention[
            (country_retention['cohort_month'] == cohort) & 
            (country_retention['months_since_onboarding'] <= 8)
        ]
        
        if len(cohort_data) > 0:
            ax.plot(cohort_data['months_since_onboarding'], 
                   cohort_data['retention_rate'],
                   marker='o',
                   markersize=4,
                   linewidth=2,
                   label=str(cohort),
                   alpha=0.8)
    
    ax.set_title(country, fontsize=12, fontweight='bold')
    ax.set_xlabel('Months since account creation', fontsize=10)
    ax.set_ylabel('Retention Rate', fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, 8)
    ax.grid(True, alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Format y-axis as percentage
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}' if y < 1 else '1'))

# Add legend to the first subplot
axes[0].legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)

plt.suptitle('Customer Retention Rates by Month and Country', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('reports/retention_curves_by_country.png', dpi=300, bbox_inches='tight')
plt.show()

print("Retention curves by country saved to reports/retention_curves_by_country.png")

# === ANALYSIS SUMMARY ===

print("\n=== COHORT RETENTION ANALYSIS SUMMARY ===\n")

# Overall retention metrics
avg_retention_3m = retention_data[retention_data['months_since_onboarding'] == 3]['retention_rate'].mean()
avg_retention_6m = retention_data[retention_data['months_since_onboarding'] == 6]['retention_rate'].mean()
avg_retention_12m = retention_data[retention_data['months_since_onboarding'] == 12]['retention_rate'].mean()

print(f"Average Retention Rates:")
print(f"  3 months: {avg_retention_3m:.1%}")
print(f"  6 months: {avg_retention_6m:.1%}")
print(f"  12 months: {avg_retention_12m:.1%}")

# Cohort performance
best_cohorts = retention_data[retention_data['months_since_onboarding'] == 3].nlargest(5, 'retention_rate')
print(f"\nBest Performing Cohorts (3-month retention):")
for _, row in best_cohorts.iterrows():
    print(f"  {row['cohort_month']}: {row['retention_rate']:.1%}")

# Country-specific insights
print(f"\nRetention by Country (3-month average):")
for country in top_countries:
    country_ret = recent_cohorts[
        (recent_cohorts['user_country'] == country) & 
        (recent_cohorts['months_since_onboarding'] == 3)
    ].groupby('cohort_month')['user_id'].nunique().mean()
    
    country_size = recent_cohorts[
        (recent_cohorts['user_country'] == country) & 
        (recent_cohorts['months_since_onboarding'] == 0)
    ].groupby('cohort_month')['user_id'].nunique().mean()
    
    if country_size > 0:
        print(f"  {country}: {country_ret/country_size:.1%}")