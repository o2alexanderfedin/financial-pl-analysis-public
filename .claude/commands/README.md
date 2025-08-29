# Custom Claude Code Commands

## Overview
This directory contains custom slash commands for Claude Code, designed to streamline financial analysis workflows and general development tasks. Commands follow SOLID, KISS, DRY, and YAGNI principles.

## Command Structure
Commands are organized into logical subdirectories:
- `analysis/` - Financial data analysis workflows
- `sql/` - Database and SQL operations
- `report/` - Report generation and documentation
- `git/` - Version control workflows
- `dev/` - Development and refactoring tools

## Available Commands

### Financial Analysis Commands

#### `/project:analysis/validate-dataset [csv_file_path]`
Validates financial datasets for integrity, completeness, and anomalies.
- Checks mathematical consistency (GP = Revenue - Costs)
- Identifies statistical outliers
- Detects duplicates and missing values
- Generates validation report

#### `/project:analysis/find-opportunities [target_amount]`
Identifies profit improvement opportunities to reach a target amount.
- Analyzes loss centers and margin compression
- Categorizes quick wins vs strategic initiatives
- Provides data-backed recommendations
- Outputs prioritized action list

#### `/project:analysis/run-pipeline`
Executes the complete GP L90D analysis pipeline.
- Loads and validates data
- Performs comprehensive analysis
- Generates recommendations
- Creates executive report

### SQL Commands

#### `/project:sql/db-setup [csv_file_path]`
Sets up PostgreSQL database and loads financial data.
- Creates optimized schema
- Builds performance indexes
- Loads CSV data efficiently
- Validates data integrity

#### `/project:sql/generate-analysis [analysis_type]`
Generates optimized PostgreSQL queries for financial analysis.
- Uses CTEs and window functions
- Includes business logic comments
- Suggests performance indexes
- Handles NULL values appropriately

### Reporting Commands

#### `/project:report/create-summary [topic]`
Creates executive summaries with Mermaid diagrams.
- Generates professional markdown reports
- Includes appropriate visualizations
- Formats for executive audience
- Focuses on insights over raw data

### Development Commands

#### `/project:dev/quick-refactor [file_path]`
Refactors code following SOLID principles.
- Applies DRY to eliminate duplication
- Simplifies complex logic (KISS)
- Improves naming and structure
- Preserves functionality

#### `/project:dev/generate-docs [target]`
Generates comprehensive documentation.
- README, API, Architecture, or Contributing docs
- Includes Mermaid diagrams where appropriate
- Provides actionable examples
- Follows best practices

### Git Commands

#### `/project:git/smart-commit`
Creates intelligent git commits with conventional format.
- Reviews changes before committing
- Suggests appropriate commit messages
- Follows conventional commit format
- Excludes generated/temporary files

## Usage Examples

```bash
# Validate the dataset before analysis
/project:analysis/validate-dataset ./data/pnl_data.csv

# Set up database with the CSV
/project:sql/db-setup ./data/pnl_data.csv

# Find £4M in improvement opportunities
/project:analysis/find-opportunities 4

# Generate a trend analysis query
/project:sql/generate-analysis trend analysis for GP by month

# Create executive summary of findings
/project:report/create-summary key findings and recommendations

# Run the complete analysis
/project:analysis/run-pipeline
```

## Design Principles

### SOLID
- **Single Responsibility**: Each command has one clear purpose
- **Open/Closed**: Commands are extensible without modification
- **Interface Segregation**: Commands use only necessary tools

### KISS (Keep It Simple)
- Commands focus on specific tasks
- Clear argument patterns
- Predictable outputs

### DRY (Don't Repeat Yourself)
- Reusable commands for common workflows
- Shared patterns across similar operations
- Centralized configuration

### YAGNI (You Aren't Gonna Need It)
- Only essential commands included
- No over-engineering
- Focus on actual workflow needs

### TRIZ (Theory of Inventive Problem Solving)
- Commands that eliminate problems at source
- Automated workflows that reduce manual effort
- Ideal solutions with minimal complexity

## Best Practices

1. **Use specific commands** rather than general instructions
2. **Chain commands** for complex workflows
3. **Review output** before proceeding to next steps
4. **Customize commands** for your specific needs
5. **Version control** commands with your project

## Customization

To modify or add commands:
1. Edit existing `.md` files in subdirectories
2. Add new `.md` files following the naming convention
3. Include frontmatter for metadata
4. Use `$ARGUMENTS` placeholder for user input
5. Specify allowed tools when restricting capabilities

## Integration with Agents

These commands work alongside the custom agents:
- Commands provide quick, specific actions
- Agents handle complex, multi-step analysis
- Commands can trigger agent-like behavior
- Both follow consistent patterns

## Maintenance

Commands are version-controlled and can be:
- Shared with team members
- Updated as requirements evolve
- Extended with new functionality
- Backed up with the project

For questions or improvements, refer to the main analysis plan documentation.