import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

from pyltc import Palette, info, ltc, palettes, show_all
from pyltc._colorops import hex_to_lch, interpolate, simulate_cvd
from pyltc._data import PALETTES


# ---------------------------------------------------------------- ltc() core

def test_all_palettes_present():
    assert len(palettes) == 32
    assert "maya" in palettes and "casa_natal" in palettes


def test_every_palette_has_valid_hex_and_story():
    for name, (colors, story) in PALETTES.items():
        assert story, name
        for c in colors:
            assert c.startswith("#") and len(c) == 7, (name, c)
            int(c[1:], 16)


def test_ltc_returns_palette():
    pal = ltc("maya")
    assert isinstance(pal, Palette)
    assert pal.name == "maya"
    assert list(pal) == ["#3d5a80", "#98c1d9", "#e0fbfc", "#ee6c4d", "#293241"]
    assert pal.story.startswith("Daughter of Marie-Therese")


def test_ltc_subset():
    assert len(ltc("maya", n=3)) == 3
    assert ltc("maya", n=3).colors == ltc("maya").colors[:3]


def test_ltc_too_many_discrete_colors_raises():
    with pytest.raises(ValueError, match="greater than what palette"):
        ltc("trio1", n=10)


def test_ltc_unknown_palette_raises():
    with pytest.raises(KeyError, match="not found"):
        ltc("nope")


def test_ltc_continuous_interpolates():
    pal = ltc("remains", n=10, kind="continuous")
    assert len(pal) == 10
    assert pal[0] == "#69326E"
    assert pal[-1] == "#EED455"


def test_ltc_bad_kind_raises():
    with pytest.raises(ValueError):
        ltc("maya", kind="nope")


# ---------------------------------------------------------- sequence behavior

def test_palette_is_sequence():
    pal = ltc("dora")
    assert len(pal) == 5
    assert pal[0] == "#52777A"
    assert "#C02942" in pal
    assert isinstance(pal[1:3], Palette)
    assert pal == list(pal)


def test_reverse():
    pal = ltc("maya")
    assert pal.reverse().colors == list(reversed(pal.colors))


def test_repr_contains_name_and_colors():
    r = repr(ltc("alger"))
    assert "alger" in r
    assert "#000000" in r


def test_repr_html():
    html = ltc("alger")._repr_html_()
    assert "alger" in html and "#F4AB5C" in html


# ------------------------------------------------------------------ adjust

def test_darken_reduces_lightness():
    pal = ltc("maya")
    darker = pal.darken(30)
    for before, after in zip(pal, darker):
        assert hex_to_lch(after)[0] < hex_to_lch(before)[0]


def test_lighten_increases_lightness():
    pal = ltc("alger")
    lighter = pal.lighten(30)
    # skip pure black, whose Lab lightness is 0 and clamps
    for before, after in list(zip(pal, lighter))[1:]:
        assert hex_to_lch(after)[0] > hex_to_lch(before)[0]


def test_adjust_which_only_touches_selected():
    pal = ltc("remains")
    adj = pal.darken(25, which=[1, 3])
    assert adj[0] == pal[0] and adj[2] == pal[2]
    assert adj[1] != pal[1] and adj[3] != pal[3]


def test_adjust_per_color_amounts():
    pal = ltc("remains")
    adj = pal.adjust([-30, 0, 40, 0])
    assert adj[1] == pal[1] and adj[3] == pal[3]
    assert hex_to_lch(adj[0])[0] < hex_to_lch(pal[0])[0]
    assert hex_to_lch(adj[2])[0] > hex_to_lch(pal[2])[0]


def test_adjust_wrong_length_raises():
    with pytest.raises(ValueError, match="one amount per color"):
        ltc("remains").adjust([1, 2])


def test_adjust_out_of_range_raises():
    with pytest.raises(ValueError, match="between -100 and 100"):
        ltc("maya").adjust(150)


def test_desaturate_full_gives_gray():
    gray = ltc("kiss").desaturate(1.0)
    for c in gray:
        _, chroma, _ = hex_to_lch(c)
        assert chroma < 3  # essentially achromatic


def test_desaturate_out_of_range_raises():
    with pytest.raises(ValueError):
        ltc("kiss").desaturate(1.5)


# ------------------------------------------------------------------- cvd

def test_cvd_returns_palette_of_same_length():
    pal = ltc("dora")
    for kind in ("deutan", "protan", "tritan"):
        sim = pal.cvd(kind)
        assert len(sim) == len(pal)
        assert sim.colors != pal.colors


def test_cvd_zero_severity_is_identity():
    assert simulate_cvd("#C02942", "deutan", 0).upper() == "#C02942"


def test_cvd_bad_args():
    with pytest.raises(ValueError):
        simulate_cvd("#C02942", "weird")
    with pytest.raises(ValueError):
        simulate_cvd("#C02942", "deutan", 2)


# ------------------------------------------------------------ interpolation

def test_interpolate_endpoints_preserved():
    out = interpolate(["#000000", "#FFFFFF"], 5)
    assert out[0] == "#000000"
    assert out[-1] == "#FFFFFF"
    assert out[2] == "#808080"


# --------------------------------------------------------------- matplotlib

def test_to_cmap_continuous_and_listed():
    from matplotlib.colors import LinearSegmentedColormap, ListedColormap

    pal = ltc("heatmap0")
    assert isinstance(pal.to_cmap(), LinearSegmentedColormap)
    listed = pal.to_cmap(continuous=False)
    assert isinstance(listed, ListedColormap)
    assert listed.N == len(pal)


def test_plots_render():
    pal = ltc("paloma")
    pal.plot()
    pal.plot_cvd()
    show_all()
    plt.close("all")


# --------------------------------------------------------------------- info

def test_info():
    rows = info()
    assert len(rows) == 32
    assert info("minou")["bio"] == "Minou was Picasso's favorite cat"


# ------------------------------------------------------- cmap registration

def test_palettes_registered_in_matplotlib():
    for name in palettes:
        cmap = plt.get_cmap(f"ltc.{name}")
        assert cmap.N == 256


def test_registered_reversed_cmap():
    import matplotlib.colors as mcolors

    fwd = plt.get_cmap("ltc.maya")
    rev = plt.get_cmap("ltc.maya_r")
    assert mcolors.to_hex(fwd(0.0)) == mcolors.to_hex(rev(1.0))
    assert mcolors.to_hex(fwd(0.0)).lower() == "#3d5a80"


def test_reimport_does_not_raise():
    from pyltc import register_matplotlib_cmaps

    register_matplotlib_cmaps()
    register_matplotlib_cmaps()


# ----------------------------------------------------------- accessibility

def test_delta_e_basics():
    from pyltc._colorops import delta_e

    assert delta_e("#FF0000", "#FF0000") == 0
    assert delta_e("#000000", "#FFFFFF") == pytest.approx(100.0)
    assert delta_e("#FF0000", "#0000FF") == pytest.approx(
        delta_e("#0000FF", "#FF0000"))


def test_accessibility_scores_shape():
    scores = ltc("maya").accessibility()
    assert set(scores["min_delta_e"]) == {"normal", "deutan", "protan", "tritan"}
    assert all(v > 0 for v in scores["min_delta_e"].values())
    assert isinstance(scores["cvd_safe"], bool)
    assert isinstance(scores["grayscale_safe"], bool)


def test_accessibility_okabe_ito_trio_is_cvd_safe():
    # trio3 is drawn from the Okabe-Ito colorblind-safe palette
    assert ltc("trio3").accessibility()["cvd_safe"]


def test_accessibility_report_covers_all_palettes():
    from pyltc import accessibility_report

    report = accessibility_report()
    assert len(report) == 32
    assert {"palette_name", "n_colors", "min_delta_e", "cvd_safe"} <= set(report[0])


def test_accessibility_needs_two_colors():
    with pytest.raises(ValueError):
        Palette(["#000000"]).accessibility()


# ----------------------------------------------------------------- exports

def test_to_css():
    css = ltc("maya").to_css()
    assert "--ltc-maya-1: #3d5a80;" in css
    assert css.startswith(":root {")


def test_to_json_roundtrip():
    import json

    data = json.loads(ltc("minou").to_json())
    assert data["name"] == "minou"
    assert data["colors"][0] == "#00798C"
    assert "cat" in data["story"]


def test_to_gpl():
    gpl = ltc("alger").to_gpl()
    assert gpl.startswith("GIMP Palette\nName: ltc-alger")
    assert "  0   0   0\t#000000" in gpl


def test_to_ase_structure():
    import struct

    ase = ltc("maya").to_ase()
    assert ase[:4] == b"ASEF"
    major, minor, count = struct.unpack(">HHI", ase[4:12])
    assert (major, minor) == (1, 0)
    assert count == 5
    # first block is a color entry
    assert struct.unpack(">H", ase[12:14])[0] == 0x0001
