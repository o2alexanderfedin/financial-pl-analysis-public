# Financial P&L Analysis Framework

A comprehensive financial analysis framework for P&L optimization using parallel processing, Claude Code agents, and automated workflows.

## 🎯 Purpose

This framework provides tools and automation for analyzing financial Profit & Loss data to identify improvement opportunities. Originally developed for analyzing Revolut's GP L90D (Gross Profit Last 90 Days) metrics, it's designed to be adaptable for various financial analysis scenarios.

## ✨ Key Features

- **Parallel Analysis Architecture**: Map/reduce pattern for 5-10x faster processing
- **Claude Code Integration**: Custom agents and slash commands for automated workflows
- **Git Flow Automation**: Intelligent version management and release workflows
- **PostgreSQL Optimization**: Efficient handling of large financial datasets
- **Automated Reporting**: Markdown reports with Mermaid diagrams

## 🏗️ Architecture

### Parallel Execution Framework
- Independent task execution with context isolation
- Progress tracking in `progress/` directory
- Automatic consolidation of parallel results
- Failure isolation and checkpoint recovery

### Custom Claude Agents
- `financial-validator`: Data integrity validation
- `initiative-analyzer`: Business initiative impact assessment
- `root-cause-analyzer`: P&L variance deep-dive analysis
- `sql-optimizer`: Query performance optimization
- `markdown-reporter`: Executive report generation

### Slash Commands
- `/analysis/*`: Financial analysis workflows
- `/sql/*`: Database operations
- `/report/*`: Report generation
- `/git/*`: Version control with git flow

## 🚀 Quick Start

### Prerequisites
- Claude Code CLI
- PostgreSQL (Docker recommended)
- Git with git-flow extension
- Python 3.8+ or Node.js 14+

### Installation

```bash
# Clone repository
git clone https://github.com/[username]/financial-pl-analysis.git
cd financial-pl-analysis

# Initialize git flow
git flow init -d

# Install dependencies (if any)
pip install -r requirements.txt  # Python
npm install                      # Node.js
```

### Basic Usage

```bash
# Validate financial dataset
/project:analysis/validate-dataset ./data/dataset.csv

# Run complete analysis pipeline
/project:analysis/run-pipeline

# Find improvement opportunities
/project:analysis/find-opportunities 4  # Find £4M in improvements

# Generate executive report
/project:report/create-summary findings
```

## 📊 Analysis Workflow

1. **Data Setup**: Load and validate financial data
2. **Parallel Analysis**: Execute multiple analysis streams concurrently
3. **Initiative Mapping**: Link business initiatives to P&L impacts
4. **Root Cause Analysis**: Identify fundamental drivers of variance
5. **Opportunity Identification**: Find and quantify improvements
6. **Report Generation**: Create executive-ready presentations

## 📁 Project Structure

```
├── .claude/
│   ├── agents/              # Custom Claude agents
│   └── commands/            # Slash commands
│       ├── analysis/        # Analysis workflows
│       ├── sql/            # Database operations
│       ├── report/         # Reporting tools
│       └── git/            # Version control
├── progress/               # Analysis progress tracking
├── analysis_plan.md        # Detailed analysis methodology
├── parallel_execution_architecture.md  # Technical architecture
└── data/                   # Financial datasets
```

## 🔧 Configuration

### PostgreSQL Setup
```bash
# Using Docker
docker run -d \
  --name postgres-finance \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  postgres:14

# Initialize database
/project:sql/db-setup ./data/dataset.csv
```

### Git Flow Configuration
```bash
# Already configured with defaults
# Master branch: production releases
# Develop branch: integration
# Feature prefix: feature/
# Release prefix: release/
# Hotfix prefix: hotfix/
```

## 📈 Performance

- **Validation**: 6 parallel checks vs sequential
- **Initiative Analysis**: 17 initiatives in 3 parallel groups
- **Full Pipeline**: ~1 hour vs 5-6 hours sequential
- **Context Management**: Isolated subtasks prevent memory overflow

## 🤝 Contributing

We use git flow for development:

```bash
# Start new feature
git flow feature start my-feature

# Make changes and commit
git add .
git commit -m "feat: add new analysis capability"

# Finish feature
git flow feature finish my-feature
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 📝 Documentation

- [Analysis Plan](analysis_plan_simplified.md) - Simplified analysis methodology
- [Parallel Architecture](parallel_execution_architecture.md) - Technical details
- [Agent Recommendations](claude_agents_recommendations.md) - Custom agent guide
- [Commands README](.claude/commands/README.md) - Slash command documentation

## 🛠️ Technologies

- **Languages**: Python, SQL, Bash
- **Database**: PostgreSQL
- **Tools**: Claude Code, Git Flow
- **Visualization**: Mermaid, Matplotlib
- **Documentation**: Markdown

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Developed for Revolut GP L90D analysis challenge
- Built with Claude Code's agent and command framework
- Inspired by map/reduce and parallel processing patterns

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

*Built with Claude Code - Intelligent Financial Analysis at Scale*