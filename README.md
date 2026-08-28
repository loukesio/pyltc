<div align="center">

# pyltc

</div>

<img src="ReadMEFigures/new_logo_ltc.png" alt="ltc logo" align="right" width="160px"/>

A collection of **32** artistic and nature-inspired color palettes for Python — each with its own backstory, all **one line of code** away.

- Browse every palette in the [**interactive palette explorer**](https://loukesio.github.io/ltc-color-palettes/palette-explorer.html) — switch palettes, darken or brighten them, and check how they hold up under colour-vision deficiency.
- Read the stories behind the colors on the [ltc website](https://loukesio.github.io/ltc-color-palettes/).

[![Tests](https://github.com/loukesio/pyltc/actions/workflows/tests.yml/badge.svg)](https://github.com/loukesio/pyltc/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/pyltc.svg)](https://pypi.org/project/pyltc/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

![](ReadMEFigures/pyltc.gif)

> This package is the official Python port of the R package [ltc](https://github.com/loukesio/ltc-color-palettes). The palettes draw inspiration from the drawings and life of Pablo Picasso, from nature, and from Booker Prize novels.

<br>

## Installation

With pip:

```bash
pip install pyltc
```

Or the latest development version from GitHub:

```bash
pip install git+https://github.com/loukesio/pyltc.git
```

<br>

## Quick start

`pyltc` primarily offers 1 function:

- `ltc("palette_name")`: loads a `Palette` — a list of hex colors that also knows its story, prints colored swatches in the terminal and in Jupyter, converts itself to a matplotlib colormap, and adjusts itself with chainable methods.

```python
from pyltc import ltc

ltc("alger")
#> alger
#> ██  #000000
#> ██  #1A5B5B
#> ██  #ACC8BE
#> ██  #F4AB5C
#> ██  #D1422F
```

#### Categorical palette _for matplotlib/seaborn_

A `Palette` is a plain sequence of hex colors, so it goes wherever a list of colors goes — `color=` in matplotlib, `palette=` in seaborn:

```python
import matplotlib.pyplot as plt
import numpy as np
from pyltc import ltc

rng = np.random.default_rng(7)
fig, ax = plt.subplots()
labels = ["Africa", "Americas", "East Asia", "Europe", "Oceania", "South Asia"]
for color, label, mx, my in zip(ltc("expevo"), labels,
                                [1.8, 3.6, 3.0, 4.4, 4.0, 2.4],
                                [58, 71, 73, 79, 81, 66]):
    k = rng.integers(18, 32)
    ax.scatter(rng.normal(mx, 0.45, k), rng.normal(my, 2.6, k),
               s=rng.lognormal(3.4, 0.75, k), color=color,
               alpha=0.75, edgecolor="white", label=label)
ax.set_xlabel("income (log GDP per capita)")
ax.set_ylabel("life expectancy")
ax.legend()
```

<img src="ReadMEFigures/bubble_chart.png" width=560>

#### Continuous colormap _for matplotlib/seaborn_

Importing `pyltc` registers every palette in matplotlib's colormap registry — like cmocean and cmcrameri do — so `"ltc.<name>"` (and `"ltc.<name>_r"` for reversed) works **by name** anywhere matplotlib, seaborn, pandas, or xarray accept a cmap:

```python
import matplotlib.pyplot as plt
import numpy as np
import pyltc

u = np.linspace(-3, 3, 300)
X, Y = np.meshgrid(u, u)
Z = (1 - X / 2 + X**5 + Y**3) * np.exp(-X**2 - Y**2)

plt.imshow(Z, cmap="ltc.heatmap0", origin="lower")
plt.colorbar()
```

<img src="ReadMEFigures/smooth_heatmap.png" width=460>

#### Every palette has a story

```python
ltc("alger").plot()   # swatches + backstory

import pyltc
pyltc.info("minou")
#> {'palette_name': 'minou', 'bio': "Minou was Picasso's favorite cat", 'n_colors': 6}
```

<img src="ReadMEFigures/alger.png" width=520>

<br>

## All the palettes

`pyltc.show_all()` draws the whole collection; `pyltc.palettes` is a plain dict of name → hex colors. Try them interactively in the [palette explorer](https://loukesio.github.io/ltc-color-palettes/palette-explorer.html).

<img src="ReadMEFigures/all_palettes.png" width=800>

<br>

## Customize a palette

Every adjustment is perceptual (CIE LCh) and returns a **new** `Palette`, so calls chain and nothing mutates:

```python
maya = ltc("maya")

maya.darken(30)                    # darker
maya.lighten(30)                   # lighter
maya.desaturate(0.6)               # muted
maya.reverse()                     # reversed order
maya.interpolate(12)               # 12 colors along the ramp

maya.darken(25, which=[0, 3])      # tune individual colors (0-based)
maya.adjust([-40, -20, 0, 20, 40]) # or give each its own amount

maya.darken(20).desaturate(0.3).to_cmap()   # chain, then use anywhere
```

<img src="ReadMEFigures/adjust_showcase.png" width=650>

<br>

## Check colour-vision accessibility

`plot_cvd()` simulates how a palette looks to viewers with the three main types of colour-vision deficiency (Machado et al. 2009), so you can check that your groups stay distinguishable:

```python
ltc("maya").plot_cvd()                 # normal + deuteranopia / protanopia / tritanopia
ltc("expevo").plot_cvd(severity=0.6)   # milder simulation
ltc("maya").cvd("deutan")              # or get the simulated colors themselves
```

<img src="ReadMEFigures/cvd_showcase.png" width=650>

<br>

## Features

- 32 hand-crafted palettes, each with a backstory — art, nature, and Booker Prize novels
- Native matplotlib colormaps: after `import pyltc`, use `cmap="ltc.maya"` by name, everywhere
- One function for everything else: `ltc("name")` works wherever matplotlib, seaborn, pandas, or plotly accept colors
- Real colormap objects, discrete or continuous, via `to_cmap()`
- Chainable perceptual adjustments: `darken`, `lighten`, `desaturate`, `adjust`, `reverse`, `interpolate`
- Colour-vision-deficiency simulation and preview
- A computed [accessibility report](https://loukesio.github.io/pyltc/accessibility-report/) for every palette: minimum ΔE under each CVD type, CVD-safe and grayscale-safe flags — also live via `pal.accessibility()`
- Take the palettes anywhere: `to_css()`, `to_json()`, `to_gpl()` (GIMP/Inkscape/Krita), `to_ase()` (Photoshop/Illustrator)
- Colored swatch display in the terminal and in Jupyter notebooks
- Citable: see [`CITATION.cff`](CITATION.cff)

<br>

## Charts made with `pyltc`

_All of these are generated by [`scripts/make_figures.py`](scripts/make_figures.py) — click through for the code._

<p float="left">
  <a href="scripts/make_figures.py"><img src="ReadMEFigures/streamgraph.png" width=54% alt="streamgraph with the reading palette"></a>
  <a href="scripts/make_figures.py"><img src="ReadMEFigures/circular_barplot.png" width=39% alt="circular barplot with the hat palette"></a>
  <br>
  <a href="scripts/make_figures.py"><img src="ReadMEFigures/hexbin_plot.png" width=44% alt="hexbin with the heatmap0 colormap"></a>
  <a href="scripts/make_figures.py"><img src="ReadMEFigures/stacked_bars.png" width=49% alt="stacked bars with the alger palette"></a>
</p>

<br>

## Acknowledgements

`pyltc` is developed and maintained by [Loukas Theodosiou](https://github.com/loukesio) (theodosiou@evolbio.mpg.de). It is a faithful port of the R package [ltc](https://github.com/loukesio/ltc-color-palettes), and its object-oriented design takes cues from [pypalettes](https://github.com/y-sunflower/pypalettes). The CVD simulation uses the matrices of [Machado, Oliveira & Fernandes (2009)](https://doi.org/10.1109/TVCG.2009.113), and the perceptual adjustments mirror the R [colorspace](https://colorspace.r-forge.r-project.org/) package.

<br>

## Roadmap

- [x] All 32 ltc palettes with their backstories
- [x] `Palette` class: sequence behavior, terminal + Jupyter swatch display
- [x] Perceptual adjustments and colour-vision-deficiency tools
- [x] Palettes registered as native matplotlib colormaps (`cmap="ltc.maya"`)
- [x] [Documentation website](https://loukesio.github.io/pyltc/)
- [x] Per-palette [accessibility report](https://loukesio.github.io/pyltc/accessibility-report/) (ΔE under CVD, grayscale safety)
- [x] Export to CSS, JSON, GIMP `.gpl`, and Adobe `.ase`
- [ ] Publish on PyPI
- [ ] Zenodo DOI
- [ ] Python snippets in the interactive palette explorer
