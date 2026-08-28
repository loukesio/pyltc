"""Accessibility scoring for palettes.

For each vision type (normal, deuteranopia, protanopia, tritanopia) the
score is the minimum pairwise CIE76 color difference (delta E) between the
palette's colors after simulating that vision type — i.e. how close the two
most similar colors get for that viewer. As a rough anchor, patches with a
delta E of 10 or more remain clearly distinguishable side by side.

A palette is called CVD-safe when that minimum stays at or above 10 for
every vision type, and grayscale-safe when the smallest pairwise lightness
(L*) difference is at least 8 — a proxy for surviving black-and-white
printing.
"""

from itertools import combinations

from ._colorops import delta_e, lightness, simulate_cvd
from ._data import PALETTES

VISION_TYPES = ("normal", "deutan", "protan", "tritan")

CVD_SAFE_DELTA_E = 10.0
GRAYSCALE_SAFE_DELTA_L = 8.0


def _min_pairwise(values, dist):
    return min(dist(a, b) for a, b in combinations(values, 2))


def score_colors(colors):
    """Accessibility scores for a list of hex colors (needs at least 2)."""
    if len(colors) < 2:
        raise ValueError("accessibility scoring needs at least 2 colors")

    min_delta_e = {}
    for kind in VISION_TYPES:
        cols = (list(colors) if kind == "normal"
                else [simulate_cvd(c, kind) for c in colors])
        min_delta_e[kind] = round(_min_pairwise(cols, delta_e), 1)

    min_delta_l = round(
        _min_pairwise(colors, lambda a, b: abs(lightness(a) - lightness(b))), 1
    )
    return {
        "min_delta_e": min_delta_e,
        "cvd_safe": all(v >= CVD_SAFE_DELTA_E for v in min_delta_e.values()),
        "min_delta_l": min_delta_l,
        "grayscale_safe": min_delta_l >= GRAYSCALE_SAFE_DELTA_L,
    }


def accessibility_report():
    """Scores for every palette, as a list of dicts (one per palette)."""
    return [
        {"palette_name": name, "n_colors": len(colors), **score_colors(colors)}
        for name, (colors, _) in PALETTES.items()
    ]
