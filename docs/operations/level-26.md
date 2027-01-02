# Level 26: electrical installations: cables, short circuit, protection, earthing; loads, power factor, motors, light, PV strings

[All the levels](README.md). Generated page.

## `electrical_installations`

### `voltage_drop`

Voltage drop along an electric cable, cable section.

In short: system three_phase or single_phase, voltage, current, length, section, material, cos_phi, limit_percent (smallest section)

Keys: cos_phi, current, length, limit_percent, material (copper|aluminium), reactance_per_m, section, system (three_phase|single_phase), voltage

```json
{"operation": "voltage_drop", "params": {"system": "single_phase", "current": 20, "length": [100, "ft"], "section": [2.081, "mm2"], "voltage": 120, "cos_phi": 1}}
```

### `short_circuit`

Short-circuit current of an electrical installation.

In short: voltage, network_power, transformer_power, transformer_uk (%), transformer_losses, length, section, pe_section, fault_time, insulation

Keys: c_factor, fault_time, insulation (pvc|xlpe), length, material (copper|aluminium), network_power, pe_section, reactance_per_m, section, transformer_losses, transformer_power, transformer_uk, voltage

```json
{"operation": "short_circuit", "params": {"voltage": 400, "transformer_power": 400000, "transformer_uk": 4, "length": 30, "section": 25}}
```

### `overload_protection`

Circuit breaker and cable protection from overload.

In short: design_current, rated_current, tabulated_iz (from the ampacity table, not included), ambient, insulation, grouping_factor

Keys: ambient, design_current, grouping_factor, i2_ratio, insulation (pvc|xlpe), other_factor, rated_current, reference_ambient, tabulated_iz

```json
{"operation": "overload_protection", "params": {"design_current": [13.04, "A"], "rated_current": 16, "tabulated_iz": 24, "ambient": [30, "C"]}}
```

### `earth_electrode`

Earth electrode resistance, grounding rod.

In short: electrode rod, hemisphere or plate, resistivity (ohm m), length, diameter, count, spacing, rcd_current

Keys: area, count, diameter, electrode (rod|hemisphere|plate), length, radius, rcd_current, resistivity, spacing, touch_limit

```json
{"operation": "earth_electrode", "params": {"electrode": "rod", "resistivity": 100, "length": 1.5, "diameter": 0.02, "count": 3, "spacing": 3, "rcd_current": 0.03}}
```

### `disconnection_tn`

Disconnection time, earth fault loop, TN and TT.

In short: voltage, rated_current, curve B, C or D, length, section, pe_section, source_impedance

Keys: c_factor, curve (B|C|D), length, material (copper|aluminium), pe_section, rated_current, section, source_impedance, voltage

```json
{"operation": "disconnection_tn", "params": {"voltage": 230, "rated_current": 16, "curve": "C", "length": 25, "section": 2.5, "pe_section": 2.5, "material": "copper"}}
```

### `cable_losses`

Energy lost in a cable, economic section.

In short: current, length, section, temperature, hours, price

Keys: current, hours, length, material (copper|aluminium), price, section, system (three_phase|single_phase|dc), temperature

```json
{"operation": "cable_losses", "params": {"current": [31.75, "A"], "length": 40, "section": 10, "hours": 500, "price": 0.25}}
```

### `cable_ampacity`

Ampacity of a copper or aluminium cable, cable section for a current, laying method, wires in conduit, grouping of cables.

In short: section (mm2) or current with breaker, method A1 to E, insulation pvc or xlpe, conductors 2 or 3, ambient, circuits: current a copper cable carries, smallest section

Keys: ambient, arrangement, breaker, circuits, conductors, current, insulation (pvc|xlpe|epr), material (copper|aluminium), method (A1|A2|B1|B2|C|D1|D2|E), section, soil_resistivity

```json
{"operation": "cable_ampacity", "params": {"material": "aluminium", "current": 80, "breaker": 80, "method": "D1"}}
```

### `breaker_selectivity`

Selectivity between two circuit breakers, coordination, breaking capacity.

In short: upstream and downstream {In, curve or Im, delay, I2t, Icu, Is}, fault_current: which breaker opens

Keys: downstream, fault_current, upstream

```json
{"operation": "breaker_selectivity", "params": {"upstream": {"In": 63, "curve": "C"}, "downstream": {"In": 16, "curve": "C", "Icu": 6000}, "fault_current": 2500}}
```

### `transformer_sizing`

Power transformer: size in kVA, losses, efficiency, voltage regulation, inrush current.

In short: S or load, V1, V2, uk, P_cu, P_0, cos_phi: losses, voltage drop, inrush, short circuit of a real transformer

Keys: P_0, P_cu, S, V1, V2, cos_phi, growth, hours, inrush, lagging (yes|no), load, phases, uk

```json
{"operation": "transformer_sizing", "params": {"S": [250, "kVA"], "V1": 20000, "V2": 400, "uk": 4, "P_cu": 3250, "P_0": 425, "load": [180, "kVA"], "cos_phi": 0.9, "hours": 4000}}
```

### `pv_dc_side`

Solar panel string fuses, dc cable, reverse current, dc switch.

In short: Isc, strings, fuse_max, V_oc_cold, length, I_mp, V_mp: string fuses, cable, switch of solar panels

Keys: I_mp, Isc, V_mp, V_oc_cold, drop_limit, fuse_max, length, section, strings

```json
{"operation": "pv_dc_side", "params": {"Isc": 13.9, "strings": 3, "fuse_max": 25, "V_oc_cold": 620, "length": 25, "V_mp": 500, "I_mp": 13}}
```

### `mains_filter`

EMC mains filter: common mode choke, X and Y capacitors, attenuation, leakage current.

In short: frequency, noise_cm, noise_dm, limit, margin, L_cm, L_dm: Cx, Cy, leakage, discharge resistor

Keys: C_x, C_y, L_cm, L_dm, attenuation_cm, attenuation_dm, discharge_time, frequency, leakage_max, limit, mains_frequency, margin, noise_cm, noise_dm, voltage

```json
{"operation": "mains_filter", "params": {"frequency": [180, "kHz"], "noise_cm": 108, "noise_dm": 101, "limit": 65, "margin": 3, "L_cm": [3, "mH"], "L_dm": [22.2, "uH"]}}
```

### `insulation_distance`

Creepage and clearance distance, spacing of high voltage tracks on a board.

In short: voltage, mains_voltage, overvoltage_category, pollution, material_group, insulation basic or reinforced: creepage, clearance, tracks

Keys: altitude, available_clearance, available_creepage, impulse, insulation (basic|reinforced), mains_voltage, material_group (I|II|III), overvoltage_category (I|II|III|IV), peak_voltage, pollution, voltage

```json
{"operation": "insulation_distance", "params": {"voltage": 250, "mains_voltage": 230, "available_creepage": [8, "mm"], "available_clearance": [6, "mm"]}}
```

## `electrical_loads`

### `demand_current`

Total current and power of the loads, simultaneity, meter.

In short: loads [{name, power, number, cos_phi, use, efficiency}], voltage, phases, diversity: current and breaker

Keys: breakers, diversity, growth, loads, phases, voltage

```json
{"operation": "demand_current", "params": {"loads": [{"name": "lathe", "power": 5500, "cos_phi": 0.8, "use": 0.75, "number": 2}, {"name": "lights", "power": 1200}], "diversity": 0.8}}
```

### `power_factor_correction`

Capacitor bank to correct the power factor.

In short: power, cos_phi, target_cos_phi, voltage, frequency, connection delta, star or single_phase, short_circuit_power

Keys: connection (delta|star|single_phase), cos_phi, frequency, power, short_circuit_power, target_cos_phi, voltage

```json
{"operation": "power_factor_correction", "params": {"power": 50000, "cos_phi": 0.7, "target_cos_phi": 0.95, "voltage": 400, "frequency": 50, "connection": "delta"}}
```

### `motor_starting`

Starting current of an electric motor, star-delta, voltage dip.

In short: power, voltage, current_ratio, method direct, star_delta, autotransformer or soft_starter, source_impedance, inertia

Keys: cos_phi, current_ratio, efficiency, inertia, load_torque_ratio, method (direct|star_delta|autotransformer|soft_starter), n, power, source_impedance, tap, torque_ratio, voltage

```json
{"operation": "motor_starting", "params": {"power": 15000, "method": "star_delta", "source_impedance": 0.05, "load_torque_ratio": 0.3, "inertia": 0.8, "n": [1460, "rpm"]}}
```

### `lighting_lumen`

Lighting of a room, number of luminaires, lux.

In short: illuminance, room_length, room_width, mounting_height, lumens_per_luminaire, utilisation_factor, maintenance_factor

Keys: illuminance, lumens_per_luminaire, luminaire_power, maintenance_factor, mounting_height, room_length, room_width, utilisation_factor

```json
{"operation": "lighting_lumen", "params": {"illuminance": 500, "room_length": 12, "room_width": 8, "lumens_per_luminaire": 4200, "mounting_height": 2}}
```

### `lightning_risk`

Lightning risk of a building.

In short: length, width, height, ground_flash_density, location_factor, tolerable_frequency

Keys: ground_flash_density, height, length, location_factor, tolerable_frequency, width

```json
{"operation": "lightning_risk", "params": {"length": 20, "width": 12, "height": 9, "ground_flash_density": 4, "location_factor": 0.5, "tolerable_frequency": 0.005}}
```

### `pv_string`

How many solar panels in a string: photovoltaic strings, panels in series and in parallel for each inverter, voltage at cold, MPPT limits.

In short: Voc, Vmp, Isc, beta_voc, tolerance (of the data sheet, 0.03), T_min, T_max, V_max, V_mppt_min, V_mppt_max, V_start, I_max, mppt_count, mppt_power, module_power: modules in series and in parallel

Keys: I_max, Isc, T_max, T_min, V_max, V_mppt_max, V_mppt_min, V_start, Vmp, Voc, alpha_isc, beta_vmp, beta_voc, inverter_power, module_power, mppt_count, mppt_power, power, pv_power_max, strings_per_mppt, tolerance

```json
{"operation": "pv_string", "params": {"Voc": 41.24, "Vmp": 34.8, "Isc": 14.35, "beta_voc": -0.0022, "beta_vmp": -0.0022, "tolerance": 0.03, "T_min": -10, "T_max": 70, "V_max": 500, "V_mppt_min": 120, "V_mppt_max": 450, "V_start": 160, "I_max": 16, "mppt_count": 2, "mppt_power": 4000, "pv_power_max": 8000, "module_power": 475}}
```

### `power_budget`

Power supply of a machine: sum of loads, fuses, wire size at low voltage, power supply size for a 3D printer.

In short: loads [{name, power or current, voltage, duty, peak, length}], voltage, margin: power supply, fuses and wires of a machine

Keys: drop_limit, length, loads, margin, simultaneity, voltage

```json
{"operation": "power_budget", "params": {"voltage": 24, "length": 0.8, "loads": [{"name": "bed", "power": 300, "duty": 0.6}, {"name": "hot end", "power": 50, "duty": 0.5}, {"name": "motors", "power": 60}, {"name": "fans", "current": 0.6}]}}
```

### `engine_starting`

Ignition coil energy, dwell, spark voltage; starter motor and battery cranking current.

In short: kind ignition (L, R, voltage, dwell or I_max, gap, p, T, n) or starter (displacement, n, R_battery): coil, spark, cranking current

Keys: I_max, L, R, R_battery, R_cable, T, cylinders, displacement, dwell, efficiency, fmep, gap, kind (ignition|starter), n, p, strokes, torque, voltage

```json
{"operation": "engine_starting", "params": {"kind": "ignition", "L": 0.004, "R": 0.6, "I_max": 8, "gap": [0.8, "mm"], "p": [12, "bar"], "T": [350, "C"], "n": [7000, "rpm"]}}
```

### `enclosure_cooling`

Electrical cabinet or electronics box temperature, fan flow, cooling unit.

In short: power, height, width, depth, place, T_out, T_in: closed box, fan or cooling unit

Keys: T_in, T_out, altitude, depth, filter_factor, height, k, place (free|wall|row_end|row_end_wall|row_middle|row_middle_wall), power, sun, width

```json
{"operation": "enclosure_cooling", "params": {"power": 300, "height": 2, "width": 0.8, "depth": 0.4, "T_out": [30, "C"], "T_in": [40, "C"]}}
```

### `inverter_drive`

Variable frequency drive, inverter for a motor, braking resistor, motor cable length.

In short: power, voltage, altitude, ambient, inertia, n1, stop_time, cycle_time, I_chopper, cable_length: drive size, braking resistor

Keys: I_chopper, V_chopper, altitude, ambient, cable_length, cos_phi, cycle_time, efficiency, friction_torque, inertia, motor_current, motor_efficiency, n1, n2, overload, power, stop_time, voltage

```json
{"operation": "inverter_drive", "params": {"power": [7.5, "kW"], "inertia": 0.6, "n1": [1450, "rpm"], "stop_time": 2, "cycle_time": 30, "I_chopper": 20, "cable_length": 30}}
```

### `harmonic_currents`

Harmonics, total harmonic distortion, neutral current, K factor, resonance with capacitors.

In short: current, spectrum {order: percent} or load, S_short_circuit, Q_capacitor: distortion, neutral, cable and transformer derating

Keys: Q_capacitor, S_short_circuit, ampacity, current, e, load, phases, q, spectrum

```json
{"operation": "harmonic_currents", "params": {"current": 100, "load": "led_and_computers"}}
```

### `genset_sizing`

Size of a generator to start a motor, voltage dip, altitude derating.

In short: loads (VA), motor_power, motor_method, altitude, ambient, dip_limit, S: generator for loads and a starting motor

Keys: S, altitude, ambient, aspiration (natural|turbo), dip_limit, loads, margin, motor_cos_phi, motor_efficiency, motor_method (direct|star_delta|soft_starter|inverter), motor_power, motor_ratio, nonlinear, xd

```json
{"operation": "genset_sizing", "params": {"loads": [6, "kVA"], "motor_power": 4000, "altitude": 600, "ambient": [35, "C"], "S": [40, "kVA"]}}
```
