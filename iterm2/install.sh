#!/bin/sh
set -e

if [ "$(uname -s)" != "Darwin" ]; then
  exit 0
fi

PROFILES_DIR="$HOME/Library/Application Support/iTerm2/DynamicProfiles"

mkdir -p "$PROFILES_DIR"
cp "$(cd "$(dirname "$0")" && pwd)/profile.json" "$PROFILES_DIR/dotfiles.json"

echo "✓ iTerm2 profile 'Dotfiles' installed"
