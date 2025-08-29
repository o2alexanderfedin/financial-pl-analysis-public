#!/usr/bin/env python3
"""Load P&L data into PostgreSQL for analysis"""

import pandas as pd
import psycopg2
from psycopg2 import sql
import sys

# Database connection parameters
DB_PARAMS = {
    'host': 'localhost',
    'port': 5432,
    'database': 'revolut_analysis',
    'user': 'postgres',
    'password': 'password'
}

def create_schema(conn):
    """Create the database schema"""
    create_table_sql = """
    DROP TABLE IF EXISTS pnl_data;
    
    CREATE TABLE pnl_data (
        id SERIAL PRIMARY KEY,
        user_id VARCHAR(50),
        pnl_date DATE,
        user_city VARCHAR(100),
        user_country VARCHAR(100),
        account_level_1 VARCHAR(100),
        account_level_2 VARCHAR(100),
        account_level_3 VARCHAR(100),
        account_level_4 VARCHAR(100),
        amount_gbp DECIMAL(20,10),
        user_type VARCHAR(50),
        age_group VARCHAR(20),
        onboarded_date TIMESTAMP,
        user_state VARCHAR(20),
        user_plan VARCHAR(50),
        is_nap VARCHAR(20),
        pnl_month VARCHAR(10)
    );
    
    -- Create indexes for performance
    CREATE INDEX idx_pnl_date ON pnl_data(pnl_date);
    CREATE INDEX idx_user_type ON pnl_data(user_type);
    CREATE INDEX idx_account_levels ON pnl_data(account_level_1, account_level_2);
    CREATE INDEX idx_user_country ON pnl_data(user_country);
    CREATE INDEX idx_user_plan ON pnl_data(user_plan);
    """
    
    with conn.cursor() as cur:
        cur.execute(create_table_sql)
        conn.commit()
    print("✓ Schema created successfully")

def load_data(conn, csv_path):
    """Load CSV data into PostgreSQL"""
    print(f"Loading data from {csv_path}...")
    
    # Read CSV in chunks to handle large file
    chunk_size = 10000
    total_rows = 0
    
    for chunk_num, chunk in enumerate(pd.read_csv(csv_path, chunksize=chunk_size)):
        # Clean column names
        chunk.columns = chunk.columns.str.strip()
        
        # Replace NaN values with None for proper NULL handling
        chunk = chunk.where(pd.notna(chunk), None)
        
        # Prepare data for insertion
        with conn.cursor() as cur:
            for _, row in chunk.iterrows():
                insert_sql = """
                INSERT INTO pnl_data (
                    user_id, pnl_date, user_city, user_country,
                    account_level_1, account_level_2, account_level_3, account_level_4,
                    amount_gbp, user_type, age_group, onboarded_date,
                    user_state, user_plan, is_nap, pnl_month
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                
                # Handle onboarded_date - convert to None if NaN
                onboarded_value = row.get('onboarded_date')
                if pd.isna(onboarded_value):
                    onboarded_value = None
                
                cur.execute(insert_sql, (
                    row.get('user_id'),
                    row.get('pnl_date'),
                    row.get('user_city'),
                    row.get('user_country'),
                    row.get('account_level_1'),
                    row.get('account_level_2'),
                    row.get('account_level_3'),
                    row.get('account_level_4'),
                    row.get('amount_gbp'),
                    row.get('user_type'),
                    row.get('age_group'),
                    onboarded_value,
                    row.get('user_state'),
                    row.get('user_plan'),
                    row.get('is_nap'),
                    row.get('pnl_month')
                ))
            
            conn.commit()
            total_rows += len(chunk)
            print(f"  Loaded chunk {chunk_num + 1} ({total_rows:,} rows total)")
    
    print(f"✓ Loaded {total_rows:,} rows successfully")
    return total_rows

def validate_data(conn):
    """Run basic validation queries"""
    with conn.cursor() as cur:
        # Check total rows
        cur.execute("SELECT COUNT(*) FROM pnl_data")
        total = cur.fetchone()[0]
        
        # Check date range
        cur.execute("SELECT MIN(pnl_date), MAX(pnl_date) FROM pnl_data")
        min_date, max_date = cur.fetchone()
        
        # Calculate total GP
        cur.execute("SELECT SUM(amount_gbp * 1000) as total_gp FROM pnl_data")
        total_gp = cur.fetchone()[0]
        
        print("\n📊 Data Summary:")
        print(f"  Total records: {total:,}")
        print(f"  Date range: {min_date} to {max_date}")
        print(f"  Total GP L90D: £{total_gp:,.2f}")
        
        return total, min_date, max_date, total_gp

def main():
    """Main execution"""
    csv_path = "/Users/alexanderfedin/Projects/demos/Khmel/home_task_vf 2/dataset.csv"
    
    try:
        # Connect to database
        print("Connecting to PostgreSQL...")
        conn = psycopg2.connect(**DB_PARAMS)
        print("✓ Connected successfully")
        
        # Create schema
        create_schema(conn)
        
        # Load data
        load_data(conn, csv_path)
        
        # Validate
        validate_data(conn)
        
        print("\n✅ Database setup complete! Ready for analysis.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()