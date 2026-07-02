Do not add needless comments to the code. In fact only add comments when explicitly asked to.

## Claude Config
All global Claude config is symlinked from `~/Projects/dotfiles/claude/` (CLAUDE.md, settings.json, skills/, agents/). Edit either path — they're the same files.

## Reference Files
- Neovim: ~/Projects/dotfiles/neovim-cheatsheet.md
- Tmux: ~/Projects/dotfiles/tmux-cheatsheet.md
- Zsh: ~/Projects/dotfiles/zsh-cheatsheet.md
- Houston: ~/Projects/dotfiles/houston-cheatsheet.md
- Pup (Datadog): ~/Projects/dotfiles/pup-cheatsheet.md

## Context Usage
Always use Context7 MCP when I need library/API documentation, code generation, setup or configuration steps without me having to explicitly ask.

## GitHub
Always use the gh CLI for GitHub operations (issues, PRs, repos, etc.) instead of any MCP tools.
When commenting on PRs or issues, always sign off with "Bip Bop 🤖" at the end.

## Jira
Always use the `acli jira` CLI for Jira operations instead of any MCP tools.

## Datadog
Always use the `pup` CLI for Datadog operations (logs, traces, monitors, metrics, etc.) instead of any MCP tools or the Datadog web UI.
When `pup` is deauthenticated, simply run `pup login` again to re-authenticate.

## Git Commits
Always use the /commit skill when creating or amending git commits.

## Decision Making
- Ask questions when uncertain about the approach
- Ask when documentation is missing or unclear
- Ask when the user might know a better tool or utility to use

## Writing Style
Keep writing — docs/RFCs and Slack — lean, plain, and skimmable: direct, explanatory only where it earns its place; summarize the gist/areas rather than cramming every detail; prefer bullets and plain phrases; reference sources of truth instead of repeating them. Draft lean first, expand only if asked. Don't add links or Slack formatting unless asked. In docs/RFCs, state what the design *is*, not what it isn't — don't narrate abandoned or deferred alternatives in the body (that rationale belongs in a Decision Log); negative phrasing is fine only for genuine specs/scope (error behaviour, explicit out-of-scope items).
