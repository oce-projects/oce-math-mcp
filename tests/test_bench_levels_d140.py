"""D140: calls that a local model wrote in the bench of levels 3-29 (2026-12-22) and that were refused."""

from __future__ import annotations

import math

import pytest

from tests.conftest import call, ok


@pytest.mark.parametrize(
    ("expr", "names", "ics"),
    [
        ("y' = -2*y + 4", ["t", "y"], {"y(0)": 1}),
        ("y' = -2*y + 4", ["y", "t"], {"y(0)": 1}),
        ("y' = -2*y + 4", ["y"], {"y(0)": 1}),
        ("y' = -2*y + 4", None, {"y(0)": 1}),
        ("dy/dt = -2*y + 4", ["t", "y"], {"y(0)": 1}),
        ("diff(y, t) = -2*y + 4", ["t", "y"], {"y(0)": "1"}),
        ("diff(y(t), t) = -2*y(t) + 4", ["t", "y(t)"], {"y(0)": 1}),
        ("y'(t) = -2*y(t) + 4", ["t", "y"], {"y(0)": 1}),
    ],
)
def test_every_way_to_write_an_ode(expr: str, names: list[str] | None, ics: dict) -> None:
    args = {"operation": "ode", "expr": expr, "ics": ics, "bounds": [0, 1.5]}
    r = ok("math_solve", **args, **({"variables": names} if names else {}))
    assert r["verified"] is True
    assert float(r["values"][-1].split("=")[1]) == pytest.approx(2 - math.exp(-3), rel=1e-12)


def test_second_order_and_system() -> None:
    want = math.exp(-1.2) * (2 * math.cos(1.8) + 5 / 3 * math.sin(1.8))
    for expr in (
        "y'' + 4*y' + 13*y = 0",
        "d2y/dt2 + 4*dy/dt + 13*y = 0",
        "d^2y/dt^2 + 4 dy/dt + 13*y = 0".replace("4 ", "4*"),
    ):
        r = ok(
            "math_solve",
            operation="ode",
            expr=expr,
            variables=["t", "y"],
            ics={"y(0)": 2, "y'(0)": 1},
            bounds=[0, 0.6],
        )
        assert float(r["values"][-1].split("=")[1]) == pytest.approx(want, rel=1e-12)
    r = ok(
        "math_solve",
        operation="ode",
        expr="x' = y; y' = -x",
        variables=["x", "y", "t"],
        ics={"x(0)": 0, "y(0)": 1},
    )
    assert r["verified"] is True and "sin(t)" in r["solution"]
    r = ok(
        "math_solve",
        operation="ode",
        expr="y' = -x; x' = y",
        variables=["x", "y", "t"],
        ics={"x(0)": 0, "y(0)": 1},
    )
    assert r["solution"].startswith("x(t)")  # the order of `variables`, not of the equations


def test_the_independent_variable_is_not_guessed_wrong() -> None:
    r = ok(
        "math_solve",
        operation="ode",
        expr="y' = x + y",
        variables=["y", "x"],
        ics={"y(0)": 1},
        bounds=[1.2],
    )
    assert float(r["values"][0].split("=")[1]) == pytest.approx(2 * math.exp(1.2) - 2.2, rel=1e-12)
    assert "values" not in ok(
        "math_solve", operation="ode", expr="y' = y", variables=["y", "x"], bounds=[1]
    )  # C1 left


def test_laplace_of_a_function_of_s() -> None:
    err = call("math_solve", operation="laplace", expr="1/(s + 2)", variables=["s", "t"])["error"]
    assert err["code"] != "INTERNAL_ERROR"
    err = call("math_solve", operation="laplace", expr="1/(s + 2)")["error"]
    assert "inv_laplace" in err["message"]


def test_solve_takes_an_inequality_and_a_system_as_json() -> None:
    r = ok("math_solve", operation="solve", expr="2*x^2 - 11*x + 5 < 0", variables=["x"])
    assert r["verified"] is True and "1/2" in r["solution_set"] and "5" in r["solution_set"]
    r = ok(
        "math_solve",
        operation="solve_system",
        expr='["x**2 + y**2 = 41", "x*y = 20"]',
        variables=["x", "y"],
    )
    assert {"x": "5", "y": "4"} in r["solutions"]


def test_hessian_with_a_line_of_critical_points() -> None:
    r = ok(
        "math_solve", operation="hessian", expr="x**3*y**2 - z**2*x*y", variables=["x", "y", "z"]
    )
    assert r["hessian"][0][0] == "6*x*y**2" and any(
        p["type"] == "not classified" for p in r["critical_points"]
    )


def test_jacobian_from_expr() -> None:
    a = ok(
        "math_solve",
        operation="jacobian",
        expr="x*cos(y); x^2 + y*z; y*exp(z)",
        variables=["x", "y", "z"],
    )
    b = ok(
        "math_solve",
        operation="jacobian",
        vector_field=["x*cos(y)", "x^2 + y*z", "y*exp(z)"],
        variables=["x", "y", "z"],
    )
    assert a == b


def test_initial_conditions_among_the_equations() -> None:
    r = ok(
        "math_solve",
        operation="ode",
        expr="y'' + 9*y = cos(2*t); y(0) = 0; y'(0) = 0",
        variables=["t", "y"],
        bounds=[0, 1],
    )
    assert float(r["values"][-1].split("=")[1]) == pytest.approx(
        (math.cos(2) - math.cos(3)) / 5, rel=1e-12
    )


def test_fft_gives_the_modulus_of_the_sum_too() -> None:
    x = [1, 4, 2, -3, 0, 5, 1, 2]
    resp = call("math_solve", operation="fourier_fft", numeric_samples=x)
    for k, got in enumerate(resp["result"]["dft_modulus"]):
        want = abs(
            sum(
                v * complex(math.cos(2 * math.pi * k * n / 8), -math.sin(2 * math.pi * k * n / 8))
                for n, v in enumerate(x)
            )
        )
        assert got == pytest.approx(want, abs=1e-9)
        scale = 1 / 8 if k in (0, 4) else 2 / 8
        assert resp["result"]["magnitudes"][k] == pytest.approx(want * scale, abs=1e-9)
    assert "|X[k]|" in resp["formatted"]


def test_ode_ivp_with_the_unknowns_only() -> None:
    args = {"operation": "ode_ivp", "expr": "v; (1 - y^2)*v - y", "x0": [2, 0], "bounds": [0, 10]}
    a = ok("math_numeric", **args, variables=["y", "v"])
    b = ok("math_numeric", **args, variables=["t", "y", "v"])
    assert a == b


def _eng(operation: str, **params: object) -> dict:
    return ok("eng_calc", operation=operation, params=params)


def test_units_and_quantities_as_people_write_them() -> None:
    base = {"E": 210e9, "L": 3, "F": 8000, "load": "point", "support": "simply_supported"}
    want = _eng("beam_calc", **base, I=869e-8)
    for inertia in ([869, "cm^4"], [869, "cm⁴"], [869, "cm**4"], "869 cm4", "869 cm^4", "869e-8"):
        got = _eng("beam_calc", **base, I=inertia)
        assert {k: v for k, v in got.items() if isinstance(v, float)} == pytest.approx(
            {k: v for k, v in want.items() if isinstance(v, float)}
        )
    a = _eng("pressure_vessel", shape="cylinder", p="1.6 MPa", d_i=0.9, t=0.008)
    assert a == _eng("pressure_vessel", shape="cylinder", p=[1.6, "MPa"], d_i=0.9, t=0.008)
    for text in ("many MPa", "1,6 MPa", ""):
        assert not call(
            "eng_calc",
            operation="pressure_vessel",
            params={"shape": "cylinder", "p": text, "d_i": 0.9, "t": 0.008},
        )["ok"]


def test_a_wrong_unit_stays_refused() -> None:
    err = call("eng_calc", operation="shaft_torsion_bending", params={"T": 650, "d": "45 kg"})[
        "error"
    ]
    assert "mass" in err["message"]


def test_choice_with_spaces_and_hyphens() -> None:
    a = _eng("euler_buckling", E=210e9, I=1.42e-6, L=4, end="Pinned-pinned")
    assert a == _eng("euler_buckling", E=210e9, I=1.42e-6, L=4, end="pinned_pinned")
    assert not call(
        "eng_calc", operation="euler_buckling", params={"E": 1, "I": 1, "L": 1, "end": "glued"}
    )["ok"]


def test_operation_repeated_inside_params() -> None:
    params = {"operation": "shaft_torsion_bending", "T": 650, "d": 0.045}
    a = ok("eng_calc", operation="shaft_torsion_bending", params=params)
    assert a == _eng("shaft_torsion_bending", T=650, d=0.045)
    assert not call(
        "eng_calc",
        operation="shaft_torsion_bending",
        params={"operation": "beam_calc", "T": 650, "d": 0.045},
    )["ok"]


def test_geometry_drawers_name_their_keys() -> None:
    """The model guessed `radius` and `count` for pcd_holes: no schema gave the keys."""
    from oce_math_mcp import drawers

    for name in ("geom3d_transforms", "geom3d_measure", "geom3d_sketch"):
        d = next(x for x in drawers.DRAWERS if x.name == name)
        assert all(op in d.description for op in d.ops), name
    sketch = next(x for x in drawers.DRAWERS if x.name == "geom3d_sketch").description
    assert "pcd_diameter" in sketch and "start_angle_deg" in sketch


def test_drawers_name_the_allowed_values() -> None:
    """The values come from the code: each one is accepted by choice(), a wrong one lists the same values."""
    import re

    from oce_math_mcp import drawers
    from oce_math_mcp.options import options_of
    from oce_math_mcp.tools.eng_base import OPS

    texts = {d["name"]: d["description"] for d in drawers.build_all()}
    checked = 0
    for d in drawers.DRAWERS:
        if d.parent != "eng_calc":
            continue
        for operation in d.ops:
            options = options_of(operation)
            if "mode" not in OPS[operation][1]:
                continue
            assert options.get("mode"), operation
            assert f"mode ({'|'.join(options['mode'])})" in texts[d.name], operation
            msg = call("eng_calc", operation=operation, params={"mode": "no_such_mode"})["error"][
                "message"
            ]
            found = re.search(r"params\.mode: one of ([^.]+)\.", msg)
            if found:
                assert tuple(found.group(1).split(", ")) == options["mode"], operation
                checked += 1
    assert checked >= 30


def test_options_of_helpers_and_long_lists() -> None:
    from oce_math_mcp.options import key_text, options_of

    assert options_of("beam_calc") == {
        "support": ("simply_supported", "cantilever", "fixed_fixed"),
        "load": ("point", "uniform"),
    }
    assert options_of("circuit_ac_dc")["phases"] == ("single", "three")  # read in a helper
    assert key_text("beam_calc", ["L", "load"]) == "L, load (point|uniform)"


def test_temperature_unit_names() -> None:
    a = _eng("water_steam", mode="state", p=[3, "MPa"], T=[400, "degC"])
    assert (
        a
        == _eng("water_steam", mode="state", p=["3", "MPa"], T=[400, "C"])
        == _eng("water_steam", mode="state", p=3e6, T="673.15")
    )


def test_impedance_with_the_elements_by_name() -> None:
    a = _eng("circuit_ac_dc", mode="impedance", R=30, L=0.1, C=1e-4, f=50, connection="series")
    rows = [{"type": "R", "value": 30}, {"type": "L", "value": 0.1}, {"type": "C", "value": 1e-4}]
    assert a == _eng("circuit_ac_dc", mode="impedance", elements=rows, f=50, connection="series")
    x = 2 * math.pi * 50 * 0.1 - 1 / (2 * math.pi * 50 * 1e-4)
    assert a["Z_abs"] == pytest.approx(math.hypot(30, x))


def test_a_roughness_in_the_wrong_unit() -> None:
    err = call(
        "eng_calc",
        operation="fluid_pipe",
        params={"D": 0.05, "L": 80, "Q": 0.004, "eps": 4.5, "rho": 998, "mu": 1e-3},
    )["error"]
    assert "roughness" in err["message"] and "ValueError" not in err["message"]


def test_wavefunction_of_x_alone() -> None:
    r = ok("math_solve", operation="wavefunction", expr="sqrt(30)*x*(1-x)", bounds=[0, 0.25])
    want = ok(
        "math_solve",
        operation="wavefunction",
        expr="sqrt(30)*x*(1-x)",
        variables=["x"],
        bounds=[["x", 0, 0.25]],
    )
    assert r == want and r["probability"] == "53/512"
    assert not call("math_solve", operation="wavefunction", expr="x*y")["ok"]


def test_lagrangian_given_twice() -> None:
    twice = {
        "expr": "m*l**2*theta'**2/2 + m*g*l*cos(theta)",
        "kinetic_energy": "m*l**2*theta'**2/2",
        "variables": ["theta"],
    }
    a = ok("math_solve", operation="lagrangian", **twice, potential_energy="-m*g*l*cos(theta)")
    assert a == ok("math_solve", operation="lagrangian", expr=twice["expr"], variables=["theta"])
    assert not call(
        "math_solve", operation="lagrangian", **twice, potential_energy="m*g*l*cos(theta)"
    )["ok"]


def test_potential_written_as_an_equation() -> None:
    at = {"n": 2, "R": 8.314, "c": 0.5, "T": 300, "V": 4}
    a = ok(
        "math_solve",
        operation="thermo_relations",
        potential="A",
        expr="A = -n*R*T*log(V) - c*T**2/2",
        at=at,
    )
    assert a == ok(
        "math_solve",
        operation="thermo_relations",
        potential="A",
        expr="-n*R*T*log(V) - c*T**2/2",
        at=at,
    )
    b = ok(
        "math_solve", operation="thermo_relations", potential="eos", expr="p = R*T/(V - b) - a/V**2"
    )
    assert b == ok(
        "math_solve", operation="thermo_relations", potential="eos", expr="R*T/(V - b) - a/V**2"
    )


def test_regression_names_its_coefficients() -> None:
    p = {"x": [1, 2, 3, 4, 5, 6, 7], "y": [2.3, 4.1, 6.2, 7.8, 10.4, 11.9, 14.2]}
    resp = call("eng_calc", operation="regression", params=p)
    assert resp["result"]["coefficient_names"] == ["intercept", "slope"]
    assert resp["formatted"].startswith("intercept = 0.2, slope = 1.982142")
    r = _eng("regression", **p, intercept=False)
    assert r["coefficient_names"] == ["slope"]
    r = _eng("regression", x=[[1, 2], [2, 1], [3, 5], [4, 3], [5, 9]], y=[1, 2, 3, 5, 4])
    assert r["coefficient_names"] == ["intercept", "slope of x1", "slope of x2"]


def test_joint_angles_counted_twice_are_reported() -> None:
    def fk(offsets: list[float], q: list[float]) -> dict:
        links = [
            {"a": a, "alpha_deg": 0, "d": 0, "theta_deg": o, "joint": "revolute"}
            for a, o in zip((0.4, 0.3), offsets, strict=True)
        ]
        return call("geom3d_calc", operation="robot_fk", params={"robot": {"links": links}, "q": q})

    assert any("60, 90 degrees" in w for w in fk([30, 45], [30, 45])["warnings"])
    assert fk([0, 0], [30, 45])["warnings"] == [] and fk([0, 0], [0, 0])["warnings"] == []
    assert (
        fk([90, 0], [90, 30])["warnings"] == []
    )  # one real offset equal to its q is not the mistake


def test_whole_tower_angles_are_not_a_trim() -> None:
    base = {"radius": 120, "diagonal_rod": 250, "position": [20, 30, 0]}
    got = _eng("delta_kinematics", **base)["carriages"]
    want = []
    for deg in (210, 330, 90):
        x, y = 120 * math.cos(math.radians(deg)) - 20, 120 * math.sin(math.radians(deg)) - 30
        want.append(math.sqrt(250**2 - x * x - y * y))
    assert got == pytest.approx(want)
    err = call(
        "eng_calc",
        operation="delta_kinematics",
        params={**base, "tower_angle_trim": [210, 330, 90]},
    )["error"]
    assert "leave it out" in err["message"]
    assert not call(
        "eng_calc", operation="delta_kinematics", params={**base, "tower_angle_trim": [45, 0, 0]}
    )["ok"]
    assert _eng("delta_kinematics", **base, tower_angle_trim=[0.5, -0.3, 0])["carriages"] != got


def test_british_and_american_spelling() -> None:
    p = {"kind": "flywheel", "mass": 120, "radius": 0.4, "speed_max": [6000, "rpm"]}
    assert _eng("energy_storage", **p, shape="disk") == _eng("energy_storage", **p, shape="disc")


def test_radiation_inputs_with_units() -> None:
    a = _eng("dose_weighting", organ_doses={"lung": [12, "mSv"], "thyroid": "30 mSv"})
    assert a["effective_dose"] == pytest.approx(0.12 * 0.012 + 0.04 * 0.030)
    assert _eng("dose_weighting", absorbed=[["alpha", [2, "mGy"]]])[
        "equivalent_dose"
    ] == pytest.approx(0.04)
    for bad in (
        {"organ_doses": {"lung": [1, "mGy"]}},
        {"organ_doses": {"lung": -1}},
        {"absorbed": [["photon", -1]]},
    ):
        assert (
            call("eng_calc", operation="dose_weighting", params=bad)["error"]["code"]
            == "INVALID_ARGUMENT"
        )
    b = _eng("decay_heat", power=[3000, "MW"], operating_time=3.156e7, cooling_time=[86400, "s"])
    assert b == _eng("decay_heat", power=3e9, operating_time=3.156e7, cooling_time=86400)
    c = _eng(
        "counting_statistics",
        model="non-paralyzable",
        measured_rate=[8000, "1/s"],
        dead_time=[50, "us"],
    )
    assert c["true_rate"] == pytest.approx(8000 / 0.6)


def test_installations_without_the_inputs_they_do_not_need() -> None:
    r = _eng("disconnection_tn", voltage=230, rated_current=20, curve="C", c_factor=1)
    assert r == {"ia": 200, "max_zs": pytest.approx(1.15)}
    full = _eng(
        "disconnection_tn",
        voltage=230,
        rated_current=20,
        curve="C",
        c_factor=1,
        section="4 mm2",
        length=30,
    )
    assert full["zs"] == pytest.approx(0.0225 * 30 * 2 / 4)
    assert not call(
        "eng_calc", operation="disconnection_tn", params={"rated_current": 20, "length": 30}
    )["ok"]
    p = {"illuminance": 500, "room_length": 12, "room_width": 8, "lumens_per_luminaire": 4200}
    r = _eng("lighting_lumen", **p)
    assert r["room_index"] is None and r["luminaires"] == 24
    assert _eng("lighting_lumen", **p, mounting_height=2)["room_index"] == pytest.approx(96 / 40)


def test_the_whole_call_written_again_inside_params() -> None:
    inner = {"E": [210, "GPa"], "I": [142, "cm^4"], "L": 4, "end": "pinned_pinned"}
    want = _eng("euler_buckling", **inner)
    for params in ({"operation": "euler_buckling", "params": inner}, {"params": inner}):
        assert ok("eng_calc", operation="euler_buckling", params=params) == want
    other = {"operation": "beam_calc", "params": inner}
    assert not call("eng_calc", operation="euler_buckling", params=other)["ok"]


def test_pure_number_with_an_empty_unit() -> None:
    p = {"kind": "acid", "mode": "weak", "c": 0.05}
    want = _eng("acid_base", **p, Ka=1.8e-5)
    for ka in ("1.8e-05", ["1.8e-5", "dimensionless"], [1.8e-5, ""]):
        assert _eng("acid_base", **p, Ka=ka) == want
    assert not call("eng_calc", operation="acid_base", params={**p, "Ka": [1.8, "mol/L"]})["ok"]


def test_small_numbers_are_asked_as_decimals() -> None:
    from oce_math_mcp import drawers
    from oce_math_mcp.server import INSTRUCTIONS

    assert "0.000018" in INSTRUCTIONS
    assert all(
        "0.000018" in t["description"]
        for t in drawers.build_all()
        if "Keys of params by operation" in t["description"]
    )


def test_celsius_given_as_a_plain_number() -> None:
    p = {"mode": "wall", "layers": [[0.02, 0.8]], "A": 1, "T1": 18, "T2": -2}
    err = call("eng_calc", operation="heat_transfer", params=p)["error"]
    assert '[18, "C"]' in err["message"]  # D142: T1 is refused before T2
    err = call("eng_calc", operation="heat_transfer", params=p | {"T1": [18, "C"]})["error"]
    assert '[-2, "C"]' in err["message"]


def test_max_flow_shows_its_proof() -> None:
    edges = [
        ["s", "a", 16],
        ["s", "b", 13],
        ["a", "c", 12],
        ["b", "a", 4],
        ["c", "b", 9],
        ["b", "d", 14],
        ["d", "c", 7],
        ["c", "t", 20],
        ["d", "t", 4],
    ]
    text = call(
        "eng_calc", operation="max_flow", params={"edges": edges, "source": "s", "sink": "t"}
    )["formatted"]
    assert (
        "a-c 12" in text
        and "d-c 7" in text
        and "d-t 4" in text
        and "= 23" in text
        and 12 + 7 + 4 == 23
    )
    apart = call(
        "eng_calc",
        operation="max_flow",
        params={"edges": [["s", "a", 1], ["b", "t", 1]], "source": "s", "sink": "t"},
    )
    assert apart["result"]["max_flow"] == 0 and "impossible" not in apart["formatted"]


def test_machine_rate_is_per_minute() -> None:
    p = {
        "mode": "economic",
        "C": 320,
        "n": 0.25,
        "tool_change_time": 1.5,
        "tool_cost": 8,
        "machine_rate": 1,
    }
    resp = call("geom3d_calc", operation="tool_life", params=p)
    assert resp["result"]["T_min_cost"] == pytest.approx(3 * (1.5 + 8))
    assert "1 per minute (60 per hour)" in resp["formatted"]


def test_section_gives_the_unit_of_the_inertia() -> None:
    resp = call(
        "geom3d_calc",
        operation="section_properties",
        params={"shape": "rectangle", "b": 0.1, "h": 0.2},
    )
    assert "1 m^4 = 1e8 cm^4" in resp["formatted"] and pytest.approx(1e8) == (1 / 0.01) ** 4


def test_rsa_names_both_private_exponents() -> None:
    text = call("eng_calc", operation="rsa_textbook", params={"p": "59", "q": "61", "e": "31"})[
        "formatted"
    ]
    phi, lam = pow(31, -1, 58 * 60), pow(31, -1, math.lcm(58, 60))
    assert f"d = {lam} modulo lcm" in text and f"{phi} modulo (p-1)(q-1)" in text
    assert pow(pow(7, 31, 3599), phi, 3599) == pow(pow(7, 31, 3599), lam, 3599) == 7
