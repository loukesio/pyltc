# Getting started

## Installation

```bash
pip install pyltc
```

Or the development version:

```bash
pip install git+https://github.com/loukesio/pyltc.git
```

## Load a palette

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

A `Palette` prints colored swatches in the terminal and in Jupyter, and behaves like a plain list of hex strings — pass it anywhere a list of colors goes:

```python
import matplotlib.pyplot as plt

pal = ltc("maya")
plt.bar(["a", "b", "c", "d", "e"], [3, 7, 2, 5, 4], color=pal)
```

Take fewer colors, or interpolate to more:

```python
ltc("maya", n=3)                        # first 3 colors
ltc("remains", n=10, kind="continuous") # 10 colors along the ramp
```

## Use palettes by name in matplotlib

Importing `pyltc` registers all palettes as native matplotlib colormaps, following the convention of cmocean and cmcrameri:

```python
import pyltc

plt.imshow(Z, cmap="ltc.heatmap0")
plt.scatter(x, y, c=z, cmap="ltc.maya_r")   # reversed variant
```

![Continuous colormap example](https://raw.githubusercontent.com/loukesio/pyltc/main/ReadMEFigures/smooth_heatmap.png){ width=460 }

For an explicit colormap object, use `to_cmap()`:

```python
ltc("heatmap0").to_cmap()                  # smooth LinearSegmentedColormap
ltc("alger").to_cmap(continuous=False)     # categorical ListedColormap
```

## Customize a palette

Every adjustment is perceptual (CIE LCh) and returns a **new** `Palette`, so calls chain and nothing mutates:

```python
maya = ltc("maya")

maya.darken(30)                     # darker
maya.lighten(30)                    # lighter
maya.desaturate(0.6)                # muted
maya.reverse()                      # reversed order
maya.interpolate(12)                # 12 colors along the ramp

maya.darken(25, which=[0, 3])       # tune individual colors (0-based)
maya.adjust([-40, -20, 0, 20, 40])  # or give each its own amount

maya.darken(20).desaturate(0.3).to_cmap()   # chain, then use anywhere
```

![Adjustment showcase](https://raw.githubusercontent.com/loukesio/pyltc/main/ReadMEFigures/adjust_showcase.png){ width=650 }

## The story behind a palette

```python
import pyltc

pyltc.info("minou")
#> {'palette_name': 'minou', 'bio': "Minou was Picasso's favorite cat", 'n_colors': 6}

ltc("alger").plot()   # swatches + backstory
pyltc.show_all()      # the whole collection at once
```
