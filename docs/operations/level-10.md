# Level 10: mechanics: structures, stress, dynamics, cams

[All the levels](README.md). Generated page.

## `eng_structures`

### `hooke_elastic`

Elongation, stress and strain of a bar pulled or pressed, Hooke law.

Keys: A, E, F, G, L, epsilon, gamma, nu, sigma, tau

```json
{"operation": "hooke_elastic", "params": {"E": [200, "GPa"], "nu": 0.3, "F": [10, "kN"], "A": [100, "mm2"], "L": [2, "m"]}}
```

### `beam_calc`

Beam: deflection, bending moment, shear force, reactions, bending stress; simply supported, cantilever, fixed.

Keys: E, F, I, L, W, a, c, load (point|uniform), q, support (simply_supported|cantilever|fixed_fixed)

```json
{"operation": "beam_calc", "params": {"support": "simply_supported", "load": "point", "L": [2, "m"], "F": [5, "kN"], "E": [210, "GPa"], "I": [800, "cm4"]}}
```

### `continuous_beam`

Continuous beam on several supports, moments on the supports, reactions.

Keys: EI, left (pinned|fixed), right (pinned|fixed), settlements, spans ([{L, w, P: [[force, position]], EI}])

```json
{"operation": "continuous_beam", "params": {"EI": 10000000.0, "left": "pinned", "right": "pinned", "spans": [{"L": 4, "w": 110250.0}, {"L": 5, "w": 110250.0}]}}
```

### `plate_bending`

Flat plate under pressure, circular or rectangular: deflection and stress.

Keys: E, a, b, h, nu, q, shape (circle|rectangle), support (clamped|simply_supported)

```json
{"operation": "plate_bending", "params": {"shape": "circle", "support": "simply_supported", "a": 0.4, "h": 0.01, "E": 200000000000.0, "nu": 0.3, "q": 50000.0}}
```

### `truss`

Truss with pinned bars: axial forces, reactions, displacements.

Keys: A, E, loads, members, nodes, supports

```json
{"operation": "truss", "params": {"nodes": [[0, 0], [4, 0], [2.0, 1.5]], "members": [[1, 2], [2, 3], [1, 3]], "supports": [[1, 1, 1], [2, 0, 1]], "loads": [[3, 0, -20000.0]], "E": 210000000000.0, "A": 0.0005}}
```

### `frame`

Frame with rigid joints, 2D or 3D: moments, forces, displacements, portal, settlement of a support, temperature.

In short: axial force, shear, moment and torsion of every member, settlements, dT with alpha

Keys: A, E, G, I, Iy, Iz, J, alpha, dT, loads, member_loads, members, nodes, nu, orientation, settlements, supports

```json
{"operation": "frame", "params": {"E": 210000000000.0, "A": 0.005, "I": 8e-06, "nodes": [[0, 0], [2, 0]], "members": [[1, 2]], "supports": [[1, 1, 1, 1]], "loads": [[2, 5000, 0, 0]]}}
```

### `frame_vibration`

Natural frequencies of a frame, machine or structure, modal analysis, resonance.

In short: natural frequencies), catenary cables (from span, length, sag or tension), Euler buckling, torsion of non-circular sections, pressure vessels

Keys: A, E, G, I, Iy, Iz, J, divisions, excitation, masses, members, modes, nodes, nu, rho, supports

```json
{"operation": "frame_vibration", "params": {"nodes": [[0, 0, 0], [0.5, 0, 0], [0.5, 0.5, 0], [0, 0.5, 0], [0, 0, 0.6], [0.5, 0, 0.6], [0.5, 0.5, 0.6], [0, 0.5, 0.6]], "members": [[1, 5], [2, 6], [3, 7], [4, 8], [5, 6], [6, 7], [7, 8], [8, 5]], "supports": [[1, 1, 1, 1, 1, 1, 1], [2, 1, 1, 1, 1, 1, 1], [3, 1, 1, 1, 1, 1, 1], [4, 1, 1, 1, 1, 1, 1]], "masses": [[5, 1.0], [6, 1.0]], "E": [70, "GPa"], "nu": 0.33, "A": [640, "mm2"], "Iy": [9, "cm4"], "Iz": [9, "cm4"], "J": [1.4, "cm4"], "rho": 2700, "divisions": 3, "excitation": 40}}
```

### `cable_catenary`

Hanging cable, catenary: sag, tension, length.

Keys: H, L, T0, mode (span_length|span_sag|span_tension), sag, v, w

```json
{"operation": "cable_catenary", "params": {"mode": "span_length", "w": 1.0, "H": 0.0035355339095084286, "L": 50.0000005, "v": 50.0}}
```

### `euler_buckling`

Buckling of a slender column, critical load of Euler.

Keys: A, E, F, I, K, L, Sy, end (pinned_pinned|fixed_free|fixed_pinned|fixed_fixed)

```json
{"operation": "euler_buckling", "params": {"operation": "euler_buckling", "params": {"E": [210, "GPa"], "I": [142, "cm^4"], "L": 4, "end": "pinned_pinned"}}}
```

### `torsion_section`

Torsion of open and closed sections, thin wall tube, profile.

Keys: A_m, D, D_e, D_i, G, L, R, R_e, R_i, T, a, b, p, q, shape (circle|annulus|ellipse|equilateral_triangle|rectangle|thin_open|thin_closed), t, walls

```json
{"operation": "torsion_section", "params": {"shape": "circle", "D": [50, "mm"], "T": [1.5, "kNm"], "L": [2000, "mm"], "G": [80, "GPa"]}}
```

### `pressure_vessel`

Pressure vessel, pipe or cylinder under pressure: hoop stress, wall thickness.

Keys: Sy, d_i, d_o, ends (closed|open), p, p_o, r_i, r_o, shape (cylinder|sphere), t

```json
{"operation": "pressure_vessel", "params": {"shape": "cylinder", "ends": "closed", "p": 1100000.0, "d_i": 0.4, "t": 0.005, "Sy": 235000000.0}}
```

### `steel_profile`

Steel section by name: I beams IPE HEA HEB, channels UPN UPE, hollow sections square rectangular and round tube, angles, T, flat bar, round bar, bent sheet U and C, weight for each metre, moment of inertia, weldment profiles.

In short: profile (IPE 200, UPE 100, SHS 60x4, L 50x5, FL 50x5, RD 20, T 50x6, U 40x40x3 and C 60x30x10x2 bent) or series with W_needed: A, I, W, mass, class

Keys: A_needed, I_needed, W_needed, bend_radius, forming (hot|cold), fy, length, plastic (yes|no), profile, rho, series

```json
{"operation": "steel_profile", "params": {"profile": "IPE 200", "fy": [235, "MPa"]}}
```

## `eng_stress`

### `stress_criterion`

Equivalent stress, Von Mises, Tresca, safety factor, yield.

Keys: Sy, sx, sy, sz, txy, tyz, tzx

```json
{"operation": "stress_criterion", "params": {"Sy": [250, "MPa"], "sx": 80000000.0, "sy": -40000000.0, "sz": 25000000.0, "txy": 30000000.0, "tyz": -15000000.0, "tzx": 10000000.0}}
```

### `strain_analysis`

Strain gauge rosette, principal strains, transformation.

Keys: E, angles_deg, ea, eb, ec, ex, ey, gxy, mode (transform|rosette), nu, rosette (rectangular|delta), theta_deg

```json
{"operation": "strain_analysis", "params": {"mode": "rosette", "rosette": "delta", "ea": 0.0009, "eb": 0.00015, "ec": -0.00035, "E": 200000000000.0, "nu": 0.3}}
```

### `stress_concentration`

Stress concentration at a hole or notch.

Keys: a, b, mode (circular_hole|elliptical_hole), r, rho, sigma, sigma_x, sigma_y, theta_deg

```json
{"operation": "stress_concentration", "params": {"mode": "circular_hole", "sigma_x": 100000000.0, "sigma_y": 0.0, "a": 0.01, "r": 0.02, "theta_deg": 63.02}}
```

### `thermal_stress`

Stress of a part that is heated and cannot expand, thermal expansion.

Keys: A, E, L, T1, T2, alpha, dT, gap, mode (free|bar|plate), nu

```json
{"operation": "thermal_stress", "params": {"mode": "bar", "alpha": 2.25e-05, "T1": [70, "F"], "T2": [170, "F"], "E": 72390000000.0, "L": 0.0762, "gap": 5.08e-05}}
```

### `fatigue_life`

Fatigue: endurance, cycles to failure, Goodman, S-N curve.

Keys: Se, Se_prime, Sut, Sy, blocks, d, delta_sigma, delta_sigma_C, delta_tau, delta_tau_C, f, gamma_Ff, gamma_Mf, kb, kd, kf, load (bending|axial|torsion), mode (endurance|mean_stress|sn_life|ec3|miner), reliability, sigma_a, sigma_m, surface (ground|machined|hot_rolled|as_forged)

```json
{"operation": "fatigue_life", "params": {"mode": "sn_life", "Sut": 827400000.0, "Se": 413700000.0, "f": 0.82, "sigma_a": 413700000.0}}
```

### `contact_hertz`

Contact pressure between balls, cylinders and planes, Hertz.

Keys: E1, E2, F, L, R1, R2, geometry (sphere|cylinder), nu1, nu2

```json
{"operation": "contact_hertz", "params": {"geometry": "cylinder", "F": 100.0, "R1": 0.01, "E1": 210000000000.0, "nu1": 0.3, "L": 0.02, "R2": -0.010000000000010001}}
```

### `interference_fit`

Press fit, shrink fit, interference between shaft and hub: pressure, torque, heating to assemble.

Keys: D_o, E_hub, E_shaft, L, Re_hub, Rz_hub, Rz_shaft, alpha_hub, clearance, d, d_i, delta, mu, n, nu_hub, nu_shaft, rho

```json
{"operation": "interference_fit", "params": {"d": [50, "mm"], "D_o": [100, "mm"], "delta": [60, "um"], "E_hub": [205, "GPa"], "nu_hub": 0.3, "mu": 0.12, "L": [60, "mm"], "Rz_hub": [6, "um"], "Rz_shaft": [4, "um"], "n": [6000, "rpm"], "rho": 7850, "Re_hub": [355, "MPa"]}}
```

### `material_lookup`

Properties of a material: density, elastic modulus, yield strength of steel, aluminium, copper, plastics.

Keys: material, t

```json
{"operation": "material_lookup", "params": {"material": "S355", "t": [30, "mm"]}}
```

## `eng_dynamics`

### `kinematics_dynamics`

Motion, acceleration, projectile, force, work, energy, momentum, collision, circular motion.

Keys: Cs, I_m, M, Omega_p, P, R, T, a, angle_deg, d, dE, e, g, h, h0, k, m, m1, m2, mode (projectile|uniform_acceleration|energy|rotation|steiner|circular|collision|orbit|gyroscope|flywheel), mu, omega, omega_max, omega_mean, omega_min, r, r_a, r_p, r_target, s, shape, t, v, v0, v1, v2, x

```json
{"operation": "kinematics_dynamics", "params": {"mode": "flywheel", "shape": "disk", "m": 50, "R": 0.3, "omega_max": [1600, "rpm"], "omega_min": [1400, "rpm"]}}
```

### `vibration_1dof`

Natural frequency and vibration of a mass on a spring, damping, resonance, isolation.

Keys: F0, c, f, k, m, omega, zeta

```json
{"operation": "vibration_1dof", "params": {"m": 1.0, "k": 400.0, "c": 4.0, "F0": 10.0, "omega": 15.0}}
```

### `control_system`

Step response of first and second order systems, damping ratio, PID.

Keys: K, Ku, L, T, Tu, controller (P|PI|PID), den, method (ultimate|step), mode (second_order|margins|pid_zn), num, wn, zeta

```json
{"operation": "control_system", "params": {"mode": "pid_zn", "method": "step", "controller": "PID", "K": 2, "L": 30, "T": 300}}
```

### `rolling`

Rolling without slipping, wheel or ball on a slope.

Keys: F, I, g, m, mode (incline|force), mu_s, r, r_g, theta_deg, v

```json
{"operation": "rolling", "params": {"mode": "incline", "m": 0.2, "r": 0.01, "r_g": 0.006325, "theta_deg": 30.0}}
```

### `friction`

Friction on a slope, wedge, screw thread, belt around a drum, brake.

Keys: C_rr, F, F_w, N, alpha_deg, b, d_c, d_m, l, mode (inclined_plane|leadscrew|rolling_resistance), mu, mu_c, push (parallel|horizontal), r, theta_deg

```json
{"operation": "friction", "params": {"mode": "leadscrew", "F": 10000.0, "d_m": 0.032, "l": 0.006, "mu": 0.15, "mu_c": 0.12, "d_c": 0.05}}
```

### `linkage`

Four-bar linkage and slider-crank mechanism: positions, speeds.

Keys: Q, a, angle_deg, assembly, b, beta_deg, g, h, l, mode (grashof|four_bar|slider_crank|quick_return), omega, omega2, r, rpm, theta2_deg

```json
{"operation": "linkage", "params": {"mode": "four_bar", "theta2_deg": 40.0, "omega2": 12.0, "assembly": -1, "a": 1.0, "b": 3.5, "g": 4.0, "h": 3.0}}
```

### `rotor_balance`

Balancing of a rotating wheel or rotor, correction masses.

Keys: G, M, masses, mode (unbalance|iso_grade), n_rpm, omega, planes, r_correction

```json
{"operation": "rotor_balance", "params": {"mode": "iso_grade", "G": 2.5, "M": 100.0, "omega": 314.2}}
```

### `reference_frames`

Rotating frames, Coriolis and centrifugal acceleration, Foucault.

Keys: A, I, Lambda, Omega, Omega_dot, T, V, a, alpha, dT_dt, m, mode (galilean|rotation|rotating|euler_rigid_body), omega, r, t, theta, torque, v

```json
{"operation": "reference_frames", "params": {"mode": "rotating", "Omega": [0, 0, 2], "r": [1, 0, 0], "v": [0, 3, 0]}}
```

### `gravitation`

Gravity, orbit, satellite, escape velocity, Kepler.

Keys: A, L, M, Phi_G, R, T_rot, center, latitude_deg, m, m1, m2, m_test, masses, mode (two_bodies|point_masses|sphere|ring|rotating_body|gauss|potential_difference|gravitomagnetism|gw_inspiral), mu, normal, omega, point, r, r1, r2, rho, shell, v, z

```json
{"operation": "gravitation", "params": {"mode": "rotating_body", "mu": 398600000000000.0, "R": 6371000.0, "T_rot": 86160.0, "latitude_deg": 0.0}}
```

### `orbit_position`

Position of a satellite or planet along its orbit.

In short: a body on its orbit (Kepler)

Keys: a, e, i_deg, mean_anomaly_deg, mu, node_deg, periapsis_deg, time_since_periapsis

```json
{"operation": "orbit_position", "params": {"a": 26600000, "e": 0.74, "time_since_periapsis": 7200, "i_deg": 63.4}}
```

### `cam_profile`

Cam and follower: motion law, lift, acceleration, pressure angle, undercut, spring needed.

In short: lift, rise_deg, dwell_deg, return_deg, law (cycloidal, poly_345, valve), n, base_radius, follower roller or flat, roller_radius, mass, stiffness, preload: acceleration, pressure angle, smallest radius, contact

Keys: E, base_radius, dwell_deg, follower (roller|flat), force, law, lift, mass, n, nu, offset, points, preload, return_deg, return_law, rise_deg, roller_radius, stiffness, width

```json
{"operation": "cam_profile", "params": {"lift": [10, "mm"], "rise_deg": 90, "dwell_deg": 30, "n": [300, "rpm"], "base_radius": [30, "mm"], "roller_radius": [10, "mm"], "mass": 1, "stiffness": 5000, "preload": 100, "width": [10, "mm"]}}
```

### `vehicle_suspension`

Suspension spring of a motorcycle, kart or car, sag, damper, dive in braking.

In short: sprung_mass on a wheel, sag, frequency or k_spring, motion_ratio, travel, damping_ratio, tyre_stiffness, deceleration with mass, cg_height, wheelbase

Keys: anti_dive, cg_height, damping_ratio, deceleration, frequency, k_spring, mass, motion_ratio, preload, sag, sprung_mass, travel, tyre_stiffness, unsprung_mass, wheelbase, wheels

```json
{"operation": "vehicle_suspension", "params": {"sprung_mass": 85, "sag": [35, "mm"], "motion_ratio": 0.45, "travel": [120, "mm"], "deceleration": 8, "mass": 230, "cg_height": 0.6, "wheelbase": 1.4, "wheels": 1}}
```
