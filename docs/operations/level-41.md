# Level 41: shared by many projects: operating point, duty cycle, heating, motor choice, costs; bolts, welds, pins, springs, slings

[All the levels](README.md). Generated page.

## `design_common`

### `operating_point`

Working point where two curves cross, pump and pipe, motor and load.

In short: where curve_1 and curve_2 meet (pump and pipes, motor and load): points [[x, y], ...] or coefficients [a0, a1, a2]; x_min, x_max

Keys: curve_1, curve_2, x_max, x_min

```json
{"operation": "operating_point", "params": {"curve_1": {"points": [[0, 40], [2, 36], [4, 25]]}, "curve_2": {"coefficients": [10, 0, 1.2]}}}
```

### `duty_cycle`

Mean and rms value of a load that changes with time, average current.

In short: segments [[value, time], ...]: mean, rms, equivalent of order exponent (3), peak; capacity (Ah with currents in A) gives the hours, life_target the capacity needed

Keys: capacity, exponent, life_target, segments, usable_fraction

```json
{"operation": "duty_cycle", "params": {"segments": [[0.08, 2], [1e-05, 598]], "capacity": 2.6, "usable_fraction": 0.8, "life_target": 8760}}
```

### `load_combinations`

Combination of loads with safety factors, Eurocode.

In short: permanent and variable [{value, psi0, psi1, psi2}]: ultimate, characteristic, frequent, quasi-permanent; gamma_g 1.35, gamma_q 1.5

Keys: accidental, gamma_g, gamma_g_favourable, gamma_q, permanent, variable

```json
{"operation": "load_combinations", "params": {"permanent": 12, "variable": [{"value": 8, "psi0": 0.7, "psi1": 0.5, "psi2": 0.3}, {"value": 3, "psi0": 0.5, "psi1": 0.2, "psi2": 0}], "accidental": 5}}
```

### `part_cost`

Cost of a machined or printed part, price.

In short: cost and price of a part: cycle_time, setup_time, lot, machine_rate and operator_rate per hour, material_mass, material_price, scrap_rate, margin

Keys: cycle_time, extra_cost, lot, machine_rate, margin, material_mass, material_price, operator_rate, operator_share, scrap_rate, setup_time, tool_cost

```json
{"operation": "part_cost", "params": {"cycle_time": [4, "min"], "setup_time": [1, "h"], "lot": 50, "machine_rate": 45, "operator_rate": 28, "operator_share": 0.5, "material_mass": 0.8, "material_price": 3.2, "scrap_rate": 0.03, "margin": 0.2}}
```

### `thermal_rise`

Temperature rise of a machine with time, duty S1 S2 S3.

In short: heating of a motor or an oil bath: power lost, resistance (K/W), capacity (J/K), time, ambient (C), on_time and off_time, limit (C)

Keys: ambient, capacity, limit, off_time, on_time, power, resistance, time

```json
{"operation": "thermal_rise", "params": {"power": 60, "resistance": 1.2, "capacity": 900, "time": [10, "min"], "on_time": 120, "off_time": 240, "limit": 80}}
```

### `stiffness_chain`

Stiffness of parts in series, total deflection.

In short: stiffnesses {name: N/m} in series, springs_parallel; force, mass: which part gives way

Keys: force, mass, springs_parallel, stiffnesses

```json
{"operation": "stiffness_chain", "params": {"stiffnesses": {"screw": [80, "N/um"], "bearing": [120, "N/um"], "frame": [50, "N/um"]}, "springs_parallel": {"a": 20000000.0, "b": 20000000.0}, "force": 300, "mass": 25}}
```

### `motor_selection`

Choose an electric motor for a hoist, axis or cycle: rms torque, inertia, peak.

In short: segments [{time, speed_start, speed_end (rad/s), torque}] at the load, load_inertia, motor_inertia, ratio, efficiency; rated_torque, peak_torque, max_speed to check

Keys: efficiency, load_inertia, max_speed, motor_inertia, peak_torque, rated_torque, ratio, segments

```json
{"operation": "motor_selection", "params": {"segments": [{"time": 0.2, "speed_start": 0, "speed_end": 30, "torque": 2}, {"time": 0.5, "speed_start": 30, "speed_end": 30, "torque": 2}, {"time": 0.2, "speed_start": 30, "speed_end": 0, "torque": 2}], "load_inertia": 0.02, "motor_inertia": 0.0003, "ratio": 5, "efficiency": 0.9, "rated_torque": 1.2, "peak_torque": 3.5, "max_speed": 300}}
```

### `cost_estimate`

Estimate of a job: items, contingency, VAT.

In short: items [[description, quantity, unit price], ...], contingency, overhead and vat as shares. For machines with exchangeable heads (D180): shaft_guide: force, span, d, bushing_spacing, C, ends: bending, tilt and life of round shafts with ball bushings

Keys: contingency, items, overhead, vat

```json
{"operation": "cost_estimate", "params": {"items": [["plaster", 120, 18.5], ["windows", 6, 650]], "contingency": 0.1, "overhead": 0.05, "vat": 0.1}}
```

### `shaft_guide`

Round shafts with linear ball bushings: deflection, misalignment, load and life of an axis.

In short: force, span, d, bushing_spacing, C, ends: bending, tilt and life of round shafts with ball bushings

Keys: C, E, bushing_spacing, bushings_per_shaft, d, distance, ends (supported|clamped), force, limit, load_factor, offset, reference_km, rho, shaft_spacing, shafts, span, tilt_limit_deg

```json
{"operation": "shaft_guide", "params": {"force": 40, "span": [390, "mm"], "d": [14, "mm"], "bushing_spacing": [60, "mm"], "C": 780, "limit": [0.05, "mm"]}}
```

### `kinematic_coupling`

Exchangeable tool head, quick change plate: kinematic coupling with three balls, preload, contact pressure.

In short: ball_d, radius, force, arm, pull, preload: head mounted on three balls and grooves

Keys: E, arm, ball_d, force, nu, preload, pull, radius, safety, torque, yield_stress

```json
{"operation": "kinematic_coupling", "params": {"ball_d": [12, "mm"], "radius": [35, "mm"], "force": 30, "arm": [60, "mm"]}}
```

### `gripper_force`

Gripper or suction cup of a robot: clamping force to hold a part.

In short: mass, acceleration, friction, jaws, or kind vacuum with cups

Keys: acceleration, cups, friction, jaws, kind (friction|vacuum), mass, offset, pad_area, pad_length, safety, surface (horizontal|vertical), vacuum

```json
{"operation": "gripper_force", "params": {"mass": 0.5, "acceleration": 5, "friction": 0.3, "pad_area": [200, "mm2"]}}
```

### `stepper_heat`

Temperature of a stepper motor, copper losses, largest current.

In short: current (peak), resistance, size NEMA17 or NEMA23 with length, or R_th: temperature

Keys: R_th, T_limit, T_room, area, current, h, hold_share, length, phases, resistance, size (NEMA14|NEMA17|NEMA23|NEMA34)

```json
{"operation": "stepper_heat", "params": {"current": 2.8, "resistance": 1.1, "size": "NEMA23", "length": [76, "mm"]}}
```

## `eng_machine_design`

### `bolt_joint`

Bolt, screw: tightening torque, preload, stress of a bolted joint.

In short: size, grade, mu_thread, mu_head or K, P, Fv, Ft: preload, torque, tension, shear, slip

Keys: D_km, Ft, Fv, K, P, countersunk, d, gamma_M2, gamma_M3, grade, ks, mu_head, mu_slip, mu_thread, shear_planes, size, threads_in_shear

```json
{"operation": "bolt_joint", "params": {"d": [10, "mm"], "P": [1.25, "mm"], "grade": "8.8", "countersunk": true}}
```

### `weld_fillet`

Fillet weld between plates: throat, stress, length.

In short: a or z, L, F, steel, fu: stress of a fillet weld

Keys: F, L, a, beta_w, fu, gamma_M2, sigma_perp, steel (S235|S275|S355|S420|S460), t, tau_par, tau_perp, z

```json
{"operation": "weld_fillet", "params": {"a": [4, "mm"], "steel": "S275", "t": [50, "mm"], "sigma_perp": 0, "tau_perp": 0, "tau_par": 222800000.0}}
```

### `spring_helical`

Compression spring, helical spring: stiffness, stress, solid length, fatigue, tension spring with hooks.

In short: d, D, Na, G, F, L0, ends: rate, stress, solid length; F_min, F_max, R_m (fatigue), F_initial (tension spring), rho, excitation

Keys: D, D_o, F, F_initial, F_max, F_min, G, L0, Na, R_m, d, deflection, ends (plain|plain_ground|squared|squared_ground), excitation, peened, rho

```json
{"operation": "spring_helical", "params": {"d": [4, "mm"], "D": [30, "mm"], "Na": 8, "G": [81.5, "GPa"], "F_min": 100, "F_max": 400, "R_m": [1700, "MPa"], "rho": 7850, "excitation": 25}}
```

### `key_joint`

Parallel key DIN 6885 size for a shaft diameter, keyway, length and pressure; spline.

In short: kind key (d, T; b and h from DIN 6885 when missing, l) or spline (teeth, contact_height): size, pressure, shear, length. Shafts and bearings are in bearings_drives; gears, belts and chains in gears_belts; cutting in machine_tools

Keys: T, b, contact_height, d, h, kind (key|spline), l, load_share, p_allow, tau_allow, teeth

```json
{"operation": "key_joint", "params": {"d": [19, "mm"], "T": 10}}
```

### `bolted_joint`

Bolted joint preload VDI 2230: load factor, embedding, clamping force left, fatigue of the bolt.

In short: size, grade, clamp_length, load_max, load_min, clamp_force or shear_force with mu_slip, tightening_factor, embedding: preload, torque, fatigue (VDI 2230)

Keys: E_bolt, E_parts, P, clamp_force, clamp_length, d, embedding, grade (4.6|4.8|5.6|5.8|6.8|8.8|10.9|12.9), head_d, hole_d, load_introduction, load_max, load_min, mu_head, mu_slip, mu_thread, outer_d, preload, pressure_limit, shank_length, shear_force, size, tapped (yes|no), tightening_factor, use

```json
{"operation": "bolted_joint", "params": {"size": "M12", "grade": "10.9", "clamp_length": [40, "mm"], "load_max": 15000, "load_min": 0, "clamp_force": 5000}}
```

### `bolt_group`

Group of bolts with eccentric load, bracket, plate, force on each bolt.

In short: bolts [[x, y], ...], Fx, Fy, Fz, point x, y, z, Mx, My, Mz: force on every bolt

Keys: Fx, Fy, Fz, Mx, My, Mz, bolts, shear_resistance, tension_resistance, x, y, z

```json
{"operation": "bolt_group", "params": {"bolts": [[0, 0], [0.08, 0], [0, 0.1], [0.08, 0.1]], "Fy": -10000, "x": 0.3, "shear_resistance": 38000}}
```

### `weld_group`

Group of fillet welds with eccentric load, bending and twisting moment, throat.

In short: welds [[x1, y1, x2, y2], ...], a, load as bolt_group, steel: worst stress, throat needed

Keys: Fx, Fy, Fz, Mx, My, Mz, a, beta_w, fu, gamma_M2, steel (S235|S275|S355|S420|S460), welds, x, y, z

```json
{"operation": "weld_group", "params": {"welds": [[0, 0, 0, 0.1], [0.08, 0, 0.08, 0.1]], "a": 0.004, "Fy": -5000, "x": 0.2, "steel": "S235"}}
```

### `pin_joint`

Clevis pin, hinge pin: shear, bearing pressure, bending, diameter.

In short: F, t_middle, t_outer, gap, d, fy_pin, fu_pin, fy_plate, planes: shear, bearing, bending of a pin

Keys: F, d, fu_pin, fy_pin, fy_plate, gamma_M0, gamma_M2, gap, hole_d, planes, replaceable (yes|no), t_middle, t_outer

```json
{"operation": "pin_joint", "params": {"F": 50000, "t_middle": [20, "mm"], "t_outer": [12, "mm"], "gap": [1, "mm"], "d": [24, "mm"], "fy_pin": [640, "MPa"], "fu_pin": [800, "MPa"], "fy_plate": [235, "MPa"]}}
```

### `disc_spring`

Disc spring, Belleville washer, cone spring stack.

In short: D_o, D_i, t, h0, deflection or F, parallel, series: force, stiffness, stress

Keys: D_i, D_o, E, F, deflection, friction, h0, nu, parallel, series, stress_limit, t

```json
{"operation": "disc_spring", "params": {"D_o": [50, "mm"], "D_i": [25.4, "mm"], "t": [3, "mm"], "h0": [1.1, "mm"], "deflection": [0.825, "mm"]}}
```

### `torsion_spring`

Torsion spring of wire, leaf spring: stiffness, angle, stress.

In short: kind helical (d, D, N, torque or angle_deg, arms) or leaf (L, b, t, leaves, F): rate, stress

Keys: D, E, F, L, N, angle_deg, arm_1, arm_2, b, d, full_leaves, kind (helical|leaf), leaves, stress_limit, t, torque

```json
{"operation": "torsion_spring", "params": {"d": [3, "mm"], "D": [25, "mm"], "N": 6, "torque": 2}}
```

### `sling_load`

Lifting sling, chain or rope with legs at an angle, shackle, working load limit.

In short: mass, legs, angle_deg from the vertical or leg_length with spread, hitch, wll: force in a sling

Keys: angle_deg, dynamic, hitch (straight|choke|basket), leg_length, legs, mass, offset, spread, wll

```json
{"operation": "sling_load", "params": {"mass": 2000, "legs": 4, "angle_deg": 45, "wll": 2000}}
```

### `crane_tipping`

Stability of a mobile crane, jib crane or engine hoist: tipping load, counterweight, outrigger reactions.

In short: parts [[mass, x], ...], load, radius, front and back supports, counterweight_x, tip_height, slope_deg, wind_force: tipping load, rated load, reactions

Keys: back, counterweight_x, front, load, pad_area, parts, radius, rated_share, slope_deg, tip_height, wind_force, wind_height

```json
{"operation": "crane_tipping", "params": {"parts": [[400, -0.7], [60, 0.8]], "load": 300, "radius": 1.8, "front": 0.9, "back": 0.9, "counterweight_x": -1.0, "pad_area": [400, "cm2"]}}
```
