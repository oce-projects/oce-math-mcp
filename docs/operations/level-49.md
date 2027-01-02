# Level 49: reliability and production: MTBF, redundancy, spares, lots, OEE, backups; gear units, belts and chains, design rules

[All the levels](README.md). Generated page.

## `reliability_production`

### `component_reliability`

Reliability of a component, MTBF, Weibull, failure rate.

In short: mtbf or shape and scale (Weibull), time, target; or a test: hours, failures, confidence

Keys: confidence, failures, hours, mtbf, scale, shape, target, time, units

```json
{"operation": "component_reliability", "params": {"mtbf": 50000, "time": 8760, "target": 0.9}}
```

### `system_reliability`

Reliability of a system with redundancy, series and parallel.

In short: block {"series": [0.99, {"parallel": [0.9, 0.9]}, {"k": 2, "of": [...]}]}, common_cause

Keys: block, common_cause

```json
{"operation": "system_reliability", "params": {"block": {"series": [0.99, {"parallel": [0.9, 0.9]}, {"k": 2, "of": [0.95, 0.95, 0.95]}]}, "common_cause": 0.001}}
```

### `availability`

Availability of a machine, downtime.

In short: mtbf, mttr, logistic_delay, preventive_hours, target: downtime a year, copies needed

Keys: logistic_delay, mtbf, mttr, period, preventive_hours, target

```json
{"operation": "availability", "params": {"mtbf": 2000, "mttr": 6, "logistic_delay": 18, "target": 0.999}}
```

### `spare_parts`

Number of spare parts to keep in stock.

In short: mtbf or failure_rate, units, period, service_level: spares to keep

Keys: failure_rate, mtbf, period, service_level, units

```json
{"operation": "spare_parts", "params": {"mtbf": 20000, "units": 12, "period": 4000, "service_level": 0.95}}
```

### `replacement_age`

Best age to replace a part, preventive maintenance.

In short: shape, scale, cost_planned, cost_failure: when to change a part before it breaks

Keys: cost_failure, cost_planned, scale, shape

```json
{"operation": "replacement_age", "params": {"shape": 3, "scale": 10000, "cost_planned": 200, "cost_failure": 1800}}
```

### `inventory_lot`

Economic order quantity, stock, reorder point.

In short: demand a year, order_cost, unit_cost, holding_rate, lead_time, demand_deviation, service_level: lot and reorder point

Keys: demand, demand_deviation, holding_rate, lead_time, order_cost, periods_per_year, service_level, unit_cost

```json
{"operation": "inventory_lot", "params": {"demand": 12000, "order_cost": 60, "unit_cost": 8, "holding_rate": 0.2, "lead_time": 7, "demand_deviation": 9, "service_level": 0.95}}
```

### `line_cycle`

Production line cycle time, takt, balancing, workers.

In short: available_time, demand, task_times: takt and stations; planned_time, downtime, ideal_cycle, pieces, good_pieces: OEE

Keys: available_time, demand, downtime, good_pieces, ideal_cycle, pieces, planned_time, task_times

```json
{"operation": "line_cycle", "params": {"available_time": 27000, "demand": 450, "task_times": [25, 40, 18, 32, 12], "planned_time": 28800, "downtime": 2400, "ideal_cycle": 50, "pieces": 480, "good_pieces": 470}}
```

### `safety_function`

Safety function SIL, performance level.

In short: category B, 1, 2, 3 or 4, mttf_d (years, each channel), dc, ccf_score; or pfh_parts with pl_parts for the chain; required a to e: performance level (PL) and if it is reached

Keys: beta, category (B|1|2|3|4), ccf_score, channels, dc, mission_time, mttf_d, mttf_d_2, mttf_d_test, pfh_parts, pl_parts, required, test_interval

```json
{"operation": "safety_function", "params": {"channels": 2, "mttf_d": 40, "dc": 0.9, "beta": 0.02, "required": "d"}}
```

### `backup_plan`

Backup plan, copies, data loss.

In short: data, daily_change, keep_fulls, daily_kept, compression, rate, window, copies: space and time

Keys: compression, copies, daily_change, daily_kept, data, keep_fulls, rate, restore_rate, window

```json
{"operation": "backup_plan", "params": {"data": [4, "TB"], "daily_change": 0.02, "rate": [110, "MB/s"], "window": [8, "h"], "compression": 1.4, "copies": 2}}
```

### `gauge_rr`

Gauge repeatability and reproducibility study, measuring system analysis.

In short: data [operator][part][reading], tolerance: repeatability and reproducibility of a gauge

Keys: data, sigma, tolerance

```json
{"operation": "gauge_rr", "params": {"data": [[[10.1, 10.2], [9.8, 9.9], [10.4, 10.4]], [[10.2, 10.2], [9.9, 9.8], [10.5, 10.4]]], "tolerance": 1}}
```

### `length_measurement`

Measure at 20 C, thermal correction of a length, three wire thread measurement, sine bar.

In short: length, T_part, T_scale (to 20 C); thread_d, P (three wires); sine_bar, angle_deg: corrected measures

Keys: P, T_part, T_scale, abbe_offset, alpha_part, alpha_scale, angle_deg, blocks, length, misalign_deg, sine_bar, thread_d, tilt_deg, wire_d

```json
{"operation": "length_measurement", "params": {"length": [250, "mm"], "T_part": [27, "C"], "T_scale": [21, "C"], "alpha_part": 2.3e-05, "abbe_offset": [30, "mm"], "tilt_deg": 0.01}}
```

### `safety_distance`

Safety distance of a light curtain or two-hand control, ISO 13855, stopping time.

In short: device light_curtain, beams, mat, two_hand or guard, t_device, t_logic, t_machine, resolution, distance: ISO 13855

Keys: device (light_curtain|beams|mat|two_hand|guard), distance, guard_opening, height, margin, resolution, t_device, t_logic, t_machine

```json
{"operation": "safety_distance", "params": {"t_device": 0.015, "t_logic": 0.02, "t_machine": 0.2, "resolution": [14, "mm"], "distance": 0.6}}
```

## `gear_units`

### `gearbox_interface`

Modular gear reducer with standard motor flange and output shaft, designation, service factor, input NEMA or IEC.

In short: size, ratios, motor, motor_torque, output_shaft, output_frame, T_rated, service_factor: code, faces, key, checks

Keys: T_rated, efficiency, motor, motor_shaft, motor_torque, output_ends (S|D), output_frame, output_mount (B5|B14), output_shaft, position (B3|B6|B7|B8|V5|V6), ratios, service_factor, size, tau_allow, type (planetary|helical|worm|cycloidal|bevel), wheel_side (A|B)

```json
{"operation": "gearbox_interface", "params": {"size": [60, "mm"], "ratios": [5, 5], "motor": "NEMA23", "motor_torque": 1.2, "output_shaft": [20, "mm"], "output_frame": "IEC 71", "T_rated": 50}}
```

### `gear_train`

Gearbox with several stages: split the ratio, teeth, module and centre distances of helical in-line, parallel shaft and bevel helical gearmotors.

In short: T1 or P, n1, ratio, layout parallel, inline or right_angle, material1, hours: every stage, torque, play

Keys: E1, E2, K_A, P, T1, ambient, b_max, beta_deg, cycles, duty, hours, layer_share, layout (parallel|inline|right_angle), lubrication, material1, material2, mu, n1, play, print_axis, ratio, reversing, safety, softening1, softening2, stages, strength1, strength2, teeth, tolerance

```json
{"operation": "gear_train", "params": {"T1": 0.7, "n1": [300, "rpm"], "material1": "bambu_pa6_cf", "hours": 300, "ratio": 12}}
```

### `plastic_worm`

Worm gearbox with a printed or plastic worm wheel: strength, heat, self-locking.

In short: m, z1, z2, T2, n1, wheel, lubrication, hours: efficiency, self-locking, stress, heat

Keys: E2, K_A, T2, ambient, b2, d1, duty, h, hours, layer_share, lubrication (dry|grease|oil), m, mu, n1, print_axis, safety, sigma_F_lim, softening2, strength2, wheel, z1, z2

```json
{"operation": "plastic_worm", "params": {"m": [2, "mm"], "z1": 2, "z2": 40, "T2": 3, "n1": [300, "rpm"], "wheel": "bambu_pa6_cf", "hours": 100}}
```

### `compound_planetary`

Compound planetary split ring gearbox, Wolfrom, very high ratio in one stage.

In short: z_sun, z_planet, z_ring_fixed, z_ring_out, z_planet_out, planets, T_in: ratio, assembly, efficiency both ways

Keys: T_in, m, mu, n, planets, z_planet, z_planet_out, z_ring_fixed, z_ring_out, z_sun

```json
{"operation": "compound_planetary", "params": {"z_sun": 12, "z_planet": 18, "z_ring_fixed": 48, "z_ring_out": 51, "planets": 3, "T_in": 0.4, "m": [1, "mm"]}}
```

### `shaft_mounted`

Shaft mounted gearbox with hollow shaft: torque arm reaction, shrink disc, key.

In short: T, arm, d, D, length, mount key or shrink_disc: torque arm, key or clamp, hollow shaft

Keys: D, T, arm, d, length, mount (key|shrink_disc), mu, p_allow, p_max, safety, tau_allow, weight

```json
{"operation": "shaft_mounted", "params": {"T": 30, "arm": 0.12, "d": [20, "mm"], "D": [35, "mm"], "length": [60, "mm"]}}
```

### `overhung_load`

Overhung radial load on the output shaft of a gearbox from a chain, belt or pinion.

In short: T, D, element gear, chain, v_belt, x, span, C, n: radial load, bearings, life

Keys: C, D, T, element (coupling|gear|chain|v_belt|timing_belt|flat_belt), factor, load_allowed, n, shaft, span, weight, x, x_allowed

```json
{"operation": "overhung_load", "params": {"T": 20, "D": [60, "mm"], "element": "chain", "x": [30, "mm"], "span": [35, "mm"], "C": 5590, "n": [60, "rpm"], "shaft": [15, "mm"]}}
```

### `friction_drive`

Mechanical variator: friction wheel on a disc, speed range, pressing force.

In short: T_out, r_out, r_min, r_max, mu, width: pressing force, range of ratios, sliding

Keys: T_out, line_load_max, mu, n1, r_max, r_min, r_out, safety, width

```json
{"operation": "friction_drive", "params": {"T_out": 0.5, "r_out": [25, "mm"], "r_min": [15, "mm"], "r_max": [50, "mm"], "mu": 0.5, "width": [8, "mm"], "n1": [300, "rpm"]}}
```

### `ratchet_pawl`

Ratchet and pawl, backstop that holds a load, strength of the teeth.

In short: T, D, teeth, b, material: stress of the teeth

Keys: D, E, K_A, T, b, height, material, mu, pawls, print_axis (vertical|horizontal), root, safety, strength, strength_z, teeth

```json
{"operation": "ratchet_pawl", "params": {"T": 3, "D": [60, "mm"], "teeth": 18, "b": [12, "mm"], "material": "bambu_petg_basic"}}
```

### `rack_pinion`

Rack and pinion drive: force, torque, travel for each turn.

In short: F or mass, m, z, v, b, material1: torque, strength

Keys: F, acceleration, b, duty, efficiency, friction, hours, layer_share, lubrication, m, mass, material1, material2, play, print_axis, v, vertical, z

```json
{"operation": "rack_pinion", "params": {"mass": 10, "acceleration": 1, "m": [1.5, "mm"], "z": 20, "v": 0.3, "b": [15, "mm"], "material1": "bambu_pa6_cf"}}
```

### `design_rules`

Practical design rules and checklist: washers under screws and nuts, plastic gear that rubs on plastic, spacers, what is missing in a machine design, good practice.

In short: topics (gears, screws, bearings, housing, printing...) or search: practical rules of a design

Keys: search, topics

```json
{"operation": "design_rules", "params": {"topics": ["gears", "screws"]}}
```

## `belts`

### `gearbox_selection`

Choose a gearbox or gearmotor: service factor, hours per day, starts per hour, inertia reflected to the motor.

In short: T_load, ratio, J_load, J_motor, hours_per_day, starts_per_hour: service factor

Keys: J_load, J_motor, T_load, T_rated, efficiency, hours_per_day, load (uniform|moderate|heavy|extreme), n_out, ratio, starts_per_hour

```json
{"operation": "gearbox_selection", "params": {"T_load": 10, "J_load": 0.05, "J_motor": 3e-05, "ratio": 20, "hours_per_day": 8, "starts_per_hour": 5, "T_rated": 18, "n_out": [30, "rpm"]}}
```

### `timing_belt_select`

Choose a toothed belt by its rating: GT2 GT3 HTD T AT, width, pulley teeth, standard length.

In short: profile (GT3 2M, HTD 5M, T5, AT10...), P or T1, n1, z1, z2 or ratio, center, width, service: width, belt teeth, centre distance, safety

Keys: P, T1, back_idler, belt_teeth, center, n1, profile, ratio, service, width, z1, z2

```json
{"operation": "timing_belt_select", "params": {"profile": "HTD 5M", "T1": 2, "n1": [1000, "rpm"], "z1": 24, "ratio": 2}}
```

### `v_belt_select`

Choose V belts trapezoidal: how many belts, power of each, pulley groove dimensions ISO 4183, standard length.

In short: profile (Z A B C SPZ SPA SPB SPC XPZ...), P, n1, d1, d2 or ratio, center, service: number of belts, length, grooves, force on the shafts

Keys: P, T1, belts, center, d1, d2, length, n1, profile, ratio, service

```json
{"operation": "v_belt_select", "params": {"profile": "SPA", "P": [5.5, "kW"], "n1": [1450, "rpm"], "d1": [100, "mm"], "ratio": 2}}
```

### `chain_drive`

Roller chain and sprockets.

In short: pitch, z1, z2, n1, P, center, breaking_load: links, speed, pull, safety

Keys: P, breaking_load, center, n1, pitch, service_factor, z1, z2

```json
{"operation": "chain_drive", "params": {"pitch": 0.0127, "z1": 17, "z2": 38, "n1": [700, "rpm"], "P": 2000, "center": 0.4, "breaking_load": 18000}}
```
