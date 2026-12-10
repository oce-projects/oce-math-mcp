"""Every input key that an eng_calc operation accepts is written in its rows of the spec.

A row of an operation starts with "| `op` |" or "| `op`, `mode` |". A model reads the spec (and the
dataset built from it) to learn the keys: a key that the code accepts but the spec never names is a
key the model cannot learn.
"""

from __future__ import annotations

import pytest

from oce_math_mcp.tools import eng_calc  # noqa: F401  (fills OPS)
from oce_math_mcp.tools.eng_base import OPS
from tests.conftest import ROOT

SPEC = (ROOT / "docs" / "spec" / "SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8").splitlines()


def _rows(name: str) -> str:
    return " ".join(
        ln for ln in SPEC if ln.startswith(f"| `{name}` |") or ln.startswith(f"| `{name}`,")
    )


@pytest.mark.parametrize("name", sorted(OPS))
def test_every_key_is_in_the_spec(name: str) -> None:
    rows = _rows(name)
    assert rows, f"no spec row for {name}"
    missing = sorted(k for k in OPS[name][1] if f"`{k}`" not in rows)
    assert not missing, f"{name}: {missing}"
