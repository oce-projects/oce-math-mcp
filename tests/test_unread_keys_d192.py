"""A key that an operation of geometry or robotics does not read is named in a warning (D192)."""

from __future__ import annotations

from typing import Any

from tests.conftest import call

ARM = {
    "links": [
        {"a": 0.5, "mass": 2.0, "com": [-0.25, 0, 0]},
        {"a": 0.4, "mass": 2.5, "com": [-0.12, 0, 0]},
    ]
}


def warnings(op: str, params: dict[str, Any]) -> str:
    r = call("geom3d_calc", operation=op, params=params)
    assert r["ok"], r
    return " ".join(r["warnings"])


def test_gravity_in_the_wrong_place_is_named() -> None:
    """It gave torques of zero without a word: gravity belongs inside robot."""
    down = [0, -9.80665, 0]
    assert "params.gravity" in warnings(
        "robot_dynamics", {"robot": ARM, "q": [45, 30], "gravity": down}
    )
    right = call(
        "geom3d_calc",
        operation="robot_dynamics",
        params={"robot": ARM | {"gravity": down}, "q": [45, 30]},
    )
    assert right["result"]["torques"][0] > 13 and "Not used" not in " ".join(right["warnings"])


def test_wrong_names_inside_lists_and_objects() -> None:
    assert "params.robot.links[1].lenght" in warnings(
        "robot_fk", {"robot": {"links": [{"a": 1}, {"a": 1, "lenght": 2}]}, "q": [0, 0]}
    )
    assert "params.zzz" in warnings("solid_properties", {"shape": "sphere", "radius": 1, "zzz": 2})


def test_clean_requests_stay_quiet() -> None:
    assert "Not used" not in warnings(
        "solid_properties", {"shape": "box", "size": [1, 2, 3], "density": 1000, "length_unit": "m"}
    )
    parts = [
        {"shape": "sphere", "radius": 1, "position": [0, 0, 1]},
        {"shape": "cylinder", "radius": 1, "height": 2},
    ]
    assert "Not used" not in warnings(
        "composite_properties", {"parts": parts, "density": 1000, "length_unit": "m"}
    )
