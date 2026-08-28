[![Tests](https://github.com/loukesio/pyltc/actions/workflows/tests.yml/badge.svg)](https://github.com/loukesio/pyltc/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/pyltc.svg)](https://pypi.org/project/pyltc/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

Python port of the R package [`ltc`](https://github.com/loukesio/ltc-color-palettes) —
a collection of artistic and nature-inspired color palettes, each with its own
backstory.

📖 **Palette stories & interactive explorer:** <https://loukesio.github.io/ltc-color-palettes/>

## Install package
Install the package using the following commands <img align="right" src="ReadMEFigures/new_logo_ltc.png" width=400>

```bash
# Install the released version from PyPI
pip install pyltc

# Or, if you want the latest development version from GitHub:
pip install git+https://github.com/loukesio/pyltc.git
```

```python
# and load it
from pyltc import ltc
```

<img src="ReadMEFigures/all_palettes.png" width=800>

## How can I use the `pyltc` package?

### Show all palettes

```python
import pyltc

list(pyltc.palettes)
#> ['paloma', 'maya', 'dora', 'ploen', 'olga', 'mterese', 'gaby',
#>  'franscoise', 'fernande', 'sylvie', 'expevo', 'minou', 'kiss', 'hat',
#>  'reading', 'alger', 'trio1', 'trio2', 'trio3', 'trio4', 'heatmap0',
#>  'pantone23', 'remains', 'midnight', 'lincoln', 'luminaries', 'seafarer',
#>  'shuggie', 'heatmap1', 'heatmap2', 'heatmap3', 'casa_natal']

pyltc.show_all()   # the overview figure above
```

### Choose the palette you like and print it
- choose it using the `ltc` command. What you get back is a `Palette`: it prints
  its colors in the terminal (and shows swatches in Jupyter), and it behaves
  like a plain list of hex codes.

```python
alger = ltc("alger")
alger
#> alger
#> ██  #000000
#> ██  #1A5B5B
#> ██  #ACC8BE
#> ██  #F4AB5C
#> ██  #D1422F
```

- plot it with its backstory:

```python
alger.plot()
```
<img src="ReadMEFigures/alger.png" width=450>

- you can also print the palette you have chosen in a bird-shape, in here we
  are using `pantone23`

```python
ltc("pantone23").bird()
```
<img src="ReadMEFigures/pantone_bird.png" width=350>

### Use a palette directly in matplotlib or seaborn

A `Palette` is a sequence of hex colors, and `to_cmap()` turns it into a real
matplotlib colormap — so it drops into matplotlib, seaborn, pandas, plotly,
anywhere colors are accepted:

```python
import matplotlib.pyplot as plt
import seaborn as sns
from pyltc import ltc

# discrete: pass the palette wherever a list of colors goes
pal = ltc("maya")
plt.bar(["a", "b", "c", "d", "e"], values, color=pal)
sns.boxplot(df, x="cyl", y="mpg", hue="cyl", palette=list(pal))

# continuous: a smooth colormap for heatmaps and hexbins
plt.hexbin(x, y, cmap=ltc("heatmap0").to_cmap())

# categorical colormap / reversed palette
ltc("alger").to_cmap(continuous=False)
ltc("alger").reverse()
```

<p float="left">
  <img src="ReadMEFigures/hexbin_plot.png" width=380>
  <img src="ReadMEFigures/stacked_bars.png" width=420>
</p>

If you need more colors than a palette holds, interpolate it:

```python
ltc("remains", n=10, kind="continuous")   # 10 colors along the ramp
ltc("maya").interpolate(8)                # same thing, method form
```

### Adjust a palette — darken, brighten, or desaturate

Every palette can be tuned without leaving the package, and every adjustment
returns a new `Palette`, so they chain:

```python
maya = ltc("maya")

maya.darken(30)          # darker
maya.lighten(30)         # lighter
maya.desaturate(0.6)     # muted

# tune individual colours (0-based indices), or give each its own amount
maya.darken(25, which=[0, 3])
maya.adjust([-40, -20, 0, 20, 40])

# and combine them
maya.darken(20).desaturate(0.3).plot()
```

<img src="ReadMEFigures/adjust_showcase.png" width=650>

### Check colour-vision accessibility

`plot_cvd()` simulates how a palette looks to viewers with the three main types
of colour-vision deficiency, so you can check that the colours stay distinct:

```python
ltc("maya").plot_cvd()                    # normal + deuteranopia / protanopia / tritanopia
ltc("expevo").plot_cvd(severity=0.6)      # milder simulation

ltc("maya").cvd("deutan")                 # or get the simulated colors themselves
```

<img src="ReadMEFigures/cvd_showcase.png" width=650>

### The story behind a palette

```python
pyltc.info("minou")
#> {'palette_name': 'minou', 'bio': "Minou was Picasso's favorite cat", 'n_colors': 6}

pyltc.info()   # all of them
```

## Contributions

The `pyltc` package is developed and maintained by Loukas Theodosiou
(theodosiou@evolbio.mpg.de). It is a faithful port of the R package
[`ltc`](https://github.com/loukesio/ltc-color-palettes), whose palettes draw
inspiration from the drawings and life of Pablo Picasso, from nature, and from
Booker Prize novels. The object-oriented design takes cues from
[pypalettes](https://github.com/y-sunflower/pypalettes).

## Roadmap

- [x] All 32 ltc palettes with their backstories
- [x] `Palette` class: sequence behavior, terminal + Jupyter swatch display
- [x] Perceptual adjustments (`darken`, `lighten`, `desaturate`, `adjust`)
- [x] Colour-vision-deficiency simulation and preview
- [x] matplotlib colormaps (`to_cmap`), swatch / bird / CVD plots
- [ ] Publish on PyPI
- [ ] Documentation website
