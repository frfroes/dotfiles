---
invocation: user-only
---

# Commit Skill

When creating git commits, follow this conventional format:

```
TYPE | Brief description of the change (Mandatory)

### Why was this done? (Optional - only use when necessary)
Rationale or reasoning for the change

### What was done? (Semi-mandatory - omit only when the change is obvious and the title is self-explanatory)
Bullet points describing each change made


Fixes <SENTRY_SHORT_ID> (if applicable)
```

## Required Types

- `BHW-XXXX` - When the branch name starts with BHW-<CODE> (where CODE is a numerical ticket code)
- `PATCH` - small changes or minor improvements
- `FIX` - bug fixes and patches
- `DOC` - documentation changes
- `STYLE` - formatting, missing semicolons, etc
- `REFAC` - code changes that neither fix bugs nor add features
- `TEST` - adding or updating tests
- `CHORE` - maintenance, dependencies, build processes

## Examples

- `BHW-1234 | add OAuth2 integration`
- `FIX | resolve timeout in user fetch`
- `DOC | update installation instructions`
- `CHORE | upgrade react to v18`

## Rules

- When the branch name starts with BHW-<CODE>, use that as commit TYPE
- Keep first line under 72 characters
- Use imperative mood ("add" not "added")
- No period at end of subject line
- Include body for non-obvious changes
- When available, add references to Sentry errors, Jira tickets, Slack threads, or other relevant context

## Workflow

1. Check `git status` for untracked files
2. Check `git diff` for staged and unstaged changes
3. Check `git log` for recent commit style reference
4. Check branch name for BHW-XXXX pattern
5. Stage relevant files (prefer specific files over `git add -A`)
6. Draft commit message following the format above
7. Create the commit (do not ask for confirmation)
