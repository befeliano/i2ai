#!/bin/bash
# Member A (M79), macOS: reopens member A's named Claude Code sessions in tmux (socket "a-agents"),
# each resumed with its own context. Usage: bash supplementary/orchestration/resume_a_agents.sh
# The lead session is resumed by hand in the first terminal: claude -r chief-a (or the lead's session name).
cd "$(git rev-parse --show-toplevel 2>/dev/null || echo ~/projects/i2ai)" || exit 1
T="tmux -L a-agents"
$T has-session -t a-agents 2>/dev/null && { echo "a-agents already runs: tmux -L a-agents attach"; exit 0; }
$T new-session -d -s a-agents -x 240 -y 60 -c "$PWD" "claude -r a-parser"
$T select-pane -T a-parser
$T split-window -h -t a-agents -c "$PWD" "claude -r a-solver"; $T select-pane -T a-solver
$T split-window -v -t a-agents -c "$PWD" "claude -r a-cli"; $T select-pane -T a-cli
$T new-window -t a-agents -n web -c "$PWD" "claude -r web-server"; $T select-pane -T web-server
$T split-window -h -t a-agents:web -c "$PWD" "claude -r web-ui"; $T select-pane -T web-ui
$T new-window -t a-agents -n review -c "$PWD" "claude -r reviewer"; $T select-pane -T reviewer
$T set -t a-agents pane-border-status top
$T set -t a-agents pane-border-format ' #{pane_title} '
$T set -t a-agents mouse on
echo "opened: tmux -L a-agents attach   (Ctrl+B 0 / 1 / 2 switches windows)"
