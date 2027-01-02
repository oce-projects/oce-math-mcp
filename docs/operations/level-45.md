# Level 45: power electronics and circuit boards: converters, MOSFET, tracks, impedance, circuits, noise, filters, antennas

[All the levels](README.md). Generated page.

## `power_boards`

### `switching_converter`

Switching power supply, buck, boost: duty, inductor, capacitor.

In short: type buck, boost, buck_boost; V_in, V_out, I_out, f, ripple_ratio or L, ripple_voltage or C, esr: duty, inductor, capacitor, peaks

Keys: C, I_out, L, V_drop, V_in, V_out, efficiency, esr, f, ripple_ratio, ripple_voltage, type (buck|boost|buck_boost)

```json
{"operation": "switching_converter", "params": {"type": "buck", "V_in": 12, "V_out": 5, "I_out": 2, "f": 300000, "ripple_voltage": 0.03}}
```

### `mosfet_losses`

Losses and temperature of a MOSFET, conduction and switching.

In short: V, I, R_ds_on, duty, f, t_rise, t_fall, Q_g, V_gate, R_th, ambient: losses and junction temperature

Keys: C_oss, I, Q_g, Q_rr, R_ds_on, R_th, V, V_gate, ambient, duty, f, t_fall, t_rise

```json
{"operation": "mosfet_losses", "params": {"V": 12, "I": 2, "R_ds_on": 0.02, "duty": 0.42, "f": 300000, "t_rise": 1e-08, "t_fall": 1e-08, "Q_g": 1e-08, "V_gate": 5, "R_th": 50, "ambient": 40}}
```

### `pcb_track`

Printed circuit board track width for a current, via, heating.

In short: I, dT, layer outer or inner, thickness, width, length, via_drill: width, heating, drop, vias

Keys: I, ambient, board_thickness, dT, layer (outer|inner), length, plating, thickness, via_drill, width

```json
{"operation": "pcb_track", "params": {"I": 2, "dT": 10, "width": 0.001, "length": 0.05, "via_drill": 0.0003}}
```

### `track_impedance`

PCB microstrip and stripline impedance, track width for 50 ohm, differential pair for USB.

In short: type microstrip or stripline, height, eps_r, width or Z0, rise_time

Keys: Z0, Z_diff, eps_r, height, length, rise_time, spacing, thickness, type (microstrip|stripline), width

```json
{"operation": "track_impedance", "params": {"width": [0.3, "mm"], "height": [0.2, "mm"], "eps_r": 4.3, "Z_diff": 90}}
```

### `preferred_value`

Nearest standard value of a series E6 to E96 for resistors and capacitors, preferred numbers of Renard R5 to R40.

In short: value or ratio, series E6 to E96, R5 to R40

Keys: ratio, series (E6|E12|E24|E48|E96|R5|R10|R20|R40), value

```json
{"operation": "preferred_value", "params": {"value": 4870, "series": "E24"}}
```

### `circuit_solve`

Solve any linear electric circuit by nodes, voltages and currents.

In short: elements [{type R, C, L, V, I, opamp or vcvs, nodes, value, name}], ground "0", f: voltages and currents of any linear circuit

Keys: elements, f, ground, outputs

```json
{"operation": "circuit_solve", "params": {"elements": [{"type": "V", "name": "V1", "nodes": ["in", "0"], "value": 10}, {"type": "R", "nodes": ["in", "out"], "value": 1000}, {"type": "R", "nodes": ["out", "0"], "value": 2000}]}}
```

### `amplifier_noise`

Noise of an amplifier, signal to noise.

In short: R_source, R_feedback, R_ground, e_n (nV/sqrt(Hz)), i_n (pA/sqrt(Hz)), bandwidth, signal

Keys: R_feedback, R_ground, R_source, bandwidth, e_n, i_n, signal, temperature

```json
{"operation": "amplifier_noise", "params": {"R_source": 1000, "R_feedback": 9000, "R_ground": 1000, "e_n": 5, "i_n": 0.5, "bandwidth": 20000, "signal": 0.01}}
```

### `active_filter`

Active low-pass filter with operational amplifier, Sallen-Key.

In short: f_cut, Q, C or C_1 and C_2: Sallen-Key low-pass

Keys: C, C_1, C_2, Q, f_cut

```json
{"operation": "active_filter", "params": {"f_cut": 1000, "C": 1e-08}}
```

### `digital_line`

I2C pull-up resistor, crystal capacitors, UART baud error.

In short: mode i2c_pullup (V, bus_capacitance, rise_time), crystal (load_capacitance, stray_capacitance), uart (clock, baud)

Keys: V, V_low, baud, bus_capacitance, clock, divider, load_capacitance, mode (i2c_pullup|crystal|uart), rise_time, sink_current, stray_capacitance

```json
{"operation": "digital_line", "params": {"mode": "i2c_pullup", "V": 3.3, "bus_capacitance": 1e-10, "rise_time": 3e-07}}
```

### `antenna`

Antenna length, dipole, matching, SWR, frequency.

In short: f, velocity_factor, R and X of the antenna, Z0, power with distance: lengths, SWR, field

Keys: R, X, Z0, distance, f, gain_dbi, power, velocity_factor

```json
{"operation": "antenna", "params": {"f": 868000000.0, "R": 36, "X": 21, "power": 0.025, "distance": 10}}
```

### `strain_bridge`

Load cell and strain gauge bridge, converter counts.

In short: V_ex, gauge_factor and strain with bridge, or rated_output (mV/V); bits, V_ref, gain, capacity: counts of the converter

Keys: V_ex, V_ref, bits, bridge (quarter|half_bending|half_poisson|full_bending|full_poisson), capacity, gain, gauge_factor, poisson, rated_output, strain

```json
{"operation": "strain_bridge", "params": {"V_ex": 5, "gauge_factor": 2, "strain": 0.0005, "bridge": "full_bending"}}
```

### `stepper_driver`

Stepper motor driver overheating: TMC2209, A4988, DRV8825 overtemperature, lost steps, skipped microsteps, largest current, heat sink.

In short: driver A4988, DRV8825, TMC2209 or other (R_on), current (peak), voltage, R_th, T_room; holding_torque, load_torque, microsteps, T_motor: chip temperature, overtemperature shutdown and lost steps, safe current, lag

Keys: R_on, R_th, T_motor, T_room, T_shutdown, chop_frequency, current, driver, hold_share, holding_torque, idle_current, load_torque, margin, microsteps, rated_current, steps, switch_time, travel, voltage

```json
{"operation": "stepper_driver", "params": {"driver": "TMC2209", "current": 1.4, "voltage": 24, "R_th": 45, "T_room": [45, "C"], "holding_torque": 0.45, "load_torque": 0.1, "microsteps": 16, "rated_current": 2.0, "T_motor": [70, "C"], "travel": 0.04}}
```

## `electronic_parts`

### `sampling`

Sampling frequency, aliasing, resolution of a converter.

In short: fs, f, bits, full_scale, bandwidth, f_pass, attenuation_dB

Keys: attenuation_dB, bandwidth, bits, f, f_pass, fs, full_scale

```json
{"operation": "sampling", "params": {"fs": 1000.0, "f": [0.0, 120.0, 499.0, 500.0, 880.0, 1300.0, 2490.0], "bits": 16, "full_scale": 5.0, "bandwidth": 20.0}}
```

### `linear_regulator`

Linear voltage regulator, LDO: heat, junction temperature, dropout.

In short: V_in, V_out, I, R_th or R_junction, ambient, dropout: heat, chip temperature

Keys: I, I_q, R_junction, R_th, T_max, V_in, V_in_min, V_out, ambient, dropout, psrr_db, ripple

```json
{"operation": "linear_regulator", "params": {"V_in": 12, "V_out": 5, "I": 0.3, "R_th": 60}}
```

### `temperature_probe`

Pt100 and thermocouple: resistance or voltage to temperature, cold junction, wire error.

In short: sensor Pt100, Pt1000, K, J, T, N, E, R, S or B; R, emf_mV or T; T_cold, wires, wire_resistance, excitation, gain, V_ref: temperature and errors

Keys: R, T, T_cold, V_ref, bits, emf_mV, excitation, gain, self_heating, sensor, tolerance_class (AA|A|B|C), wire_resistance, wires

```json
{"operation": "temperature_probe", "params": {"sensor": "Pt100", "R": 119.4, "wires": 2, "wire_resistance": 0.3, "excitation": 0.001}}
```

### `current_shunt`

Current sensing with a shunt resistor: value, power, amplifier gain, error.

In short: I_max, V_max or R, V_adc, bits, offset, tolerance, I_check: shunt, heat, gain, error

Keys: I_check, I_max, R, V_adc, V_max, bidirectional (yes|no), bits, dT, drift, gain_error, offset, power_rating, tolerance

```json
{"operation": "current_shunt", "params": {"I_max": 20, "V_max": 0.05, "V_adc": 3.3, "offset": 0.0001, "I_check": 1}}
```

### `rectifier_filter`

Rectifier bridge with smoothing capacitor: ripple, capacitance, peak current, capacitor life.

In short: V_ac, I, C or ripple, f, life_rated: bridge rectifier with capacitor, peaks, life

Keys: C, I, R_source, T_ambient, T_rated, V_ac, V_diode, bridge (yes|no), f, life_rated, mains_tolerance, ripple, ripple_rated

```json
{"operation": "rectifier_filter", "params": {"V_ac": 18, "I": 2, "ripple": 3, "life_rated": [5000, "h"]}}
```

### `flyback_converter`

Flyback converter: turns ratio, primary inductance, transistor voltage.

In short: V_in_min, V_in_max, V_out, I_out, f: turns, inductance, voltages of an isolated converter

Keys: I_out, V_diode, V_in_max, V_in_min, V_out, V_reflected, V_spike, duty_max, efficiency, f, leakage, ripple_ratio, turns_ratio

```json
{"operation": "flyback_converter", "params": {"V_in_min": 120, "V_in_max": 375, "V_out": 12, "I_out": 2, "f": 65000, "V_reflected": 100, "leakage": [8, "uH"]}}
```

### `magnetic_core`

Inductor or transformer core: turns, air gap, saturation, core losses, skin depth.

In short: L, I_peak, I_rms, A_e, A_w, l_e, B_max, f, steinmetz: turns, gap, losses

Keys: A_e, A_w, B_max, I_peak, I_rms, J, L, V_e, dI, f, fill, l_e, mu_r, steinmetz, turn_length, turns

```json
{"operation": "magnetic_core", "params": {"L": [500, "uH"], "I_peak": 1.2, "I_rms": 0.5, "A_e": [52, "mm2"], "A_w": [80, "mm2"], "l_e": [58, "mm"], "f": 65000, "dI": 0.8, "steinmetz": [1.6, 1.4, 2.5], "V_e": [3000, "mm3"]}}
```

### `inductive_clamp`

Flyback diode or TVS of a relay or solenoid, release time; choice of a fuse, inrush I2t.

In short: kind coil (L, R, V, V_clamp, rate) or fuse (I_load, C, V, R_inrush): diode or clamp of a relay, fuse against inrush

Keys: C, I, I2t_fuse, I_load, L, R, R_inrush, V, V_clamp, ambient, clamp, kind (coil|fuse), rate

```json
{"operation": "inductive_clamp", "params": {"L": 0.1, "R": 48, "V": 24, "V_clamp": 36, "rate": 2}}
```

### `battery_runtime`

Battery autonomy, UPS run time, lithium or lead battery with a load.

In short: capacity or energy, voltage, load, chemistry, temperature, ageing, resistance, time_needed: running time

Keys: V_cutoff, ageing, capacity, chemistry (lithium|lifepo4|lead), efficiency, energy, load, peukert, rated_hours, resistance, temperature, time_needed, usable, voltage

```json
{"operation": "battery_runtime", "params": {"capacity": [20, "Ah"], "voltage": 25.6, "chemistry": "lifepo4", "load": 120, "temperature": [5, "C"], "resistance": 0.02, "time_needed": [2, "h"]}}
```

### `field_bus`

Industrial bus Modbus RS-485 CAN: cable length, cycle time, bus load.

In short: bus modbus_rtu, rs485 or can, baud, length, nodes, registers, messages: length, cycle time, load

Keys: baud, bus (modbus_rtu|rs485|can), extended (yes|no), length, messages, node_delay, nodes, polls, registers, sample_point, turnaround

```json
{"operation": "field_bus", "params": {"baud": 19200, "nodes": 8, "registers": 10, "length": 300}}
```

### `electromagnet`

Electromagnet pull force, lifting magnet, solenoid holding force, coil turns and wire.

In short: force or turns and current, pole_area of one pole, gap, core_length, voltage, turn_length, window_area: wire, turns, heat

Keys: B_max, ambient, coil_temperature, cooling_area, core_area, core_length, current, duty, fill, film_coefficient, force, gap, leakage, mu_r, pole_area, turn_length, turns, voltage, window_area

```json
{"operation": "electromagnet", "params": {"force": 300, "pole_area": [4, "cm2"], "gap": [0.1, "mm"], "core_length": 0.15, "voltage": 24, "turn_length": 0.1, "window_area": [4, "cm2"], "cooling_area": [100, "cm2"]}}
```

### `audio_amplifier`

Audio power amplifier, class AB output stage: supply voltage, watts into a loudspeaker, heat sink.

In short: power or rail, load, supply split, single or bridge, channels, dropout, input_level, R_jc, T_j: supply voltage, heat, heat sink, gain

Keys: R_cs, R_jc, T_j, ambient, channels, dropout, idle_current, input_level, load, mains_rise, packages, power, rail, regulation, supply (split|single|bridge)

```json
{"operation": "audio_amplifier", "params": {"power": 40, "load": 4, "input_level": 1, "ambient": [40, "C"]}}
```
