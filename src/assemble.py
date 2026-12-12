#!/usr/bin/env python3
"""Assemble Materia UI v1.2.0 theme.css + manifest.json from modular parts."""
import base64, json, re
from pathlib import Path

OUT_DIR = Path(
    "/Users/csaturnus/Library/CloudStorage/GoogleDrive-captainsaturnus@gmail.com/My Drive/wikinotes/.obsidian/themes/Materia UI"
)
PARTS = Path("/tmp/materia-parts")

def b64_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")

lana_uri = b64_uri(Path("/tmp/ff7-fonts/LanaPixel-en-ru.woff"), "font/woff")
num_uri = b64_uri(Path("/tmp/materia-fonts/press-start-2p-400.woff2"), "font/woff2")

fonts_css = f"""@font-face {{
  font-family: "LanaPixel";
  src: url("{lana_uri}") format("woff");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}}
@font-face {{
  font-family: "Mako Num";
  src: url("{num_uri}") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}}"""

raw_mako = Path("/tmp/materia-fonts/materia-ui.css").read_text(encoding="utf-8")
sprites = dict(re.findall(r"(--mako-[a-z0-9-]+-url):\s*url\((data:image/png;base64,[A-Za-z0-9+/=]+)\)", raw_mako))
assert len(sprites) == 9, f"Expected 9 sprites, got {len(sprites)}"
sprites_css = "\n".join(f"  {k}: url({v});" for k, v in sprites.items())
icons_css = Path("/tmp/materia-icons.css").read_text(encoding="utf-8")

css = (
    (PARTS / "01-base.css").read_text(encoding="utf-8")
    .replace("/* __FONTS_PLACEHOLDER__ */", fonts_css)
    .replace("/* __SPRITES_PLACEHOLDER__ */", sprites_css)
    .replace("/* __ICONS_PLACEHOLDER__ */", icons_css)
    + "\n"
    + (PARTS / "02-layout-icons.css").read_text(encoding="utf-8")
    + "\n"
    + (PARTS / "03-content-ui.css").read_text(encoding="utf-8")
)

opens, closes = css.count("{"), css.count("}")
assert opens == closes, f"Unbalanced braces: {opens} != {closes}"

OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "manifest.json").write_text(json.dumps({
    "name": "Materia UI",
    "version": "1.4.0",
    "minAppVersion": "1.5.0",
    "author": "Based on bruceblay/materia-ui (MIT)",
    "authorUrl": "https://www.materia-ui.com/",
}, indent=2) + "\n", encoding="utf-8")
(OUT_DIR / "theme.css").write_text(css, encoding="utf-8")
print(f"Assembled v1.2.0 ({len(css):,} bytes, braces {opens}/{closes})")
