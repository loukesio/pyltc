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
    (fig or plt.gcf()).savefig(OUT / name, dpi=220, bbox_inches="tight",
                               facecolor="white", **kw)
    plt.close("all")
    print("wrote", OUT / name)


# ---- all palettes overview -------------------------------------------------
ax = show_all()
save("all_palettes.png", ax.figure)

# ---- single palette swatch -------------------------------------------------
ltc("alger").plot()
save("alger.png")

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

# ---- gallery: bubble chart (expevo) ----------------------------------------
pal = ltc("expevo")
fig, ax = plt.subplots(figsize=(6.4, 4.6))
labels = ["Africa", "Americas", "East Asia", "Europe", "Oceania", "South Asia"]
for color, label, mx, my in zip(pal, labels,
                                [1.8, 3.6, 3.0, 4.4, 4.0, 2.4],
                                [58, 71, 73, 79, 81, 66]):
    k = rng.integers(18, 32)
    x = rng.normal(mx, 0.45, k)
    y = rng.normal(my, 2.6, k)
    s = rng.lognormal(3.4, 0.75, k)
    ax.scatter(x, y, s=s, color=color, alpha=0.75, edgecolor="white",
               linewidth=0.6, label=label)
ax.set_xlabel("income (log GDP per capita)")
ax.set_ylabel("life expectancy")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(fontsize=8, framealpha=0.9, markerscale=0.6, loc="lower right")
save("bubble_chart.png", fig)

# ---- gallery: streamgraph (reading) ----------------------------------------
pal = ltc("reading")
x = np.linspace(0, 10, 300)
series = [
    np.exp(-((x - c) ** 2) / (2 * w ** 2)) * h
    for c, w, h in zip(rng.uniform(1.5, 8.5, len(pal)),
                       rng.uniform(0.9, 1.8, len(pal)),
                       rng.uniform(0.6, 1.6, len(pal)))
]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.stackplot(x, series, colors=list(pal), baseline="wiggle",
             edgecolor="white", linewidth=0.4)
ax.axis("off")
save("streamgraph.png", fig)

# ---- gallery: smooth heatmap (heatmap0) ------------------------------------
u = np.linspace(-3, 3, 300)
X, Y = np.meshgrid(u, u)
Z = (1 - X / 2 + X ** 5 + Y ** 3) * np.exp(-X ** 2 - Y ** 2)
fig, ax = plt.subplots(figsize=(5.2, 4.4))
im = ax.imshow(Z, cmap=ltc("heatmap0").to_cmap(), origin="lower",
               extent=(-3, 3, -3, 3))
ax.axis("off")
fig.colorbar(im, ax=ax, shrink=0.85)
save("smooth_heatmap.png", fig)

# ---- gallery: circular barplot (hat) ---------------------------------------
pal = ltc("hat")
heights = np.sort(rng.uniform(3, 10, len(pal)))[::-1]
theta = np.linspace(0, 2 * np.pi, len(pal), endpoint=False)
fig, ax = plt.subplots(figsize=(4.8, 4.8), subplot_kw={"projection": "polar"})
ax.bar(theta, heights, width=2 * np.pi / len(pal) * 0.92, bottom=2.5,
       color=list(pal), edgecolor="white", linewidth=1.2)
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_ylim(0, 12)
ax.axis("off")
save("circular_barplot.png", fig)

# ---- animated gif cycling through every palette ----------------------------
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyBboxPatch
from pyltc import palettes, info
from pyltc._colorops import relative_luminance

MAX_N = max(len(c) for c in palettes.values())
fig, ax = plt.subplots(figsize=(8.4, 2.5))
fig.subplots_adjust(left=0, right=1, top=1, bottom=0)


def draw(name):
    ax.clear()
    colors = palettes[name]
    off = (MAX_N - len(colors)) / 2
    for i, color in enumerate(colors):
        ax.add_patch(FancyBboxPatch(
            (off + i + 0.10, 0.30), 0.80, 0.56,
            boxstyle="round,pad=0.02,rounding_size=0.07",
            facecolor=color, edgecolor="none",
        ))
        txt = "#1A1A1A" if relative_luminance(color) > 150 else "#FFFFFF"
        ax.text(off + i + 0.5, 0.58, color.upper(), ha="center", va="center",
                fontsize=6.5, color=txt, family="monospace", rotation=90)
    ax.text(MAX_N / 2, 1.13, name, ha="center", va="center",
            fontsize=17, style="italic", fontweight="bold", color="#1A1A1A")
    ax.text(MAX_N / 2, 0.13, info(name)["bio"], ha="center", va="center",
            fontsize=10, color="#6B6B6B")
    ax.text(MAX_N - 0.02, -0.06, "pyltc", ha="right", va="bottom",
            fontsize=8, color="#B8B8B8", family="monospace")
    ax.set_xlim(0, MAX_N)
    ax.set_ylim(-0.08, 1.3)
    ax.axis("off")


anim = FuncAnimation(fig, draw, frames=list(palettes), interval=1400)
anim.save(OUT / "pyltc.gif", writer=PillowWriter(fps=1 / 1.4), dpi=200,
          savefig_kwargs={"facecolor": "white"})
plt.close("all")
print("wrote", OUT / "pyltc.gif")
