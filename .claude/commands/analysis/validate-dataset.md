---
description: Validate financial dataset for integrity and anomalies
argument-hint: [csv_file_path]
allowed-tools: Read, Bash, Write
---

Validate the financial dataset at path: $ARGUMENTS

Perform these validation checks:
1. Data completeness - check for missing values in critical columns
2. Mathematical integrity - verify GP = Revenue - Costs where applicable
3. Statistical outliers - identify values beyond 3 standard deviations
4. Date consistency - ensure date ranges are complete and logical
5. Amount validation - confirm amounts are in expected units (£1,000s)
6. Duplicate detection - find potential duplicate transactions
7. Category validation - ensure account levels follow expected hierarchy

Generate a validation report with:
- Summary statistics for all numeric columns
- List of data quality issues found
- Recommendations for data cleaning
- Risk assessment for analysis accuracy

Use pandas for analysis and create clear markdown output with findings.