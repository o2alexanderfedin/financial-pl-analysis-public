"""
Comprehensive P&L Analysis with Professional Visualizations
Based on actual data from dataset.csv
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set professional style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Load the data
print("Loading dataset...")
df = pd.read_csv('data/home_task_vf 2/dataset.csv')

# Data preprocessing
df['pnl_date'] = pd.to_datetime(df['pnl_date'])
df['onboarded_date'] = pd.to_datetime(df['onboarded_date'], format='mixed')
df['cohort_month'] = df['onboarded_date'].dt.to_period('M')
df['pnl_month_period'] = df['pnl_date'].dt.to_period('M')

# Calculate months since onboarding
df['months_since_onboarding'] = (
    (df['pnl_date'].dt.year - df['onboarded_date'].dt.year) * 12 +
    (df['pnl_date'].dt.month - df['onboarded_date'].dt.month)
)

print(f"Dataset loaded: {len(df):,} records")
print(f"Date range: {df['pnl_date'].min()} to {df['pnl_date'].max()}")
print(f"Unique users: {df['user_id'].nunique():,}")
print(f"Countries: {df['user_country'].nunique()}")

# Get data summary
print("\nData Summary:")
print(f"Total P&L: £{df['amount_gbp'].sum():,.2f}")
print(f"Average P&L per user: £{df.groupby('user_id')['amount_gbp'].sum().mean():,.2f}")
print(f"User types: {df['user_type'].value_counts().to_dict()}")
print(f"User plans: {df['user_plan'].value_counts().to_dict()}")

# Key metrics by country
country_summary = df.groupby('user_country').agg({
    'user_id': 'nunique',
    'amount_gbp': 'sum'
}).sort_values('amount_gbp', ascending=False).head(10)

print("\nTop 10 Countries by P&L:")
print(country_summary)

# Account structure analysis
account_summary = df.groupby(['account_level_1', 'account_level_2']).agg({
    'amount_gbp': 'sum'
}).sort_values('amount_gbp', ascending=False).head(10)

print("\nTop Revenue/Cost Categories:")
print(account_summary)