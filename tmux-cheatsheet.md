# Tmux Cheatsheet (Custom Config)

## Prefix Key
Your prefix is **`Ctrl+e`** (not the default `Ctrl+b`)

---

## Sessions
| Command | Description |
|---------|-------------|
| `tmux new -s name` | New session with name |
| `tmux ls` | List sessions |
| `tmux attach -t name` | Attach to session |
| `tmux kill-session -t name` | Kill session |
| `prefix d` | Detach from session |

---

## Windows
| Binding | Description |
|---------|-------------|
| `prefix c` | New window (in current path) |
| `prefix q` | Kill pane |
| `prefix Q` | Kill window |
| `prefix ,` | Rename window |
| `prefix Right` | Next window |
| `prefix Left` | Previous window |
| `prefix 1-9` | Go to window # |

---

## Panes (Custom Bindings)
| Binding | Description |
|---------|-------------|
| `prefix \` | Split horizontally (current path) |
| `prefix -` | Split vertically (current path) |
| `prefix h` | Move left (vim-style) |
| `prefix j` | Move down (vim-style) |
| `prefix k` | Move up (vim-style) |
| `prefix l` | Move right (vim-style) |
| `prefix b` | Break pane to new window |
| `prefix m` | Join next window as pane |
| `prefix M` | Choose window to join as pane |
| `prefix C-a` | Toggle last pane |

---

## Pane Resizing
| Binding | Description |
|---------|-------------|
| `Shift+Left/Right` | Resize by 2 cells |
| `Shift+Up/Down` | Resize by 1 cell |
| `Ctrl+Left/Right` | Resize by 10 cells |
| `Ctrl+Up/Down` | Resize by 5 cells |

---

## Copy Mode (Vi-style)
| Binding | Description |
|---------|-------------|
| `Alt+Up` | Enter copy mode |
| `Alt+Up/Down` | Scroll up/down (in copy mode) |
| `Alt+PageUp/Down` | Half-page up/down |
| `PageUp/Down` | Full page up/down |
| `prefix p` | Paste buffer |
| `prefix C-p` | Choose buffer to paste |
| `v` | Start selection (in copy mode) |
| `y` | Copy selection |

Mouse wheel scrolls 2 lines per tick.

---

## Utility
| Binding | Description |
|---------|-------------|
| `prefix r` | Reload config |
| `prefix C-l` | Clear screen |
| `prefix :` | Command prompt |
| `prefix ?` | List all keybindings |

---

## Plugins (TPM)
- **tmux-resurrect**: Save/restore sessions
  - `prefix Ctrl+s` - Save
  - `prefix Ctrl+r` - Restore
- **dracula/tmux**: Theme

Plugin manager: `prefix I` to install plugins

---

## Config Notes
- Mouse: **enabled**
- Base index: **1** (windows/panes start at 1)
- History limit: **100,000 lines**
- Theme: **Everforest Dark**
- Status shows monkey emojis, changes color on prefix press

---

When in doubt, check the source: `~/.tmux.conf`
