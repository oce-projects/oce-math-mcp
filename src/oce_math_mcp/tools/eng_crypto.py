"""eng_calc: cryptography for study, level 24 (D133). NOT FOR REAL KEYS OR REAL SECRETS.

Textbook algorithms, to learn and to check exercises: no padding, no constant-time arithmetic, no
secure randomness (the user gives every secret). Every key operation says so in its warnings.
Sources: R. L. Rivest, A. Shamir, L. Adleman (1978) and RFC 8017 section 3 (key, CRT form);
W. Diffie, M. Hellman (1976); T. ElGamal (1985) encryption and signature; D. Hankerson, A. Menezes,
S. Vanstone, Guide to Elliptic Curve Cryptography (2004): affine group law on y^2 = x^3 + a x + b
over F_p, double-and-add; A. J. Menezes, P. van Oorschot, S. Vanstone, Handbook of Applied
Cryptography (1996), ch. 7: Caesar, affine, Vigenere, rail fence, index of coincidence, Kasiski and
Friedman; English letter frequencies of R. E. Lewand, Cryptological Mathematics (2000); FIPS 180-4,
FIPS 202 and RFC 7693 through Python hashlib; RFC 2104 HMAC; the birthday bound.
"""

from __future__ import annotations

import hashlib
import hmac
import math
import string
from typing import Any

from sympy import isprime

from ..envelope import Ctx
from ..errors import ToolError
from .eng_base import choice, fmt_sig, integer, need, only, op

_MAX_BITS = 4096
_MAX_TEXT = 1 << 20
_STUDY = "Study only: textbook algorithm, not for real keys or real secrets."


def _bad(msg: str, example: str | None = None) -> ToolError:
    return ToolError("INVALID_ARGUMENT", msg, example)


def _big(p: dict[str, Any], key: str, *, default: int | None = None, lo: int | None = 0) -> int:
    """Integer from a JSON integer or a decimal / 0x string (JSON numbers lose digits past 2^53)."""
    v = p.get(key, default)
    if v is None:
        raise _bad(
            f"Missing params.{key}: an integer, or a string of digits for big numbers.",
            f'{{"{key}": "65537"}}',
        )
    if isinstance(v, str):
        t = v.strip().replace("_", "")
        try:
            v = int(t, 16) if t.lower().startswith("0x") else int(t, 10)
        except ValueError as e:
            raise _bad(f"params.{key}: decimal digits or 0x followed by hex digits.") from e
    if not isinstance(v, int) or isinstance(v, bool):
        raise _bad(f"params.{key}: an integer (not a float).")
    if lo is not None and v < lo:
        raise _bad(f"params.{key} must be >= {lo}.")
    if abs(v).bit_length() > _MAX_BITS:
        raise _bad(f"params.{key}: at most {_MAX_BITS} bits.")
    return v


def _s(v: int) -> str:
    return str(v)


def _prime(p: dict[str, Any], key: str) -> int:
    v = _big(p, key, lo=2)
    if not isprime(v):
        raise _bad(f"params.{key} = {v} is not prime.")
    return v


def _text(p: dict[str, Any], key: str = "text") -> str:
    t = p.get(key)
    if not isinstance(t, str) or not t or len(t) > _MAX_TEXT:
        raise _bad(f"params.{key}: a non-empty string.")
    return t


# ------------------------------------------------------------------ rsa_textbook


@op("rsa_textbook", ("p", "q", "e", "message", "ciphertext", "signature"))
def _rsa(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pp, qq = _prime(p, "p"), _prime(p, "q")
    if pp == qq:
        raise _bad("p and q must be different primes.")
    e = _big(p, "e", default=65537, lo=3)
    n, phi = pp * qq, (pp - 1) * (qq - 1)
    lam = phi // math.gcd(pp - 1, qq - 1)
    if math.gcd(e, lam) != 1:
        raise _bad(f"e = {e} is not coprime to lambda(n) = {lam}: choose another e.")
    d = pow(e, -1, lam)
    out: dict[str, Any] = {
        "n": _s(n), "n_bits": n.bit_length(), "phi": _s(phi), "lambda": _s(lam), "e": _s(e), "d": _s(d),
        "d_phi": _s(pow(e, -1, phi)), "dp": _s(d % (pp - 1)), "dq": _s(d % (qq - 1)), "qinv": _s(pow(qq, -1, pp)),
    }  # fmt: skip
    for key in ("message", "ciphertext", "signature"):
        if p.get(key) is not None and _big(p, key) >= n:
            raise _bad(f"params.{key} must be < n = {n}.")
    if p.get("message") is not None:
        m = _big(p, "message")
        c = pow(m, e, n)
        out |= {"ciphertext": _s(c), "signature": _s(pow(m, d, n))}
    if p.get("ciphertext") is not None:
        c = _big(p, "ciphertext")
        m1, m2 = pow(c, d % (pp - 1), pp), pow(c, d % (qq - 1), qq)
        out["decrypted"] = _s(
            m2 + qq * ((pow(qq, -1, pp) * (m1 - m2)) % pp)
        )  # Garner, RFC 8017 5.1.2
    if p.get("signature") is not None:
        out["verified_message"] = _s(pow(_big(p, "signature"), e, n))
    ctx.warn(_STUDY + " Textbook RSA has no padding (use RSA-OAEP / RSA-PSS in practice).")
    ctx.formula = (
        "n = p q, phi = (p-1)(q-1), lambda = lcm(p-1, q-1), d = e^-1 mod lambda; c = m^e mod n; "
        "m = c^d mod n with CRT (dp, dq, qinv, Garner); signature s = m^d, check s^e = m"
    )
    ctx.formatted = f"n = {n} ({n.bit_length()} bits), d = {d} modulo lcm(p-1, q-1), {out['d_phi']} modulo (p-1)(q-1): both work."
    return out


# ------------------------------------------------------------------ diffie_hellman


@op("diffie_hellman", ("p", "g", "a", "b"))
def _dh(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pp = _prime(p, "p")
    g = _big(p, "g", lo=2)
    if g >= pp - 1:
        raise _bad("params.g must be in 2 .. p-2.")
    a, b = _big(p, "a", lo=1), _big(p, "b", lo=1)
    big_a, big_b = pow(g, a, pp), pow(g, b, pp)
    s1, s2 = pow(big_b, a, pp), pow(big_a, b, pp)
    q = (pp - 1) // 2
    safe = isprime(q)
    out: dict[str, Any] = {"A": _s(big_a), "B": _s(big_b), "shared_secret": _s(s1), "agree": s1 == s2,
                           "p_bits": pp.bit_length(), "safe_prime": safe}  # fmt: skip
    if safe:
        out["g_order"] = _s(2 if pow(g, 2, pp) == 1 else (q if pow(g, q, pp) == 1 else 2 * q))
    ctx.warn(_STUDY + (" p below 2048 bits is breakable." if pp.bit_length() < 2048 else ""))
    ctx.formula = (
        "A = g^a mod p, B = g^b mod p, secret = B^a = A^b = g^(ab) mod p; "
        "safe prime p = 2q + 1: order of g is 2, q or 2q"
    )
    ctx.formatted = f"Shared secret {s1}."
    return out


# ------------------------------------------------------------------ elgamal


@op("elgamal", ("p", "g", "x", "k", "message", "c1", "c2", "hash_value", "r", "s"))
def _elgamal(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pp = _prime(p, "p")
    g = _big(p, "g", lo=2)
    x = _big(p, "x", lo=1)
    if not (g < pp and x < pp - 1):
        raise _bad("Need g < p and 1 <= x < p - 1.")
    y = pow(g, x, pp)
    out: dict[str, Any] = {"public_y": _s(y)}
    if p.get("message") is not None:
        m = _big(p, "message", lo=1)
        if m >= pp:
            raise _bad("params.message must be < p.")
        k = _big(p, "k", lo=1)
        out |= {"c1": _s(pow(g, k, pp)), "c2": _s(m * pow(y, k, pp) % pp)}
    if p.get("c1") is not None:
        c1, c2 = _big(p, "c1", lo=1), _big(p, "c2", lo=1)
        out["decrypted"] = _s(c2 * pow(c1, pp - 1 - x, pp) % pp)
    if p.get("hash_value") is not None:
        h = _big(p, "hash_value") % (pp - 1)
        if p.get("r") is not None:
            r, s = _big(p, "r", lo=1), _big(p, "s")
            out["signature_valid"] = r < pp and pow(g, h, pp) == pow(y, r, pp) * pow(r, s, pp) % pp
        else:
            k = _big(p, "k", lo=1)
            if math.gcd(k, pp - 1) != 1:
                raise _bad(f"k = {k} must be coprime to p - 1 = {pp - 1} to sign.")
            r = pow(g, k, pp)
            s = (h - x * r) * pow(k, -1, pp - 1) % (pp - 1)
            out |= {"r": _s(r), "s": _s(s)}
    ctx.warn(_STUDY + " Never reuse k: two signatures with the same k reveal x.")
    ctx.formula = (
        "y = g^x mod p; encrypt c1 = g^k, c2 = m y^k; decrypt m = c2 c1^(p-1-x); sign r = g^k, "
        "s = (H - x r) k^-1 mod (p-1); valid when g^H = y^r r^s mod p"
    )
    ctx.formatted = f"Public key y = {y}."
    return out


# ------------------------------------------------------------------ elliptic_curve


def _ec_add(
    pt1: tuple[int, int] | None, pt2: tuple[int, int] | None, a: int, pm: int
) -> tuple[int, int] | None:
    if pt1 is None:
        return pt2
    if pt2 is None:
        return pt1
    x1, y1 = pt1
    x2, y2 = pt2
    if x1 == x2 and (y1 + y2) % pm == 0:
        return None
    lam = (
        (3 * x1 * x1 + a) * pow(2 * y1, -1, pm) if pt1 == pt2 else (y2 - y1) * pow(x2 - x1, -1, pm)
    )
    lam %= pm
    x3 = (lam * lam - x1 - x2) % pm
    return x3, (lam * (x1 - x3) - y1) % pm


def _ec_mul(k: int, pt: tuple[int, int] | None, a: int, pm: int) -> tuple[int, int] | None:
    acc = None
    for bit in bin(k)[2:]:  # left to right double-and-add
        acc = _ec_add(acc, acc, a, pm)
        if bit == "1":
            acc = _ec_add(acc, pt, a, pm)
    return acc


def _pt(p: dict[str, Any], key: str, a: int, b: int, pm: int) -> tuple[int, int]:
    v = p.get(key)
    if not isinstance(v, list) or len(v) != 2:
        raise _bad(
            f"params.{key}: a point [x, y] (integers or digit strings).", f'{{"{key}": [3, 6]}}'
        )
    x, y = _big({"v": v[0]}, "v"), _big({"v": v[1]}, "v")
    if x >= pm or y >= pm or (y * y - x**3 - a * x - b) % pm:
        raise _bad(f"params.{key} = ({x}, {y}) is not on the curve.")
    return x, y


def _fmt_pt(q: tuple[int, int] | None) -> list[str] | None:
    return None if q is None else [str(q[0]), str(q[1])]


@op("elliptic_curve", ("p", "a", "b", "point", "point2", "scalar", "count_points"))
def _ec(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    pm = _prime(p, "p")
    if pm < 5:
        raise _bad("params.p must be a prime >= 5.")
    a, b = _big(p, "a", lo=None) % pm, _big(p, "b", lo=None) % pm
    disc = (4 * a**3 + 27 * b * b) % pm
    if disc == 0:
        raise _bad("4 a^3 + 27 b^2 = 0 mod p: the curve is singular.")
    t = math.isqrt(4 * pm)  # floor(2 sqrt p)
    out: dict[str, Any] = {
        "discriminant_nonzero": True,
        "hasse_bound": [str(pm + 1 - t), str(pm + 1 + t)],
    }
    if p.get("point") is not None:
        g = _pt(p, "point", a, b, pm)
        if p.get("point2") is not None:
            out["sum"] = _fmt_pt(_ec_add(g, _pt(p, "point2", a, b, pm), a, pm))
        out["double"] = _fmt_pt(_ec_add(g, g, a, pm))
        if p.get("scalar") is not None:
            out["multiple"] = _fmt_pt(_ec_mul(_big(p, "scalar"), g, a, pm))
    if p.get("count_points", False):
        if pm > 200_003:
            raise _bad("count_points: only for p <= 200003 (naive count).")
        # N = p + 1 + sum over x of the Legendre symbol of x^3 + a x + b
        tot = pm + 1
        for x in range(pm):
            r = (x * x * x + a * x + b) % pm
            if r:
                tot += 1 if pow(r, (pm - 1) // 2, pm) == 1 else -1
        out["group_order"] = tot
        if p.get("point") is not None:
            g = _pt(p, "point", a, b, pm)
            n_ord = next(dv for dv in _divisors(tot) if _ec_mul(dv, g, a, pm) is None)
            out["point_order"] = n_ord
    ctx.warn(
        _STUDY
        + " Small curves are for exercises; real ones use standard curves (P-256, Curve25519)."
    )
    ctx.formula = (
        "y^2 = x^3 + a x + b over F_p; P + Q: lambda = (y2 - y1)/(x2 - x1), doubling lambda = (3 x^2 + a)/(2 y); "
        "x3 = lambda^2 - x1 - x2, y3 = lambda (x1 - x3) - y1; k P by double-and-add; #E = p + 1 + sum Legendre(x^3 + a x + b)"
    )
    ctx.formatted = "; ".join(f"{k} = {v}" for k, v in out.items()) + "."
    return out


def _divisors(n: int) -> list[int]:
    small, large = [], []
    for i in range(1, math.isqrt(n) + 1):
        if n % i == 0:
            small.append(i)
            if i != n // i:
                large.append(n // i)
    return small + large[::-1]


# ------------------------------------------------------------------ classical_cipher

_UP = string.ascii_uppercase


def _shift_text(t: str, shifts: list[int]) -> str:
    out, j = [], 0
    for ch in t:
        u = ch.upper()
        if u in _UP and ch.isascii():
            base = 65 if ch.isupper() else 97
            out.append(chr((ord(u) - 65 + shifts[j % len(shifts)]) % 26 + base))
            j += 1
        else:
            out.append(ch)
    return "".join(out)


def _rail(t: str, rails: int, decrypt: bool) -> str:
    n = len(t)
    pattern = (
        [min(i % (2 * rails - 2), 2 * rails - 2 - i % (2 * rails - 2)) for i in range(n)]
        if rails > 1
        else [0] * n
    )
    order = sorted(range(n), key=lambda i: (pattern[i], i))
    if not decrypt:
        return "".join(t[i] for i in order)
    res = [""] * n
    for k, i in enumerate(order):
        res[i] = t[k]
    return "".join(res)


@op("classical_cipher", ("cipher", "text", "decrypt", "shift", "key", "a", "b", "rails"))
def _classical(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    cipher = choice(p, "cipher", ("caesar", "rot13", "atbash", "affine", "vigenere", "rail_fence"))
    allowed = {
        "caesar": {"shift"},
        "rot13": set(),
        "atbash": set(),
        "affine": {"a", "b"},
        "vigenere": {"key"},
        "rail_fence": {"rails"},
    }
    only(p, cipher, allowed[cipher] | {"text", "decrypt"}, "cipher")
    t = _text(p)
    dec = p.get("decrypt", False)
    if not isinstance(dec, bool):
        raise _bad("params.decrypt: true or false.")
    sign = -1 if dec else 1
    if cipher in ("caesar", "rot13"):
        k = 13 if cipher == "rot13" else _big(p, "shift", default=3) % 26
        res = _shift_text(t, [sign * k])
    elif cipher == "vigenere":
        key = p.get("key")
        if not isinstance(key, str) or not key or not all(c.upper() in _UP for c in key):
            raise _bad("params.key: letters A-Z only.", '{"key": "LEMON"}')
        res = _shift_text(t, [sign * (ord(c.upper()) - 65) for c in key])
    elif cipher in ("atbash", "affine"):
        a, b = (25, 25) if cipher == "atbash" else (_big(p, "a"), _big(p, "b", default=0))
        if math.gcd(a, 26) != 1:
            raise _bad(
                f"params.a = {a} must be coprime to 26 (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25)."
            )
        ainv = pow(a, -1, 26)
        out_c = []
        for ch in t:
            u = ch.upper()
            if u in _UP and ch.isascii():
                x = ord(u) - 65
                y = ainv * (x - b) % 26 if dec else (a * x + b) % 26
                out_c.append(chr(y + (65 if ch.isupper() else 97)))
            else:
                out_c.append(ch)
        res = "".join(out_c)
    else:
        rails = integer(p, "rails") if p.get("rails") is not None else 3
        if rails < 2:
            raise _bad("params.rails: at least 2.")
        res = _rail(t, rails, dec)
    ctx.warn(_STUDY + " Classical ciphers are broken by hand or by frequency analysis.")
    ctx.formula = {
        "caesar": "letter + shift mod 26", "rot13": "letter + 13 mod 26 (its own inverse)", "atbash": "25 - letter",
        "affine": "a x + b mod 26, decrypt a^-1 (y - b)", "vigenere": "letter + key letter mod 26, key repeated over the letters",
        "rail_fence": "zigzag over the rails, read rail by rail",
    }[cipher]  # fmt: skip
    ctx.formatted = res[:200]
    return {"result": res, "cipher": cipher, "decrypt": dec}


# ------------------------------------------------------------------ cryptanalysis

# R. E. Lewand, Cryptological Mathematics (2000): relative frequency of the letters in English, %
_EN = [8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153, 0.772, 4.025, 2.406,
       6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056, 2.758, 0.978, 2.360, 0.150, 1.974, 0.074]  # fmt: skip
_KP = sum((f / 100) ** 2 for f in _EN)  # index of coincidence of English, about 0.0655


def _letters(t: str) -> list[int]:
    return [ord(c.upper()) - 65 for c in t if c.isascii() and c.upper() in _UP]


def _ic(xs: list[int]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    cnt = [xs.count(i) for i in range(26)]
    return sum(c * (c - 1) for c in cnt) / (n * (n - 1))


def _best_shift(xs: list[int]) -> tuple[int, float]:
    n = len(xs)
    cnt = [xs.count(i) for i in range(26)]
    best = (0, math.inf)
    for s in range(26):
        chi = sum(
            (cnt[(i + s) % 26] - n * _EN[i] / 100) ** 2 / (n * _EN[i] / 100) for i in range(26)
        )
        if chi < best[1]:
            best = (s, chi)
    return best


@op("cryptanalysis", ("text", "key_length", "max_key_length"))
def _cryptanalysis(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    xs = _letters(_text(p))
    n = len(xs)
    if n < 20:
        raise _bad("params.text: at least 20 letters A-Z for a frequency analysis.")
    cnt = [xs.count(i) for i in range(26)]
    ic = _ic(xs)
    friedman = (_KP - 1 / 26) / (ic - 1 / 26) if ic > 1 / 26 else None
    mk = integer(p, "max_key_length") if p.get("max_key_length") is not None else 12
    mk = max(1, min(mk, n // 2))
    col_ic = {L: sum(_ic(xs[i::L]) for i in range(L)) / L for L in range(1, mk + 1)}
    if p.get("key_length") is not None:
        kl = integer(p, "key_length")
    else:
        top = max(col_ic.values())
        kl = min(
            L for L, v in col_ic.items() if v >= 0.9 * top
        )  # shortest length close to the best
    shifts = [_best_shift(xs[i::kl])[0] for i in range(kl)]
    key = "".join(_UP[s] for s in shifts)
    caesar_shift, chi = _best_shift(xs)
    out: dict[str, Any] = {
        "letters": n,
        "frequencies": {_UP[i]: cnt[i] / n for i in range(26) if cnt[i]},
        "index_of_coincidence": ic,
        "english_ic": _KP,
        "friedman_key_length": friedman,
        "column_ic": {str(k): v for k, v in col_ic.items()},
        "key_length": kl,
        "vigenere_key_guess": key,
        "caesar_shift_guess": caesar_shift,
        "caesar_chi_square": chi,
    }
    ctx.warn(_STUDY)
    ctx.formula = (
        "IC = sum n_i (n_i - 1) / (N (N - 1)); Friedman L ~ (K_en - 1/26) / (IC - 1/26); key length: shortest L whose "
        "mean column IC is within 10 % of the best; each key letter: Caesar shift with the least chi-square against "
        "the English frequencies (Lewand 2000)"
    )
    ctx.formatted = f"IC {fmt_sig(ic, 4)}, key length {kl}, key guess {key}."
    return out


# ------------------------------------------------------------------ hash_digest

_HASHES = (
    "md5",
    "sha1",
    "sha224",
    "sha256",
    "sha384",
    "sha512",
    "sha3_256",
    "sha3_512",
    "blake2b",
    "blake2s",
)


@op("hash_digest", ("algorithm", "text", "hex", "hmac_key", "hmac_key_hex"))
def _hash(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    alg = choice(p, "algorithm", _HASHES, "sha256")
    if (p.get("text") is None) == (p.get("hex") is None):
        raise _bad("Give exactly one of params.text (UTF-8) or params.hex.")
    if p.get("text") is not None:
        data = _text(p).encode("utf-8")
    else:
        h = p["hex"]
        if (
            not isinstance(h, str)
            or any(c not in string.hexdigits for c in "".join(h.split()))
            or len("".join(h.split())) % 2
        ):
            raise _bad("params.hex: an even number of hex digits.")
        data = bytes.fromhex("".join(h.split()))
    if len(data) > _MAX_TEXT:
        raise _bad("At most 1 MiB of data.")
    out: dict[str, Any] = {
        "algorithm": alg,
        "digest": hashlib.new(alg, data).hexdigest(),
        "bits": hashlib.new(alg).digest_size * 8,
    }
    if p.get("hmac_key") is not None or p.get("hmac_key_hex") is not None:
        if p.get("hmac_key") is not None and p.get("hmac_key_hex") is not None:
            raise _bad("Give hmac_key or hmac_key_hex, not both.")
        k = p.get("hmac_key")
        key = k.encode("utf-8") if isinstance(k, str) else None
        if key is None:
            kh = p.get("hmac_key_hex")
            if not isinstance(kh, str):
                raise _bad("params.hmac_key: a string; params.hmac_key_hex: hex digits.")
            key = bytes.fromhex("".join(kh.split()))
        out["hmac"] = hmac.new(key, data, alg).hexdigest()
    if alg in ("md5", "sha1"):
        ctx.warn(
            f"{alg} is broken for collisions: use it only to check old data, never for signatures."
        )
    ctx.formula = (
        f"{alg} through Python hashlib (FIPS 180-4, FIPS 202, RFC 1321, RFC 7693); HMAC by RFC 2104"
    )
    ctx.formatted = f"{alg}: {out['digest']}"
    return out


# ------------------------------------------------------------------ key_strength


@op(
    "key_strength",
    ("key_bits", "guesses_per_second", "charset_size", "length", "hash_bits", "messages"),
)
def _strength(p: dict[str, Any], ctx: Ctx) -> dict[str, Any]:
    out: dict[str, Any] = {}
    bits = None
    if p.get("charset_size") is not None:
        cs, ln = integer(p, "charset_size"), integer(p, "length")
        bits = ln * math.log2(cs)
        out["password_entropy_bits"] = bits
    if p.get("key_bits") is not None:
        if bits is not None:
            raise _bad("Give key_bits or charset_size with length, not both.")
        bits = need(p, "key_bits", None)
    if bits is not None:
        out["keyspace_log10"] = bits * math.log10(2)
        if p.get("guesses_per_second") is not None:
            rate = need(p, "guesses_per_second", None)
            mean_s = 2 ** (bits - 1) / rate
            out |= {
                "mean_time_s": mean_s,
                "mean_time_years": mean_s / (365.25 * 86400),
                "worst_time_s": 2 * mean_s,
            }
    if p.get("hash_bits") is not None:
        nb = need(p, "hash_bits", None)
        out["messages_for_50pct_collision"] = math.sqrt(2 * math.log(2)) * 2 ** (nb / 2)
        if p.get("messages") is not None:
            k = need(p, "messages", None)
            out["collision_probability"] = -math.expm1(-k * (k - 1) / 2 ** (nb + 1))
    if not out:
        raise _bad(
            "Give key_bits (or charset_size and length), with guesses_per_second, and/or hash_bits with messages."
        )
    ctx.formula = (
        "password entropy L log2(charset); mean brute-force time 2^(bits-1) / rate; birthday bound: "
        "P(collision) = 1 - exp(-k (k - 1) / 2^(n + 1)), 50 % at sqrt(2 ln 2) 2^(n/2) messages"
    )
    ctx.formatted = "; ".join(f"{k} = {fmt_sig(v, 6)}" for k, v in out.items()) + "."
    return out
