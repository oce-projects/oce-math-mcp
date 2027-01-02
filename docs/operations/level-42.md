# Level 42: bearings, bushings, shafts, screws and guides; gears, belts, chains, ropes, brakes

[All the levels](README.md). Generated page.

## `bearings_drives`

### `shaft_reactions`

Loads on the two bearings of a shaft, reactions and bending moment.

In short: support_a, support_b, forces [{x, y, z, moment_y, moment_z}]: load on each bearing and largest bending moment

Keys: forces, support_a, support_b

```json
{"operation": "shaft_reactions", "params": {"support_a": 0, "support_b": 0.2, "forces": [{"x": 0.08, "y": -1200, "z": 440}, {"x": 0.27, "y": -600}]}}
```

### `shaft_torsion_bending`

Shaft: diameter for torque and bending, shear stress, twist angle, power transmitted.

In short: T or P with n, M, d (d_i) or sigma_allow, criterion: stress of a shaft or its diameter

Keys: G, L, M, P, T, criterion (von_mises|tresca), d, d_i, n, sigma_allow

```json
{"operation": "shaft_torsion_bending", "params": {"d": 0.041275, "T": [366.2, "Nm"], "M": 487.7, "sigma_allow": 120000000.0}}
```

### `critical_speed`

Critical whirling speed of a shaft.

In short: d, L, masses [[kg, position]], n: whirling speed of a shaft on two bearings

Keys: E, L, d, d_i, masses, n, rho

```json
{"operation": "critical_speed", "params": {"d": 0.03, "L": 0.5, "masses": [[4, 0.25]], "n": [1500, "rpm"]}}
```

### `bearing_life`

Rolling bearing life L10, dynamic load, reliability, modified life ISO 281, contamination, lubrication.

In short: C, P or Fr with Fa, type ball or roller, n, L10h_req; C0 and f0 (deep groove); reliability; C_u, e_C, viscosity, d_m (oil and dirt, ISO 281): life of a rolling bearing

Keys: C, C0, C_u, Fa, Fr, L10h_req, P, X, Y, a1, d_m, e_C, f0, n, p, reliability, type (ball|roller), viscosity

```json
{"operation": "bearing_life", "params": {"C": 50900, "Fr": 3500, "Fa": 1000, "C0": 24000, "f0": 13.2, "type": "ball", "n": [800, "rpm"], "reliability": 96, "C_u": 1850, "e_C": 0.5, "viscosity": [20, "cSt"], "d_m": [65, "mm"]}}
```

### `bearing_spectrum`

Bearing life with loads that change, static safety.

In short: segments [[load, speed, share of the time], ...], type ball or roller, C, C0, life_required: equivalent load, life, static safety

Keys: C, C0, a1, life_required, segments, static_load, type (ball|roller)

```json
{"operation": "bearing_spectrum", "params": {"C": 14000, "C0": 8000, "segments": [[3000, [1500, "rpm"], 0.3], [1500, [1500, "rpm"], 0.7]], "life_required": [10000, "h"]}}
```

### `journal_bearing`

Plain journal bearing with oil film: friction, Sommerfeld number.

In short: mu, r, c, l, W, N or rpm: Sommerfeld number, friction torque, loss

Keys: D, N, P, W, c, l, mu, r, rpm

```json
{"operation": "journal_bearing", "params": {"D": 0.05, "c": 2.5e-05, "l": 0.04, "mu": 0.03, "rpm": 1800.0, "W": 2000.0}}
```

### `bushing_wear`

Wear and life of a plain bushing, pv.

In short: F, d, L, n or swing_deg with cycles_per_second; wear_rate in mm3/(N m), wear_allowed: life in hours; p_limit, v_limit, pv_limit (MPa m/s)

Keys: F, L, cycles_per_second, d, life_required, mu, n, p_limit, pv_limit, swing_deg, v_limit, wear_allowed, wear_rate

```json
{"operation": "bushing_wear", "params": {"F": 400, "d": 0.02, "L": 0.02, "n": [60, "rpm"], "wear_rate": 2e-06, "wear_allowed": 0.0002, "life_required": [2000, "h"], "mu": 0.15, "pv_limit": 1.0}}
```

### `linear_motion`

Ball screw and linear guide: torque, life, speed.

In short: kind screw (F, lead, C, n, root_diameter, free_length, support; nut_stiffness, support_stiffness, preload, temperature_rise) or guide (C, F, type, speed): life in km, torque, buckling, critical speed, stiffness

Keys: C, E, F, efficiency, expansion, free_length, kind (screw|guide), lead, n, nut_stiffness, preload, rho, root_diameter, speed, support (fixed_free|supported_supported|fixed_supported|fixed_fixed), support_stiffness, temperature_rise, type (ball|roller)

```json
{"operation": "linear_motion", "params": {"kind": "screw", "F": 2000, "lead": [5, "mm"], "C": 15000, "root_diameter": [17, "mm"], "free_length": [500, "mm"], "n": [1000, "rpm"], "nut_stiffness": [300, "N/um"], "support_stiffness": [150, "N/um"], "preload": 1000, "temperature_rise": 10}}
```

### `shaft_coupling`

Shaft coupling, jaw or bellows coupling, split hub, clamping collar, torsional resonance.

In short: kind elastic (torque, service_factor, stiffness, J_motor, J_load) or clamp (d, screws, size, grade): size, natural frequency, torque of a split hub

Keys: J_load, J_motor, d, excitation, grade (4.6|4.8|5.6|5.8|6.8|8.8|10.9|12.9), kind (elastic|clamp), length, mu, peak_torque, rated_torque, ratio, safety, screw_force, screw_use, screws, service_factor, size, stiffness, torque

```json
{"operation": "shaft_coupling", "params": {"torque": 5, "stiffness": 500, "J_motor": 0.0002, "J_load": 0.0005, "rated_torque": 10}}
```

### `bearing_pair`

Pair of tapered roller or angular contact bearings, axial load, face to face, back to back.

In short: Fr_A, Fr_B, Fa, Y_A, Y_B, C_A, C_B, n, type: thrust that tapered or angular bearings give each other, life

Keys: C_A, C_B, Fa, Fr_A, Fr_B, X, Y_A, Y_B, e_A, e_B, life_required, n, type (roller|ball)

```json
{"operation": "bearing_pair", "params": {"Fr_A": 5200, "Fr_B": 6800, "Fa": 1600, "Y_A": 1.6, "Y_B": 1.48, "C_A": 68800, "C_B": 83900, "n": [1000, "rpm"]}}
```

### `oil_film`

Elastohydrodynamic lubrication, oil film thickness of gears and rollers, lambda ratio.

In short: kind line or point, F, length, R_x, speed, viscosity, roughness_1: oil film between rolling surfaces

Keys: E1, E2, F, R_x, R_y, kind (line|point), length, nu1, nu2, pressure_viscosity, roughness_1, roughness_2, speed, viscosity

```json
{"operation": "oil_film", "params": {"kind": "line", "F": 20000, "length": [20, "mm"], "R_x": [10, "mm"], "speed": 10, "viscosity": 0.02, "roughness_1": [0.4, "um"]}}
```

### `spindle_stiffness`

Spindle on two bearings: stiffness at the nose, bearing distance.

In short: d, span, overhang, k_front, k_rear, force: stiffness at the nose, best span

Keys: E, bearing_dn, d, d_i, d_nose, dn_limit, force, friction_torque, k_front, k_rear, n, overhang, span

```json
{"operation": "spindle_stiffness", "params": {"d": [30, "mm"], "span": [120, "mm"], "overhang": [50, "mm"], "k_front": [200, "N/um"], "k_rear": [100, "N/um"], "force": 200, "n": [12000, "rpm"], "dn_limit": 600000, "friction_torque": 0.02}}
```

## `gears_belts`

### `gear_spur`

Spur gear: module, teeth, centre distance, forces, tooth bending stress of Lewis.

In short: m, z1, z2, b, T1 or P with n1, alpha_deg, beta_deg, Y: size, forces, bending stress of the teeth

Keys: P, T1, Y, alpha_deg, b, beta_deg, m, n1, z1, z2

```json
{"operation": "gear_spur", "params": {"m": 0.004233, "z1": 16, "z2": 72, "P": 14910.0, "n1": [1750, "rpm"], "b": 0.0381, "Y": 0.3}}
```

### `gear_contact`

Contact pressure of gear teeth, pitting, Hertz.

In short: m, z1, z2, b, T1, sigma_allow: contact stress of the teeth (pitting)

Keys: E1, E2, T1, alpha_deg, b, load_factor, m, nu1, nu2, sigma_allow, z1, z2

```json
{"operation": "gear_contact", "params": {"m": 0.002, "z1": 18, "z2": 54, "b": 0.02, "T1": 10, "sigma_allow": 1100000000.0}}
```

### `bevel_gear`

Bevel gear forces and geometry.

In short: m, z1, z2, shaft_angle_deg, b, T1: cone angles and forces

Keys: P, T1, alpha_deg, b, m, n1, shaft_angle_deg, z1, z2

```json
{"operation": "bevel_gear", "params": {"m": 0.003, "z1": 20, "z2": 40, "b": 0.02, "T1": 30}}
```

### `belt_drive`

Belt drive, pulley: tension, length, power.

In short: D, d, C, n, P, mu, groove_deg, m_l: length, wrap, tensions of flat and V belts

Keys: C, D, P, d, groove_deg, m_l, mu, n

```json
{"operation": "belt_drive", "params": {"D": [400, "mm"], "d": [150, "mm"], "C": [800, "mm"], "n": [1450, "rpm"], "P": [11, "kW"], "mu": 0.3}}
```

### `rope_drum`

Winch: rope, drum, pulley, lifting force, hoist.

In short: load, parts (falls of rope), rope_diameter, drum_diameter, breaking_load, speed, rope_length with drum_length

Keys: breaking_load, drum_diameter, drum_length, load, parts, rope_diameter, rope_length, sheave_efficiency, speed

```json
{"operation": "rope_drum", "params": {"load": 10000, "parts": 2, "rope_diameter": 0.008, "drum_diameter": 0.2, "breaking_load": 40000, "speed": 0.1, "rope_length": 30, "drum_length": 0.3}}
```

### `brake_clutch`

Disc brake and clutch torque, friction plates.

In short: kind disc (r_o, r_i, faces, theory), band (wrap_deg, r) or block (r); mu, F or torque_needed; inertia and omega: stop time and heat

Keys: F, cp, faces, heated_mass, inertia, kind (disc|band|block), load_torque, mu, omega, r, r_i, r_o, theory (uniform_wear|uniform_pressure), torque_needed, wrap_deg

```json
{"operation": "brake_clutch", "params": {"kind": "disc", "mu": 0.35, "F": 2000, "r_o": 0.08, "r_i": 0.05, "faces": 2, "inertia": 0.5, "omega": 150, "heated_mass": 1.2}}
```

### `gear_tooth`

Gear tooth thickness, profile shift, span measurement, measurement over pins, backlash, undercut.

In short: m, z1, z2, x1, x2, beta_deg, a, thinning, pin_d: profile shift, span over teeth, over pins, backlash

Keys: a, addendum, alpha_deg, b, beta_deg, dedendum, k1, k2, m, pin_d, thinning, x1, x2, z1, z2

```json
{"operation": "gear_tooth", "params": {"m": [3, "mm"], "z1": 12, "z2": 24, "x1": 0.6, "x2": 0.36}}
```

### `gear_strength`

Gear strength ISO 6336: tooth root bending, pitting, safety factor.

In short: m, z1, z2, x1, x2, b, T1 or P with n1, K_A, K_V, K_beta, sigma_F_lim, sigma_H_lim: ISO 6336 safety of root and flank

Keys: E, K_A, K_V, K_alpha, K_beta, P, S_F_min, S_H_min, T1, a, addendum, alpha_deg, b, beta_deg, dedendum, m, n1, nu, rack_radius, sigma_F_lim, sigma_H_lim, x1, x2, z1, z2

```json
{"operation": "gear_strength", "params": {"m": [3, "mm"], "z1": 20, "z2": 60, "b": [30, "mm"], "T1": 100, "sigma_F_lim": [430, "MPa"], "sigma_H_lim": [1500, "MPa"]}}
```

### `timing_belt`

Toothed timing belt GT2 HTD: length, teeth, tension, stretch, frequency to tighten it.

In short: pitch, z1, z2, center or belt_teeth, force or torque, strand_stiffness, mass_per_length: toothed belt length, tension, stretch

Keys: belt_teeth, center, force, loop, mass_per_length, n1, pitch, pretension, span, strand_stiffness, tension_allowed, torque, z1, z2

```json
{"operation": "timing_belt", "params": {"pitch": [2, "mm"], "z1": 20, "z2": 60, "center": [150, "mm"], "torque": 0.4, "tension_allowed": 150}}
```

## `reducers`

### `worm_gear`

Worm gear: efficiency, forces, self-locking.

In short: m, z1, z2, d1, mu, T1 or P with n1: ratio, efficiency, self-locking, forces, heat

Keys: P, T1, alpha_deg, d1, m, mu, n1, z1, z2

```json
{"operation": "worm_gear", "params": {"m": 0.004, "z1": 1, "z2": 40, "d1": 0.04, "mu": 0.06, "P": 370, "n1": [1400, "rpm"]}}
```

### `cycloidal_drive`

Cycloidal reducer: ratio, disc profile, force on the pins, contact pressure.

In short: pins, pin_circle, pin_diameter, eccentricity, width, torque, output_pins, output_circle, points: ratio, forces, lobe

Keys: E, contact_allowable, discs, eccentricity, efficiency, n, output_circle, output_pin_diameter, output_pins, pin_circle, pin_diameter, pins, points, poisson, torque, width

```json
{"operation": "cycloidal_drive", "params": {"pins": 12, "pin_circle": [80, "mm"], "pin_diameter": [8, "mm"], "eccentricity": [2, "mm"], "width": [10, "mm"], "torque": 50, "output_pins": 6, "output_circle": [45, "mm"], "output_pin_diameter": [6, "mm"], "n": [1500, "rpm"], "points": 12}}
```

### `strain_wave_gear`

Harmonic drive, strain wave gear: ratio, average torque, life.

In short: ratio or teeth, cycle [[torque, output rpm, s]], pause, rated_torque, limits: mean torque, life

Keys: average_limit, cycle, efficiency, life_wanted, momentary_limit, momentary_torque, pause, peak_limit, rated_life, rated_speed, rated_torque, ratio, stiffness, teeth_circular, teeth_flex

```json
{"operation": "strain_wave_gear", "params": {"ratio": 120, "cycle": [[400, 7, 0.3], [320, 14, 3], [200, 7, 0.4]], "pause": 0.2, "rated_torque": 294}}
```

### `planetary_gear`

Planetary epicyclic gear train: ratio, speeds.

In short: N_s, N_r, two of omega_s, omega_r, omega_c: speeds of the train; differential

Keys: N_r, N_s, mode (planetary|differential), omega_L, omega_R, omega_c, omega_r, omega_s

```json
{"operation": "planetary_gear", "params": {"mode": "planetary", "N_s": 60, "N_r": 100, "omega_s": 0.5, "omega_c": -0.25}}
```

### `internal_gear`

Internal gear and ring gear geometry, interference, centre distance.

In short: m, z1, z2, x1, x2, ring_tip: ring and pinion, interferences

Keys: alpha_deg, backlash, m, ring_tip, x1, x2, z1, z2

```json
{"operation": "internal_gear", "params": {"m": [3, "mm"], "z1": 16, "z2": 24, "x2": 0.5}}
```

### `planetary_design`

Design a planetary gearbox: number of teeth of sun, planets and ring, assembly, torque on the planets.

In short: ratio or z_sun with z_planet, m, planets, ring_max, T_in, n: teeth that assemble, forces, torque, efficiency

Keys: T_in, count, load_share, m, mu, n, planets, ratio, ring_max, tolerance, z_min, z_planet, z_sun

```json
{"operation": "planetary_design", "params": {"ratio": 5, "m": [1, "mm"], "z_min": 17, "T_in": 1.2, "n": [600, "rpm"]}}
```

### `plastic_gear`

3D printed or plastic gear pair that holds a power: spur, helical, herringbone or bevel, module, width, tooth stress, temperature, life, PLA PETG nylon.

In short: P or T1, n1, ratio, teeth spur, helical, herringbone or bevel, material1, lubrication, hours, print_axis

Keys: E1, E2, K_A, P, T1, a, a_max, ambient, b, b_max, beta_deg, cycles, duty, hours, housing (open|vented|closed), housing_area, layer_share, lubrication (dry|grease|oil), m, material1, material2, mu, n1, print_axis (vertical|horizontal), ratio, reversing, safety, sigma_F_lim, softening1, softening2, strength1, strength2, teeth (spur|helical|herringbone|bevel), wear_rate, x1, x2, z1, z2

```json
{"operation": "plastic_gear", "params": {"T1": 0.5, "n1": [300, "rpm"], "ratio": 3, "material1": "PETG", "lubrication": "grease", "hours": 500}}
```
