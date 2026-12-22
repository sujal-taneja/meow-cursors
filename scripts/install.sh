#!/usr/bin/env bash
set -euo pipefail

REPO="sujal-taneja/meow-cursors"
FLAVOR="mocha"
ACCENT=""
APPLY=false
SIZE=""

usage() {
  cat <<EOF
Usage: install.sh [--flavor mocha|macchiato|frappe|latte] [--accent <name>] [--apply] [--size <px>]

Downloads a prebuilt meow-cursors release into ~/.local/share/icons and symlinks
it into ~/.icons (required by GNOME Shell / libXcursor).
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --flavor|-f) FLAVOR="$2"; shift 2 ;;
    --accent|-a) ACCENT="$2"; shift 2 ;;
    --apply) APPLY=true; shift ;;
    --size|-s) SIZE="$2"; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ -z "$ACCENT" ]]; then
  case "$FLAVOR" in
    mocha) ACCENT="mauve" ;;
    macchiato|frappe) ACCENT="lavender" ;;
    latte) ACCENT="gray" ;;
    *) echo "Unknown flavor: $FLAVOR" >&2; exit 1 ;;
  esac
fi

cap() {
  local s="$1"
  printf '%s%s' "$(printf '%s' "${s:0:1}" | tr '[:lower:]' '[:upper:]')" "${s:1}"
}

THEME="Meow-$(cap "$FLAVOR")-$(cap "$ACCENT")"
URL="https://github.com/${REPO}/releases/latest/download/${THEME}-linux.tar.gz"

DEST_LOCAL="$HOME/.local/share/icons"
DEST_ICONS="$HOME/.icons"
mkdir -p "$DEST_LOCAL" "$DEST_ICONS"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "Downloading ${THEME}..."
curl -fsSL "$URL" -o "$TMP/theme.tar.gz"
tar -xzf "$TMP/theme.tar.gz" -C "$DEST_LOCAL"
ln -sfn "$DEST_LOCAL/$THEME" "$DEST_ICONS/$THEME"

echo "Installed ${THEME} -> ${DEST_LOCAL}/${THEME}"

if $APPLY && command -v gsettings >/dev/null 2>&1; then
  gsettings set org.gnome.desktop.interface cursor-theme "$THEME"
  echo "Applied GNOME cursor-theme: ${THEME}"
  if [[ -n "$SIZE" ]]; then
    gsettings set org.gnome.desktop.interface cursor-size "$SIZE"
    echo "Applied GNOME cursor-size: ${SIZE}"
  fi
fi
