"""eng_calc: information theory, codes and radio links, level 23 (D132).

Sources: C. E. Shannon, A Mathematical Theory of Communication (1948): entropy, mutual information,
capacity of the binary symmetric channel and of the band-limited Gaussian channel C = B log2(1 + S/N);
T. M. Cover, J. A. Thomas, Elements of Information Theory, 2nd ed. (2006): KL divergence, Huffman
codes (D. A. Huffman, 1952); R. W. Hamming (1950): single-error-correcting codes, the extended code
(SECDED); R. N. Williams, A Painless Guide to CRC Error Detection Algorithms (1993), the parameter
model width, poly, init, refin, refout, xorout and the check value over "123456789" (catalogue of
G. Cook, reveng); ISO/IEC 7812-1 (Luhn), ISO 2108 (ISBN-13), RFC 1071 (Internet checksum),
RFC 1950 (Adler-32), J. G. Fletcher (1982); H. T. Friis (1946) transmission formula and the free
space path loss 20 log10(4 pi d f / c), thermal noise k T B; J. G. Proakis, Digital Communications,
5th ed. (2008): bit error rates of BPSK, QPSK, M-PSK, M-QAM and FSK in AWGN.
"""

from __future__ import annotations

import heapq
import math
import string
from typing import Any

import numpy as np
from scipy.optimize import brentq
from scipy.special import erfc, erfcinv

from ..envelope import Ctx
from ..errors import ToolError
from .common import yes_no
from .eng_base import choice, fmt_sig, integer, need, only, op, qty, temperature

C0 = 299_792_458.0  # m/s, speed of light (exact, SI 2019)
KB = 1.380_649e-23  # J/K, Boltzmann constant (exact, SI 2019)
_MAX_BYTES = 1 << 20
_MAX_SYMBOLS = 4096


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _probs(p: dict[str, Any], key: str) -> np.ndarray:
    v = p.get(key)
    if not isinstance(v, list) or not v or len(v) > _MAX_SYMBOLS:
        raise _bad(
            f"params.{key}: list of probabilities or counts (at most {_MAX_SYMBOLS}).",
            f'{{"{key}": [0.5, 0.25, 0.25]}}',
        )
    if not all(
        isinstance(x, int | float) and not isinstance(x, bool) and math.isfinite(x) and x >= 0
        for x in v
    ):
        raise _bad(f"params.{key}: every value must be a number >= 0.")
    a = np.array(v, dtype=float)
    if a.sum() <= 0:
        raise _bad(f"params.{key}: the values cannot all be 0.")
    return a / a.sum()


def _h(pr: np.ndarray) -> float:
    q = pr[pr > 0]
    return float(-np.sum(q * np.log2(q)))


def _bytes(p: dict[str, Any]) -> bytes:
    if (p.get("text") is None) == (p.get("hex") is None):
        raise _bad(
            "Give exactly one of params.text (UTF-8) or params.hex.", '{"text": "123456789"}'
        )
    if p.get("text") is not None:
        t = p["text"]
        if not isinstance(t, str):
            raise _bad("params.text must be a string.")
        b = t.encode("utf-8")
    else:
        h = p["hex"]
        if not isinstance(h, str):
            raise _bad("params.hex must be a string of hex digits.")
        h = "".join(h.split()).removeprefix("0x").removeprefix("0X")
        if len(h) % 2 or any(c not in string.hexdigits for c in h):
            raise _bad(
                "params.hex: an even number of hex digits (spaces allowed).", '{"hex": "31 32 33"}'
            )
        b = bytes.fromhex(h)
    if len(b) > _MAX_BYTES:
        raise _bad(f"The data may have at most {_MAX_BYTES} bytes.")
    return b


def _bits(p: dict[str, Any], key: str) -> list[int]:
    v = p.get(key)
    if isinstance(v, str):
        v = [c for c in v if c not in " _"]
        if not all(c in "01" for c in v):
            raise _bad(f"params.{key}: a string of 0 and 1.", f'{{"{key}": "1011"}}')
        return [int(c) for c in v]
    if isinstance(v, list) and all(x in (0, 1) and not isinstance(x, bool) for x in v):
        return [int(x) for x in v]
    raise _bad(f'params.{key}: bits as a string "1011" or a list [1, 0, 1, 1].')


# ------------------------------------------------------------------ entropy


@op("entropy", ("probabilities", "q", "joint", "text"))
def _entropy(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if p.get("joint") is not None:
        j = p["joint"]
        if (
            not isinstance(j, list)
            or not j
            or not all(isinstance(r, list) and len(r) == len(j[0]) for r in j)
        ):
            raise _bad(
                "params.joint: a rectangular matrix of joint probabilities or counts P(x, y)."
            )
        flat = _probs({"j": [x for r in j for x in r]}, "j")
        pxy = flat.reshape(len(j), len(j[0]))
        px, py = pxy.sum(1), pxy.sum(0)
        hxy, hx, hy = _h(pxy.ravel()), _h(px), _h(py)
        out |= {"h_x": hx, "h_y": hy, "h_xy": hxy, "h_x_given_y": hxy - hy, "h_y_given_x": hxy - hx,
                "mutual_information": hx + hy - hxy}  # fmt: skip
        ctx.formula = "H = -sum p log2 p; I(X;Y) = H(X) + H(Y) - H(X,Y); H(X|Y) = H(X,Y) - H(Y)"
    else:
        if p.get("text") is not None:
            t = p["text"]
            if not isinstance(t, str) or not t or len(t) > _MAX_BYTES:
                raise _bad("params.text: a non-empty string.")
            syms = sorted(set(t))
            pr = np.array([t.count(s) for s in syms], dtype=float) / len(t)
            out["symbols"] = syms
        else:
            pr = _probs(p, "probabilities")
        h = _h(pr)
        n = pr.size
        hmax = math.log2(n) if n > 1 else 0.0
        out |= {"entropy_bits": h, "entropy_nats": h * math.log(2), "max_entropy": hmax,
                "efficiency": h / hmax if hmax else 1.0, "redundancy": 1 - h / hmax if hmax else 0.0}  # fmt: skip
        if p.get("q") is not None:
            q = _probs(p, "q")
            if q.size != pr.size:
                raise _bad("params.q must have as many values as the probabilities.")
            if np.any((pr > 0) & (q == 0)):
                out["kl_divergence"] = None
                ctx.warn("q is 0 where p is not: the KL divergence is infinite.")
            else:
                m = pr > 0
                out["kl_divergence"] = float(np.sum(pr[m] * np.log2(pr[m] / q[m])))
            m = pr > 0
            out["cross_entropy"] = (
                None if out["kl_divergence"] is None else float(-np.sum(pr[m] * np.log2(q[m])))
            )
        ctx.formula = "H = -sum p log2 p (bits); efficiency H / log2 n; KL D(p||q) = sum p log2 (p / q); cross entropy H + D"
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 8)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


# ------------------------------------------------------------------ huffman


@op("huffman", ("probabilities", "symbols", "text"))
def _huffman(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    if p.get("text") is not None:
        t = p["text"]
        if not isinstance(t, str) or not t or len(t) > _MAX_BYTES:
            raise _bad("params.text: a non-empty string.")
        syms = sorted(set(t))
        w = np.array([t.count(s) for s in syms], dtype=float)
        pr = w / w.sum()
    else:
        pr = _probs(p, "probabilities")
        syms = p.get("symbols") or [str(i) for i in range(pr.size)]
        if (
            not isinstance(syms, list)
            or len(syms) != pr.size
            or len(set(map(str, syms))) != pr.size
        ):
            raise _bad("params.symbols: one distinct name for each probability.")
        syms = [str(s) for s in syms]
    n = pr.size
    if n == 1:
        codes = {syms[0]: "0"}
    else:
        # ties broken by insertion order: deterministic codes
        heap: list[tuple[float, int, list[int]]] = [(float(pr[i]), i, [i]) for i in range(n)]
        heapq.heapify(heap)
        bits = [""] * n
        tick = n
        while len(heap) > 1:
            a, _, la = heapq.heappop(heap)
            b, _, lb = heapq.heappop(heap)
            for i in la:
                bits[i] = "0" + bits[i]
            for i in lb:
                bits[i] = "1" + bits[i]
            heapq.heappush(heap, (a + b, tick, la + lb))
            tick += 1
        codes = {syms[i]: bits[i] for i in range(n)}
    lengths = np.array([len(codes[s]) for s in syms])
    avg = float(np.sum(pr * lengths))
    h = _h(pr)
    out: dict[str, Any] = {
        "codes": codes,
        "average_length": avg,
        "entropy": h,
        "efficiency": h / avg,
        "kraft_sum": float(np.sum(2.0**-lengths)),
        "fixed_length": math.ceil(math.log2(n)) if n > 1 else 1,
    }
    if p.get("text") is not None:
        out["encoded_bits"] = int(np.sum(w * lengths))  # pyright: ignore[reportPossiblyUnboundVariable]
        out["original_bits_8"] = 8 * len(p["text"])
    ctx.formula = (
        "Huffman: merge the two least probable nodes until one is left; "
        "L = sum p_i l_i, H <= L < H + 1; Kraft sum 2^-l = 1"
    )
    ctx.formatted = f"Average {fmt_sig(avg, 6)} bits per symbol, entropy {fmt_sig(h, 6)}."
    return out


# ------------------------------------------------------------------ hamming_code


def _ham_positions(k: int) -> tuple[int, int]:
    r = 2
    while (1 << r) - r - 1 < k:
        r += 1
    return r, k + r


@op("hamming_code", ("data", "received", "extended", "data_bits"))
def _hamming(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    ext = yes_no(p, "extended")
    if (p.get("data") is None) == (p.get("received") is None):
        raise _bad(
            "Give params.data (to encode) or params.received with params.data_bits (to decode)."
        )
    if p.get("data") is not None:
        d = _bits(p, "data")
        k = len(d)
        if not 1 <= k <= 247:
            raise _bad("params.data: 1 to 247 bits.")
        r, n = _ham_positions(k)
        code = [0] * (n + 1)  # 1-based positions; powers of two hold parity
        it = iter(d)
        for pos in range(1, n + 1):
            if pos & (pos - 1):
                code[pos] = next(it)
        for i in range(r):
            pp = 1 << i
            code[pp] = sum(code[q] for q in range(1, n + 1) if q & pp and q != pp) % 2
        word = code[1:]
        if ext:
            word.append(sum(word) % 2)
        out: dict[str, Any] = {"codeword": "".join(map(str, word)), "n": len(word), "k": k, "parity_bits": len(word) - k,
                               "rate": k / len(word), "min_distance": 4 if ext else 3}  # fmt: skip
        ctx.formula = "Hamming: parity bit 2^i covers the positions with bit i set (1-based); extended: one overall parity bit"
        ctx.formatted = f"Codeword {out['codeword']}."
        return out
    w = _bits(p, "received")
    k = integer(p, "data_bits")
    r, n = _ham_positions(k)
    if len(w) != n + (1 if ext else 0):
        raise _bad(f"params.received: {n + (1 if ext else 0)} bits for {k} data bits.")
    code = [0, *w[:n]]
    syn = 0
    for i in range(r):
        pp = 1 << i
        if sum(code[q] for q in range(1, n + 1) if q & pp) % 2:
            syn |= pp
    status = "ok"
    pos = None
    if ext:
        overall = sum(w) % 2
        if syn and overall:
            status, pos = "corrected", syn
        elif syn and not overall:
            status = "double_error"
        elif overall:
            status, pos = "corrected", n + 1  # the overall parity bit itself
    elif syn:
        status, pos = "corrected", syn
    if syn > n:  # shortened code: the syndrome points outside the word
        status, pos = "uncorrectable", None
    fixed = list(w)
    if pos is not None and status == "corrected":
        fixed[pos - 1] ^= 1
    data = [fixed[q - 1] for q in range(1, n + 1) if q & (q - 1)]
    out = {"status": status, "syndrome": syn, "error_position": pos, "corrected": "".join(map(str, fixed)),
           "data": "".join(map(str, data)) if status in ("ok", "corrected") else None}  # fmt: skip
    ctx.formula = (
        "syndrome = XOR of the positions of the 1 bits = position of a single error; "
        "extended: overall parity tells 1 from 2 errors"
    )
    ctx.formatted = f"{status}, syndrome {syn}."
    return out


# ------------------------------------------------------------------ crc

_CRC_PRESETS: dict[str, tuple[int, int, int, bool, bool, int]] = {
    # width, poly, init, refin, refout, xorout (reveng catalogue names)
    "crc-8": (8, 0x07, 0x00, False, False, 0x00),
    "crc-8/maxim": (8, 0x31, 0x00, True, True, 0x00),
    "crc-16/arc": (16, 0x8005, 0x0000, True, True, 0x0000),
    "crc-16/modbus": (16, 0x8005, 0xFFFF, True, True, 0x0000),
    "crc-16/ibm-3740": (16, 0x1021, 0xFFFF, False, False, 0x0000),
    "crc-16/xmodem": (16, 0x1021, 0x0000, False, False, 0x0000),
    "crc-16/kermit": (16, 0x1021, 0x0000, True, True, 0x0000),
    "crc-32": (32, 0x04C11DB7, 0xFFFFFFFF, True, True, 0xFFFFFFFF),
    "crc-32c": (32, 0x1EDC6F41, 0xFFFFFFFF, True, True, 0xFFFFFFFF),
    "crc-32/mpeg-2": (32, 0x04C11DB7, 0xFFFFFFFF, False, False, 0x00000000),
}


def _reflect(v: int, w: int) -> int:
    return int(f"{v:0{w}b}"[::-1], 2)


def _crc(data: bytes, w: int, poly: int, init: int, refin: bool, refout: bool, xorout: int) -> int:
    top, mask = 1 << (w - 1), (1 << w) - 1
    reg = init
    for byte in data:
        b = _reflect(byte, 8) if refin else byte
        for i in range(7, -1, -1):
            bit = (b >> i) & 1
            fb = bool(reg & top) ^ bool(bit)
            reg = (reg << 1) & mask
            if fb:
                reg ^= poly
    if refout:
        reg = _reflect(reg, w)
    return reg ^ xorout


def _int(p: dict[str, Any], key: str, default: int | None = None) -> int:
    v = p.get(key, default)
    if isinstance(v, str):
        try:
            v = int(v, 0)
        except ValueError as e:
            raise _bad(f'params.{key}: an integer or a string such as "0x1021".') from e
    if not isinstance(v, int) or isinstance(v, bool) or v < 0:
        raise _bad(f'params.{key}: an integer >= 0 or a string such as "0x1021".')
    return v


@op("crc", ("preset", "text", "hex", "width", "poly", "init", "refin", "refout", "xorout"))
def _crc_op(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    data = _bytes(p)
    if p.get("preset") is not None:
        name = choice(p, "preset", tuple(_CRC_PRESETS))
        for k in ("width", "poly", "init", "refin", "refout", "xorout"):
            if p.get(k) is not None:
                raise _bad(f"params.{k} cannot be used with a preset.")
        w, poly, init, refin, refout, xorout = _CRC_PRESETS[name]
    else:
        name = "custom"
        w = _int(p, "width")
        if not 1 <= w <= 64:
            raise _bad("params.width: 1 to 64 bits.")
        poly, init, xorout = _int(p, "poly"), _int(p, "init", 0), _int(p, "xorout", 0)
        if max(poly, init, xorout) >> w:
            raise _bad(f"poly, init and xorout must fit in {w} bits.")
        refin, refout = yes_no(p, "refin"), yes_no(p, "refout")
    v = _crc(data, w, poly, init, refin, refout, xorout)
    digits = (w + 3) // 4
    out = {"crc": v, "crc_hex": f"0x{v:0{digits}X}", "width": w, "poly": f"0x{poly:0{digits}X}", "preset": name,
           "check": f"0x{_crc(b'123456789', w, poly, init, refin, refout, xorout):0{digits}X}", "bytes": len(data)}  # fmt: skip
    ctx.formula = (
        "Rocksoft model (Williams 1993): bitwise long division by poly with init, refin, refout, xorout; "
        "check = CRC of '123456789'"
    )
    ctx.formatted = f"{name}: {out['crc_hex']}."
    return out


# ------------------------------------------------------------------ checksum


def _luhn_sum(digits: str) -> int:
    tot = 0
    for i, c in enumerate(reversed(digits)):
        d = int(c)
        if i % 2 == 1:
            d = d * 2 - 9 if d > 4 else d * 2
        tot += d
    return tot


@op("checksum", ("method", "text", "hex", "number"))
def _checksum(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    method = choice(
        p,
        "method",
        ("luhn", "isbn13", "isbn10", "internet", "adler32", "fletcher16", "xor8", "sum8"),
    )
    if method in ("luhn", "isbn13", "isbn10"):
        only(p, method, {"number"}, "method")
        s = p.get("number")
        if not isinstance(s, str):
            raise _bad(
                "params.number: the digits as a string (spaces and dashes are ignored).",
                '{"number": "7992739871"}',
            )
        s = s.replace(" ", "").replace("-", "")
        last_ok = "0123456789X" if method == "isbn10" else "0123456789"
        if not s or not all(c.isdigit() for c in s[:-1]) or s[-1] not in last_ok:
            raise _bad("params.number: digits only (ISBN-10 may end in X).")
        if method == "luhn":
            check = (10 - _luhn_sum(s + "0") % 10) % 10
            out: dict[str, Any] = {"check_digit_to_append": check, "valid": _luhn_sum(s) % 10 == 0}
            ctx.formula = (
                "Luhn: from the right, double every second digit (minus 9 if > 9); "
                "valid when the sum is a multiple of 10"
            )
        elif method == "isbn13":
            if len(s) not in (12, 13):
                raise _bad("ISBN-13: 12 digits (to compute the check) or 13 (to validate).")
            body = s[:12]
            c = (10 - sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(body)) % 10) % 10
            out = {"check_digit": c, "valid": len(s) == 13 and int(s[12]) == c}
            ctx.formula = "ISBN-13: weights 1, 3, 1, 3, ...; check = (10 - sum mod 10) mod 10"
        else:
            if len(s) not in (9, 10):
                raise _bad("ISBN-10: 9 digits (to compute the check) or 10 (to validate).")
            body = s[:9]
            if not body.isdigit():
                raise _bad("ISBN-10: the first 9 characters are digits.")
            c = (11 - sum(int(d) * (10 - i) for i, d in enumerate(body)) % 11) % 11
            cs = "X" if c == 10 else str(c)
            out = {"check_digit": cs, "valid": len(s) == 10 and s[9] == cs}
            ctx.formula = (
                "ISBN-10: weights 10 down to 2; check = (11 - sum mod 11) mod 11, 10 written X"
            )
    else:
        only(p, method, {"text", "hex"}, "method")
        b = _bytes(p)
        if method == "internet":
            data = b + b"\0" if len(b) % 2 else b
            s16 = sum((data[i] << 8) | data[i + 1] for i in range(0, len(data), 2))
            while s16 >> 16:
                s16 = (s16 & 0xFFFF) + (s16 >> 16)
            v, w = (~s16) & 0xFFFF, 4
            ctx.formula = (
                "RFC 1071: ones' complement of the ones'-complement sum of 16-bit big-endian words"
            )
        elif method == "adler32":
            a, bb = 1, 0
            for x in b:
                a = (a + x) % 65521
                bb = (bb + a) % 65521
            v, w = (bb << 16) | a, 8
            ctx.formula = "RFC 1950: A = 1 + sum bytes, B = sum of the A values, both mod 65521; Adler = B * 65536 + A"
        elif method == "fletcher16":
            s1 = s2 = 0
            for x in b:
                s1 = (s1 + x) % 255
                s2 = (s2 + s1) % 255
            v, w = (s2 << 8) | s1, 4
            ctx.formula = (
                "Fletcher-16: s1 = sum bytes, s2 = sum of s1, both mod 255; value s2 * 256 + s1"
            )
        elif method == "xor8":
            v = 0
            for x in b:
                v ^= x
            w = 2
            ctx.formula = "XOR of all bytes (NMEA 0183 style)"
        else:
            v, w = sum(b) & 0xFF, 2
            ctx.formula = "sum of all bytes mod 256"
        out = {"value": v, "hex": f"0x{v:0{w}X}", "bytes": len(b)}
    ctx.formatted = "; ".join(f"{k} = {v}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ channel_capacity


def _hb(x: float) -> float:
    return 0.0 if x in (0.0, 1.0) else -x * math.log2(x) - (1 - x) * math.log2(1 - x)


_CC_KINDS = {
    "awgn": {"bandwidth", "snr_db", "snr", "bit_rate"},
    "bsc": {"error_probability"},
    "erasure": {"erasure_probability"},
}


@op("channel_capacity", set().union(*_CC_KINDS.values()) | {"kind"})
def _capacity(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    kind = choice(p, "kind", tuple(_CC_KINDS), "awgn")
    only(p, kind, _CC_KINDS[kind], "kind")
    if kind == "bsc":
        e = qty(p, "error_probability", None, positive=False)
        assert e is not None
        if not 0 <= e <= 1:
            raise _bad("params.error_probability: 0 to 1.")
        out: dict[str, Any] = {"capacity_bits_per_use": 1 - _hb(e)}
        ctx.formula = "binary symmetric channel C = 1 - H_b(p)"
    elif kind == "erasure":
        e = qty(p, "erasure_probability", None, positive=False)
        assert e is not None
        if not 0 <= e <= 1:
            raise _bad("params.erasure_probability: 0 to 1.")
        out = {"capacity_bits_per_use": 1 - e}
        ctx.formula = "binary erasure channel C = 1 - e"
    else:
        b = need(p, "bandwidth", "frequency")
        if (p.get("snr_db") is None) == (p.get("snr") is None):
            raise _bad("Give params.snr_db or params.snr (linear), one of them.")
        snr = (
            10 ** (need(p, "snr_db", None, positive=False) / 10)
            if p.get("snr_db") is not None
            else need(p, "snr", None)
        )
        c = b * math.log2(1 + snr)
        out = {"capacity": c, "spectral_efficiency": c / b, "snr": snr, "snr_db": 10 * math.log10(snr),
               "shannon_limit_ebn0_db": 10 * math.log10(math.log(2))}  # fmt: skip
        if p.get("bit_rate") is not None:
            rb = need(p, "bit_rate", "frequency")
            eta = rb / b
            out |= {"ebn0_needed_db": 10 * math.log10((2**eta - 1) / eta), "ebn0_db": 10 * math.log10(snr / eta),
                    "below_capacity": rb <= c}  # fmt: skip
        ctx.formula = (
            "Shannon-Hartley C = B log2(1 + S/N); Eb/N0 = (S/N) B / R; "
            "minimum Eb/N0 at rate R: (2^(R/B) - 1) / (R/B); limit ln 2 = -1.59 dB"
        )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out


# ------------------------------------------------------------------ link_budget


@op("link_budget", ("frequency", "distance", "tx_power_dbm", "tx_gain_dbi", "rx_gain_dbi", "losses_db",
                    "bandwidth", "noise_figure_db", "temperature", "sensitivity_dbm", "required_snr_db",
                    "walls", "floors", "indoor_n"))  # fmt: skip
def _link(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    f = need(p, "frequency", "frequency")
    lam = C0 / f
    ptx = need(p, "tx_power_dbm", None, positive=False)
    gt = qty(p, "tx_gain_dbi", None, positive=False, default=0.0) or 0.0
    gr = qty(p, "rx_gain_dbi", None, positive=False, default=0.0) or 0.0
    loss = qty(p, "losses_db", None, positive=False, default=0.0) or 0.0
    eirp = ptx + gt
    out: dict[str, Any] = {"wavelength": lam, "eirp_dbm": eirp}
    sens = None
    if p.get("bandwidth") is not None:
        bw = need(p, "bandwidth", "frequency")
        nf = qty(p, "noise_figure_db", None, positive=False, default=0.0) or 0.0
        t = temperature(p, "temperature", need=False) or 290.0  # K
        noise = 10 * math.log10(KB * t * bw * 1000) + nf
        out["noise_floor_dbm"] = noise
        if p.get("required_snr_db") is not None:
            sens = noise + need(p, "required_snr_db", None, positive=False)
            out["sensitivity_dbm"] = sens
    if p.get("sensitivity_dbm") is not None:
        if sens is not None:
            raise _bad("Give sensitivity_dbm or required_snr_db with a bandwidth, not both.")
        sens = need(p, "sensitivity_dbm", None, positive=False)
    indoor = any(p.get(k) is not None for k in ("walls", "floors", "indoor_n"))
    slope = (
        need(p, "indoor_n", None)
        if p.get("indoor_n") is not None
        else 20.0
        if p.get("walls") is not None
        else 28.0
    )
    if indoor and not 15 <= slope <= 50:
        raise _bad(
            "params.indoor_n, dB for ten times the distance: 20 with the walls counted, 28 to 30 in a house "
            "without counting them."
        )
    if indoor:
        for row in p.get("walls") or []:
            if not isinstance(row, list) or len(row) != 2:
                raise _bad(
                    "params.walls: rows [number, dB each]: plasterboard 3, brick 8, concrete 15 at 2.4 GHz."
                )
            loss += need({"walls": row[0]}, "walls", None, positive=False) * need(
                {"walls": row[1]}, "walls", None, positive=False
            )
        loss += (qty(p, "floors", None, positive=False, default=0.0) or 0.0) * 15.0
        out["obstacles_db"] = loss - (qty(p, "losses_db", None, positive=False, default=0.0) or 0.0)
    if p.get("distance") is not None:
        d = need(p, "distance", "length")
        fspl = 20 * math.log10(4 * math.pi * d / lam)
        if indoor:  # ITU-R P.1238: free space at 1 m, then its own slope
            fspl = 20 * math.log10(4 * math.pi / lam) + slope * math.log10(max(d, 1.0))
        prx = eirp + gr - fspl - loss
        out |= {"fspl_db": fspl, "rx_power_dbm": prx, "fresnel_radius": math.sqrt(lam * d) / 2}
        if "noise_floor_dbm" in out:
            out["snr_db"] = prx - out["noise_floor_dbm"]
        if sens is not None:
            out["margin_db"] = prx - sens
    if sens is not None:
        allowed = eirp + gr - loss - sens
        out["max_range"] = lam / (4 * math.pi) * 10 ** (allowed / 20)
        if indoor:
            out["max_range"] = 10 ** ((allowed - 20 * math.log10(4 * math.pi / lam)) / slope)
    ctx.formula = (
        "Friis: P_rx = P_tx + G_t + G_r - FSPL - losses (dB); FSPL = 20 log10(4 pi d / lambda); noise floor "
        "10 log10(k T B / 1 mW) + NF; first Fresnel zone at midpath sqrt(lambda d) / 2; free space, no fading; "
        "indoors 20 log10(4 pi/lambda) + n log10(d) + walls (ITU-R P.1238)"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out


# ------------------------------------------------------------------ modulation_ber


def _root(fn: Any, a: float, b: float) -> float:
    return float(brentq(fn, a, b, xtol=1e-13))  # pyright: ignore[reportArgumentType]


def _q(x: float) -> float:
    return 0.5 * float(erfc(x / math.sqrt(2)))


def _ber(mod: str, m: int, g: float) -> float:
    """Bit error rate at Eb/N0 = g (linear); Gray coding, AWGN."""
    if mod in ("bpsk", "qpsk"):
        return _q(math.sqrt(2 * g))
    if mod == "psk":
        k = math.log2(m)
        return 2 / k * _q(math.sqrt(2 * k * g) * math.sin(math.pi / m))
    if mod == "qam":
        k = math.log2(m)
        return 4 / k * (1 - 1 / math.sqrt(m)) * _q(math.sqrt(3 * k * g / (m - 1)))
    if mod == "fsk_coherent":
        return _q(math.sqrt(g))
    return 0.5 * math.exp(-g / 2)  # fsk_noncoherent


@op("modulation_ber", ("modulation", "order", "ebn0_db", "target_ber"))
def _modber(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    mod = choice(p, "modulation", ("bpsk", "qpsk", "psk", "qam", "fsk_coherent", "fsk_noncoherent"))
    m = (
        integer(p, "order")
        if p.get("order") is not None
        else {"bpsk": 2, "qpsk": 4, "psk": 8, "qam": 16}.get(mod, 2)
    )
    if mod in ("psk", "qam") and (m < 4 or m & (m - 1)):
        raise _bad("params.order: a power of two >= 4 (QAM: 4, 16, 64, 256 ...).")
    if mod == "qam" and math.log2(m) % 2:
        raise _bad("params.order: square QAM only (4, 16, 64, 256, 1024).")
    out: dict[str, Any] = {"modulation": mod, "order": m, "bits_per_symbol": math.log2(m)}
    if p.get("ebn0_db") is not None:
        g = 10 ** (need(p, "ebn0_db", None, positive=False) / 10)
        out["ber"] = _ber(mod, m, g)
    if p.get("target_ber") is not None:
        tb = need(p, "target_ber", None)
        if not tb < 0.5:
            raise _bad("params.target_ber must be below 0.5.")
        if mod in ("bpsk", "qpsk"):
            g = float(erfcinv(2 * tb)) ** 2
        elif mod == "fsk_noncoherent":
            g = -2 * math.log(2 * tb)
        else:

            def gap(x: float) -> float:
                return math.log(max(_ber(mod, m, 10 ** (x / 10)), 1e-300)) - math.log(tb)

            g = 10 ** (_root(gap, -10.0, 60.0) / 10)
        out["ebn0_needed_db"] = 10 * math.log10(g)
    if len(out) == 3:
        raise _bad("Give params.ebn0_db (BER) or params.target_ber (Eb/N0 needed).")
    ctx.formula = (
        "AWGN, Gray coding: BPSK and QPSK Q(sqrt(2 Eb/N0)); M-PSK (2/k) Q(sqrt(2 k Eb/N0) sin(pi/M)); square M-QAM "
        "(4/k)(1 - 1/sqrt M) Q(sqrt(3 k Eb/N0 / (M - 1))); coherent FSK Q(sqrt(Eb/N0)); non-coherent FSK exp(-Eb/2N0) / 2"
    )
    ctx.formatted = (
        "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items() if isinstance(v, float)) + "."
    )
    return out
