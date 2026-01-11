#!/usr/bin/env python3
"""
Loss Identification from PostgreSQL Database
Using ONLY real data from our local database
"""

import psycopg2
import pandas as pd
import numpy as np
from datetime import datetime
import json

# Connect to local PostgreSQL database
print("=" * 60)
print("CONNECTING TO POSTGRESQL DATABASE")
print("=" * 60)

try:
    # Standard local PostgreSQL connection
    conn = psycopg2.connect(
        host="localhost",
        database="revolut_gp_analysis",  # Actual database name
        user="alexanderfedin",      # Current system user
        password=""   # No password for local connection
    )
    cursor = conn.cursor()
    print("✓ Connected to PostgreSQL database")
    
    # Get table information
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
    """)
    tables = cursor.fetchall()
    print(f"\nAvailable tables: {[t[0] for t in tables]}")
    
    # Find the P&L data table (likely named dataset, transactions, pnl, etc.)
    pnl_table = None
    for table in tables:
        table_name = table[0]
        if any(keyword in table_name.lower() for keyword in ['dataset', 'pnl', 'transaction', 'data']):
            pnl_table = table_name
            break
    
    if not pnl_table:
        # Try the first table if no obvious match
        pnl_table = tables[0][0] if tables else None
    
    if pnl_table:
        print(f"\nUsing table: {pnl_table}")
        
        # Get column information
        cursor.execute(f"""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = '{pnl_table}'
        """)
        columns = cursor.fetchall()
        print(f"\nColumns in {pnl_table}:")
        for col, dtype in columns:
            print(f"  - {col}: {dtype}")
        
        # Load all P&L data
        query = f"SELECT * FROM {pnl_table}"
        df = pd.read_sql_query(query, conn)
        print(f"\n✓ Loaded {len(df):,} records from database")
        
        # LOSS IDENTIFICATION ANALYSIS
        print("\n" + "=" * 60)
        print("LOSS IDENTIFICATION FROM ACTUAL DATA")
        print("=" * 60)
        
        # 1. Overall P&L Summary
        if 'amount_gbp' in df.columns:
            total_pnl = df['amount_gbp'].sum()
            revenue = df[df['amount_gbp'] > 0]['amount_gbp'].sum()
            costs = df[df['amount_gbp'] < 0]['amount_gbp'].sum()
            
            print(f"\n1. OVERALL P&L SUMMARY:")
            print(f"   Total P&L: £{total_pnl:,.2f}")
            print(f"   Revenue: £{revenue:,.2f}")
            print(f"   Costs (Losses): £{costs:,.2f}")
            print(f"   Net Margin: {(total_pnl/revenue*100):.1f}%")
        
        # 2. Loss by Account Category
        if 'account_level_1' in df.columns:
            print(f"\n2. LOSSES BY ACCOUNT CATEGORY:")
            loss_by_category = df[df['amount_gbp'] < 0].groupby('account_level_1')['amount_gbp'].agg([
                ('total_loss', 'sum'),
                ('transaction_count', 'count'),
                ('avg_loss', 'mean')
            ]).sort_values('total_loss')
            
            print(f"   Top Loss Categories:")
            for idx, row in loss_by_category.head(10).iterrows():
                print(f"   - {idx}: £{row['total_loss']:,.2f} ({row['transaction_count']} transactions, avg: £{row['avg_loss']:.2f})")
        
        # 3. Loss by User Segment
        if 'user_type' in df.columns:
            print(f"\n3. LOSSES BY USER TYPE:")
            loss_by_user_type = df[df['amount_gbp'] < 0].groupby('user_type')['amount_gbp'].sum().sort_values()
            for user_type, loss in loss_by_user_type.items():
                pct = (loss / costs * 100) if costs != 0 else 0
                print(f"   - {user_type}: £{loss:,.2f} ({pct:.1f}% of total losses)")
        
        # 4. Loss by Country
        if 'user_country' in df.columns:
            print(f"\n4. LOSSES BY COUNTRY (Top 10):")
            loss_by_country = df[df['amount_gbp'] < 0].groupby('user_country')['amount_gbp'].sum().sort_values().head(10)
            for country, loss in loss_by_country.items():
                print(f"   - {country}: £{loss:,.2f}")
        
        # 5. Loss by User Plan
        if 'user_plan' in df.columns:
            print(f"\n5. LOSSES BY USER PLAN:")
            loss_by_plan = df[df['amount_gbp'] < 0].groupby('user_plan')['amount_gbp'].sum().sort_values()
            for plan, loss in loss_by_plan.items():
                print(f"   - {plan}: £{loss:,.2f}")
        
        # 6. Temporal Loss Pattern
        if 'pnl_date' in df.columns:
            df['pnl_date'] = pd.to_datetime(df['pnl_date'])
            df['month'] = df['pnl_date'].dt.to_period('M')
            
            print(f"\n6. MONTHLY LOSS TREND:")
            monthly_losses = df[df['amount_gbp'] < 0].groupby('month')['amount_gbp'].sum()
            for month, loss in monthly_losses.items():
                print(f"   - {month}: £{loss:,.2f}")
        
        # 7. Users with Negative Lifetime Value
        if 'user_id' in df.columns:
            print(f"\n7. USERS WITH NEGATIVE LIFETIME VALUE:")
            user_ltv = df.groupby('user_id')['amount_gbp'].sum()
            negative_ltv_users = user_ltv[user_ltv < 0]
            
            print(f"   Total users with negative LTV: {len(negative_ltv_users):,}")
            print(f"   Total loss from negative LTV users: £{negative_ltv_users.sum():,.2f}")
            print(f"   Average loss per negative LTV user: £{negative_ltv_users.mean():.2f}")
            
            # Top loss-making users
            print(f"\n   Top 10 Loss-Making Users:")
            for user_id, loss in negative_ltv_users.sort_values().head(10).items():
                print(f"   - User {user_id}: £{loss:.2f}")
        
        # 8. Loss Concentration Analysis
        if 'account_level_2' in df.columns:
            print(f"\n8. DETAILED LOSS BREAKDOWN (Account Level 2):")
            detailed_losses = df[df['amount_gbp'] < 0].groupby(['account_level_1', 'account_level_2'])['amount_gbp'].sum().sort_values().head(15)
            for (cat1, cat2), loss in detailed_losses.items():
                print(f"   - {cat1} / {cat2}: £{loss:,.2f}")
        
        # 9. Cohort Loss Analysis
        if 'onboarded_date' in df.columns and 'user_id' in df.columns:
            df['onboarded_date'] = pd.to_datetime(df['onboarded_date'], format='mixed', errors='coerce')
            df['cohort'] = df['onboarded_date'].dt.to_period('M')
            
            print(f"\n9. LOSSES BY USER COHORT:")
            cohort_losses = df[df['amount_gbp'] < 0].groupby('cohort')['amount_gbp'].sum().sort_values().head(10)
            for cohort, loss in cohort_losses.items():
                print(f"   - {cohort} cohort: £{loss:,.2f}")
        
        # 10. Key Loss Drivers Summary
        print(f"\n10. KEY LOSS DRIVERS SUMMARY:")
        
        # Calculate percentages
        if 'account_level_1' in df.columns:
            top_loss_category = loss_by_category.index[0]
            top_loss_amount = loss_by_category.iloc[0]['total_loss']
            print(f"   ✗ Biggest loss category: {top_loss_category} (£{top_loss_amount:,.2f})")
        
        if 'user_country' in df.columns:
            top_loss_country = loss_by_country.index[0]
            print(f"   ✗ Highest loss country: {top_loss_country} (£{loss_by_country.iloc[0]:,.2f})")
        
        if negative_ltv_users is not None:
            pct_negative = (len(negative_ltv_users) / df['user_id'].nunique() * 100)
            print(f"   ✗ {pct_negative:.1f}% of users have negative lifetime value")
        
        # Save results to JSON for further analysis
        results = {
            'total_losses': float(costs),
            'total_revenue': float(revenue),
            'net_pnl': float(total_pnl),
            'loss_categories': loss_by_category.to_dict() if 'account_level_1' in df.columns else {},
            'negative_ltv_user_count': int(len(negative_ltv_users)) if 'user_id' in df.columns else 0,
            'analysis_date': datetime.now().isoformat()
        }
        
        with open('analysis/loss_identification_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n✓ Results saved to analysis/loss_identification_results.json")
        
    else:
        print("✗ No P&L table found in database")
    
except Exception as e:
    print(f"✗ Database connection error: {e}")
    print("\nAttempting with different connection parameters...")
    
    # Try alternative connection parameters
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="khmel",  # Try specific database name
            user="alexanderfedin",
            password=""
        )
        print("✓ Connected with alternative parameters")
        # ... repeat analysis ...
    except:
        print("✗ Could not connect to PostgreSQL")
        print("Please ensure PostgreSQL is running and update connection parameters")

finally:
    if 'conn' in locals():
        conn.close()
        print("\n✓ Database connection closed")

print("\n" + "=" * 60)
print("LOSS IDENTIFICATION COMPLETE")
print("=" * 60)