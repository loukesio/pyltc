"""Regenerate every figure in ReadMEFigures/ using pyltc itself.

Run from the repo root:  python scripts/make_figures.py
"""

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from pyltc import ltc, show_all
from pyltc.viz import swatch_plot

OUT = pathlib.Path(__file__).resolve().parent.parent / "ReadMEFigures"
OUT.mkdir(exist_ok=True)


def save(name, fig=None, **kw):
    (fig or plt.gcf()).savefig(OUT / name, dpi=150, bbox_inches="tight",
                               facecolor="white", **kw)
    plt.close("all")
    print("wrote", OUT / name)


# ---- all palettes overview -------------------------------------------------
ax = show_all()
save("all_palettes.png", ax.figure)

# ---- single palette swatch -------------------------------------------------
ltc("alger").plot()
save("alger.png")

# ---- the bird --------------------------------------------------------------
ltc("pantone23").bird()
save("pantone_bird.png")

# ---- adjust showcase -------------------------------------------------------
maya = ltc("maya")
variants = [
    ("original", maya),
    ("darken(30)", maya.darken(30)),
    ("lighten(30)", maya.lighten(30)),
    ("desaturate(0.6)", maya.desaturate(0.6)),
]
fig, axes = plt.subplots(len(variants), 1, figsize=(6, 5.4))
for ax, (label, pal) in zip(axes, variants):
    pal = ltc("maya") if label == "original" else pal
    pal.name = ""
    pal.story = None
    swatch_plot(pal, labels=False, ax=ax)
    ax.text(-0.08, 0.55, label, transform=ax.transAxes, ha="right",
            va="center", fontsize=10, family="monospace")
fig.suptitle("maya", style="italic", fontsize=13)
fig.subplots_adjust(left=0.22, hspace=0)
save("adjust_showcase.png", fig)

# ---- CVD showcase ----------------------------------------------------------
ltc("maya").plot_cvd()
save("cvd_showcase.png")

# ---- hexbin demo (continuous colormap) -------------------------------------
rng = np.random.default_rng(7)
x, y = rng.standard_normal((2, 10_000))
fig, ax = plt.subplots(figsize=(5.4, 5))
hb = ax.hexbin(x, y, gridsize=32, cmap=ltc("heatmap0").to_cmap())
ax.set_aspect("equal")
ax.axis("off")
fig.colorbar(hb, ax=ax, shrink=0.8)
save("hexbin_plot.png", fig)

# ---- stacked bars demo (discrete palette) ----------------------------------
pal = ltc("alger")
groups = list("ABCDEFGH")
parts = rng.dirichlet(np.ones(5) * 3, size=len(groups))
fig, ax = plt.subplots(figsize=(6.4, 4))
bottom = np.zeros(len(groups))
for i, color in enumerate(pal):
    ax.bar(groups, parts[:, i], bottom=bottom, color=color,
           label=f"cut {i + 1}", edgecolor="white", linewidth=0.8)
    bottom += parts[:, i]
ax.set_ylim(0, 1)
ax.legend(loc="upper right", fontsize=8, framealpha=0.9)
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylabel("share")
save("stacked_bars.png", fig)
