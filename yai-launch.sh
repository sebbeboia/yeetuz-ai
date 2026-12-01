#!/usr/bin/env bash
# Opens yai in a terminal window with the model picker, for the desktop icon.
YAI="$(cd "$(dirname "$0")" && pwd)/yai"
INNER="'$YAI' -p; echo; printf '\033[38;5;240m[yai exited - press enter to close]\033[0m'; read -r _"

if command -v gnome-terminal >/dev/null 2>&1; then
  exec gnome-terminal --title="yai" -- bash -lc "$INNER"
elif command -v qterminal >/dev/null 2>&1; then
  exec qterminal -e bash -lc "$INNER"
elif command -v x-terminal-emulator >/dev/null 2>&1; then
  exec x-terminal-emulator -e bash -lc "$INNER"
else
  exec xterm -e bash -lc "$INNER"
fi
