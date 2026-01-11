#!/usr/bin/env python3
"""
Save existing Monte Carlo results to PostgreSQL database
"""

import psycopg2
import pandas as pd
import json
from datetime import datetime

print("=" * 60)
print("SAVING MONTE CARLO RESULTS TO DATABASE")
print("=" * 60)

# Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="revolut_gp_analysis",
    user="alexanderfedin",
    password=""
)
cursor = conn.cursor()

# Load existing Monte Carlo results
print("\nLoading existing Monte Carlo results...")
summary_df = pd.read_csv('reports/monte_carlo_summary.csv')
scenarios_df = pd.read_csv('reports/monte_carlo_top_scenarios.csv')

print(f"✓ Loaded summary with {len(summary_df)} metrics")
print(f"✓ Loaded {len(scenarios_df)} simulation scenarios")

# Create tables for Monte Carlo results
print("\nCreating database tables...")

# Drop existing tables if they exist
cursor.execute("DROP TABLE IF EXISTS monte_carlo_summary CASCADE")
cursor.execute("DROP TABLE IF EXISTS monte_carlo_scenarios CASCADE")

# Create summary table
cursor.execute("""
    CREATE TABLE monte_carlo_summary (
        metric VARCHAR(100) PRIMARY KEY,
        value NUMERIC,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

# Create scenarios table
cursor.execute("""
    CREATE TABLE monte_carlo_scenarios (
        simulation_id INTEGER PRIMARY KEY,
        investment NUMERIC,
        project_value NUMERIC,
        roi_percent NUMERIC,
        success BOOLEAN,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

conn.commit()
print("✓ Tables created successfully")

# Insert summary data
print("\nInserting summary data...")
for _, row in summary_df.iterrows():
    cursor.execute("""
        INSERT INTO monte_carlo_summary (metric, value)
        VALUES (%s, %s)
    """, (row['Metric'], row['Value (£)']))

# Insert scenario data
print("Inserting scenario data...")
for _, row in scenarios_df.iterrows():
    cursor.execute("""
        INSERT INTO monte_carlo_scenarios (simulation_id, investment, project_value, roi_percent, success)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        row['Simulation'],
        row['Investment'],
        row['Project_Value'],
        row['ROI_Percent'],
        row['Success']
    ))

conn.commit()
print(f"✓ Inserted {len(summary_df)} summary metrics")
print(f"✓ Inserted {len(scenarios_df)} simulation scenarios")

# Verify the data
print("\nVerifying database content...")

cursor.execute("SELECT COUNT(*) FROM monte_carlo_summary")
summary_count = cursor.fetchone()[0]
print(f"  monte_carlo_summary: {summary_count} records")

cursor.execute("SELECT COUNT(*) FROM monte_carlo_scenarios")
scenarios_count = cursor.fetchone()[0]
print(f"  monte_carlo_scenarios: {scenarios_count} records")

# Show key metrics from database
print("\nKey Metrics from Database:")
cursor.execute("""
    SELECT metric, value 
    FROM monte_carlo_summary 
    WHERE metric IN ('Mean Return', 'Investment Required', 'Success Rate', 'Expected ROI')
    ORDER BY metric
""")
for metric, value in cursor.fetchall():
    if 'Rate' in metric or 'ROI' in metric:
        print(f"  {metric}: {value:.1f}%")
    else:
        print(f"  {metric}: £{value:,.2f}")

# Show percentile data
print("\nPercentile Analysis from Database:")
cursor.execute("""
    SELECT 
        PERCENTILE_CONT(0.10) WITHIN GROUP (ORDER BY project_value) as p10,
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY project_value) as p50,
        PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY project_value) as p90
    FROM monte_carlo_scenarios
""")
p10, p50, p90 = cursor.fetchone()
print(f"  10th percentile: £{p10:,.2f}")
print(f"  50th percentile: £{p50:,.2f}")
print(f"  90th percentile: £{p90:,.2f}")

# Create a view for easy querying
print("\nCreating analysis view...")
cursor.execute("""
    CREATE OR REPLACE VIEW monte_carlo_analysis AS
    SELECT 
        AVG(investment) as avg_investment,
        AVG(project_value) as avg_return,
        AVG(roi_percent) as avg_roi,
        MIN(project_value) as min_return,
        MAX(project_value) as max_return,
        STDDEV(project_value) as return_volatility,
        COUNT(*) FILTER (WHERE success = true) * 100.0 / COUNT(*) as success_rate,
        PERCENTILE_CONT(0.10) WITHIN GROUP (ORDER BY project_value) as return_p10,
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY project_value) as return_p50,
        PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY project_value) as return_p90
    FROM monte_carlo_scenarios
""")
conn.commit()
print("✓ Created monte_carlo_analysis view")

# Test the view
cursor.execute("SELECT * FROM monte_carlo_analysis")
result = cursor.fetchone()
columns = [desc[0] for desc in cursor.description]
print("\nMonte Carlo Analysis View:")
for col, val in zip(columns, result):
    if val is not None:
        if 'rate' in col or 'roi' in col:
            print(f"  {col}: {val:.1f}%")
        else:
            print(f"  {col}: £{val:,.2f}")

# Close connection
conn.close()
print("\n" + "=" * 60)
print("✓ MONTE CARLO RESULTS SAVED TO DATABASE")
print("=" * 60)
print("\nYou can now query the results using:")
print("  - Table: monte_carlo_summary")
print("  - Table: monte_carlo_scenarios")
print("  - View: monte_carlo_analysis")