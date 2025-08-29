# Project Structure

## Revolut GP L90D Analysis - File Organization

```
Khmel/
├── reports/                     # Analysis outputs and executive reports
│   ├── revolut_gp_executive_report.md    # Main 10-page executive report
│   ├── GP_Recovery_Analysis_Summary.md   # £4M opportunity summary
│   ├── initiative_impact_analysis.md     # 17 initiatives impact assessment
│   ├── root_cause_analysis_report.md     # Deep-dive root cause analysis
│   └── validation_report.md              # Data quality validation report
│
├── sql/                         # SQL queries and database operations
│   ├── gp_recovery_queries.sql          # Optimized queries for £4M opportunities
│   ├── validation_queries.sql           # Data validation queries
│   └── validation_queries_fixed.sql     # Fixed validation queries
│
├── scripts/                     # Python scripts and utilities
│   └── setup_database.py               # PostgreSQL data loading script
│
├── data/                        # Raw data and datasets
│   ├── home_task_vf 2/                # Original dataset directory
│   │   ├── dataset.csv                # 196,187 P&L transactions
│   │   └── home_task_final.pdf        # Task requirements
│   ├── home_task_final.zip            # Archived original data
│   └── validation_results.txt         # Validation output logs
│
├── docs/                        # Documentation and planning
│   ├── analysis_plan.md               # Comprehensive analysis plan
│   ├── analysis_plan_simplified.md    # Simplified 5-step execution plan
│   ├── claude_agents_recommendations.md # AI agent architecture
│   └── parallel_execution_architecture.md # Map/reduce implementation
│
├── .claude/                     # Claude Code configuration
│   ├── agents/                         # Specialized analysis agents
│   │   ├── financial-validator.md     # Data validation agent
│   │   ├── initiative-analyzer.md     # Initiative impact agent
│   │   ├── root-cause-analyzer.md     # Root cause analysis agent
│   │   ├── sql-optimizer.md           # Query optimization agent
│   │   └── markdown-reporter.md       # Report generation agent
│   └── commands/                       # Slash commands
│       └── git/
│           └── git-flow.md             # Git workflow automation
│
├── progress/                    # Analysis progress tracking
├── .git/                       # Git repository
├── README.md                   # Project overview
├── LICENSE                     # MIT License
├── PROJECT_STRUCTURE.md       # This file
└── .gitignore                  # Git ignore rules
```

## Key Deliverables

### Primary Output
- **Executive Report**: `reports/revolut_gp_executive_report.md`
  - 10-page comprehensive analysis
  - £3.9M recovery plan (97% of £4M target)
  - Implementation roadmap with timelines

### Analysis Results
- **Opportunities**: £4.06M identified in `reports/GP_Recovery_Analysis_Summary.md`
- **Root Causes**: 71% operational failures documented in `reports/root_cause_analysis_report.md`
- **Initiative Impacts**: £7.8M decline mapped in `reports/initiative_impact_analysis.md`

### Technical Assets
- **Optimized SQL**: Performance-tuned queries in `sql/gp_recovery_queries.sql`
- **Data Pipeline**: PostgreSQL loader in `scripts/setup_database.py`
- **AI Agents**: 5 specialized agents for parallel analysis in `.claude/agents/`

## Database Configuration
- **Host**: localhost
- **Port**: 5432
- **Database**: revolut_analysis
- **Table**: pnl_data
- **Records**: 196,187 transactions
- **Period**: April 24 - July 23, 2024 (91 days)