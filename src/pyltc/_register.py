"""Register every ltc palette in matplotlib's colormap registry.

Runs at import, so after `import pyltc` the palettes work by name anywhere
matplotlib accepts a cmap — matplotlib itself, seaborn, pandas, xarray:

    plt.imshow(data, cmap="ltc.maya")           # smooth colormap
    plt.scatter(x, y, c=z, cmap="ltc.maya_r")   # reversed

Follows the convention of cmocean ("cmo.thermal") and cmcrameri
("cmc.batlow"). Names already registered (e.g. after importlib.reload)
are left untouched.
"""

from ._data import PALETTES


def register_matplotlib_cmaps():
    try:
        import matplotlib
        from matplotlib.colors import LinearSegmentedColormap
    except ImportError:  # keep the core importable without matplotlib
        return

    for name, (colors, _) in PALETTES.items():
        for cmap_name, cols in ((f"ltc.{name}", colors),
                                (f"ltc.{name}_r", colors[::-1])):
            if cmap_name in matplotlib.colormaps:
                continue
            cmap = LinearSegmentedColormap.from_list(cmap_name, cols)
            matplotlib.colormaps.register(cmap, name=cmap_name)
