#!/usr/bin/env python3
"""
Find and analyze ONLY the real data we have
No BS, no fabrication
"""

import pandas as pd
import numpy as np
import os

print("=" * 60)
print("SEARCHING FOR REAL DATA ONLY")
print("=" * 60)

# Check what CSV file we actually have
csv_file = 'data/home_task_vf 2/dataset.csv'

if os.path.exists(csv_file):
    print(f"\n✓ Found data file: {csv_file}")
    
    # Load the ACTUAL data
    df = pd.read_csv(csv_file)
    
    print(f"\nActual Data Summary:")
    print(f"- Total rows: {len(df):,}")
    print(f"- Columns: {list(df.columns)}")
    
    # Check for actual P&L data
    if 'amount_gbp' in df.columns:
        print(f"\n✓ Found P&L column: amount_gbp")
        print(f"  Total P&L: £{df['amount_gbp'].sum():,.2f}")
        print(f"  Positive (Revenue): £{df[df['amount_gbp'] > 0]['amount_gbp'].sum():,.2f}")
        print(f"  Negative (Costs): £{df[df['amount_gbp'] < 0]['amount_gbp'].sum():,.2f}")
    
    # Check for user data
    if 'user_id' in df.columns:
        print(f"\n✓ Found user column: user_id")
        print(f"  Unique users: {df['user_id'].nunique():,}")
    
    # Check for date columns
    date_cols = [col for col in df.columns if 'date' in col.lower()]
    if date_cols:
        print(f"\n✓ Found date columns: {date_cols}")
        for col in date_cols:
            try:
                dates = pd.to_datetime(df[col], format='mixed', errors='coerce')
                valid_dates = dates.dropna()
                if len(valid_dates) > 0:
                    print(f"  {col}: {valid_dates.min()} to {valid_dates.max()}")
            except:
                pass
    
    # Check for cohort-relevant columns
    if 'onboarded_date' in df.columns and 'pnl_date' in df.columns:
        print(f"\n✓ Can perform cohort analysis with onboarded_date and pnl_date")
    
    # Check for segmentation columns
    segment_cols = ['user_country', 'user_plan', 'user_type', 'account_level_1', 'account_level_2']
    available_segments = [col for col in segment_cols if col in df.columns]
    if available_segments:
        print(f"\n✓ Available segmentation columns: {available_segments}")
        for col in available_segments[:3]:  # Show top 3
            print(f"  {col}: {df[col].nunique()} unique values")
    
    # Save a sample for review
    print(f"\n✓ Data structure (first 5 rows):")
    print(df.head())
    
else:
    print(f"\n✗ Data file not found: {csv_file}")
    print("\nSearching for other data files...")
    
    # Search for any CSV files
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.csv'):
                filepath = os.path.join(root, file)
                print(f"  Found: {filepath}")
                try:
                    test_df = pd.read_csv(filepath, nrows=5)
                    print(f"    Columns: {list(test_df.columns)[:5]}...")
                except:
                    pass

print("\n" + "=" * 60)
print("DATA SEARCH COMPLETE")
print("=" * 60)