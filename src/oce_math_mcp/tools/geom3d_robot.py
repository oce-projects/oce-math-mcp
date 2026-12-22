"""Robotics operations of geom3d_calc (decision D124, level 16, drawer `robotics`).

Robot arms described by Denavit-Hartenberg rows (classic or modified) with revolute and prismatic
joints, and wheeled robots with differential drive. Deterministic calculation only: no robot
description files, no simulation, no collisions.

Units: joint values of revolute joints in degrees (speeds deg/s, accelerations deg/s^2), prismatic
joints in metres; results in SI with radians (Jacobian columns per rad, torques N m, forces N).

Sources: J. J. Craig, Introduction to Robotics (modified DH, Newton-Euler); M. W. Spong,
S. Hutchinson, M. Vidyasagar, Robot Modeling and Control (classic DH, Jacobian, two-link dynamics);
B. Siciliano et al., Robotics: Modelling, Planning and Control (trajectories, damped least squares);
T. Yoshikawa, Manipulability of Robotic Mechanisms (1985); R. Siegwart, I. Nourbakhsh,
D. Scaramuzza, Introduction to Autonomous Mobile Robots (differential drive).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from ..envelope import Ctx
from ..errors import ToolError
from .geom3d_calc import P, op

MAX_LINKS = 32
MAX_POINTS = 1000
MAX_STEPS = 10_000
G0 = 9.80665
SINGULAR = 1e-9


@dataclass(frozen=True)
class Link:
    a: float
    alpha: float  # rad
    d: float
    theta: float  # rad
    prismatic: bool
    limits: tuple[float, float] | None  # input unit (deg or m)
    mass: float | None
    com: np.ndarray
    inertia: np.ndarray


@dataclass(frozen=True)
class Robot:
    links: tuple[Link, ...]
    modified: bool
    tool: np.ndarray
    gravity: np.ndarray


_EXAMPLE = '{"links": [{"a": 1.0}, {"a": 0.7}]}'


def _bad(msg: str, example: str = _EXAMPLE) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _num(raw: Any, name: str, default: float | None = None) -> float:
    if raw is None and default is not None:
        return default
    if isinstance(raw, bool) or not isinstance(raw, int | float):
        raise _bad(f"'{name}' must be a number.")
    v = float(raw)
    if not math.isfinite(v):
        raise _bad(f"'{name}' must be finite.")
    return v


def _vec(raw: Any, name: str, n: int | None = None) -> np.ndarray:
    if not isinstance(raw, list | tuple) or not raw:
        raise _bad(f"'{name}' must be a list of numbers.")
    v = np.array([_num(x, f"{name}[{i}]") for i, x in enumerate(raw)], dtype=float)
    if n is not None and len(v) != n:
        raise _bad(f"'{name}' must have {n} values.")
    return v


def _mat(raw: Any, name: str, rows: int, cols: int) -> np.ndarray:
    if not isinstance(raw, list | tuple) or len(raw) != rows:
        raise _bad(f"'{name}' must be a {rows}x{cols} matrix (list of rows).")
    return np.array([_vec(row, f"{name}[{i}]", cols) for i, row in enumerate(raw)])


def _robot(raw: Any) -> Robot:
    if not isinstance(raw, dict):
        raise _bad("params.robot is needed: an object with 'links'.")
    conv = raw.get("convention", "classic")
    if conv not in ("classic", "modified"):
        raise _bad("robot.convention: 'classic' or 'modified'.")
    rows = raw.get("links")
    if not isinstance(rows, list) or not rows:
        raise _bad("robot.links must be a non-empty list of objects.")
    if len(rows) > MAX_LINKS:
        raise _bad(f"robot.links: at most {MAX_LINKS} links.")
    links = []
    for i, lk in enumerate(rows):
        if not isinstance(lk, dict):
            raise _bad(f"robot.links[{i}] must be an object.")
        joint = lk.get("joint", "revolute")
        if joint not in ("revolute", "prismatic"):
            raise _bad(f"robot.links[{i}].joint: 'revolute' or 'prismatic'.")
        lim = None
        if lk.get("limits") is not None:
            lo, hi = _vec(lk["limits"], f"links[{i}].limits", 2)
            if lo > hi:
                raise _bad(f"robot.links[{i}].limits: min greater than max.")
            lim = (float(lo), float(hi))
        mass = None if lk.get("mass") is None else _num(lk["mass"], f"links[{i}].mass")
        if mass is not None and mass < 0:
            raise _bad(f"robot.links[{i}].mass must not be negative.")
        com = _vec(lk.get("com", [0, 0, 0]), f"links[{i}].com", 3)
        inertia = _mat(lk.get("inertia", [[0] * 3] * 3), f"links[{i}].inertia", 3, 3)
        if not np.allclose(inertia, inertia.T, rtol=1e-9, atol=1e-12):
            raise _bad(f"robot.links[{i}].inertia must be symmetric.")
        links.append(
            Link(
                a=_num(lk.get("a"), f"links[{i}].a", 0.0),
                alpha=math.radians(_num(lk.get("alpha_deg"), f"links[{i}].alpha_deg", 0.0)),
                d=_num(lk.get("d"), f"links[{i}].d", 0.0),
                theta=math.radians(_num(lk.get("theta_deg"), f"links[{i}].theta_deg", 0.0)),
                prismatic=joint == "prismatic",
                limits=lim,
                mass=mass,
                com=com,
                inertia=inertia,
            )
        )
    tool = _vec(raw["tool"], "robot.tool", 3) if raw.get("tool") is not None else np.zeros(3)
    grav = (
        _vec(raw["gravity"], "robot.gravity", 3)
        if raw.get("gravity") is not None
        else np.array([0.0, 0.0, -G0])
    )
    return Robot(tuple(links), conv == "modified", tool, grav)


def _joints(raw: Any, rb: Robot, name: str, default_zero: bool = False) -> np.ndarray:
    """Joint values in the input unit (deg or m)."""
    n = len(rb.links)
    if raw is None and default_zero:
        return np.zeros(n)
    v = _vec(raw, name)
    if len(v) != n:
        raise _bad(f"'{name}' must have one value per link ({n}).", "[0, 30]")
    return v


def _si(rb: Robot, v: np.ndarray) -> np.ndarray:
    return np.array(
        [x if lk.prismatic else math.radians(x) for x, lk in zip(v, rb.links, strict=True)]
    )


def _from_si(rb: Robot, v: np.ndarray) -> np.ndarray:
    return np.array(
        [x if lk.prismatic else math.degrees(x) for x, lk in zip(v, rb.links, strict=True)]
    )


# ------------------------------------------------------------------ kinematics


def _rx(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])


def _rz(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def _tr(x: float, y: float, z: float) -> np.ndarray:
    t = np.eye(4)
    t[:3, 3] = (x, y, z)
    return t


def _chain(rb: Robot, q_si: np.ndarray) -> tuple[list[np.ndarray], list[np.ndarray], np.ndarray]:
    """Frames of the links, frames of the joint axes (z = axis) and the tool frame."""
    t = np.eye(4)
    frames, axes = [], []
    for lk, qi in zip(rb.links, q_si, strict=True):
        theta = lk.theta + (0.0 if lk.prismatic else qi)
        d = lk.d + (qi if lk.prismatic else 0.0)
        if rb.modified:
            t = t @ _rx(lk.alpha) @ _tr(lk.a, 0, 0)
            axes.append(t.copy())
            t = t @ _rz(theta) @ _tr(0, 0, d)
        else:
            axes.append(t.copy())
            t = t @ _rz(theta) @ _tr(0, 0, d) @ _tr(lk.a, 0, 0) @ _rx(lk.alpha)
        frames.append(t.copy())
    return frames, axes, t @ _tr(*rb.tool)


def _jacobian(rb: Robot, q_si: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    _, axes, tip = _chain(rb, q_si)
    p = tip[:3, 3]
    cols = []
    for lk, ax in zip(rb.links, axes, strict=True):
        z, o = ax[:3, 2], ax[:3, 3]
        if lk.prismatic:
            cols.append(np.concatenate([z, np.zeros(3)]))
        else:
            cols.append(np.concatenate([np.cross(z, p - o), z]))
    return np.array(cols).T, tip


def _check_offsets(rb: Robot, q: np.ndarray, ctx: Ctx) -> None:
    """D140: a model wrote the joint angles both in theta_deg and in q, and they were added in silence."""
    pairs = [
        (math.degrees(k.theta), v) for k, v in zip(rb.links, q, strict=True) if not k.prismatic
    ]
    if any(abs(v) > 1e-9 for _, v in pairs) and all(abs(o - v) < 1e-9 for o, v in pairs):
        used = ", ".join(f"{o + v:g}" for o, v in pairs)
        ctx.warn(
            "theta_deg of every link is equal to q: theta_deg is a constant offset added to q, so the "
            f"angles used are {used} degrees. If q already holds the joint angles, leave theta_deg out."
        )


def _check_limits(rb: Robot, q: np.ndarray, ctx: Ctx) -> None:
    _check_offsets(rb, q, ctx)
    for i, (lk, v) in enumerate(zip(rb.links, q, strict=True)):
        if lk.limits and not lk.limits[0] - 1e-9 <= v <= lk.limits[1] + 1e-9:
            ctx.warn(f"Joint {i + 1} = {v:.6g} is outside its limits {list(lk.limits)}.")


def _pose(m: np.ndarray) -> dict[str, Any]:
    rot = Rotation.from_matrix(m[:3, :3])
    x, y, z, w = rot.as_quat()
    qq = np.array([w, x, y, z])
    if qq[0] < 0:
        qq = -qq
    return {
        "matrix": m.tolist(),
        "position": m[:3, 3].tolist(),
        "rotation_matrix": m[:3, :3].tolist(),
        "quat": qq.tolist(),
        "euler_zyx_deg": np.degrees(rot.as_euler("ZYX")).tolist(),
    }


@op("robot_fk")
def _fk(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    rb = _robot(p.get("robot"))
    q = _joints(p.get("q"), rb, "q")
    _check_limits(rb, q, ctx)
    frames, _, tip = _chain(rb, _si(rb, q))
    ctx.formula = "T = A1 A2 ... An Ttool (classic: Rz Tz Tx Rx; modified: Rx Tx Rz Tz)"
    ctx.formatted = f"Tool position {np.round(tip[:3, 3], 6).tolist()}"
    return {
        **_pose(tip),
        "frames": [f[:3, 3].tolist() for f in frames],
        "frame_matrices": [f.tolist() for f in frames],
    }


def _manip(m: np.ndarray) -> float:
    """sqrt(det(J J^T)) with full row rank possible, else sqrt(det(J^T J)) (product of singular values)."""
    s = np.linalg.svd(m, compute_uv=False)
    return float(np.prod(s))


@op("robot_jacobian")
def _jac(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    rb = _robot(p.get("robot"))
    q = _joints(p.get("q"), rb, "q")
    _check_limits(rb, q, ctx)
    j, _ = _jacobian(rb, _si(rb, q))
    s = np.linalg.svd(j, compute_uv=False)
    jv = j[:3]
    sv = np.linalg.svd(jv, compute_uv=False)
    out: dict[str, Any] = {
        "jacobian": j.tolist(),
        "singular_values": s.tolist(),
        "manipulability": _manip(j),
        "manipulability_position": _manip(jv),
        "condition_number": float(s[0] / s[-1]) if s[-1] > 0 else math.inf,
        "singular": bool(s[-1] < SINGULAR * s[0]),
        "singular_position": bool(sv[-1] < SINGULAR * sv[0]),
    }
    if p.get("qd") is not None:
        out["twist"] = (j @ _si(rb, _joints(p["qd"], rb, "qd"))).tolist()
    if p.get("wrench") is not None:
        out["joint_torques"] = (j.T @ _vec(p["wrench"], "wrench", 6)).tolist()
    ctx.formula = (
        "J_i = [z_i x (p - o_i); z_i] revolute, [z_i; 0] prismatic; w = product of singular values"
    )
    ctx.formatted = f"Manipulability {out['manipulability']:.6g}" + (
        " (singular)" if out["singular"] else ""
    )
    return out


# ------------------------------------------------------------------ inverse kinematics


def _target(raw: Any) -> tuple[np.ndarray, np.ndarray | None]:
    if isinstance(raw, list | tuple) and raw and isinstance(raw[0], list | tuple):
        m = _mat(raw, "target", 4, 4)
        if not np.allclose(m[3], [0, 0, 0, 1], atol=1e-12):
            raise _bad("target: the last row of a 4x4 matrix is [0, 0, 0, 1].")
        rot = m[:3, :3]
        if not np.allclose(rot @ rot.T, np.eye(3), atol=1e-9):
            raise _bad("target: the 3x3 part is not a rotation.")
        return m[:3, 3], rot
    return _vec(raw, "target", 3), None


def _planar(rb: Robot) -> bool:
    return (
        not rb.modified
        and len(rb.links) in (2, 3)
        and not np.any(rb.tool)
        and all(
            not lk.prismatic and lk.alpha == 0 and lk.d == 0 and lk.theta == 0 and lk.a > 0
            for lk in rb.links
        )
    )


def _two_link(x: float, y: float, l1: float, l2: float) -> list[tuple[float, float]]:
    r2 = x * x + y * y
    c2 = (r2 - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if c2 > 1 + 1e-12 or c2 < -1 - 1e-12:
        raise ToolError(
            "MATH_ERROR",
            f"Target out of reach: distance {math.sqrt(r2):.6g}, reach from {abs(l1 - l2):.6g} "
            f"to {l1 + l2:.6g}.",
        )
    c2 = min(1.0, max(-1.0, c2))
    out = []
    for sign in (1.0, -1.0):
        q2 = sign * math.acos(c2)
        q1 = math.atan2(y, x) - math.atan2(l2 * math.sin(q2), l1 + l2 * math.cos(q2))
        out.append((q1, q2))
    return out


def _wrap(v: np.ndarray, rb: Robot) -> np.ndarray:
    return np.array(
        [
            x if lk.prismatic else (x + 180.0) % 360.0 - 180.0
            for x, lk in zip(v, rb.links, strict=True)
        ]
    )


def _within(rb: Robot, q: np.ndarray) -> bool:
    return all(
        lk.limits is None or lk.limits[0] - 1e-9 <= v <= lk.limits[1] + 1e-9
        for lk, v in zip(rb.links, q, strict=True)
    )


def _closed_form(rb: Robot, pos: np.ndarray, rot: np.ndarray | None) -> list[np.ndarray]:
    ls = [lk.a for lk in rb.links]
    if abs(pos[2]) > 1e-12:
        raise ToolError("MATH_ERROR", "Target out of reach: a planar arm stays in z = 0.")
    if len(ls) == 2:
        sols = _two_link(pos[0], pos[1], ls[0], ls[1])
        return [np.degrees(s) for s in sols]
    assert rot is not None
    phi = math.atan2(rot[1, 0], rot[0, 0])
    wx, wy = pos[0] - ls[2] * math.cos(phi), pos[1] - ls[2] * math.sin(phi)
    return [np.degrees([q1, q2, phi - q1 - q2]) for q1, q2 in _two_link(wx, wy, ls[0], ls[1])]


def _error(tip: np.ndarray, pos: np.ndarray, rot: np.ndarray | None) -> np.ndarray:
    e = pos - tip[:3, 3]
    if rot is None:
        return e
    w = Rotation.from_matrix(rot @ tip[:3, :3].T).as_rotvec()
    return np.concatenate([e, w])


def _numeric(
    rb: Robot, pos: np.ndarray, rot: np.ndarray | None, q0: np.ndarray, lam: float, iters: int
) -> tuple[np.ndarray, int, np.ndarray] | None:
    lo = np.array([-np.inf if lk.limits is None else lk.limits[0] for lk in rb.links])
    hi = np.array([np.inf if lk.limits is None else lk.limits[1] for lk in rb.links])
    lo, hi = _si(rb, lo), _si(rb, hi)
    q = np.clip(_si(rb, q0), lo, hi)
    rows = 3 if rot is None else 6
    for k in range(1, iters + 1):
        j, tip = _jacobian(rb, q)
        e = _error(tip, pos, rot)
        if np.linalg.norm(e[:3]) < 1e-12 and (rot is None or np.linalg.norm(e[3:]) < 1e-12):
            return q, k - 1, e
        jj = j[:rows]
        # Damped least squares; lambda falls with the error so that the last steps are Gauss-Newton.
        lam_k = lam * min(1.0, float(np.linalg.norm(e)))
        dq = jj.T @ np.linalg.solve(jj @ jj.T + lam_k**2 * np.eye(rows), e)
        q = np.clip(q + dq, lo, hi)
    _, tip = _jacobian(rb, q)
    e = _error(tip, pos, rot)
    if np.linalg.norm(e[:3]) < 1e-10 and (rot is None or np.linalg.norm(e[3:]) < 1e-10):
        return q, iters, e
    return None


@op("robot_ik")
def _ik(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    rb = _robot(p.get("robot"))
    pos, rot = _target(p.get("target"))
    q0 = _joints(p.get("q0"), rb, "q0", default_zero=True)
    method = p.get("method", "auto")
    if method not in ("auto", "closed_form", "numeric"):
        raise _bad("method: 'auto', 'closed_form' or 'numeric'.")
    planar = _planar(rb) and (len(rb.links) == 2 or rot is not None)
    if method == "closed_form" and not planar:
        raise _bad(
            "closed_form: only planar 2R arms, or planar 3R arms with a 4x4 target (classic DH, "
            "alpha = d = theta = 0, no tool)."
        )
    if method != "numeric" and planar:
        sols = [_wrap(s, rb) for s in _closed_form(rb, pos, rot)]
        if rot is not None and not np.allclose(
            rot[2], [0, 0, 1], atol=1e-9
        ):  # orientation out of the plane
            raise ToolError("MATH_ERROR", "Target out of reach: a planar arm keeps z vertical.")
        sols = [s for s in sols if _within(rb, s)]
        if not sols:
            raise ToolError("MATH_ERROR", "No solution inside the joint limits.")
        dist = [float(np.linalg.norm(_wrap(s - q0, rb))) for s in sols]
        best = sols[int(np.argmin(dist))]
        _, tip = _jacobian(rb, _si(rb, best))
        e = _error(tip, pos, rot)
        ctx.formula = "q2 = +-acos((r^2 - l1^2 - l2^2) / (2 l1 l2)); q1 = atan2(y, x) - atan2(l2 s2, l1 + l2 c2)"
        ctx.formatted = f"{len(sols)} solutions; closest to q0: {np.round(best, 6).tolist()}"
        return {
            "method": "closed_form",
            "solutions": [s.tolist() for s in sols],
            "q": best.tolist(),
            "residual": _residual(e),
            "iterations": 0,
            "converged": True,
        }
    lam = _num(p.get("lambda"), "lambda", 0.01)
    iters = p.get("max_iter", 500)
    if isinstance(iters, bool) or not isinstance(iters, int) or not 1 <= iters <= 5000:
        raise _bad("max_iter must be an integer from 1 to 5000.")
    seeds = [q0] + [q0 + _from_si(rb, np.full(len(q0), s)) for s in (0.7, -0.7, 1.4, -1.4)]
    for seed in seeds:
        found = _numeric(rb, pos, rot, seed, lam, iters)
        if found is not None:
            q, k, e = found
            qd = _wrap(_from_si(rb, q), rb)
            ctx.formula = "dq = J^T (J J^T + lambda^2 I)^-1 e (damped least squares)"
            ctx.formatted = f"q = {np.round(qd, 6).tolist()} after {k} iterations"
            return {
                "method": "numeric",
                "solutions": [qd.tolist()],
                "q": qd.tolist(),
                "residual": _residual(e),
                "iterations": k,
                "converged": True,
            }
    raise ToolError(
        "MATH_ERROR",
        "The numeric inverse kinematics did not converge: the target may be out of reach or "
        "outside the joint limits; try another q0.",
    )


def _residual(e: np.ndarray) -> dict[str, float]:
    return {
        "position": float(np.linalg.norm(e[:3])),
        "orientation_rad": float(np.linalg.norm(e[3:])) if len(e) > 3 else 0.0,
    }


# ------------------------------------------------------------------ dynamics


def _rne(rb: Robot, q: np.ndarray, qd: np.ndarray, qdd: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Recursive Newton-Euler in the base frame: joint torques (N m) or forces (N)."""
    frames, axes, _ = _chain(rb, q)
    n = len(rb.links)
    w = np.zeros(3)
    dw = np.zeros(3)
    ref = np.zeros(3)
    a_ref = -g  # gravity as an upward acceleration of the base
    joints, forces, moments, coms = [], [], [], []
    for i, lk in enumerate(rb.links):
        z, o = axes[i][:3, 2], axes[i][:3, 3]
        a_j = a_ref + np.cross(dw, o - ref) + np.cross(w, np.cross(w, o - ref))
        if lk.prismatic:
            a_j = a_j + z * qdd[i] + 2 * np.cross(w, z * qd[i])
        else:
            dw = dw + z * qdd[i] + np.cross(w, z * qd[i])
            w = w + z * qd[i]
        ref, a_ref = o, a_j
        rot = frames[i][:3, :3]
        c = frames[i][:3, 3] + rot @ lk.com
        a_c = a_j + np.cross(dw, c - o) + np.cross(w, np.cross(w, c - o))
        iw = rot @ lk.inertia @ rot.T
        assert lk.mass is not None
        forces.append(lk.mass * a_c)
        moments.append(iw @ dw + np.cross(w, iw @ w))
        joints.append((z, o))
        coms.append(c)
    tau = np.zeros(n)
    f_next = np.zeros(3)
    n_next = np.zeros(3)
    o_next = np.zeros(3)
    for i in range(n - 1, -1, -1):
        z, o = joints[i]
        f = forces[i] + f_next
        m = moments[i] + np.cross(coms[i] - o, forces[i]) + n_next + np.cross(o_next - o, f_next)
        tau[i] = z @ f if rb.links[i].prismatic else z @ m
        f_next, n_next, o_next = f, m, o
    return tau


@op("robot_dynamics")
def _dyn(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    rb = _robot(p.get("robot"))
    if any(lk.mass is None for lk in rb.links):
        raise _bad(
            "robot_dynamics needs mass (kg), com (m, link frame) and inertia (kg m^2 about the "
            "centre of mass, link frame) on every link.",
            '{"links": [{"a": 1, "mass": 2, "com": [-0.5, 0, 0], "inertia": [[0, 0, 0], [0, 0, 0], [0, 0, 0.1]]}]}',
        )
    _check_offsets(rb, _joints(p.get("q"), rb, "q"), ctx)
    q = _si(rb, _joints(p.get("q"), rb, "q"))
    qd = _si(rb, _joints(p.get("qd"), rb, "qd", default_zero=True))
    qdd = _si(rb, _joints(p.get("qdd"), rb, "qdd", default_zero=True))
    n = len(q)
    zero = np.zeros(n)
    no_g = np.zeros(3)
    tau = _rne(rb, q, qd, qdd, rb.gravity)
    grav = _rne(rb, q, zero, zero, rb.gravity)
    cor = _rne(rb, q, qd, zero, no_g)
    mass = np.array([_rne(rb, q, zero, np.eye(n)[k], no_g) for k in range(n)]).T
    mass = (mass + mass.T) / 2
    ctx.formula = "tau = M(q) qdd + c(q, qd) + g(q), recursive Newton-Euler"
    ctx.formatted = f"tau = {np.round(tau, 6).tolist()}"
    return {
        "torques": tau.tolist(),
        "mass_matrix": mass.tolist(),
        "gravity_torques": grav.tolist(),
        "coriolis_torques": cor.tolist(),
    }


# ------------------------------------------------------------------ trajectories


def _points(p: dict[str, Any]) -> int:
    n = p.get("n_points", 11)
    if isinstance(n, bool) or not isinstance(n, int) or not 2 <= n <= MAX_POINTS:
        raise _bad(
            f"n_points must be an integer from 2 to {MAX_POINTS}.",
            '{"profile": "quintic", "q0": 0, "q1": 90, "t_f": 2, "n_points": 21}',
        )
    return n


def _ends(p: dict[str, Any], key: str, n: int | None) -> np.ndarray:
    raw = p.get(key)
    if raw is None:
        return np.zeros(n or 1)
    v = _vec(raw, key) if isinstance(raw, list | tuple) else np.array([_num(raw, key)])
    if n is not None and len(v) != n:
        if len(v) == 1:
            return np.full(n, v[0])
        raise _bad(f"'{key}' must have {n} values, as q0.")
    return v


def _poly(q0: np.ndarray, q1: np.ndarray, p: dict[str, Any], t_f: float, quintic: bool):
    n = len(q0)
    v0, v1 = _ends(p, "v0", n), _ends(p, "v1", n)
    rows = [[1, 0, 0, 0], [0, 1, 0, 0], [1, t_f, t_f**2, t_f**3], [0, 1, 2 * t_f, 3 * t_f**2]]
    if quintic:
        a0, a1 = _ends(p, "a0", n), _ends(p, "a1", n)
        rows = [
            [1, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0],
            [0, 0, 2, 0, 0, 0],
            [1, t_f, t_f**2, t_f**3, t_f**4, t_f**5],
            [0, 1, 2 * t_f, 3 * t_f**2, 4 * t_f**3, 5 * t_f**4],
            [0, 0, 2, 6 * t_f, 12 * t_f**2, 20 * t_f**3],
        ]
        rhs = [np.array([q0[j], v0[j], a0[j], q1[j], v1[j], a1[j]]) for j in range(n)]
    else:
        rhs = [np.array([q0[j], v0[j], q1[j], v1[j]]) for j in range(n)]
    a = np.array(rows, dtype=float)
    return [np.linalg.solve(a, b) for b in rhs]


def _lspb(q0: float, q1: float, t_f: float, v: float) -> tuple[float, float]:
    """Blend time and acceleration of the trapezoid through q0, q1 in time t_f at cruise speed v."""
    dist = abs(q1 - q0)
    if dist == 0:
        return 0.0, 0.0
    if not dist / t_f < v <= 2 * dist / t_f + 1e-12:
        raise ToolError(
            "MATH_ERROR",
            f"Trapezoid not possible: the cruise speed must be above {dist / t_f:.6g} and at most "
            f"{2 * dist / t_f:.6g} (displacement / t_f and twice that).",
        )
    t_b = (v * t_f - dist) / v
    return t_b, v / t_b if t_b > 0 else math.inf


def _trap_eval(q0: float, q1: float, t_f: float, t_b: float, v: float, t: np.ndarray):
    s = 1.0 if q1 >= q0 else -1.0
    acc = v / t_b if t_b > 0 else 0.0
    pos, vel, accl = [], [], []
    for ti in t:
        if ti <= t_b:
            pos.append(q0 + s * 0.5 * acc * ti * ti)
            vel.append(s * acc * ti)
            accl.append(s * acc)
        elif ti <= t_f - t_b:
            pos.append(q0 + s * (0.5 * acc * t_b * t_b + v * (ti - t_b)))
            vel.append(s * v)
            accl.append(0.0)
        else:
            r = t_f - ti
            pos.append(q1 - s * 0.5 * acc * r * r)
            vel.append(s * acc * r)
            accl.append(-s * acc)
    return pos, vel, accl


def _shape(cols: list[list[float]], scalar: bool) -> list[Any]:
    rows = np.array(cols).T
    return rows[:, 0].tolist() if scalar else rows.tolist()


@op("trajectory")
def _traj(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    prof = p.get("profile")
    if prof not in ("cubic", "quintic", "trapezoid", "cartesian_line"):
        raise _bad(
            "params.profile: 'cubic', 'quintic', 'trapezoid' or 'cartesian_line'.",
            '{"profile": "quintic", "q0": 0, "q1": 90, "t_f": 2}',
        )
    n_pts = _points(p)
    if prof == "cartesian_line":
        return _cartesian(p, n_pts, ctx)
    scalar = not isinstance(p.get("q0"), list | tuple)
    q0 = _ends(p, "q0", None) if p.get("q0") is not None else None
    if q0 is None or p.get("q1") is None:
        raise _bad("params.q0 and params.q1 are needed (numbers or lists).")
    q1 = _ends(p, "q1", len(q0))
    if isinstance(p.get("q1"), list | tuple) and len(p["q1"]) != len(q0):
        raise _bad("q1 must have as many values as q0.")
    has_tf = p.get("t_f") is not None
    t_f = _num(p.get("t_f"), "t_f") if has_tf else 0.0
    if has_tf and t_f <= 0:
        raise _bad("t_f must be positive.")
    if prof in ("cubic", "quintic"):
        if not has_tf:
            raise _bad("params.t_f is needed (s).")
        coefs = _poly(q0, q1, p, t_f, prof == "quintic")
        t = np.linspace(0.0, t_f, n_pts)
        pos = [np.polyval(c[::-1], t).tolist() for c in coefs]
        vel = [np.polyval(np.polyder(c[::-1]), t).tolist() for c in coefs]
        acc = [np.polyval(np.polyder(c[::-1], 2), t).tolist() for c in coefs]
        ctx.formula = (
            "q(t) = a0 + a1 t + a2 t^2 + a3 t^3"
            + (" + a4 t^4 + a5 t^5" if prof == "quintic" else "")
            + ", coefficients from the boundary conditions"
        )
        ctx.formatted = f"{prof} profile in {t_f:.6g} s"
        return {
            "coefficients": [c.tolist() for c in coefs],
            "t": t.tolist(),
            "position": _shape(pos, scalar),
            "velocity": _shape(vel, scalar),
            "acceleration": _shape(acc, scalar),
        }
    v_max = _ends(p, "v_max", len(q0)) if p.get("v_max") is not None else None
    if v_max is None or np.any(v_max <= 0):
        raise _bad("params.v_max (positive) is needed by the trapezoid.")
    if not has_tf:
        if not scalar:
            raise _bad(
                "Minimum-time trapezoid: one joint at a time (q0 and q1 numbers); with lists give t_f."
            )
        a_max = _num(p.get("a_max"), "a_max") if p.get("a_max") is not None else 0.0
        if a_max <= 0:
            raise _bad("params.a_max (positive) is needed without t_f.")
        dist, v = abs(float(q1[0] - q0[0])), float(v_max[0])
        if dist * a_max <= v * v:
            t_b = math.sqrt(dist / a_max)
            v, t_f, tri = a_max * t_b, 2 * t_b, True
        else:
            t_b = v / a_max
            t_f, tri = dist / v + t_b, False
        t = np.linspace(0.0, t_f, n_pts)
        pos, vel, acc = _trap_eval(float(q0[0]), float(q1[0]), t_f, t_b, v, t)
        ctx.formula = "minimum time: t_acc = v_max / a_max (triangular: sqrt(D / a_max))"
        ctx.formatted = f"t_f = {t_f:.6g} s, peak speed {v:.6g}"
        return {
            "t_f": t_f,
            "t_acc": t_b,
            "v_peak": v,
            "triangular": tri,
            "t": t.tolist(),
            "position": pos,
            "velocity": vel,
            "acceleration": acc,
        }
    t = np.linspace(0.0, t_f, n_pts)
    pos, vel, acc, t_bs = [], [], [], []
    for j in range(len(q0)):
        t_b, _ = _lspb(float(q0[j]), float(q1[j]), t_f, float(v_max[j]))
        a, b, c = _trap_eval(float(q0[j]), float(q1[j]), t_f, t_b, float(v_max[j]), t)
        pos.append(a)
        vel.append(b)
        acc.append(c)
        t_bs.append(t_b)
    ctx.formula = "t_acc = (v t_f - D) / v, with D / t_f < v <= 2 D / t_f"
    ctx.formatted = f"Trapezoid in {t_f:.6g} s"
    return {
        "t_f": t_f,
        "t_acc": t_bs[0] if scalar else t_bs,
        "v_peak": float(v_max[0]) if scalar else v_max.tolist(),
        "triangular": False,
        "t": t.tolist(),
        "position": _shape(pos, scalar),
        "velocity": _shape(vel, scalar),
        "acceleration": _shape(acc, scalar),
    }


def _cartesian(p: dict[str, Any], n_pts: int, ctx: Ctx) -> dict[str, Any]:
    m0 = _mat(p.get("T0"), "T0", 4, 4)
    m1 = _mat(p.get("T1"), "T1", 4, 4)
    for name, m in (("T0", m0), ("T1", m1)):
        r = m[:3, :3]
        if not np.allclose(r @ r.T, np.eye(3), atol=1e-9) or not np.allclose(m[3], [0, 0, 0, 1]):
            raise _bad(f"{name} must be a 4x4 homogeneous transform.")
    t_f = _num(p.get("t_f"), "t_f")
    if t_f <= 0:
        raise _bad("t_f must be positive.")
    t = np.linspace(0.0, t_f, n_pts)
    tau = t / t_f
    s = 10 * tau**3 - 15 * tau**4 + 6 * tau**5  # quintic time scaling, rest to rest
    s[-1] = 1.0
    rots = Rotation.from_matrix(np.array([m0[:3, :3], m1[:3, :3]]))
    slerp = Slerp([0.0, 1.0], rots)
    quats = []
    for qx in slerp(s).as_quat():
        x, y, z, w = qx
        qq = np.array([w, x, y, z])
        quats.append((qq if qq[0] >= 0 else -qq).tolist())
    p0, p1 = m0[:3, 3], m1[:3, 3]
    ctx.formula = "p(s) = p0 + s (p1 - p0), orientation SLERP(R0, R1, s), s quintic in t"
    ctx.formatted = f"Straight line of {float(np.linalg.norm(p1 - p0)):.6g} in {t_f:.6g} s"
    return {
        "t": t.tolist(),
        "s": s.tolist(),
        "position": [(p0 + si * (p1 - p0)).tolist() for si in s],
        "quat": quats,
    }


# ------------------------------------------------------------------ wheeled robots


@op("mobile_robot")
def _mobile(args: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    p = P(args)
    ex = '{"model": "differential", "wheel_radius": 0.05, "track": 0.3, "mode": "forward", "omega_left": 6, "omega_right": 9}'
    if p.get("model", "differential") != "differential":
        raise _bad("params.model: only 'differential' (two driven wheels).", ex)
    r = _num(p.get("wheel_radius"), "wheel_radius")
    b = _num(p.get("track"), "track")
    if r <= 0 or b <= 0:
        raise _bad("wheel_radius and track must be positive (m).", ex)
    mode = p.get("mode")
    ctx.formula = "v = r (wr + wl) / 2, omega = r (wr - wl) / track"
    if mode == "forward":
        wl, wr = _num(p.get("omega_left"), "omega_left"), _num(p.get("omega_right"), "omega_right")
        v, w = r * (wr + wl) / 2, r * (wr - wl) / b
        rad = None if w == 0 else v / w
        ctx.formatted = f"v = {v:.6g} m/s, omega = {w:.6g} rad/s"
        return {"v": v, "omega": w, "turning_radius": rad}
    if mode == "inverse":
        v, w = _num(p.get("v"), "v"), _num(p.get("omega"), "omega")
        wl, wr = (v - w * b / 2) / r, (v + w * b / 2) / r
        ctx.formatted = f"left {wl:.6g} rad/s, right {wr:.6g} rad/s"
        return {"omega_left": wl, "omega_right": wr}
    if mode == "odometry":
        x, y, th = _vec(p.get("pose", [0, 0, 0]), "pose", 3)
        th = math.radians(th)
        steps = p.get("steps")
        if not isinstance(steps, list) or not steps or len(steps) > MAX_STEPS:
            raise _bad(
                f"params.steps: list of [omega_left, omega_right, dt], 1 to {MAX_STEPS}.", ex
            )
        path = [[x, y, math.degrees(th)]]
        dist = 0.0
        for i, st in enumerate(steps):
            wl, wr, dt = _vec(st, f"steps[{i}]", 3)
            if dt < 0:
                raise _bad(f"steps[{i}]: dt must not be negative.")
            v, w = r * (wr + wl) / 2, r * (wr - wl) / b
            if abs(w * dt) < 1e-15:
                x += v * dt * math.cos(th)
                y += v * dt * math.sin(th)
            else:
                x += v / w * (math.sin(th + w * dt) - math.sin(th))
                y -= v / w * (math.cos(th + w * dt) - math.cos(th))
            th += w * dt
            dist += abs(v) * dt
            path.append([x, y, math.degrees(th)])
        deg = (math.degrees(th) + 180.0) % 360.0 - 180.0
        ctx.formula += "; exact arc integration of every step"
        ctx.formatted = f"Pose x = {x:.6g} m, y = {y:.6g} m, theta = {deg:.6g} deg"
        return {"pose": [x, y, deg], "path": path, "distance": dist}
    raise _bad("params.mode: 'forward', 'inverse' or 'odometry'.", ex)
