#!/usr/bin/env python3
"""
Load Revolut P&L data into PostgreSQL
Following clean code principles and proper error handling
"""

import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
import json
import sys
from pathlib import Path
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataLoader:
    """Handle data loading with SOLID principles"""
    
    def __init__(self, db_config):
        self.db_config = db_config
        self.conn = None
        self.cur = None
        
    def connect(self):
        """Establish database connection"""
        try:
            self.conn = psycopg2.connect(**self.db_config)
            self.cur = self.conn.cursor()
            logger.info("✅ Connected to PostgreSQL")
            return True
        except Exception as e:
            logger.error(f"❌ Connection failed: {e}")
            return False
    
    def create_table(self):
        """Create transactions table if not exists"""
        create_sql = """
        CREATE TABLE IF NOT EXISTS public.transactions (
            id SERIAL PRIMARY KEY,
            user_id VARCHAR(50),
            pnl_date DATE,
            user_city VARCHAR(100),
            user_country VARCHAR(100),
            account_level_1 VARCHAR(100),
            account_level_2 VARCHAR(100),
            account_level_3 VARCHAR(100),
            account_level_4 VARCHAR(100),
            amount_gbp NUMERIC(20,10),
            user_type VARCHAR(50),
            age_group VARCHAR(20),
            user_state VARCHAR(20),
            user_plan VARCHAR(50),
            is_nap VARCHAR(20),
            onboarded_date TIMESTAMP
        );
        
        -- Create indexes for performance
        CREATE INDEX IF NOT EXISTS idx_trans_pnl_date ON transactions(pnl_date);
        CREATE INDEX IF NOT EXISTS idx_trans_user_id ON transactions(user_id);
        CREATE INDEX IF NOT EXISTS idx_trans_account_l1 ON transactions(account_level_1);
        CREATE INDEX IF NOT EXISTS idx_trans_user_country ON transactions(user_country);
        """
        
        try:
            self.cur.execute(create_sql)
            self.conn.commit()
            logger.info("✅ Table structure created/verified")
            return True
        except Exception as e:
            logger.error(f"❌ Table creation failed: {e}")
            self.conn.rollback()
            return False
    
    def load_csv_data(self, csv_path):
        """Load data from CSV file"""
        try:
            # Read CSV
            logger.info(f"📖 Reading CSV from {csv_path}")
            df = pd.read_csv(csv_path)
            logger.info(f"✅ Loaded {len(df)} records")
            
            # Clean data
            df['pnl_date'] = pd.to_datetime(df['pnl_date']).dt.date
            df['onboarded_date'] = pd.to_datetime(df['onboarded_date'], errors='coerce')
            
            # Replace NaN with None for PostgreSQL
            df = df.where(pd.notnull(df), None)
            
            # Check if table already has data
            self.cur.execute("SELECT COUNT(*) FROM transactions")
            existing_count = self.cur.fetchone()[0]
            
            if existing_count > 0:
                logger.info(f"ℹ️ Table already contains {existing_count} records")
                return existing_count
            
            # Prepare data for insertion
            records = []
            for _, row in df.iterrows():
                record = row.to_dict()
                # Handle NaT values explicitly
                if pd.isna(record.get('onboarded_date')):
                    record['onboarded_date'] = None
                records.append(record)
            
            # Insert data in batches
            insert_sql = """
            INSERT INTO transactions (
                user_id, pnl_date, user_city, user_country,
                account_level_1, account_level_2, account_level_3, account_level_4,
                amount_gbp, user_type, age_group, user_state, user_plan, is_nap, onboarded_date
            ) VALUES (
                %(user_id)s, %(pnl_date)s, %(user_city)s, %(user_country)s,
                %(account_level_1)s, %(account_level_2)s, %(account_level_3)s, %(account_level_4)s,
                %(amount_gbp)s, %(user_type)s, %(age_group)s, %(user_state)s, %(user_plan)s, 
                %(is_nap)s, %(onboarded_date)s
            )
            """
            
            logger.info("💾 Inserting data in batches...")
            execute_batch(self.cur, insert_sql, records, page_size=1000)
            self.conn.commit()
            
            # Verify insertion
            self.cur.execute("SELECT COUNT(*) FROM transactions")
            final_count = self.cur.fetchone()[0]
            logger.info(f"✅ Successfully loaded {final_count} records")
            
            return final_count
            
        except Exception as e:
            logger.error(f"❌ Data loading failed: {e}")
            self.conn.rollback()
            return 0
    
    def close(self):
        """Close database connection"""
        if self.cur:
            self.cur.close()
        if self.conn:
            self.conn.close()
        logger.info("👋 Database connection closed")

def main():
    """Main execution function"""
    
    # Database configuration
    db_config = {
        'host': 'localhost',
        'database': 'revolut_gp_analysis',
        'user': 'alexanderfedin',
        'password': ''
    }
    
    # CSV file path
    csv_path = Path('/Users/alexanderfedin/Projects/demos/Khmel/data/home_task_vf 2/dataset.csv')
    
    if not csv_path.exists():
        logger.error(f"❌ CSV file not found: {csv_path}")
        sys.exit(1)
    
    # Initialize loader
    loader = DataLoader(db_config)
    
    # Execute loading process
    if loader.connect():
        if loader.create_table():
            count = loader.load_csv_data(csv_path)
            
            # Save metadata
            metadata = {
                'loaded_at': datetime.now().isoformat(),
                'record_count': count,
                'source_file': str(csv_path),
                'database': db_config['database']
            }
            
            metadata_path = Path('reports-v2/intermediate_results/data_load_metadata.json')
            metadata_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"📝 Metadata saved to {metadata_path}")
    
    loader.close()

if __name__ == '__main__':
    main()