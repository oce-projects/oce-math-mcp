# Level 25: 3D printing: design of printed parts (walls, fits, snaps, screws, strength), motion of printers, hot end and bed

[All the levels](README.md). Generated page.

## `printer_motion`

### `steps_per_mm`

3D printer steps per millimetre, stepper motor, belt or screw.

In short: drive belt (belt_pitch, pulley_teeth), leadscrew (lead), extruder (drive_diameter, gear_ratio), calibrate (current_steps, requested, measured); motor_steps 200, microsteps 16

Keys: belt_pitch, current_steps, drive (belt|leadscrew|extruder|calibrate), drive_diameter, gear_ratio, lead, measured, microsteps, motor_steps, pulley_teeth, requested

```json
{"operation": "steps_per_mm", "params": {"drive": "calibrate", "current_steps": 93, "requested": 100, "measured": 66.9}}
```

### `trapezoid_move`

Trapezoidal speed profile of an axis, acceleration, time.

In short: distance, feedrate, acceleration, v_start, v_end

Keys: acceleration, distance, feedrate, v_end, v_start

```json
{"operation": "trapezoid_move", "params": {"distance": 20, "feedrate": 100, "acceleration": 1500, "v_start": 10, "v_end": 30}}
```

### `junction_speed`

3D printer corner speed, junction deviation, jerk.

In short: angle_deg or direction_in and direction_out, acceleration, junction_deviation or jerk

Keys: acceleration, angle_deg, direction_in, direction_out, jerk, junction_deviation

```json
{"operation": "junction_speed", "params": {"direction_in": [1, 0], "direction_out": [0.866, 0.5], "acceleration": 3000}}
```

### `input_shaper`

3D printer input shaper against ringing.

In short: shaper zv, zvd, mzv, ei; frequency (ringing), damping, test_frequency

Keys: damping, frequency, max_step_rate, min_frequency, shaper (zv|zvd|mzv|ei), test_frequency

```json
{"operation": "input_shaper", "params": {"shaper": "zv", "frequency": 35, "damping": 0.1, "max_step_rate": 17280, "min_frequency": 20}}
```

### `linear_advance`

3D printer pressure advance.

In short: k, print_speed, line_width, layer_height, filament_diameter, acceleration, e_steps_per_mm, e_jerk

Keys: acceleration, e_jerk, e_steps_per_mm, filament_diameter, k, layer_height, line_width, print_speed

```json
{"operation": "linear_advance", "params": {"k": 0.22, "print_speed": 60, "line_width": 0.45, "layer_height": 0.2, "filament_diameter": 1.75, "acceleration": 3000, "e_steps_per_mm": 139, "e_jerk": 5}}
```

### `delta_kinematics`

Delta 3D printer kinematics, calibration.

In short: radius, diagonal_rod, position or carriages

Keys: carriages, diagonal_rod, position, radius, tower_angle_trim (corrections added to 210, 330, 90 deg)

```json
{"operation": "delta_kinematics", "params": {"radius": 124.0, "diagonal_rod": 250.0, "position": [-50.3, 12.88, 75.3]}}
```

### `corexy`

CoreXY kinematics, belts.

In short: x, y or a, b; feed_x, feed_y, steps_per_mm

Keys: a, b, feed_x, feed_y, steps_per_mm, x, y

```json
{"operation": "corexy", "params": {"feed_x": 100, "feed_y": 100, "steps_per_mm": 80}}
```

### `extrusion_flow`

3D printer extrusion flow, filament, volumetric speed.

In short: print_speed, line_width, layer_height, filament_diameter, max_flow, steps_per_mm, e_steps_per_mm, max_step_rate, length. SI units or [value, unit] from here

Keys: e_steps_per_mm, filament_diameter, layer_height, length, line_width, max_flow, max_step_rate, print_speed, steps_per_mm

```json
{"operation": "extrusion_flow", "params": {"print_speed": 80, "line_width": 0.45, "layer_height": 0.2, "filament_diameter": 1.75}}
```

### `hotend_power`

3D printer hot end: heater power, melt zone, largest volumetric flow.

In short: material, flow or print_speed with line_width and layer_height, melt_length: heater and largest flow

Keys: T_nozzle, T_room, core_share, cp, filament_d, flow, heater_power, k, layer_height, line_width, loss, material (PLA|PETG|ABS|ASA|PC|PA), melt_length, print_speed, rho

```json
{"operation": "hotend_power", "params": {"material": "PLA", "print_speed": [60, "mm/s"], "line_width": [0.45, "mm"], "layer_height": [0.2, "mm"], "heater_power": 40}}
```

### `heated_bed`

Heated bed of a 3D printer: power, heating time, heat losses, current.

In short: width, length, T_bed, mass, power or time, voltage, thickness with supports_span (growth, sag)

Keys: E, T_bed, T_room, cp, emissivity, expansion, insulation, insulation_k, length, load, mass, power, supports_span, thickness, time, voltage, width

```json
{"operation": "heated_bed", "params": {"width": 0.31, "length": 0.31, "T_bed": [100, "C"], "mass": 1.6, "power": 500, "thickness": [4, "mm"], "supports_span": [250, "mm"], "load": 10}}
```

### `extruder_push`

3D printer extruder force, nozzle pressure, filament slipping, gear ratio.

In short: flow, nozzle_d, K, n, motor_torque, ratio, gear_d: pressure in the nozzle, push of the extruder, largest flow

Keys: K, efficiency, filament_d, flow, gear_d, grip, melt_d, melt_length, motor_torque, n, nozzle_d, nozzle_length, ratio

```json
{"operation": "extruder_push", "params": {"flow": [10, "mm3/s"], "nozzle_d": [0.4, "mm"], "K": 4000, "n": 0.5, "motor_torque": 0.1, "ratio": 3, "gear_d": [11, "mm"]}}
```

### `print_job`

3D print time, weight of filament, cost of a print.

In short: volume, area, height, layer_height, line_width, walls, infill, speed, acceleration, max_flow, price: time, mass, filament, cost

Keys: acceleration, area, copies, density, energy_price, filament_d, height, horizontal_area, infill, layer_change, layer_height, line_width, max_flow, power, price, segment, speed, top_bottom, travel_share, volume, walls, warm_up, waste

```json
{"operation": "print_job", "params": {"volume": [60, "cm3"], "area": [220, "cm2"], "height": [50, "mm"], "speed": [100, "mm/s"], "acceleration": 3, "max_flow": [12, "mm3/s"], "price": 22, "power": 120, "energy_price": 0.25}}
```

## `printed_parts`

### `print_wall`

3D-printed wall thickness: nozzle, perimeters, layers, smallest details.

In short: nozzle, layer_height, thickness, use: perimeters and wall

Keys: layer_height, line_width, nozzle, thickness, use (visual|functional|structural|impact|watertight)

```json
{"operation": "print_wall", "params": {"nozzle": [0.4, "mm"], "layer_height": [0.2, "mm"], "thickness": [2, "mm"], "use": "structural"}}
```

### `print_hole`

3D-printed hole or shaft: clearance, tolerance, fit, teardrop, test piece.

In short: d, fit press, snug, sliding, free, print_in_place, hole_error (measured), axis: hole to draw

Keys: axis (vertical|horizontal), clearance, d, fit (press|snug|sliding|free|print_in_place), hole_error, layer_height, material (PLA|PETG|ABS|ASA|PC), scatter, shaft (bought|printed), shaft_error

```json
{"operation": "print_hole", "params": {"d": [8, "mm"], "fit": "sliding", "material": "PETG", "hole_error": [0.25, "mm"], "axis": "horizontal"}}
```

### `print_screw`

Screws in 3D-printed parts: self-tapping hole, heat-set insert, nut pocket, boss, pull-out.

In short: size, method self_tapping, insert, nut, through, force: hole, boss, pull-out, torque

Keys: E, axis (vertical|horizontal), cycles, engagement, force, friction, hole_error, insert_diameter, insert_length, load_type (short|sustained|cyclic), material (PLA|PETG|ABS|ASA|PC|custom), method (self_tapping|insert|nut|through), safety, size, strength, strength_z, temperature

```json
{"operation": "print_screw", "params": {"size": "M3", "method": "self_tapping", "material": "PETG", "engagement": [7, "mm"], "force": 100}}
```

### `print_thread`

3D-printed thread, screw or bolt: clearance and strength.

In short: size, print: printed screw

Keys: E, clearance, cycles, engagement, force, layer_height, load_type (short|sustained|cyclic), material (PLA|PETG|ABS|ASA|PC|custom), print (upright|lying), safety, size, strength, strength_z, temperature

```json
{"operation": "print_thread", "params": {"size": "M12", "material": "PETG", "print": "lying", "force": 200}}
```

### `snap_arm`

Snap-fit hook, clip or latch: strain, length, undercut, closing and opening force.

In short: length, thickness, undercut (one may be missing), width, arms, use: snap hook, strain and forces

Keys: E, arms, friction, lead_angle_deg, length, material (PLA|PETG|ABS|ASA|PC|custom), print (lying|upright), return_angle_deg, strain_limit, taper (none|half_thickness|quarter_width), thickness, undercut, use (once|often), width

```json
{"operation": "snap_arm", "params": {"material": "PETG", "length": [20, "mm"], "undercut": [1, "mm"], "width": [8, "mm"], "arms": 2, "taper": "half_thickness"}}
```

### `snap_ring`

Round snap-fit lid or cap, annular snap: undercut and force.

In short: d, wall, undercut: round lid

Keys: E, d, distance_from_end, elastic (outer|inner), friction, lead_angle_deg, material (PLA|PETG|ABS|ASA|PC|custom), print (lying|upright), return_angle_deg, strain_limit, undercut, use (once|often), wall

```json
{"operation": "snap_ring", "params": {"material": "PETG", "d": [60, "mm"], "wall": [1.6, "mm"], "undercut": [0.8, "mm"]}}
```

### `print_strength`

Strength of a 3D-printed part, bracket or hook: perimeters, infill, layers, creep, heat.

In short: force, arm, b, h or d, wall, infill, layers along or across, load_type short, sustained, cyclic, temperature: stress, largest force

Keys: E, arm, b, cycles, d, force, h, infill, layers (along|across), load (bending|tension), load_type (short|sustained|cyclic), material (PLA|PETG|ABS|ASA|PC|custom), safety, strength, strength_z, stress_concentration, support (cantilever|two_ends), temperature, wall

```json
{"operation": "print_strength", "params": {"force": 50, "arm": [60, "mm"], "b": [20, "mm"], "h": [12, "mm"], "wall": [2, "mm"], "infill": 0.3, "material": "PETG", "load_type": "sustained", "temperature": 35}}
```

### `print_orientation`

Best orientation of the layers of a 3D print for its loads.

In short: sigma_x to tau_xz: which side up

Keys: E, cycles, load_type (short|sustained|cyclic), material (PLA|PETG|ABS|ASA|PC|custom), safety, sigma_x, sigma_y, sigma_z, strength, strength_z, tau_xy, tau_xz, tau_yz, temperature

```json
{"operation": "print_orientation", "params": {"sigma_x": [12, "MPa"], "tau_xy": [3, "MPa"], "material": "PETG"}}
```

### `print_press_fit`

Press fit of a metal shaft, pin or bearing in a 3D-printed hub.

In short: d, D_o, L, interference: shaft in a printed hub

Keys: D_o, E, E_shaft, L, axis (vertical|horizontal), d, friction, interference, material (PLA|PETG|ABS|ASA|PC|custom), retained, safety, scatter, strength, strength_z, temperature

```json
{"operation": "print_press_fit", "params": {"d": [8, "mm"], "D_o": [20, "mm"], "L": [12, "mm"], "material": "PETG"}}
```

### `print_size`

Shrinkage of a 3D print, scale factor, thermal expansion against metal, slots.

In short: size, shrinkage or drawn and measured, T_min, T_max: scale, slots

Keys: T_assembly, T_max, T_min, alpha, alpha_other, drawn, material (PLA|PETG|ABS|ASA|PC), measured, shrinkage, size

```json
{"operation": "print_size", "params": {"size": [200, "mm"], "material": "ASA", "drawn": [100, "mm"], "measured": [99.4, "mm"], "T_min": -10, "T_max": 60, "alpha_other": 1.2e-05}}
```

### `print_overhang`

Overhang, bridge and support limits of a 3D print.

In short: angle_deg, bridge: supports

Keys: angle_deg, bridge, layer_height, limit_deg, line_width, material (PLA|PETG|ABS|ASA|PC), nozzle

```json
{"operation": "print_overhang", "params": {"material": "PETG", "angle_deg": 55, "bridge": [15, "mm"], "layer_height": [0.2, "mm"]}}
```

### `living_hinge`

Living hinge of plastic: thickness, length, strain.

In short: thickness, length, angle_deg

Keys: E, angle_deg, layer_height, length, material (PLA|PETG|ABS|ASA|PC|custom), strain_limit, thickness, use (once|often), width

```json
{"operation": "living_hinge", "params": {"material": "PETG", "thickness": [0.4, "mm"], "angle_deg": 90, "width": [40, "mm"]}}
```
