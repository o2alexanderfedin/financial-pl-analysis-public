---
description: Generate SQL query for financial analysis
argument-hint: [analysis_type: segmentation|trend|impact|comparison]
---

Generate optimized PostgreSQL query for: $ARGUMENTS

Create a well-structured SQL query that:
1. Uses CTEs for readability and performance
2. Includes appropriate window functions where needed
3. Has clear column aliases
4. Includes comments explaining business logic
5. Handles NULL values appropriately
6. Optimizes for large dataset performance

Output format:
- SQL query with proper formatting
- Explanation of what the query analyzes
- Expected output columns and their meanings
- Suggested indexes if needed for performance

Focus on financial analysis best practices and ensure the query is production-ready.