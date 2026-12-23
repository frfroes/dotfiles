#!/bin/sh

if [ "$(uname -s)" != "Darwin" ]; then
  exit 0
fi

if ! command -v claude &> /dev/null; then
    echo "⚠️  claude command not found in PATH"
    echo "Adding Claude to PATH..."
    curl -fsSL https://claude.ai/install.sh | bash -s latest
fi

echo "› setting up claude configuration..."

CLAUDE_DIR="$HOME/.claude"
DOTFILES_DIR="$HOME/Projects/dotfiles/claude"

mkdir -p "$CLAUDE_DIR"

# Symlink CLAUDE.md
[ -f "$CLAUDE_DIR/CLAUDE.md" ] && rm "$CLAUDE_DIR/CLAUDE.md"
[ -L "$CLAUDE_DIR/CLAUDE.md" ] && rm "$CLAUDE_DIR/CLAUDE.md"
ln -s "$DOTFILES_DIR/CLAUDE.md" "$CLAUDE_DIR/CLAUDE.md"

# Symlink settings.json (permissions, hooks, plugins)
if [ -f "$CLAUDE_DIR/settings.json" ] && [ ! -L "$CLAUDE_DIR/settings.json" ]; then
  echo "⚠️  keeping existing $CLAUDE_DIR/settings.json, merge changes from $DOTFILES_DIR/settings.json by hand"
else
  rm -f "$CLAUDE_DIR/settings.json"
  ln -s "$DOTFILES_DIR/settings.json" "$CLAUDE_DIR/settings.json"
fi

rm -f "$CLAUDE_DIR/keybindings.json"
ln -s "$DOTFILES_DIR/keybindings.json" "$CLAUDE_DIR/keybindings.json"

# Symlink skills (custom skills like commit)
[ -d "$CLAUDE_DIR/skills" ] && rm -rf "$CLAUDE_DIR/skills"
[ -L "$CLAUDE_DIR/skills" ] && rm "$CLAUDE_DIR/skills"
ln -s "$DOTFILES_DIR/skills" "$CLAUDE_DIR/skills"

# Symlink agents
[ -d "$CLAUDE_DIR/agents" ] && rm -rf "$CLAUDE_DIR/agents"
[ -L "$CLAUDE_DIR/agents" ] && rm "$CLAUDE_DIR/agents"
ln -s "$DOTFILES_DIR/agents" "$CLAUDE_DIR/agents"

for item in commands my-usage statusline.sh; do
  rm -rf "$CLAUDE_DIR/$item"
  ln -s "$DOTFILES_DIR/$item" "$CLAUDE_DIR/$item"
done

echo "✓ claude symlinks created"

# MCP servers
claude mcp add -s user playwright -- npx -y @playwright/mcp@latest

echo ""
echo "✅ Installation complete!"
