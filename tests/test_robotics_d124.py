"""Robotics (D124, level 16): robot arms and wheeled robots in the `robotics` drawer of geom3d_calc.

Every expected value comes from a method independent of the code under test: closed forms of the
planar arms, central finite differences of the forward kinematics, the Lagrange equations of the
two-link arm, energies computed from the link frames, linear systems solved in the test. No
expected number is typed by hand.
"""

from __future__ import annotations

import itertools
import math

import numpy as np
import pytest

from oce_math_mcp import drawers
from oce_math_mcp.levels import LEVELS
from tests.conftest import ROOT, call, err, ok

G = 9.80665
SPEC_MD = (ROOT / "docs" / "spec" / "SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8")


def r(op: str, **params: object) -> dict:
    return ok("robotics", operation=op, params=params)


def rerr(op: str, **params: object) -> str:
    return err("robotics", operation=op, params=params)


def arm2(l1: float = 1.0, l2: float = 0.7, **extra: object) -> dict:
    return {"links": [{"a": l1, **extra}, {"a": l2, **extra}]}


# A six-joint arm with a spherical wrist (classic DH), made up for the tests.
ARM6 = {
    "links": [
        {"a": 0.0, "alpha_deg": 90, "d": 0.5},
        {"a": 0.4},
        {"a": 0.05, "alpha_deg": 90},
        {"alpha_deg": -90, "d": 0.4},
        {"alpha_deg": 90},
        {"d": 0.1},
    ],
    "tool": [0.0, 0.0, 0.05],
}
Q6 = [10.0, 35.0, -20.0, 40.0, 30.0, -15.0]

# A SCARA-like arm with a prismatic joint.
SCARA = {
    "links": [
        {"a": 0.35, "d": 0.4},
        {"a": 0.25, "alpha_deg": 180},
        {"joint": "prismatic", "limits": [0.0, 0.3]},
        {"d": 0.02},
    ]
}
QS = [30.0, -45.0, 0.12, 20.0]

# A polar arm: the prismatic joint slides on a horizontal axis that turns with the first joint,
# so the Coriolis term 2 omega x (z qd) of the prismatic joint is not zero.
POLAR = {
    "links": [
        {"alpha_deg": 90, "d": 0.3},
        {"theta_deg": 90, "alpha_deg": 90, "joint": "prismatic", "d": 0.2, "limits": [0.0, 1.0]},
        {"d": 0.05},
    ]
}
QP = [35.0, 0.4, -20.0]


def kinds(robot: dict) -> list[str]:
    return [lk.get("joint", "revolute") for lk in robot["links"]]


def to_si(robot: dict, q: list[float]) -> np.ndarray:
    return np.array(
        [math.radians(v) if k == "revolute" else v for v, k in zip(q, kinds(robot), strict=True)]
    )


def step(robot: dict, i: int) -> float:
    """Finite-difference step in the input unit of joint i (degrees or metres) and in SI."""
    return 1e-4 if kinds(robot)[i] == "revolute" else 1e-6


def fk(robot: dict, q: list[float]) -> dict:
    return r("robot_fk", robot=robot, q=q)


# ------------------------------------------------------------------ drawer and level


def test_robotics_is_a_drawer_of_geom3d_calc_in_level_16() -> None:
    d = next(d for d in drawers.DRAWERS if d.name == "robotics")
    assert d.parent == "geom3d_calc"
    assert d.ops == (
        "robot_fk",
        "robot_jacobian",
        "robot_ik",
        "robot_dynamics",
        "trajectory",
        "mobile_robot",
    )
    assert LEVELS[15].number == 16 and LEVELS[15].tools == ("robotics",)
    schema = drawers.build(d)
    assert list(schema["parameters"]["properties"]) == ["operation", "params", "show_steps"]


def test_the_classic_tool_gives_the_same_result() -> None:
    a = fk(ARM6, Q6)
    b = ok("geom3d_calc", operation="robot_fk", params={"robot": ARM6, "q": Q6})
    assert a == b


def test_spec_has_a_row_for_every_operation() -> None:
    for op in ("robot_fk", "robot_jacobian", "robot_ik", "robot_dynamics"):
        assert f"| `{op}` |" in SPEC_MD, op
    assert "| `trajectory` |" in SPEC_MD and "| `mobile_robot` |" in SPEC_MD


# ------------------------------------------------------------------ robot_fk


def test_fk_of_the_planar_2r_arm_is_the_closed_form() -> None:
    for q1, q2 in ((0, 0), (30, 45), (-120, 170), (90, -90)):
        res = fk(arm2(), [q1, q2])
        a, b = math.radians(q1), math.radians(q2)
        x = 1.0 * math.cos(a) + 0.7 * math.cos(a + b)
        y = 1.0 * math.sin(a) + 0.7 * math.sin(a + b)
        assert res["position"] == pytest.approx([x, y, 0.0], rel=1e-12, abs=1e-12)
        assert len(res["frames"]) == 2 and len(res["frame_matrices"]) == 2


def test_fk_classic_is_dh_kinematics_with_the_joint_values() -> None:
    robot = {"links": [lk for lk in ARM6["links"]]}
    res = fk(robot, Q6)
    table = [
        [lk.get("a", 0.0), lk.get("alpha_deg", 0.0), lk.get("d", 0.0), lk.get("theta_deg", 0) + q]
        for lk, q in zip(robot["links"], Q6, strict=True)
    ]
    ref = ok("geom3d_calc", operation="dh_kinematics", dh_table=table)
    assert np.allclose(res["matrix"], ref["matrix"], rtol=0, atol=1e-12)


def test_fk_classic_and_modified_dh_give_the_same_pose() -> None:
    # Classic Rz Tz Tx Rx; modified (Craig) Rx Tx Rz Tz. With the last alpha 0 the classic chain is
    # the modified chain with the rows shifted by one and a tool [a_n, 0, 0].
    classic = SCARA
    links = classic["links"]
    modified_links = []
    for i, lk in enumerate(links):
        prev = links[i - 1] if i else {}
        row = {
            "a": prev.get("a", 0.0),
            "alpha_deg": prev.get("alpha_deg", 0.0),
            "d": lk.get("d", 0.0),
            "theta_deg": lk.get("theta_deg", 0.0),
        }
        if "joint" in lk:
            row["joint"] = lk["joint"]
        modified_links.append(row)
    modified = {
        "convention": "modified",
        "links": modified_links,
        "tool": [links[-1].get("a", 0.0), 0.0, 0.0],
    }
    a, b = fk(classic, QS), fk(modified, QS)
    assert np.allclose(a["matrix"], b["matrix"], rtol=0, atol=1e-12)


def test_fk_prismatic_joint_moves_along_its_axis() -> None:
    lo, hi = fk(SCARA, [30, -45, 0.0, 20]), fk(SCARA, [30, -45, 0.1, 20])
    shift = np.array(hi["position"]) - np.array(lo["position"])
    # The prismatic joint moves along z of frame 2, which points down (alpha 180 degrees).
    z2 = np.array(lo["frame_matrices"][1])[:3, 2]
    assert np.allclose(shift, 0.1 * z2, rtol=0, atol=1e-12)


def test_fk_rotation_outputs_agree() -> None:
    res = fk(ARM6, Q6)
    m = np.array(res["matrix"])
    assert np.allclose(m[:3, :3], res["rotation_matrix"], rtol=0, atol=1e-12)
    w, x, y, z = res["quat"]
    from_quat = np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
            [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
            [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
        ]
    )
    assert np.allclose(from_quat, m[:3, :3], rtol=0, atol=1e-11)
    yaw, pitch, roll = (math.radians(v) for v in res["euler_zyx_deg"])
    rz = np.array(
        [[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]
    )
    ry = np.array(
        [[math.cos(pitch), 0, math.sin(pitch)], [0, 1, 0], [-math.sin(pitch), 0, math.cos(pitch)]]
    )
    rx = np.array(
        [[1, 0, 0], [0, math.cos(roll), -math.sin(roll)], [0, math.sin(roll), math.cos(roll)]]
    )
    assert np.allclose(rz @ ry @ rx, m[:3, :3], rtol=0, atol=1e-11)  # outputs: 12 decimals


def test_fk_warns_outside_the_joint_limits() -> None:
    resp = call("robotics", operation="robot_fk", params={"robot": SCARA, "q": [30, -45, 0.5, 20]})
    assert resp["ok"] and any("limits" in w for w in resp["warnings"])


# ------------------------------------------------------------------ robot_jacobian


def _fd_jacobian(robot: dict, q: list[float]) -> np.ndarray:
    cols = []
    for i in range(len(q)):
        h = step(robot, i)
        qp, qm = list(q), list(q)
        qp[i] += h
        qm[i] -= h
        hs = math.radians(h) if kinds(robot)[i] == "revolute" else h
        a, b = fk(robot, qp), fk(robot, qm)
        dp = (np.array(a["position"]) - np.array(b["position"])) / (2 * hs)
        dr = (np.array(a["rotation_matrix"]) - np.array(b["rotation_matrix"])) / (2 * hs)
        s = dr @ np.array(fk(robot, q)["rotation_matrix"]).T
        cols.append(np.concatenate([dp, [s[2, 1], s[0, 2], s[1, 0]]]))
    return np.array(cols).T


@pytest.mark.parametrize(("robot", "q"), [(ARM6, Q6), (SCARA, QS), (arm2(), [20.0, 70.0])])
def test_jacobian_is_the_finite_difference_of_fk(robot: dict, q: list[float]) -> None:
    res = r("robot_jacobian", robot=robot, q=q)
    assert np.allclose(res["jacobian"], _fd_jacobian(robot, q), rtol=0, atol=1e-6)


def test_jacobian_twist_and_torques() -> None:
    qd = [5.0, -10.0, 15.0, 20.0, -5.0, 30.0]
    wrench = [10.0, -4.0, 25.0, 0.5, 1.5, -2.0]
    res = r("robot_jacobian", robot=ARM6, q=Q6, qd=qd, wrench=wrench)
    j = _fd_jacobian(ARM6, Q6)
    assert np.allclose(res["twist"], j @ np.radians(qd), rtol=0, atol=1e-6)
    # Virtual work: the torque of joint i is the power of the wrench per unit speed of joint i.
    assert np.allclose(res["joint_torques"], j.T @ np.array(wrench), rtol=0, atol=1e-5)


def test_manipulability_of_the_2r_arm_is_l1_l2_sin_q2() -> None:
    for q2 in (10.0, 60.0, 90.0, 135.0):
        res = r("robot_jacobian", robot=arm2(), q=[25.0, q2])
        want = 1.0 * 0.7 * abs(math.sin(math.radians(q2)))
        assert res["manipulability_position"] == pytest.approx(want, rel=1e-11, abs=0)
        assert res["singular_position"] is False
        s = np.linalg.svd(np.array(res["jacobian"]), compute_uv=False)
        assert res["singular_values"] == pytest.approx(s.tolist(), rel=1e-9, abs=1e-12)
        assert res["manipulability"] == pytest.approx(float(np.prod(s)), rel=1e-9, abs=0)


def test_singular_configurations() -> None:
    stretched = r("robot_jacobian", robot=arm2(), q=[25.0, 0.0])
    assert stretched["singular_position"] is True
    assert stretched["manipulability_position"] == pytest.approx(0.0, abs=1e-12)
    wrist = r("robot_jacobian", robot=ARM6, q=[10.0, 35.0, -20.0, 40.0, 0.0, -15.0])
    assert wrist["singular"] is True
    assert r("robot_jacobian", robot=ARM6, q=Q6)["singular"] is False
    s = r("robot_jacobian", robot=ARM6, q=Q6)["singular_values"]
    assert r("robot_jacobian", robot=ARM6, q=Q6)["condition_number"] == pytest.approx(
        s[0] / s[-1], rel=1e-12, abs=0
    )


# ------------------------------------------------------------------ robot_ik


def test_ik_2r_gives_both_elbows() -> None:
    target = fk(arm2(), [40.0, 65.0])["position"]
    res = r("robot_ik", robot=arm2(), target=target)
    assert res["method"] == "closed_form" and len(res["solutions"]) == 2
    for sol in res["solutions"]:
        assert np.allclose(fk(arm2(), sol)["position"], target, rtol=0, atol=1e-12)
    assert {round(s[1], 9) > 0 for s in res["solutions"]} == {True, False}
    assert res["q"] == pytest.approx([40.0, 65.0], rel=0, abs=1e-9)  # closest to q0 = zeros


def test_ik_picks_the_solution_closest_to_q0_and_respects_limits() -> None:
    target = fk(arm2(), [40.0, 65.0])["position"]
    other = r("robot_ik", robot=arm2(), target=target, q0=[90.0, -60.0])["q"]
    assert other[1] < 0
    assert np.allclose(fk(arm2(), other)["position"], target, rtol=0, atol=1e-12)
    limited = arm2()
    limited["links"][1]["limits"] = [-180.0, -1.0]
    res = r("robot_ik", robot=limited, target=target)
    assert len(res["solutions"]) == 1 and res["q"][1] < 0


def test_ik_out_of_reach() -> None:
    assert rerr("robot_ik", robot=arm2(), target=[1.8, 0.0, 0.0]) == "MATH_ERROR"
    assert rerr("robot_ik", robot=arm2(), target=[0.2, 0.0, 0.0]) == "MATH_ERROR"
    assert rerr("robot_ik", robot=arm2(), target=[1.0, 0.0, 0.3]) == "MATH_ERROR"


def test_ik_3r_planar_with_orientation() -> None:
    robot = {"links": [{"a": 1.0}, {"a": 0.8}, {"a": 0.3}]}
    target = fk(robot, [20.0, 50.0, -30.0])["matrix"]
    res = r("robot_ik", robot=robot, target=target)
    assert res["method"] == "closed_form" and len(res["solutions"]) == 2
    for sol in res["solutions"]:
        assert np.allclose(fk(robot, sol)["matrix"], target, rtol=0, atol=1e-12)


@pytest.mark.parametrize(("robot", "q"), [(ARM6, Q6), (SCARA, QS)])
def test_ik_numeric_reaches_the_pose(robot: dict, q: list[float]) -> None:
    target = fk(robot, q)["matrix"]
    q0 = [v + (8.0 if k == "revolute" else 0.03) for v, k in zip(q, kinds(robot), strict=True)]
    res = r("robot_ik", robot=robot, target=target, q0=q0)
    assert res["method"] == "numeric" and res["converged"] is True
    got = fk(robot, res["q"])
    assert np.allclose(got["position"], np.array(target)[:3, 3], rtol=0, atol=1e-9)
    assert np.allclose(got["rotation_matrix"], np.array(target)[:3, :3], rtol=0, atol=1e-9)
    assert res["residual"]["position"] < 1e-9 and res["residual"]["orientation_rad"] < 1e-9


def test_ik_numeric_position_only_and_limits() -> None:
    target = fk(SCARA, QS)["position"]
    res = r("robot_ik", robot=SCARA, target=target, method="numeric")
    assert np.allclose(fk(SCARA, res["q"])["position"], target, rtol=0, atol=1e-9)
    assert 0.0 <= res["q"][2] <= 0.3


# ------------------------------------------------------------------ robot_dynamics


def _arm2_dyn(m1: float, m2: float, lc1: float, lc2: float, i1: float, i2: float) -> dict:
    # Links in a vertical plane xy; the centre of mass of link i is lc_i from joint i, on the link.
    return {
        "links": [
            {
                "a": 1.0,
                "mass": m1,
                "com": [lc1 - 1.0, 0.0, 0.0],
                "inertia": [[0, 0, 0], [0, 0, 0], [0, 0, i1]],
            },
            {
                "a": 0.7,
                "mass": m2,
                "com": [lc2 - 0.7, 0.0, 0.0],
                "inertia": [[0, 0, 0], [0, 0, 0], [0, 0, i2]],
            },
        ],
        "gravity": [0.0, -G, 0.0],
    }


def test_dynamics_of_the_2r_arm_are_the_lagrange_equations() -> None:
    m1, m2, lc1, lc2, i1, i2, l1 = 3.0, 2.0, 0.45, 0.3, 0.25, 0.08, 1.0
    robot = _arm2_dyn(m1, m2, lc1, lc2, i1, i2)
    q, qd, qdd = [30.0, -50.0], [40.0, 25.0], [-60.0, 90.0]
    res = r("robot_dynamics", robot=robot, q=q, qd=qd, qdd=qdd)
    a1, a2 = (math.radians(v) for v in q)
    w1, w2 = (math.radians(v) for v in qd)
    e1, e2 = (math.radians(v) for v in qdd)
    d11 = m1 * lc1**2 + m2 * (l1**2 + lc2**2 + 2 * l1 * lc2 * math.cos(a2)) + i1 + i2
    d12 = m2 * (lc2**2 + l1 * lc2 * math.cos(a2)) + i2
    d22 = m2 * lc2**2 + i2
    h = -m2 * l1 * lc2 * math.sin(a2)
    g1 = (m1 * lc1 + m2 * l1) * G * math.cos(a1) + m2 * lc2 * G * math.cos(a1 + a2)
    g2 = m2 * lc2 * G * math.cos(a1 + a2)
    tau1 = d11 * e1 + d12 * e2 + 2 * h * w1 * w2 + h * w2**2 + g1
    tau2 = d12 * e1 + d22 * e2 - h * w1**2 + g2
    assert res["torques"] == pytest.approx([tau1, tau2], rel=1e-12, abs=1e-12)
    assert np.allclose(res["mass_matrix"], [[d11, d12], [d12, d22]], rtol=1e-12, atol=1e-12)
    assert res["gravity_torques"] == pytest.approx([g1, g2], rel=1e-12, abs=1e-12)
    c = [2 * h * w1 * w2 + h * w2**2, -h * w1**2]
    assert res["coriolis_torques"] == pytest.approx(c, rel=1e-12, abs=1e-12)


def _heavy(robot: dict) -> dict:
    rng = np.random.default_rng(124)
    links = []
    for lk in robot["links"]:
        a = rng.uniform(-0.5, 0.5, (3, 3))
        inertia = (a @ a.T + 0.05 * np.eye(3)).tolist()
        links.append(
            {
                **lk,
                "mass": float(rng.uniform(0.5, 4.0)),
                "com": rng.uniform(-0.1, 0.1, 3).tolist(),
                "inertia": inertia,
            }
        )
    return {**robot, "links": links}


def _energies(robot: dict, q: list[float], qd: list[float]) -> tuple[float, float]:
    """Kinetic and potential energy from the link frames, with finite differences in time.

    The step is not smaller because the outputs are rounded to 12 decimals.
    """
    h = 1e-4
    qp = [v + h * w for v, w in zip(q, qd, strict=True)]
    qm = [v - h * w for v, w in zip(q, qd, strict=True)]
    a, b, now = fk(robot, qp), fk(robot, qm), fk(robot, q)
    g = np.array(robot.get("gravity", [0.0, 0.0, -G]))
    ke = pe = 0.0
    for i, lk in enumerate(robot["links"]):
        com = np.array([*lk["com"], 1.0])
        t, tp, tm = (np.array(x["frame_matrices"][i]) for x in (now, a, b))
        c, cp, cm = t @ com, tp @ com, tm @ com
        v = (cp[:3] - cm[:3]) / (2 * h)
        s = ((tp[:3, :3] - tm[:3, :3]) / (2 * h)) @ t[:3, :3].T
        w = np.array([s[2, 1], s[0, 2], s[1, 0]])
        iw = t[:3, :3] @ np.array(lk["inertia"]) @ t[:3, :3].T
        ke += 0.5 * lk["mass"] * v @ v + 0.5 * w @ iw @ w
        pe -= lk["mass"] * g @ c[:3]
    return ke, pe


@pytest.mark.parametrize(("robot", "q"), [(ARM6, Q6), (SCARA, QS), (POLAR, QP)])
def test_dynamics_mass_matrix_gives_the_kinetic_energy(robot: dict, q: list[float]) -> None:
    heavy = _heavy(robot)
    qd = [20.0 if k == "revolute" else 0.02 for k in kinds(robot)]
    res = r("robot_dynamics", robot=heavy, q=q, qd=qd, qdd=[0.0] * len(q))
    m = np.array(res["mass_matrix"])
    assert np.allclose(m, m.T, rtol=0, atol=1e-12)
    assert np.all(np.linalg.eigvalsh(m) > 0)
    ke, _ = _energies(heavy, q, qd)
    qd_si = to_si(robot, qd)
    assert 0.5 * qd_si @ m @ qd_si == pytest.approx(ke, rel=1e-6, abs=0)


@pytest.mark.parametrize(("robot", "q"), [(ARM6, Q6), (SCARA, QS), (POLAR, QP)])
def test_dynamics_gravity_is_the_gradient_of_the_potential(robot: dict, q: list[float]) -> None:
    heavy = _heavy(robot)
    res = r("robot_dynamics", robot=heavy, q=q, qd=[0.0] * len(q), qdd=[0.0] * len(q))
    grad = []
    for i in range(len(q)):
        h = 1e-2 if kinds(robot)[i] == "revolute" else 1e-4
        qp, qm = list(q), list(q)
        qp[i] += h
        qm[i] -= h
        hs = math.radians(h) if kinds(robot)[i] == "revolute" else h
        zero = [0.0] * len(q)
        grad.append((_energies(heavy, qp, zero)[1] - _energies(heavy, qm, zero)[1]) / (2 * hs))
    assert np.allclose(res["gravity_torques"], grad, rtol=1e-6, atol=1e-6)
    assert np.allclose(res["torques"], res["gravity_torques"], rtol=0, atol=1e-12)


def test_dynamics_power_balance() -> None:
    # tau . qd = d(KE + PE)/dt along q(t) = q + qd t + qdd t^2 / 2.
    heavy = _heavy(ARM6)
    q, qd = Q6, [20.0, -15.0, 30.0, 10.0, 25.0, -40.0]
    qdd = [50.0, 30.0, -20.0, 60.0, -45.0, 10.0]
    res = r("robot_dynamics", robot=heavy, q=q, qd=qd, qdd=qdd)
    h = 1e-4

    def energy(t: float) -> float:
        qt = [a + b * t + 0.5 * c * t * t for a, b, c in zip(q, qd, qdd, strict=True)]
        vt = [b + c * t for b, c in zip(qd, qdd, strict=True)]
        ke, pe = _energies(heavy, qt, vt)
        return ke + pe

    d_energy = (energy(h) - energy(-h)) / (2 * h)
    power = float(np.array(res["torques"]) @ to_si(ARM6, qd))
    assert power == pytest.approx(d_energy, rel=1e-5, abs=1e-6)


def test_dynamics_needs_the_masses() -> None:
    assert rerr("robot_dynamics", robot=ARM6, q=Q6, qd=[0] * 6, qdd=[0] * 6) == "INVALID_ARGUMENT"


# ------------------------------------------------------------------ trajectory


def test_cubic_and_quintic_meet_the_boundary_conditions() -> None:
    cub = r("trajectory", profile="cubic", q0=10.0, q1=70.0, t_f=2.0, v0=5.0, v1=-3.0)
    assert cub["position"][0] == pytest.approx(10.0, abs=1e-12)
    assert cub["position"][-1] == pytest.approx(70.0, rel=1e-12, abs=1e-12)
    assert cub["velocity"][0] == pytest.approx(5.0, abs=1e-12)
    assert cub["velocity"][-1] == pytest.approx(-3.0, rel=1e-12, abs=1e-12)
    quin = r(
        "trajectory",
        profile="quintic",
        q0=[0.0, 5.0],
        q1=[1.0, -2.0],
        t_f=3.0,
        a0=0.5,
        a1=-0.2,
        n_points=31,
    )
    t = 3.0
    rows = [
        [1, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0],
        [0, 0, 2, 0, 0, 0],
        [1, t, t**2, t**3, t**4, t**5],
        [0, 1, 2 * t, 3 * t**2, 4 * t**3, 5 * t**4],
        [0, 0, 2, 6 * t, 12 * t**2, 20 * t**3],
    ]
    for j, (a, b) in enumerate(((0.0, 1.0), (5.0, -2.0))):
        coef = np.linalg.solve(np.array(rows, dtype=float), [a, 0.0, 0.5, b, 0.0, -0.2])
        assert quin["coefficients"][j] == pytest.approx(coef.tolist(), rel=1e-12, abs=1e-12)
    assert len(quin["t"]) == 31 and quin["t"][-1] == pytest.approx(3.0, abs=0)
    assert np.allclose(np.array(quin["position"])[-1], [1.0, -2.0], rtol=0, atol=1e-12)


def test_trapezoid_with_time_and_speed() -> None:
    res = r("trajectory", profile="trapezoid", q0=0.0, q1=90.0, t_f=3.0, v_max=40.0, n_points=301)
    t_acc, v = res["t_acc"], res["v_peak"]
    assert v == pytest.approx(40.0, abs=0) and res["triangular"] is False
    # Area of the speed profile = displacement: v (t_f - t_acc) = q1 - q0.
    assert v * (3.0 - t_acc) == pytest.approx(90.0, rel=1e-12, abs=0)
    assert res["position"][-1] == pytest.approx(90.0, rel=1e-12, abs=1e-12)
    pos = np.array(res["position"])
    assert np.all(np.diff(pos) >= -1e-12)
    assert rerr("trajectory", profile="trapezoid", q0=0.0, q1=90.0, t_f=3.0, v_max=29.0) == (
        "MATH_ERROR"
    )
    assert rerr("trajectory", profile="trapezoid", q0=0.0, q1=90.0, t_f=3.0, v_max=61.0) == (
        "MATH_ERROR"
    )


def test_trapezoid_minimum_time() -> None:
    tri = r("trajectory", profile="trapezoid", q0=0.0, q1=10.0, v_max=100.0, a_max=4.0)
    assert tri["triangular"] is True
    assert tri["t_acc"] == pytest.approx(math.sqrt(10.0 / 4.0), rel=1e-12, abs=0)
    assert tri["v_peak"] == pytest.approx(math.sqrt(10.0 * 4.0), rel=1e-12, abs=0)
    assert tri["t_f"] == pytest.approx(2 * math.sqrt(10.0 / 4.0), rel=1e-12, abs=0)
    trap = r("trajectory", profile="trapezoid", q0=5.0, q1=-45.0, v_max=10.0, a_max=4.0)
    assert trap["triangular"] is False and trap["v_peak"] == pytest.approx(10.0, abs=0)
    assert trap["t_f"] == pytest.approx(50.0 / 10.0 + 10.0 / 4.0, rel=1e-12, abs=0)
    assert trap["position"][-1] == pytest.approx(-45.0, rel=1e-12, abs=1e-12)


def test_cartesian_line_with_slerp() -> None:
    t0 = fk(ARM6, Q6)["matrix"]
    t1 = fk(ARM6, [40.0, 20.0, -10.0, -30.0, 50.0, 60.0])["matrix"]
    res = r("trajectory", profile="cartesian_line", T0=t0, T1=t1, t_f=2.0, n_points=21)
    p0, p1 = np.array(t0)[:3, 3], np.array(t1)[:3, 3]
    for s, p, qq in zip(res["s"], res["position"], res["quat"], strict=True):
        assert np.allclose(p, p0 + s * (p1 - p0), rtol=0, atol=1e-12)
        assert np.linalg.norm(qq) == pytest.approx(1.0, abs=1e-12)
    assert res["s"][0] == 0.0 and res["s"][-1] == pytest.approx(1.0, abs=1e-12)
    qa, qb, qm = (np.array(res["quat"][k]) for k in (0, -1, 10))
    total = 2 * math.acos(min(1.0, abs(float(qa @ qb))))
    half = 2 * math.acos(min(1.0, abs(float(qa @ qm))))
    assert half == pytest.approx(total * res["s"][10], rel=1e-9, abs=1e-12)


def test_trajectory_wrong_data() -> None:
    assert rerr("trajectory", profile="cubic", q0=0.0, q1=1.0, t_f=0.0) == "INVALID_ARGUMENT"
    assert rerr("trajectory", profile="spline", q0=0.0, q1=1.0, t_f=1.0) == "INVALID_ARGUMENT"
    assert (
        rerr("trajectory", profile="cubic", q0=0.0, q1=1.0, t_f=1.0, n_points=1001)
        == "INVALID_ARGUMENT"
    )
    assert rerr("trajectory", profile="cubic", q0=[0.0, 1.0], q1=[1.0], t_f=1.0) == (
        "INVALID_ARGUMENT"
    )


# ------------------------------------------------------------------ mobile_robot


BASE = {"model": "differential", "wheel_radius": 0.05, "track": 0.3}


def test_differential_forward_and_inverse() -> None:
    straight = r("mobile_robot", **BASE, mode="forward", omega_left=10.0, omega_right=10.0)
    assert straight["v"] == pytest.approx(0.5, rel=1e-12, abs=0)
    assert straight["omega"] == 0.0 and straight["turning_radius"] is None
    spin = r("mobile_robot", **BASE, mode="forward", omega_left=-4.0, omega_right=4.0)
    assert spin["v"] == 0.0 and spin["omega"] == pytest.approx(0.05 * 8.0 / 0.3, rel=1e-12, abs=0)
    turn = r("mobile_robot", **BASE, mode="forward", omega_left=6.0, omega_right=9.0)
    back = r("mobile_robot", **BASE, mode="inverse", v=turn["v"], omega=turn["omega"])
    assert back["omega_left"] == pytest.approx(6.0, rel=1e-12, abs=0)
    assert back["omega_right"] == pytest.approx(9.0, rel=1e-12, abs=0)
    assert turn["turning_radius"] == pytest.approx(turn["v"] / turn["omega"], rel=1e-12, abs=0)


def test_odometry_full_circle_returns_to_the_start() -> None:
    w = r("mobile_robot", **BASE, mode="forward", omega_left=6.0, omega_right=9.0)["omega"]
    period = 2 * math.pi / w
    steps = [[6.0, 9.0, period / 7] for _ in range(7)]
    res = r("mobile_robot", **BASE, mode="odometry", pose=[1.0, 2.0, 30.0], steps=steps)
    assert res["pose"][:2] == pytest.approx([1.0, 2.0], rel=0, abs=1e-9)
    assert res["pose"][2] == pytest.approx(30.0, rel=0, abs=1e-9)
    radius = r("mobile_robot", **BASE, mode="forward", omega_left=6.0, omega_right=9.0)
    assert res["distance"] == pytest.approx(
        2 * math.pi * radius["turning_radius"], rel=1e-12, abs=0
    )
    assert len(res["path"]) == 8


def test_odometry_straight_line() -> None:
    res = r(
        "mobile_robot", **BASE, mode="odometry", pose=[0.0, 0.0, 90.0], steps=[[10.0, 10.0, 2.0]]
    )
    assert res["pose"] == pytest.approx([0.0, 1.0, 90.0], rel=0, abs=1e-12)


def test_mobile_wrong_data() -> None:
    assert rerr("mobile_robot", **BASE, mode="fly") == "INVALID_ARGUMENT"
    assert rerr("mobile_robot", model="omni", wheel_radius=0.05, track=0.3, mode="forward") == (
        "INVALID_ARGUMENT"
    )
    bad = {**BASE, "wheel_radius": 0.0}
    assert rerr("mobile_robot", **bad, mode="forward", omega_left=1, omega_right=1) == (
        "INVALID_ARGUMENT"
    )


# ------------------------------------------------------------------ input checks


@pytest.mark.parametrize(
    "robot",
    [
        None,
        {"links": []},
        {"links": [{"a": 1.0, "joint": "spherical"}]},
        {"links": [{"a": float("nan")}]},
        {"links": [{"a": 1.0, "limits": [10, -10]}]},
        {"links": [{"a": 1.0}], "convention": "craig"},
        {"links": [{"a": 1.0}] * 33},
        {"links": [{"a": 1.0, "inertia": [[1, 0], [0, 1]]}]},
        {"links": [{"a": 1.0}], "tool": [0, 0]},
    ],
)
def test_wrong_robot_is_refused(robot: object) -> None:
    assert rerr("robot_fk", robot=robot, q=[0.0]) == "INVALID_ARGUMENT"


def test_wrong_joint_values_are_refused() -> None:
    assert rerr("robot_fk", robot=arm2(), q=[0.0]) == "INVALID_ARGUMENT"
    assert rerr("robot_fk", robot=arm2(), q=[0.0, "x"]) == "INVALID_ARGUMENT"
    assert rerr("robot_jacobian", robot=arm2(), q=[0.0, 0.0], wrench=[1, 2]) == "INVALID_ARGUMENT"
    assert rerr("robot_ik", robot=arm2(), target=[1, 2]) == "INVALID_ARGUMENT"


# ------------------------------------------------------------------ added after the mutation test


def _scaled(robot: dict, k: float) -> dict:
    links = [{**lk, "a": lk.get("a", 0.0) * k, "d": lk.get("d", 0.0) * k} for lk in robot["links"]]
    return {**robot, "links": links, "tool": [v * k for v in robot.get("tool", [0, 0, 0])]}


def test_singular_is_relative_to_the_largest_singular_value() -> None:
    # Near the wrist singularity the smallest singular value is about q5 in rad. In millimetres the
    # largest grows to about 1000: the same pose counts as singular, in metres it does not.
    q = [10.0, 35.0, -20.0, 40.0, 1e-5, -15.0]
    metres = r("robot_jacobian", robot=ARM6, q=q)
    mm = r("robot_jacobian", robot=_scaled(ARM6, 1000.0), q=q)
    s_m, s_mm = metres["singular_values"], mm["singular_values"]
    assert s_m[-1] > 1e-9 * s_m[0] and metres["singular"] is False
    assert s_mm[-1] < 1e-9 * s_mm[0] and mm["singular"] is True


def test_ik_numeric_stays_inside_the_limits() -> None:
    robot = {"links": [{"a": 1.0}, {"a": 0.8, "limits": [5.0, 170.0]}, {"a": 0.3}]}
    target = fk(robot, [20.0, 60.0, -30.0])["position"]
    res = r("robot_ik", robot=robot, target=target, q0=[0.0, -30.0, 0.0])
    assert res["method"] == "numeric"
    assert 5.0 - 1e-9 <= res["q"][1] <= 170.0 + 1e-9
    assert np.allclose(fk(robot, res["q"])["position"], target, rtol=0, atol=1e-9)


@pytest.mark.parametrize(("robot", "q"), [(ARM6, Q6), (SCARA, QS), (POLAR, QP)])
def test_coriolis_is_the_lagrange_term_of_the_mass_matrix(robot: dict, q: list[float]) -> None:
    # c(q, qd) = dM/dt qd - 1/2 [qd^T dM/dq_k qd]_k (Lagrange), with dM/dq_k by finite differences
    # of the mass matrix, which the kinetic energy test checks on its own.
    heavy = {**_heavy(robot), "gravity": [0.0, 0.0, 0.0]}
    qd = [30.0 if k == "revolute" else 0.05 for k in kinds(robot)]
    n = len(q)
    res = r("robot_dynamics", robot=heavy, q=q, qd=qd, qdd=[0.0] * n)
    dm = []
    for i in range(n):
        h = 1e-3 if kinds(robot)[i] == "revolute" else 1e-5
        qp, qm = list(q), list(q)
        qp[i] += h
        qm[i] -= h
        hs = math.radians(h) if kinds(robot)[i] == "revolute" else h
        mp = np.array(r("robot_dynamics", robot=heavy, q=qp, qd=[0.0] * n)["mass_matrix"])
        mm = np.array(r("robot_dynamics", robot=heavy, q=qm, qd=[0.0] * n)["mass_matrix"])
        dm.append((mp - mm) / (2 * hs))
    w = to_si(robot, qd)
    mdot = sum(dm[k] * w[k] for k in range(n))
    want = mdot @ w - 0.5 * np.array([w @ dm[k] @ w for k in range(n)])
    assert np.allclose(res["coriolis_torques"], want, rtol=1e-5, atol=1e-7)


def test_cartesian_line_starts_and_stops_at_rest() -> None:
    t0 = fk(ARM6, Q6)["matrix"]
    t1 = fk(ARM6, [40.0, 20.0, -10.0, -30.0, 50.0, 60.0])["matrix"]
    res = r("trajectory", profile="cartesian_line", T0=t0, T1=t1, t_f=1.0, n_points=1000)
    s = res["s"]
    # Zero speed and zero acceleration at both ends: s grows slower than tau^2 near the start.
    assert s[1] < 1e-7 and 1.0 - s[-2] < 1e-7
    assert all(a <= b for a, b in itertools.pairwise(s))


def test_odometry_quarter_turn_to_the_left() -> None:
    fw = r("mobile_robot", **BASE, mode="forward", omega_left=6.0, omega_right=9.0)
    radius, w = fw["turning_radius"], fw["omega"]
    quarter = (math.pi / 2) / w
    res = r(
        "mobile_robot", **BASE, mode="odometry", pose=[0.0, 0.0, 0.0], steps=[[6.0, 9.0, quarter]]
    )
    # Turning left from the origin facing +x: the centre is at (0, R), a quarter ends at (R, R).
    assert res["pose"] == pytest.approx([radius, radius, 90.0], rel=1e-12, abs=1e-12)


def test_ik_numeric_clips_the_start_to_the_limits() -> None:
    # From an elbow-down start the unconstrained iteration would end on the elbow-down solution;
    # the limits of joint 2 allow only the elbow-up one.
    robot = arm2()
    robot["links"][1]["limits"] = [5.0, 170.0]
    target = fk(robot, [40.0, 65.0])["position"]
    res = r("robot_ik", robot=robot, target=target, q0=[0.0, -60.0], method="numeric")
    assert res["q"] == pytest.approx([40.0, 65.0], rel=0, abs=1e-7)
