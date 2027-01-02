# Level 40: uncertainty and tolerances: budget (GUM), Monte Carlo, conformity, Cpk, tolerance chains, fits; injection moulds

[All the levels](README.md). Generated page.

## `uncertainty_tolerances`

### `standard_uncertainty`

Standard uncertainty from repeated readings.

In short: readings (list), half_width with distribution rectangular, triangular or u_shaped, resolution, expanded with k (from a certificate), confidence (0.95)

Keys: confidence, distribution (rectangular|triangular|u_shaped), expanded, half_width, k, readings, resolution

```json
{"operation": "standard_uncertainty", "params": {"readings": [10.1, 10.3, 9.9, 10.2, 10.0], "half_width": 0.1, "resolution": 0.01, "expanded": 0.06}}
```

### `coverage_factor`

Coverage factor, Student, degrees of freedom.

In short: dof with u, or components [[u, dof], ...] (null: infinite), confidence

Keys: components, confidence, dof, u

```json
{"operation": "coverage_factor", "params": {"confidence": 0.99, "components": [[25, 18], [9.7, 25.6], [2.9, 50], [16.6, 2]]}}
```

### `uncertainty_budget`

Measurement uncertainty budget, propagation of errors.

In short: expression ("V/I*cos(phi)"), inputs {"V": [value, u], "I": {"value": 5, "half_width": 0.1, "distribution": "rectangular", "dof": 9}}, correlations [["V", "I", -0.36]], confidence, second_order yes or no

Keys: confidence, correlations, expression, inputs, second_order (no|yes)

```json
{"operation": "uncertainty_budget", "params": {"expression": "r/(r+u)", "inputs": {"r": {"value": 2486.0, "half_width": 50}, "u": {"value": 10000, "half_width": 100}}}}
```

### `uncertainty_monte_carlo`

Measurement uncertainty by Monte Carlo.

In short: the same, with trials (20000) and seed

Keys: confidence, correlations, expression, inputs, seed, trials

```json
{"operation": "uncertainty_monte_carlo", "params": {"expression": "x", "inputs": {"x": {"value": 5, "half_width": 1.414, "distribution": "u_shaped"}}, "confidence": 0.5}}
```

### `round_uncertainty`

Round a result with its uncertainty.

In short: value, u, digits (2), rounding nearest or up

Keys: digits, rounding (nearest|up), u, value

```json
{"operation": "round_uncertainty", "params": {"value": 50.0, "u": 3.24e-05, "digits": 2, "rounding": "nearest"}}
```

### `compare_results`

Compare two measurements with uncertainty.

In short: values, uncertainties (standard), k (2), reference, reference_uncertainty

Keys: k, reference, reference_uncertainty, uncertainties, values

```json
{"operation": "compare_results", "params": {"values": [10.1], "uncertainties": [0.05], "reference": 10, "reference_uncertainty": 0.12, "k": 3}}
```

### `conformity`

Is a measured part inside the tolerance, conformity decision.

In short: value, u, lower, upper, k, risk (0.05)

Keys: k, lower, risk, u, upper, value

```json
{"operation": "conformity", "params": {"value": 20.0195, "u": 0.001097, "lower": 20.0, "upper": 20.021}}
```

### `process_capability`

Process capability Cp Cpk, control chart xbar R.

In short: data, or mean and sigma; lower, upper, target; or chart xbar_r, i_mr, p, cusum, ewma with data (control chart)

Keys: chart, data, lower, mean, sigma, target, upper, weight

```json
{"operation": "process_capability", "params": {"chart": "xbar_r", "data": [[20.1, 19.9, 20.0], [20.2, 20.0, 19.9], [19.8, 20.1, 20.0], [20.0, 20.3, 20.1]]}}
```

### `tolerance_stack`

Tolerance chain, stack of dimensions.

In short: parts [{"nominal": 50, "plus": 0.1, "minus": 0.05, "direction": 1, "count": 1}, {"nominal": 20, "tolerance": 0.1, "direction": -1}], lower, upper, sigma_level (3)

Keys: lower, parts, sigma_level, upper

```json
{"operation": "tolerance_stack", "params": {"parts": [{"nominal": 100, "plus": 0.1, "minus": 0.1}, {"nominal": 100, "plus": 0.1, "minus": 0.1}, {"nominal": 200, "plus": 0.05, "minus": 0.05, "direction": -1}], "lower": -0.2, "upper": 0.2}}
```

### `fit_limits`

Limits of a fit from its deviations, clearance.

In short: nominal, hole_upper, hole_lower, shaft_upper, shaft_lower (deviations, from the ISO 286 table), sigma_level

Keys: hole_lower, hole_upper, nominal, shaft_lower, shaft_upper, sigma_level

```json
{"operation": "fit_limits", "params": {"nominal": 25, "hole_upper": 0.021, "hole_lower": 0, "shaft_upper": -0.007, "shaft_lower": -0.02}}
```

### `iso_fit`

ISO 286 fit H7 g6: tolerance limits of hole and shaft, clearance or interference.

In short: size in mm, hole (H7), shaft (g6): limits of ISO 286 and clearance

Keys: hole, shaft, size

```json
{"operation": "iso_fit", "params": {"size": 40, "hole": "H7", "shaft": "g6"}}
```

### `position_tolerance`

True position tolerance of holes, maximum material, bonus, fixed and floating screws.

In short: hole_min, pin_max, fastener floating or fixed, tolerance, modifier maximum_material, hole_actual, dx, dy: position tolerance of holes

Keys: clearance, dx, dy, fastener (floating|fixed), hole_actual, hole_min, modifier (none|maximum_material), pin_max, tolerance

```json
{"operation": "position_tolerance", "params": {"hole_min": [6.6, "mm"], "pin_max": [6, "mm"], "tolerance": [0.4, "mm"], "modifier": "maximum_material", "hole_actual": [6.7, "mm"], "dx": [0.2, "mm"], "dy": [0.1, "mm"]}}
```

## `molds`

### `injection_molding`

Plastic injection molding: clamping force, cooling time, shrinkage.

In short: projected_area, cavities, cavity_pressure; wall, melt_temperature, mold_temperature, eject_temperature, diffusivity; shrinkage with part_size: clamp, cooling, cycle, cavity size

Keys: cavities, cavity_pressure, coolant_cp, coolant_flow, cp, criterion (centre|mean), diffusivity, eject_temperature, melt_temperature, mold_temperature, other_time, part_mass, part_size, projected_area, runner_mass, safety, shrinkage, wall

```json
{"operation": "injection_molding", "params": {"projected_area": 0.006, "cavities": 2, "cavity_pressure": 40000000.0, "wall": 0.002, "melt_temperature": [230, "C"], "mold_temperature": 50, "eject_temperature": 90, "diffusivity": 9e-08, "other_time": 8, "part_mass": 0.025, "shrinkage": 0.005, "part_size": 0.1}}
```

### `mold_filling`

Injection mold filling pressure, runner, ejection force, draft.

In short: volume, time, wall, flow_length, flow_width, K, n, runner_d; core_d, core_length, E_hot, shrinkage: injection pressure, ejection force

Keys: E_hot, K, core_d, core_length, draft_deg, flow_length, flow_width, machine_pressure, mu, n, nu, runner_d, runner_length, shrinkage, time, volume, wall

```json
{"operation": "mold_filling", "params": {"volume": [20, "cm3"], "time": 1, "wall": [2, "mm"], "flow_length": [100, "mm"], "flow_width": [80, "mm"], "K": 10000, "n": 0.35, "runner_d": [5, "mm"], "runner_length": [80, "mm"], "machine_pressure": [180, "MPa"]}}
```

### `molded_part`

Rules of a moulded plastic part: wall thickness, ribs, bosses, sink marks, draft angle, shrinkage, temperatures of the plastic.

In short: plastic, wall, rib, height, size, screw_d, texture_depth, draft_deg: wall range, ribs, bosses, sink, draft, shrinkage

Keys: draft_deg, fillet, height, plastic, rib, screw_d, size, texture_depth, wall

```json
{"operation": "molded_part", "params": {"plastic": "ABS", "wall": [2.5, "mm"], "height": [40, "mm"], "size": [100, "mm"], "screw_d": [4, "mm"], "texture_depth": [0.025, "mm"], "draft_deg": 3}}
```

### `mold_vents`

Air vents of an injection mould: depth, width, number and spacing, air through the ejector pins.

In short: volume, time, perimeter, plastic or depth

Keys: T_mold, depth, land, overpressure, perimeter, pin_clearance, pin_d, pin_land, pins, plastic, time, volume, width

```json
{"operation": "mold_vents", "params": {"volume": [30, "cm3"], "time": 1, "perimeter": [400, "mm"], "plastic": "ABS"}}
```

### `mold_runners`

Runners and gates of an injection mould: balanced diameters, pressure drop, waste, gate size and shear rate.

In short: cavities, volume, time, K, n, levels [{branches, length}], pressure, gate, wall, shear_max; or paths [{length, volume}], d_ref: balanced runners, gate

Keys: K, cavities, d_min, d_ref, density, gate (edge|tunnel|pin), gate_land, gate_share, levels, n, paths, pressure, shear_max, step, time, volume, wall

```json
{"operation": "mold_runners", "params": {"cavities": 4, "volume": [10, "cm3"], "time": 1, "K": 15000, "n": 0.3, "levels": [{"branches": 2, "length": [60, "mm"]}, {"branches": 2, "length": [30, "mm"]}], "pressure": [20, "MPa"], "density": 950, "wall": [2.5, "mm"], "gate": "edge", "shear_max": 50000}}
```

### `mold_cooling`

Cooling channels of a mould: diameter, pitch, distance from the cavity, water flow, temperature of the cavity.

In short: power, area, channel_d, pitch, depth, k_mold, T_water, circuits: water channels, flow, temperature of the cavity and its spread

Keys: Re_min, T_wall_max, T_water, area, channel_d, circuits, depth, flow, k_mold, pitch, power, rise_max, spread_max

```json
{"operation": "mold_cooling", "params": {"power": 1500, "area": [200, "cm2"], "channel_d": [8, "mm"], "k_mold": 29, "T_water": 20, "circuits": 2}}
```

### `mold_plates`

Strength of an injection mould: thickness of the side walls of the cavity, support plate, pillars, parting face, flash.

In short: pressure, length, width, depth, E, yield, plastic or deflection_max; span, pillars; clamp_force, contact_area: side walls, support plate

Keys: E, clamp_force, contact_area, deflection_max, depth, length, nu, pillar_d, pillar_rows, pillars, plastic, plate_width, pressure, safety, side_wall, spacer, span, step, support, width, yield

```json
{"operation": "mold_plates", "params": {"pressure": [40, "MPa"], "length": [100, "mm"], "width": [64, "mm"], "depth": [40, "mm"], "plastic": "ABS", "E": [205, "GPa"], "span": [140, "mm"], "plate_width": [196, "mm"], "clamp_force": [300, "kN"], "contact_area": [60, "cm2"], "yield": [900, "MPa"]}}
```

### `mold_ejectors`

Ejector pins of a mould: number, diameter, marks on the part, buckling, stroke.

In short: force, pins, pin_length, E, yield, strength_hot, wall, cavity_pressure, height: diameter, marks, buckling, stroke

Keys: E, cavity_pressure, clearance, ends (guided|pinned), force, height, pin_d, pin_length, pins, safety, step, strength_hot, wall, yield

```json
{"operation": "mold_ejectors", "params": {"force": 2000, "pins": 6, "pin_length": [120, "mm"], "E": [210, "GPa"], "strength_hot": [10, "MPa"], "wall": [2.5, "mm"], "height": [40, "mm"], "cavity_pressure": [40, "MPa"], "yield": [1000, "MPa"]}}
```

### `mold_press`

Choose the injection moulding press: clamp force, shot, tie bars, opening stroke, residence time.

In short: clamp_force, shot_volume, mold_width, mold_height, mold_thickness, part_height, presses [{name, clamp, shot_volume, tie_bars, opening}]: press that fits

Keys: clamp_force, clamp_share, cycle, gap, mold_height, mold_thickness, mold_width, part_height, plates (two|three), presses, runner_height, shot_range, shot_volume

```json
{"operation": "mold_press", "params": {"clamp_force": [300, "kN"], "shot_volume": [45, "cm3"], "mold_width": [196, "mm"], "mold_height": [246, "mm"], "mold_thickness": [250, "mm"], "part_height": [40, "mm"], "runner_height": [50, "mm"], "cycle": 25, "presses": [{"name": "A", "clamp": [250, "kN"], "shot_volume": [60, "cm3"]}, {"name": "B", "clamp": [500, "kN"], "shot_volume": [120, "cm3"], "tie_bars": [[370, "mm"], [370, "mm"]], "mold_thickness": [[200, "mm"], [450, "mm"]], "opening": [400, "mm"], "barrel_volume": [200, "cm3"]}]}}
```
