---
description: Refactor code following SOLID principles
argument-hint: [file_path or pattern]
---

Refactor the code in: $ARGUMENTS

Apply these principles:
1. **Single Responsibility**: Each function/class should do one thing
2. **DRY**: Eliminate code duplication
3. **KISS**: Simplify complex logic
4. **Extract Method**: Break down long functions
5. **Meaningful Names**: Improve variable and function names

Refactoring checklist:
- Extract magic numbers to constants
- Replace conditionals with polymorphism where appropriate
- Introduce parameter objects for functions with many parameters
- Remove dead code
- Add type hints (TypeScript/Python)
- Improve error handling

Preserve all functionality while improving code quality.
Run any existing tests to ensure no regression.