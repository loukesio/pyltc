"""pyltc: artistic and nature-inspired color palettes, each with a backstory.

Python port of the R package ltc (https://github.com/loukesio/ltc-color-palettes).

    from pyltc import ltc

    pal = ltc("maya")          # a Palette: list-like, plottable, chainable
    pal.plot()                 # swatch bar with the backstory
    pal.to_cmap()              # matplotlib colormap, works with seaborn too
    pal.darken(20)             # perceptual adjustments return new Palettes
"""

from ._data import PALETTES as _PALETTES
from ._register import register_matplotlib_cmaps
from .accessibility import accessibility_report
from .palette import Palette, ltc
from .viz import show_all

__version__ = "0.3.0"

# after `import pyltc`, every palette is available by name as "ltc.<name>"
# (and "ltc.<name>_r") anywhere matplotlib accepts a cmap
register_matplotlib_cmaps()

#: name -> list of hex colors, for quick browsing
palettes = {name: list(colors) for name, (colors, _) in _PALETTES.items()}


def info(name=None):
    """The backstory behind each palette, as a list of dicts
    (or a single dict when a name is given)."""
    if name is not None:
        if name not in _PALETTES:
            raise KeyError(f"Palette {name!r} not found.")
        colors, story = _PALETTES[name]
        return {"palette_name": name, "bio": story, "n_colors": len(colors)}
    return [
        {"palette_name": n, "bio": s, "n_colors": len(c)}
        for n, (c, s) in _PALETTES.items()
    ]


__all__ = ["ltc", "Palette", "palettes", "info", "show_all",
           "accessibility_report", "register_matplotlib_cmaps", "__version__"]
