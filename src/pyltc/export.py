"""Export a palette to formats used outside Python: CSS custom properties,
JSON, GIMP/Inkscape palettes (.gpl), and Adobe Swatch Exchange (.ase)."""

import json
import struct

from ._colorops import hex_to_rgb


def to_css(name, colors):
    """CSS custom properties: --ltc-<name>-<i>: #hex;"""
    lines = [":root {"]
    lines += [f"  --ltc-{name}-{i + 1}: {c.lower()};" for i, c in enumerate(colors)]
    lines.append("}")
    return "\n".join(lines) + "\n"


def to_json(name, colors, story=None):
    """A JSON document with the name, story, and hex colors."""
    return json.dumps(
        {"name": name, "story": story, "colors": [c.upper() for c in colors]},
        indent=2,
    ) + "\n"


def to_gpl(name, colors):
    """A GIMP palette (.gpl), also understood by Inkscape and Krita."""
    lines = ["GIMP Palette", f"Name: ltc-{name}", f"Columns: {len(colors)}", "#"]
    for c in colors:
        r, g, b = (round(v * 255) for v in hex_to_rgb(c))
        lines.append(f"{r:3d} {g:3d} {b:3d}\t{c.upper()}")
    return "\n".join(lines) + "\n"


def to_ase(colors):
    """An Adobe Swatch Exchange (.ase) file as bytes, for Photoshop,
    Illustrator, and InDesign."""
    blocks = b""
    for c in colors:
        swatch_name = (c.upper() + "\x00").encode("utf-16-be")
        body = (
            struct.pack(">H", len(c) + 1)          # name length in characters
            + swatch_name
            + b"RGB "
            + struct.pack(">fff", *hex_to_rgb(c))
            + struct.pack(">H", 2)                 # 2 = "normal" color type
        )
        blocks += struct.pack(">HI", 0x0001, len(body)) + body
    header = b"ASEF" + struct.pack(">HHI", 1, 0, len(colors))
    return header + blocks
