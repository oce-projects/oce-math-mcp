# Level 54: limits of hydraulics: hammer, cavitation, cushions, valves; buckling, vibration; gears, belts, chains, toggles

[All the levels](README.md). Generated page.

## `hydraulic_limits`

### `line_shock`

Water hammer, pressure shock in a hydraulic or water line when a valve closes.

In short: fluid (mineral_oil, water, water_glycol, oil_water_emulsion, synthetic), Q or v, D, t_wall, L, p, closing_time, p_limit, air: water hammer of oil or water, peak, closing time needed, broken column

Keys: D, E, L, Q, air, bulk_modulus, closing_time, fluid (mineral_oil|water|water_glycol|oil_water_emulsion|synthetic), p, p_limit, rho, t_wall, temperature, v, wave_speed

```json
{"operation": "line_shock", "params": {"fluid": "mineral_oil", "Q": [100, "L/min"], "D": [25, "mm"], "t_wall": [3, "mm"], "L": 10, "p": [200, "bar"], "closing_time": 0.01, "p_limit": [215, "bar"]}}
```

### `closed_oil`

Pressure of trapped oil that is heated or pressed, compressibility.

In short: V, p0 with p1 (oil needed to press it, energy, flow in time) or dT (pressure of closed oil that is heated), air

Keys: V, air, bulk_modulus, dT, expansion, fluid (mineral_oil|water|water_glycol|oil_water_emulsion|synthetic), p0, p1, p_limit, rho, time, wall_expansion

```json
{"operation": "closed_oil", "params": {"V": [10, "L"], "dT": 20, "p_limit": [200, "bar"]}}
```

### `pump_suction`

Suction of a pump, cavitation, NPSH, inlet pressure.

In short: Q, D, L, nu, fittings, lift of the pump above the level, filter_dp, p_tank, altitude, temperature, p_min absolute: cavitation of the pump, air released, bore and largest lift

Keys: D, L, Q, altitude, filter_dp, fittings, fluid (mineral_oil|water|water_glycol|oil_water_emulsion|synthetic), lift, nu, p_min, p_tank, rho, temperature

```json
{"operation": "pump_suction", "params": {"Q": [100, "L/min"], "D": [32, "mm"], "L": 2, "nu": [500, "cSt"], "lift": 0.5}}
```

### `valve_cavitation`

Cavitation of a valve or orifice.

In short: p1, p2, fluid, temperature, sigma: cavitation of a valve or hole, back-pressure or steps needed

Keys: bulk_modulus, fluid (mineral_oil|water|water_glycol|oil_water_emulsion|synthetic), p1, p2, rho, sigma, temperature

```json
{"operation": "valve_cavitation", "params": {"p1": [200, "bar"], "p2": [5, "bar"]}}
```

### `cylinder_limits`

Pressure multiplication on the rod side, load that runs away.

In short: D, d, p, pull, v, Q, p_limit: pressure multiplied on the closed rod side, empty space behind a load that runs away

Keys: D, Q, d, p, p_limit, pull, v

```json
{"operation": "cylinder_limits", "params": {"D": [100, "mm"], "d": [70, "mm"], "p": [200, "bar"], "pull": 50000, "v": 0.2, "Q": [60, "L/min"], "p_limit": [350, "bar"]}}
```

### `cylinder_cushion`

Cushion at the end of the stroke of a cylinder, braking.

In short: m, v, length, area or D and d, p_drive, angle_deg, p_limit: braking at the end of the stroke

Keys: A_drive, D, angle_deg, area, d, length, m, p_drive, p_limit, v

```json
{"operation": "cylinder_cushion", "params": {"m": 1000, "v": 0.5, "length": [40, "mm"], "area": [5, "cm2"]}}
```

### `cylinder_load`

Force to push, lift or accelerate a load with a cylinder.

In short: m, angle_deg, friction, v with time or distance, F_extra, p: force to push, lift and accelerate, bore

Keys: F_extra, angle_deg, distance, efficiency, friction, m, p, time, v

```json
{"operation": "cylinder_load", "params": {"m": 2000, "friction": 0.15, "v": 1, "distance": [200, "mm"], "p": [45, "bar"]}}
```

### `regenerative_circuit`

Regenerative circuit of a hydraulic cylinder, fast speed.

In short: D, d, Q, p, F: rod side joined to the piston side

Keys: D, F, Q, d, p

```json
{"operation": "regenerative_circuit", "params": {"D": [100, "mm"], "d": [70, "mm"], "Q": [60, "L/min"], "p": [150, "bar"]}}
```

### `oil_cleanliness`

Cleanliness of the oil ISO 4406, filtration.

In short: counts or code (ISO 4406), components with p, beta: class of the oil, target, filter

Keys: beta, code, components, counts, p

```json
{"operation": "oil_cleanliness", "params": {"counts": [1800, 500, 60], "components": ["proportional_valve"], "p": [200, "bar"]}}
```

### `filter_select`

Size of an oil filter.

In short: Q, place suction, return or pressure, area_ratio, nu, dp_housing, dp_element, care, surroundings: size of a filter and loss allowed

Keys: Q, area_ratio, care (good|fair|poor), dp_element, dp_housing, nu, p, place (suction|return|pressure), rho, surroundings (clean|workshop|harsh)

```json
{"operation": "filter_select", "params": {"Q": [100, "L/min"], "area_ratio": 2, "dp_element": [0.2, "bar"], "dp_housing": [0.1, "bar"]}}
```

## `strength_vibration`

### `curved_beam`

Stress in a curved beam, hook, ring or C frame.

In short: shape, r_inner, h, b (or d; web, flange_h; b_outer), M or F with arm, strength: stress inside and outside the curve

Keys: F, M, arm, b, b_outer, d, flange_h, h, r_inner, safety, shape (rectangle|circle|trapezoid|T), strength, web

```json
{"operation": "curved_beam", "params": {"shape": "trapezoid", "r_inner": [40, "mm"], "h": [60, "mm"], "b": [45, "mm"], "b_outer": [20, "mm"], "F": 10000, "strength": [600, "MPa"]}}
```

### `plate_buckling`

Buckling of a thin plate or web pressed or in shear, effective width.

In short: a, b, t, E, edges, stress, shear, bending, yield: critical stresses, safety, effective width

Keys: E, a, b, bending, edges (supported|one_free|clamped), nu, safety, shear, stress, t, yield

```json
{"operation": "plate_buckling", "params": {"a": [600, "mm"], "b": [300, "mm"], "t": [4, "mm"], "E": [210, "GPa"], "stress": [60, "MPa"], "shear": [30, "MPa"], "yield": [235, "MPa"]}}
```

### `cylinder_buckling`

Buckling of a thin cylinder, tank or tube under axial force or external pressure, vacuum.

In short: D, t, length, E, F, M, p_external, T: loads at which a thin cylinder buckles

Keys: D, E, F, M, T, knockdown, length, nu, p_external, safety, t, yield

```json
{"operation": "cylinder_buckling", "params": {"D": 1.0, "t": [5, "mm"], "length": 2.0, "E": [210, "GPa"], "p_external": [1, "bar"], "F": 50000}}
```

### `plastic_beam`

Plastic hinge, plastic modulus, collapse load of a beam.

In short: shape, sizes, yield; length, support, load, F or q, a: plastic moment and collapse load

Keys: F, a, b, d, d_inner, flange, h, length, load (point|distributed), q, safety, shape (rectangle|I|circle|tube), support (simple|propped|fixed|cantilever), web, yield

```json
{"operation": "plastic_beam", "params": {"shape": "I", "b": [100, "mm"], "h": [200, "mm"], "web": [5.6, "mm"], "flange": [8.5, "mm"], "length": 4, "support": "fixed", "load": "distributed", "q": [20, "kN/m"], "yield": [235, "MPa"]}}
```

### `weld_fatigue`

Fatigue of a welded joint: detail class FAT, life, cumulative damage.

In short: FAT, stress_range with cycles or spectrum [[range, cycles]], thickness: damage, life, range allowed

Keys: FAT, cycles, safety, shear (yes|no), spectrum, stress_range, t_ref, thickness, thickness_exponent

```json
{"operation": "weld_fatigue", "params": {"FAT": [71, "MPa"], "spectrum": [[[80, "MPa"], 200000], [[40, "MPa"], 1000000]]}}
```

### `tilting_pad`

Thrust bearing with tilting pads (Michell, Kingsbury): oil film, load, friction.

In short: load, pads, length, width, speed, mu, pivot: oil film, friction, oil flow, warming

Keys: h_min, length, load, mu, pads, pivot, roughness, speed, width

```json
{"operation": "tilting_pad", "params": {"load": [100, "kN"], "pads": 8, "length": [80, "mm"], "width": [80, "mm"], "speed": 12, "mu": 0.025}}
```

### `pipe_flexibility`

Thermal expansion of a pipe, expansion loop, L or Z bend, force on anchors.

In short: D, t, E, alpha, dT, length, shape L, Z or U, leg: expansion, leg needed, force on the anchors

Keys: D, E, alpha, dT, leg, length, shape (L|Z|U), stress_allowed, t

```json
{"operation": "pipe_flexibility", "params": {"D": [114.3, "mm"], "t": [4, "mm"], "E": [200, "GPa"], "alpha": 1.2e-05, "dT": 130, "length": 30, "shape": "U"}}
```

### `sandwich_panel`

Sandwich panel with foam or honeycomb core: deflection, face stress, core shear, wrinkling.

In short: span, width, face_t, core_t, E_face, E_core, G_core, F or q, load, support: deflection, faces, core, wrinkling

Keys: E_core, E_face, F, G_core, core_shear_strength, core_t, face_strength, face_t, load (point|distributed), q, safety, span, support (simple|fixed), width

```json
{"operation": "sandwich_panel", "params": {"span": 1.5, "width": 0.6, "face_t": [1, "mm"], "core_t": [30, "mm"], "E_face": [70, "GPa"], "E_core": [80, "MPa"], "G_core": [25, "MPa"], "load": "distributed", "q": 2000, "face_strength": [180, "MPa"], "core_shear_strength": [1, "MPa"]}}
```

### `machine_isolation`

Vibration isolation of a machine: anti vibration mounts, stiffness, transmissibility.

In short: mass, n, isolation or stiffness, mounts, damping, unbalance: rubber mounts, force passed, swing

Keys: block_mass, damping, force, isolation, mass, mounts, n, stiffness, unbalance

```json
{"operation": "machine_isolation", "params": {"mass": 300, "n": [1450, "rpm"], "isolation": 0.9, "unbalance": [0.02, "kg*m"]}}
```

### `mass_chain`

Natural frequencies and forced vibration of two or more masses with springs.

In short: masses, springs, dampers, forces, frequency: natural frequencies and forced vibration of several masses

Keys: dampers, forces, frequency, masses, springs

```json
{"operation": "mass_chain", "params": {"masses": [10, 5], "springs": [[10000, "N/m"], [5000, "N/m"]], "forces": [0, 10], "frequency": 3}}
```

### `riveted_joint`

Riveted joint: shear of rivets, bearing, net section, efficiency.

In short: F, d, rows, per_row, pitch, edge, t, rivet_shear, plate_strength, shear_planes: strength, weakest part, efficiency

Keys: F, bearing_strength, cover_t, d, edge, hole, per_row, pitch, plate_strength, rivet_shear, rows, safety, shear_planes, t

```json
{"operation": "riveted_joint", "params": {"F": 10000, "d": [6, "mm"], "rows": 2, "per_row": 4, "pitch": [25, "mm"], "t": [3, "mm"], "rivet_shear": [200, "MPa"], "plate_strength": [300, "MPa"]}}
```

## `gears_mechanisms`

### `involute_function`

Involute function inv and its inverse, thickness of a tooth at a diameter.

In short: angle_deg, or inv, or base_d with at_d; tooth_thickness at thickness_d

Keys: angle_deg, at_d, base_d, inv, thickness_d, tooth_thickness

```json
{"operation": "involute_function", "params": {"angle_deg": 20}}
```

### `gear_accuracy`

Accuracy grade of a gear, ISO 1328, tolerances of pitch and profile.

In short: m, z, b, grade or v: tolerances of pitch, profile, helix, run-out

Keys: b, grade, m, v, z

```json
{"operation": "gear_accuracy", "params": {"m": [3, "mm"], "z": 30, "b": [30, "mm"], "grade": 6}}
```

### `spiral_bevel`

Spiral bevel gear and hypoid gear: axial and radial forces, sliding.

In short: z1, z2, T, d_mean, spiral_deg, pinion_hand, gear_spiral_deg (hypoid): forces

Keys: T, d_mean, gear_spiral_deg, n1, pinion_hand (left|right), pinion_turns (clockwise|counterclockwise), pressure_deg, shaft_angle_deg, spiral_deg, z1, z2

```json
{"operation": "spiral_bevel", "params": {"z1": 11, "z2": 41, "T": [200, "Nm"], "d_mean": [50, "mm"], "spiral_deg": 35}}
```

### `face_gear`

Face gear, crown gear: limits of the width.

In short: m, z1, z2, pressure_deg: inner and outer radius of the teeth

Keys: addendum, m, pressure_deg, z1, z2

```json
{"operation": "face_gear", "params": {"m": [1, "mm"], "z1": 18, "z2": 90}}
```

### `gear_differential`

Differential gear of a vehicle, limited slip, torque split.

In short: T, ratio, n, lock or bias, track, radius, grip_left, grip_right, wheel_r: wheels

Keys: T, bias, grip_left, grip_right, lock, n, radius, ratio, track, wheel_r

```json
{"operation": "gear_differential", "params": {"T": [300, "Nm"], "ratio": 4, "n": [1500, "rpm"], "track": 1.5, "radius": 10, "grip_left": 1000, "grip_right": 5000, "wheel_r": 0.3, "bias": 2.5}}
```

### `intermittent_gear`

Intermittent gear, mutilated gear, sector gear.

In short: teeth_full, teeth_cut or stops, z2, sectors, n1, J: step, stop, shock

Keys: J, m, n1, sectors, stops, teeth_cut, teeth_full, z2

```json
{"operation": "intermittent_gear", "params": {"teeth_full": 40, "z2": 30, "stops": 3, "n1": [30, "rpm"], "J": 0.001}}
```

### `ribbed_belt`

Poly-V ribbed belt: number of ribs.

In short: profile PH to PM, P, n1, d1, d2, C, rib_force: ribs, length, load on shafts

Keys: C, P, d1, d2, mass_per_rib, mu, n1, profile (PH|PJ|PK|PL|PM), rib_force, ribs, service

```json
{"operation": "ribbed_belt", "params": {"profile": "PJ", "P": [2, "kW"], "n1": [3000, "rpm"], "d1": [60, "mm"], "d2": [120, "mm"], "C": [300, "mm"], "rib_force": 40}}
```

### `belt_path`

Length of a belt or chain round several pulleys, idler, wrap angles.

In short: pulleys [[x, y, d, "outside"], ...] counterclockwise, length_wanted, move, direction_deg: length, wraps, tensioner

Keys: direction_deg, length_wanted, move, pulleys, unit (mm|m|in)

```json
{"operation": "belt_path", "params": {"pulleys": [[0, 0, 60], [200, 0, 100], [100, 150, 40]]}}
```

### `link_chain`

Round link lifting chain, grade 80, pocket wheel, hoist.

In short: d, grade 80 or 100, load, legs, angle_deg, pockets, T: working load, pocket wheel

Keys: T, angle_deg, d, grade (30|40|60|80|100|120), legs, length, load, pitch, pockets

```json
{"operation": "link_chain", "params": {"d": [10, "mm"], "load": 2000, "legs": 2, "angle_deg": 45, "pockets": 6}}
```

### `toggle_linkage`

Toggle joint, knee lever press, pantograph.

In short: a, b, angle_deg, F or F_out, mu, pin_d, area; or ratio with a (pantograph): gain, stroke

Keys: E, F, F_out, a, angle_deg, area, arms, b, mu, pin_d, ratio

```json
{"operation": "toggle_linkage", "params": {"a": [100, "mm"], "b": [100, "mm"], "angle_deg": 5, "F": 500}}
```

### `earth_data`

Data of the Earth, gravity at a latitude and altitude.

In short: latitude_deg, altitude: g, radii, length of a degree, mass, rotation

Keys: altitude, latitude_deg

```json
{"operation": "earth_data", "params": {"latitude_deg": 45.5, "altitude": 200}}
```

### `mixing`

Alligation, mixture or alloy to a wanted content, cross rule, dilution.

In short: contents, wanted, amount, prices; or amounts: parts of a mixture

Keys: amount, amounts, contents, prices, wanted

```json
{"operation": "mixing", "params": {"contents": [90, 30], "wanted": 60, "amount": 100}}
```
