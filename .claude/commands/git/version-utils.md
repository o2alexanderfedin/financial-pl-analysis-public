---
description: Utility functions for semantic versioning with git tags
allowed-tools: Bash(git tag:*), Bash(git describe:*)
---

Shared version management utilities for git flow commands.

## Get Current Version

### From Git Tags
```bash
# Get the latest version tag
get_latest_version() {
    # Try to get the most recent tag
    local latest_tag=$(git describe --tags --abbrev=0 2>/dev/null)
    
    if [ -z "$latest_tag" ]; then
        # No tags exist, start with 0.0.0
        echo "0.0.0"
    else
        # Remove 'v' prefix if present
        echo "${latest_tag#v}"
    fi
}

# Get version from specific branch
get_branch_version() {
    local branch=${1:-master}
    git describe --tags --abbrev=0 "$branch" 2>/dev/null || echo "0.0.0"
}
```

## Parse Version Components

### Extract Major, Minor, Patch
```bash
parse_version() {
    local version=$1
    # Remove 'v' prefix if present
    version=${version#v}
    
    # Split into components
    IFS='.' read -r major minor patch <<< "$version"
    
    # Ensure all components are numbers
    major=${major:-0}
    minor=${minor:-0}
    patch=${patch:-0}
    
    echo "$major $minor $patch"
}
```

## Version Bumping

### Intelligent Version Increment
```bash
bump_version() {
    local current_version=$1
    local bump_type=$2  # major, minor, patch, auto
    
    # Parse current version
    read -r major minor patch <<< $(parse_version "$current_version")
    
    case "$bump_type" in
        major)
            major=$((major + 1))
            minor=0
            patch=0
            ;;
        minor)
            minor=$((minor + 1))
            patch=0
            ;;
        patch)
            patch=$((patch + 1))
            ;;
        auto)
            # Analyze commits to determine bump type
            local bump=$(analyze_commits_for_bump)
            bump_version "$current_version" "$bump"
            return
            ;;
    esac
    
    echo "${major}.${minor}.${patch}"
}
```

## Commit Analysis for Auto-Versioning

### Determine Version Bump from Commits
```bash
analyze_commits_for_bump() {
    local last_tag=$(get_latest_version)
    local bump_type="patch"  # Default to patch
    
    # Check for breaking changes
    if git log "v${last_tag}..HEAD" --grep="BREAKING CHANGE" --grep="!:" | grep -q .; then
        bump_type="major"
    # Check for new features
    elif git log "v${last_tag}..HEAD" --grep="^feat" --grep="^feature" | grep -q .; then
        bump_type="minor"
    # Everything else is patch
    fi
    
    echo "$bump_type"
}

# Get next version based on commits
get_next_version() {
    local current=$(get_latest_version)
    local bump_type=$(analyze_commits_for_bump)
    bump_version "$current" "$bump_type"
}
```

## Version Validation

### Validate Semantic Version Format
```bash
validate_version() {
    local version=$1
    # Remove 'v' prefix if present
    version=${version#v}
    
    # Check format: X.Y.Z where X, Y, Z are numbers
    if [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        echo "valid"
    else
        echo "invalid"
    fi
}

# Compare versions
compare_versions() {
    local v1=$1
    local v2=$2
    
    read -r major1 minor1 patch1 <<< $(parse_version "$v1")
    read -r major2 minor2 patch2 <<< $(parse_version "$v2")
    
    if [ "$major1" -gt "$major2" ]; then
        echo "greater"
    elif [ "$major1" -lt "$major2" ]; then
        echo "less"
    elif [ "$minor1" -gt "$minor2" ]; then
        echo "greater"
    elif [ "$minor1" -lt "$minor2" ]; then
        echo "less"
    elif [ "$patch1" -gt "$patch2" ]; then
        echo "greater"
    elif [ "$patch1" -lt "$patch2" ]; then
        echo "less"
    else
        echo "equal"
    fi
}
```

## Pre-release and Build Metadata

### Handle Pre-release Versions
```bash
# Format: X.Y.Z-alpha.1, X.Y.Z-beta.2, X.Y.Z-rc.1
handle_prerelease() {
    local base_version=$1
    local prerelease_type=$2  # alpha, beta, rc
    local prerelease_num=${3:-1}
    
    echo "${base_version}-${prerelease_type}.${prerelease_num}"
}

# Format: X.Y.Z+build.123
add_build_metadata() {
    local version=$1
    local build_info=$2
    
    echo "${version}+${build_info}"
}
```

## Version File Updates

### Update Common Version Files
```bash
update_version_files() {
    local new_version=$1
    
    # package.json (Node.js)
    if [ -f package.json ]; then
        sed -i.bak "s/\"version\": \".*\"/\"version\": \"$new_version\"/" package.json
        rm package.json.bak
    fi
    
    # package-lock.json (Node.js)
    if [ -f package-lock.json ]; then
        sed -i.bak "s/\"version\": \".*\"/\"version\": \"$new_version\"/" package-lock.json
        rm package-lock.json.bak
    fi
    
    # setup.py (Python)
    if [ -f setup.py ]; then
        sed -i.bak "s/version=['\"].*['\"]/version='$new_version'/" setup.py
        rm setup.py.bak
    fi
    
    # pyproject.toml (Python)
    if [ -f pyproject.toml ]; then
        sed -i.bak "s/version = \".*\"/version = \"$new_version\"/" pyproject.toml
        rm pyproject.toml.bak
    fi
    
    # Cargo.toml (Rust)
    if [ -f Cargo.toml ]; then
        sed -i.bak "s/version = \".*\"/version = \"$new_version\"/" Cargo.toml
        rm Cargo.toml.bak
    fi
    
    # VERSION file
    if [ -f VERSION ]; then
        echo "$new_version" > VERSION
    fi
    
    # .env file
    if [ -f .env ] && grep -q "VERSION=" .env; then
        sed -i.bak "s/VERSION=.*/VERSION=$new_version/" .env
        rm .env.bak
    fi
}
```

## Git Tag Management

### Create Version Tag
```bash
create_version_tag() {
    local version=$1
    local message=${2:-"Release version $version"}
    
    # Add 'v' prefix for tag
    local tag_name="v${version}"
    
    # Create annotated tag
    git tag -a "$tag_name" -m "$message"
    
    echo "Created tag: $tag_name"
}

# List all version tags
list_version_tags() {
    git tag -l "v*" --sort=-version:refname
}

# Delete version tag
delete_version_tag() {
    local version=$1
    local tag_name="v${version#v}"
    
    git tag -d "$tag_name"
    echo "Deleted local tag: $tag_name"
}
```

## Usage in Other Commands

These utilities can be sourced by other git flow commands:

```bash
# In flow-release.md:
CURRENT_VERSION=$(get_latest_version)
NEXT_VERSION=$(get_next_version)
update_version_files "$NEXT_VERSION"
create_version_tag "$NEXT_VERSION"

# In flow-hotfix.md:
CURRENT_VERSION=$(get_latest_version)
HOTFIX_VERSION=$(bump_version "$CURRENT_VERSION" "patch")
update_version_files "$HOTFIX_VERSION"

# In flow-feature.md:
# Can check version for feature branches
DEVELOP_VERSION=$(get_branch_version "develop")
```

## Interactive Version Selection

### Prompt for Version
```bash
prompt_for_version() {
    local current=$(get_latest_version)
    local suggested=$(get_next_version)
    
    echo "Current version: v$current"
    echo "Suggested version: v$suggested"
    echo ""
    echo "Select version bump:"
    echo "1) Patch ($(bump_version $current patch))"
    echo "2) Minor ($(bump_version $current minor))"
    echo "3) Major ($(bump_version $current major))"
    echo "4) Custom"
    echo "5) Use suggested ($suggested)"
    
    read -p "Choice [5]: " choice
    choice=${choice:-5}
    
    case $choice in
        1) echo $(bump_version $current patch) ;;
        2) echo $(bump_version $current minor) ;;
        3) echo $(bump_version $current major) ;;
        4) read -p "Enter version: " custom_version
           validate_version "$custom_version"
           echo "$custom_version" ;;
        *) echo "$suggested" ;;
    esac
}
```

Remember: Always use these utilities to ensure consistent version management across all git flow commands.