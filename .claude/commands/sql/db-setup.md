---
description: Set up PostgreSQL database for analysis
argument-hint: [csv_file_path]
allowed-tools: Bash, Write
---

Set up PostgreSQL database and load data from: $ARGUMENTS

Execute these steps:

1. **Connect to PostgreSQL**
   - Use Docker container if available
   - Create database if not exists: revolut_analysis

2. **Create Schema**
```sql
CREATE TABLE IF NOT EXISTS pnl_data (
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
```

3. **Create Indexes**
   - Date index for time-based queries
   - Account level indexes for aggregations
   - User type and plan indexes for segmentation

4. **Load Data**
   - Use COPY command for efficient loading
   - Handle CSV headers appropriately
   - Validate row count after loading

5. **Verify Data**
   - Check total records loaded
   - Validate date range (should be 90 days)
   - Calculate initial GP total

Output connection details and summary statistics.