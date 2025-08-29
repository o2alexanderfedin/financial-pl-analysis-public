---
description: Complete git flow workflow - init, commit, push, release
argument-hint: [action: init|commit|release|publish] [options]
allowed-tools: Bash(git:*), Bash(gh:*), TodoWrite
---

Single command for git flow.

## Steps to be executed one-by-one:

### 1. init - Initialize repository with git flow - if needed
```bash
git init
git flow init -d
```

### 2. commit - Commit and push changes - if needed
```bash
git add -A
git commit -m "[message]"
git push origin $(git branch --show-current)
```

### 3. release - Create version and release - if the release is outdated
```bash
# Get current version
git describe --tags --abbrev=0

# Determine next version from commits
# BREAKING CHANGE → major, feat: → minor, otherwise → patch

# Tag and release
git tag -a v[version] -m "Release v[version]"
git push --tags
gh release create v[version] --generate-notes --latest
```