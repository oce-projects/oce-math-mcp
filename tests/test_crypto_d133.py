"""Cryptography for study, level 24 (D133).

Expected values come from published worked examples and from other code:
- RSA p = 61, q = 53, e = 17 (n = 3233, c(65) = 2790); random 256-bit primes with sympy;
- Diffie-Hellman p = 23, g = 5; the order of g from sympy.n_order;
- ElGamal of the Handbook of Applied Cryptography, example 8.18 (p = 2357);
- the curve y^2 = x^3 + 2x + 2 over F_17 with G = (5, 1) of order 19; secp256k1 (SEC 2) n G = O;
  a brute-force count of the points;
- the classical cipher examples of their Wikipedia pages; a Vigenere key recovered from English;
- the FIPS 180 "abc" digest and RFC 4231 test case 2; the exact birthday product.
"""

from __future__ import annotations

import math

import pytest
import sympy

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def full(op: str, **params: object) -> dict:
    resp = call("eng_calc", operation=op, params=params)
    assert resp["ok"], resp
    return resp


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_24() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "cryptography_study")
    assert d.parent == "eng_calc" and len(d.ops) == 8 and "NOT for real keys" in d.description
    assert next(x for x in levels.LEVELS if x.number == 24).tools == ("cryptography_study",)


def test_every_key_operation_warns_study_only() -> None:
    calls = [
        ("rsa_textbook", {"p": 61, "q": 53, "e": 17}),
        ("diffie_hellman", {"p": 23, "g": 5, "a": 6, "b": 15}),
        ("elgamal", {"p": 23, "g": 5, "x": 6}),
        ("elliptic_curve", {"p": 17, "a": 2, "b": 2}),
        ("classical_cipher", {"cipher": "rot13", "text": "abc"}),
    ]
    for op, params in calls:
        warns = " ".join(full(op, **params).get("warnings", []))
        assert "not for real keys" in warns, op


def test_rsa_textbook_example_and_random_keys() -> None:
    r = run("rsa_textbook", p=61, q=53, e=17, message=65)
    assert (r["n"], r["phi"], r["lambda"]) == ("3233", "3120", "780")
    assert r["d"] == "413" and r["d_phi"] == "2753" and r["ciphertext"] == "2790"
    assert run("rsa_textbook", p=61, q=53, e=17, ciphertext=2790)["decrypted"] == "65"
    assert (
        run("rsa_textbook", p=61, q=53, e=17, signature=r["signature"])["verified_message"] == "65"
    )
    for seed in range(3):
        p = sympy.randprime(2**255, 2**256)
        q = sympy.randprime(2**255 + 10**30 * (seed + 1), 2**256)
        m = 123456789 * (seed + 7) ** 20
        k = run("rsa_textbook", p=str(p), q=str(q), message=str(m))
        n, d = p * q, int(k["d"])
        assert d * 65537 % sympy.lcm(p - 1, q - 1) == 1
        assert int(k["ciphertext"]) == pow(m, 65537, n)
        assert run("rsa_textbook", p=str(p), q=str(q), ciphertext=k["ciphertext"])[
            "decrypted"
        ] == str(m)
    assert "not prime" in bad("rsa_textbook", p=60, q=53)
    assert "coprime" in bad("rsa_textbook", p=61, q=53, e=3)  # lambda = 780 is a multiple of 3
    assert "< n" in bad("rsa_textbook", p=61, q=53, e=17, message=4000)


def test_diffie_hellman() -> None:
    r = run("diffie_hellman", p=23, g=5, a=6, b=15)
    assert (r["A"], r["B"], r["shared_secret"], r["agree"]) == ("8", "19", "2", True)
    assert r["safe_prime"] is True and int(r["g_order"]) == sympy.n_order(5, 23)
    for g in (2, 3, 4, 22 - 1):
        o = run("diffie_hellman", p=23, g=g, a=3, b=4)
        assert int(o["g_order"]) == sympy.n_order(g, 23)
    big_p = sympy.nextprime(2**127)
    s = run("diffie_hellman", p=str(big_p), g=3, a="123456789123456789", b="987654321987654321")
    assert int(s["shared_secret"]) == pow(3, 123456789123456789 * 987654321987654321, big_p)
    assert "breakable" in " ".join(full("diffie_hellman", p=23, g=5, a=1, b=2)["warnings"])


def test_elgamal_handbook_example() -> None:
    r = run("elgamal", p=2357, g=2, x=1751, k=1520, message=2035)
    assert (r["public_y"], r["c1"], r["c2"]) == ("1185", "1430", "697")
    assert run("elgamal", p=2357, g=2, x=1751, c1=1430, c2=697)["decrypted"] == "2035"
    sig = run("elgamal", p=2357, g=2, x=1751, k=1529, hash_value=1463)
    assert (sig["r"], sig["s"]) == ("1490", "1777")  # HAC example 11.65
    ok_ = run("elgamal", p=2357, g=2, x=1751, hash_value=1463, r=1490, s=1777)
    assert ok_["signature_valid"] is True
    assert (
        run("elgamal", p=2357, g=2, x=1751, hash_value=1464, r=1490, s=1777)["signature_valid"]
        is False
    )
    assert "coprime" in bad("elgamal", p=2357, g=2, x=1751, k=2, hash_value=5)


def _brute_points(p: int, a: int, b: int) -> int:
    return 1 + sum(1 for x in range(p) for y in range(p) if (y * y - x**3 - a * x - b) % p == 0)


def test_elliptic_curve_small_textbook_curve() -> None:
    r = run("elliptic_curve", p=17, a=2, b=2, point=[5, 1], scalar=2, count_points=True)
    assert r["double"] == ["6", "3"] and r["multiple"] == ["6", "3"]
    assert r["group_order"] == 19 == _brute_points(17, 2, 2) and r["point_order"] == 19
    assert run("elliptic_curve", p=17, a=2, b=2, point=[5, 1], scalar=19)["multiple"] is None
    assert run("elliptic_curve", p=17, a=2, b=2, point=[5, 1], point2=[6, 3])["sum"] == [
        "10",
        "6",
    ]  # 3G
    acc = [5, 1]
    for k in range(2, 19):
        acc = run("elliptic_curve", p=17, a=2, b=2, point=acc, point2=[5, 1])["sum"]
        assert run("elliptic_curve", p=17, a=2, b=2, point=[5, 1], scalar=k)["multiple"] == acc
    for p, a, b in [(101, 1, 1), (211, 3, 7), (1009, 0, 7)]:
        assert run("elliptic_curve", p=p, a=a, b=b, count_points=True)[
            "group_order"
        ] == _brute_points(p, a, b)
    assert "singular" in bad("elliptic_curve", p=17, a=0, b=0)
    assert "not on the curve" in bad("elliptic_curve", p=17, a=2, b=2, point=[5, 2])


def test_elliptic_curve_secp256k1_generator_order() -> None:
    p = 2**256 - 2**32 - 977
    gx = "0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798"
    gy = "0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8"
    n = "0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141"
    assert run("elliptic_curve", p=str(p), a=0, b=7, point=[gx, gy], scalar=n)["multiple"] is None
    n1 = run("elliptic_curve", p=str(p), a=0, b=7, point=[gx, gy], scalar=str(int(n, 16) - 1))[
        "multiple"
    ]
    assert n1 == [str(int(gx, 16)), str(p - int(gy, 16))]  # (n - 1) G = -G


@pytest.mark.parametrize(
    ("cipher", "params", "plain", "enc"),
    [
        ("caesar", {"shift": 3}, "HELLO, World", "KHOOR, Zruog"),
        ("rot13", {}, "Hello", "Uryyb"),
        ("atbash", {}, "HELLO", "SVOOL"),
        ("affine", {"a": 5, "b": 8}, "AFFINE CIPHER", "IHHWVC SWFRCP"),
        ("vigenere", {"key": "LEMON"}, "ATTACKATDAWN", "LXFOPVEFRNHR"),
        ("rail_fence", {"rails": 3}, "WEAREDISCOVEREDFLEEATONCE", "WECRLTEERDSOEEFEAOCAIVDEN"),
    ],
)
def test_classical_ciphers(cipher: str, params: dict, plain: str, enc: str) -> None:
    assert run("classical_cipher", cipher=cipher, text=plain, **params)["result"] == enc
    assert (
        run("classical_cipher", cipher=cipher, text=enc, decrypt=True, **params)["result"] == plain
    )


_ENGLISH = (
    "It was the best of times, it was the worst of times, it was the age of wisdom, it was the age of "
    "foolishness, it was the epoch of belief, it was the epoch of incredulity, it was the season of Light, "
    "it was the season of Darkness, it was the spring of hope, it was the winter of despair, we had "
    "everything before us, we had nothing before us, we were all going direct to Heaven, we were all going "
    "direct the other way. In short, the period was so far like the present period, that some of its "
    "noisiest authorities insisted on its being received, for good or for evil, in the superlative degree "
    "of comparison only. There were a king with a large jaw and a queen with a plain face, on the throne of "
    "England; there were a king with a large jaw and a queen with a fair face, on the throne of France."
)


def test_cryptanalysis_recovers_caesar_and_vigenere() -> None:
    c = run("classical_cipher", cipher="caesar", shift=11, text=_ENGLISH)["result"]
    r = run("cryptanalysis", text=c)
    assert r["caesar_shift_guess"] == 11
    v = run("classical_cipher", cipher="vigenere", key="QUARTZ", text=_ENGLISH)["result"]
    a = run("cryptanalysis", text=v)
    assert a["key_length"] == 6 and a["vigenere_key_guess"] == "QUARTZ"
    letters = [ch.upper() for ch in _ENGLISH if ch.isalpha()]
    n = len(letters)
    ic = sum(letters.count(x) * (letters.count(x) - 1) for x in set(letters)) / (n * (n - 1))
    assert run("cryptanalysis", text=_ENGLISH)["index_of_coincidence"] == pytest.approx(
        ic, rel=1e-12
    )
    assert a["index_of_coincidence"] < ic  # polyalphabetic text is flatter
    assert "20 letters" in bad("cryptanalysis", text="short")


def test_hash_digest_vectors() -> None:
    sha = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # FIPS 180-2 appendix B.1
    assert run("hash_digest", text="abc")["digest"] == sha
    assert run("hash_digest", hex="616263", algorithm="sha256")["digest"] == sha
    m = full("hash_digest", algorithm="md5", text=" ")
    assert "broken" in " ".join(m["warnings"])
    h = run("hash_digest", algorithm="sha256", text="what do ya want for nothing?", hmac_key="Jefe")
    assert (
        h["hmac"] == "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"
    )  # RFC 4231 case 2
    assert run("hash_digest", algorithm="sha512", text="x")["bits"] == 512


def test_key_strength() -> None:
    r = run("key_strength", charset_size=94, length=8, guesses_per_second=1e10)
    assert r["password_entropy_bits"] == pytest.approx(8 * math.log2(94))
    assert r["mean_time_s"] == pytest.approx(94**8 / 2 / 1e10, rel=1e-12)
    nb, k = 20, 1000
    exact = 1 - math.prod(1 - i / 2**nb for i in range(k))
    b = run("key_strength", hash_bits=nb, messages=k)
    assert b["collision_probability"] == pytest.approx(exact, rel=2e-3)
    half = b["messages_for_50pct_collision"]
    kk = round(half)
    assert 1 - math.prod(1 - i / 2**nb for i in range(kk)) == pytest.approx(0.5, abs=2e-3)
    assert run("key_strength", key_bits=128)["keyspace_log10"] == pytest.approx(128 * math.log10(2))


def test_details_pinned_by_mutation() -> None:
    r = run("rsa_textbook", p=61, q=53, e=17)
    assert int(r["qinv"]) * 53 % 61 == 1 and int(r["dp"]) == 413 % 60 and int(r["dq"]) == 413 % 52
    ns = run("diffie_hellman", p=29, g=2, a=3, b=5)  # (29 - 1) / 2 = 14 is not prime
    assert ns["safe_prime"] is False and "g_order" not in ns
    assert "singular" in bad("elliptic_curve", p=17, a=-3, b=2)  # x^3 - 3x + 2 = (x - 1)^2 (x + 2)
    e = run("elliptic_curve", p=17, a=2, b=2)
    assert e["hasse_bound"] == ["10", "26"]  # 17 + 1 -/+ floor(2 sqrt 17) = 8
    for p, a, b in [(101, 1, 1), (211, 3, 7), (1009, 0, 7)]:
        c = run("elliptic_curve", p=p, a=a, b=b, count_points=True)
        lo, hi = map(int, c["hasse_bound"])
        assert lo <= c["group_order"] <= hi and hi - lo == 2 * math.isqrt(4 * p) // 1


def test_caesar_chi_square_against_scipy() -> None:
    from scipy.stats import chisquare

    en = [8.167, 1.492, 2.782, 4.253, 12.702, 2.228, 2.015, 6.094, 6.966, 0.153, 0.772, 4.025, 2.406,
          6.749, 7.507, 1.929, 0.095, 5.987, 6.327, 9.056, 2.758, 0.978, 2.360, 0.150, 1.974, 0.074]  # fmt: skip
    letters = [ord(ch) - 65 for ch in _ENGLISH.upper() if "A" <= ch <= "Z"]
    obs = [letters.count(i) for i in range(26)]
    exp = [len(letters) * f / sum(en) for f in en]
    r = run("cryptanalysis", text=_ENGLISH)
    assert r["caesar_shift_guess"] == 0
    # the module scales by the table as printed (sum 100.001), scipy needs equal sums
    assert r["caesar_chi_square"] == pytest.approx(float(chisquare(obs, exp).statistic), rel=1e-4)
