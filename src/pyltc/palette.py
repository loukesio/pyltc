"""The Palette class and the ltc() accessor."""

import os
import sys
from collections.abc import Sequence

from ._data import PALETTES
from . import _colorops as ops


def _supports_truecolor():
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit"):
        return True
    # Most modern terminal emulators handle 24-bit color even without
    # advertising it; macOS Terminal.app is the notable holdout.
    term_program = os.environ.get("TERM_PROGRAM", "")
    return sys.stdout.isatty() and term_program not in ("", "Apple_Terminal")


def _ansi_swatch(hex_color, width=2):
    r, g, b = (round(c * 255) for c in ops.hex_to_rgb(hex_color))
    return f"\x1b[48;2;{r};{g};{b}m{' ' * width}\x1b[0m"


class Palette(Sequence):
    """An ordered collection of hex colors with a name and a backstory.

    Behaves like a sequence of hex strings, so it can be passed directly
    wherever matplotlib or seaborn expects a list of colors::

        pal = ltc("maya")
        plt.bar(x, y, color=pal)
        sns.scatterplot(..., palette=list(pal))

    All adjustment methods return a new Palette, so they chain::

        ltc("remains").darken(20).desaturate(0.3).plot()
    """

    def __init__(self, colors, name="custom", story=None):
        self._colors = [str(c) for c in colors]
        self.name = name
        self.story = story

    # -- sequence protocol -------------------------------------------------

    def __getitem__(self, i):
        if isinstance(i, slice):
            return Palette(self._colors[i], name=self.name, story=self.story)
        return self._colors[i]

    def __len__(self):
        return len(self._colors)

    def __eq__(self, other):
        if isinstance(other, Palette):
            return self._colors == other._colors
        if isinstance(other, (list, tuple)):
            return self._colors == list(other)
        return NotImplemented

    def __hash__(self):
        return hash((self.name, tuple(self._colors)))

    @property
    def colors(self):
        """The colors as a plain list of hex strings."""
        return list(self._colors)

    # -- display -----------------------------------------------------------

    def __repr__(self):
        lines = [self.name]
        if _supports_truecolor():
            lines += [f"{_ansi_swatch(c)}  {c}" for c in self._colors]
        else:
            lines += list(self._colors)
        return "\n".join(lines)

    def _repr_html_(self):
        # Jupyter: name, swatch row, then the hex codes.
        swatches = "".join(
            f'<div style="background:{c};width:60px;height:38px;'
            f'display:inline-block;margin-right:4px;border-radius:4px"></div>'
            for c in self._colors
        )
        hexes = "".join(
            f'<code style="display:inline-block;width:64px;font-size:11px">{c}</code>'
            for c in self._colors
        )
        story = (
            f'<div style="font-size:12px;color:#6b6b6b">{self.story}</div>'
            if self.story else ""
        )
        return (
            f'<div style="font-family:sans-serif">'
            f'<b><i>{self.name}</i></b>{story}'
            f'<div style="margin-top:6px">{swatches}</div>'
            f'<div>{hexes}</div></div>'
        )

    # -- derived palettes --------------------------------------------------

    def _derive(self, colors, suffix):
        return Palette(colors, name=f"{self.name}_{suffix}", story=self.story)

    def reverse(self):
        """A new Palette with the colors in reverse order."""
        return self._derive(list(reversed(self._colors)), "rev")

    def interpolate(self, n):
        """A new Palette of n colors sampled along the continuous ramp
        through this palette (the R `type = "continuous"` behavior)."""
        return self._derive(ops.interpolate(self._colors, n), f"cont{n}")

    def adjust(self, amount, which=None):
        """Darken or lighten colors, on a -100 (black-ward) to 100
        (white-ward) scale.

        `amount` may be a single number applied to all colors (optionally
        restricted to the 0-based indices in `which`), or a sequence giving
        one amount per color — the R `adjust_ltc()` / `custom_adjust_ltc()`
        pair in a single method.
        """
        if isinstance(amount, (list, tuple)):
            if which is not None:
                raise ValueError("give either per-color amounts or `which`, not both")
            if len(amount) != len(self):
                raise ValueError(
                    f"need one amount per color ({len(self)}), got {len(amount)}"
                )
            per_color = list(amount)
        else:
            idx = range(len(self)) if which is None else which
            per_color = [0] * len(self)
            for i in idx:
                per_color[i] = amount

        out = []
        for c, a in zip(self._colors, per_color):
            if not -100 <= a <= 100:
                raise ValueError("amounts must be between -100 and 100")
            if a < 0:
                out.append(ops.darken(c, -a / 100))
            elif a > 0:
                out.append(ops.lighten(c, a / 100))
            else:
                out.append(c)
        return self._derive(out, f"adj{amount}" if not isinstance(amount, (list, tuple)) else "custom")

    def darken(self, amount, which=None):
        """Darken by `amount` on a 0–100 scale (see adjust())."""
        return self.adjust(-abs(amount), which=which)

    def lighten(self, amount, which=None):
        """Lighten by `amount` on a 0–100 scale (see adjust())."""
        return self.adjust(abs(amount), which=which)

    def desaturate(self, amount=0.5, which=None):
        """Reduce color saturation; amount in [0, 1], 1 gives pure grays."""
        if not 0 <= amount <= 1:
            raise ValueError("`amount` must be between 0 and 1")
        idx = set(range(len(self)) if which is None else which)
        out = [
            ops.desaturate(c, amount) if i in idx else c
            for i, c in enumerate(self._colors)
        ]
        return self._derive(out, "desat")

    def cvd(self, kind, severity=1.0):
        """This palette as seen with a color vision deficiency:
        'deutan', 'protan', or 'tritan'."""
        out = [ops.simulate_cvd(c, kind, severity) for c in self._colors]
        return self._derive(out, kind)

    # -- matplotlib / seaborn ----------------------------------------------

    def to_cmap(self, continuous=True, n=256, reverse=False):
        """A matplotlib colormap: a smooth LinearSegmentedColormap when
        `continuous` (the default, for heatmaps), or a ListedColormap of
        the raw colors when not (for categorical data)."""
        from matplotlib.colors import LinearSegmentedColormap, ListedColormap

        colors = list(reversed(self._colors)) if reverse else self._colors
        if continuous:
            return LinearSegmentedColormap.from_list(self.name, colors, N=n)
        return ListedColormap(colors, name=self.name)

    # -- accessibility -----------------------------------------------------

    def accessibility(self):
        """Accessibility scores: minimum pairwise color difference (CIE76
        delta E) under normal vision and each color vision deficiency,
        plus grayscale lightness separation. See pyltc.accessibility for
        the thresholds behind the `cvd_safe` and `grayscale_safe` flags."""
        from .accessibility import score_colors
        return score_colors(self._colors)

    # -- exports -----------------------------------------------------------

    def to_css(self):
        """The palette as CSS custom properties (--ltc-<name>-<i>)."""
        from . import export
        return export.to_css(self.name, self._colors)

    def to_json(self):
        """The palette as a JSON document (name, story, colors)."""
        from . import export
        return export.to_json(self.name, self._colors, self.story)

    def to_gpl(self):
        """The palette as a GIMP/Inkscape/Krita palette (.gpl) string."""
        from . import export
        return export.to_gpl(self.name, self._colors)

    def to_ase(self):
        """The palette as Adobe Swatch Exchange (.ase) bytes, for
        Photoshop, Illustrator, and InDesign."""
        from . import export
        return export.to_ase(self._colors)

    # -- plots -------------------------------------------------------------

    def plot(self, labels=True, ax=None):
        """Show the palette as a bar of swatches, with its backstory."""
        from . import viz
        return viz.swatch_plot(self, labels=labels, ax=ax)

    def plot_cvd(self, severity=1.0, labels=True):
        """Preview the palette under the three main color vision
        deficiencies, one row of swatches per vision type."""
        from . import viz
        return viz.cvd_plot(self, severity=severity, labels=labels)


def ltc(name, n=None, kind="discrete"):
    """Get an ltc palette by name.

    Parameters
    ----------
    name : str
        Palette name, e.g. "maya". See `pyltc.palettes` for all names.
    n : int, optional
        Number of colors. Defaults to the full palette. With
        kind="discrete" it must not exceed the palette length; with
        kind="continuous" the palette is interpolated to n colors.
    kind : {"discrete", "continuous"}

    Returns
    -------
    Palette
    """
    if kind not in ("discrete", "continuous"):
        raise ValueError('kind must be "discrete" or "continuous"')
    if name not in PALETTES:
        raise KeyError(
            f"Palette {name!r} not found. See pyltc.palettes for available palettes."
        )
    colors, story = PALETTES[name]
    if n is None:
        n = len(colors)

    if kind == "discrete":
        if n > len(colors):
            raise ValueError(
                f"Number of requested colors ({n}) greater than what "
                f"palette {name!r} can offer ({len(colors)}). "
                'Use kind="continuous" to interpolate.'
            )
        out = colors[:n]
    else:
        out = ops.interpolate(colors, n)

    return Palette(out, name=name, story=story)
