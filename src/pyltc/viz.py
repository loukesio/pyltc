"""Matplotlib renderings of the palettes: swatch bars, the ltc bird,
color-vision-deficiency previews, and the all-palettes overview."""

from ._data import PALETTES
from ._colorops import relative_luminance, simulate_cvd


def _title(ax, palette):
    # offsets in points so the spacing holds at any figure size
    ax.annotate(
        palette.name, xy=(0.5, 1), xycoords="axes fraction",
        xytext=(0, 22 if palette.story else 6), textcoords="offset points",
        ha="center", va="bottom", style="italic", fontsize=13,
    )
    if palette.story:
        ax.annotate(
            palette.story, xy=(0.5, 1), xycoords="axes fraction",
            xytext=(0, 6), textcoords="offset points",
            ha="center", va="bottom", fontsize=9, color="#6B6B6B",
        )


def swatch_plot(palette, labels=True, ax=None):
    """One tile per color, hex codes underneath — the plot() of the R package."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    n = len(palette)
    if ax is None:
        _, ax = plt.subplots(figsize=(max(4.5, 1.1 * n), 2.2))

    for i, color in enumerate(palette):
        ax.add_patch(Rectangle(
            (i + 0.03, 0.28), 0.94, 0.62,
            facecolor=color, edgecolor="white", linewidth=2,
        ))
        if labels:
            ax.text(i + 0.5, 0.16, color, ha="center", va="center",
                    fontsize=8.5, color="#333333", family="monospace")

    ax.set_xlim(0, n)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _title(ax, palette)
    return ax


def bird_plot(palette, ax=None):
    """The palette as a bird drawing, ported polygon-for-polygon from the
    R package's bird() function. Needs at least 5 colors."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle

    if len(palette) < 5:
        raise ValueError(
            f"Bird visualization requires at least 5 colors. "
            f"Current palette has {len(palette)} colors."
        )

    if ax is None:
        _, ax = plt.subplots(figsize=(4, 6))

    body = Rectangle((0, -5), 5, 17, facecolor=palette[0], edgecolor="none")
    shape1 = [(2, 0), (3, 2), (3, 8), (2, 10)]                       # wing
    shape2 = [(2, 1), (2.5, 3), (2.5, -2), (2, -4)]                  # tail
    shape3 = [(3, 8), (3.22, 8), (3, 7.33)]                          # beak
    shape4 = [(1.99, 5), (2.5, 6.5), (3.01, 5), (3.01, 2), (2, -0.01), (2, 1)]

    ax.add_patch(body)
    ax.add_patch(Polygon(shape1, closed=True, facecolor=palette[1]))
    ax.add_patch(Polygon(shape3, closed=True, facecolor=palette[2]))
    ax.add_patch(Polygon(shape4, closed=True, facecolor=palette[3]))
    ax.add_patch(Polygon(shape2, closed=True, facecolor=palette[4]))

    ax.set_xlim(0, 5)
    ax.set_ylim(-5, 12)
    ax.set_aspect("auto")
    ax.axis("off")
    _title(ax, palette)
    return ax


def cvd_plot(palette, severity=1.0, labels=True, ax=None):
    """Rows of swatches for normal vision and the three main color vision
    deficiencies — the ltc_cvd() of the R package."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    rows = [
        ("Normal", list(palette)),
        ("Deuteranopia", [simulate_cvd(c, "deutan", severity) for c in palette]),
        ("Protanopia", [simulate_cvd(c, "protan", severity) for c in palette]),
        ("Tritanopia", [simulate_cvd(c, "tritan", severity) for c in palette]),
    ]
    n = len(palette)

    if ax is None:
        _, ax = plt.subplots(figsize=(max(5, 1.15 * n), 3.2))

    for r, (row_name, colors) in enumerate(rows):
        y = len(rows) - 1 - r
        for i, color in enumerate(colors):
            ax.add_patch(Rectangle(
                (i + 0.04, y + 0.06), 0.92, 0.88,
                facecolor=color, edgecolor="white", linewidth=2,
            ))
            if labels:
                txt = "#1A1A1A" if relative_luminance(color) > 150 else "#FFFFFF"
                ax.text(i + 0.5, y + 0.5, color.upper(), ha="center",
                        va="center", fontsize=7, color=txt, family="monospace")
        ax.text(-0.15, y + 0.5, row_name, ha="right", va="center", fontsize=10)

    ax.set_xlim(-2.2, n)
    ax.set_ylim(0, len(rows))
    ax.axis("off")
    ax.annotate(palette.name, xy=(0, 1), xycoords="axes fraction",
                xytext=(0, 20), textcoords="offset points",
                ha="left", va="bottom", fontweight="bold", fontsize=13)
    ax.annotate("Colour vision deficiency simulation", xy=(0, 1),
                xycoords="axes fraction", xytext=(0, 6),
                textcoords="offset points", ha="left", va="bottom",
                fontsize=9, color="#6B6B6B")
    return ax


def show_all(names=None):
    """Overview figure with one row of swatches per palette."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    if names is None:
        names = list(PALETTES)
    max_n = max(len(PALETTES[name][0]) for name in names)

    fig, ax = plt.subplots(figsize=(0.62 * max_n + 1.6, 0.42 * len(names)))
    for r, name in enumerate(names):
        colors = PALETTES[name][0]
        y = len(names) - 1 - r
        for i, color in enumerate(colors):
            ax.add_patch(Rectangle(
                (i + 0.04, y + 0.09), 0.92, 0.82,
                facecolor=color, edgecolor="white", linewidth=1.2,
            ))
        ax.text(-0.25, y + 0.5, name, ha="right", va="center", fontsize=10)

    ax.set_xlim(-2.6, max_n)
    ax.set_ylim(0, len(names))
    ax.axis("off")
    fig.tight_layout()
    return ax
