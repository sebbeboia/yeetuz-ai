#!/usr/bin/env bash
# Install a desktop launcher for yai that points at this checkout.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HOME/.local/share/applications"
sed "s|@INSTALL_DIR@|$D|g" "$D/yai.desktop.in" > "$HOME/.local/share/applications/yai.desktop"
echo "installed -> $HOME/.local/share/applications/yai.desktop"
