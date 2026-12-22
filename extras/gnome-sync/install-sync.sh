#!/usr/bin/env bash
set -euo pipefail

MODE="match"
DARK_THEME=""
LIGHT_THEME=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode|-m) MODE="$2"; shift 2 ;;
    --dark) DARK_THEME="$2"; shift 2 ;;
    --light) LIGHT_THEME="$2"; shift 2 ;;
    --uninstall)
      systemctl --user disable --now meow-cursor-sync.service 2>/dev/null || true
      rm -f "$HOME/.config/systemd/user/meow-cursor-sync.service" "$HOME/.local/bin/meow-cursor-sync"
      systemctl --user daemon-reload
      echo "Uninstalled meow-cursor-sync."
      exit 0
      ;;
    *) echo "Usage: install-sync.sh [--mode match|invert] [--dark <theme>] [--light <theme>] [--uninstall]" >&2; exit 1 ;;
  esac
done

if [[ "$MODE" == "invert" ]]; then
  DARK_THEME="${DARK_THEME:-Meow-Latte-Gray}"
  LIGHT_THEME="${LIGHT_THEME:-Meow-Mocha-Mauve}"
else
  DARK_THEME="${DARK_THEME:-Meow-Mocha-Mauve}"
  LIGHT_THEME="${LIGHT_THEME:-Meow-Latte-Gray}"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$HOME/.local/bin" "$HOME/.config/systemd/user"
install -m 755 "$SCRIPT_DIR/meow-cursor-sync" "$HOME/.local/bin/meow-cursor-sync"

cat > "$HOME/.config/systemd/user/meow-cursor-sync.service" <<EOF
[Unit]
Description=Sync meow-cursors with GNOME Dark Style
PartOf=graphical-session.target
After=graphical-session.target

[Service]
Type=simple
Environment=MEOW_DARK_THEME=${DARK_THEME}
Environment=MEOW_LIGHT_THEME=${LIGHT_THEME}
ExecStart=%h/.local/bin/meow-cursor-sync
Restart=on-failure
RestartSec=3

[Install]
WantedBy=graphical-session.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now meow-cursor-sync.service
echo "Enabled meow-cursor-sync (mode=${MODE}: dark=${DARK_THEME}, light=${LIGHT_THEME})"
