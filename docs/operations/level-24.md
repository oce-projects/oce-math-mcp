# Level 24: cryptography for study (not for real keys): RSA, DH, ElGamal, elliptic curves, classical ciphers, hashes

[All the levels](README.md). Generated page.

## `cryptography_study`

### `rsa_textbook`

RSA keys, study of cryptography.

In short: p, q (primes), e (65537), message, ciphertext or signature

Keys: ciphertext, e, message, p, q, signature

```json
{"operation": "rsa_textbook", "params": {"p": 61, "q": 53, "e": 17, "ciphertext": 2790}}
```

### `diffie_hellman`

Diffie-Hellman key exchange, study.

In short: p, g, a, b

Keys: a, b, g, p

```json
{"operation": "diffie_hellman", "params": {"p": "170141183460469231731687303715884105757", "g": 3, "a": "123456789123456789", "b": "987654321987654321"}}
```

### `elgamal`

ElGamal encryption, study.

In short: p, g, x, then k with message (encrypt) or hash_value (sign), c1 and c2 (decrypt), hash_value with r and s (verify)

Keys: c1, c2, g, hash_value, k, message, p, r, s, x

```json
{"operation": "elgamal", "params": {"p": 2357, "g": 2, "x": 1751, "hash_value": 1463, "r": 1490, "s": 1777}}
```

### `elliptic_curve`

Elliptic curve points, study.

In short: p, a, b, point [x, y], point2, scalar, count_points (p <= 200003)

Keys: a, b, count_points, p, point, point2, scalar

```json
{"operation": "elliptic_curve", "params": {"p": 17, "a": 2, "b": 2, "point": [5, 1], "scalar": 2, "count_points": true}}
```

### `classical_cipher`

Caesar, Vigenere and other classical ciphers.

In short: cipher caesar, rot13, atbash, affine (a, b), vigenere (key), rail_fence (rails); text, decrypt

Keys: a, b, cipher (caesar|rot13|atbash|affine|vigenere|rail_fence), decrypt, key, rails, shift, text

```json
{"operation": "classical_cipher", "params": {"cipher": "rail_fence", "text": "WECRLTEERDSOEEFEAOCAIVDEN", "decrypt": true, "rails": 3}}
```

### `cryptanalysis`

Break a classical cipher by frequency.

In short: text, key_length, max_key_length

Keys: key_length, max_key_length, text

```json
{"operation": "cryptanalysis", "params": {"text": "Te hld esp mpde zq etxpd, te hld esp hzcde zq etxpd, te hld esp lrp zq htdozx, te hld esp lrp zq qzzwtdsypdd, te hld esp pazns zq mpwtpq, te hld esp pazns zq tyncpofwtej, te hld esp dpldzy zq Wtrse, te hld esp dpldzy zq Olcvypdd, te hld esp dactyr zq szap, te hld esp htyepc zq opdaltc, hp slo pgpcjestyr mpqzcp fd, hp slo yzestyr mpqzcp fd, hp hpcp lww rztyr otcpne ez Splgpy, hp hpcp lww rztyr otcpne esp zespc hlj. Ty dszce, esp apctzo hld dz qlc wtvp esp acpdpye apctzo, esle dzxp zq ted yztdtpde lfeszctetpd tydtdepo zy ted mptyr cpnptgpo, qzc rzzo zc qzc pgtw, ty esp dfapcwletgp oprcpp zq nzxalctdzy zywj. Espcp hpcp l vtyr htes l wlcrp ulh lyo l bfppy htes l awlty qlnp, zy esp esczyp zq Pyrwlyo; espcp hpcp l vtyr htes l wlcrp ulh lyo l bfppy htes l qltc qlnp, zy esp esczyp zq Qclynp."}}
```

### `hash_digest`

Hash SHA of a text.

In short: algorithm (sha256 ...), text or hex, hmac_key

Keys: algorithm (md5|sha1|sha224|sha256|sha384|sha512|sha3_256|sha3_512|blake2b|blake2s), hex, hmac_key, hmac_key_hex, text

```json
{"operation": "hash_digest", "params": {"algorithm": "sha256", "text": "what do ya want for nothing?", "hmac_key": "Jefe"}}
```

### `key_strength`

Strength of a password or key, time to guess.

In short: key_bits or charset_size and length, guesses_per_second, hash_bits, messages

Keys: charset_size, guesses_per_second, hash_bits, key_bits, length, messages

```json
{"operation": "key_strength", "params": {"charset_size": 72, "length": 14, "guesses_per_second": 100000000000.0}}
```
