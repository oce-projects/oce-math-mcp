"""Control systems, signals and PLC timing, level 18 (D127).

Every expected value comes from a method independent of the code:
- closed forms of textbooks (second-order overshoot, peak time, resonant peak, Butterworth -3 dB);
- `control_system` of this server for the 2 % settling time of a second-order system;
- numpy roots for Routh-Hurwitz (random integer polynomials) and for the root locus crossings;
- Nise examples 6.2 (zero in the first column), 6.4 (row of zeros), 8.x (K / s(s+1)(s+2));
- scipy.signal: tf2ss, ss2tf, place_poles, cont2discrete, bilinear, butter, cheby1, buttord,
  cheb1ord, freqs; SymPy inverse Laplace for a third-order step response;
- a brute-force simulation of the position-form PID for the PLC velocity-form coefficients.
"""

from __future__ import annotations

import math
import random

import numpy as np
import pytest
from scipy import signal
from sympy import Symbol, inverse_laplace_transform, lambdify

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok

OPS = (
    "tf_analysis",
    "frequency_response",
    "routh_hurwitz",
    "root_locus",
    "state_space",
    "discretize",
    "filter_design",
    "sampling",
    "plc_timing",
)


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_18() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "control_signals")
    kept = tuple(o for o in OPS if o != "sampling")
    assert d.parent == "eng_calc" and d.ops[: len(kept)] == kept
    parts = next(
        x for x in drawers.DRAWERS if x.name == "electronic_parts"
    )  # D186: the drawer was full
    assert "sampling" in parts.ops
    lv = next(x for x in levels.LEVELS if x.number == 18)
    assert lv.tools == ("control_signals", "outdoor_devices", "drive_parts")


# ------------------------------------------------------------------ tf_analysis


@pytest.mark.parametrize("zeta", [0.2, 0.5, 0.8])
def test_second_order_step_matches_closed_forms(zeta: float) -> None:
    wn = 3.0
    r = run("tf_analysis", num=[wn * wn], den=[1, 2 * zeta * wn, wn * wn])
    mp = 100 * math.exp(-math.pi * zeta / math.sqrt(1 - zeta * zeta))
    tp = math.pi / (wn * math.sqrt(1 - zeta * zeta))
    assert r["overshoot_pct"] == pytest.approx(mp, rel=1e-6)
    assert r["peak_time"] == pytest.approx(tp, rel=1e-5)
    ref = ok(
        "eng_calc",
        operation="control_system",
        params={"mode": "second_order", "zeta": zeta, "wn": wn},
    )
    assert r["settling_time_2pct"] == pytest.approx(ref["ts_2pct"], rel=1e-4)
    assert r["rise_time_10_90"] == pytest.approx(ref["tr_10_90"], rel=1e-4)
    assert r["damping"] == pytest.approx([zeta, zeta], rel=1e-12)
    assert r["natural_freq"] == pytest.approx([wn, wn], rel=1e-12)


def test_third_order_step_against_sympy_inverse_laplace() -> None:
    s, t = Symbol("s"), Symbol("t", positive=True)
    g = 6 / ((s + 3) * (s * s + s + 2))
    y = lambdify(t, inverse_laplace_transform(g / s, s, t), "numpy")
    tt = np.linspace(1e-9, 30, 3_000_001)
    yy = np.real(y(tt))
    r = run("tf_analysis", num=[6], den=[1, 4, 5, 6])
    final = 1.0
    assert r["final_value"] == pytest.approx(final, abs=1e-15)
    assert r["overshoot_pct"] == pytest.approx(100 * (yy.max() - final), rel=1e-6)
    assert r["peak_time"] == pytest.approx(tt[int(np.argmax(yy))], abs=1e-4)
    out = np.nonzero(np.abs(yy - final) > 0.02)[0]
    assert r["settling_time_2pct"] == pytest.approx(tt[out[-1]], abs=1e-4)


def test_unity_feedback_error_constants_nise_table_7_2() -> None:
    # G = 10 / (s (s + 1)(s + 2)) open loop is type 1: Kp infinite, Kv = 10 / 2 = 5, Ka = 0
    r = run("tf_analysis", num=[10], den=[1, 3, 2, 0], feedback="unity", K=0.5)
    assert r["system_type"] == 1
    assert r["Kp"] is None and r["Kv"] == pytest.approx(2.5) and r["Ka"] == 0.0
    assert r["ess_step"] == 0.0 and r["ess_ramp"] == pytest.approx(0.4)
    assert r["den_closed"] == [1.0, 3.0, 2.0, 5.0]
    assert r["stable"] is True  # K = 5 below the critical 6
    unstable = run("tf_analysis", num=[10], den=[1, 3, 2, 0], feedback="unity")
    assert unstable["stable"] is False and "overshoot_pct" not in unstable


def test_tf_refuses_improper_and_bad_input() -> None:
    assert "improper" in bad("tf_analysis", num=[1, 0, 0], den=[1, 1])
    assert "coefficients" in bad("tf_analysis", num="s+1", den=[1, 1])
    assert "zero polynomial" in bad("tf_analysis", num=[0, 0], den=[1, 1])


# ------------------------------------------------------------------ frequency_response


def test_frequency_response_against_scipy_freqs_and_closed_forms() -> None:
    zeta, wn = 0.2, 2.0
    num, den = [wn * wn], [1, 2 * zeta * wn, wn * wn]
    w = [0.1, 1.0, 2.0, 5.0, 50.0]
    r = run("frequency_response", num=num, den=den, w=w)
    _, h = signal.freqs(num, den, worN=w)
    assert r["magnitude"] == pytest.approx(np.abs(h).tolist(), rel=1e-12)
    assert r["phase_deg"] == pytest.approx(np.degrees(np.unwrap(np.angle(h))).tolist(), rel=1e-10)
    mr = 1 / (2 * zeta * math.sqrt(1 - zeta * zeta))
    assert r["resonant_peak_dB"] == pytest.approx(20 * math.log10(mr), rel=1e-9)
    assert r["resonant_freq"] == pytest.approx(wn * math.sqrt(1 - 2 * zeta * zeta), rel=1e-6)
    bw = wn * math.sqrt(1 - 2 * zeta**2 + math.sqrt(4 * zeta**4 - 4 * zeta**2 + 2))
    assert r["bandwidth"] == pytest.approx(bw, rel=1e-10)


def test_phase_is_continuous_with_integrators_and_rhp_zero() -> None:
    # (1 - s) / (s^2 (s + 1)): phase -180 at low w, goes to -180 - 90 - 90 = -360 at high w
    w = np.logspace(-3, 3, 61)
    r = run("frequency_response", num=[-1, 1], den=[1, 1, 0, 0], w=w.tolist())
    ph = np.array(r["phase_deg"])
    assert ph[0] == pytest.approx(-180, abs=0.2) and ph[-1] == pytest.approx(-360, abs=0.2)
    assert np.all(np.abs(np.diff(ph)) < 30)
    _, h = signal.freqs([-1, 1], [1, 1, 0, 0], worN=w)
    assert np.allclose(np.exp(1j * np.radians(ph)), h / np.abs(h), atol=1e-12)
    hz = run("frequency_response", num=[1], den=[1, 1], f=[1 / (2 * math.pi)])
    assert hz["magnitude_dB"][0] == pytest.approx(-10 * math.log10(2), rel=1e-12)
    assert "exactly one" in bad("frequency_response", num=[1], den=[1, 1])


# ------------------------------------------------------------------ routh_hurwitz


def _rhp(c: list[int]) -> tuple[int, int]:
    r = np.roots(c)
    return int(np.sum(r.real > 1e-7)), int(np.sum(np.abs(r.real) <= 1e-7))


def test_routh_matches_numpy_roots_on_random_polynomials() -> None:
    rnd = random.Random(127)
    checked = 0
    while checked < 300:
        deg = rnd.randint(1, 7)
        c = [rnd.randint(1, 5)] + [rnd.randint(-9, 9) for _ in range(deg)]
        rhp, jw = _rhp(c)
        if jw:  # roots on the axis are checked in the exact cases below
            continue
        r = run("routh_hurwitz", coefficients=c)
        assert (r["rhp_roots"], r["jw_axis_roots"]) == (rhp, 0), c
        assert r["stable"] is (rhp == 0)
        checked += 1


def test_routh_nise_special_cases() -> None:
    zero_first = run("routh_hurwitz", coefficients=[1, 2, 3, 6, 5, 3])  # Nise example 6.2
    assert zero_first["rhp_roots"] == 2 == _rhp([1, 2, 3, 6, 5, 3])[0]
    zero_row = run("routh_hurwitz", coefficients=[1, 7, 6, 42, 8, 56])  # Nise example 6.4
    assert (zero_row["rhp_roots"], zero_row["jw_axis_roots"], zero_row["lhp_roots"]) == (0, 4, 1)
    assert zero_row["auxiliary_polynomial"] == [7.0, 42.0, 56.0]
    assert zero_row["marginally_stable"] is True
    # (s^2 + 1)(s - 1)(s + 2): a zero row with roots off the axis below it
    c = np.polymul(np.polymul([1, 0, 1], [1, -1]), [1, 2]).astype(int).tolist()
    r = run("routh_hurwitz", coefficients=c)
    assert (r["rhp_roots"], r["jw_axis_roots"]) == (1, 2)
    at0 = run("routh_hurwitz", coefficients=[1, 3, 2, 0, 0])
    assert (at0["jw_axis_roots"], at0["lhp_roots"]) == (2, 2)
    assert "leading coefficient" in bad("routh_hurwitz", coefficients=[0, 1, 2])


# ------------------------------------------------------------------ root_locus


def test_root_locus_textbook_example() -> None:
    r = run("root_locus", num=[1], den=[1, 3, 2, 0], K=[6])
    assert r["centroid"] == pytest.approx(-1.0)
    assert r["asymptote_angles_deg"] == [60.0, 180.0, 300.0]
    ((w, k),) = r["jw_crossings"]
    assert (w, k) == (pytest.approx(math.sqrt(2)), pytest.approx(6.0))
    assert r["stable_gain_intervals"] == [[0.0, pytest.approx(6.0)]]
    (bp,) = r["breakaway_points"]
    assert bp[0] == pytest.approx(-1 + 1 / math.sqrt(3), rel=1e-12)
    poles = np.array([complex(*z) for z in r["closed_loop_poles"][0]])
    assert np.allclose(np.sort_complex(poles), np.sort_complex(np.roots([1, 3, 2, 6])), atol=1e-12)


def test_root_locus_stable_intervals_against_brute_force() -> None:
    num, den = [1, 1], [1, 2, 3, -1, 2]  # a zero and four poles, unstable for every K except a band
    r = run("root_locus", num=num, den=den)
    ks = np.linspace(1e-3, 60, 6001)
    stable = [bool(np.all(np.roots(np.polyadd(den, k * np.array(num))).real < 0)) for k in ks]
    for k, st in zip(ks, stable, strict=True):
        inside = any(lo < k and (hi is None or k < hi) for lo, hi in r["stable_gain_intervals"])
        near = any(abs(k - c[1]) < 0.02 for c in r["jw_crossings"])
        assert inside == st or near, k


# ------------------------------------------------------------------ state_space


def test_state_space_from_tf_matches_scipy_and_places_poles() -> None:
    num, den = [2, 3], [1, 6, 11, 6]
    r = run(
        "state_space",
        num=num,
        den=den,
        poles=[[-2, 2], [-2, -2], -5],
        observer_poles=[-10, -11, -12],
    )
    a, b, c, d = signal.tf2ss(num, den)
    assert np.allclose(r["A"], a) and np.allclose(r["B"], b) and np.allclose(r["C"], c)
    assert r["D"] == pytest.approx(float(d[0, 0]))
    assert r["controllable"] and r["observable"]
    assert r["num"] == pytest.approx([0, 0, 2, 3], abs=1e-12) and r["den"] == pytest.approx(den)
    ref = signal.place_poles(a, b, [-2 + 2j, -2 - 2j, -5]).gain_matrix
    assert np.allclose(r["K"], ref, rtol=1e-9)
    lref = signal.place_poles(a.T, c.T, [-10, -11, -12]).gain_matrix.T
    assert np.allclose(r["L"], lref, rtol=1e-9)


def test_state_space_from_matrices_and_uncontrollable() -> None:
    a = [[0, 1, 0], [0, 0, 1], [-1, -3, -3]]
    b, c = [[0], [0], [1]], [[1, 2, 0]]
    r = run("state_space", A=a, B=b, C=c, D=0.5)
    nref, dref = signal.ss2tf(np.array(a), np.array(b), np.array(c), np.array([[0.5]]))
    assert r["num"] == pytest.approx(nref[0].tolist(), abs=1e-12)
    assert r["den"] == pytest.approx(dref.tolist(), abs=1e-12)
    # second state does not reach the input
    unc = run("state_space", A=[[-1, 0], [0, -2]], B=[[1], [0]], C=[[1, 1]])
    assert unc["controllability_rank"] == 1 and unc["controllable"] is False
    resp = call(
        "eng_calc",
        operation="state_space",
        params={"A": [[-1, 0], [0, -2]], "B": [[1], [0]], "C": [[1, 1]], "poles": [-3, -4]},
    )
    assert not resp["ok"] and "not controllable" in resp["error"]["message"]
    assert "conjugate" in bad("state_space", num=[1], den=[1, 3, 2], poles=[[-1, 1], -2])


# ------------------------------------------------------------------ discretize


@pytest.mark.parametrize(
    ("method", "scipy_method"),
    [
        ("zoh", "zoh"),
        ("tustin", "bilinear"),
        ("forward_euler", "euler"),
        ("backward_euler", "backward_diff"),
    ],
)
def test_discretize_matches_scipy_cont2discrete(method: str, scipy_method: str) -> None:
    num, den, ts = [1, 2], [1, 3, 5], 0.05
    r = run("discretize", num=num, den=den, Ts=ts, method=method)
    nz, dz, _ = signal.cont2discrete((num, den), ts, method=scipy_method)
    nz = np.atleast_1d(np.squeeze(nz))
    assert r["den_z"] == pytest.approx(dz.tolist(), rel=1e-10, abs=1e-12)
    assert r["num_z"] == pytest.approx(nz.tolist(), rel=1e-9, abs=1e-12)
    assert r["dc_gain_s"] == pytest.approx(0.4)
    if method != "forward_euler":
        assert r["dc_gain_z"] == pytest.approx(0.4, rel=1e-10)


def test_tustin_prewarp_is_exact_at_the_chosen_frequency() -> None:
    num, den, ts, w0 = [4], [1, 0.8, 4], 0.2, 2.0
    r = run("discretize", num=num, den=den, Ts=ts, method="tustin_prewarp", w_prewarp=w0)
    z = np.exp(1j * w0 * ts)
    gz = np.polyval(r["num_z"], z) / np.polyval(r["den_z"], z)
    gs = np.polyval(num, 1j * w0) / np.polyval(den, 1j * w0)
    assert abs(gz - gs) < 1e-12 * abs(gs)
    assert "Nyquist" in bad(
        "discretize", num=num, den=den, Ts=2.0, method="tustin_prewarp", w_prewarp=2.0
    )
    assert "w_prewarp" in bad("discretize", num=num, den=den, Ts=0.1, method="zoh", w_prewarp=1)


# ------------------------------------------------------------------ filter_design


@pytest.mark.parametrize("family", ["butterworth", "chebyshev1"])
@pytest.mark.parametrize("band", ["lowpass", "highpass"])
def test_filter_analog_and_digital_match_scipy(family: str, band: str) -> None:
    n, fc, fs = 5, 300.0, 4000.0
    extra = {"rp_dB": 0.5} if family == "chebyshev1" else {}
    make = (
        signal.butter
        if family == "butterworth"
        else lambda *a, **k: signal.cheby1(a[0], 0.5, *a[1:], **k)
    )
    ra = run("filter_design", family=family, band=band, order=n, f_cut=fc, **extra)
    ba, aa = make(n, 2 * math.pi * fc, btype=band, analog=True)
    assert ra["den"] == pytest.approx(aa.tolist(), rel=1e-10)
    assert ra["num"] == pytest.approx(ba.tolist(), rel=1e-10, abs=1e-9 * max(abs(ba)))
    rd = run("filter_design", family=family, band=band, order=n, f_cut=fc, fs=fs, **extra)
    bd, ad = make(n, fc, btype=band, fs=fs)
    assert rd["den"] == pytest.approx(ad.tolist(), rel=1e-9, abs=1e-12)
    assert rd["num"] == pytest.approx(bd.tolist(), rel=1e-9, abs=1e-14)


def test_filter_order_from_specification_matches_scipy() -> None:
    for fp, fsb, rp, rs in [(1000, 2000, 1, 40), (500, 700, 0.5, 60), (100, 1000, 3, 20)]:
        b = run("filter_design", f_pass=fp, f_stop=fsb, rp_dB=rp, rs_dB=rs)
        assert (
            b["order"]
            == signal.buttord(2 * math.pi * fp, 2 * math.pi * fsb, rp, rs, analog=True)[0]
        )
        assert b["gain_dB_at"]["f_pass"] == pytest.approx(-rp, rel=1e-9)
        assert b["gain_dB_at"]["f_stop"] <= -rs
        c = run(
            "filter_design", family="chebyshev1", f_pass=fp, f_stop=fsb, rp_dB=rp, rs_dB=rs, fs=8000
        )
        assert c["order"] == signal.cheb1ord(fp, fsb, rp, rs, fs=8000)[0]
        assert c["gain_dB_at"]["f_stop"] <= -rs
    hp = run("filter_design", band="highpass", f_pass=2000, f_stop=1000, rp_dB=1, rs_dB=40)
    assert (
        hp["order"] == signal.buttord(2 * math.pi * 2000, 2 * math.pi * 1000, 1, 40, analog=True)[0]
    )
    assert "beyond" in bad("filter_design", f_pass=2000, f_stop=1000, rp_dB=1, rs_dB=40)


# ------------------------------------------------------------------ sampling and plc_timing


def test_sampling_alias_and_quantization() -> None:
    fs = 1000.0
    fl = [0.0, 120.0, 499.0, 500.0, 880.0, 1300.0, 2490.0]
    r = run("sampling", fs=fs, f=fl, bits=16, full_scale=5.0, bandwidth=20.0)
    t = np.arange(4000) / fs
    for f, fa in zip(fl, r["alias_frequency"], strict=True):
        # the samples of cos(2 pi f t) and cos(2 pi fa t) are the same sequence
        assert np.allclose(np.cos(2 * math.pi * f * t), np.cos(2 * math.pi * fa * t), atol=1e-8)
        assert 0 <= fa <= fs / 2
    assert r["sqnr_dB"] == pytest.approx(10 * math.log10(1.5 * 4**16), rel=1e-14)
    assert r["sqnr_dB"] == pytest.approx(6.02 * 16 + 1.76, abs=0.02)  # the rounded textbook rule
    assert r["lsb"] == 5.0 / 65536
    assert r["oversampling_ratio"] == 25.0
    assert r["sqnr_in_band_dB"] == pytest.approx(r["sqnr_dB"] + 10 * math.log10(25))


def test_plc_response_and_scaling() -> None:
    r = run("plc_timing", mode="response", scan_time=0.01, input_filter=0.003, output_delay=0.001)
    assert r["response_max"] == pytest.approx(0.024) and r["response_min"] == pytest.approx(0.014)
    assert r["max_input_frequency"] == pytest.approx(1 / 0.026)
    s = run(
        "plc_timing",
        mode="analog_scaling",
        raw=20736,
        raw_min=0,
        raw_max=27648,
        eng_min=4,
        eng_max=20,
    )
    assert s["value"] == pytest.approx(16.0)
    back = run(
        "plc_timing",
        mode="analog_scaling",
        value=16.0,
        raw_min=0,
        raw_max=27648,
        eng_min=4,
        eng_max=20,
    )
    assert back["raw"] == pytest.approx(20736)
    assert "Kp" in bad("plc_timing", mode="response", scan_time=0.01, Kp=1)


def test_plc_velocity_pid_equals_position_pid_simulation() -> None:
    ts, kp, ti, td = 0.05, 1.7, 0.8, 0.12
    r = run("plc_timing", mode="pid", scan_time=ts, Kp=kp, Ti=ti, Td=td)
    rnd = random.Random(18)
    e = [rnd.uniform(-1, 1) for _ in range(200)]
    # position form with rectangle integral and backward difference
    pos, acc = [], 0.0
    for k in range(len(e)):
        acc += e[k]
        prev = e[k - 1] if k else 0.0
        pos.append(kp * (e[k] + ts / ti * acc + td / ts * (e[k] - prev)))
    u, vel = 0.0, []
    for k in range(len(e)):
        e1 = e[k - 1] if k >= 1 else 0.0
        e2 = e[k - 2] if k >= 2 else 0.0
        u += r["q0"] * e[k] + r["q1"] * e1 + r["q2"] * e2
        vel.append(u)
    assert np.allclose(pos, vel, atol=1e-12)


def test_more_closed_forms_that_pin_details() -> None:
    # type-0 error constant: Kp = 2 / 2 = 1, ess_step = 1 / (1 + Kp) = 0.5 (Nise table 7.2)
    r = run("tf_analysis", num=[2], den=[1, 3, 2])
    assert r["Kp"] == 1.0 and r["ess_step"] == 0.5
    # the parabola through the samples gives the overshoot to 1e-9 for a second-order system
    zeta, wn = 0.3, 7.0
    so = run("tf_analysis", num=[wn * wn], den=[1, 2 * zeta * wn, wn * wn])
    exact = 100 * math.exp(-math.pi * zeta / math.sqrt(1 - zeta * zeta))
    assert so["overshoot_pct"] == pytest.approx(exact, rel=1e-9)
    # negative gain: the phase starts at -180 deg
    neg = run("frequency_response", num=[-1], den=[1, 1], w=[1e-6, 1.0])
    assert neg["phase_deg"] == pytest.approx([-180.0, -225.0], abs=1e-4)
    # centroid with a zero: poles 0, -2, -4, zero -1 -> (-6 + 1) / 2
    rl = run("root_locus", num=[1, 1], den=[1, 6, 8, 0])
    assert rl["centroid"] == pytest.approx(-2.5) and rl["asymptote_angles_deg"] == [90.0, 270.0]
    # equal degrees: (1 - K) s + (2 - K), the pole goes through infinity at K = 1
    eq = run("root_locus", num=[-1, -1], den=[1, 2])
    assert eq["stable_gain_intervals"] == [[0.0, pytest.approx(1.0)], [pytest.approx(2.0), None]]
    # observer poles are where they were asked
    ss = run("state_space", num=[1], den=[1, 3, 2], observer_poles=[-10, -11])
    assert ss["observer_eigenvalues"] == [pytest.approx([-11, 0]), pytest.approx([-10, 0])]
    # high-pass from a specification: the pass band edge is met exactly
    hp = run("filter_design", band="highpass", f_pass=2000, f_stop=500, rp_dB=1, rs_dB=40)
    assert hp["gain_dB_at"]["f_pass"] == pytest.approx(-1.0, rel=1e-9)
    assert hp["gain_dB_at"]["f_stop"] <= -40
