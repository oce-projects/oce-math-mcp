# Level 53: seals, flanges, standard parts: O-rings, SAE and PN flanges, motor faces, screws, bearings; bars, tubes, splines

[All the levels](README.md). Generated page.

## `seals_flanges`

### `oring_size`

Size of a standard O-ring, AS568 dash number.

In short: dash (AS568 number) or d1 inner diameter with d2 section, series as568 or metric, count: size of an O-ring, or the nearest ones

Keys: count, d1, d2, dash, series

```json
{"operation": "oring_size", "params": {"d1": [50, "mm"], "d2": [3.53, "mm"], "count": 3}}
```

### `oring_select`

Choose the O-ring for a cylinder, piston, rod or face seal from bore and pressure, back-up ring, groove.

In short: kind piston, rod, face_internal or face_external, D (bore, rod, or groove of a face seal), p, moving, gap or hole and shaft zones, series, d2, both_sides: O-ring, hardness for the pressure, back-up rings and groove

Keys: D, both_sides, d2, gap, hole, kind (piston|rod|face_internal|face_external), moving, p, series, shaft

```json
{"operation": "oring_select", "params": {"kind": "piston", "D": [80, "mm"], "p": [250, "bar"], "moving": true}}
```

### `oring_gap`

Extrusion gap of an O-ring, pressure held.

In short: p, gap (bore minus piston), moving, silicone: extrusion, that is the pressure held by 70 and 90 Shore and by a back-up ring

Keys: gap, moving, p, silicone

```json
{"operation": "oring_gap", "params": {"p": [250, "bar"], "gap": [0.1, "mm"]}}
```

### `oring_groove`

Check of an O-ring groove, squeeze and fill.

In short: dash or d1 and d2, kind, D, depth, width, moving, swell: check of a groove already drawn (squeeze, fill, stretch)

Keys: D, d1, d2, dash, depth, kind (piston|rod|face_internal|face_external), moving, swell, width

```json
{"operation": "oring_groove", "params": {"dash": 214, "kind": "face_internal", "D": [31.9, "mm"], "depth": [2.8, "mm"], "width": [4.5, "mm"]}}
```

### `oring_material`

O-ring material for a fluid and temperature, NBR FKM EPDM.

In short: fluid, t_min, t_max, moving: NBR, HNBR, FKM, EPDM, VMQ, PTFE

Keys: fluid (mineral_oil|water|water_glycol|phosphate_ester|synthetic_ester|vegetable_oil|petrol|brake_fluid|air|steam), moving, t_max, t_min

```json
{"operation": "oring_material", "params": {"fluid": "mineral_oil", "t_min": -20, "t_max": 90}}
```

### `sae_flange`

SAE four bolt hydraulic flange 3000 and 6000 psi.

In short: size or Q with v_max, p, series 3000 or 6000: four-bolt flange of ISO 6162, holes, screws, O-ring, opening force

Keys: Q, class, p, series, size, v_max

```json
{"operation": "sae_flange", "params": {"Q": [200, "L/min"], "v_max": 5, "p": [210, "bar"]}}
```

### `square_flange`

Square hydraulic flange ISO 6164.

In short: size or Q with v_max, p: square flange of ISO 6164, 250 and 400 bar

Keys: Q, class, p, size, v_max

```json
{"operation": "square_flange", "params": {"Q": [500, "L/min"], "v_max": 5, "p": [300, "bar"]}}
```

### `pn_flange`

Pipe flange EN 1092 PN 16, bolt circle, holes.

In short: DN with PN, p, or a measured D or bolt_circle: pipe flange of EN 1092-1, PN 6 to 100

Keys: D, DN, PN, bolt_circle, p

```json
{"operation": "pn_flange", "params": {"DN": 50, "p": [30, "bar"]}}
```

### `flange_bolts`

Bolts of a flange or cover under pressure, opening force.

In short: p, D_seal, bolt, n, class: force that opens a flange or a cover, preload and torque

Keys: D_seal, bolt, class, gasket_force, k, n, p, preload_share

```json
{"operation": "flange_bolts", "params": {"p": [40, "bar"], "D_seal": [102, "mm"], "bolt": "M16", "n": 4}}
```

### `threaded_sleeve`

Threaded sleeve to weld, ASME B16.11.

In short: size, class 3000 or 6000: sleeve to weld, ASME B16.11

Keys: class (3000|6000), size

```json
{"operation": "threaded_sleeve", "params": {"size": "1/2", "class": 3000}}
```

### `eye_bolt`

Eye bolt for lifting DIN 580.

In short: mass, n, angle_deg from the vertical: eye bolt of DIN 580

Keys: angle_deg, mass, n, size

```json
{"operation": "eye_bolt", "params": {"mass": 1500, "n": 4, "angle_deg": 45}}
```

### `lip_seal`

Radial shaft seal, oil seal lip size, speed limit and friction of a gearbox shaft.

In short: d of the shaft, n, material NBR or FKM, count: size ISO 6194, speed, friction

Keys: D, T_oil, count, d, lip_force, material (NBR|FKM), mu, n

```json
{"operation": "lip_seal", "params": {"d": [15, "mm"], "n": [300, "rpm"]}}
```

## `standard_parts`

### `circlip`

Circlip, retaining ring Seeger DIN 471 472, groove in a steel or printed plastic part.

In short: shaft or bore, heavy, Re (30 to 70 MPa for a printed plastic), edge, layers, F: ring and groove of DIN 471 and 472, load of the groove

Keys: F, Re, bore, edge, heavy, layers (along_axis|flat), safety, shaft

```json
{"operation": "circlip", "params": {"bore": [21, "mm"], "Re": [45, "MPa"], "edge": [3, "mm"], "F": 100}}
```

### `motor_frame`

Motor flange and shaft dimensions, NEMA 17 23 34 stepper face, IEC frame PAM 71 80 90 B5 B14, pilot and bolt circle.

In short: frame NEMA23 or IEC80 to IEC315M, mount B5, B14, B3, poles, torque: shaft, key, face, feet

Keys: frame, mount (B5|B14|B3), poles, shaft, torque

```json
{"operation": "motor_frame", "params": {"frame": "NEMA23", "torque": 2}}
```

### `screw_space`

Screw, bolt, nut and washer dimensions ISO, clearance hole, counterbore, space for the wrench or spanner, distance from a wall.

In short: size M2 to M36, head hex, socket, countersunk, button or low_head, tool, material: head, nut, washer, holes, counterbore, room for the spanner

Keys: fit (fine|medium|coarse), gap, head (hex|socket|countersunk|button|low_head), material (steel|cast_iron|aluminium|plastic), size, tool (socket|open|key)

```json
{"operation": "screw_space", "params": {"size": "M8", "head": "hex"}}
```

### `bearing_size`

Bearing dimensions table 608 6001 6204 NU210 22210, needle, cylindrical roller, spherical roller, self aligning, crossed roller, thin section, miniature, linear bearing LM8UU, load rating and speed.

In short: designation (6204, NU210, 22210, HK2020), or d with D_max, C_needed and type (ball, linear, cylindrical_roller, spherical_roller, self_aligning_ball, needle, drawn_cup, crossed_roller, toroidal_roller, thin_ball, miniature_ball)

Keys: C_needed, D_max, d, designation, type

```json
{"operation": "bearing_size", "params": {"designation": "NU210"}}
```

### `gearbox_heat`

Temperature of a gearbox, heat loss of the housing, quantity of oil or grease, pressure in a sealed box.

In short: P_in, efficiency, area, wall, k_wall, T_max, inner_volume, lubricant: temperature, oil or grease, pressure

Keys: P_in, T_max, ambient, area, assembly_temperature, duty, efficiency, extra_loss, fill, h, inner_volume, k_wall, lubricant (oil|grease), parts_volume, wall

```json
{"operation": "gearbox_heat", "params": {"P_in": 60, "efficiency": 0.9, "area": 0.02, "wall": [5, "mm"], "inner_volume": [120, "cm3"], "parts_volume": [60, "cm3"]}}
```

### `part_size`

Dimensions of screws, nuts, washers and pins by ISO, DIN or UNI standard: torx, cheese, pan, square and flange heads, shoulder screw, head across flats, nyloc self-locking nut, cap nut, T slot nut, set screw, spring washer, taper washer for UPN channels, dowel pin, split pin, E clip, tapping screw, plug; face of a CETOP hydraulic valve, mounting holes of an ISO 15552 pneumatic cylinder, ANSI flange bolt circle in inches, pump flange SAE pilot, cutting ring fitting, bonded washer, pipe clamp, cable gland, KF vacuum flange, profiled linear rail and block, thrust bearing, trapezoidal thread, 19 inch rack, holes of an axial fan, MIDI fuse, hose clamp, DIN rail, rod end, helicoil insert.

In short: standard and size, or search (torx, flange, self-locking, set): 200 standards of screws, nuts, washers, pins, plugs, springs, hydraulic and electric parts

Keys: kind, search, size, standard

```json
{"operation": "part_size", "params": {"standard": "ISO 14583", "size": "M4"}}
```

### `thread_size`

Metric thread with coarse or fine pitch: stress area, tapping drill, list of fine pitches.

In short: size (M10 or M10x1), grade, force: coarse and fine pitches, drill, stress area, strength

Keys: force, grade (4.6|4.8|5.6|5.8|6.8|8.8|10.9|12.9), pitch, safety, size

```json
{"operation": "thread_size", "params": {"size": "M10x1", "grade": "8.8", "force": [20, "kN"]}}
```

### `set_screw_hold`

Set screw or grub screw holding torque on a motor shaft.

In short: size, shaft, count, torque, seat, T_needed: torque held by set screws

Keys: T_needed, count, grip, mu_point, safety, seat (round|flat|dimple), shaft, size, torque

```json
{"operation": "set_screw_hold", "params": {"size": "M3", "shaft": [6.35, "mm"], "count": 2, "T_needed": 0.5}}
```

### `case_gasket`

Gasket between two halves of a case, printed TPU gasket or cord: squeeze, groove, force, distance of the screws.

In short: section round or rectangular, width, height, hardness, squeeze, length, screws, flange_width, lip: groove, least flange, force, screw spacing

Keys: E, flange_E, flange_thickness, flange_width, flatness, groove, hardness, height, length, lip, pressure, printed, screw_force, screws, section (round|rectangular), set_share, squeeze, width

```json
{"operation": "case_gasket", "params": {"section": "rectangular", "width": [2, "mm"], "height": [2, "mm"], "hardness": 85, "squeeze": 0.15, "length": 0.36, "screws": 12, "flange_width": [12, "mm"], "flange_thickness": [8, "mm"]}}
```

### `motor_mount_heat`

Heat from a motor through its mount: aluminium plate, thermal pad or conductive filament between stepper motor and plastic case.

In short: P, R_motor_air, area, layers [[mm, W/(m K), name]], R_case_air: temperatures

Keys: P, R_case_air, R_motor_air, T_motor_max, ambient, area, layers, softening

```json
{"operation": "motor_mount_heat", "params": {"P": 9, "R_motor_air": 5.3, "area": [26, "cm2"], "layers": [[1, 3, "pad"], [5, 160, "aluminium"]], "R_case_air": 1.5, "T_motor_max": 80}}
```

### `seat_pressure`

Pressure under a screw head or nut, is a washer needed, large washer on plastic.

In short: size, head, washer normal, large or none, count, F or torque, material or p_allow: pressure under the head

Keys: E, F, count, head, hole, k, load_type (sustained|short), material, p_allow, safety, size, strength, strength_z, torque, washer (normal|large|none)

```json
{"operation": "seat_pressure", "params": {"size": "M5", "F": 800, "washer": "large", "material": "PETG"}}
```

## `semifinished_parts`

### `stock_weight`

Weight of a bar, tube, sheet or plate; bars to buy, cutting, offcut, cost.

In short: shape (round, hexagon, flat, tube, square_tube, angle, sheet, disc, ring...), its sizes, length, count, material or density, bar_length, kerf, price: weight, bars to buy

Keys: D, a, b, bar_length, clamp, count, d, density, kerf, length, material, price, shape (round|square|hexagon|octagon|flat|tube|square_tube|rectangular_tube|angle|sheet|disc|ring|ball), t, width

```json
{"operation": "stock_weight", "params": {"shape": "tube", "D": [48.3, "mm"], "t": [3.2, "mm"], "length": 1.2, "count": 14, "bar_length": 6}}
```

### `involute_spline`

Involute spline DIN 5480 W 30x1.25x22, serration, size over pins.

In short: reference_d, module, teeth, T, length, p_allowed, pin: sizes of shaft and hub, size over pins, pressure

Keys: T, length, load_share, module, p_allowed, pin, reference_d, teeth

```json
{"operation": "involute_spline", "params": {"reference_d": [30, "mm"], "module": [1.25, "mm"], "teeth": 22, "T": [200, "N*m"], "length": [25, "mm"], "p_allowed": [60, "MPa"]}}
```

### `spring_wire`

Tensile strength of spring wire by diameter, music wire.

In short: grade SL, SM, SH, d, stress, load static or dynamic: strength of the wire, stress allowed

Keys: d, grade (SL|SM|SH), load (static|dynamic), stress

```json
{"operation": "spring_wire", "params": {"grade": "SH", "d": [2, "mm"], "stress": [700, "MPa"]}}
```

### `blind_rivet`

Blind pop rivet: hole, grip, number.

In short: d, sheets [t, ...], F_shear, F_pull, shear_each, pull_each (sheet of the maker), safety, grip_max: number, hole, grip, pitch

Keys: F_pull, F_shear, d, grip_max, pull_each, safety, shear_each, sheet_strength, sheets

```json
{"operation": "blind_rivet", "params": {"d": [4, "mm"], "sheets": [[1.5, "mm"], [2, "mm"]], "F_shear": 3000, "shear_each": 1500}}
```

### `stainless_screw`

Tightening torque of stainless steel screws A2-70 A4-80.

In short: size, class 50, 70 or 80, mu, use, F: torque and preload of A2 and A4 screws

Keys: F, class, head_d, mu, size, use

```json
{"operation": "stainless_screw", "params": {"size": "M8", "mu": 0.2, "F": 5000, "class": "70"}}
```
