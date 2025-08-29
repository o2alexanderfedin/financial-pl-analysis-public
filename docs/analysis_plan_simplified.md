# Revolut GP L90D Analysis - Simplified Plan

## Objective
**Find £4M in GP improvements within 6-12 months**

## Core Approach (KISS Principle)
1. **Find the money**: Where are we losing the most GP?
2. **Link to initiatives**: Which of the 17 changes caused the losses?
3. **Fix the biggest problems**: Focus on top 5 opportunities that get us to £4M
4. **Present clearly**: 10-page PDF with actionable recommendations

## Data Analysis Steps

### Step 1: Load Data & Calculate Baseline (30 min)
```python
# Simple PostgreSQL setup
# Load CSV → Calculate total GP L90D → Validate it's actually 90 days
```

### Step 2: Find Biggest Problems (1 hour)
```sql
-- Where are we losing money?
SELECT account_level_2, SUM(amount_gbp * 1000) as total_gp
FROM pnl_data
GROUP BY account_level_2
ORDER BY total_gp ASC  -- Negatives first
LIMIT 10;
```

### Step 3: Map Initiatives to Losses (2 hours)
Focus ONLY on high-impact initiatives that directly affect P&L:

| Initiative | Where to Look | Expected Impact |
|------------|--------------|-----------------|
| Loan rate cuts (RO, DE, LT) | Credit GP in these countries | Revenue ↓ |
| Savings rate increase (Metal/Ultra) | Savings costs by plan | Costs ↑ |
| Stays cashback cut 30% | Lifestyle → Stays | GP ↑ |
| Card vendor changes | Card Payments costs | Costs ↑ |
| German loan provisions 2x | Credit → Provisions in DE | Costs ↑ |
| HUF/RON free transfers | Bank Payments in HU/RO | Revenue ↓ |

### Step 4: Size Opportunities (1 hour)
For each problem area:
1. Calculate current GP loss
2. Estimate improvement potential
3. Rank by impact vs effort

### Step 5: Build Recommendations (1 hour)
- Focus on **reversible decisions** first
- Prioritize **quick wins** (< 3 months)
- Must total **£4M+** in improvements

## Deliverable Structure (10 pages max)

### Executive Report Format (Markdown → PDF):
1. **Executive Summary** (1 page)
   - Current GP L90D: £X
   - Gap to close: £4M
   - Top 5 recommendations
   - Mermaid pie chart of GP composition

2. **Current State** (2 pages)
   - GP breakdown table
   - Mermaid treemap of loss makers
   - Python-generated trend charts embedded

3. **Initiative Impact** (2 pages)
   - Impact analysis table
   - Mermaid flowchart showing initiative → P&L impact chains
   - Before/after comparison charts

4. **Root Causes** (2 pages)
   - Mermaid diagram of root cause tree
   - Data tables supporting each cause
   - Python scatter plots for correlations

5. **Recommendations** (2 pages)
   - Opportunity sizing table
   - Mermaid Gantt chart for implementation timeline
   - Expected impact waterfall chart

6. **Implementation Roadmap** (1 page)
   - Mermaid flowchart of implementation steps
   - Quick wins vs strategic initiatives table
   - Risk matrix

### Example Mermaid Diagrams to Include:
```mermaid
graph TD
    A[GP Decline £XM] --> B[Revenue Issues]
    A --> C[Cost Increases]
    B --> D[Loan Rate Cuts]
    B --> E[Free Transfers]
    C --> F[Card Vendor Costs]
    C --> G[Savings Interest]
```

## What We're NOT Doing (YAGNI)
- Complex statistical modeling
- Analyzing all 17 initiatives equally
- Building interactive dashboards
- Deep cohort analysis
- Predictive modeling

## Success Criteria
✓ Found £4M+ in opportunities
✓ Clear link between data and recommendations
✓ Actionable next steps
✓ Executive-ready presentation

## Tools & Output Format
- **PostgreSQL**: Data processing (already in Docker)
- **Python**: Analysis and chart generation
- **Markdown**: Final report writing with embedded visualizations
- **Mermaid**: Flowcharts and diagrams for process flows and recommendations
- **Markdown to PDF**: Convert final markdown report with Mermaid diagrams to PDF

### Report Format Benefits
- **Markdown**: Clean, structured documentation with tables and formatting
- **Mermaid Diagrams**: Clear visual representation of:
  - Initiative impact flows
  - Root cause analysis trees
  - Implementation roadmaps
  - P&L breakdown hierarchies
- **Version Control**: Markdown + Mermaid are text-based, easy to track changes
- **Professional Output**: Clean PDF generation from markdown source

## Final Output Files
```
/output/
  ├── revolut_gp_analysis.md          # Main markdown report with Mermaid diagrams
  ├── charts/                          # Python-generated charts as images
  │   ├── gp_trends.png
  │   ├── initiative_impacts.png
  │   └── opportunity_waterfall.png
  ├── revolut_gp_analysis.pdf         # Final PDF (converted from markdown)
  └── supporting_code.py               # Analysis code for reproducibility
```

## Timeline: 5-6 hours total
- Setup & exploration: 1 hour
- Analysis: 3 hours
- Recommendations & markdown report writing: 1-2 hours
- PDF generation: 15 minutes