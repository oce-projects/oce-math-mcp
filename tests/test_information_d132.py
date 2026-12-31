"""Information theory, codes and radio links, level 23 (D132).

Expected values come from methods independent of the code's formulas:
- scipy.stats.entropy and sklearn-free plug-in sums for entropy and mutual information;
- the Huffman average length as the sum of the merge costs (another algorithm), and a brute force
  over all prefix-free length vectors for small alphabets;
- every Hamming codeword enumerated: minimum distance and correction of every single error;
- CRC check values of the reveng catalogue, zlib.crc32 and binascii.crc_hqx;
- zlib.adler32, published Luhn and ISBN examples, the RFC 1071 worked example;
- a Monte Carlo simulation of BPSK, and the published 9.6 dB for BER 1e-5.
"""

from __future__ import annotations

import binascii
import heapq
import itertools
import math
import zlib

import numpy as np
import pytest
from scipy.stats import entropy as sp_entropy

from oce_math_mcp import drawers, levels
from tests.conftest import call, ok


def run(op: str, **params: object) -> dict:
    return ok("eng_calc", operation=op, params=params)


def bad(op: str, **params: object) -> str:
    resp = call("eng_calc", operation=op, params=params)
    assert not resp["ok"] and resp["error"]["code"] == "INVALID_ARGUMENT", resp
    return resp["error"]["message"]


def test_drawer_and_level_23() -> None:
    d = next(x for x in drawers.DRAWERS if x.name == "information_codes")
    assert d.parent == "eng_calc" and len(d.ops) >= 12
    assert next(x for x in levels.LEVELS if x.number == 23).tools == ("information_codes",)


def test_entropy_kl_and_mutual_information() -> None:
    pr = [0.5, 0.2, 0.2, 0.1]
    q = [0.25, 0.25, 0.25, 0.25]
    r = run("entropy", probabilities=pr, q=q)
    assert r["entropy_bits"] == pytest.approx(sp_entropy(pr, base=2), rel=1e-13)
    assert r["kl_divergence"] == pytest.approx(sp_entropy(pr, q, base=2), rel=1e-13)
    assert r["cross_entropy"] == pytest.approx(r["entropy_bits"] + r["kl_divergence"])
    assert r["efficiency"] == pytest.approx(r["entropy_bits"] / 2)
    assert run("entropy", probabilities=[3, 3, 3, 3])["entropy_bits"] == pytest.approx(2.0)
    t = run("entropy", text="abracadabra")
    counts = [5, 2, 1, 1, 2]  # a b c d r
    assert t["entropy_bits"] == pytest.approx(sp_entropy(counts, base=2)) and t["symbols"] == [
        "a",
        "b",
        "c",
        "d",
        "r",
    ]
    joint = [[0.3, 0.1], [0.2, 0.4]]
    j = run("entropy", joint=joint)
    pxy = np.array(joint)
    px, py = pxy.sum(1), pxy.sum(0)
    mi = sum(pxy[a, b] * math.log2(pxy[a, b] / (px[a] * py[b])) for a in range(2) for b in range(2))
    assert j["mutual_information"] == pytest.approx(mi, rel=1e-12)
    ind = run("entropy", joint=[[0.06, 0.14], [0.24, 0.56]])  # product of (0.2, 0.8) and (0.3, 0.7)
    assert ind["mutual_information"] == pytest.approx(0, abs=1e-12)
    inf = run("entropy", probabilities=[0.5, 0.5], q=[1, 0])
    assert inf["kl_divergence"] is None


def _merge_cost(w: list[float]) -> float:
    h = list(w)
    heapq.heapify(h)
    tot = 0.0
    while len(h) > 1:
        a, b = heapq.heappop(h), heapq.heappop(h)
        tot += a + b
        heapq.heappush(h, a + b)
    return tot


def _best_lengths(pr: list[float]) -> float:
    n = len(pr)
    best = math.inf
    for ls in itertools.product(range(1, n), repeat=n):
        if sum(2.0**-x for x in ls) <= 1 + 1e-12:
            best = min(best, sum(p * x for p, x in zip(pr, ls, strict=True)))
    return best


@pytest.mark.parametrize(
    "pr",
    [
        [0.4, 0.2, 0.2, 0.1, 0.1],
        [0.25] * 4,
        [0.9, 0.05, 0.03, 0.02],
        [0.3, 0.3, 0.2, 0.1, 0.05, 0.05],
    ],
)
def test_huffman_optimal_and_prefix_free(pr: list[float]) -> None:
    r = run("huffman", probabilities=pr)
    assert r["average_length"] == pytest.approx(_merge_cost(pr), rel=1e-12)
    assert r["average_length"] == pytest.approx(_best_lengths(pr), rel=1e-12)
    codes = list(r["codes"].values())
    assert not any(a != b and b.startswith(a) for a in codes for b in codes)
    assert r["entropy"] <= r["average_length"] < r["entropy"] + 1 and r[
        "kraft_sum"
    ] == pytest.approx(1.0)


def test_huffman_text() -> None:
    r = run("huffman", text="this is an example of a huffman tree")
    enc = "".join(r["codes"][c] for c in "this is an example of a huffman tree")
    assert len(enc) == r["encoded_bits"] == 135  # the well-known example compresses to 135 bits
    assert r["original_bits_8"] == 288


def _hd(a: str, b: str) -> int:
    return sum(x != y for x, y in zip(a, b, strict=True))


@pytest.mark.parametrize(("k", "ext"), [(4, False), (4, True), (11, False), (8, True), (5, False)])
def test_hamming_distance_and_single_error_correction(k: int, ext: bool) -> None:
    words = {}
    for bits in itertools.product("01", repeat=k):
        d = "".join(bits)
        words[d] = run("hamming_code", data=d, extended=ext)["codeword"]
    dmin = min(_hd(a, b) for a, b in itertools.combinations(words.values(), 2))
    assert dmin == (4 if ext else 3)
    rng = np.random.default_rng(k)
    for d in rng.choice(list(words), size=6, replace=False):
        w = words[d]
        assert run("hamming_code", received=w, data_bits=k, extended=ext)["status"] == "ok"
        for i in range(len(w)):
            bad_w = w[:i] + ("1" if w[i] == "0" else "0") + w[i + 1 :]
            r = run("hamming_code", received=bad_w, data_bits=k, extended=ext)
            assert r["status"] == "corrected" and r["data"] == d and r["corrected"] == w
        if ext:
            two = w[:0] + ("1" if w[0] == "0" else "0") + ("1" if w[1] == "0" else "0") + w[2:]
            r2 = run("hamming_code", received=two, data_bits=k, extended=ext)
            assert r2["status"] == "double_error" and r2["data"] is None


def test_hamming_7_4_known_word() -> None:
    assert run("hamming_code", data="1011")["codeword"] == "0110011"  # p1 p2 d1 p4 d2 d3 d4


_CHECK = {  # reveng catalogue, check over "123456789"
    "crc-8": 0xF4,
    "crc-8/maxim": 0xA1,
    "crc-16/arc": 0xBB3D,
    "crc-16/modbus": 0x4B37,
    "crc-16/ibm-3740": 0x29B1,
    "crc-16/xmodem": 0x31C3,
    "crc-16/kermit": 0x2189,
    "crc-32": 0xCBF43926,
    "crc-32c": 0xE3069283,
    "crc-32/mpeg-2": 0x0376E6E7,
}


@pytest.mark.parametrize(("name", "val"), list(_CHECK.items()))
def test_crc_presets_check_values(name: str, val: int) -> None:
    r = run("crc", preset=name, text="123456789")
    assert r["crc"] == val and int(r["check"], 16) == val


def test_crc_against_zlib_and_binascii() -> None:
    rng = np.random.default_rng(3)
    for _ in range(20):
        data = bytes(rng.integers(0, 256, int(rng.integers(0, 60))).tolist())
        h = data.hex()
        if not h:
            continue
        assert run("crc", preset="crc-32", hex=h)["crc"] == zlib.crc32(data)
        assert run("crc", preset="crc-16/xmodem", hex=h)["crc"] == binascii.crc_hqx(data, 0)
    custom = run("crc", width=16, poly="0x1021", init="0xFFFF", text="123456789")
    assert custom["crc"] == 0x29B1
    assert "fit" in bad("crc", width=8, poly=0x107, text="a")


def test_checksums() -> None:
    assert run("checksum", method="luhn", number="79927398713")["valid"] is True
    assert run("checksum", method="luhn", number="7992739871")["check_digit_to_append"] == 3
    assert run("checksum", method="luhn", number="79927398710")["valid"] is False
    assert run("checksum", method="isbn13", number="978-0-306-40615-7") == {
        "check_digit": 7,
        "valid": True,
    }
    assert run("checksum", method="isbn13", number="978030640615")["check_digit"] == 7
    assert run("checksum", method="isbn10", number="0-306-40615-2")["valid"] is True
    assert run("checksum", method="isbn10", number="080442957X")["valid"] is True
    data = b"Wikipedia"
    assert (
        run("checksum", method="adler32", text="Wikipedia")["value"]
        == zlib.adler32(data)
        == 0x11E60398
    )
    assert run("checksum", method="fletcher16", hex="0102")["value"] == 0x0403
    assert run("checksum", method="fletcher16", text="abcde")["value"] == 0xC8F0
    # RFC 1071 section 3 example: words 0001 f203 f4f5 f6f7 sum to ddf2, checksum 220d
    assert run("checksum", method="internet", hex="0001 f203 f4f5 f6f7")["value"] == 0x220D
    nmea = "GPGLL,5300.97914,N,00259.98174,E,125926,A"
    x = 0
    for c in nmea.encode():
        x ^= c
    assert run("checksum", method="xor8", text=nmea)["value"] == x
    assert run("checksum", method="sum8", hex="ff 02")["value"] == 1


def test_channel_capacity() -> None:
    r = run("channel_capacity", bandwidth=[3, "kHz"], snr_db=30, bit_rate=[20, "kHz"])
    assert r["capacity"] == pytest.approx(3000 * math.log2(1001))
    assert r["below_capacity"] is True
    eta = 20 / 3
    assert r["ebn0_needed_db"] == pytest.approx(10 * math.log10((2**eta - 1) / eta))
    assert r["shannon_limit_ebn0_db"] == pytest.approx(-1.5917, abs=1e-4)
    b = run("channel_capacity", kind="bsc", error_probability=0.11)
    assert b["capacity_bits_per_use"] == pytest.approx(1 - sp_entropy([0.11, 0.89], base=2))
    assert run("channel_capacity", kind="erasure", erasure_probability=0.3)[
        "capacity_bits_per_use"
    ] == pytest.approx(0.7)


def test_link_budget() -> None:
    r = run("link_budget", frequency=[2.4, "GHz"], distance=[1, "km"], tx_power_dbm=20, tx_gain_dbi=2, rx_gain_dbi=2,
            losses_db=3, bandwidth=[20, "MHz"], noise_figure_db=6, required_snr_db=10)  # fmt: skip
    lam = 299792458 / 2.4e9
    fspl = 20 * math.log10(4 * math.pi * 1000 / lam)
    assert fspl == pytest.approx(100.05, abs=0.01)  # textbook: 100 dB at 2.4 GHz and 1 km
    assert r["fspl_db"] == pytest.approx(fspl)
    assert r["rx_power_dbm"] == pytest.approx(20 + 2 + 2 - fspl - 3)
    nf = 10 * math.log10(1.380649e-23 * 290 * 20e6 / 1e-3) + 6
    assert r["noise_floor_dbm"] == pytest.approx(nf) and nf == pytest.approx(
        -173.98 + 73.01 + 6,
        abs=0.01,  # kT at 290 K: -173.98 dBm/Hz
    )
    assert r["margin_db"] == pytest.approx(r["rx_power_dbm"] - (nf + 10))
    at = run("link_budget", frequency=[2.4, "GHz"], distance=r["max_range"], tx_power_dbm=20, tx_gain_dbi=2, rx_gain_dbi=2,
             losses_db=3, sensitivity_dbm=nf + 10)  # fmt: skip
    assert at["margin_db"] == pytest.approx(0, abs=1e-9)
    assert r["fresnel_radius"] == pytest.approx(0.5 * math.sqrt(lam * 1000))


def test_modulation_ber() -> None:
    r = run("modulation_ber", modulation="bpsk", target_ber=1e-5)
    assert r["ebn0_needed_db"] == pytest.approx(9.59, abs=0.01)  # textbook 9.6 dB
    rng = np.random.default_rng(11)
    n, g = 400_000, 10 ** (4 / 10)
    bits = rng.integers(0, 2, n)
    y = (2 * bits - 1) + rng.normal(0, math.sqrt(1 / (2 * g)), n)
    sim = float(np.mean((y > 0) != bits))
    ber = run("modulation_ber", modulation="bpsk", ebn0_db=4)["ber"]
    assert sim == pytest.approx(ber, rel=0.05)  # 0.0125: about 5000 errors, 1.4 % standard error
    for mod, order in [
        ("qam", 16),
        ("psk", 8),
        ("qam", 64),
        ("fsk_coherent", 2),
        ("fsk_noncoherent", 2),
    ]:
        e = run("modulation_ber", modulation=mod, order=order, target_ber=1e-6)["ebn0_needed_db"]
        back = run("modulation_ber", modulation=mod, order=order, ebn0_db=e)["ber"]
        assert back == pytest.approx(1e-6, rel=1e-8)
    q4 = run("modulation_ber", modulation="psk", order=4, ebn0_db=7)["ber"]
    assert q4 == pytest.approx(
        run("modulation_ber", modulation="qpsk", ebn0_db=7)["ber"], rel=1e-12
    )
    q16 = run("modulation_ber", modulation="qam", order=16, ebn0_db=10)["ber"]
    from scipy.special import erfc

    assert q16 == pytest.approx(
        3 / 8 * erfc(math.sqrt(0.4 * 10)), rel=1e-12
    )  # Proakis 16-QAM, Eb/N0 = 10 dB
    assert "square" in bad("modulation_ber", modulation="qam", order=32, ebn0_db=5)


def test_details_pinned_by_mutation() -> None:
    # CRC-12/UMTS: refin false, refout true (reveng check 0xDAF)
    r = run("crc", width=12, poly="0x80F", init=0, refin=False, refout=True, text="123456789")
    assert r["crc"] == 0xDAF
    assert run("checksum", method="isbn13", number="978-3-16-148410-0")["valid"] is True
    data = bytes(np.random.default_rng(5).integers(0, 256, 5000).tolist())
    assert run("checksum", method="adler32", hex=data.hex())["value"] == zlib.adler32(data)
