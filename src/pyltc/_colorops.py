"""Color math: conversions, lightness/chroma adjustments, interpolation,
and color-vision-deficiency simulation.

Pure Python, no dependencies. Adjustments run in CIE LCh(ab) so they are
perceptually sensible, mirroring what the R colorspace package does for
darken()/lighten()/desaturate().
"""

import math

# ---------------------------------------------------------------- conversions

def hex_to_rgb(hex_color):
    """'#RRGGBB' -> (r, g, b) in 0..1."""
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    """(r, g, b) in 0..1 -> '#RRGGBB' (clamped)."""
    return "#" + "".join(
        f"{round(max(0.0, min(1.0, c)) * 255):02X}" for c in rgb
    )


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


# D65 reference white
_WHITE = (0.95047, 1.0, 1.08883)


def _rgb_to_xyz(rgb):
    r, g, b = (_srgb_to_linear(c) for c in rgb)
    return (
        0.4124564 * r + 0.3575761 * g + 0.1804375 * b,
        0.2126729 * r + 0.7151522 * g + 0.0721750 * b,
        0.0193339 * r + 0.1191920 * g + 0.9503041 * b,
    )


def _xyz_to_rgb(xyz):
    x, y, z = xyz
    r = 3.2404542 * x - 1.5371385 * y - 0.4985314 * z
    g = -0.9692660 * x + 1.8760108 * y + 0.0415560 * z
    b = 0.0556434 * x - 0.2040259 * y + 1.0572252 * z
    return tuple(_linear_to_srgb(c) for c in (r, g, b))


def _f(t):
    return t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29


def _f_inv(t):
    return t ** 3 if t > 6 / 29 else 3 * (6 / 29) ** 2 * (t - 4 / 29)


def _xyz_to_lab(xyz):
    fx, fy, fz = (_f(c / w) for c, w in zip(xyz, _WHITE))
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def _lab_to_xyz(lab):
    L, a, b = lab
    fy = (L + 16) / 116
    fx = fy + a / 500
    fz = fy - b / 200
    return tuple(w * _f_inv(f) for f, w in zip((fx, fy, fz), _WHITE))


def hex_to_lch(hex_color):
    """'#RRGGBB' -> (L, C, h) in CIE LCh(ab)."""
    L, a, b = _xyz_to_lab(_rgb_to_xyz(hex_to_rgb(hex_color)))
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def lch_to_hex(lch):
    """(L, C, h) -> '#RRGGBB' (gamut-clamped)."""
    L, C, h = lch
    a = C * math.cos(math.radians(h))
    b = C * math.sin(math.radians(h))
    return rgb_to_hex(_xyz_to_rgb(_lab_to_xyz((L, a, b))))


# ---------------------------------------------------------------- adjustments

def darken(hex_color, amount):
    """Darken by amount in [0, 1] (relative reduction of Lab lightness)."""
    L, C, h = hex_to_lch(hex_color)
    return lch_to_hex((L * (1 - amount), C, h))


def lighten(hex_color, amount):
    """Lighten by amount in [0, 1] (relative move of Lab lightness to white)."""
    L, C, h = hex_to_lch(hex_color)
    return lch_to_hex((L + (100 - L) * amount, C, h))


def desaturate(hex_color, amount):
    """Reduce chroma by amount in [0, 1]; 1 gives a pure gray."""
    L, C, h = hex_to_lch(hex_color)
    return lch_to_hex((L, C * (1 - amount), h))


# -------------------------------------------------------------- interpolation

def interpolate(colors, n):
    """n colors evenly sampled along the piecewise-linear sRGB ramp through
    `colors` — the equivalent of R's colorRampPalette(colors)(n)."""
    if n == 1:
        return [colors[0]]
    rgbs = [hex_to_rgb(c) for c in colors]
    out = []
    for i in range(n):
        pos = i * (len(rgbs) - 1) / (n - 1)
        lo = min(int(math.floor(pos)), len(rgbs) - 2)
        t = pos - lo
        c0, c1 = rgbs[lo], rgbs[lo + 1]
        out.append(rgb_to_hex(tuple(a + (b - a) * t for a, b in zip(c0, c1))))
    return out


# ------------------------------------------------- color-vision deficiency

# Machado, Oliveira & Fernandes (2009) dichromacy matrices (severity = 1),
# applied in linear RGB. Milder severities interpolate toward identity.
_CVD_FULL = {
    "deutan": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "protan": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "tritan": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}

_IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def simulate_cvd(hex_color, kind, severity=1.0):
    """Simulate deuteranopia/protanopia/tritanopia ('deutan', 'protan',
    'tritan') at the given severity in [0, 1]."""
    if kind not in _CVD_FULL:
        raise ValueError(f"kind must be one of {sorted(_CVD_FULL)}, got {kind!r}")
    if not 0 <= severity <= 1:
        raise ValueError("severity must be between 0 and 1")
    m = tuple(
        tuple(i + (f - i) * severity for i, f in zip(irow, frow))
        for irow, frow in zip(_IDENTITY, _CVD_FULL[kind])
    )
    rgb = tuple(_srgb_to_linear(c) for c in hex_to_rgb(hex_color))
    sim = tuple(sum(m[r][c] * rgb[c] for c in range(3)) for r in range(3))
    return rgb_to_hex(tuple(_linear_to_srgb(c) for c in sim))


def relative_luminance(hex_color):
    """WCAG-ish luminance in 0..255, used to pick readable label colors."""
    r, g, b = hex_to_rgb(hex_color)
    return (0.299 * r + 0.587 * g + 0.114 * b) * 255


# ------------------------------------------------------------ color distance

def delta_e(hex1, hex2):
    """CIE76 color difference (Euclidean distance in CIELAB).

    Rough perceptual anchors: < 2 imperceptible side by side, ~10 clearly
    distinguishable patches, > 20 obviously different colors.
    """
    lab1 = _xyz_to_lab(_rgb_to_xyz(hex_to_rgb(hex1)))
    lab2 = _xyz_to_lab(_rgb_to_xyz(hex_to_rgb(hex2)))
    return math.dist(lab1, lab2)


def lightness(hex_color):
    """CIELAB lightness L* in [0, 100]."""
    return _xyz_to_lab(_rgb_to_xyz(hex_to_rgb(hex_color)))[0]
