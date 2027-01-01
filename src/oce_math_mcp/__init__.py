"""oce-math-mcp: mathematics MCP server for any language model that can call tools."""

from __future__ import annotations

import os
from importlib import metadata
from pathlib import Path

# Huge pages for the arrays: on a server with its memory in pieces the kernel spends ten times the calculation to make room
# for them (2 s of work in 52 s, measured). Read by numpy when it is imported.
os.environ.setdefault("NUMPY_MADVISE_HUGEPAGE", "0")
# One thread for the linear algebra: the calculations run in several processes, and on a busy server with 44 cores the default, a
# thread for each core, took minutes where one takes seconds.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")


def _read_version() -> str:
    repo_version = Path(__file__).resolve().parents[2] / "VERSION"
    if repo_version.is_file():
        return repo_version.read_text(encoding="utf-8").strip()
    try:
        return metadata.version("oce-math-mcp")
    except metadata.PackageNotFoundError:  # pragma: no cover
        return "0.0.0"


__version__ = _read_version()
