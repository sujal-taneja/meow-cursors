<h2 align="center">
  <img src="previews/logo.png" width="96" alt="meow-cursors logo"/><br/>
  meow-cursors
</h2>

<p align="center">
  minimal rounded arrow &amp; cat paw cursor theme in all 4 <a href="https://catppuccin.com">catppuccin</a> flavors &times; 15 accents — for linux &amp; windows.
</p>

<p align="center">
  <a href="https://github.com/sujal-taneja/meow-cursors/releases/latest"><img src="https://img.shields.io/github/v/release/sujal-taneja/meow-cursors?colorA=363a4f&colorB=cba6f7&style=for-the-badge" alt="latest release"/></a>
  <a href="#linux"><img src="https://img.shields.io/badge/linux-xcursor-a6e3a1?colorA=363a4f&style=for-the-badge" alt="linux xcursor"/></a>
  <a href="#windows"><img src="https://img.shields.io/badge/windows-.cur%20%2F%20.ani-89b4fa?colorA=363a4f&style=for-the-badge" alt="windows cursors"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-mit-f5a97f?colorA=363a4f&style=for-the-badge" alt="mit license"/></a>
</p>

<br/>

<p align="center">
  <img src="previews/hero.png" alt="meow-cursors mocha mauve and latte gray preview"/>
</p>

## origin

these started as two inline svg cursors (a rounded arrow and a tilted cat paw) I drew while building my portfolio at [sujaltaneja.com](https://sujaltaneja.com). I liked how they felt enough to expand them into a full 22-cursor desktop pack for linux and windows.

## what's inside

- **22 cohesive cursors** — rounded `default` arrow, tilted `pointer` paw, open `grab` paw, curled `grabbing` paw, `text`, `crosshair`, `move`, `ew`/`ns`/`nwse`/`nesw` resize, `col`/`row` split resize, `zoom-in`, `zoom-out`, `not-allowed`, `help`, `copy`, `alias`, `context-menu`, plus 8-frame animated `progress` and `wait` spinners.
- **60 prebuilt variants** — all 4 catppuccin flavors (`mocha`, `macchiato`, `frappe`, `latte`) &times; 15 accents (`rosewater`, `flamingo`, `pink`, `mauve`, `red`, `maroon`, `peach`, `yellow`, `green`, `teal`, `sky`, `sapphire`, `blue`, `lavender`, `gray`).
- **multi-size crisp rendering** — `24`, `32`, `48`, and `64px` native bitmaps in every xcursor, with full x11/wayland symlink coverage.
- **web &amp; css ready** — drop the raw svgs straight into any website or portfolio via [`cursor: url(...)`](#web--css).
- **optional gnome auto-sync** — flips cursor themes automatically when toggling gnome's dark style (`match` or high-contrast `invert` mode).

## install

### linux

one-line install from the latest github release (installs to `~/.local/share/icons` and symlinks to `~/.icons` so gnome shell, kde, x11, and wayland all pick it up):

```bash
curl -fsSL https://raw.githubusercontent.com/sujal-taneja/meow-cursors/main/scripts/install.sh \
  | bash -s -- --flavor mocha --accent mauve --apply
```

pick any flavor &amp; accent:

| flavor | default accent | example |
| :--- | :--- | :--- |
| `mocha` | `mauve` | `--flavor mocha --accent mauve` |
| `macchiato` | `lavender` | `--flavor macchiato --accent lavender` |
| `frappe` | `lavender` | `--flavor frappe --accent lavender` |
| `latte` | `gray` | `--flavor latte --accent gray` |

> **note:** every xcursor bundles native `24`, `32`, `48`, and `64px` bitmaps, so your desktop's existing cursor size is respected by default. on gnome you can pass `--size 32` to `install.sh` (or run `gsettings set org.gnome.desktop.interface cursor-size 32`). some already-open electron/xwayland apps pick up the new cursor after a restart.

### windows

1. download any `Meow-<Flavor>-<Accent>-windows.zip` from **[releases](https://github.com/sujal-taneja/meow-cursors/releases/latest)** and extract it.
2. right-click **`install.inf`** &rarr; **Install** (on windows 11: *Show more options &rarr; Install*).
3. open **Mouse Settings &rarr; Additional mouse settings &rarr; Pointers**, select the **`Meow-*`** scheme, and click **Apply**.

### web / css

want just the arrow &amp; paw on your own website? grab [`src/svgs/default.svg`](src/svgs/default.svg) and [`src/svgs/pointer.svg`](src/svgs/pointer.svg), replace `{{base}}` and `{{accent}}` with your theme colors, and drop them into css:

```css
:root {
  cursor: url("/cursors/default.svg") 4 3, default;
}

a, button, [role="button"] {
  cursor: url("/cursors/pointer.svg") 9 4, pointer;
}
```

## gnome dark / light auto-sync (optional)

want your cursor to flip automatically when you toggle **Dark Style** in gnome quick settings?

```bash
# clone the repo, then install both themes you want to pair:
./extras/gnome-sync/install-sync.sh --mode invert   # light desktop -> Mocha Mauve, dark desktop -> Latte Gray
# or:
./extras/gnome-sync/install-sync.sh --mode match    # light desktop -> Latte Gray, dark desktop -> Mocha Mauve
```

runs as a tiny `systemd --user` service using `gsettings monitor` (event-driven d-bus, ~1.5 MB ram, 0% idle cpu). remove anytime with `./extras/gnome-sync/install-sync.sh --uninstall`.

## build from source

requires `python3`, `imagemagick` (`convert`/`magick`), and `xcursorgen` (`x11-apps` on debian/ubuntu). for `--windows`, also `pip install win2xcur`.

```bash
# build & install a single variant locally
python3 scripts/build.py --flavor mocha --accent mauve --install

# build all 60 variants (linux + windows archives)
python3 scripts/build.py --all --windows --archive-dir dist/releases
```

## customizing

every cursor lives as a clean svg template in [`src/svgs/`](src/svgs/) using `{{base}}`, `{{accent}}`, `{{surface1}}`, and `{{red}}` tokens. edit any svg, tweak hotspots/symlinks in [`src/manifest.json`](src/manifest.json), or add your own palette in [`src/palettes.json`](src/palettes.json), then run `scripts/build.py`.

## license

[mit](LICENSE) &middot; unofficial community cursor theme, not affiliated with or endorsed by [catppuccin](https://catppuccin.com).

&nbsp;

<p align="center">
  <img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/footers/gray0_ctp_on_line.svg?sanitize=true" alt="catppuccin footer"/>
</p>
