"""Builds src/oce_math_mcp/data/solar_climate.bin.xz from the open store of NASA POWER (CC BY 4.0). Run by hand.

Needs numpy, zarr, fsspec and s3fs: `uv run --with zarr --with s3fs tools/data/solar_climate.py`.
Three maps of 12 months x 180 x 360 cells of one degree, from 89.5 S and 179.5 W: mean irradiance on the horizontal in
W/m2, diffuse share in %, air temperature in C. Whole numbers, differences along the longitude, 16 bits, xz.
"""

from __future__ import annotations

import lzma
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "src/oce_math_mcp/data/solar_climate.bin.xz"
STORE = "s3://nasa-power/{0}/spatial/power_{0}_climatology_spatial_lst.zarr"


def _open(source: str):  # type: ignore[no-untyped-def]
    import fsspec  # pyright: ignore[reportMissingImports]
    import zarr  # pyright: ignore[reportMissingImports]

    return zarr.open_consolidated(fsspec.get_mapper(STORE.format(source), anon=True), mode="r")


def _encode(a: np.ndarray) -> bytes:
    a = np.rint(a).astype(np.int16)
    d = np.diff(a, axis=2, prepend=0)
    d[:, 1:, 0] = a[:, 1:, 0] - a[:, :-1, 0]
    return d.astype("<i2").tobytes()


def _regrid(t: np.ndarray, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    """Bilinear values at the centres of the cells of one degree."""
    t = np.concatenate([t, t[:, :, :1]], 2)
    lon = np.append(lon, 180.0)
    a, b = np.arange(-89.5, 90), np.arange(-179.5, 180)
    i, j = np.searchsorted(lat, a) - 1, np.searchsorted(lon, b) - 1
    u = ((a - lat[i]) / (lat[i + 1] - lat[i]))[:, None]
    v = ((b - lon[j]) / (lon[j + 1] - lon[j]))[None]
    low = t[:, i][:, :, j] * (1 - v) + t[:, i][:, :, j + 1] * v
    high = t[:, i + 1][:, :, j] * (1 - v) + t[:, i + 1][:, :, j + 1] * v
    return low * (1 - u) + high * u


def main() -> None:
    sun, air = _open("syn1deg"), _open("merra2")
    total, diffuse = sun["ALLSKY_SFC_SW_DWN"][:12], sun["ALLSKY_SFC_SW_DIFF"][:12]
    share = np.where(total > 1, diffuse / np.maximum(total, 1), 0).clip(0, 1) * 100
    warm = _regrid(air["T2M"][:12], air["lat"][...], air["lon"][...])
    raw = b"".join(_encode(np.nan_to_num(a)) for a in (total, share, warm))
    OUT.write_bytes(lzma.compress(raw, preset=9 | lzma.PRESET_EXTREME))
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
