#!/usr/bin/env python3
"""
meow-cursors builder.
Compiles SVG cursor templates into multi-size Linux XCursor themes
and (optionally) Windows .cur/.ani + install.inf packs.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SVGS_DIR = SRC / "svgs"

PALETTES = json.loads((SRC / "palettes.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))


def find_convert_cmd() -> list[str]:
    if shutil.which("magick"):
        return ["magick"]
    if shutil.which("convert"):
        return ["convert"]
    raise SystemExit("ImageMagick ('magick' or 'convert') is required.")


def render_svg_to_png(convert_cmd: list[str], svg_path: Path, png_path: Path, size: int) -> None:
    subprocess.run(
        [
            *convert_cmd,
            "-background",
            "none",
            "-density",
            "384",
            str(svg_path),
            "-resize",
            f"{size}x{size}",
            f"PNG32:{png_path}",
        ],
        check=True,
    )


def render_template(template: str, tokens: dict[str, str]) -> str:
    out = template
    for key, val in tokens.items():
        out = out.replace("{{" + key + "}}", val)
    return out


def write_windows_inf(win_dir: Path, theme_name: str, role_files: dict[str, str]) -> None:
    # Standard Windows cursor scheme roles
    pointer = role_files.get("pointer", "default.cur")
    help_c = role_files.get("help", "help.cur")
    work = role_files.get("work", "progress.ani")
    busy = role_files.get("busy", "wait.ani")
    cross = role_files.get("cross", "crosshair.cur")
    text = role_files.get("text", "text.cur")
    hand = role_files.get("link", "pointer.cur")
    unavail = role_files.get("unavailiable", "not-allowed.cur")
    vert = role_files.get("vert", "ns-resize.cur")
    horz = role_files.get("horz", "ew-resize.cur")
    dgn1 = role_files.get("dgn1", "nwse-resize.cur")
    dgn2 = role_files.get("dgn2", "nesw-resize.cur")
    move = role_files.get("move", "move.cur")

    inf = f"""[Version]
signature="$CHICAGO$"

[DefaultInstall]
CopyFiles = Scheme.Cur
AddReg    = Scheme.Reg

[DestinationDirs]
Scheme.Cur = 10,"%CUR_DIR%"

[Scheme.Reg]
HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"%10%\\%CUR_DIR%\\%pointer%,%10%\\%CUR_DIR%\\%help%,%10%\\%CUR_DIR%\\%work%,%10%\\%CUR_DIR%\\%busy%,%10%\\%CUR_DIR%\\%cross%,%10%\\%CUR_DIR%\\%text%,%10%\\%CUR_DIR%\\%pointer%,%10%\\%CUR_DIR%\\%unavailiable%,%10%\\%CUR_DIR%\\%vert%,%10%\\%CUR_DIR%\\%horz%,%10%\\%CUR_DIR%\\%dgn1%,%10%\\%CUR_DIR%\\%dgn2%,%10%\\%CUR_DIR%\\%move%,%10%\\%CUR_DIR%\\%pointer%,%10%\\%CUR_DIR%\\%link%"

[Scheme.Cur]
"{pointer}"
"{help_c}"
"{work}"
"{busy}"
"{cross}"
"{text}"
"{unavail}"
"{vert}"
"{horz}"
"{dgn1}"
"{dgn2}"
"{move}"
"{hand}"

[Strings]
CUR_DIR      = "Cursors\\{theme_name}"
SCHEME_NAME  = "{theme_name}"
pointer      = "{pointer}"
help         = "{help_c}"
work         = "{work}"
busy         = "{busy}"
cross        = "{cross}"
text         = "{text}"
unavailiable = "{unavail}"
vert         = "{vert}"
horz         = "{horz}"
dgn1         = "{dgn1}"
dgn2         = "{dgn2}"
move         = "{move}"
link         = "{hand}"
"""
    (win_dir / "install.inf").write_text(inf.replace("\n", "\r\n"), encoding="utf-8")


def build_variant(
    flavor: str,
    accent: str,
    out_root: Path,
    *,
    build_windows: bool = False,
    make_preview: Path | None = None,
    archive_dir: Path | None = None,
) -> Path:
    if not shutil.which("xcursorgen"):
        raise SystemExit("'xcursorgen' is required (e.g. apt install x11-apps).")

    convert_cmd = find_convert_cmd()
    flavor_data = PALETTES["flavors"][flavor]
    accents = flavor_data["accents"]
    if accent not in accents:
        raise SystemExit(f"Unknown accent {accent!r}. Valid: {', '.join(accents)}")

    tokens_base = {
        "base": flavor_data["base"],
        "crust": flavor_data["crust"],
        "surface1": flavor_data["surface1"],
        "accent": accents[accent],
        "red": accents["red"],
    }

    theme_name = f"Meow-{flavor.capitalize()}-{accent.capitalize()}"
    theme_dir = out_root / theme_name
    cursors_dir = theme_dir / "cursors"
    if theme_dir.exists():
        shutil.rmtree(theme_dir)
    cursors_dir.mkdir(parents=True, exist_ok=True)

    sizes: list[int] = MANIFEST["sizes"]
    cursors_spec: dict = MANIFEST["cursors"]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        preview_pngs: list[Path] = []

        for name, spec in cursors_spec.items():
            svg_template = (SVGS_DIR / f"{name}.svg").read_text(encoding="utf-8")
            hx_frac, hy_frac = spec["hotspot"]
            num_frames = int(spec.get("frames", 1))
            delay_ms = int(spec.get("delay_ms", 0))

            cfg_lines: list[str] = []
            for f_idx in range(num_frames):
                rot = int(f_idx * (360 / num_frames)) if num_frames > 1 else 0
                svg_text = render_template(svg_template, {**tokens_base, "rot": str(rot)})
                svg_file = tmp_path / f"{name}_{f_idx}.svg"
                svg_file.write_text(svg_text, encoding="utf-8")

                for sz in sizes:
                    png_file = tmp_path / f"{name}_{f_idx}_{sz}.png"
                    render_svg_to_png(convert_cmd, svg_file, png_file, sz)
                    hx = max(0, min(sz - 1, round(hx_frac * sz)))
                    hy = max(0, min(sz - 1, round(hy_frac * sz)))
                    if delay_ms > 0:
                        cfg_lines.append(f"{sz} {hx} {hy} {png_file.name} {delay_ms}")
                    else:
                        cfg_lines.append(f"{sz} {hx} {hy} {png_file.name}")
                    if f_idx == 0 and sz == 64:
                        preview_pngs.append(png_file)

            cfg_file = tmp_path / f"{name}.cursor"
            cfg_file.write_text("\n".join(cfg_lines) + "\n", encoding="utf-8")
            subprocess.run(
                ["xcursorgen", "-p", str(tmp_path), str(cfg_file), str(cursors_dir / name)],
                check=True,
            )

            for alias in spec.get("symlinks", []):
                link_path = cursors_dir / alias
                if not link_path.exists():
                    os.symlink(name, link_path)

        if make_preview is not None:
            make_preview.parent.mkdir(parents=True, exist_ok=True)
            montage_cmd = ["magick", "montage"] if shutil.which("magick") else ["montage"]
            subprocess.run(
                [
                    *montage_cmd,
                    *[str(p) for p in preview_pngs],
                    "-background",
                    flavor_data["crust"],
                    "-geometry",
                    "64x64+14+14",
                    "-tile",
                    "11x2",
                    str(make_preview),
                ],
                check=True,
            )

    index_theme = (
        "[Icon Theme]\n"
        f"Name={theme_name}\n"
        f"Comment=Minimal Catppuccin {flavor.capitalize()} ({accent.capitalize()}) arrow & cat paw cursors\n"
        "Inherits=hicolor\n"
    )
    (theme_dir / "index.theme").write_text(index_theme, encoding="utf-8")

    if archive_dir is not None:
        archive_dir.mkdir(parents=True, exist_ok=True)
        tar_path = archive_dir / f"{theme_name}-linux.tar.gz"
        with tarfile.open(tar_path, "w:gz") as tf:
            tf.add(theme_dir, arcname=theme_name)

    if build_windows:
        if not shutil.which("x2wincur"):
            raise SystemExit("'x2wincur' is required for --windows (pip install win2xcur).")
        win_dir = out_root / f"{theme_name}-Windows"
        if win_dir.exists():
            shutil.rmtree(win_dir)
        win_dir.mkdir(parents=True, exist_ok=True)

        role_files: dict[str, str] = {}
        win_inputs: list[Path] = []
        for name, spec in cursors_spec.items():
            role = spec.get("win_role")
            if role:
                win_inputs.append(cursors_dir / name)
                ext = ".ani" if int(spec.get("frames", 1)) > 1 else ".cur"
                role_files[role] = f"{name}{ext}"

        subprocess.run(
            ["x2wincur", *[str(p) for p in win_inputs], "-o", str(win_dir)],
            check=True,
        )
        write_windows_inf(win_dir, theme_name, role_files)

        if archive_dir is not None:
            zip_path = archive_dir / f"{theme_name}-windows.zip"
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for file in sorted(win_dir.rglob("*")):
                    zf.write(file, arcname=f"{theme_name}/{file.relative_to(win_dir)}")

    return theme_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Build meow-cursors (Linux XCursor + optional Windows)")
    parser.add_argument("--flavor", choices=list(PALETTES["flavors"].keys()), default="mocha")
    parser.add_argument("--accent", default=None)
    parser.add_argument("--all", action="store_true", help="Build all flavors x accents")
    parser.add_argument("--windows", action="store_true", help="Also build Windows .cur/.ani + install.inf")
    parser.add_argument("--out", default=str(ROOT / "dist"), help="Output directory")
    parser.add_argument("--archive-dir", default=None, help="Directory to write .tar.gz / .zip release archives")
    parser.add_argument("--preview", default=None, help="Write a contact sheet preview PNG")
    parser.add_argument("--install", action="store_true", help="Install into ~/.local/share/icons and symlink ~/.icons")
    args = parser.parse_args()

    out_root = Path.home() / ".local/share/icons" if args.install else Path(args.out)
    archive_dir = Path(args.archive_dir) if args.archive_dir else None

    if args.all:
        for flavor, fdata in PALETTES["flavors"].items():
            for accent in fdata["accents"]:
                built = build_variant(
                    flavor,
                    accent,
                    out_root,
                    build_windows=args.windows,
                    archive_dir=archive_dir,
                )
                print(f"Built {built.name}")
    else:
        accent = args.accent or PALETTES["defaults"][args.flavor]
        preview = Path(args.preview) if args.preview else None
        built = build_variant(
            args.flavor,
            accent,
            out_root,
            build_windows=args.windows,
            make_preview=preview,
            archive_dir=archive_dir,
        )
        print(f"Built {built}")
        if args.install:
            icons_dir = Path.home() / ".icons"
            icons_dir.mkdir(parents=True, exist_ok=True)
            link = icons_dir / built.name
            if link.is_symlink() or link.exists():
                link.unlink()
            os.symlink(built, link)
            print(f"Symlinked {link} -> {built}")


if __name__ == "__main__":
    main()
