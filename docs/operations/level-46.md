# Level 46: piston engines: power, pressure, balance, valves; two-stroke ports, piston, rod, crankshaft, head, cooling

[All the levels](README.md). Generated page.

## `piston_engines`

### `engine_power`

Piston engine: displacement, power, torque, mean pressure, fuel consumption.

In short: bore, stroke, cylinders, strokes, n and one of bmep, power, torque or volumetric_efficiency with afr and brake_efficiency: power, torque, consumption

Keys: afr, air_density, bmep, bore, brake_efficiency, compression_ratio, cylinders, lhv, n, power, stroke, strokes, torque, volumetric_efficiency

```json
{"operation": "engine_power", "params": {"bore": 0.039, "stroke": 0.0414, "n": [7500, "rpm"], "volumetric_efficiency": 0.8, "brake_efficiency": 0.24, "compression_ratio": 10}}
```

### `cylinder_pressure`

Pressure in the engine cylinder degree by degree, combustion, peak pressure.

In short: bore, stroke, rod, compression_ratio, n, ignition_deg (-20), duration_deg (50), afr, heat_loss: pressure curve, peak, indicated mean pressure

Keys: T_intake, T_wall, afr, bore, combustion_efficiency, compression_ratio, duration_deg, gamma, gas_constant, heat_loss (yes|no), ignition_deg, lhv, n, p_intake, points, rod, stroke, wiebe_a, wiebe_m

```json
{"operation": "cylinder_pressure", "params": {"bore": 0.039, "stroke": 0.0414, "rod": 0.078, "n": [7500, "rpm"], "compression_ratio": 10}}
```

### `crank_torque`

Torque of the crank from gas and inertia, flywheel inertia, irregularity.

In short: bore, stroke, rod, n, curve [[deg, Pa], ...] of cylinder_pressure, reciprocating_mass, cylinders, speed_fluctuation: torque, rod force, flywheel

Keys: bore, curve, cylinders, firing_angles, n, p_crankcase, reciprocating_mass, rod, speed_fluctuation, stroke

```json
{"operation": "crank_torque", "params": {"bore": 0.039, "stroke": 0.0414, "rod": 0.078, "n": [7500, "rpm"], "curve": [[-180, 95000], [-90, 150000], [-30, 900000], [0, 2900000], [12, 4300000], [30, 2700000], [60, 1000000], [120, 400000], [180, 280000]], "reciprocating_mass": 0.11, "speed_fluctuation": 0.05}}
```

### `engine_balance`

Vibration and balance of a piston engine, first and second order, counterweight.

In short: stroke, rod, n, reciprocating_mass, crank_angles [0, 180, ...], cylinder_spacing, balance_share: shaking forces and couples

Keys: balance_share, crank_angles, cylinder_spacing, n, reciprocating_mass, rod, stroke

```json
{"operation": "engine_balance", "params": {"stroke": 0.0414, "rod": 0.078, "n": [7500, "rpm"], "reciprocating_mass": 0.11, "balance_share": 0.5}}
```

### `valve_train`

Valves, camshaft lift, timing and valve spring of an engine.

In short: lift, duration_deg or open_btdc and close_abdc, n, valve_diameter, moving_mass, spring_rate, bore, stroke: passage, acceleration, valve float

Keys: bore, close_abdc, duration_deg, exhaust_close_atdc, exhaust_open_bbdc, flow_coefficient, lift, moving_mass, n, open_btdc, seat_deg, spring_preload, spring_rate, stem_diameter, stroke, valve_diameter

```json
{"operation": "valve_train", "params": {"lift": 0.005, "open_btdc": 10, "close_abdc": 40, "exhaust_close_atdc": 10, "n": [7500, "rpm"], "valve_diameter": 0.019, "moving_mass": 0.04, "spring_rate": 15000, "spring_preload": 90, "bore": 0.039, "stroke": 0.0414}}
```

### `engine_layout`

Do the parts of an engine fit: deck height, squish, piston to valve and counterweight clearance, compression ratio.

In short: rod, compression_height, deck_height, skirt_below_pin, counterweight_radius, chamber_volume, valve lifts and timing: do the parts fit

Keys: bore, chamber_volume, clearance_min, close_abdc, compression_height, counterweight_radius, deck_height, exhaust_close_atdc, exhaust_lift, exhaust_open_bbdc, gasket, gasket_bore, intake_lift, open_btdc, piston_volume, pocket, rod, skirt_below_pin, stroke, valve_angle_deg, valve_recess

```json
{"operation": "engine_layout", "params": {"bore": 0.07, "stroke": 0.055, "rod": 0.095, "compression_height": 0.03, "deck_height": 0.1527, "gasket": 0.001, "skirt_below_pin": 0.02, "counterweight_radius": 0.038, "chamber_volume": [22, "cm3"], "intake_lift": 0.007, "open_btdc": 10, "close_abdc": 40, "exhaust_lift": 0.0065, "exhaust_open_bbdc": 45, "exhaust_close_atdc": 10, "pocket": 0.0015}}
```

### `torsional_vibration`

Torsional vibration of a crankshaft or shaft with discs, critical speeds.

In short: inertias, stiffness or d and L, n_max: critical speeds

Keys: G, L, d, inertias, margin, n_max, n_min, orders, stiffness, strokes (4|2)

```json
{"operation": "torsional_vibration", "params": {"inertias": [0.09, 0.004, 0.002], "d": [0.0255, 0.0255], "L": [0.06, 0.12], "n_max": [4000, "rpm"]}}
```

### `engine_oil`

Oil pump and lubrication circuit of an engine: flow, displacement, heat.

In short: power, n, bearings: oil pump

Keys: T_rise, bearings, clearance, cp, d, eccentricity, efficiency, land, margin, mu, n, oil_share, power, pressure, pump_efficiency, pump_ratio, rho

```json
{"operation": "engine_oil", "params": {"power": 4760, "n": [3600, "rpm"], "bearings": 3, "d": 0.0255, "land": 0.009, "clearance": [0.03, "mm"], "mu": 0.01}}
```

### `turbocharger`

Turbocharger matching: boost pressure, compressor flow, intercooler, turbine.

In short: power, displacement, n, ve, lambda, T_in, eta_compressor, intercooler, T_exhaust: boost, air flow, turbine

Keys: T_charge, T_exhaust, T_in, afr, bsfc, coolant, displacement, eta_compressor, eta_mechanical, eta_turbine, intercooler, intercooler_drop, lambda, n, p_exhaust_back, p_in, power, strokes, ve

```json
{"operation": "turbocharger", "params": {"power": [110, "kW"], "displacement": [1400, "cm3"], "n": [5500, "rpm"]}}
```

## `engine_design`

### `two_stroke_ports`

Two-stroke engine ports: transfer, exhaust and intake timing, height, width, time-area.

In short: bore, stroke, rod, n and for exhaust, transfer and intake the opening (exhaust_deg, transfer_deg, intake_deg) or the height, and the width; intake_type, chamber_volume: heights of the ports from the crank angles, time-area against the usual values, width needed, blowdown, trapped compression

Keys: bore, chamber_volume, exhaust_deg, exhaust_height, exhaust_width, intake_deg, intake_height, intake_type (piston|rotary|reed), intake_width, n, rod, shape, stroke, transfer_deg, transfer_height, transfer_width

```json
{"operation": "two_stroke_ports", "params": {"bore": [54, "mm"], "stroke": [54.5, "mm"], "rod": [105, "mm"], "n": [9000, "rpm"], "exhaust_deg": 180, "transfer_deg": 126, "intake_deg": 150, "exhaust_width": [36, "mm"], "transfer_width": [70, "mm"], "intake_width": [36, "mm"], "chamber_volume": [10, "cm3"]}}
```

### `crankcase_pump`

Two-stroke crankcase compression, primary compression ratio, reed valve.

In short: volume or ratio, n, transfer_area: primary compression, reeds

Keys: bore, delivery_ratio, n, ratio, reed_velocity, stroke, transfer_area, transfer_deg, volume

```json
{"operation": "crankcase_pump", "params": {"bore": [54, "mm"], "stroke": [54.5, "mm"], "ratio": 1.45, "n": [9000, "rpm"], "transfer_area": [8, "cm2"]}}
```

### `expansion_chamber`

Two-stroke tuned exhaust, expansion chamber: lengths, diffuser, baffle cone.

In short: exhaust_deg, n, inlet_diameter or port_area: every length and diameter of the tuned exhaust

Keys: area_ratio, baffle_deg, diffuser_deg, exhaust_deg, header_factor, inlet_diameter, n, port_area, stinger_factor, wave_speed

```json
{"operation": "expansion_chamber", "params": {"exhaust_deg": 180, "n": [9000, "rpm"], "inlet_diameter": [38, "mm"]}}
```

### `piston_design`

Piston: crown thickness, skirt, play in the cylinder.

In short: bore, p, material, heat: crown, skirt, play when cold

Keys: T_cylinder, T_piston, bore, expansion_cylinder, expansion_piston, force_ratio, heat, material (aluminium|cast_iron|steel), p, rod, running_clearance, side_pressure, stress, stroke

```json
{"operation": "piston_design", "params": {"bore": [54, "mm"], "p": [60, "bar"], "material": "aluminium"}}
```

### `piston_pin`

Piston pin, gudgeon pin, wrist pin: diameter, stress.

In short: p with bore, or force; d: size, stress

Keys: bearing_pressure, bore, d, d_i, force, length, p, ratio, small_end, stress

```json
{"operation": "piston_pin", "params": {"bore": [54, "mm"], "p": [60, "bar"]}}
```

### `piston_rings`

Piston rings: section and end gap.

In short: bore: section, end gap

Keys: T_cylinder, T_ring, bore, expansion, gap_hot, rings, stress, wall_pressure

```json
{"operation": "piston_rings", "params": {"bore": [54, "mm"], "rings": 2}}
```

### `connecting_rod`

Connecting rod of an engine: section, buckling, fatigue, big end bolts.

In short: p with bore, stroke, rod, n, reciprocating_mass: I-section, buckling, fatigue, bolts

Keys: I, area, bolt_stress, bolts, bore, fatigue_limit, force, kf, n, p, rankine, reciprocating_mass, rho, rod, safety, stroke, t, ultimate_stress, yield_stress

```json
{"operation": "connecting_rod", "params": {"bore": [54, "mm"], "p": [60, "bar"], "stroke": [54.5, "mm"], "rod": [105, "mm"], "n": [9000, "rpm"], "reciprocating_mass": 0.18}}
```

### `crankshaft`

Crankshaft of an engine: crank pin, webs, main journals, stresses.

In short: p with bore, stroke, rod, span, p_torque at angle_deg: pin, webs, journals, stresses

Keys: angle_deg, bearing_pressure, bending_stress, bore, flywheel_moment, force, journal_d, p, p_torque, pin_d, pin_length, rod, shear_stress, span, stroke, web_t, web_w

```json
{"operation": "crankshaft", "params": {"bore": [54, "mm"], "p": [60, "bar"], "stroke": [54.5, "mm"], "rod": [105, "mm"], "span": [70, "mm"], "p_torque": [30, "bar"], "angle_deg": 30, "bending_stress": [250, "MPa"], "shear_stress": [120, "MPa"], "bearing_pressure": [40, "MPa"], "web_t": [16, "mm"], "web_w": [40, "mm"]}}
```

### `flywheel_size`

Flywheel of an engine or press: diameter, mass, burst speed.

In short: inertia, or energy_swing with fluctuation; n, D: width, mass, burst speed

Keys: D, D_i, energy_swing, fluctuation, inertia, n, poisson, rho, stress, width

```json
{"operation": "flywheel_size", "params": {"energy_swing": 386, "fluctuation": 0.02, "n": [3000, "rpm"], "D": 0.3}}
```

### `cylinder_head`

Cylinder head: thickness, studs, gasket clamping force, warping when hot.

In short: bore, p, studs: thickness, studs

Keys: T_block, T_difference, T_head, bore, expansion_block, expansion_head, gasket_d, gasket_m, gasket_width, gasket_y, head_height, head_length, head_stress, p, preload_share, stud_stress, studs, wall_stress, wear

```json
{"operation": "cylinder_head", "params": {"bore": [80, "mm"], "p": [80, "bar"], "studs": 6, "stud_stress": [250, "MPa"], "gasket_width": [6, "mm"], "gasket_y": [25, "MPa"], "gasket_m": 3, "T_head": [180, "C"], "T_block": [95, "C"], "head_length": 0.12, "head_height": 0.05, "T_difference": 60}}
```

### `engine_cooling`

Cooling of an engine: water flow, radiator, air fins.

In short: power, efficiency, type water or air: coolant, radiator, fins. Power and pressure come from the drawer piston_engines

Keys: T_air, T_wall, air_speed, cp, dT, dT_radiator, efficiency, fin_efficiency, h, heat_share, power, radiator_U, rho, type (water|air)

```json
{"operation": "engine_cooling", "params": {"power": 5000, "efficiency": 0.25, "type": "air", "air_speed": 10}}
```

### `fuel_injector`

Petrol injector size, injection time, duty cycle, fuel pump flow.

In short: power, bsfc (g/kWh), injectors, n, duty, dp, flow_rated: injector size, pulse, fuel pump

Keys: bsfc, dead_time, discharge, dp, dp_rated, duty, flow_rated, injectors, n, power, return_share, rho, strokes

```json
{"operation": "fuel_injector", "params": {"power": [60, "kW"], "injectors": 4, "n": [6000, "rpm"]}}
```

## `engine_mixture`

### `fuel_mixture`

Air fuel ratio, lambda, exhaust gas, efficiency of a boiler, condensing boiler dew point.

In short: atoms C, H, O of the fuel, lambda or dry_o2, exhaust_temperature with lhv: air needed, exhaust gas, flue loss

Keys: C, H, O, ambient, dry_o2, exhaust_temperature, lambda, lhv, p

```json
{"operation": "fuel_mixture", "params": {"C": 1, "H": 4, "lambda": 1.25, "lhv": [50, "MJ/kg"], "exhaust_temperature": [45, "C"]}}
```

### `carburettor_jets`

Carburettor main jet and venturi size, altitude.

In short: displacement, n, strokes, venturi, afr, signal_gain, T_air, p_air: main jet, air speed

Keys: T_air, afr, air_flow, air_speed, displacement, jet_coefficient, lift, n, p_air, pressure_drop, pulse, rho_fuel, signal_gain, strokes, ve, venturi, venturi_coefficient

```json
{"operation": "carburettor_jets", "params": {"displacement": [125, "cm3"], "n": [8000, "rpm"], "venturi": [22, "mm"]}}
```

### `pipe_tuning`

Length of intake and exhaust pipe of an engine, tuning.

In short: kind exhaust, intake_wave or intake_helmholtz; n or length: tuned length or speed

Keys: area, delta_deg, exhaust_open_deg, gamma, gas_temperature, harmonic, kind (exhaust|intake_wave|intake_helmholtz), length, n, volume

```json
{"operation": "pipe_tuning", "params": {"kind": "exhaust", "n": [7500, "rpm"], "exhaust_open_deg": 50}}
```

### `knock_margin`

Engine knock, detonation, octane number needed.

In short: curve, octane, n

Keys: T_intake, curve, duration_deg, gamma, ignition_deg, n, octane

```json
{"operation": "knock_margin", "params": {"curve": [[-180, 95000.0], [-174, 95000.0], [-168, 95000.0], [-162, 95000.0], [-156, 95000.0], [-150, 95000.0], [-144, 95000.0], [-138, 95000.0], [-132, 95000.0], [-126, 95000.0], [-120, 95000.0], [-114, 95010.0], [-108, 95030.0], [-102, 95080.0], [-96, 95200.0], [-90, 95450.0], [-84, 96000.0], [-78, 97110.0], [-72, 99250.0], [-66, 103200.0], [-60, 110400.0], [-54, 122900.0], [-48, 144600.0], [-42, 182400.0], [-36, 249100.0], [-30, 368400.0], [-24, 582100.0], [-18, 954100.0], [-12, 1551000.0], [-6, 2369000.0], [0, 3224000.0], [6, 3744000.0], [12, 3632000.0], [18, 2956000.0], [24, 2079000.0], [30, 1325000.0], [36, 808000.0], [42, 496900.0], [48, 320700.0], [54, 222500.0], [60, 167400.0], [66, 136000.0], [72, 117900.0], [78, 107500.0], [84, 101600.0], [90, 98380.0], [96, 96650.0], [102, 95770.0], [108, 95340.0], [114, 95150.0], [120, 95060.0], [126, 95020.0], [132, 95010.0], [138, 95000.0], [144, 95000.0], [150, 95000.0], [156, 95000.0], [162, 95000.0], [168, 95000.0], [174, 95000.0], [180, 95000.0]], "octane": 95, "n": [3600, "rpm"]}}
```
