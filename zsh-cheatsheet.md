# Zsh Cheatsheet (Custom Config)

## Setup
- **Framework**: Oh My Zsh
- **Theme**: Powerlevel10k (disabled in automation/agent terminals)
- **Plugin**: git
- **Config source**: `~/Projects/dotfiles/.zshrc` (sourced from `~/.zshrc`)

> When in doubt, check the source: `~/Projects/dotfiles/.zshrc`

---

## Tools & Version Managers

| Tool | Description |
|------|-------------|
| `asdf` | Runtime version manager (Elixir, Erlang, etc.) via `~/.asdf/shims` |
| `nvm` | Node.js version manager |
| `fzf` | Fuzzy finder (sourced from `~/.fzf.zsh`) |
| `jump` | Directory bookmarking (`j <bookmark>`) |

---

## Jump (Autojump)

| Command | Description |
|---------|-------------|
| `j <name>` | Jump to a bookmarked directory |
| `jump pin <name>` | Pin current directory with a name |
| `jump pins` | List all pinned directories |
| `jump unpin <name>` | Remove a pin |

---

## Git Aliases

| Alias | Expands To | Description |
|-------|-----------|-------------|
| `gpush` | `git push -u origin HEAD` | Push current branch upstream |
| `fpush` | `git push origin HEAD --force-with-lease` | Force push (safe) |
| `gpull` | `git pull origin HEAD` | Pull current branch |
| `gc` | `git checkout` | Switch branches |
| `gcn` | `git checkout -b` | Create and switch to new branch |

## Git Worktree (`gtree`)

| Command | Description |
|---------|-------------|
| `gtree add <branch>` | Create worktree at `../repo-branch` (creates branch if needed) |
| `gtree rm <branch>` | Remove worktree `../repo-branch` |
| `gtree ls` | List all worktrees |
| `gtree <any>` | Fallback to `git worktree <any>` |

---

Plus all [oh-my-zsh git aliases](https://github.com/ohmyzsh/ohmyzsh/tree/master/plugins/git) (e.g., `gst`, `ga`, `gcmsg`, `glog`, etc.)

---

## AWS Aliases

| Alias | Description |
|-------|-------------|
| `aws-shell` | Start 8h authenticated shell session (`aws-vault exec`) |
| `aws-login` | Open AWS console in browser (`aws-vault login`) |
| `aws-profiles` | List available AWS profiles from `~/.aws/config` |

---

## Kubernetes

| Alias | Description |
|-------|-------------|
| `k8s` | Short for `kubectl` |

---

## Claude

| Alias | Description |
|-------|-------------|
| `yolo` | Run `claude --dangerously-skip-permissions` |

---

## Grep Shortcuts

| Variable | Usage |
|----------|-------|
| `G` | Pipe to grep: `command $G pattern` |
| `RG` | Pipe to ripgrep: `command $RG pattern` |

---

## Powerlevel10k

| Command | Description |
|---------|-------------|
| `p10k configure` | Re-run the prompt configuration wizard |

Config file: `~/.p10k.zsh`

---

## Key Settings

- **Prompt theme**: Powerlevel10k (Everforest Dark style)
- **Agent terminals**: Minimal prompt (`user@host:path%`) to avoid detection issues
- **PATH includes**: `~/.asdf/shims`, Elixir escripts, Homebrew libpq
