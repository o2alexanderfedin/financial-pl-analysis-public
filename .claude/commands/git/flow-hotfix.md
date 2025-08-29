---
description: Manage critical hotfixes using git flow for production issues
argument-hint: [action: start|finish] [version]
allowed-tools: Bash(git flow:*), Bash(git status:*), Bash(git log:*), TodoWrite, Write
---

Handle production hotfixes efficiently using git flow workflow with automated versioning and testing.

## Hotfix Planning with TodoWrite

```natural-language
Create hotfix plan:
1. Identify critical issue
2. Determine hotfix version
3. Start hotfix from master/main
4. Implement fix
5. Test thoroughly
6. Finish hotfix (merge to master AND develop)
7. Deploy to production
```

## Hotfix Urgency Assessment

### Severity Levels
Determine if issue qualifies for hotfix:

**CRITICAL (Immediate Hotfix)**:
- Production down
- Data corruption
- Security vulnerability
- Major functionality broken

**HIGH (Hotfix within 24h)**:
- Performance degradation
- Important feature broken
- Affects many users

**MEDIUM (Can wait for next release)**:
- Minor bugs
- UI issues
- Non-critical features

## Version Management

### Auto-Version Detection from Git Tags
```bash
# Get current production version from latest tag on master
get_production_version() {
    git describe --tags --abbrev=0 master 2>/dev/null | sed 's/^v//' || echo "0.0.0"
}

# Increment patch version for hotfix
calculate_hotfix_version() {
    local current=$(get_production_version)
    IFS='.' read -r major minor patch <<< "$current"
    
    # Hotfixes always increment patch version
    echo "${major}.${minor}.$((patch + 1))"
}

# Set hotfix version
CURRENT_VERSION=$(get_production_version)
HOTFIX_VERSION=$(calculate_hotfix_version)

echo "Current production: v${CURRENT_VERSION}"
echo "Hotfix version: v${HOTFIX_VERSION}"
```

## Hotfix Actions

### START: Begin Hotfix
```bash
# Ensure we're starting from master/main
git checkout master
git pull origin master

# Start hotfix
git flow hotfix start <version>

# Create hotfix tracking
mkdir -p progress/hotfixes/
cat > progress/hotfixes/hotfix-<version>.md << EOF
# Hotfix <version>
## Issue: <description>
## Severity: [CRITICAL|HIGH]
## Started: $(date)
## Root Cause: 
## Fix Approach:
EOF
```

### FINISH: Complete Hotfix
```bash
# Verify fix is complete
git status
git diff master

# Run targeted tests
Run specific tests for affected area

# Update tracking
echo "## Completed: $(date)" >> progress/hotfixes/hotfix-<version>.md
echo "## Testing: Passed" >> progress/hotfixes/hotfix-<version>.md

# Finish hotfix (merges to master AND develop)
git flow hotfix finish <version>

# Push immediately
git push origin master --tags
git push origin develop
```

## Fix Implementation Workflow

### 1. Reproduce Issue
```bash
# Document reproduction steps
echo "## Reproduction Steps:" >> progress/hotfixes/hotfix-<version>.md
# Add steps to reproduce the issue
```

### 2. Implement Fix
```bash
# Make minimal changes needed
# Focus on fixing the specific issue
# Avoid refactoring or improvements

# Commit with clear message
git commit -m "fix: <description of critical issue>

Fixes production issue where <detailed explanation>

Issue: #<issue-number>
Severity: CRITICAL
Impact: <user impact description>"
```

### 3. Test Fix
```bash
# Run focused tests
npm test -- --grep "<test-pattern>"
pytest -k "<test-pattern>"

# Manual verification
Document manual testing steps
```

### 4. Update Version Files
Same as release workflow:
- package.json
- setup.py
- version files
- etc.

## Hotfix Documentation

### Required Documentation
```markdown
# Hotfix Report

## Version: <version>
## Date: <date>

## Issue Description
[Clear description of the production issue]

## Impact
- Users affected: <number/percentage>
- Features impacted: <list>
- Data integrity: <assessment>

## Root Cause Analysis
[Technical explanation of why it happened]

## Fix Applied
[Description of the fix]

## Testing Performed
- [ ] Unit tests for fix
- [ ] Integration tests
- [ ] Manual verification
- [ ] Regression testing

## Rollback Plan
[If fix fails, how to rollback]

## Prevention Measures
[How to prevent similar issues]

## Deployment Notes
[Special deployment considerations]
```

## Quick Hotfix Mode

For CRITICAL issues, streamlined workflow:
```bash
# One command to start, fix, and finish
/project:git/flow-hotfix critical

# Automatically:
# 1. Starts hotfix with next patch version
# 2. Opens editor for fix
# 3. Runs tests
# 4. Finishes hotfix
# 5. Pushes to remotes
# 6. Creates deployment tag
```

## Testing Strategy

### Minimal Test Suite
For hotfixes, run only:
1. Tests directly related to fix
2. Critical path tests
3. Smoke tests
4. Quick regression suite

### Test Command Detection
```bash
# Detect and run appropriate tests
if [ -f package.json ]; then
    npm test -- --bail
elif [ -f setup.py ]; then
    pytest -x tests/critical/
elif [ -f go.mod ]; then
    go test -short ./...
fi
```

## Deployment Integration

### After Hotfix Completion
```bash
# Tag for deployment
git tag -a "deploy-<version>" -m "Hotfix deployment <version>"

# Trigger deployment (if CI/CD configured)
gh workflow run deploy.yml --ref v<version>

# Or manual deployment instructions
echo "Ready for deployment: v<version>"
echo "Run: ./deploy.sh production v<version>"
```

## Rollback Preparation

### Before Deployment
```bash
# Create rollback point
git tag "pre-hotfix-<version>" master~1

# Document rollback procedure
cat > progress/hotfixes/rollback-<version>.md << EOF
# Rollback Procedure for v<version>

If hotfix causes issues:
1. git checkout pre-hotfix-<version>
2. git tag -a "rollback-<version>"
3. Deploy rollback tag
4. Investigate hotfix issues
EOF
```

## Communication

### Status Updates
Generate status updates for team:
```markdown
🚨 HOTFIX IN PROGRESS: v<version>

Issue: <description>
Status: [In Progress|Testing|Deploying|Complete]
ETA: <time estimate>
Impact: <affected systems>

Updates will be posted to #incidents channel
```

## Best Practices

1. **Minimal changes only** - Fix the issue, nothing more
2. **Test thoroughly but quickly** - Focus on affected areas
3. **Document everything** - For post-mortem analysis
4. **Communicate status** - Keep team informed
5. **Prepare rollback** - Always have escape plan
6. **Follow up** - Schedule proper fix for next release

## Example Usage

```bash
# Start hotfix for critical issue
/project:git/flow-hotfix start

# Start with specific version
/project:git/flow-hotfix start 1.2.1

# Finish current hotfix
/project:git/flow-hotfix finish

# Emergency mode
/project:git/flow-hotfix critical
```

## Post-Hotfix Actions

After successful deployment:
1. Conduct post-mortem
2. Update documentation
3. Add regression tests
4. Plan permanent fix if needed
5. Update monitoring/alerts

Remember: Hotfixes are for CRITICAL production issues only. They bypass normal QA processes, so extra care is required.