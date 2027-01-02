# Level 48: forming, casting, welding heat, hardness; milling machines, cutting tools, laser cutting

[All the levels](README.md). Generated page.

## `forming_molding`

### `sheet_bend`

Bending of sheet metal: bend allowance, flat length, press force.

In short: t, angle_deg (how much the sheet turns), r, K, flanges [outer lengths], Rm with length (force), Re (springback): flat length, force, overbend

Keys: E, K, Re, Rm, angle_deg, die_width, flanges, legs_to (outer_corner|tangent), length, r, t

```json
{"operation": "sheet_bend", "params": {"t": 0.002, "angle_deg": 90, "r": 0.002, "flanges": [0.05, 0.08, 0.05], "Rm": 400000000.0, "length": 0.5, "Re": 250000000.0}}
```

### `sheet_blanking`

Punching and blanking force of sheet metal, clearance.

In short: perimeter or shapes [[perimeter, number], ...], t, Rm: force, clearance

Keys: Rm, clearance_ratio, perimeter, shapes, shear_factor, strip_factor, t

```json
{"operation": "sheet_blanking", "params": {"t": 0.002, "shapes": [[0.36, 1], [0.0251, 6]], "Rm": 400000000.0}}
```

### `deep_drawing`

Deep drawing: blank diameter, force, number of draws.

In short: d, h, t, first_ratio, next_ratio, Rm: blank, number of draws, force

Keys: D, Rm, d, first_ratio, flange_trim, h, next_ratio, t

```json
{"operation": "deep_drawing", "params": {"d": 0.06, "h": 0.08, "t": 0.001, "Rm": 350000000.0}}
```

### `casting`

Metal casting: riser, solidification time, shrinkage.

In short: volume, surface, chvorinov (s/m2), shrinkage, head and gate_time: modulus, riser, solidification, gates

Keys: chvorinov, density, discharge, exponent, gate_time, head, riser_ratio, shrinkage, surface, volume

```json
{"operation": "casting", "params": {"volume": 0.001, "surface": 0.08, "chvorinov": 1500000, "shrinkage": 0.04, "head": 0.15, "gate_time": 6}}
```

### `welding_heat`

Welding heat input, preheat, carbon equivalent.

In short: U, I, speed, efficiency, composition {C, Mn, Cr, Mo, V, Ni, Cu} in %, thickness, preheat, HD (hydrogen of the filler): heat input, carbon equivalent, t8/5, preheat needed

Keys: HD, I, U, composition, efficiency, joint_factor, preheat, speed, thickness

```json
{"operation": "welding_heat", "params": {"U": 26, "I": 240, "speed": 0.006, "efficiency": 0.8, "composition": {"C": 0.18, "Mn": 1.4, "Cr": 0.1}, "thickness": 0.02}}
```

### `hardness_convert`

Hardness conversion HRC HB HV, tensile strength.

In short: one of HV, HB, HRC, Rm; or carbon (%): other scales, strength, hardness after quenching

Keys: HB, HRC, HV, Rm, carbon

```json
{"operation": "hardness_convert", "params": {"HRC": 50}}
```

### `adhesive_joint`

Glued lap joint, adhesive bonding: shear stress, overlap length.

In short: force, width, overlap, t1, t2, E1, E2, G, bond, strength: glued lap joint

Keys: E1, E2, G, bond, force, overlap, safety, strength, t1, t2, width

```json
{"operation": "adhesive_joint", "params": {"force": 2000, "width": [25, "mm"], "overlap": [15, "mm"], "t1": [2, "mm"], "E1": [70, "GPa"], "G": [900, "MPa"], "strength": [25, "MPa"]}}
```

### `coating_thickness`

Electroplating, zinc or nickel plating, anodizing: thickness, time, change of diameter.

In short: metal or kind anodizing, current_density (A/m2), time or thickness, area, d: electroplating

Keys: area, current_density, d, efficiency, kind (plating|anodizing), metal (zinc|nickel|copper_acid|copper_cyanide|chromium_hex|chromium_tri|tin|silver|gold), thickness, time

```json
{"operation": "coating_thickness", "params": {"metal": "zinc", "current_density": 200, "time": [30, "min"], "area": 0.05, "d": [20, "mm"]}}
```

### `temper_equivalent`

Tempering of quenched steel: equivalent time and temperature, hardness after tempering.

In short: T, time, T_new or time_new, curve [[T, hardness], ...], hardness: tempering of steel

Keys: T, T_new, constant, curve, hardness, time, time_new

```json
{"operation": "temper_equivalent", "params": {"T": [550, "C"], "time": [1, "h"], "T_new": [500, "C"], "curve": [[400, 48], [500, 42], [600, 35]]}}
```

## `machine_tools`

### `cnc_machining`

Cutting speed, spindle speed, feed, power for milling, turning and drilling.

In short: D, Vc or n, fz, z, ap, ae, kc, f: speed, feed and power of milling, turning and drilling

Keys: D, Vc, ae, ap, eta, f, fz, kc, mode (turning|milling|drilling), n, z

```json
{"operation": "cnc_machining", "params": {"mode": "milling", "n": [8000, "rpm"], "D": [10, "mm"], "z": 4, "fz": [0.05, "mm"], "ap": [5, "mm"], "ae": [2, "mm"]}}
```

### `milling_force`

Cutting force and spindle power of milling, end mill, chip load.

In short: material, tool_d, teeth, n, feed, depth, width: force, power

Keys: depth, efficiency, feed, feed_per_tooth, kc11, material (aluminium|brass|steel|stainless|plastic|hardwood), mc, n, runout, teeth, tool_d, width

```json
{"operation": "milling_force", "params": {"material": "aluminium", "tool_d": [6, "mm"], "teeth": 2, "n": [18000, "rpm"], "feed": [1200, "mm/min"], "depth": [2, "mm"], "width": [3, "mm"]}}
```

### `tool_deflection`

Deflection of an end mill or boring bar, chatter.

In short: d, overhang, F or kc with mc, ap, fz, holder_stiffness, tolerance: how much a cutter bends

Keys: E, F, ap, core_ratio, d, fz, holder_stiffness, kc, mc, overhang, teeth_engaged, tolerance, width

```json
{"operation": "tool_deflection", "params": {"d": 0.008, "overhang": 0.03, "kc": 1800000000.0, "ap": 0.002, "fz": 4e-05, "tolerance": 2e-05}}
```

### `milled_part`

Milled pocket and thin wall: corner radius, end mill bending, minimum wall.

In short: tool_d or corner_radius, pocket_depth, force, wall_t, wall_h: corner radii, bending of end mill and wall

Keys: E_part, E_tool, corner_radius, force, limit, pocket_depth, tool_d, wall_h, wall_l, wall_t

```json
{"operation": "milled_part", "params": {"pocket_depth": [20, "mm"], "corner_radius": [4, "mm"], "force": 44, "wall_t": [3, "mm"]}}
```

### `gantry_stiffness`

Stiffness of the gantry of a CNC router, deflection of the beam at the tool.

In short: force, span, E, I, J, offset of the tool, ends: deflection of the beam

Keys: E, G, I, J, column_stiffness, ends (fixed|hinged), force, limit, offset, rail_stiffness, span

```json
{"operation": "gantry_stiffness", "params": {"force": 100, "span": 0.4, "E": [70, "GPa"], "I": [60, "cm4"], "J": [80, "cm4"], "offset": 0.1, "limit": [0.02, "mm"]}}
```

### `rail_load`

Linear rails and carriages: load, static safety and life.

In short: force_x, force_y, force_z, point, rail_spacing, carriage_spacing, C, C0: load of four carriages, life

Keys: C, C0, carriage_spacing, distance, force_x, force_y, force_z, point, rail_spacing, reference_km, shock, weight

```json
{"operation": "rail_load", "params": {"force_x": 100, "force_y": 60, "force_z": -80, "point": [0, 0, -0.1], "rail_spacing": 0.15, "carriage_spacing": 0.12, "C": 8000, "C0": 12000, "distance": [2, "m/min"]}}
```

### `laser_spot`

Laser cutter or engraver: focus spot, power density, cutting depth, eye safety distance.

In short: power, wavelength, beam_d with focal_length or spot_d, speed, absorption, thickness: spot, depth, fastest cut, danger to the eye

Keys: M2, T_change, absorption, beam_d, contour, cp, divergence_mrad, exposure_limit, focal_length, latent, power, rho, speed, spot_d, thickness, wavelength

```json
{"operation": "laser_spot", "params": {"power": 1000, "wavelength": [1070, "nm"], "spot_d": [0.1, "mm"], "absorption": 0.4, "rho": 7850, "cp": 600, "T_change": 1500, "latent": 270000, "thickness": [3, "mm"], "contour": 2, "exposure_limit": 50}}
```

### `machining_time`

Machining time of a part: turning, facing, milling, drilling, passes, batch, cost.

In short: cuts [{kind turn, face, mill or drill, length, width, D, speed (m/min) or n, f or fz, teeth, stock, depth}], batch, setup, machine_rate: time and cost of a part

Keys: batch, cuts, load_time, machine_rate, rapid, setup, tool_change

```json
{"operation": "machining_time", "params": {"cuts": [{"kind": "turn", "length": 0.1, "D": 0.04, "speed": 150, "f": 0.0002, "stock": 0.004, "depth": 0.002}, {"kind": "drill", "length": 0.03, "D": 0.01, "speed": 25, "f": 0.00015, "holes": 4}], "batch": 20, "setup": [30, "min"], "load_time": 60, "machine_rate": 45}}
```

### `workholding_force`

Clamping force of a vise, clamps or chuck to hold a workpiece.

In short: kind vise, clamps or chuck, force, lift, torque with radius, mu, safety, height with arm, jaw_mass with n: clamping force

Keys: arm, clamps, contact_area, force, height, jaw_mass, jaws, kind (vise|clamps|chuck), lift, mu, mu_base, n, pitch, pressure_limit, radius, safety, screw_d, torque

```json
{"operation": "workholding_force", "params": {"kind": "vise", "force": 800, "lift": 200, "screw_d": [20, "mm"], "pitch": [4, "mm"], "contact_area": [1500, "mm2"], "pressure_limit": [60, "MPa"]}}
```

### `drilling_tapping`

Drilling thrust and torque, tapping torque, tap hole diameter.

In short: kind drill (d, f, n, kc11, mc, depth, pilot_d, peck) or tap (size, kc11, engagement): thrust, torque, time, hole

Keys: P, breaking_torque, d, depth, engagement, f, kc11, kind (drill|tap), mc, n, peck, pilot_d, point_deg, size

```json
{"operation": "drilling_tapping", "params": {"d": [10, "mm"], "f": [0.15, "mm"], "kc11": [1700, "MPa"], "n": [1000, "rpm"], "depth": [30, "mm"]}}
```

### `chatter_lobes`

Chatter, stability lobes, vibration of milling: stable depth of cut and best speed.

In short: process milling or turning, frequency, stiffness, damping, kt, kr, teeth, d, width, n, depth: stable depth at every speed

Keys: angle_deg, d, damping, depth, frequency, kr, kt, mass, milling (down|up), n, n_max, n_min, process (milling|turning), stiffness, teeth, width

```json
{"operation": "chatter_lobes", "params": {"frequency": 800, "stiffness": [8, "N/um"], "damping": 0.04, "kt": [700, "MPa"], "kr": 0.3, "teeth": 3, "d": [12, "mm"], "width": [6, "mm"], "n": [12000, "rpm"], "depth": [1, "mm"]}}
```

### `axis_drive`

Stepper motor for an axis with ball screw or belt: torque, speed, lost steps.

In short: type screw or belt, mass, force, speed, acceleration, lead or pulley_d, holding_torque, motor_current, inductance, supply_voltage, motor_inertia: torque of the stepper, lost steps, resonance

Keys: acceleration, efficiency, force, friction, holding_torque, inductance, lead, mass, microsteps, motor_current, motor_inertia, pulley_d, ratio, resistance, rotor_teeth, screw_d, screw_length, speed, steps, supply_voltage, type (screw|belt), vertical (yes|no)

```json
{"operation": "axis_drive", "params": {"type": "screw", "mass": 5, "force": 50, "speed": 0.05, "acceleration": 1, "lead": [8, "mm"], "holding_torque": 1.2, "motor_current": 2.8, "inductance": 0.003, "supply_voltage": 36, "motor_inertia": 3e-05}}
```
