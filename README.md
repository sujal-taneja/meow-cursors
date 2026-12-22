<h2 align="center">
  <img src="previews/logo.png" width="96" alt="meow-cursors logo"/><br/>
  meow-cursors
</h2>

<p align="center">
  rounded arrow &amp; cat paw cursors in catppuccin flavors &amp; accents - for linux, windows, and css.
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

made these mostly for my own setup - started as two inline svg cursors on [sujaltaneja.com](https://sujaltaneja.com), then turned into a 22-cursor pack (all 4 catppuccin flavors &times; 15 accents, `24`/`32`/`48`/`64px`). sharing in case anyone else wants them too.

## install

### linux

```bash
curl -fsSL https://raw.githubusercontent.com/sujal-taneja/meow-cursors/main/scripts/install.sh \
  | bash -s -- --flavor mocha --accent mauve --apply
```

flavors: `mocha`, `macchiato`, `frappe`, `latte`. accents: `rosewater`, `flamingo`, `pink`, `mauve`, `red`, `maroon`, `peach`, `yellow`, `green`, `teal`, `sky`, `sapphire`, `blue`, `lavender`, `gray`. on gnome, pass `--size 32` if you want a slightly bigger cursor.

### windows

1. download any `Meow-<Flavor>-<Accent>-windows.zip` from [releases](https://github.com/sujal-taneja/meow-cursors/releases/latest) and extract it.
2. right-click `install.inf` &rarr; **Install**.
3. select the `Meow-*` scheme in **Mouse Settings &rarr; Additional mouse settings &rarr; Pointers**.

### web / css

grab [`src/svgs/default.svg`](src/svgs/default.svg) and [`src/svgs/pointer.svg`](src/svgs/pointer.svg), swap `{{base}}` / `{{accent}}` for your colors, and drop them into css:

```css
:root {
  cursor: url("/cursors/default.svg") 4 3, default;
}

a,
button,
[role="button"] {
  cursor: url("/cursors/pointer.svg") 9 4, pointer;
}
```

## gnome dark / light sync

optional `systemd --user` watcher (`gsettings monitor`) that flips cursors when you toggle gnome's dark style:

```bash
./extras/gnome-sync/install-sync.sh --mode invert   # dark cursor on light mode, light on dark
# or --mode match | --uninstall
```

## build from source

needs `python3`, `imagemagick`, and `xcursorgen` (plus `pip install win2xcur` for `--windows`). edit any svg in [`src/svgs/`](src/svgs/) or palette in [`src/palettes.json`](src/palettes.json), then:

```bash
python3 scripts/build.py --flavor mocha --accent mauve --install
```

## license

[mit](LICENSE) &middot; unofficial community cursor pack, not affiliated with [catppuccin](https://catppuccin.com).

&nbsp;

<p align="center">
  <img src="https://raw.githubusercontent.com/catppuccin/catppuccin/main/assets/footers/gray0_ctp_on_line.svg?sanitize=true" alt="catppuccin footer"/>
</p>
