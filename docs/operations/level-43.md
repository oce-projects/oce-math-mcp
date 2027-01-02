# Level 43: constructions: columns and scaffolds, snow and wind, concrete, timber, stairs; soils, footings, retaining walls

[All the levels](README.md). Generated page.

## `constructions`

### `column_resistance`

Steel column or strut resistance to compression, Eurocode 3.

In short: A, I, L, end or K, fy, curve a0, a, b, c or d, gamma_M1, N: resistance of a real column or scaffold post

Keys: A, E, I, K, L, N, curve (a0|a|b|c|d), end (pinned_pinned|fixed_free|fixed_pinned|fixed_fixed), fy, gamma_M1

```json
{"operation": "column_resistance", "params": {"A": 0.0004534, "I": 1.15857e-07, "L": 2, "fy": 235000000.0, "curve": "c", "gamma_M1": 1.05, "N": 12000}}
```

### `snow_wind_load`

Snow load on a roof and wind load on a building.

In short: mode snow (q_ground, roof_deg) or wind (v_ref, terrain I to V, z, cp, area)

Keys: air_density, area, b_lower, b_upper, cd, cp, drop, exposure, k_r, mode (snow|wind), q_ground, roof_deg, terrain (I|II|III|IV|V), thermal, topography, v_ref, valley, z, z_0, z_min

```json
{"operation": "snow_wind_load", "params": {"mode": "snow", "q_ground": 1500, "roof_deg": 35}}
```

### `concrete_section`

Reinforced concrete section: steel bars, resisting moment.

In short: b, h, d, f_ck, f_yk, A_s, A_s2, M, V: bending resistance, steel needed, shear without stirrups

Keys: A_s, A_s2, M, V, alpha_cc, b, d, d_2, f_ck, f_yk, gamma_c, gamma_s, h

```json
{"operation": "concrete_section", "params": {"b": 0.3, "h": 0.5, "d": 0.45, "A_s": 0.000942, "f_ck": 25000000.0, "f_yk": 450000000.0, "M": 100000, "V": 50000}}
```

### `timber_beam`

Timber wood beam or joist: strength and deflection, Eurocode 5.

In short: b, h, L, q or F, f_mk, f_vk, k_mod, E, q_service, k_def: bending, shear, deflection

Keys: E, F, L, b, f_mk, f_vk, gamma_M, h, k_cr, k_crit, k_def, k_mod, q, q_service

```json
{"operation": "timber_beam", "params": {"b": 0.12, "h": 0.24, "L": 4, "q": 4000, "f_mk": 24000000.0, "f_vk": 4000000.0, "k_mod": 0.8, "E": 11000000000.0, "q_service": 2800, "k_def": 0.6}}
```

### `stairs_ramp`

Stairs and ramps: riser, tread, slope.

In short: height with rise and going (stairs) or run, max_slope (ramp)

Keys: going, height, max_slope, rise, run

```json
{"operation": "stairs_ramp", "params": {"height": 2.9}}
```

### `facade_anchors`

Scaffold and facade anchors, pull of the wind.

In short: wind_pressure, anchor_capacity, spacing_x and spacing_y, area: anchors of a scaffold or a facade

Keys: anchor_capacity, area, height, safety, spacing_x, spacing_y, width, wind_pressure

```json
{"operation": "facade_anchors", "params": {"wind_pressure": 900, "anchor_capacity": 12000, "spacing_x": 3.6, "spacing_y": 2, "area": 150}}
```

### `steel_member`

Steel beam or column check, lateral torsional buckling, bending and axial force, IPE HEA EN 1993.

In short: profile (IPE, HE), fy, L, L_LT, N, M_y, M_z, V, psi or C1, z_g: class, lateral buckling, bending with compression

Keys: C1, C2, C_m, E, L, L_LT, L_y, L_z, M_y, M_z, N, V, fy, gamma_M0, gamma_M1, profile, psi, z_g

```json
{"operation": "steel_member", "params": {"profile": "IPE 300", "fy": [235, "MPa"], "L": 5, "M_y": [60, "kNm"], "V": [50, "kN"], "psi": 0}}
```

### `wind_pressure`

Wind pressure coefficients of walls and roofs, suction at the edges, scaffold with net, sign.

In short: q_p, shape walls, flat_roof, monopitch, duopitch, signboard or scaffold, h, b, d, pitch_deg: wind on each zone, anchors of a scaffold

Keys: anchor_area, anchor_resistance, area, b, d, h, inside, pitch_deg, q_p, shape (walls|flat_roof|monopitch|duopitch|signboard|scaffold), site_factor, solidity, wind_from (low|high)

```json
{"operation": "wind_pressure", "params": {"q_p": 800, "shape": "duopitch", "h": 7, "b": 12, "d": 9, "pitch_deg": 20}}
```

### `seismic_load`

Earthquake: design spectrum, base shear, forces on the floors.

In short: a_g (in g), soil A to E, q, masses, heights, structure; code ec8 or ntc (F0, Tc_star): base shear, floor forces

Keys: F0, T1, Tc_star, a_g, code (ec8|ntc), heights, importance, masses, q, soil (A|B|C|D|E), spectrum (type1|type2), structure (steel_frame|concrete_frame|walls), topography

```json
{"operation": "seismic_load", "params": {"a_g": 0.15, "soil": "C", "q": 2, "masses": [120000, 110000, 70000], "heights": [3, 6, 9]}}
```

### `concrete_service`

Reinforced concrete slab or beam: crack width, deflection, anchorage and lap length.

In short: b, h, d, A_s, M in use, f_ck, bar_d, cover, L, f_yk, creep: cracks, deflection, anchorage of the bars

Keys: A_s, A_s2, L, M, b, b_w, bar_d, cover, creep, d, d_2, f_ck, f_yk, good_bond (yes|no), h, h_f, shape_k, short_term (yes|no), stress, w_max

```json
{"operation": "concrete_service", "params": {"b": 1, "h": 0.2, "d": 0.165, "A_s": [785, "mm2"], "M": [28, "kNm"], "f_ck": [25, "MPa"], "bar_d": [10, "mm"], "cover": [30, "mm"], "L": 4.5, "f_yk": [450, "MPa"]}}
```

### `timber_connection`

Wood joint with bolts, screws or nails, Johansen, steel plate in timber.

In short: fastener bolt, dowel, screw or nail, d, t1, t2, plate, shear, angle1_deg, in_row, a1, k_mod, F: load of a joint in wood

Keys: F, F_ax, a1, angle1_deg, angle2_deg, d, density, f_u, fastener (bolt|dowel|screw|nail), gamma_M, in_row, k_mod, plate (none|thin|thick|centre), predrilled (yes|no), rows, shear (single|double), t1, t2

```json
{"operation": "timber_connection", "params": {"fastener": "bolt", "d": [12, "mm"], "t1": [60, "mm"], "t2": [100, "mm"], "shear": "double", "in_row": 3, "a1": [84, "mm"], "rows": 2, "k_mod": 0.8, "F": [20, "kN"]}}
```

### `timber_checks`

Timber column buckling, notch at a support, compression across the grain, k_crit.

In short: b, h, k_mod with L_ef (side buckling), N, L_y, L_z (column), R, support (bearing), notch_h, notch_x

Keys: E_05, L_ef, L_y, L_z, M, N, R, b, f_c0k, f_c90k, f_mk, f_vk, gamma_M, h, k_c90, k_cr, k_mod, notch_h, notch_slope, notch_x, support, wood (solid|glulam)

```json
{"operation": "timber_checks", "params": {"b": 0.12, "h": 0.24, "k_mod": 0.8, "L_ef": 3.6, "f_mk": [24, "MPa"], "E_05": [7.4, "GPa"], "M": [9, "kNm"], "R": [12, "kN"], "support": 0.1, "f_c90k": [2.5, "MPa"]}}
```

## `soil_foundations`

### `footing_pressure`

Footing: soil pressure under a foundation plinth.

In short: B, L, N, M_B, M_L: pressure under a footing, lift, effective area

Keys: B, L, M_B, M_L, N, q_allow

```json
{"operation": "footing_pressure", "params": {"B": 1.8, "L": 1.8, "N": 400000, "M_B": 60000, "q_allow": 200000}}
```

### `bearing_capacity`

Bearing capacity of the soil, foundation.

In short: B, L, depth, gamma (N/m3), phi_deg with c or c_u, H and N, gamma_R: limit pressure of the soil (EN 1997-1 annex D)

Keys: B, H, L, N, c, c_u, depth, gamma, gamma_R, gamma_deep, phi_deg, q

```json
{"operation": "bearing_capacity", "params": {"B": 1.5, "L": 1.8, "depth": 1, "gamma": 18000, "phi_deg": 30, "c": 0, "N": 400000, "H": 20000, "gamma_R": 2.3}}
```

### `soil_settlement`

Settlement of the soil under a building.

In short: q, B with E_s, or L with layers [[thickness, oedometric modulus], ...]

Keys: B, E_s, L, layers, nu, q, shape_factor, step

```json
{"operation": "soil_settlement", "params": {"q": 100000, "B": 2, "E_s": 15000000.0}}
```

### `earth_pressure`

Earth pressure on a wall, active and passive.

In short: H, gamma (N/m3), phi_deg, delta_deg, backfill_deg, wall_deg, c, q, water_depth with gamma_sat, state active, at_rest or passive

Keys: H, backfill_deg, c, delta_deg, gamma, gamma_sat, phi_deg, q, state (active|at_rest|passive), wall_deg, water_depth

```json
{"operation": "earth_pressure", "params": {"H": 3, "gamma": 18000, "phi_deg": 30, "q": 5000}}
```

### `retaining_wall`

Retaining wall: overturning, sliding, stability.

In short: weights [[N/m, distance from the toe], ...], thrust, thrust_arm, B, mu: overturning, sliding, pressure

Keys: B, mu, passive, q_allow, thrust, thrust_arm, vertical_arm, vertical_thrust, weights

```json
{"operation": "retaining_wall", "params": {"weights": [[60000, 1.4], [25000, 0.4]], "thrust": 30000, "thrust_arm": 1.0, "B": 2.2, "mu": 0.5, "q_allow": 200000}}
```

### `slope_stability`

Stability of a slope, landslide.

In short: slope_deg, phi_deg, c, gamma, z, water_ratio: long uniform slope

Keys: c, gamma, phi_deg, slope_deg, water_ratio, z

```json
{"operation": "slope_stability", "params": {"slope_deg": 20, "phi_deg": 32, "c": 2000, "gamma": 19000, "z": 2, "water_ratio": 0.3}}
```

### `punching_shear`

Punching of a slab or footing around a column.

In short: V, c1, c2, d, rho, f_ck, position inside, edge or corner, soil_pressure (footing): punching

Keys: V, beta, c1, c2, d, f_ck, gamma_c, position (inside|edge|corner), rho, soil_pressure

```json
{"operation": "punching_shear", "params": {"V": [400, "kN"], "c1": 0.3, "d": 0.2, "rho": 0.008, "f_ck": [25, "MPa"]}}
```

### `masonry_wall`

Load bearing masonry wall, brick or block, slenderness, shear.

In short: f_b, f_m or f_k, t, h, L, N, V, rho_n: brick or block wall

Keys: F_c, K, L, M_middle, M_top, N, V, area_load, f_b, f_k, f_m, f_vk0, gamma_M, h, rho_n, t

```json
{"operation": "masonry_wall", "params": {"f_b": [10, "MPa"], "f_m": [5, "MPa"], "t": 0.3, "h": 2.8, "N": [150, "kN"], "V": [15, "kN"]}}
```

### `pile_capacity`

Pile foundation: side friction, tip, group efficiency.

In short: d, layers [{h, gamma, c_u or phi_deg}], water_depth, safety, rows, columns, spacing: pile

Keys: N, N_q, alpha, columns, d, layers, rows, safety, spacing, tip_limit, water_depth

```json
{"operation": "pile_capacity", "params": {"d": 0.6, "layers": [{"h": 6, "gamma": 18000, "c_u": 40000}, {"h": 8, "gamma": 19000, "phi_deg": 32}], "water_depth": 4, "rows": 2, "columns": 2, "spacing": 1.8, "N": [1500, "kN"]}}
```
