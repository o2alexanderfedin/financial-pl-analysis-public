---
description: Run complete financial analysis pipeline using parallel map/reduce execution
allowed-tools: Read, Write, Bash, TodoWrite, Task
---

Execute the complete GP L90D analysis pipeline using parallel subtasks and map/reduce patterns.

## MANDATORY: Start with Micro-Planning

```natural-language
Create analysis pipeline plan using TodoWrite:
1. Data setup and validation (parallel)
2. Current state analysis (parallel) 
3. Initiative impact mapping (parallel)
4. Root cause analysis (parallel)
5. Opportunity identification (parallel)
6. Consolidation and recommendations (sequential)
7. Report generation (sequential)
```

## Phase 1: Data Setup (Parallel Map)

Execute these scenarios in parallel:

```natural-language
PARALLEL SUBTASK 1: "Database Setup"
Scenario: Set up PostgreSQL and load data
- Use /project:sql/db-setup command with CSV path
- Create optimized indexes for analysis
- Verify row counts and date ranges
- Write status to progress/db_setup.md
- Update TodoWrite when complete

PARALLEL SUBTASK 2: "Data Validation"
Scenario: Validate data integrity
- Invoke financial-validator agent for comprehensive checks
- Verify GP calculation accuracy
- Check for data anomalies
- Write validation results to progress/data_validation.md
- Update TodoWrite when complete

PARALLEL SUBTASK 3: "Baseline Metrics"
Scenario: Calculate initial KPIs
- Use /project:sql/generate-analysis for baseline queries
- Calculate total GP L90D
- Get user counts and transaction volumes
- Write metrics to progress/baseline_metrics.md
- Update TodoWrite when complete
```

## Phase 2: Analysis (Parallel Map)

Execute comprehensive analysis in parallel:

```natural-language
PARALLEL SUBTASK GROUP A: "Current State Analysis"
Scenario: Analyze current GP performance
- Invoke root-cause-analyzer agent for GP breakdown
- Use /project:sql/generate-analysis for segmentation queries
- Identify top 10 loss-making categories
- Analyze GP trends over 90 days
- Write findings to progress/current_state.md

PARALLEL SUBTASK GROUP B: "Initiative Impact Analysis"
Scenario: Map 17 initiatives to P&L impacts
Split into sub-parallel tasks:

  SUB-TASK B1: "High Impact Initiatives (1-7)"
  - Invoke initiative-analyzer agent
  - Focus on: loan rates, savings rates, Stays cashback, card vendors
  - Quantify GP impact for each
  - Write to progress/high_impact_initiatives.md

  SUB-TASK B2: "Medium Impact Initiatives (8-14)"
  - Invoke initiative-analyzer agent
  - Focus on: E-sims, vending machines, new plans, terminals
  - Quantify GP impact for each
  - Write to progress/medium_impact_initiatives.md

  SUB-TASK B3: "Low Impact Initiatives (15-17)"
  - Quick assessment of operational initiatives
  - Document any unexpected impacts
  - Write to progress/low_impact_initiatives.md

PARALLEL SUBTASK GROUP C: "Segmentation Analysis"
Scenario: Analyze performance by segments
  SUB-TASK C1: "Geographic Analysis"
  - GP by country with focus on RO, DE, LT, HU
  - Initiative impacts by geography
  - Write to progress/geographic_analysis.md

  SUB-TASK C2: "Plan Type Analysis"
  - GP by user plan (Standard, Plus, Premium, Metal, Ultra)
  - Plan migration patterns
  - Write to progress/plan_analysis.md

  SUB-TASK C3: "Product Line Analysis"
  - GP by account levels (Cards, FX, Credit, Savings, etc.)
  - Product profitability trends
  - Write to progress/product_analysis.md
```

## Phase 3: Root Cause & Opportunities (Parallel Map)

```natural-language
PARALLEL SUBTASK GROUP D: "Root Cause Analysis"
Scenario: Deep dive into GP deterioration
- Invoke root-cause-analyzer agent
- Decompose issues into:
  - Revenue deterioration (volume vs rate)
  - Cost escalation (vendor vs operational)
  - Strategic misalignment (cannibalization)
- Create root cause tree diagram
- Write comprehensive analysis to progress/root_causes.md

PARALLEL SUBTASK GROUP E: "Opportunity Identification"
Scenario: Find £4M+ in improvements
- Use /project:analysis/find-opportunities command with target 4
- Invoke multiple agents to validate opportunities:
  - sql-optimizer for sizing queries
  - initiative-analyzer for reversal potential
  - root-cause-analyzer for improvement validation
- Categorize as quick wins vs strategic
- Write opportunities to progress/opportunities.md
```

## Phase 4: Reduce (Sequential Consolidation)

```natural-language
SEQUENTIAL TASK 1: "Synthesize All Findings"
Scenario: Consolidate parallel analysis results
1. Read all progress/*.md files
2. Identify key themes and patterns
3. Validate opportunities sum to £4M+
4. Prioritize recommendations by ROI
5. Write synthesis to progress/synthesis.md

SEQUENTIAL TASK 2: "Generate Recommendations"
Scenario: Create actionable recommendations
1. Top 5 quick wins (0-3 months)
2. Top 5 strategic initiatives (3-12 months)
3. Risk mitigation strategies
4. Implementation roadmap
5. Write to progress/recommendations.md
```

## Phase 5: Report Generation (Sequential)

```natural-language
SEQUENTIAL TASK 3: "Create Executive Report"
Scenario: Build final deliverable
- Invoke markdown-reporter agent
- Use /project:report/create-summary for executive summary
- Include:
  - Mermaid diagrams for root causes
  - Charts from analysis
  - Implementation Gantt chart
  - Risk matrix
- Generate final report at progress/executive_report.md
- Convert to PDF when complete
```

## Progress Monitoring

Throughout execution:
1. Check progress/*.md files for intermediate results
2. Update TodoWrite continuously
3. Monitor for blocking issues
4. Escalate critical findings immediately

## Intelligent Agent/Command Selection

The pipeline automatically selects appropriate tools:
- **financial-validator**: Data quality checks
- **initiative-analyzer**: Initiative impact assessment
- **root-cause-analyzer**: Deep problem analysis
- **sql-optimizer**: Query optimization
- **markdown-reporter**: Report generation
- **/project commands**: Specific task execution

## Output Structure

Final deliverable at `progress/executive_report.md`:
- Executive Summary (1 page)
- Current State Analysis (2 pages)
- Initiative Impacts (2 pages)
- Root Causes (2 pages)
- Recommendations (2 pages)
- Implementation Roadmap (1 page)

Remember: This command orchestrates a complex parallel analysis. Always start with TodoWrite, leverage parallel execution for independent tasks, use appropriate agents and commands for each scenario, and document everything in the progress directory.