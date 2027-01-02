"""D219: the groove of a gasket must leave material on both sides of it."""

import pytest

from tests.test_outdoor_d206 import BOX, mm, run

P = {"section": "round", "height": mm(2), "squeeze": 0.25, "length": 0.36}


def test_groove_needs_a_wider_flange_than_a_thin_wall() -> None:
    r = run("case_gasket", **P)
    assert r["flange_width_min"] == pytest.approx(r["groove_width"] + 2 * 1.2e-3, rel=1e-12, abs=0)
    least = r["flange_width_min"]
    thin = run("case_gasket", **P, flange_width=mm(4))
    assert thin["ok"] is False
    assert thin["groove_lip"] == pytest.approx((4e-3 - r["groove_width"]) / 2, rel=1e-12, abs=0)
    assert run("case_gasket", **P, flange_width=least * 1.001)["ok"] is True
    assert run("case_gasket", **P, flange_width=least * 0.999)["ok"] is False


def test_lip_can_be_chosen_and_flat_gaskets_have_none() -> None:
    r = run("case_gasket", **P, lip=mm(2))
    assert r["flange_width_min"] == pytest.approx(r["groove_width"] + 4e-3, rel=1e-12, abs=0)
    flat = run("case_gasket", **P, groove="no", flange_width=mm(4))
    assert "flange_width_min" not in flat and flat["ok"] is True


def test_sealed_box_gives_the_flange_for_the_groove() -> None:
    p = {**BOX, "wall": mm(4), "depth": 1.5}
    r = run("sealed_box", **p, groove_width=mm(3.08))
    assert r["flange_width_min"] == pytest.approx(5.48e-3, rel=1e-12, abs=0)
    assert r["flange_extra"] == pytest.approx(1.48e-3, rel=1e-9, abs=0)
    wide = run("sealed_box", **{**p, "wall": mm(8)}, groove_width=mm(3.08))
    assert wide["flange_extra"] == 0
    other = run("sealed_box", **p, groove_width=mm(3.08), lip=mm(2))
    assert other["flange_width_min"] == pytest.approx(7.08e-3, rel=1e-12, abs=0)
    assert "flange_width_min" not in run("sealed_box", **p)
