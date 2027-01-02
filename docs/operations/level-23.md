# Level 23: information and codes: entropy, Huffman, Hamming, CRC, checksums, capacity, link budget, BER

[All the levels](README.md). Generated page.

## `information_codes`

### `entropy`

Information entropy, compression limit.

In short: probabilities (or counts), q (KL divergence), joint (mutual information), or text

Keys: joint, probabilities, q, text

```json
{"operation": "entropy", "params": {"probabilities": [0.5, 0.2, 0.2, 0.1], "q": [0.25, 0.25, 0.25, 0.25]}}
```

### `huffman`

Huffman code.

In short: probabilities with symbols, or text

Keys: probabilities, symbols, text

```json
{"operation": "huffman", "params": {"probabilities": [0.3, 0.3, 0.2, 0.1, 0.05, 0.05]}}
```

### `hamming_code`

Hamming error correcting code.

In short: data (bits "1011") to encode, or received with data_bits to decode; extended for SECDED

Keys: data, data_bits, extended, received

```json
{"operation": "hamming_code", "params": {"received": "0111100", "data_bits": 4, "extended": false}}
```

### `crc`

CRC cyclic redundancy check.

In short: preset (crc-8, crc-16/modbus, crc-16/ibm-3740, crc-32, crc-32c ...) or width, poly, init, refin, refout, xorout; data as text or hex

Keys: hex, init, poly, preset (crc-8|crc-8/maxim|crc-16/arc|crc-16/modbus|crc-16/ibm-3740|crc-16/xmodem|crc-16/kermit|crc-32|crc-32c|crc-32/mpeg-2), refin, refout, text, width, xorout

```json
{"operation": "crc", "params": {"preset": "crc-16/xmodem", "hex": "a25e289616abcdab10854d8eae32097e9e20ec7bf789bac67f64aa059e87263408bdaf63f4614ee8"}}
```

### `checksum`

Checksum, Luhn, IBAN, control digit.

In short: method luhn, isbn13, isbn10 (number as a string), internet, adler32, fletcher16, xor8, sum8 (text or hex)

Keys: hex, method (luhn|isbn13|isbn10|internet|adler32|fletcher16|xor8|sum8), number, text

```json
{"operation": "checksum", "params": {"method": "xor8", "text": "GPGLL,5300.97914,N,00259.98174,E,125926,A"}}
```

### `channel_capacity`

Channel capacity of Shannon.

In short: kind awgn (bandwidth, snr_db, bit_rate), bsc, erasure

Keys: bandwidth, bit_rate, erasure_probability, error_probability, kind (awgn|bsc|erasure), snr, snr_db

```json
{"operation": "channel_capacity", "params": {"bandwidth": [3, "kHz"], "snr_db": 30, "bit_rate": [20, "kHz"]}}
```

### `link_budget`

Radio link budget, range, received power, wifi signal through walls indoors.

In short: frequency, distance, tx_power_dbm, gains in dBi, losses_db, bandwidth, noise_figure_db, sensitivity_dbm or required_snr_db; indoors walls [[number, dB]], floors, indoor_n

Keys: bandwidth, distance, floors, frequency, indoor_n, losses_db, noise_figure_db, required_snr_db, rx_gain_dbi, sensitivity_dbm, temperature, tx_gain_dbi, tx_power_dbm, walls

```json
{"operation": "link_budget", "params": {"frequency": 2450000000.0, "tx_power_dbm": 20, "sensitivity_dbm": -70, "distance": 12, "walls": [[2, 8]]}}
```

### `modulation_ber`

Bit error rate of a modulation.

In short: modulation bpsk, qpsk, psk, qam, fsk_coherent, fsk_noncoherent, order, ebn0_db or target_ber

Keys: ebn0_db, modulation (bpsk|qpsk|psk|qam|fsk_coherent|fsk_noncoherent), order, target_ber

```json
{"operation": "modulation_ber", "params": {"modulation": "fsk_noncoherent", "order": 2, "ebn0_db": 14.19}}
```

### `raid_storage`

RAID disks: capacity, rebuild time.

In short: level 0, 1, 5, 6, 10, 50, 60, z1, z2, z3, disks, disk_size, disk_iops, read_share, afr, rebuild_rate: space, speed, risk

Keys: afr, disk_iops, disk_rate, disk_size, disks, groups, level (0|1|5|6|10|50|60|z1|z2|z3), read_share, rebuild_rate, ure_bits

```json
{"operation": "raid_storage", "params": {"level": "6", "disks": 8, "disk_size": [16, "TB"], "disk_iops": 150, "afr": 0.015, "rebuild_rate": [150, "MB/s"]}}
```

### `ip_subnet`

IP subnet mask, addresses, network.

In short: network "192.0.2.0/24", split, hosts [100, 50, 10], address

Keys: address, hosts, network, split

```json
{"operation": "ip_subnet", "params": {"network": "192.0.2.0/24", "hosts": [100, 50, 10], "address": "192.0.2.77"}}
```

### `network_delay`

Network latency, throughput, transfer time.

In short: bandwidth, distance or rtt, size, window, loss: delay, throughput, transfer time

Keys: bandwidth, distance, hops, loss, medium_speed, mss, overhead, processing, rtt, size, window

```json
{"operation": "network_delay", "params": {"bandwidth": [1, "Gbit/s"], "distance": 8000000, "size": [10, "GB"], "window": [4, "MB"]}}
```

### `boolean_logic`

Boolean logic, truth table, Karnaugh simplification.

In short: expression "A AND (B OR NOT C)", or variables with minterms and dont_care

Keys: dont_care, equals, expression, minterms, variables

```json
{"operation": "boolean_logic", "params": {"expression": "A AND B OR A AND NOT B OR NOT A AND C", "equals": "A OR C"}}
```
