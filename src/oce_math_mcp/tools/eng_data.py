"""eng_calc: operations added to the drawers of signals, optics, codes, statistics, optimization, finance and chemistry
(D165).

Kalman filter in matrix form with the Joseph update; fusion by inverse variance; amplitude spectrum with windows;
pinhole camera with radial distortion; stereo depth; colour through CIE XYZ (sRGB, D65) and the difference CIEDE2000;
storage arrays; IPv4 networks; delay of a link; truth tables with the minimal sum of products of Quine and McCluskey;
Markov chains; interpolation; matrix games by linear programming; portfolios, scenarios with a fixed seed, value of a
property and of a company; titration from the charge balance; McCabe-Thiele; ideal reactors; chemical equilibrium.
"""

from __future__ import annotations

import ipaddress
import math
import re
from collections.abc import Callable
from typing import Any

import numpy as np

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, integer, need, qty
from .eng_design import number, op, sentence, share, table
from .eng_llm import _bad, _count, _opt
from .eng_quant import _vector


def _matrix(
    p: dict[str, Any], key: str, shape: tuple[int | None, int | None] = (None, None)
) -> np.ndarray:
    raw = p.get(key)
    if isinstance(raw, int | float) and not isinstance(raw, bool):
        raw = [[raw]]
    if (
        not isinstance(raw, list)
        or not raw
        or not all(
            isinstance(r, list) and len(r) == len(raw[0]) >= 1
            for r in raw
            if isinstance(raw[0], list)
        )
        or not isinstance(raw[0], list)
    ):
        raise _bad(f"params.{key}: a matrix, as [[1, 0.1], [0, 1]].")
    m = np.array([[need({key: v}, key, None, positive=False) for v in r] for r in raw])
    if any(w is not None and w != h for w, h in zip(shape, m.shape, strict=True)) or m.size > 2500:
        raise _bad(
            f"params.{key}: {m.shape[0]} x {m.shape[1]}, but {shape[0] or 'n'} x {shape[1] or 'n'} is needed."
        )
    return m


def _root(f: Callable[[float], float], lo: float, hi: float) -> float:
    """Bisection for a function with f(lo) and f(hi) of opposite signs."""
    up = f(hi) > 0
    for _ in range(200):
        mid = (lo + hi) / 2
        if (f(mid) > 0) == up:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


# ------------------------------------------------------------------ signals


@op("kalman_filter", ("F", "H", "Q", "R", "x0", "P0", "measurements", "B", "u"))
def _kalman(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = _matrix(p, "F")
    n = len(f)
    if f.shape != (n, n):
        raise _bad("params.F is square.")
    h = _matrix(p, "H", (None, n))
    m = len(h)
    q, r = _matrix(p, "Q", (n, n)), _matrix(p, "R", (m, m))
    x = np.array(_vector(p, "x0")) if p.get("x0") is not None else np.zeros(n)
    cov = _matrix(p, "P0", (n, n)) if p.get("P0") is not None else np.eye(n)
    if len(x) != n:
        raise _bad(f"params.x0 needs {n} values.")
    for name, c in (("Q", q), ("R", r), ("P0", cov)):
        if not np.allclose(c, c.T) or np.min(np.linalg.eigvalsh(c)) < -1e-12 * max(
            1.0, float(np.abs(c).max())
        ):
            raise _bad(
                f"params.{name} is a covariance: symmetric and without negative eigenvalues."
            )
    raw = p.get("measurements")
    if not isinstance(raw, list) or not 1 <= len(raw) <= 5000:
        raise _bad(
            "params.measurements: a value (or a list) at every step, null when it is missing."
        )
    push = np.zeros(n)
    if p.get("B") is not None:
        push = _matrix(p, "B", (n, None)) @ np.array(_vector(p, "u"))
    rows, gain, odd = [], np.zeros((n, m)), 0
    for z in raw:
        x, cov = f @ x + push, f @ cov @ f.T + q
        if z is not None:
            y = np.array(
                _vector({"measurements": z if isinstance(z, list) else [z]}, "measurements")
            )
            if len(y) != m:
                raise _bad(f"Every measurement needs {m} value(s).")
            s = h @ cov @ h.T + r
            if np.linalg.matrix_rank(s) < m:
                raise _bad("The covariance of the innovation is singular: R cannot be zero here.")
            gain = np.linalg.solve(s.T, (cov @ h.T).T).T
            e = y - h @ x
            odd += float(e @ np.linalg.solve(s, e)) > 9 * m
            x = x + gain @ e
            a = np.eye(n) - gain @ h
            cov = a @ cov @ a.T + gain @ r @ gain.T
        rows.append(x.tolist())
    ctx.formula = (
        "predict x = F x + B u, P = F P F' + Q; update K = P H' (H P H' + R)^-1, x = x + K (z - H x), P "
        "= (I - K H) P (I - K H)' + K R K'"
    )
    ctx.formatted = (
        f"After {len(raw)} steps x = [{', '.join(fmt_sig(float(v)) for v in x)}], standard deviations "
        f"[{', '.join(fmt_sig(float(math.sqrt(max(v, 0.0)))) for v in np.diag(cov))}]."
    )
    if odd:
        ctx.warn(
            f"{odd} measurement(s) more than about 3 sigma from the prediction: outliers, or Q and R too small."
        )
    return {
        "states": rows,
        "state": x.tolist(),
        "covariance": cov.tolist(),
        "gain": gain.tolist(),
        "outliers": odd,
    }


@op("sensor_fusion", ("values", "deviations", "mode", "tau", "dt", "rates", "references", "start"))
def _fusion(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if choice(p, "mode", ("weighted", "complementary"), "weighted") == "weighted":
        x, s = _vector(p, "values"), _vector(p, "deviations")
        if len(x) != len(s) or np.min(s) <= 0:
            raise _bad("params.values and deviations: the same number, deviations above 0.")
        w = 1 / s**2
        w /= w.sum()
        mean, dev = float(w @ x), float(1 / math.sqrt(np.sum(1 / s**2)))
        chi = float(np.sum(((x - mean) / s) ** 2))
        ctx.formula = "weights 1/s^2; s = 1 / sqrt(sum(1/s_i^2)); chi2 = sum(((x - mean)/s)^2)"
        ctx.formatted = f"Fused value {fmt_sig(mean, 6)}, standard deviation {fmt_sig(dev)}."
        if len(x) > 1 and chi > 3 * (len(x) - 1):
            ctx.warn(
                "The sensors disagree more than their deviations allow: one is wrong, or the deviations are too small."
            )
        return {"value": mean, "deviation": dev, "weights": w.tolist(), "chi_square": chi}
    rate, ref = _vector(p, "rates"), _vector(p, "references")
    if len(rate) != len(ref):
        raise _bad("params.rates (gyroscope) and references (accelerometer): the same number.")
    dt, tau = need(p, "dt", "time"), need(p, "tau", "time")
    a = tau / (tau + dt)
    y = qty(p, "start", None, positive=False, default=float(ref[0])) or 0.0
    out = []
    for g, r in zip(rate, ref, strict=True):
        y = a * (y + float(g) * dt) + (1 - a) * float(r)
        out.append(y)
    ctx.formula = "y = a (y + rate dt) + (1 - a) reference, a = tau / (tau + dt)"
    ctx.formatted = f"Last value {fmt_sig(y, 6)} (a = {fmt_sig(a, 4)})."
    return {"values": out, "value": y, "weight": a}


@op("spectrum", ("samples", "fs", "window", "peaks"))
def _spectrum(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    x, fs = _vector(p, "samples", 20_000), need(p, "fs", "frequency")
    n = len(x)
    if n < 8:
        raise _bad("params.samples: at least 8.")
    kind = choice(p, "window", ("hann", "rectangular", "flattop"), "hann")
    k = 2 * math.pi * np.arange(n) / n
    c = {
        "rectangular": (1.0,),
        "hann": (0.5, -0.5),
        "flattop": (0.21557895, -0.41663158, 0.277263158, -0.083578947, 0.006947368),
    }[kind]
    w = np.sum([a * np.cos(i * k) for i, a in enumerate(c)], axis=0)
    mean = float(x.mean())
    amp = np.abs(np.fft.rfft((x - mean) * w)) / w.sum() * 2
    if n % 2 == 0:
        amp[-1] /= 2
    f = np.fft.rfftfreq(n, 1 / fs)
    top = [
        i
        for i in range(1, len(amp))
        if amp[i] >= amp[i - 1] and (i == len(amp) - 1 or amp[i] > amp[i + 1])
    ]
    top = sorted(top, key=lambda i: -amp[i])[: min(_count(p, "peaks", 5), 50)]
    rows = [
        [float(f[i]), float(amp[i])] for i in top if amp[i] > 1e-12 * max(1e-300, float(amp.max()))
    ]
    rms = float(np.sqrt(np.mean((x - mean) ** 2)))
    ctx.units = {"resolution": "Hz"}
    ctx.formula = "amplitude = 2 |FFT(x w)| / sum(w), after removing the mean"
    ctx.formatted = (
        "Peaks: "
        + (", ".join(f"{fmt_sig(a)} Hz with amplitude {fmt_sig(b)}" for a, b in rows) or "none")
        + f"; mean {fmt_sig(mean)}, rms {fmt_sig(rms)}."
    )
    ctx.warn(
        f"Lines are {fmt_sig(fs / n)} Hz apart; anything above {fmt_sig(fs / 2)} Hz was folded back by the sampling."
    )
    return {"peaks": rows, "mean": mean, "rms": rms, "resolution": fs / n}


# ------------------------------------------------------------------ cameras and colours


@op(
    "camera_view",
    (
        "sensor_width",
        "pixels",
        "focal_length",
        "distance",
        "field_width",
        "f_number",
        "pixel_size",
        "smallest_detail",
        "pixels_per_detail",
        "speed",
        "blur_pixels",
    ),
)
def _camera(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    s, n = need(p, "sensor_width", "length"), _count(p, "pixels")
    d = need(p, "distance", "length")
    if p.get("focal_length") is not None:
        f = need(p, "focal_length", "length")
        if f >= d:
            raise _bad("params.distance must be larger than the focal length.")
        field = s * (d - f) / f
    else:
        field = need(p, "field_width", "length")
        f = d * s / (field + s)
    px = field / n
    out: dict[str, Any] = {
        "focal_length": f,
        "field_width": field,
        "angle_deg": 2 * math.degrees(math.atan(s / (2 * f))),
        "magnification": s / field,
        "object_pixel": px,
    }
    text = (
        f"Field {fmt_sig(field * 1e3)} mm wide with a lens of {fmt_sig(f * 1e3)} mm; one pixel is "
        f"{fmt_sig(px * 1e3, 4)} mm on the object"
    )
    if p.get("smallest_detail") is not None:
        k = number(p, "pixels_per_detail", None, 3.0)
        out["pixels_needed"] = math.ceil(field / need(p, "smallest_detail", "length") * k - 1e-9)
        out["enough"] = n >= out["pixels_needed"]
        text += f"; the detail needs {out['pixels_needed']} pixels across" + (
            "" if out["enough"] else ": NOT enough"
        )
    if p.get("f_number") is not None:
        c, a = number(p, "pixel_size", "length", s / n), need(p, "f_number", None)
        h = f * f / (a * c) + f
        near, far = d * (h - f) / (h + d - 2 * f), d * (h - f) / (h - d) if d < h else None
        out |= {"hyperfocal": h, "near_limit": near, "far_limit": far}
        text += f"; sharp from {fmt_sig(near)} m to {fmt_sig(far) + ' m' if far else 'infinity'}"
    if p.get("speed") is not None:
        out["longest_exposure"] = (
            number(p, "blur_pixels", None, 1.0) * px / need(p, "speed", "velocity")
        )
        text += f"; exposure up to {fmt_sig(out['longest_exposure'] * 1e3)} ms"
    ctx.units = {
        "focal_length": "m",
        "field_width": "m",
        "object_pixel": "m",
        "hyperfocal": "m",
        "near_limit": "m",
        "far_limit": "m",
        "longest_exposure": "s",
    }
    ctx.formula = (
        "field = sensor (d - f) / f; pixel on the object = field / pixels; hyperfocal H = f^2/(N c) + "
        "f, sharp from d (H - f)/(H + d - 2 f) to d (H - f)/(H - d)"
    )
    ctx.formatted = text + "."
    return out


@op(
    "camera_project",
    ("fx", "fy", "cx", "cy", "k1", "k2", "points", "pixels", "rotation", "translation", "depth"),
)
def _project(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fx = need(p, "fx", None)
    fy, cx, cy = (
        number(p, "fy", None, fx),
        need(p, "cx", None, positive=False),
        need(p, "cy", None, positive=False),
    )
    k1, k2 = (qty(p, k, None, positive=False, default=0.0) or 0.0 for k in ("k1", "k2"))
    r = _matrix(p, "rotation", (3, 3)) if p.get("rotation") is not None else np.eye(3)
    t = np.array(_vector(p, "translation")) if p.get("translation") is not None else np.zeros(3)
    if len(t) != 3 or not np.allclose(r @ r.T, np.eye(3), atol=1e-6):
        raise _bad("params.rotation is an orthogonal 3 x 3 matrix, translation has 3 values.")
    ctx.formula = "camera = R X + t; x = X/Z, y = Y/Z; distorted x (1 + k1 r^2 + k2 r^4); u = fx x + cx, v = fy y + cy"
    if p.get("points") is not None:
        pts = (
            np.array([[need({"p": c}, "p", None, positive=False) for c in q] for q in p["points"]])
            if isinstance(p["points"], list)
            and all(isinstance(q, list) and len(q) == 3 for q in p["points"])
            else None
        )
        if pts is None or not len(pts):
            raise _bad("params.points: [[X, Y, Z], ...].")
        cam = pts @ r.T + t
        if np.min(cam[:, 2]) <= 0:
            raise _bad("A point is behind the camera (Z <= 0).")
        x, y = cam[:, 0] / cam[:, 2], cam[:, 1] / cam[:, 2]
        g = 1 + k1 * (x * x + y * y) + k2 * (x * x + y * y) ** 2
        uv = np.stack([fx * x * g + cx, fy * y * g + cy], 1).tolist()
        ctx.formatted = (
            "Pixels: " + "; ".join(f"({fmt_sig(a, 6)}, {fmt_sig(b, 6)})" for a, b in uv[:10]) + "."
        )
        return {"pixels": uv, "depths": cam[:, 2].tolist()}
    raw, z = p.get("pixels"), number(p, "depth", None, 1.0)
    if (
        not isinstance(raw, list)
        or not all(isinstance(q, list) and len(q) == 2 for q in raw)
        or not raw
    ):
        raise _bad("Give points ([[X, Y, Z], ...]) or pixels ([[u, v], ...]) with depth.")
    out = []
    for q in raw:
        u, v = (need({"p": c}, "p", None, positive=False) for c in q)
        xd, yd = (u - cx) / fx, (v - cy) / fy
        x, y = xd, yd
        for _ in range(100):
            g = 1 + k1 * (x * x + y * y) + k2 * (x * x + y * y) ** 2
            x, y = xd / g, yd / g
        g = 1 + k1 * (x * x + y * y) + k2 * (x * x + y * y) ** 2
        if not math.isfinite(x) or abs(x * g - xd) + abs(y * g - yd) > 1e-9:
            raise ToolError("MATH_ERROR", "The distortion cannot be inverted at this pixel.")
        out.append((r.T @ (np.array([x * z, y * z, z]) - t)).tolist())
    ctx.formatted = (
        "Points: "
        + "; ".join("(" + ", ".join(fmt_sig(c, 6) for c in q) + ")" for q in out[:10])
        + "."
    )
    return {"points": out}


@op("stereo_depth", ("focal_pixels", "baseline", "disparity", "depth", "disparity_error"))
def _stereo(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    fb = need(p, "focal_pixels", None) * need(p, "baseline", "length")
    z = (
        fb / need(p, "disparity", None)
        if p.get("disparity") is not None
        else need(p, "depth", "length")
    )
    e = z * z / fb * number(p, "disparity_error", None, 0.25)
    ctx.units = {"depth": "m", "depth_error": "m"}
    ctx.formula = "Z = f B / d; dZ = Z^2 / (f B) x error of the disparity"
    ctx.formatted = f"Depth {fmt_sig(z)} m (disparity {fmt_sig(fb / z)} pixels), error about {fmt_sig(e * 1e3)} mm."
    return {"depth": z, "disparity": fb / z, "depth_error": e}


_XYZ = np.array(
    [
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ]
)
_WHITE = _XYZ.sum(1)


def _to_xyz(space: str, v: list[float]) -> np.ndarray:
    if space == "rgb":
        c = np.array(v) / 255
        return _XYZ @ np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    if space == "xyz":
        return np.array(v)
    fy = (v[0] + 16) / 116
    f = np.array([fy + v[1] / 500, fy, fy - v[2] / 200])
    return np.where(f > 6 / 29, f**3, 3 * (6 / 29) ** 2 * (f - 4 / 29)) * _WHITE


def _lab(xyz: np.ndarray) -> np.ndarray:
    t = xyz / _WHITE
    f = np.where(t > (6 / 29) ** 3, np.cbrt(t), t / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def _de2000(a: np.ndarray, b: np.ndarray) -> float:
    (l1, a1, b1), (l2, a2, b2) = a, b
    cm = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = 0.5 * (1 - math.sqrt(cm**7 / (cm**7 + 25**7)))
    a1, a2 = a1 * (1 + g), a2 * (1 + g)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1, h2 = (
        math.degrees(math.atan2(y, x)) % 360 if x or y else 0.0 for x, y in ((a1, b1), (a2, b2))
    )
    dh = 0.0 if c1 * c2 == 0 else (h2 - h1 + 180) % 360 - 180
    if c1 * c2 and h2 - h1 == 180:
        dh = 180.0
    dl, dc, dhh = l2 - l1, c2 - c1, 2 * math.sqrt(c1 * c2) * math.sin(math.radians(dh / 2))
    lm, cm = (l1 + l2) / 2, (c1 + c2) / 2
    hm = (
        h1 + h2
        if c1 * c2 == 0
        else (h1 + h2) / 2
        if abs(h1 - h2) <= 180
        else ((h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2)
    )
    t = (
        1
        - 0.17 * math.cos(math.radians(hm - 30))
        + 0.24 * math.cos(math.radians(2 * hm))
        + 0.32 * math.cos(math.radians(3 * hm + 6))
        - 0.2 * math.cos(math.radians(4 * hm - 63))
    )
    sl, sc, sh = (
        1 + 0.015 * (lm - 50) ** 2 / math.sqrt(20 + (lm - 50) ** 2),
        1 + 0.045 * cm,
        1 + 0.015 * cm * t,
    )
    rt = (
        -2
        * math.sqrt(cm**7 / (cm**7 + 25**7))
        * math.sin(math.radians(60 * math.exp(-(((hm - 275) / 25) ** 2))))
    )
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhh / sh) ** 2 + rt * dc / sc * dhh / sh)


@op("color_convert", ("hex", "rgb", "lab", "xyz", "compare"))
def _color(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    def read(q: Any) -> np.ndarray:
        given = [
            k for k in ("hex", "rgb", "lab", "xyz") if isinstance(q, dict) and q.get(k) is not None
        ]
        if len(given) != 1:
            raise _bad(
                'Give one of hex ("#1E90FF"), rgb ([30, 144, 255]), lab, xyz (white Y = 1).',
                '{"hex": "#1E90FF", "compare": {"rgb": [30, 140, 250]}}',
            )
        k = given[0]
        if k == "hex":
            m = re.fullmatch(r"#?([0-9a-fA-F]{6})", str(q["hex"]))
            if not m:
                raise _bad("params.hex: six digits, as #1E90FF.")
            return _to_xyz("rgb", [int(m[1][i : i + 2], 16) for i in (0, 2, 4)])
        v = [float(x) for x in _vector(q, k)]
        if len(v) != 3 or (k == "rgb" and not all(0 <= x <= 255 for x in v)):
            raise _bad(f"params.{k}: three values" + (" from 0 to 255." if k == "rgb" else "."))
        return _to_xyz(k, v)

    xyz = read({k: v for k, v in p.items() if k != "compare"})
    lab = _lab(xyz)
    lin = np.linalg.solve(_XYZ, xyz)
    inside = bool(np.all(lin > -1e-4) and np.all(lin < 1 + 1e-4))
    c = np.clip(lin, 0, 1)
    rgb = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055) * 255
    whole = [round(float(v)) for v in rgb]
    text = "#" + "".join(f"{v:02X}" for v in whole)
    mx, mn = max(rgb) / 255, min(rgb) / 255
    r, g, b = (float(v) / 255 for v in rgb)
    d = float(mx - mn)
    hue = (
        0.0
        if d == 0
        else 60
        * (((g - b) / d) % 6 if mx == r else (b - r) / d + 2 if mx == g else (r - g) / d + 4)
    )
    out: dict[str, Any] = {
        "hex": text,
        "rgb": whole,
        "hsv": [hue, d / float(mx) if mx else 0.0, float(mx)],
        "xyz": xyz.tolist(),
        "lab": lab.tolist(),
        "lch": [
            float(lab[0]),
            math.hypot(lab[1], lab[2]),
            math.degrees(math.atan2(lab[2], lab[1])) % 360,
        ],
        "in_srgb": inside,
    }
    line = f"{text}, rgb {whole}, Lab [{', '.join(fmt_sig(float(v), 4) for v in lab)}]"
    if not inside:
        ctx.warn("Outside the sRGB range: the rgb shown is the nearest clipped colour.")
    if p.get("compare") is not None:
        other = read(p["compare"])
        l2 = _lab(other)
        hi, lo = max(float(xyz[1]), float(other[1])), min(float(xyz[1]), float(other[1]))
        out |= {
            "delta_e_2000": _de2000(lab, l2),
            "delta_e_76": float(np.linalg.norm(lab - l2)),
            "contrast_ratio": (hi + 0.05) / (lo + 0.05),
        }
        line += (
            f"; difference CIEDE2000 {fmt_sig(out['delta_e_2000'], 4)}, contrast "
            f"{fmt_sig(out['contrast_ratio'], 4)}:1"
        )
    ctx.formula = (
        "sRGB (IEC 61966-2-1), D65, CIE Lab; difference CIEDE2000; contrast (L1 + 0.05)/(L2 + 0.05) as "
        "in WCAG"
    )
    ctx.formatted = line + "."
    return out


# ------------------------------------------------------------------ computers and logic


@op(
    "raid_storage",
    (
        "level",
        "disks",
        "disk_size",
        "disk_iops",
        "disk_rate",
        "read_share",
        "groups",
        "afr",
        "rebuild_rate",
        "ure_bits",
    ),
)
def _raid(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if isinstance(p.get("level"), int | float):  # level 6 written as a number
        p = {**p, "level": f"{p['level']:g}"}
    level = choice(p, "level", ("0", "1", "5", "6", "10", "50", "60", "z1", "z2", "z3"))
    n, g, size = (
        integer(p, "disks", 1),
        integer({"groups": p.get("groups", 2 if level in ("50", "60") else 1)}, "groups"),
        need(p, "disk_size", "data"),
    )
    if n % g:
        raise _bad("The disks must be a multiple of the groups.")
    k = n // g
    par = {"0": 0, "5": 1, "50": 1, "z1": 1, "6": 2, "60": 2, "z2": 2, "z3": 3}.get(level)
    least = {"0": 1, "1": 2, "10": 4}.get(level, (par or 0) + 2)
    if k < least or (level == "10" and n % 2):
        raise _bad(
            f"RAID {level} needs at least {least} disks"
            + (" and an even number." if level == "10" else " in each group.")
        )
    useful = 1 if level == "1" else n // 2 if level == "10" else g * (k - (par or 0))
    safe = k - 1 if level == "1" else 1 if level == "10" else par or 0
    pen = {0: 1, 1: 4, 2: 6, 3: 8}[par] if par is not None else k if level == "1" else 2
    out: dict[str, Any] = {
        "usable": useful * size,
        "efficiency": useful / n,
        "failures_survived": safe,
        "write_penalty": pen,
    }
    text = (
        f"{fmt_sig(useful * size / 1e12)} TB usable of {fmt_sig(n * size / 1e12)} TB, survives any {safe} failure(s)"
        + (" in each group" if g > 1 else "")
    )
    if p.get("disk_iops") is not None:
        r = share(p, "read_share", 0.7) if p.get("read_share") != 0 else 0.0
        out["iops"] = n * need(p, "disk_iops", None) / (r + (1 - r) * pen)
        text += f"; {fmt_sig(out['iops'])} operations a second"
    if p.get("disk_rate") is not None:
        out |= {
            "sequential_read": n * need(p, "disk_rate", "data_rate"),
            "sequential_write": useful * need(p, "disk_rate", "data_rate"),
        }
    if p.get("rebuild_rate") is not None and level != "0":
        hours = size / need(p, "rebuild_rate", "data_rate") / 3600
        read = size * 8 * (1 if level in ("1", "10") else k - (par or 0))
        ure = -math.expm1(-read / number(p, "ure_bits", None, 1e15))
        out |= {"rebuild_hours": hours, "read_error_in_rebuild": ure}
        text += f"; rebuild {fmt_sig(hours, 4)} h, read error met with probability {fmt_sig(100 * ure, 3)} %"
        if p.get("afr") is not None:
            lam = -math.log1p(-share(p, "afr")) / 8760
            m = 1 if level in ("1", "10") else k
            units = n // 2 if level == "10" else g
            cur = k if level == "1" else 2 if level == "10" else m
            rate = cur * lam
            for i in range(1, safe + 1):
                rate *= (cur - i) * lam * hours
            out["data_loss_per_year"] = -math.expm1(-rate * units * 8760)
            text += f"; data lost in a year with probability {fmt_sig(100 * out['data_loss_per_year'], 3)} %"
    if safe == 1 and size > 4e12 and level not in ("1", "10"):
        ctx.warn(
            "Single parity with disks above 4 TB: during the long rebuild a second fault loses everything."
        )
    ctx.units = {
        "usable": "B",
        "sequential_read": "B/s",
        "sequential_write": "B/s",
        "rebuild_hours": "h",
    }
    ctx.formula = (
        "IOPS = n IOPS_disk / (r + (1 - r) penalty); data loss: product of the failure rates of the "
        "disks left during each rebuild"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Independent failures; disks of one batch fail together more often. RAID is not a backup."
    )
    return out


@op("ip_subnet", ("network", "split", "hosts", "address"))
def _subnet(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    try:
        net = ipaddress.IPv4Network(str(p.get("network")), strict=False)
    except ValueError:
        raise _bad('params.network: an IPv4 network, as "192.0.2.0/24".') from None

    def usable(x: ipaddress.IPv4Network) -> int:
        return x.num_addresses if x.prefixlen >= 31 else x.num_addresses - 2

    def row(x: ipaddress.IPv4Network) -> list[Any]:
        a, b = int(x.network_address), int(x.broadcast_address)
        lo, hi = (a, b) if x.prefixlen >= 31 else (a + 1, b - 1)
        return [str(x), str(ipaddress.IPv4Address(lo)), str(ipaddress.IPv4Address(hi)), usable(x)]

    out: dict[str, Any] = {
        "network": str(net),
        "netmask": str(net.netmask),
        "wildcard": str(net.hostmask),
        "broadcast": str(net.broadcast_address),
        "first_host": row(net)[1],
        "last_host": row(net)[2],
        "hosts": usable(net),
        "private": net.is_private,
    }
    text = f"{net}: mask {net.netmask}, hosts {out['first_host']} to {out['last_host']} ({usable(net)})"
    if p.get("address") is not None:
        try:
            out["contains"] = ipaddress.IPv4Address(str(p["address"])) in net
        except ValueError:
            raise _bad("params.address: an IPv4 address.") from None
        text += f"; {p['address']} is {'inside' if out['contains'] else 'outside'}"
    if p.get("split") is not None:
        k = max(0, math.ceil(math.log2(integer(p, "split")) - 1e-12))
        if net.prefixlen + k > 32 or k > 10:
            raise _bad("Too many parts for this network (at most 1024).")
        out["subnets"] = [row(x) for x in net.subnets(prefixlen_diff=k)]
        text += f"; {len(out['subnets'])} parts of {out['subnets'][0][3]} hosts"
    if p.get("hosts") is not None:
        raw = p["hosts"]
        if not isinstance(raw, list) or not 1 <= len(raw) <= 256:
            raise _bad("params.hosts: how many hosts in every subnet, as [100, 50, 10].")
        at, rows = int(net.network_address), []
        for want in sorted((_count({"hosts": v}, "hosts") for v in raw), reverse=True):
            size = 1 << math.ceil(math.log2(want + 2))
            if at + size > int(net.broadcast_address) + 1:
                raise _bad("The subnets do not fit in this network.")
            rows.append([want, *row(ipaddress.IPv4Network((at, 32 - int(math.log2(size)))))])
            at += size
        out["plan"] = rows
        text += "; plan: " + ", ".join(f"{r[0]} hosts in {r[1]}" for r in rows)
    ctx.formula = (
        "hosts = 2^(32 - prefix) - 2; variable-length subnets from the largest to the smallest"
    )
    ctx.formatted = text + "."
    return out


@op(
    "network_delay",
    (
        "size",
        "bandwidth",
        "distance",
        "rtt",
        "processing",
        "hops",
        "window",
        "loss",
        "mss",
        "medium_speed",
        "overhead",
    ),
)
def _delay(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    bw = need(p, "bandwidth", "data_rate")
    rtt = (
        need(p, "rtt", "time")
        if p.get("rtt") is not None
        else 2
        * (
            need(p, "distance", "length") / number(p, "medium_speed", "velocity", 2.0e8)
            + _opt(p, "processing", "time", 0.0) * number(p, "hops", None, 1.0)
        )
    )
    rate = bw * share(p, "overhead", 0.95)
    bdp = bw * rtt
    out: dict[str, Any] = {"rtt": rtt, "bandwidth_delay": bdp}
    limit = "the line"
    if p.get("window") is not None and need(p, "window", "data") / rtt < rate:
        rate, limit = need(p, "window", "data") / rtt, "the window"
    if p.get("loss") is not None:
        m = number(p, "mss", "data", 1460.0) / rtt * math.sqrt(1.5 / share(p, "loss"))
        if m < rate:
            rate, limit = m, "the lost packets"
    out |= {"throughput": rate, "limited_by": limit}
    text = (
        f"Round trip {fmt_sig(rtt * 1e3)} ms, throughput {fmt_sig(rate * 8 / 1e6)} Mbit/s, limited by "
        f"{limit}; window to fill the line {fmt_sig(bdp / 1e6)} MB"
    )
    if p.get("size") is not None:
        out["transfer_time"] = need(p, "size", "data") / rate + rtt
        text += f"; transfer in {fmt_sig(out['transfer_time'])} s"
    ctx.units = {"rtt": "s", "bandwidth_delay": "B", "throughput": "B/s", "transfer_time": "s"}
    ctx.formula = (
        "rtt = 2 (distance / 200,000 km/s + hops x processing); window = bandwidth x rtt; with losses "
        "MSS/rtt sqrt(3/(2 p)) (Mathis)"
    )
    ctx.formatted = text + "."
    return out


def _logic(text: str) -> tuple[list[str], Any]:
    """Parser of NOT, AND, OR, XOR and brackets; precedence NOT > AND > XOR > OR."""
    pieces = re.findall(r"[A-Za-z_]\w*|[01()]|&&?|\|\|?|[!~^*+]|\S", text)
    if len(pieces) > 500:
        raise _bad("The expression is too long.")
    same = {
        "&": "AND",
        "&&": "AND",
        "*": "AND",
        "|": "OR",
        "||": "OR",
        "+": "OR",
        "^": "XOR",
        "!": "NOT",
        "~": "NOT",
    }
    toks: list[str] = [
        str(same[t])
        if t in same
        else t.upper()
        if t.upper() in ("AND", "OR", "XOR", "NOT")
        else str(t)
        for t in pieces
    ]
    names = sorted(
        {
            t
            for t in toks
            if re.fullmatch(r"[A-Za-z_]\w*", t) and t not in ("AND", "OR", "XOR", "NOT")
        }
    )
    pos = 0

    def level(k: int) -> Any:
        nonlocal pos
        if k == 3:
            if pos >= len(toks):
                raise _bad("The expression ends too early.")
            t = toks[pos]
            pos += 1
            if t == "NOT":
                return ("NOT", level(3))
            if t == "(":
                v = level(0)
                if pos >= len(toks) or toks[pos] != ")":
                    raise _bad("A bracket is not closed.")
                pos += 1
                return v
            if t in names or t in ("0", "1"):
                return t
            raise _bad(f"Unexpected '{t}' in the expression.")
        v = level(k + 1)
        while pos < len(toks) and toks[pos] == ("OR", "XOR", "AND")[k]:
            pos += 1
            v = (("OR", "XOR", "AND")[k], v, level(k + 1))
        return v

    tree = level(0)
    if pos < len(toks):
        raise _bad(f"Unexpected '{toks[pos]}' in the expression.")
    return names, tree


def _value(t: Any, env: dict[str, int]) -> int:
    if isinstance(t, str):
        return int(t) if t in ("0", "1") else env[t]
    if t[0] == "NOT":
        return 1 - _value(t[1], env)
    a, b = _value(t[1], env), _value(t[2], env)
    return a & b if t[0] == "AND" else a | b if t[0] == "OR" else a ^ b


@op("boolean_logic", ("expression", "variables", "minterms", "dont_care", "equals"))
def _boolean(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    tree = None
    if p.get("expression") is not None:
        names, tree = _logic(str(p["expression"]))
    else:
        raw = p.get("variables")
        if (
            not isinstance(raw, list)
            or not raw
            or not all(isinstance(x, str) and re.fullmatch(r"[A-Za-z_]\w*", x) for x in raw)
        ):
            raise _bad('Give expression ("A AND (B OR NOT C)"), or variables with minterms.')
        names = list(raw)
    other = _logic(str(p["equals"])) if p.get("equals") is not None else None
    if other:
        names = sorted(set(names) | set(other[0]))
    n = len(names)
    if not 0 < n <= 8:
        raise _bad("From 1 to 8 variables.")
    env = [{x: (i >> (n - 1 - k)) & 1 for k, x in enumerate(names)} for i in range(2**n)]

    def picks(key: str) -> set[int]:
        raw = p.get(key) or []
        if not isinstance(raw, list) or not all(isinstance(x, int) and 0 <= x < 2**n for x in raw):
            raise _bad(
                f"params.{key}: whole numbers from 0 to {2**n - 1}; the first variable is the highest bit."
            )
        return set(raw)

    free = picks("dont_care")
    ones = (
        {i for i, e in enumerate(env) if _value(tree, e)} if tree is not None else picks("minterms")
    )
    ones -= free
    primes, now = set(), {(i, 0) for i in ones | free}
    while now:  # (value, mask of the bits that do not count)
        used, nxt = set(), set()
        for v, m in now:
            for b in range(n):
                bit = 1 << b
                if not m & bit and (v ^ bit, m) in now:
                    used.add((v, m))
                    nxt.add((v & ~bit, m | bit))
        primes |= now - used
        now = nxt
    cover, left = [], set(ones)
    hit = {q: {i for i in ones if i & ~q[1] == q[0]} for q in primes}
    for i in sorted(ones):
        only = [q for q in primes if i in hit[q]]
        if len(only) == 1 and only[0] not in cover:
            cover.append(only[0])
            left -= hit[only[0]]
    while left:
        best = max(sorted(primes), key=lambda q: (len(hit[q] & left), bin(q[1]).count("1")))
        cover.append(best)
        left -= hit[best]

    def term(q: tuple[int, int]) -> str:
        lits = [
            ("" if q[0] >> (n - 1 - k) & 1 else "NOT ") + x
            for k, x in enumerate(names)
            if not q[1] >> (n - 1 - k) & 1
        ]
        return " AND ".join(lits) or "1"

    short = (
        " OR ".join(f"({t})" if " AND " in t and len(cover) > 1 else t for t in map(term, cover))
        or "0"
    )
    out: dict[str, Any] = {
        "variables": names,
        "minterms": sorted(ones),
        "simplified": short,
        "always_true": len(ones | free) == 2**n and not free,
        "always_false": not ones,
    }
    if n <= 5:
        out["table"] = [
            [*e.values(), "-" if i in free else int(i in ones)] for i, e in enumerate(env)
        ]
    text = f"Simplified: {short}"
    if other:
        diff = [
            e for i, e in enumerate(env) if _value(other[1], e) != int(i in ones) and i not in free
        ]
        out |= {"equivalent": not diff, "counterexample": diff[0] if diff else None}
        text += "; the two expressions are " + (
            "equivalent" if not diff else f"different, for example with {diff[0]}"
        )
    ctx.formula = "truth table; minimal sum of products by Quine-McCluskey (prime implicants, essential ones first)"
    ctx.formatted = text + "."
    return out


# ------------------------------------------------------------------ probability, data and games


@op("markov_chain", ("P", "states", "start", "steps", "target"))
def _markov(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    m = _matrix(p, "P")
    n = len(m)
    if m.shape != (n, n) or np.min(m) < 0 or not np.allclose(m.sum(1), 1, atol=1e-9):
        raise _bad(
            "params.P: a square matrix; every row (from that state) adds up to 1.",
            '{"P": [[0.9, 0.1], [0.5, 0.5]]}',
        )
    if p.get("states") is not None and not isinstance(p["states"], list):
        raise _bad(f"params.states: a list of {n} names.")
    names = [str(x) for x in p.get("states") or [f"s{i}" for i in range(n)]]
    if len(set(names)) != n:
        raise _bad(f"params.states: {n} different names.")
    reach = np.linalg.matrix_power((m > 0) | np.eye(n, dtype=bool), 1).astype(bool)
    for _ in range(n.bit_length() + 1):
        reach = (reach.astype(int) @ reach.astype(int)) > 0
    closed = [i for i in range(n) if all(reach[j, i] for j in range(n) if reach[i, j])]
    classes = {tuple(int(j) for j in np.flatnonzero(reach[i] & reach[:, i])) for i in closed}
    out: dict[str, Any] = {"absorbing": [names[i] for i in range(n) if m[i, i] == 1]}
    parts = []
    if len(classes) == 1:
        a = np.vstack([m.T - np.eye(n), np.ones(n)])
        st = np.linalg.lstsq(a, np.append(np.zeros(n), 1.0), rcond=None)[0]
        st = np.clip(st, 0, 1)
        out["stationary"] = {
            x: float(v) if v > 1e-14 else 0.0 for x, v in zip(names, st, strict=True)
        }
        parts.append(
            "long-run shares "
            + ", ".join(f"{x} {fmt_sig(100 * v, 4)} %" for x, v in out["stationary"].items())
        )
    else:
        ctx.warn("More than one closed group of states: the long run depends on the start.")
    if p.get("start") is not None:
        s = p["start"]
        v = (
            np.array([float(x == s) for x in names])
            if isinstance(s, str)
            else np.array(_vector(p, "start"))
        )
        if len(v) != n or abs(v.sum() - 1) > 1e-9:
            raise _bad("params.start: the name of a state, or probabilities that add up to 1.")
        k = _count(p, "steps", 1, lo=0)
        out["distribution"] = dict(
            zip(names, (v @ np.linalg.matrix_power(m, k)).tolist(), strict=True)
        )
        parts.append(
            f"after {k} steps "
            + ", ".join(f"{x} {fmt_sig(100 * w, 4)} %" for x, w in out["distribution"].items())
        )
    if p.get("target") is not None:
        if p["target"] not in names:
            raise _bad(f"params.target: one of {', '.join(names)}.")
        t = names.index(p["target"])
        if not all(reach[j, t] for i in range(n) for j in range(n) if reach[i, j]):
            raise _bad("From some state the target is never reached: the mean time is infinite.")
        rest = [i for i in range(n) if i != t]
        times = np.linalg.solve(np.eye(n - 1) - m[np.ix_(rest, rest)], np.ones(n - 1))
        out["mean_steps_to_target"] = {names[i]: float(v) for i, v in zip(rest, times, strict=True)}
        parts.append(
            f"mean steps to {p['target']}: "
            + ", ".join(f"{x} {fmt_sig(v)}" for x, v in out["mean_steps_to_target"].items())
        )
    ctx.formula = "distribution v P^k; stationary v = v P; mean time to the target (I - Q)^-1 1"
    ctx.formatted = sentence(parts or ["a chain with more closed groups"])
    return out


@op("interpolate", ("x", "y", "at", "method", "derivative"))
def _interpolate(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from scipy.interpolate import (
        Akima1DInterpolator,
        BarycentricInterpolator,
        CubicSpline,
        PchipInterpolator,
    )

    x, y = _vector(p, "x"), _vector(p, "y")
    if len(x) != len(y) or len(x) < 2:
        raise _bad("params.x and y: the same number of values, at least 2.")
    o = np.argsort(x)
    x, y = x[o], y[o]
    if np.min(np.diff(x)) <= 0:
        raise _bad("params.x: two points have the same x.")
    at = _vector({"at": p["at"] if isinstance(p.get("at"), list) else [p.get("at")]}, "at")
    how = choice(p, "method", ("linear", "pchip", "cubic_spline", "akima", "polynomial"), "pchip")
    if how == "polynomial" and len(x) > 25:
        raise _bad(
            "A polynomial through more than 25 points oscillates: use pchip or cubic_spline."
        )
    if len(x) < 3 and how != "polynomial":
        how = "linear"
    if how == "linear":
        v = np.interp(at, x, y)
        k = np.clip(np.searchsorted(x, at, "right") - 1, 0, len(x) - 2)
        slope = (np.diff(y) / np.diff(x))[k]
    else:
        f: Any = {
            "pchip": PchipInterpolator,
            "cubic_spline": CubicSpline,
            "akima": Akima1DInterpolator,
            "polynomial": BarycentricInterpolator,
        }[how](x, y)
        v = f(np.clip(at, x[0], x[-1]))
        slope = (
            f.derivative(at) if how == "polynomial" else f.derivative()(np.clip(at, x[0], x[-1]))
        )
    if np.min(at) < x[0] or np.max(at) > x[-1]:
        raise _bad(
            f"params.at is outside the data ({x[0]:g} to {x[-1]:g}): this operation does not extrapolate. "
            "Fit a law with curve_fit."
        )
    out: dict[str, Any] = {"values": [float(q) for q in np.atleast_1d(v)], "method": how}
    if choice(p, "derivative", ("yes", "no"), "no") == "yes":
        out["derivatives"] = [float(q) for q in np.atleast_1d(slope)]
    ctx.formula = (
        f"interpolation: {how} (pchip keeps the monotony of the data, cubic_spline is smoother but can "
        "overshoot)"
    )
    ctx.formatted = "Values: " + ", ".join(fmt_sig(q, 7) for q in out["values"][:20]) + "."
    return out


@op("game_matrix", ("payoff", "payoff_column", "rows", "columns"))
def _game(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from scipy.optimize import linprog

    a = _matrix(p, "payoff")
    r, c = a.shape
    rn, cn = (
        [str(x) for x in p.get(k) or [f"{k[0]}{i + 1}" for i in range(n)]]
        for k, n in (("rows", r), ("columns", c))
    )
    if len(rn) != r or len(cn) != c:
        raise _bad("params.rows and columns: a name for every strategy.")
    b = _matrix(p, "payoff_column", (r, c)) if p.get("payoff_column") is not None else -a
    pure = [
        [rn[i], cn[j]]
        for i in range(r)
        for j in range(c)
        if a[i, j] >= a[:, j].max() - 1e-12 and b[i, j] >= b[i].max() - 1e-12
    ]
    out: dict[str, Any] = {"pure_equilibria": pure}
    text = "Pure equilibria: " + (", ".join(f"({x}, {y})" for x, y in pure) or "none")
    if p.get("payoff_column") is None:
        shift = 1 - a.min()
        m = a + shift

        def solve(q: np.ndarray, sign: float) -> tuple[np.ndarray, float]:
            s = linprog(
                sign * np.ones(q.shape[1]),
                A_ub=-sign * q,
                b_ub=-sign * np.ones(q.shape[0]),
                method="highs",
            )
            if not s.success:
                raise ToolError("MATH_ERROR", "The game could not be solved.")
            return s.x / s.x.sum(), 1 / s.x.sum() - shift

        x, v = solve(m.T, 1.0)
        y, _ = solve(m, -1.0)
        out |= {
            "value": v,
            "row_strategy": dict(zip(rn, x.tolist(), strict=True)),
            "column_strategy": dict(zip(cn, y.tolist(), strict=True)),
        }
        text += (
            f"; value of the game {fmt_sig(v)}, rows "
            + ", ".join(f"{k} {fmt_sig(100 * w, 4)} %" for k, w in out["row_strategy"].items())
            + "; columns "
            + ", ".join(f"{k} {fmt_sig(100 * w, 4)} %" for k, w in out["column_strategy"].items())
        )
    elif (r, c) == (2, 2):
        da, db = a[0, 0] - a[1, 0] - a[0, 1] + a[1, 1], b[0, 0] - b[0, 1] - b[1, 0] + b[1, 1]
        if da and db:
            q, w = (a[1, 1] - a[0, 1]) / da, (b[1, 1] - b[1, 0]) / db
            if 0 < q < 1 and 0 < w < 1:
                out["mixed_equilibrium"] = {
                    "rows": [float(w), float(1 - w)],
                    "columns": [float(q), float(1 - q)],
                }
                text += f"; mixed: rows {fmt_sig(100 * w, 4)} % the first, columns {fmt_sig(100 * q, 4)} % the first"
    ctx.formula = (
        "pure equilibrium: each choice is the best answer to the other; zero-sum game: linear "
        "programming (minimax)"
    )
    ctx.formatted = text + "."
    return out


# ------------------------------------------------------------------ finance

_NO_ADVICE = "A calculation, not financial advice: past returns do not repeat."


def _money(v: float) -> str:
    return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:,.2f}"


@op(
    "portfolio_risk",
    (
        "weights",
        "returns",
        "volatilities",
        "correlations",
        "value",
        "confidence",
        "days",
        "risk_free",
        "optimise",
        "history",
    ),
)
def _portfolio(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    from scipy.stats import norm

    if p.get("history") is not None:
        h = _matrix(p, "history")
        if len(h) < 3:
            raise _bad(
                "params.history: a row for every period, a column for every asset, the return as a share."
            )
        mu, cov = h.mean(0), np.cov(h.T, ddof=1).reshape(h.shape[1], h.shape[1])
    else:
        mu, s = np.array(_vector(p, "returns")), np.array(_vector(p, "volatilities"))
        c = (
            _matrix(p, "correlations", (len(s), len(s)))
            if p.get("correlations") is not None
            else np.eye(len(s))
        )
        if (
            len(mu) != len(s)
            or np.min(s) < 0
            or not np.allclose(c, c.T)
            or not np.allclose(np.diag(c), 1)
            or np.min(np.linalg.eigvalsh(c)) < -1e-9
        ):
            raise _bad(
                "returns, volatilities and correlations do not agree (correlations: symmetric, 1 on the "
                "diagonal, possible together)."
            )
        cov = np.outer(s, s) * c
    n, rf = len(mu), _opt(p, "risk_free", None, 0.0)
    how = choice(p, "optimise", ("none", "least_risk", "best_ratio"), "none")
    if how == "none":
        w = np.array(_vector(p, "weights"))
        if len(w) != n or abs(w.sum() - 1) > 1e-6:
            raise _bad(f"params.weights: {n} shares that add up to 1.")
    else:
        from scipy.optimize import minimize

        def goal(x: np.ndarray) -> float:
            risk = math.sqrt(max(float(x @ cov @ x), 1e-300))
            return risk if how == "least_risk" else -(float(x @ mu) - rf) / risk

        best = min(
            (
                minimize(
                    goal,
                    q,
                    bounds=[(0, 1)] * n,
                    constraints={"type": "eq", "fun": lambda x: x.sum() - 1},
                    method="SLSQP",
                    options={"ftol": 1e-14, "maxiter": 500},
                )
                for q in [np.full(n, 1 / n), *(0.9 * np.eye(n) + 0.1 / n)]
            ),
            key=lambda r: r.fun,
        )
        w = np.clip(best.x, 0, 1) / np.clip(best.x, 0, 1).sum()
    ret, risk = float(w @ mu), math.sqrt(max(float(w @ cov @ w), 0.0))
    alone = float(w @ np.sqrt(np.diag(cov)))
    out: dict[str, Any] = {
        "weights": w.tolist(),
        "return": ret,
        "volatility": risk,
        "sharpe": (ret - rf) / risk if risk else None,
        "risk_shares": (w * (cov @ w) / risk**2).tolist() if risk else None,
        "diversification": 1 - risk / alone if alone else 0.0,
    }
    text = f"Expected {fmt_sig(100 * ret, 4)} % with volatility {fmt_sig(100 * risk, 4)} %"
    if how != "none":
        text = (
            "Weights "
            + ", ".join(f"{fmt_sig(100 * v, 3)} %" for v in w)
            + ": "
            + text[0].lower()
            + text[1:]
        )
    if p.get("value") is not None:
        cl = share(p, "confidence", 0.95)
        if cl >= 1:
            raise _bad("params.confidence is below 1.")
        t = number(p, "days", None, 252.0) / 252 if p.get("history") is None else 1.0
        z = float(norm.ppf(cl))
        val = need(p, "value", None)
        out |= {
            "value_at_risk": val * (z * risk * math.sqrt(t) - ret * t),
            "expected_shortfall": val
            * (risk * math.sqrt(t) * float(norm.pdf(z)) / (1 - cl) - ret * t),
        }
        text += (
            f"; at {fmt_sig(100 * cl, 4)} % the loss stays below {_money(out['value_at_risk'])}, beyond "
            f"that it is {_money(out['expected_shortfall'])} on average"
        )
    ctx.formula = (
        "return w'm, volatility sqrt(w' C w); VaR = V (z s sqrt(t) - m t); expected shortfall V (s "
        "sqrt(t) phi(z)/(1 - c) - m t); weights from 0 to 1"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Yearly returns and normal distribution (252 days a year): real markets have larger crashes. "
        + _NO_ADVICE
    )
    return out


@op(
    "scenario_simulation",
    (
        "start",
        "mean_return",
        "volatility",
        "years",
        "contribution",
        "withdrawal",
        "target",
        "inflation",
        "paths",
        "seed",
    ),
)
def _scenario(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    v0, mu, s = (
        _opt(p, "start", None, 0.0),
        qty(p, "mean_return", None, positive=False) or 0.0,
        _opt(p, "volatility", None, 0.0),
    )
    if mu <= -1 or mu > 2 or s > 3:
        raise _bad("mean_return and volatility are yearly shares: 0.06 for 6 %.")
    years, flow = (
        _count(p, "years"),
        _opt(p, "contribution", None, 0.0) - _opt(p, "withdrawal", None, 0.0),
    )
    n = min(_count(p, "paths", 10_000), 50_000)
    if years > 100:
        raise _bad("params.years: at most 100.")
    rng = np.random.default_rng(_count(p, "seed", 1, lo=0))
    var = math.log(1 + (s / (1 + mu)) ** 2)  # lognormal factor with this mean and deviation
    x, ruined, paid = np.full(n, v0), np.zeros(n, bool), v0
    middle = []
    for _ in range(years):
        x = x * np.exp(rng.normal(math.log(1 + mu) - var / 2, math.sqrt(var), n)) + flow
        ruined |= x < 0
        x = np.where(ruined, 0.0, x)
        paid += max(flow, 0.0)
        middle.append(float(np.median(x)))
    real = x / (1 + _opt(p, "inflation", None, 0.0)) ** years
    q = [float(v) for v in np.quantile(real, (0.05, 0.25, 0.5, 0.75, 0.95))]
    out: dict[str, Any] = {
        "percentiles": dict(zip(("p5", "p25", "p50", "p75", "p95"), q, strict=True)),
        "mean": float(real.mean()),
        "paid_in": paid,
        "probability_of_ruin": float(ruined.mean()),
        "median_by_year": middle,
        "paths": n,
    }
    text = (
        f"After {years} years, in today's money: median {_money(q[2])}, between {_money(q[0])} and "
        f"{_money(q[4])} in 9 cases out of 10"
    )
    if p.get("target") is not None:
        out["probability_of_target"] = float(np.mean(real >= need(p, "target", None)))
        text += (
            f"; target reached with probability {fmt_sig(100 * out['probability_of_target'], 3)} %"
        )
    if flow < 0:
        text += f"; money finished in {fmt_sig(100 * out['probability_of_ruin'], 3)} % of the cases"
    ctx.formula = (
        "each year x = x F + contribution - withdrawal, F lognormal with the given mean and deviation, "
        "independent years; fixed seed"
    )
    ctx.formatted = text + "."
    ctx.warn(_NO_ADVICE)
    return out


@op(
    "property_return",
    (
        "price",
        "purchase_costs",
        "works",
        "yearly_rent",
        "vacancy",
        "yearly_costs",
        "tax_rate",
        "loan",
        "loan_rate",
        "loan_years",
        "years",
        "growth",
        "sale_costs",
        "income",
        "comparables",
    ),
)
def _property(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    parts = []
    if p.get("comparables") is not None:
        rows = table(
            p,
            "comparables",
            (None, "area", None),
            '{"comparables": [[210000, 95, 1.0], [185000, 80, 0.95]]}',
            100,
        )
        if any(a <= 0 or k <= 0 for _, a, k in rows):
            raise _bad("params.comparables: [price, area, factor that makes it like yours].")
        unit = [v / a * k for v, a, k in rows]
        out |= {
            "unit_price_mean": float(np.mean(unit)),
            "unit_price_low": min(unit),
            "unit_price_high": max(unit),
        }
        parts.append(
            f"comparables: {_money(out['unit_price_mean'])} for m2 (from {_money(min(unit))} to {_money(max(unit))})"
        )
    if p.get("price") is not None:
        cost = (
            need(p, "price", None)
            + _opt(p, "purchase_costs", None, 0.0)
            + _opt(p, "works", None, 0.0)
        )
        rent = _opt(p, "yearly_rent", None, 0.0)
        cash = rent * (1 - _opt(p, "vacancy", None, 0.0))
        net = cash - _opt(p, "yearly_costs", None, 0.0) - cash * _opt(p, "tax_rate", None, 0.0)
        loan, i, m = (
            _opt(p, "loan", None, 0.0),
            _opt(p, "loan_rate", None, 0.0) / 12,
            12 * _count(p, "loan_years", 20),
        )
        if loan >= cost:
            raise _bad("params.loan must be smaller than the whole cost.")
        pay = loan * (i / -math.expm1(-m * math.log1p(i)) if i else 1 / m)
        out |= {
            "investment": cost,
            "own_money": cost - loan,
            "gross_yield": rent / cost,
            "net_yield": net / cost,
            "monthly_payment": pay,
            "yearly_cash_flow": net - 12 * pay,
            "cash_on_cash": (net - 12 * pay) / (cost - loan),
        }
        if rent:
            parts.append(
                f"gross yield {fmt_sig(100 * rent / cost, 4)} %, net {fmt_sig(100 * net / cost, 4)} %, "
                f"{_money(net - 12 * pay)} a year in hand"
            )
        if pay and p.get("income") is not None:
            out["payment_to_income"] = pay / need(p, "income", None)
            parts.append(
                f"payment {_money(pay)} a month, {fmt_sig(100 * out['payment_to_income'], 3)} % of the income"
            )
            if out["payment_to_income"] > 1 / 3:
                ctx.warn("The payment is above a third of the monthly income: many banks refuse.")
        if p.get("years") is not None:
            y = _count(p, "years")
            k = min(12 * y, m)
            left = loan * (1 + i) ** k - pay * (((1 + i) ** k - 1) / i if i else k)
            sale = (
                need(p, "price", None)
                * (1 + (qty(p, "growth", None, positive=False, default=0.0) or 0.0)) ** y
                * (1 - _opt(p, "sale_costs", None, 0.0))
            )
            flows = [-(cost - loan)] + [
                net - (12 * pay if 12 * j <= m else 0.0) for j in range(1, y + 1)
            ]
            flows[-1] += sale - max(left, 0.0)

            def npv(r: float) -> float:
                return math.fsum(c / (1 + r) ** j for j, c in enumerate(flows))

            out |= {
                "sale_value": sale,
                "loan_left": max(left, 0.0),
                "irr": _root(npv, -0.99, 10.0) if npv(-0.99) * npv(10.0) < 0 else None,
            }
            if out["irr"] is not None:
                parts.append(
                    f"sold after {y} years: {fmt_sig(100 * out['irr'], 4)} % a year on your own money"
                )
    if not parts:
        raise _bad("Give price with yearly_rent, or comparables.")
    ctx.formula = (
        "net yield = (rent (1 - vacancy) - costs - taxes) / whole cost; payment P i / (1 - (1 + i)^-n); "
        "irr of the flows of the own money"
    )
    ctx.formatted = sentence(parts)
    ctx.warn(
        "Taxes and purchase costs depend on the law and on the buyer: give today's values. "
        + _NO_ADVICE
    )
    return out


@op(
    "company_value",
    (
        "cash_flows",
        "wacc",
        "terminal_growth",
        "exit_multiple",
        "last_ebitda",
        "net_debt",
        "shares",
        "months",
        "cash_start",
        "receipts",
        "payments",
    ),
)
def _company(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("receipts") is not None:
        a, b = _vector(p, "receipts"), _vector(p, "payments")
        if len(a) != len(b):
            raise _bad("params.receipts and payments: the same number of periods.")
        cash = (qty(p, "cash_start", None, positive=False, default=0.0) or 0.0) + np.cumsum(a - b)
        low = int(np.argmin(cash))
        ctx.formula = "cash = start + sum(receipts - payments)"
        ctx.formatted = (
            f"Lowest cash {_money(float(cash[low]))} in period {low + 1}; at the end "
            f"{_money(float(cash[-1]))}."
        )
        if cash[low] < 0:
            ctx.warn(f"The money runs out: at least {_money(-float(cash[low]))} more is needed.")
        return {
            "cash": cash.tolist(),
            "lowest": float(cash[low]),
            "lowest_period": low + 1,
            "funding_needed": max(-float(cash[low]), 0.0),
        }
    f, w = _vector(p, "cash_flows"), need(p, "wacc", None)
    n = len(f)
    if p.get("exit_multiple") is not None:
        end = need(p, "exit_multiple", None) * need(p, "last_ebitda", None)
    else:
        g = qty(p, "terminal_growth", None, positive=False, default=0.02) or 0.0
        if g >= w:
            raise _bad("params.terminal_growth must be below the wacc.")
        end = float(f[-1]) * (1 + g) / (w - g)
    now = math.fsum(float(c) / (1 + w) ** (i + 1) for i, c in enumerate(f))
    tail = end / (1 + w) ** n
    value = now + tail
    equity = value - (qty(p, "net_debt", None, positive=False, default=0.0) or 0.0)
    out: dict[str, Any] = {
        "enterprise_value": value,
        "from_flows": now,
        "from_terminal": tail,
        "terminal_share": tail / value,
        "equity_value": equity,
    }
    text = (
        f"Value of the company {_money(value)}, of which {fmt_sig(100 * tail / value, 3)} % after "
        f"the forecast; for the owners {_money(equity)}"
    )
    if p.get("shares") is not None:
        out["per_share"] = equity / need(p, "shares", None)
        text += f", {_money(out['per_share'])} a share"
    if tail / value > 0.75:
        ctx.warn(
            "More than three quarters of the value come after the forecast: small changes of wacc or growth "
            "change everything."
        )
    ctx.formula = (
        "sum(F_t / (1 + w)^t) + TV / (1 + w)^n, TV = F_n (1 + g)/(w - g) or multiple x EBITDA; equity = "
        "value - net debt"
    )
    ctx.formatted = text + "."
    ctx.warn(_NO_ADVICE)
    return out


# ------------------------------------------------------------------ chemistry


@op("titration", ("kind", "c_analyte", "V_analyte", "c_titrant", "pKa", "volumes", "Kw"))
def _titration(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    acid = choice(p, "kind", ("acid", "base"), "acid") == "acid"
    ca, va, ct, kw = (
        need(p, "c_analyte", "concentration"),
        need(p, "V_analyte", "volume"),
        need(p, "c_titrant", "concentration"),
        number(p, "Kw", None, 1e-14),
    )
    if not isinstance(p.get("V_analyte"), list | str):
        raise _bad('params.V_analyte: write its unit, [25, "mL"].', '{"V_analyte": [25, "mL"]}')
    raw = p.get("pKa")
    pk = (
        [
            need({"pKa": v}, "pKa", None, positive=False)
            for v in (raw if isinstance(raw, list) else [raw])
        ]
        if raw is not None
        else []
    )
    if len(pk) > 4 or pk != sorted(pk):
        raise _bad(
            "params.pKa: up to 4 values, growing; leave it out for a strong acid or base. For a base give the pKb."
        )
    k = np.cumprod([1.0, *(10.0**-x for x in pk)])

    def ph(v: float) -> float:
        """Charge balance of an acid titrated with a strong base; a base is the mirror image."""
        tot = va + v
        c, b = ca * va / tot, ct * v / tot

        def charge(x: float) -> float:
            h = 10.0**-x
            if pk:
                t = np.array([k[i] * h ** (len(pk) - i) for i in range(len(pk) + 1)])
                neg = c * float(np.arange(len(pk) + 1) @ t / t.sum())
            else:
                neg = c
            return b + h - kw / h - neg

        x = _root(charge, -2.0, 16.0)
        return x if acid else -math.log10(kw) - x

    eq = [ca * va * (i + 1) / ct for i in range(max(len(pk), 1))]
    want = (
        _vector(p, "volumes") if p.get("volumes") is not None else np.linspace(0, 1.5 * eq[-1], 16)
    )
    if np.min(want) < 0:
        raise _bad("params.volumes: volumes of titrant in m3, from 0 up.")
    at = [ph(v) for v in eq]
    ctx.units = {"equivalence_volumes": "m3"}
    ctx.formula = "charge balance [Na+] + [H+] = [OH-] + sum(i alpha_i) C, solved for the pH; equivalence n = C V"
    ctx.formatted = (
        "Equivalence at "
        + ", ".join(f"{fmt_sig(v * 1e6)} mL (pH {x:.2f})" for v, x in zip(eq, at, strict=True))
        + f"; pH at the start {ph(0.0):.2f}."
    )
    ctx.warn("Activities taken as concentrations: below about 0.1 mol/L.")
    return {
        "equivalence_volumes": eq,
        "equivalence_pH": at,
        "curve": [[float(v), ph(float(v))] for v in want],
        "half_way_pH": ph(eq[0] / 2),
    }


@op(
    "distillation_stages",
    (
        "alpha",
        "x_feed",
        "x_distillate",
        "x_bottom",
        "q",
        "reflux",
        "reflux_ratio_to_min",
        "feed",
        "efficiency",
    ),
)
def _distillation(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    a, zf, xd, xb = (
        need(p, "alpha", None),
        share(p, "x_feed"),
        share(p, "x_distillate"),
        share(p, "x_bottom"),
    )
    if a <= 1 or not xb < zf < xd < 1:
        raise _bad(
            "alpha above 1, and x_bottom < x_feed < x_distillate < 1 (mole shares of the lighter one)."
        )
    q = qty(p, "q", None, positive=False, default=1.0) or 0.0
    eqy = lambda x: a * x / (1 + (a - 1) * x)  # noqa: E731
    # where the feed line meets the equilibrium
    if abs(q - 1) < 1e-9:
        xe = zf
    else:
        xe = (
            _root(lambda x: eqy(x) - (q * x - zf) / (q - 1), 0.0, 1.0)
            if q <= 0 or q > 1
            else _root(lambda x: (q * x - zf) / (q - 1) - eqy(x), 0.0, zf)
        )
    ye = eqy(xe)
    rmin = (xd - ye) / (ye - xe)
    r = (
        need(p, "reflux", None)
        if p.get("reflux") is not None
        else number(p, "reflux_ratio_to_min", None, 1.3) * rmin
    )
    if r <= rmin * (1 + 1e-9):
        raise _bad(f"The reflux must be above the minimum, {rmin:.4g}.")
    xi = (zf / (q - 1) + xd / (r + 1)) / (q / (q - 1) - r / (r + 1)) if abs(q - 1) > 1e-9 else zf
    yi = r / (r + 1) * xi + xd / (r + 1)
    y, n, feed_at, x, last = xd, 0, None, xd, xd
    while x > xb and n < 500:
        last = x
        x = y / (a - (a - 1) * y)
        n += 1
        if feed_at is None and x < xi:
            feed_at = n
        y = r / (r + 1) * x + xd / (r + 1) if x >= xi else xb + (yi - xb) / (xi - xb) * (x - xb)
    stages = n - 1 + (last - xb) / (last - x)
    nmin = math.log(xd / (1 - xd) * (1 - xb) / xb) / math.log(a)
    d = (zf - xb) / (xd - xb)
    out: dict[str, Any] = {
        "minimum_reflux": rmin,
        "reflux": r,
        "minimum_stages": nmin,
        "stages": stages,
        "feed_stage": feed_at,
        "distillate_share": d,
        "recovery": d * xd / zf,
    }
    text = (
        f"Minimum reflux {fmt_sig(rmin, 4)}, with {fmt_sig(r, 4)}: {fmt_sig(stages, 4)} ideal stages (at "
        f"least {fmt_sig(nmin, 4)}), feed on stage {feed_at}"
    )
    if p.get("efficiency") is not None:
        out["real_trays"] = math.ceil((stages - 1) / share(p, "efficiency") - 1e-9)
        text += f"; {out['real_trays']} real trays and the reboiler"
    if p.get("feed") is not None:
        out |= {
            "distillate": need(p, "feed", None) * d,
            "bottom": need(p, "feed", None) * (1 - d),
            "vapour": need(p, "feed", None) * d * (r + 1),
        }
    ctx.formula = (
        "McCabe-Thiele with y = a x / (1 + (a - 1) x); minimum stages by Fenske; the reboiler counts as "
        "a stage"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "Constant relative volatility and equal molar flows: not for azeotropes. Distilling spirits is "
        "regulated by law, and flammable vapours explode."
    )
    return out


@op("chemical_reactor", ("type", "order", "k", "c0", "Q", "V", "conversion", "tanks", "time"))
def _reactor(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "type", ("batch", "plug_flow", "stirred", "stirred_series"))
    n, k, c0 = _opt(p, "order", None, 1.0), need(p, "k", None), need(p, "c0", None)
    tanks = integer({"tanks": p.get("tanks", 2 if kind == "stirred_series" else 1)}, "tanks")

    if tanks > 1000:
        raise _bad("params.tanks: at most 1000; with more use plug_flow.")

    def left(t: float) -> float:
        """Concentration after the time t, or the residence time t in all."""
        if kind in ("batch", "plug_flow"):
            if n == 1:
                return c0 * math.exp(-k * t)
            b = c0 ** (1 - n) + (n - 1) * k * t
            return b ** (1 / (1 - n)) if b > 0 else 0.0
        c = c0
        for _ in range(tanks):
            c = _root(lambda x, c=c: x + k * t / tanks * x**n - c, 0.0, c) if c > 0 else 0.0
        return c

    q = qty(p, "Q", "flow_rate", need=False)
    if p.get("conversion") is not None:
        x = share(p, "conversion")
        if x >= 1:
            raise _bad("params.conversion is below 1.")
        hi = 1.0
        while left(hi) > c0 * (1 - x):
            hi *= 2
            if hi > 1e15:
                raise ToolError("MATH_ERROR", "This conversion is not reached.")
        t = _root(lambda s: c0 * (1 - x) - left(s), 0.0, hi)
    elif p.get("time") is not None:
        t = need(p, "time", "time")
    else:
        if q is None:
            raise _bad("Give conversion, time, or V with Q.")
        t = need(p, "V", "volume") / q
    c = left(t)
    out: dict[str, Any] = {"time": t, "conversion": 1 - c / c0, "concentration": c}
    text = (
        f"{'Reaction' if kind == 'batch' else 'Residence'} time {fmt_sig(t)} s, conversion "
        f"{fmt_sig(100 * out['conversion'], 4)} %"
    )
    if q is not None and kind != "batch":
        out["volume"] = q * t
        text += f", volume {fmt_sig(q * t)} m3"
    ctx.units = {"time": "s", "volume": "m3"}
    ctx.formula = (
        "rate k c^n; batch and plug flow dc/dt = -k c^n; stirred tank c_in - c = k c^n t; tanks in "
        "series of the same volume"
    )
    ctx.formatted = text + "."
    ctx.warn(
        "One reaction at constant temperature and volume; k in the units of c0 and seconds. An "
        "exothermic reaction can run away: heat removal is another calculation."
    )
    return out


@op("chemical_equilibrium", ("coefficients", "start", "K"))
def _equilibrium(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    raw, st, k = p.get("coefficients"), p.get("start"), need(p, "K", None)
    if (
        not isinstance(raw, dict)
        or not isinstance(st, dict)
        or set(st) - set(raw)
        or not 2 <= len(raw) <= 12
    ):
        raise _bad(
            "params.coefficients {species: number, negative for the reagents} and start {species: concentration}.",
            '{"coefficients": {"N2O4": -1, "NO2": 2}, "start": {"N2O4": 0.1}, "K": 0.0046}',
        )
    nu = {str(s): need({"n": v}, "n", None, positive=False) for s, v in raw.items()}
    c = {s: _opt(st, s, None, 0.0) for s in nu}
    if min(nu.values()) >= 0 or max(nu.values()) <= 0:
        raise _bad("At least one reagent (negative) and one product (positive).")
    hi = min(c[s] / -v for s, v in nu.items() if v < 0)
    lo = -min(c[s] / v for s, v in nu.items() if v > 0)
    if hi - lo <= 0:
        raise _bad("Nothing can react: some reagent and some product are missing.")

    def gap(x: float) -> float:
        total = 0.0
        for s, v in nu.items():
            if v:
                y = c[s] + v * x
                if y <= 0:
                    return math.inf if v < 0 else -math.inf
                total += v * math.log(y)
        return total - math.log(k)

    x = _root(gap, lo, hi)
    end = {s: max(c[s] + v * x, 0.0) for s, v in nu.items()}
    ctx.formula = "K = product(c^coefficient) at c = c0 + coefficient x, solved for the extent x"
    ctx.formatted = (
        "At equilibrium: "
        + ", ".join(f"{s} {fmt_sig(v)}" for s, v in end.items())
        + f" (extent {fmt_sig(x)})."
    )
    ctx.warn("K in the same units as the concentrations; solids and pure liquids are left out.")
    return {"extent": x, "concentrations": end}
