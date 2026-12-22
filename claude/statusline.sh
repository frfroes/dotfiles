#!/bin/bash
# Claude Code statusline: model | dir | git branch | context | usage limits | usage credits
# The credits segment prints nothing on failure, so it is spliced in unconditionally.

input=$(cat)

model=$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("model",{}).get("display_name",""))' 2>/dev/null)
dir=$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("workspace",{}).get("current_dir",""))' 2>/dev/null)

branch=""
if [ -n "$dir" ]; then
  branch=$(git -C "$dir" rev-parse --abbrev-ref HEAD 2>/dev/null)
fi

context=$(printf '%s' "$input" | python3 ~/.claude/my-usage/context-segment.py 2>/dev/null)
credits=$(python3 ~/.claude/my-usage/usage-credits-segment.py 2>/dev/null)
limits=$(python3 ~/.claude/my-usage/usage-limits-segment.py 2>/dev/null)

parts=()
[ -n "$model" ]  && parts+=("$model")
[ -n "$dir" ]    && parts+=("$(basename "$dir")")
[ -n "$branch" ] && parts+=("⎇ $branch")
[ -n "$context" ] && parts+=("$context")
[ -n "$limits" ] && parts+=("$limits")
[ -n "$credits" ] && parts+=("$credits")

printf '%s' "$(IFS='|'; echo "${parts[*]}")" | sed 's/|/ | /g'
