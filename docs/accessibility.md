# Accessibility

Around 1 in 12 men and 1 in 200 women have some form of colour-vision deficiency (CVD). A palette that looks distinct to you may collapse into near-identical colors for them — `pyltc` lets you check before you publish a figure.

## Preview a palette under CVD

`plot_cvd()` shows a palette as seen with normal vision and the three main deficiencies — deuteranopia (green-weak, the most common), protanopia (red-weak), and tritanopia (blue-weak):

```python
from pyltc import ltc

ltc("maya").plot_cvd()
ltc("expevo").plot_cvd(severity=0.6)   # milder, anomalous-trichromacy simulation
```

![CVD simulation of the maya palette](https://raw.githubusercontent.com/loukesio/pyltc/main/ReadMEFigures/cvd_showcase.png){ width=650 }

## Get the simulated colors

`cvd()` returns the simulated palette itself, so you can compute with it or plot with it directly:

```python
ltc("maya").cvd("deutan")            # deuteranopia at full severity
ltc("maya").cvd("protan", 0.5)       # protanopia, half severity
```

## How the simulation works

The simulation uses the physiologically-based matrices of [Machado, Oliveira & Fernandes (2009)](https://doi.org/10.1109/TVCG.2009.113), applied in linear RGB — the same model used by the R [colorspace](https://colorspace.r-forge.r-project.org/) package. Severities below 1 interpolate toward normal vision.

## Scores for every palette

The [accessibility report](accessibility-report.md) tabulates, for all 32 palettes, the minimum pairwise &Delta;E under each vision type plus CVD-safe and grayscale-safe flags — computed directly from the package data. Get the same numbers in code:

```python
from pyltc import ltc

ltc("trio3").accessibility()
#> {'min_delta_e': {'normal': 59.5, 'deutan': 48.8, 'protan': 51.5, 'tritan': 16.2},
#>  'cvd_safe': True, 'min_delta_l': 0.8, 'grayscale_safe': False}
```
