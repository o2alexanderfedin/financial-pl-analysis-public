---
description: Manage git flow releases with automated versioning and changelog
argument-hint: [action: start|finish] [version]
allowed-tools: Bash(git flow:*), Bash(git status:*), Read, Write, TodoWrite
---

Intelligently manage release branches with git flow, semantic versioning, and automated changelog generation.

## Release Planning with TodoWrite

```natural-language
Create release plan:
1. Determine version number (semantic)
2. Start release branch
3. Update version files
4. Generate/update CHANGELOG
5. Run final tests
6. Finish release with tagging
7. Push to remotes
```

## Version Determination

### Automatic Version Detection from Git Tags
```bash
# Source version utilities
source .claude/commands/git/version-utils.md

# Get current version from latest git tag
CURRENT_VERSION=$(git describe --tags --abbrev=0 2>/dev/null | sed 's/^v//' || echo "0.0.0")

# Analyze commits to determine next version
analyze_commits_for_version() {
    local last_tag="v${CURRENT_VERSION}"
    
    # Check for breaking changes
    if git log "${last_tag}..HEAD" --grep="BREAKING CHANGE\|!:" --oneline | grep -q .; then
        echo "major"
    # Check for new features
    elif git log "${last_tag}..HEAD" --grep="^feat\|^feature" --oneline | grep -q .; then
        echo "minor"
    # Default to patch for fixes and other changes
    else
        echo "patch"
    fi
}

# Calculate next version
bump_version() {
    local current=$1
    local bump_type=$2
    
    IFS='.' read -r major minor patch <<< "$current"
    
    case "$bump_type" in
        major)
            echo "$((major + 1)).0.0"
            ;;
        minor)
            echo "${major}.$((minor + 1)).0"
            ;;
        patch)
            echo "${major}.${minor}.$((patch + 1))"
            ;;
    esac
}

# Determine next version
BUMP_TYPE=$(analyze_commits_for_version)
NEXT_VERSION=$(bump_version "$CURRENT_VERSION" "$BUMP_TYPE")
```

### Version Bump Rules
- **Major** (1.0.0 → 2.0.0): Breaking API changes (BREAKING CHANGE or ! in commit)
- **Minor** (1.0.0 → 1.1.0): New features (feat: commits)
- **Patch** (1.0.0 → 1.0.1): Bug fixes and other changes

## Release Actions

### START: Begin Release
```bash
# Ensure on develop branch
git checkout develop
git pull origin develop

# Start release
git flow release start <version>

# Update version in files
Update package.json, setup.py, version.txt, etc.

# Generate CHANGELOG entries
Generate from commits since last tag

# Create release notes draft
Write to progress/releases/release-<version>.md
```

### FINISH: Complete Release
```bash
# Run all tests
npm test || yarn test || pytest || go test ./...

# Verify CHANGELOG is updated
Check CHANGELOG.md has new version section

# Finish release (merges to master and develop, creates tag)
git flow release finish <version>

# Push everything
git push origin master
git push origin develop
git push origin --tags
```

## Automated CHANGELOG Generation

### Format
```markdown
# Changelog

## [<version>] - <date>

### Added
- New features (from feat: commits)

### Changed
- Updates to existing functionality

### Fixed
- Bug fixes (from fix: commits)

### Security
- Security patches

### Breaking Changes
- List any breaking changes

### Contributors
- List contributors for this release
```

### Generation Process
1. Parse commits since last tag
2. Categorize by conventional commit type
3. Format into changelog sections
4. Include contributor list
5. Add to CHANGELOG.md

## Version File Updates

### Detect and Update
Automatically find and update version in:
- `package.json` (Node.js)
- `setup.py` / `pyproject.toml` (Python)
- `Cargo.toml` (Rust)
- `go.mod` (Go)
- `pom.xml` (Java/Maven)
- `build.gradle` (Java/Gradle)
- `version.txt` (Generic)
- `.env` files with VERSION variable

### Update Pattern
```javascript
// package.json
"version": "<new-version>"

// setup.py
version="<new-version>"

// Generic
VERSION=<new-version>
```

## Release Validation

### Pre-Release Checklist
Before starting release:
- [ ] All features merged to develop
- [ ] CI/CD passing on develop
- [ ] No critical issues open
- [ ] Dependencies up to date

### Pre-Finish Checklist
Before finishing release:
- [ ] Version numbers updated
- [ ] CHANGELOG updated
- [ ] Tests passing
- [ ] Documentation current
- [ ] Release notes written

## Progress Tracking

Create release documentation:
```markdown
# Release <version>

## Started: <date>
## Type: [Major|Minor|Patch]

## Features Included:
- List of features from develop

## Bugs Fixed:
- List of fixes

## Breaking Changes:
- Any breaking changes

## Testing Status:
- [ ] Unit tests
- [ ] Integration tests
- [ ] Manual testing
- [ ] Performance testing

## Checklist:
- [ ] Version bumped
- [ ] CHANGELOG updated
- [ ] Docs updated
- [ ] Release notes drafted

## Completed: <date>
```

## Smart Release Workflow

### Interactive Mode
1. Analyze commits to suggest version
2. Show what will be included in release
3. Generate CHANGELOG preview
4. List files that need version updates
5. Get confirmation before proceeding

### Automated Actions
- Version number validation
- CHANGELOG generation from commits
- Version file updates
- Test execution
- Tag creation with annotation
- Branch cleanup

## GitHub Release Integration

After git flow release finish:
```bash
# Create GitHub release
gh release create v<version> \
  --title "Release v<version>" \
  --notes-file progress/releases/release-<version>.md
```

## Example Usage

```bash
# Start release with auto-version
/project:git/flow-release start

# Start specific version
/project:git/flow-release start 2.1.0

# Finish current release
/project:git/flow-release finish
```

## Best Practices

1. **Always update CHANGELOG** - Don't skip documentation
2. **Run full test suite** - Ensure quality
3. **Use semantic versioning** - Be consistent
4. **Tag with annotations** - Include release notes
5. **Update all version files** - Keep in sync
6. **Create GitHub releases** - For visibility

## Error Handling

- Detect uncommitted changes
- Prevent release with failing tests
- Validate version format
- Check for merge conflicts
- Ensure clean working directory

Remember: Releases are critical milestones. Always validate thoroughly before finishing a release branch.