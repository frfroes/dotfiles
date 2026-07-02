## Your Neovim Cheatsheet

**Leader key: `SPACE`**

> When in doubt, check the full config at `~/.config/nvim/init.vim`

---

### Maintenance & Health

| Command | Description |
|---------|-------------|
| `:checkhealth` | Run health checks for neovim and plugins |
| `:PlugUpdate` | Update all plugins |
| `:PlugInstall` | Install new plugins |
| `:PlugClean` | Remove unused plugins |
| `:PlugUpgrade` | Upgrade vim-plug itself |
| `:TSUpdate` | Update treesitter parsers |
| `:CocUpdate` | Update CoC extensions |

---

### File & Config

| Mapping | Description |
|---------|-------------|
| `<leader>vr` | Open init.vim in vertical split |
| `<leader>so` | Reload vim config |
| `<leader>w` | Fast save |
| `:W` | Sudo save (permission denied fix) |
| `<leader>y` | Copy current file path to clipboard |
| `<leader>yl` | Copy file path with line number |

---

### Navigation (Telescope)

| Mapping | Description |
|---------|-------------|
| `<leader>ff` | Find files |
| `<leader>fg` | Live grep (search in files) |
| `<leader>fb` | List open buffers |
| `<leader>fh` | Help tags |
| `<leader>fp` | Switch projects |
| `<leader>bh` | Open Startify (home screen) |

---

### File Explorer (NERDTree)

| Mapping | Description |
|---------|-------------|
| `<leader>f` | Toggle NERDTree |
| `<leader>n` | Open NERDTree and find current file |
| `<leader>c` | Same as above |

---

### Window Management

| Mapping | Description |
|---------|-------------|
| `Ctrl+h/j/k/l` | Move between splits |
| `<leader>l` | Create vertical split |
| `<leader>j` | Create horizontal split |
| `<leader>-` | Zoom current pane |
| `<leader>=` | Re-balance panes |
| `<leader>t` | Open terminal in split |

---

### Tabs & Buffers

| Mapping | Description |
|---------|-------------|
| `<leader>tn` | New tab |
| `<leader>tc` | Close tab |
| `<leader>to` | Close all other tabs |
| `<leader>tm` | Move current tab |
| `<leader>t<leader>` | Go to next tab |
| `<leader>te` | Open new tab with current buffer's path |
| `<leader>bd` | Close buffer |
| `<leader>ba` | Close all buffers |
| `<leader>cd` | Switch CWD to directory of open buffer |

---

### Search & Replace

| Mapping | Description |
|---------|-------------|
| `\` | Start Ag search |
| `Ctrl+F` | Search word under cursor with Ag |
| `*` | Highlight word under cursor (stays in place) |
| `<leader>r` | Find & replace from last search |
| `<leader>dh` | Clear search highlights |

---

### Code Navigation (CoC)

| Mapping | Description |
|---------|-------------|
| `gd` | Go to definition |
| `gr` | Find references |
| `<leader>co` | Show outline |

---

### Testing (vim-test)

| Mapping | Description |
|---------|-------------|
| `<leader>tt` | Run tests in current file |
| `<leader>ts` | Run nearest test |
| `<leader>ta` | Run full test suite |
| `<leader>tl` | Re-run last test |
| `<leader>tv` | Visit last test file |

---

### Tmux Integration (Vimux)

| Mapping | Description |
|---------|-------------|
| `<leader>vs` | Send selection/paragraph to tmux |
| `<leader>vp` | Prompt for tmux command |
| `<leader>vo` | Open tmux runner pane |
| `<leader>vq` | Close tmux runner |
| `<leader>vz` | Zoom tmux runner |

---

### Git (Signify & Fugitive)

| Command | Description |
|---------|-------------|
| `:Scd` | Show hunk diff |
| `:Sfd` | Show full file diff |
| `:Git` or `:G` | Git commands via fugitive |

---

### GitHub Integration (open-browser-github)

| Command | Description |
|---------|-------------|
| `:OpenGithubFile` | Open current file on GitHub |
| `:'<,'>OpenGithubFile` | Open with selected lines highlighted (visual mode) |
| `:OpenGithubFile!` | Copy GitHub URL to clipboard instead of opening |
| `:OpenGithubProject` | Open the repository page |
| `:OpenGithubPullReq` | Open PR page for current branch |

---

### Editing & Movement

| Mapping | Description |
|---------|-------------|
| `0` | Go to first non-blank char (remapped) |
| `J` (visual) | Move selection down |
| `K` (visual) | Move selection up |
| `<leader>o` | Toggle paste mode |
| `<leader>m` | Remove Windows ^M characters |
| `<leader>ss` | Toggle spell check |
| `<leader>sn` | Next misspelled word |
| `<leader>sp` | Previous misspelled word |
| `<leader>sa` | Add word to dictionary |
| `<leader>s?` | Suggest corrections |

---

### Markdown Preview (glow)

| Mapping | Description |
|---------|-------------|
| `<leader>mp` | Preview current markdown file with glow in floating window |

> Inside the preview: scroll with `j`/`k`, close with `q` or `Esc`

---

### Quick Notes

| Mapping | Description |
|---------|-------------|
| `<leader>q` | Open scratch buffer |
| `<leader>x` | Open markdown scratch buffer |

---

### Copilot

| Mapping | Description |
|---------|-------------|
| `Ctrl+]` | Next Copilot suggestion |

---

### Terminal Mode

| Mapping | Description |
|---------|-------------|
| `<Esc>` | Exit terminal mode (return to normal mode) |

---

### Commenting (tComment)

| Mapping | Description |
|---------|-------------|
| `gcc` | Toggle comment on current line |
| `gc` + motion | Toggle comment on motion (e.g., `gcap` for paragraph) |

---

### Surround (vim-surround)

| Mapping | Description |
|---------|-------------|
| `cs"'` | Change surrounding `"` to `'` |
| `ds"` | Delete surrounding `"` |
| `ysiw"` | Surround word with `"` |
| `yss"` | Surround entire line with `"` |

---

### Elixir Navigation (vim-projectionist)

| Mapping | Description |
|---------|-------------|
| `:A` | Go to alternate file (test <-> implementation) |
| `:AV` | Alternate file in vertical split |
| `:AS` | Alternate file in horizontal split |

---

### Key Settings to Remember

- **Auto-save** is enabled
- **ALE** auto-formats Elixir (mix format) and JS (eslint) on save
- **Tabs** = 2 spaces
- **Relative line numbers** are on
- **Theme**: Everforest (dark)
- **Arrow keys** are disabled (use hjkl!)
- **Clipboard** syncs with system
- **Mouse** is fully enabled
- **Live substitute preview**: Changes show in real-time when using `:%s/`
