---
description: Create smart git commit using git flow workflow
allowed-tools: Bash(git add:*), Bash(git status:*), Bash(git diff:*), Bash(git commit:*), Bash(git flow:*), Bash(git branch:*)
---

Review changes and manage git flow workflow with smart commits.

## Git Flow Workflow Management

### Step 1: Check Current Branch and Flow Status
```bash
git branch --show-current
git flow config list 2>/dev/null || git flow init -d
```

### Step 2: Determine Appropriate Flow Action

Based on current branch and changes:

**If on develop/master/main:**
- Suggest starting a new feature/hotfix/release
- `git flow feature start <feature-name>`
- `git flow hotfix start <version>`
- `git flow release start <version>`

**If on feature branch:**
- Review changes for feature completion
- Stage relevant files
- Commit with conventional format
- Option to finish feature: `git flow feature finish <feature-name>`

**If on hotfix branch:**
- Validate fix is complete
- Commit with fix details
- Option to finish hotfix: `git flow hotfix finish <version>`

**If on release branch:**
- Check for release readiness
- Commit version bumps/changelog
- Option to finish release: `git flow release finish <version>`

### Step 3: Smart Commit Creation

1. **Analyze changes:**
   - `git status` - see current state
   - `git diff` - review unstaged changes
   - `git diff --staged` - review staged changes

2. **Intelligently stage files:**
   - Exclude generated files, logs, temp files
   - Group related changes
   - Verify no secrets or credentials

3. **Generate commit message:**
   
   **For features:**
   ```
   feat(<scope>): <description>
   
   - What: Brief description of what changed
   - Why: Business reason for the change
   - Impact: Expected impact on system
   ```
   
   **For fixes:**
   ```
   fix(<scope>): <description>
   
   Fixes #<issue-number>
   
   Root cause: <explanation>
   Solution: <approach taken>
   ```
   
   **For releases:**
   ```
   chore(release): prepare release <version>
   
   - Updated version numbers
   - Updated CHANGELOG.md
   - Final testing completed
   ```

### Step 4: Git Flow Actions

**Feature Workflow:**
```bash
# Start feature
git flow feature start <feature-name>

# Work on feature (multiple commits)
git add <files>
git commit -m "feat: implement XYZ"

# Finish feature (merges to develop)
git flow feature finish <feature-name>
```

**Hotfix Workflow:**
```bash
# Start hotfix from master/main
git flow hotfix start <version>

# Fix the issue
git add <files>
git commit -m "fix: critical bug in production"

# Finish hotfix (merges to master AND develop)
git flow hotfix finish <version>
```

**Release Workflow:**
```bash
# Start release from develop
git flow release start <version>

# Prepare release
git add <files>
git commit -m "chore(release): bump version to <version>"

# Finish release (merges to master AND develop, creates tag)
git flow release finish <version>
```

### Step 5: Conventional Commit Types

- **feat**: New feature (on feature branch)
- **fix**: Bug fix (on hotfix or feature branch)
- **docs**: Documentation only
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **perf**: Performance improvements
- **test**: Test additions/changes
- **chore**: Maintenance, releases, configs
- **ci**: CI/CD changes
- **build**: Build system changes

### Step 6: Interactive Confirmation

Before executing:
1. Show proposed git flow action
2. Display files to be staged
3. Show generated commit message
4. Ask for confirmation or modifications
5. Execute git flow commands

### Best Practices

1. **Feature branches** from develop
2. **Hotfix branches** from master/main
3. **Release branches** from develop
4. **Always use descriptive branch names**
5. **Keep commits atomic and focused**
6. **Update CHANGELOG.md for releases**
7. **Tag releases with semantic versioning**

### Example Workflows

**Starting new feature:**
```
Current branch: develop
Suggested: git flow feature start user-authentication
Then: Commit changes with feat: messages
Finally: git flow feature finish user-authentication
```

**Emergency hotfix:**
```
Current branch: master
Suggested: git flow hotfix start 1.2.1
Then: Fix issue and commit with fix: message
Finally: git flow hotfix finish 1.2.1
```

**Preparing release:**
```
Current branch: develop
Suggested: git flow release start 2.0.0
Then: Update versions, CHANGELOG
Finally: git flow release finish 2.0.0
```

If git flow is not initialized, offer to initialize with default settings:
```bash
git flow init -d
```

Always provide clear feedback about what git flow commands will do and their impact on branches.