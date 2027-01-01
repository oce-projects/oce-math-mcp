"""Names of products and parts (D202), and the guide docs/NAMING.md that explains them."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from tests.conftest import ROOT, call

GUIDE = (ROOT / "docs/NAMING.md").read_text(encoding="utf-8")
EXAMPLES = json.loads((ROOT / "tests/examples_v062.json").read_text(encoding="utf-8"))


def run(**p: Any) -> dict[str, Any]:
    r = call("eng_calc", operation="design_name", params=p)
    assert r["ok"], r["error"]
    return r["result"]


def bad(**p: Any) -> str:
    r = call("eng_calc", operation="design_name", params=p)
    assert not r["ok"], r
    return r["error"]["message"]


def test_examples() -> None:
    for p in EXAMPLES["design_name"]:
        assert run(**p)


@pytest.mark.parametrize("ends", ["S", "D"])
@pytest.mark.parametrize("position", ["B3", "V6"])
def test_the_code_of_a_gearbox_is_read_back(ends: str, position: str) -> None:
    made = call(
        "eng_calc",
        operation="gearbox_interface",
        params={
            "type": "bevel",
            "size": [80, "mm"],
            "ratios": [3],
            "motor": "NEMA17",
            "output_shaft": [12, "mm"],
            "output_ends": ends,
            "wheel_side": "B",
            "position": position,
        },
    )["result"]["code"]
    r = run(code=made)
    assert (r["family"], r["size_mm"], r["stages"], r["ratio"]) == ("bevel", 80, 1, 3)
    assert (r["motor"], r["output_shaft"]) == ("NEMA 17", "12 mm, key")
    assert (r["output_ends"], r["wheel_side"], r["position"]) == (
        "one" if ends == "S" else "two",
        "B",
        position,
    )
    assert "words" not in r


def test_parts_are_numbered_by_group() -> None:
    parts: list[dict[str, Any]] = [
        {"group": "gears", "name": "pinion", "ratio": 1, "material": "PA6-CF"},
        {"group": "gears", "name": "pinion", "ratio": 3, "material": "bambu_pa6_cf"},
        {"group": "gears", "name": "wheel", "ratio": 4.941},
        {"group": "housing", "name": "case", "quantity": 2},
        {"group": "housing", "name": "cover", "variant": "left"},
    ]
    r = run(product="r80", parts=parts, version="v2.1")
    assert [x["part"] for x in r["parts"]] == [
        "R80-30-PINION-I1-PA6CF-v2.1",
        "R80-30-PINION-I3-PA6CF-v2.1",
        "R80-31-WHEEL-I4P941-v2.1",
        "R80-10-CASE-v2.1",
        "R80-11-COVER-LEFT-v2.1",
    ]
    assert r["parts"][3]["quantity"] == 2 and r["parts"][0]["files"].startswith(
        "R80-30-PINION-I1-PA6CF-v2.1.step"
    )
    assert run(family="planetary", size=60, parts=parts)["product"] == "P60"
    for x in r["parts"]:
        assert re.fullmatch(r"[A-Z0-9-]+-v\d+\.\d+", x["part"])
        back = run(code=x["part"])
        assert back["version"] == "2.1" and back["group"] == x["group"]


def test_refusals() -> None:
    one = [{"group": "gears", "name": "pinion"}]
    assert "same name" in bad(product="R80", parts=one * 2) and "two numbers" in bad(
        product="R80", parts=one, version="new"
    )
    assert "family and the size" in bad(code="final2") and "alone" in bad(code="R80", parts=one)
    assert "letter for the family" in bad(product="box", parts=one) and "group" in bad(
        product="R80", parts=[{"group": "x", "name": "a"}]
    )
    many = [{"group": "gears", "name": f"g{'abcdefghijkl'[i]}"} for i in range(11)]
    assert "ten different parts" in bad(product="R80", parts=many)


def test_every_code_of_the_guide_follows_its_own_rules() -> None:
    codes = set(re.findall(r"`(R80-[^`]+?)`", GUIDE))
    assert len(codes) >= 12
    for code in codes:
        r = run(code=re.sub(r"\.(step|3mf|stl)$", "", code))
        assert r["size_mm"] == 80, code
        if "-v" in code and "PLATE" not in code:
            assert "group" in r and "version" in r, code
