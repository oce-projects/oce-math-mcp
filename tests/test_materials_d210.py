"""Choice and tests of materials (D210): data against what is known, tests against curves made from a known law."""

from __future__ import annotations

import json
import math
from importlib.resources import files
from typing import Any

import numpy as np
import pytest

from oce_math_mcp.tools import eng_material_choice as mat
from tests.conftest import ROOT, call

NEAR = pytest.approx
EXAMPLES = json.loads((ROOT / "tests/examples_v068.json").read_text(encoding="utf-8"))


def mm(x: float) -> list[Any]:
    return [x, "mm"]


def MPa(x: float) -> list[Any]:
    return [x, "MPa"]


def full(op: str, **p: Any) -> dict[str, Any]:
    r = call("eng_calc", operation=op, params=p)
    assert r["ok"], r["error"]
    return r


def run(op: str, **p: Any) -> dict[str, Any]:
    return full(op, **p)["result"]


def bad(op: str, **p: Any) -> str:
    r = call("eng_calc", operation=op, params=p)
    assert not r["ok"], r
    return r["error"]["message"]


# ------------------------------------------------------------------ data of the table


def rows(**p: Any) -> list[dict[str, Any]]:
    return run("material_data", **p)["rows"]


def test_the_table_is_sound() -> None:
    made = files("oce_math_mcp").joinpath("data")
    for name in ("engineering_materials.json", "chemical_resistance.json"):
        text = made.joinpath(name).read_text(encoding="utf-8")
        assert "NaN" not in text and "�" not in text
    data = json.loads(made.joinpath("engineering_materials.json").read_text(encoding="utf-8"))
    assert len(data["rows"]) > 750 and all(u.startswith("http") for u in data["sources"])
    for r in data["rows"]:
        assert (r["source"] is None and r["group"] == "mineral") or 0 <= r["source"] < len(
            data["sources"]
        ), r["name"]
        assert r.get("yield_MPa", 0) <= r.get("tensile_MPa", math.inf), r["name"]
        assert r.get("tensile_MPa", 0) <= r.get("tensile_max_MPa", math.inf), r["name"]
        assert r.get("size_min_mm", 0) <= r.get("size_max_mm", math.inf), r["name"]
        assert r.get("LHV_MJ_kg", 0) <= r.get("HHV_MJ_kg", math.inf), r["name"]
        if r["group"] not in ("pure substance", "fuel", "substance", "mineral", "casting shrinkage", "special metal", "hard metal", "element", "fibre", "bearing metal", "brazing alloy", "low melting alloy", "soft magnetic", "zinc coating", "cooling bath", "magnesium"):  # fmt: skip  # noqa: E501
            for k, low, high in (
                ("E_GPa", 0.2, 250),
                ("density_kg_m3", 850, 9000),
                ("expansion_um_mK", 1, 200),
                ("conductivity_W_mK", 0.1, 400),
                ("heat_J_kgK", 350, 2000),
            ):
                assert low <= r.get(k, low) <= high, (r["name"], k)
        for k in r:
            assert k in mat._PROPS or k in ("name", "group", "number", "condition", "also", "use", "magnetic", "guaranteed", "source", "size_min_mm", "size_max_mm", "borrowed", "middle", "hot_yield"), k  # fmt: skip  # noqa: E501


def test_material_data_known_values() -> None:
    s = rows(name="S355J2", size=mm(10))[0]
    assert (
        s["yield"] == 355e6
        and s["tensile"] == 470e6
        and s["number"] == "1.0577"
        and s["least_values"]
    )
    assert rows(name="S355J2", size=mm(30))[0]["yield"] == 345e6
    # the same steel by its old name, by its number, by the American name
    assert rows(name="St 37-2")[0]["yield"] == 235e6
    for name in ("1.4301", "304", "X5CrNi18-10"):
        assert any(
            r["name"].startswith("1.4301") and r.get("density_kg_m3") == 7900
            for r in rows(name=name, count=30)
        ), name
    c = rows(name="42CrMo4", size=mm(30))[0]
    assert (c["yield"], c["tensile"], c["E"]) == (750e6, 1000e6, 210e9) and c["source"].startswith(
        "http"
    )
    al = rows(name="aluminium", group="pure substance")[0]
    assert (
        al["melting_C"] == 660
        and al["density_kg_m3"] == 2702
        and al["expansion_um_mK"] == NEAR(25e-6)
    )
    assert rows(name="diamond")[0]["mohs"] == 10 and rows(name="hydrogen", group="fuel")[0][
        "LHV"
    ] == NEAR(120e6, rel=0.01)


def test_material_data_choice_of_rows() -> None:
    whole = run("material_data", name="42CrMo4", count=50)
    sized = run("material_data", name="42CrMo4", size=mm(30), count=50)
    assert (
        sized["found"] + sized["other_sizes"] == whole["found"] == len(whole["rows"])
        and sized["other_sizes"] > 0
    )
    assert run("material_data", name="42CrMo4", count=1)["found"] == whole["found"]
    assert all("+A" in r["name"] for r in rows(name="16MnCr5", condition="+A"))
    assert "give size" in str(full("material_data", name="42CrMo4")) and "typical" in str(
        full("material_data", name="POM")
    )
    assert "give size" not in str(full("material_data", name="42CrMo4", size=mm(30))["warnings"])
    assert "more rows" in full("material_data", group="fuel", count=2)["formatted"]
    assert (
        rows(name="Ergal")[0]["density_kg_m3"] == 2800
        and "of_the_same_metal" in rows(name="42CrMo4", size=mm(30), count=9)[1]
    )
    for p, word in (({"name": "rubber"}, "family"), ({"name": "steel"}, "family"), ({}, "params.group"), ({"name": "unobtainium"}, "not in the table"), ({"name": "42CrMo5"}, "42CrMo4"), ({"name": 3}, "in words"), ({"name": "16MnCr5", "size": 0.005}, "sizes in the table"), ({"name": "16MnCr5", "condition": "gold"}, "+FP")):  # fmt: skip  # noqa: E501
        assert word in bad("material_data", **p), p


def test_material_select() -> None:
    data = {r["name"]: r for r in mat._tables()["engineering_materials"]["rows"]}
    p = dict(groups=["aluminium", "structural steel", "titanium"], yield_min=MPa(200), size=mm(10))
    for goal in mat._GOALS:
        if goal in ("heat_sink", "still_with_heat", "least_thermal_stress"):
            continue
        r = run("material_select", goal=goal, count=50, **p)
        index = [m["index"] for m in r["materials"]]
        assert (
            index == sorted(index, reverse=True)
            and r["materials"][0]["share_of_best"] == 1
            and r["hold"] == len(index)
        )
        for m in r["materials"]:
            row = data[m["name"]]
            assert row["yield_MPa"] >= 200 and row.get("size_min_mm", 0) <= 10 <= row.get("size_max_mm", math.inf) and row["group"] in p["groups"]  # fmt: skip  # noqa: E501
    top = run("material_select", goal="light_strong_beam", **p)["materials"][0]
    assert top["index"] == NEAR(top["yield"] ** (2 / 3) / top["density_kg_m3"])
    assert run("material_select", goal="light_strong_tie", **p)["materials"][0]["index"] == NEAR(max(m["yield"] / m["density_kg_m3"] for m in run("material_select", goal="light_strong_tie", count=99, **p)["materials"]))  # fmt: skip  # noqa: E501


def test_indices_of_merit() -> None:
    r = {
        "yield_MPa": 300,
        "E_GPa": 70,
        "density_kg_m3": 2700,
        "conductivity_W_mK": 150,
        "expansion_um_mK": 23,
    }
    y, e, rho, k, a = 3e8, 7e10, 2700, 150, 23e-6
    want = {
        "light_strong_tie": y / rho, "light_strong_beam": y ** (2 / 3) / rho, "light_strong_panel": y**0.5 / rho, "light_stiff_tie": e / rho,  # noqa: E501
        "light_stiff_beam": e**0.5 / rho, "light_stiff_panel": e ** (1 / 3) / rho, "spring": y * y / e, "flexure": y / e, "heat_sink": k / rho,  # noqa: E501
        "still_with_heat": k / a, "least_thermal_stress": y / e / a,
    }  # fmt: skip
    assert set(want) == set(mat._GOALS) and all(mat.merit(g, r) == NEAR(v) for g, v in want.items())
    # a beam as strong and as light as it can: the mass goes with rho / y^(2/3), worked out from the section
    for yy, rr in ((3e8, 2700.0), (7e8, 7800.0)):
        side = (6 * 1000 / yy) ** (1 / 3)
        assert rr * side**2 * mat.merit("light_strong_beam", {"yield_MPa": yy / 1e6, "density_kg_m3": rr}) == NEAR(6000 ** (2 / 3))  # fmt: skip  # noqa: E501


def test_material_select_limits() -> None:
    p = dict(goal="light_stiff_beam", count=99)
    hot = run("material_select", groups=["plastic"], T_service=150, **p)
    assert 0 < hot["hold"] < run("material_select", groups=["plastic"], **p)["hold"] and all(m["T_max_C"] >= 150 for m in hot["materials"])  # fmt: skip  # noqa: E501
    assert all(
        m["density_kg_m3"] <= 2000
        for m in run("material_select", density_max=2000, **p)["materials"]
    )
    assert all(
        m["E"] >= 200e9 for m in run("material_select", E_min=[200, "GPa"], **p)["materials"]
    )
    still = {m["group"] for m in run("material_select", magnetic="no", **p)["materials"]}
    assert "aluminium" in still and "structural steel" not in still and "cast iron" not in still
    assert "aluminium" not in {
        m["group"] for m in run("material_select", magnetic="yes", **p)["materials"]
    }
    cheap = run(
        "material_select",
        groups=["aluminium", "titanium"],
        prices={"aluminium": 5, "titanium": 40},
        **p,
    )
    first = cheap["materials"][0]
    assert first["group"] == "aluminium" and first["index"] == NEAR(
        math.sqrt(first["E"]) / first["density_kg_m3"] / 5
    )
    only = run("material_select", prices={"aluminium": 5}, **p)
    assert {m["group"] for m in only["materials"]} == {"aluminium"} and only[
        "rows_without_data"
    ] > 100
    for q, word in (({"goal": "cheap"}, "one of"), ({"goal": "flexure", "groups": ["wood"]}, "a list of"), ({"goal": "flexure", "yield_min": 9e9}, "Loosen"), ({"goal": "flexure", "prices": {"aluminium": 5}}, "weight counts"), ({"goal": "spring", "prices": {"gold": 5}}, "by family")):  # fmt: skip  # noqa: E501
        assert word in bad("material_select", **q), q


# ------------------------------------------------------------------ names


@pytest.mark.parametrize(
    ("name", "mix"),
    [
        ("42CrMo4", {"C": 0.42, "Cr": 1}), ("16MnCr5", {"C": 0.16, "Mn": 1.25}), ("100Cr6", {"C": 1, "Cr": 1.5}), ("18CrNiMo7-6", {"C": 0.18, "Cr": 1.75, "Ni": 1.5}),  # noqa: E501
        ("11SMnPb30", {"C": 0.11, "S": 0.3}), ("27MnCrB5-2", {"C": 0.27, "Mn": 1.25, "Cr": 0.5}), ("X5CrNi18-10", {"C": 0.05, "Cr": 18, "Ni": 10}),  # noqa: E501
        ("X2CrNiMo17-12-2", {"C": 0.02, "Cr": 17, "Ni": 12, "Mo": 2}), ("C45E", {"C": 0.45}), ("HS6-5-2", {"W": 6, "Mo": 5, "V": 2}), ("HS6-5-2-5", {"W": 6, "Mo": 5, "V": 2, "Co": 5}),  # noqa: E501
        ("CuZn39Pb3", {"Zn": 39, "Pb": 3}), ("CuSn12", {"Sn": 12}), ("13CrMo4-5", {"C": 0.13, "Cr": 1, "Mo": 0.5}),
    ],
)  # fmt: skip
def test_names_by_composition(name: str, mix: dict[str, float]) -> None:
    got = run("material_name", name=name)["composition"]
    assert set(got) == set(mix) and all(got[k] == NEAR(v) for k, v in mix.items())


def test_names_by_strength() -> None:
    s = run("material_name", name="S355J2+N")
    assert (
        s["yield"] == 355e6 and s["grade"] == ["27 J at -20 C"] and s["treatment"] == ["normalised"]
    )
    assert run("material_name", name="S690QL")["grade"] == ["quenched and tempered, 30 J at -40 C"] and run("material_name", name="S355J2W")["grade"][1] == "weather resistant"  # fmt: skip  # noqa: E501
    assert run("material_name", name="P265GH")["kind"] == "steel for pressure" and run("material_name", name="Y1770")["tensile"] == 1770e6  # fmt: skip  # noqa: E501
    i = run("material_name", name="EN-GJS-400-18-LT")
    assert i["tensile"] == 400e6 and i["elongation_pct"] == 18 and "spheroidal" in i["kind"]
    a = run("material_name", name="EN AW-6082 T6")
    assert a["temper"] == "quenched and aged in the oven" and "silicon" in a["series"] and run("material_name", name="5083-O")["temper"] == "annealed"  # fmt: skip  # noqa: E501
    z = run("material_name", name="DX51D+Z275")
    assert z["coating_mass"] == 0.275 and z["coating_side"] == NEAR(19.3e-6, rel=3e-3) and z["treatment"] == ["hot dip galvanized"]  # fmt: skip  # noqa: E501
    assert run("material_name", name="G20Mn5")["cast"] and "cast" not in run(
        "material_name", name="20Mn5"
    )
    assert run("material_name", name="X2CrNiMo17-12-2")["PREN"] == NEAR(23.6) and run("material_name", name="X153CrMoV12")["kind"] == "high alloy steel"  # fmt: skip  # noqa: E501
    assert (
        run("material_name", name="42CrMo4")["also_has"] == ["Mo"]
        and "brass" in run("material_name", name="CuZn37")["kind"]
    )
    for name, word in (
        ("1.7225", "material_data"),
        ("hello", "material_data"),
        ("42QxMo4", "elements"),
        ("", "name to read"),
    ):
        assert word in bad("material_name", name=name), name


# ------------------------------------------------------------------ chemicals, corrosion, wear


def test_chemical_resistance() -> None:
    a = run("chemical_resistance", medium="acetone")
    assert (
        a["rows"][0]["medium"] == "Acetone"
        and "EPDM" in a["rows"][0]["good"]
        and a["rows"][0]["ratings"]["NBR"] == "D"
    )
    table = mat._tables()["chemical_resistance"]["media"]
    name = next(
        m for m, v in table.items() if v.get("PP-H 20 C") == "A" and v.get("PP-H 50 C") == "B"
    )
    assert run("chemical_resistance", medium=name, material="PP")["rows"][0]["ratings"] == {
        "PP-H": "A"
    }
    assert run("chemical_resistance", medium=name, material="PP", T=45)["rows"][0]["ratings"] == {
        "PP-H": "B"
    }
    assert "stops at 50" in str(full("chemical_resistance", medium=name, T=80)["warnings"]) and "at 50 C" in str(full("chemical_resistance", medium=name, T=45)["warnings"])  # fmt: skip  # noqa: E501
    assert run("chemical_resistance", medium="acetone", material="Viton")["rows"][0]["ratings"] == {
        "FKM": "D"
    }
    for p, word in (({"medium": "moon dust"}, "not in the table"), ({"medium": "acetone", "material": "wood"}, "one of"), ({}, "in English"), ({"medium": "acetonx"}, "near")):  # fmt: skip  # noqa: E501
        assert word in bad("chemical_resistance", **p), p


def test_corrosion_rate() -> None:
    year = 365.25 * 86400
    r = run(
        "corrosion_rate",
        mass_loss=0.003,
        area=0.02,
        time=[90, "day"],
        density=7850,
        thickness=mm(6),
        life=20 * year,
    )
    assert r["loss_per_year"] == NEAR(0.003 / 7850 / 0.02 / 90 * 365.25) and r["allowance"] == NEAR(20 * r["loss_per_year"]) and r["ok"]  # fmt: skip  # noqa: E501
    assert r["time_to_hole"] == NEAR(0.006 / r["rate"])
    # 1 uA/cm2 on iron is 0.0116 mm in a year, as every handbook of corrosion says
    i = dict(current_density=[1, "uA/cm2"], M=[55.845, "g/mol"], electrons=2, density=7870)
    assert run("corrosion_rate", **i)["loss_per_year"] == NEAR(11.6e-6, rel=4e-3)
    assert run("corrosion_rate", cathode_ratio=10, **i)["loss_per_year"] == NEAR(116e-6, rel=4e-3)
    assert not run("corrosion_rate", rate=[1, "mm/year"], thickness=mm(5), life=10 * year)["ok"] and run("corrosion_rate", rate=[1, "mm/year"])["loss_per_year"] == NEAR(1e-3)  # fmt: skip  # noqa: E501
    assert "one of mass_loss" in bad("corrosion_rate", rate=1e-10, mass_loss=1) and "does not count" in bad("corrosion_rate", rate=1e-10, area=1)  # fmt: skip  # noqa: E501


def test_wear_rate() -> None:
    w = run("wear_rate", F=200, K=1e-5, hardness=2e9, distance=5e4, area=4e-4, depth_max=mm(0.5))
    assert w["volume"] == NEAR(1e-5 * 200 * 5e4 / 2e9) and w["depth"] == NEAR(w["volume"] / 4e-4) and w["ok"] and w["distance_allowed"] == NEAR(5e4 * 0.5e-3 / w["depth"])  # fmt: skip  # noqa: E501
    v = run("wear_rate", F=200, k=w["wear_factor"], speed=0.5, time=2e5, duty=0.5)
    assert v["distance"] == NEAR(5e4) and v["volume"] == NEAR(w["volume"])
    back = run("wear_rate", F=200, volume=w["volume"], distance=5e4, hardness=2e9)
    assert back["K"] == NEAR(1e-5) and back["wear_factor"] == NEAR(w["wear_factor"])
    assert not run(
        "wear_rate", F=200, K=1e-5, hardness=2e9, distance=5e5, area=4e-4, depth_max=mm(0.5)
    )["ok"]
    for p, word in ((dict(k=1e-15, K=1e-5, distance=1), "leave out K"), (dict(volume=1e-9, k=1e-15, distance=1), "what is found"), (dict(k=1e-15, distance=1, speed=1), "Give distance"), (dict(k=1e-15, distance=1, depth_max=1), "needs area")):  # fmt: skip  # noqa: E501
        assert word in bad("wear_rate", F=1, **p), p


def test_sliding_material() -> None:
    table = mat._tables()["engineering_materials"]["sliding"]["rows"]
    r = run("sliding_material", F=300, area=[6, "cm2"], speed=0.2, depth_max=mm(0.3))
    assert (
        r["p"] == NEAR(5e5)
        and r["pv"] == NEAR(1e5)
        and r["ok"]
        and len(r["materials"]) == len(table)
    )
    for m in r["materials"]:
        t = table[m["material"]]
        uses = [
            0.5 / t["p_MPa"] if "p_MPa" in t else 0,
            0.2 / t.get("v", 1e9),
            0.1 / t["pv_MPa_m_s"] if "pv_MPa_m_s" in t else 0,
        ]
        assert m["use"] == NEAR(max(uses)) and m["limit"] == ("pressure", "speed", "pv")[int(np.argmax(uses))] and m["ok"] == (max(uses) <= 1)  # fmt: skip  # noqa: E501
    pom = next(m for m in r["materials"] if m["material"] == "Acetal POM")
    assert (
        pom["depth_per_km"] == NEAR(1.3e-15 * 5e5 * 1000)
        and pom["distance"] == NEAR(0.3e-3 / (1.3e-15 * 5e5))
        and pom["ok"]
    )
    hot = {
        m["material"]: m["ok"]
        for m in run("sliding_material", p=5e5, speed=0.2, T=[200, "C"])["materials"]
    }
    assert hot["PTFE filled"] and not hot["Acetal POM"]
    none = full("sliding_material", p=[500, "MPa"], speed=5)
    assert not none["result"]["ok"] and "none holds dry" in none["formatted"].lower()
    assert len(run("sliding_material", p=1e5, speed=0.1, material="Wood")["materials"]) == 1 and "Nylon" in bad("sliding_material", p=1, speed=1, material="gold")  # fmt: skip  # noqa: E501
    assert "Give p, or F" in bad("sliding_material", p=1, F=1, area=1, speed=1)


def test_galvanic_pair() -> None:
    def who(*m: str) -> tuple[str, str]:
        r = run("galvanic_pair", metals=list(m))
        return r["corrodes"], r["protected"]

    assert who("copper", "steel") == ("Steel", "Copper") and who("zinc", "steel") == ("Zinc plating", "Steel") and who("graphite", "aluminum", "titanium") == ("Aluminium", "Graphite")  # fmt: skip  # noqa: E501
    assert who("304", "aluminium")[0] == "Aluminium" and "the first is used" in str(full("galvanic_pair", metals=["stainless steel 304", "tin"])["warnings"])  # fmt: skip  # noqa: E501
    r = run("galvanic_pair", metals=["magnesium", "graphite"])
    assert r["steps_apart"] == len(mat._tables()["engineering_materials"]["galvanic"]["order"]) - 1 and r["order"] == ["Graphite", "Magnesium"]  # fmt: skip  # noqa: E501
    assert "no couple" in full("galvanic_pair", metals=["tin", "tin"])["formatted"] and "not in the series" in bad("galvanic_pair", metals=["tin", "wood"]) and "two metals" in bad("galvanic_pair", metals=["tin"])  # fmt: skip  # noqa: E501


# ------------------------------------------------------------------ tests


def test_tensile_test_from_a_curve_that_is_known() -> None:
    # Hollomon: true stress = 700 MPa e^0.15, E = 200 GPa; necking at e = n
    n, k, e = 0.15, 700e6, 200e9
    plastic = np.concatenate([np.geomspace(1e-7, 1e-3, 120), np.linspace(1.1e-3, 0.3, 1500)])
    true = k * plastic**n
    total = plastic + true / e
    strain, stress = np.expm1(total), true / np.exp(total)
    first = np.linspace(0, strain[0], 60)[:-1]
    x, y = np.concatenate([first, strain]), np.concatenate([first * stress[0] / strain[0], stress])
    curve = [[float(a), float(b)] for a, b in zip(x, y, strict=True)]
    r = run("tensile_test", curve=curve, E=e)
    assert r["hardening_n"] == NEAR(n, rel=2e-3) and r["hardening_K"] == NEAR(k, rel=3e-3)
    assert r["Rm"] == NEAR(k * n**n / math.exp(n), rel=5e-3) and r["uniform_strain"] == NEAR(
        math.expm1(n), rel=0.03
    )
    assert r["proof_stress"] == NEAR(k * 0.002**n, rel=5e-3) and r["energy"] == NEAR(
        float(np.trapezoid(y, x))
    )
    # a slack at the start of the machine does not move the proof stress
    slack = [[a + 0.004, b] for a, b in curve]
    soft = run("tensile_test", curve=slack)
    part = [[a, b] for a, b in curve if b < 1.5e8]
    fixed = run("tensile_test", curve=curve)
    for k in ("uniform_strain", "hardening_n", "hardening_K"):
        assert soft[k] == NEAR(fixed[k], rel=6e-3) and soft[k] != 0
    assert soft["uniform_strain"] == NEAR(fixed["uniform_strain"], rel=1e-5)
    assert soft["E"] == NEAR(run("tensile_test", curve=curve)["E"], rel=1e-6) and soft["proof_stress"] == NEAR(run("tensile_test", curve=curve)["proof_stress"], rel=1e-6)  # fmt: skip  # noqa: E501
    assert len(part) > 5 and "proof_stress" not in run("tensile_test", curve=part, E=e)
    d = run(
        "tensile_test",
        d=mm(10),
        L0=mm(50),
        E=e,
        forces=[[a * 0.05, b * math.pi / 4 * 1e-4] for a, b in curve],
    )
    assert d["proof_stress"] == NEAR(r["proof_stress"]) and d["Rm"] == NEAR(r["Rm"])


def test_tensile_test_by_hand() -> None:
    t = run(
        "tensile_test",
        b=mm(20),
        t=mm(5),
        L0=mm(56.5),
        F_yield=3e4,
        F_max=5e4,
        L_end=mm(70),
        area_end=[40, "mm2"],
    )
    assert t["yield"] == NEAR(3e8) and t["Rm"] == NEAR(5e8) and t["yield_ratio"] == NEAR(0.6) and t["elongation"] == NEAR(70 / 56.5 - 1) and t["reduction"] == NEAR(0.6) and t["gauge_factor"] == NEAR(5.65)  # fmt: skip  # noqa: E501
    assert "not 5.65" not in str(
        full("tensile_test", d=mm(10), L0=mm(50), F_max=4e4, L_end=mm(60))["warnings"]
    )
    c = run("tensile_test", d=mm(10), F_max=4e4, d_end=mm(6))
    assert c["reduction"] == NEAR(0.64) and "5.65" in str(full("tensile_test", d=mm(10), L0=mm(100), F_max=4e4, L_end=mm(120))["warnings"])  # fmt: skip  # noqa: E501
    for p, word in ((dict(d=0.01, F_max=1, F_yield=2), "above F_max"), (dict(d=0.01, F_max=1, d_end=0.02), "smaller"), (dict(d=0.01, F_max=1, L0=1, L_end=0.5), "longer"), (dict(curve=[[0, 1], [1, 2]]), "5 points"), (dict(curve=[[0, 1]] * 9, d=1), "leave out"), (dict(curve=[[0.01 * i, 1e6 * i] for i in range(9)], d_end=1), "needs the sizes")):  # fmt: skip  # noqa: E501
        assert word in bad("tensile_test", **p), p


def test_impact_transition() -> None:
    t = list(range(-100, 61, 20))
    points = [[x, 5 + 60 * (1 + math.tanh((x + 30) / 25))] for x in t]
    r = run("impact_transition", points=points, lower=5, T_service=-20)
    assert (
        r["upper_shelf"] == NEAR(125, rel=1e-4)
        and r["T_middle"] == NEAR(-30, abs=0.01)
        and r["spread"] == NEAR(25, rel=1e-3)
    )
    assert r["T_energy"] == NEAR(-30 + 25 * math.atanh(22 / 60 - 1), abs=0.02) and r["energy_service"] == NEAR(5 + 60 * (1 + math.tanh(0.4)), rel=1e-4) and r["ok"] and r["rms"] < 0.01  # fmt: skip  # noqa: E501
    rough = [[x, e + (1 if i % 2 else -1)] for i, (x, e) in enumerate(points)]
    off = run("impact_transition", points=rough, lower=2)
    fit = [
        2 + (off["upper_shelf"] - 2) / 2 * (1 + math.tanh((x - off["T_middle"]) / off["spread"]))
        for x, _ in rough
    ]
    assert off["rms"] == NEAR(
        math.sqrt(sum((a - e) ** 2 for a, (_, e) in zip(fit, rough, strict=True)) / len(rough))
    )
    cold = run("impact_transition", points=points, lower=5, T_service=-90)
    assert not cold["ok"] and "T_energy" not in run(
        "impact_transition", points=points, lower=5, energy=300
    )
    far = full("impact_transition", points=[[x, e] for x, e in points if x >= -20], lower=5)
    assert "outside the tests" in str(far["warnings"]) and "outside the tests" not in str(full("impact_transition", points=points, lower=5)["warnings"])  # fmt: skip  # noqa: E501
    assert "below every point" in bad("impact_transition", points=points, lower=50) and "at least 5" in bad("impact_transition", points=points[:3])  # fmt: skip  # noqa: E501


def test_small_choices() -> None:
    # of one metal the best row is shown, once
    r = run("material_select", goal="light_strong_tie", groups=["heat treatable steel"], count=99)[
        "materials"
    ]
    grade = [m for m in r if m["name"].startswith("42CrMo4")]
    every = [x["yield_MPa"] * 1e6 / x["density_kg_m3"] for x in mat._tables()["engineering_materials"]["rows"] if x["name"].startswith("42CrMo4") and "yield_MPa" in x]  # fmt: skip  # noqa: E501
    assert len(grade) == 1 and grade[0]["index"] == NEAR(max(every)) and max(every) > min(every)
    for t, warned in ((90, False), (150, True)):
        assert (
            "room temperature"
            in str(full("material_select", goal="flexure", T_service=t)["warnings"])
        ) is warned
    assert not any("is used" in w for w in full("galvanic_pair", metals=["steel", "copper"])["warnings"]) and run("galvanic_pair", metals=["steel", "copper"])["steps_apart"] == 3  # fmt: skip  # noqa: E501
    low = run("impact_transition", points=[[-60, 10], [-40, 15], [-20, 45], [0, 95], [20, 120]])
    assert low["lower_shelf"] == NEAR(9)
    only = full("chemical_resistance", medium="Acetone, pure")
    assert (
        "other rows" not in only["formatted"]
        and "other rows" in full("chemical_resistance", medium="acetone")["formatted"]
    )
    edge = mat._holds({"size_min_mm": 16, "size_max_mm": 40}, 0.016)
    assert (
        edge
        and not mat._holds({"size_min_mm": 16}, 0.0159)
        and not mat._holds({"size_max_mm": 40}, 0.0401)
    )


def test_steel_phases() -> None:
    m = {"C": 0.42, "Si": 0.25, "Mn": 0.75, "Cr": 1.05, "Mo": 0.22}
    r = run("steel_phases", composition=m, cooling_rate=100)
    # the data sheets of 42CrMo4 give Ac1 about 745, Ac3 about 790, Ms about 320 C
    assert r["Ac1"] == NEAR(723 - 10.7 * 0.75 + 29.1 * 0.25 + 16.9 * 1.05) and r["Ac1"] == NEAR(745, abs=15) and r["Ac3"] == NEAR(790, abs=15) and r["Ms"] == NEAR(320, abs=15)  # fmt: skip  # noqa: E501
    assert r["Ac3"] == NEAR(910 - 203 * math.sqrt(0.42) + 44.7 * 0.25 + 31.5 * 0.22) and r["Ms"] == NEAR(539 - 423 * 0.42 - 30.4 * 0.75 - 12.1 * 1.05 - 7.5 * 0.22)  # fmt: skip  # noqa: E501
    assert r["Bs"] == NEAR(830 - 270 * 0.42 - 90 * 0.75 - 70 * 1.05 - 83 * 0.22) and r["T_quench"] == NEAR([r["Ac3"] + 30, r["Ac3"] + 50])  # fmt: skip  # noqa: E501
    lg = math.log10(3.6e5)
    assert r["through"] and r["hardness_martensite"] == NEAR(
        127 + 949 * 0.42 + 27 * 0.25 + 11 * 0.75 + 16 * 1.05 + 21 * lg
    )
    assert r["hardness_ferrite_pearlite"] == NEAR(42 + 223 * 0.42 + 53 * 0.25 + 30 * 0.75 + 7 * 1.05 + 19 * 0.22 + (10 - 19 * 0.25 + 8 * 1.05) * lg)  # fmt: skip  # noqa: E501
    hot = r["T_quench"][1]
    assert r["critical_rate"] == NEAR(10 ** (9.81 - (4.62 * 0.42 + 1.05 * 0.75 + 0.5 * 1.05 + 0.66 * 0.22 + 0.00183 * hot)) / 3600)  # fmt: skip  # noqa: E501
    plain = run("steel_phases", composition={"C": 0.2, "Mn": 0.6}, cooling_rate=20)
    assert not plain["through"] and plain["critical_rate"] > r["critical_rate"]
    longer = run("steel_phases", composition=m, hold=[4, "h"])
    same = 1 / (1 / (hot + 273.15) - 4.575 / 110000 * math.log10(4)) - 273.15
    assert (
        longer["critical_rate"] / r["critical_rate"] == NEAR(10 ** (-0.00183 * (same - hot)))
        and same > hot
    )
    rich = run(
        "steel_phases",
        composition={"C": 0.3, "Ni": 2, "V": 0.1, "W": 0.5, "Si": 0.2},
        cooling_rate=10,
    )
    lg = math.log10(3.6e4)
    assert rich["critical_rate"] == NEAR(
        10 ** (9.81 - (4.62 * 0.3 + 0.54 * 2 + 0.00183 * rich["T_quench"][1])) / 3600
    )
    assert rich["Ac3"] == NEAR(910 - 203 * math.sqrt(0.3) - 30.4 + 8.94 + 10.4 + 6.55) and rich["Ac1"] == NEAR(723 - 33.8 + 5.82 + 3.19) and rich["Ms"] == NEAR(539 - 126.9 - 35.4) and rich["Bs"] == NEAR(830 - 81 - 74)  # fmt: skip  # noqa: E501
    assert rich["hardness_ferrite_pearlite"] == NEAR(42 + 66.9 + 10.6 + 25.2 + (10 - 3.8 + 8 + 13) * lg) and rich["hardness_martensite"] == NEAR(127 + 284.7 + 5.4 + 16 + 21 * lg)  # fmt: skip  # noqa: E501


def test_lever_rule() -> None:
    e = run("steel_phases", composition={"C": 0.77})
    assert (
        e["pearlite"] == NEAR(1) and run("steel_phases", composition={"C": 0.01})["pearlite"] == 0
    )
    f = run("steel_phases", composition={"C": 0.45})
    assert f["pearlite"] * 0.77 + f["ferrite_free"] * 0.022 == NEAR(0.45) and f["pearlite"] + f[
        "ferrite_free"
    ] == NEAR(1)
    h = run("steel_phases", composition={"C": 1.2})
    assert (
        h["pearlite"] * 0.77 + h["cementite_free"] * 6.67 == NEAR(1.2)
        and "Ac3" not in h
        and h["T_quench"][0] == NEAR(753)
    )
    assert "rough value" in str(full("steel_phases", composition={"C": 1.2})["warnings"]) and "data sheet" in str(full("steel_phases", composition={"C": 0.4})["warnings"])  # fmt: skip  # noqa: E501
    for p, word in (({"composition": {"Mn": 1}}, "C is needed"), ({"composition": {"C": 3}}, "cast iron"), ({"composition": {"C": 0.4, "Xx": 1}}, "percent"), ({"composition": {"C": 0.4}, "T_austenite": [600, "C"]}, "below Ac1")):  # fmt: skip  # noqa: E501
        assert word in bad("steel_phases", **p), p
