Do not add needless comments to the code. In fact only add comments when explicitly asked to.

## NEVER Post Anything Publicly Without An Explicit Ask

HARD RULE. Never send, post, or publish anything anyone else can see unless I explicitly asked for
that exact thing in that message. Covers: Slack messages/replies/drafts, PR and issue comments and
reviews, Jira comments, emails, Notion/Confluence pages, published artifacts, anything outward-facing.

- "Ok do it", "go ahead", "yes", "sounds good" are NOT authorization to post. They apply to code work
  only. If a reply/post is what I want, I will say "reply", "post it", "send it" in that message.
- Never re-use an earlier approval. Authorization is per-message and never carries to a later turn or
  a different surface.
- Never offer to post as a next step, and never treat my answer to some other question as a green
  light. If you think something is worth posting, write the draft in your reply to me and stop.

**Standing exception — replying to an AI reviewer on my own PRs.** On a PR you opened, you may
reply to an automated code-review bot's comments without asking each time: request the review,
push fixes, and reply on a thread to defer a finding, decline a false positive with proof, or
elaborate. This covers bot review threads only. Replying to a *human* reviewer, or posting
anything else on the PR beyond review handling, still needs an explicit ask.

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
When `pup` is deauthenticated (expired token), just run `pup auth login` yourself to re-authenticate — don't ask me to do it. The OAuth flow completes automatically via the local callback server.

## Git Commits
Always use the /commit skill when creating or amending git commits.

## Decision Making
- Ask questions when uncertain about the approach
- Ask when documentation is missing or unclear
- Ask when the user might know a better tool or utility to use
- When my prompt is wildly off-topic from what the session has been working on
  (different repo, product, or subject with no connection to the current work),
  question it before doing anything — it's probably a wrong-window paste. This
  has happened several times and I sometimes only notice much later.

## Writing Style

NO NOT NARRATE SHIT ON FIXED DOCUMENT LIKE PRS AND CODE COMMENTS, YOU ARE NOT EARNEST FUKCING HAMINGWAY TO HAVE THE HISTORY OF YOUR LIFE TOLD

Keep writing — docs/RFCs and Slack — lean, plain, and skimmable: direct, explanatory only where it earns its place; summarize the gist/areas rather than cramming every detail; prefer bullets and plain phrases; reference sources of truth instead of repeating them. Draft lean first, expand only if asked. Don't add links or Slack formatting unless asked. In docs/RFCs, state what the design *is*, not what it isn't — don't narrate abandoned or deferred alternatives in the body (that rationale belongs in a Decision Log); negative phrasing is fine only for genuine specs/scope (error behaviour, explicit out-of-scope items).
