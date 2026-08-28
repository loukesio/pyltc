# pyltc

A collection of **32** artistic and nature-inspired color palettes for Python — each with its own backstory, all one line of code away.

![The pyltc palettes](https://raw.githubusercontent.com/loukesio/pyltc/main/ReadMEFigures/pyltc.gif)

The palettes draw inspiration from the drawings and life of Pablo Picasso, from nature, and from Booker Prize novels. `pyltc` is the official Python port of the R package [ltc](https://github.com/loukesio/ltc-color-palettes).

## Install

```bash
pip install pyltc
```

## Two ways to use it

**By name, anywhere.** Importing `pyltc` registers every palette in matplotlib's colormap registry, so `"ltc.<name>"` works wherever a cmap is accepted:

```python
import pyltc

plt.imshow(data, cmap="ltc.heatmap0")
sns.heatmap(df, cmap="ltc.maya_r")     # _r reverses any palette
```

**As a `Palette` object**, when you want the colors themselves — with chainable perceptual adjustments:

```python
from pyltc import ltc

pal = ltc("maya")
plt.bar(x, y, color=pal)
pal.darken(20).desaturate(0.3).plot()
```

## Where next

- [Getting started](getting-started.md) — the full tour in five minutes
- [The palettes](palettes.md) — every palette with its story
- [Accessibility](accessibility.md) — check palettes under colour-vision deficiency
- [Interactive palette explorer](https://loukesio.github.io/ltc-color-palettes/palette-explorer.html) — browse and tweak the palettes in your browser
