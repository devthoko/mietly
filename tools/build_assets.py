#!/usr/bin/env python3
"""Erzeugt statische Assets aus den Quellen (nur bei der Entwicklung nötig).

* static/icons.svg   – SVG-Sprite mit genau den verwendeten Lucide-Icons (ISC-Lizenz)
* static/fonts/*.woff2 – Inter (SIL Open Font License), auf Latin-Zeichen reduziert
  (Quelle: Ubuntu-Paket fonts-inter; Aufruf mit --fonts)

Aufruf:  .venv/bin/python tools/build_assets.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPRITE = ROOT / "tools" / "vendor" / "lucide-sprite.svg"


ICON_PATTERNS = [
    re.compile(r"""\{%\s*icon\s+['"]([a-z0-9-]+)['"]"""),
    re.compile(r"""["']icon["']\s*:\s*["']([a-z0-9-]+)["']"""),
]


def used_icons():
    names = set()
    for path in list((ROOT / "templates").rglob("*.html")) + list((ROOT / "apps").rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        for pattern in ICON_PATTERNS:
            names.update(pattern.findall(text))
    return sorted(names)


def build_icons():
    sprite = SPRITE.read_text(encoding="utf-8")
    out = ['<svg xmlns="http://www.w3.org/2000/svg">', "<!-- Lucide Icons, ISC License, https://lucide.dev -->"]
    missing = []
    for name in used_icons():
        m = re.search(rf'<symbol id="{re.escape(name)}">(.*?)</symbol>', sprite, re.S)
        if not m:
            missing.append(name)
            continue
        body = re.sub(r"\s+", " ", m.group(1)).strip()
        out.append(f'<symbol id="{name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{body}</symbol>')
    out.append("</svg>")
    (ROOT / "static" / "icons.svg").write_text("\n".join(out), encoding="utf-8")
    print(f"icons.svg: {len(out) - 3} Icons")
    if missing:
        print("FEHLENDE ICONS:", ", ".join(missing))
        return False
    return True


# Oberfläche: Inter (SIL OFL) – für Bildschirme gezeichnet, auch klein gut lesbar,
# mit Tabellenziffern für Beträge. Die PDFs nutzen weiterhin die Systemschriften.
INTER = "/usr/share/fonts/opentype/inter"
FONTS = {
    "Inter-Regular.woff2": f"{INTER}/Inter-Regular.otf",
    "Inter-Italic.woff2": f"{INTER}/Inter-Italic.otf",
    "Inter-Medium.woff2": f"{INTER}/Inter-Medium.otf",
    "Inter-SemiBold.woff2": f"{INTER}/Inter-SemiBold.otf",
    "Inter-Bold.woff2": f"{INTER}/Inter-Bold.otf",
}


def build_fonts():
    from fontTools import subset

    target = ROOT / "static" / "fonts"
    target.mkdir(exist_ok=True)
    for old in target.glob("*.woff2"):
        if old.name not in FONTS:
            old.unlink()
    # Latein inkl. Umlaute/ß, typografische Zeichen, €, Pfeile, ×, −, ✓
    unicodes = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2070-209F,"
                "U+20AC,U+2122,U+2190-21FF,U+2212,U+2215,U+2713,U+2715")
    for name, src in FONTS.items():
        dst = target / name
        subset.main([src, f"--unicodes={unicodes}", "--flavor=woff2", "--layout-features=*", f"--output-file={dst}"])
        print(f"{dst.name}: {dst.stat().st_size // 1024} KB")


if __name__ == "__main__":
    ok = build_icons()
    if "--fonts" in sys.argv:
        build_fonts()
    sys.exit(0 if ok else 1)
