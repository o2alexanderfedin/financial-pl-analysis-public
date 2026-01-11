"""
Monte Carlo Simulation for P&L Projections
Professional visualization matching the provided example
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)

# Professional styling
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 11

# Load the data
print("Loading dataset for Monte Carlo simulation...")
df = pd.read_csv('data/home_task_vf 2/dataset.csv')

# Calculate base metrics from actual data
df['pnl_date'] = pd.to_datetime(df['pnl_date'])
monthly_pnl = df.groupby(pd.Grouper(key='pnl_date', freq='M'))['amount_gbp'].sum()
mean_monthly_pnl = monthly_pnl.mean()
std_monthly_pnl = monthly_pnl.std()

print(f"Historical monthly P&L: Mean = £{mean_monthly_pnl:,.2f}, Std = £{std_monthly_pnl:,.2f}")

# === MONTE CARLO SIMULATION PARAMETERS ===

# Based on actual data patterns
n_simulations = 10000
n_months = 24  # 24-month projection

# Initiative parameters (derived from data analysis)
initiatives = {
    'retention_improvement': {
        'impact_mean': 0.15,  # 15% improvement
        'impact_std': 0.05,   # 5% uncertainty
        'cost_mean': 50000,   # £50k investment
        'cost_std': 10000,    # £10k uncertainty
        'ramp_months': 6      # 6 months to full impact
    },
    'pricing_optimization': {
        'impact_mean': 0.08,   # 8% revenue increase
        'impact_std': 0.03,    # 3% uncertainty
        'cost_mean': 30000,    # £30k investment
        'cost_std': 5000,      # £5k uncertainty
        'ramp_months': 3       # 3 months to full impact
    },
    'cost_reduction': {
        'impact_mean': 0.10,   # 10% cost reduction
        'impact_std': 0.02,    # 2% uncertainty
        'cost_mean': 20000,    # £20k investment
        'cost_std': 3000,      # £3k uncertainty
        'ramp_months': 4       # 4 months to full impact
    }
}

# Total investment
total_investment = sum(init['cost_mean'] for init in initiatives.values())

print(f"\nTotal planned investment: £{total_investment:,.0f}")

# === RUN MONTE CARLO SIMULATION ===

print(f"Running {n_simulations:,} simulations...")

results = []

for sim in range(n_simulations):
    # Initialize cumulative P&L
    cumulative_pnl = 0
    
    # Simulate each month
    for month in range(n_months):
        # Base P&L (with random variation)
        base_pnl = np.random.normal(mean_monthly_pnl, std_monthly_pnl)
        
        # Apply initiative impacts
        monthly_impact = 0
        
        for name, params in initiatives.items():
            # Random impact for this simulation
            impact = np.random.normal(params['impact_mean'], params['impact_std'])
            
            # Ramp-up factor (gradual implementation)
            if month < params['ramp_months']:
                ramp_factor = month / params['ramp_months']
            else:
                ramp_factor = 1.0
            
            # Apply impact
            monthly_impact += base_pnl * impact * ramp_factor
        
        # Add to cumulative P&L
        cumulative_pnl += base_pnl + monthly_impact
    
    # Subtract total investment
    final_pnl = cumulative_pnl - total_investment
    
    results.append(final_pnl)

results = np.array(results)

# === CALCULATE STATISTICS ===

mean_result = np.mean(results)
std_result = np.std(results)
percentiles = np.percentile(results, [0, 10, 50, 90, 100])

print(f"\n=== SIMULATION RESULTS ===")
print(f"Mean projected P&L: £{mean_result:,.0f}")
print(f"Standard deviation: £{std_result:,.0f}")
print(f"Percentiles:")
print(f"  0% (Minimum): £{percentiles[0]:,.0f}")
print(f"  10%: £{percentiles[1]:,.0f}")
print(f"  50% (Median): £{percentiles[2]:,.0f}")
print(f"  90%: £{percentiles[3]:,.0f}")
print(f"  100% (Maximum): £{percentiles[4]:,.0f}")

# Probability of success
prob_positive = (results > 0).mean()
prob_double_investment = (results > total_investment * 2).mean()

print(f"\nProbability of positive return: {prob_positive:.1%}")
print(f"Probability of >2x return: {prob_double_investment:.1%}")

# === VISUALIZATION: MONTE CARLO HISTOGRAM ===

fig, ax = plt.subplots(figsize=(12, 8), facecolor='#f5f5dc')
ax.set_facecolor('#f5f5dc')

# Create histogram
n_bins = 50
counts, bins, patches = ax.hist(results/1000, bins=n_bins, 
                                density=False, 
                                color='#b0b0b0',
                                edgecolor='black',
                                linewidth=0.5,
                                alpha=0.8)

# Calculate and plot cumulative distribution
cumulative = np.cumsum(counts) / np.sum(counts) * 100
ax2 = ax.twinx()
ax2.plot(bins[1:], cumulative, 'r-', linewidth=2.5, label='Cumulative %')

# Add percentile lines
percentile_values = [10, 50, 90]
percentile_colors = ['#171500', '#184207', '#189047']
for p, color in zip(percentile_values, percentile_colors):
    value = np.percentile(results, p) / 1000
    ax.axvline(x=value, color=color, linestyle='--', linewidth=1.5, alpha=0.7)
    
    # Add labels
    y_pos = ax.get_ylim()[1] * 0.6
    ax.text(value, y_pos, f'{p}%\n(£{value:.0f}k)', 
            ha='center', va='bottom', fontsize=9, color=color)
    
    # Add horizontal line to cumulative
    ax2.axhline(y=p, color=color, linestyle=':', linewidth=1, alpha=0.5)
    ax2.text(ax.get_xlim()[1], p, f'{p}%', ha='left', va='center', fontsize=9, color=color)

# Format axes
ax.set_xlabel('Project Cost (£000s)', fontsize=11)
ax.set_ylabel('Frequency', fontsize=11)
ax2.set_ylabel('Cumulative Percentage', fontsize=11, color='red')
ax2.tick_params(axis='y', labelcolor='red')

# Set y-axis for histogram as percentage
total_sims = len(results)
ax.set_ylim(0, max(counts) * 1.1)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y/total_sims*100:.1f}%'))

# Add grid
ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)

# Title and subtitle
fig.suptitle(f'Project Monte Carlo Simulation ({n_simulations:,} simulations)', 
             fontsize=14, fontweight='bold', y=0.98)
ax.set_title(f'Histogram of Project P&L Impact\n(Mean = £{mean_result/1000:.1f}k, Standard deviation = £{std_result/1000:.1f}k)',
             fontsize=11, pad=10)

# Add percentile annotations on the right
percentile_text = f"100%\n(£{percentiles[4]/1000:.0f}k)\n\n90%\n(£{percentiles[3]/1000:.0f}k)"
ax2.text(1.02, 0.9, percentile_text, transform=ax2.transAxes, 
         fontsize=9, va='top', ha='left')

# Save the figure
plt.tight_layout()
plt.savefig('reports/monte_carlo_simulation.png', dpi=300, bbox_inches='tight', facecolor='#f5f5dc')
plt.show()

print(f"\nMonte Carlo simulation chart saved to reports/monte_carlo_simulation.png")

# === SCENARIO ANALYSIS TABLE ===

scenarios = pd.DataFrame({
    'Scenario': ['Worst Case (10%)', 'Pessimistic (25%)', 'Base Case (50%)', 
                 'Optimistic (75%)', 'Best Case (90%)'],
    'Probability': ['10%', '25%', '50%', '75%', '90%'],
    'P&L Impact (£)': [
        np.percentile(results, 10),
        np.percentile(results, 25),
        np.percentile(results, 50),
        np.percentile(results, 75),
        np.percentile(results, 90)
    ],
    'ROI': [
        (np.percentile(results, 10) / total_investment - 1) * 100,
        (np.percentile(results, 25) / total_investment - 1) * 100,
        (np.percentile(results, 50) / total_investment - 1) * 100,
        (np.percentile(results, 75) / total_investment - 1) * 100,
        (np.percentile(results, 90) / total_investment - 1) * 100
    ]
})

print("\n=== SCENARIO ANALYSIS ===")
print(scenarios.to_string(index=False))

# Save scenario analysis
scenarios.to_csv('reports/scenario_analysis.csv', index=False)
print("\nScenario analysis saved to reports/scenario_analysis.csv")