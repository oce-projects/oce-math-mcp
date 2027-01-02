# Level 52: hydraulic parts: intensifiers, dampers, coolers, tube exchangers, ports, blind holes, threads, lugs; machine elements

[All the levels](README.md). Generated page.

## `hydraulic_parts`

### `pressure_intensifier`

Pressure intensifier, multiplier.

In short: D piston, d plunger, stroke, p_out, volume to press, air share, time: ratio, stroke needed to compress oil and air, flows

Keys: D, air, bulk_modulus, d, efficiency, p_out, stroke, time, volume

```json
{"operation": "pressure_intensifier", "params": {"D": [200, "mm"], "d": [50, "mm"], "stroke": [250, "mm"], "p_out": [1500, "bar"], "volume": [2, "L"], "air": 0.01, "time": 30}}
```

### `accumulator_damper`

Accumulator that damps the shock of a valve.

In short: Q, D bore, L of the pipe, p1 working, p2 allowed (gauge), source open or closed: accumulator that stops the shock of a closing valve

Keys: D, L, Q, p0, p1, p2, rho, source (open|closed)

```json
{"operation": "accumulator_damper", "params": {"Q": [170, "L/min"], "D": [34, "mm"], "L": 20, "p1": [100, "bar"], "p2": [120, "bar"]}}
```

### `oil_cooler`

Oil cooler, heat exchanger of a hydraulic unit.

In short: power or pump_power with heat_share, oil_flow, oil_in, water_flow, water_in (C), U: heat, temperatures, UA and surface

Keys: U, c, heat_share, oil_flow, oil_in, power, pump_power, rho, water_flow, water_in

```json
{"operation": "oil_cooler", "params": {"pump_power": 30000, "heat_share": 0.3, "oil_flow": [100, "L/min"], "oil_in": 50, "water_flow": [40, "L/min"], "water_in": 20, "U": 400}}
```

### `port_select`

Threaded port and fitting size for a flow, BSP.

In short: Q, v_max, kinds G, SAE, square250, square400: smallest threaded port or flange

Keys: Q, kinds, v_max

```json
{"operation": "port_select", "params": {"Q": [300, "L/min"], "v_max": 5}}
```

### `blind_hole`

Depth of a blind tapped hole.

In short: size (M10, M10x1 or G 1/2), length of thread, thickness: drill, depth of the hole and of the point, metal left

Keys: length, point_deg, runout_pitches, size, thickness

```json
{"operation": "blind_hole", "params": {"size": "M10", "length": [15, "mm"], "thickness": [30, "mm"]}}
```

### `thread_shear`

Stripping of a thread, engaged length, pull-out.

In short: size, length of thread, Rm_screw, Rm_hole, F: stripping of the thread against the strength of the screw, length needed

Keys: F, Rm_hole, Rm_screw, length, safety, shear_ratio, size

```json
{"operation": "thread_shear", "params": {"size": "M10", "length": [10, "mm"], "Rm_screw": [800, "MPa"], "Rm_hole": [250, "MPa"], "F": 10000}}
```

### `lifting_lug`

Lifting lug, eye plate, shackle.

In short: F on one lug, t, width, hole, edge (centre to rim), pin, Rm, safety, height, angle_in, angle_out, weld throat: weakest section and allowed load

Keys: F, Rm, angle_in, angle_out, edge, height, hole, pin, safety, t, weld, width

```json
{"operation": "lifting_lug", "params": {"F": 5000, "t": [12, "mm"], "width": [80, "mm"], "hole": [25, "mm"], "edge": [35, "mm"], "pin": [20, "mm"], "Rm": [360, "MPa"], "height": [45, "mm"], "angle_in": 30, "weld": [5, "mm"]}}
```

### `bend_thrust`

Thrust of a pressurised pipe at an elbow.

In short: p, D bore, angle_deg, Q: force of the pressure on a bend or on a hose joint

Keys: D, Q, angle_deg, p, rho

```json
{"operation": "bend_thrust", "params": {"p": [250, "bar"], "D": [19, "mm"], "angle_deg": 90}}
```

### `wound_roll`

Length and diameter of a wound roll of sheet or film.

In short: core, thickness and one of turns, outer, length: strip, hose or tape wound in a spiral

Keys: core, length, outer, thickness, turns

```json
{"operation": "wound_roll", "params": {"core": [100, "mm"], "thickness": [20, "mm"], "turns": 5}}
```

### `power_unit`

Complete hydraulic power unit: pump, motor, tank, pipes.

In short: pumps [{name, flow, p, kind variable or fixed}], swing, tank, ambient, start, end, time, element_diameter, element_length: a whole power unit from the flow sucked by the pumps: oil and tank (5-6 times the flow of a minute), pipes, heat, cooler, heaters

Keys: ambient, element_diameter, element_length, end, k, level, oil_temperature, pumps, start, swing, tank, time, times_flow

```json
{"operation": "power_unit", "params": {"pumps": [{"name": "main", "flow": [100, "L/min"], "p": [180, "bar"], "kind": "variable"}], "swing": [40, "L"], "ambient": 30, "start": 5, "end": 25, "time": [3, "h"], "element_diameter": [54, "mm"], "element_length": [600, "mm"]}}
```

### `hand_pump`

Hand pump: strokes and lever force.

In short: volume to move, displacement of a stroke, strokes_per_minute, p: strokes and time

Keys: displacement, p, strokes_per_minute, volume

```json
{"operation": "hand_pump", "params": {"volume": [1, "L"], "displacement": [10, "cm3"], "p": [100, "bar"]}}
```

### `shell_tube_exchanger`

Shell and tube heat exchanger: number of tubes, shell diameter, baffles, LMTD correction.

In short: tube and shell {flow, T_in, T_out, rho, mu, k, cp, fouling}, d_o, wall, length, passes, tubes: size, U, pressure drop

Keys: baffle_spacing, d_o, k_wall, layout (triangular|square), length, passes, pitch, shell, shell_diameter, tube, tubes, wall

```json
{"operation": "shell_tube_exchanger", "params": {"tube": {"flow": 2, "T_in": 20, "T_out": 35, "rho": 996, "mu": 0.0009, "k": 0.61, "cp": 4180}, "shell": {"flow": 2.5, "T_in": 80, "rho": 840, "mu": 0.006, "k": 0.13, "cp": 2100}, "d_o": [19, "mm"], "wall": [1.65, "mm"], "length": 2.4, "passes": 4}}
```

## `machine_elements`

### `universal_joint`

Universal joint, cardan or Hooke joint: uneven speed, angle, two joints with a middle shaft.

In short: angle_deg, n, T, J; angle2_deg and yokes for two joints: ripple of speed, torque, bending moment

Keys: J, T, angle2_deg, angle_deg, n, yokes (aligned|crossed)

```json
{"operation": "universal_joint", "params": {"angle_deg": 20, "n": [1000, "rpm"], "T": 50, "J": 0.01}}
```

### `geneva_wheel`

Geneva wheel, Maltese cross, intermittent motion: sizes, dwell, acceleration.

In short: slots, centre, n, J, T_load, pin_d: sizes, time of turn and rest, acceleration, force on the pin

Keys: J, T_load, centre, clearance, n, pin_d, slots

```json
{"operation": "geneva_wheel", "params": {"slots": 6, "centre": [100, "mm"], "n": [60, "rpm"], "J": 0.01}}
```

### `shock_absorber`

Industrial shock absorber or bumper to stop a mass: stroke, energy, effective mass, deceleration.

In short: mass, v (or drop; or J, omega, radius), force, stroke or deceleration_max, per_hour: energy, force, effective mass

Keys: J, deceleration_max, drop, efficiency, force, mass, omega, per_hour, radius, stroke, v

```json
{"operation": "shock_absorber", "params": {"mass": 100, "v": 1.5, "force": 500, "stroke": [50, "mm"], "per_hour": 600}}
```

### `gas_spring`

Gas spring or gas strut for a lid, hatch or door: force, length, stroke, places of the ends.

In short: mass, cog, lid_point, frame_point [x, y] from the hinge, open_deg, handle, springs, force: gas spring of a lid, force of the hand

Keys: T_cold, T_hot, cog, force, frame_point, handle, hold_from_deg, lid_point, margin, mass, open_deg, progression, springs

```json
{"operation": "gas_spring", "params": {"mass": 12, "cog": [[300, "mm"], 0], "lid_point": [[200, "mm"], 0], "frame_point": [[40, "mm"], [-180, "mm"]], "open_deg": 90, "handle": [600, "mm"]}}
```

### `leaf_spring`

Leaf spring, laminated spring, flat strip spring: stiffness, stress, number of leaves.

In short: F or deflection, length, b, t, leaves, full_leaves, type, strength: deflection, stiffness, stress

Keys: E, F, b, deflection, full_leaves, leaves, length, safety, strength, t, type (cantilever|semi_elliptic)

```json
{"operation": "leaf_spring", "params": {"F": 200, "length": [300, "mm"], "b": [40, "mm"], "t": [4, "mm"], "leaves": 5, "strength": [900, "MPa"]}}
```

### `linear_motor`

Linear motor: thrust at the peak and rms, current, coil temperature for a move.

In short: mass, stroke, v, a, dwell, force, incline_deg, k_force, R, R_th: thrust, rms, current, heat

Keys: R, R_th, T_max, a, ambient, attraction, dwell, force, friction, incline_deg, k_force, mass, stroke, v

```json
{"operation": "linear_motor", "params": {"mass": 10, "stroke": 0.5, "v": 2, "a": 20, "dwell": 0.2, "k_force": 60, "R": 2, "R_th": 0.3}}
```

### `hydrostatic_pad`

Hydrostatic bearing pad: pressure, oil flow, gap, stiffness, pump power.

In short: load, R, r, supply, mu, gap, n: recess pressure, oil flow, stiffness, power

Keys: R, gap, load, mu, n, r, ratio, supply

```json
{"operation": "hydrostatic_pad", "params": {"load": 20000, "R": [60, "mm"], "r": [30, "mm"], "supply": [6, "MPa"], "mu": 0.03, "gap": [0.05, "mm"], "n": [300, "rpm"]}}
```

### `magnetic_bearing`

Active magnetic bearing, electromagnet that holds a shaft: force, stiffness, saturation.

In short: turns, pole_area, gap, current or bias, load, mass: force, N/A, negative stiffness, saturation

Keys: B_max, angle_deg, bias, current, gap, load, mass, pole_area, turns

```json
{"operation": "magnetic_bearing", "params": {"turns": 200, "bias": 2, "pole_area": [4, "cm2"], "gap": [0.5, "mm"], "load": 100, "mass": 5}}
```

### `face_seal`

Mechanical face seal of a pump: balance ratio, pv, heat of the faces.

In short: d_out, d_in, d_balance, pressure, n, spring_pressure, pv_max, flow: balance, face pressure, pv, heat

Keys: cp_rho, d_balance, d_in, d_out, flow, friction, n, pressure, pressure_shape, pv_max, spring_pressure

```json
{"operation": "face_seal", "params": {"d_out": [60, "mm"], "d_in": [50, "mm"], "d_balance": [52, "mm"], "pressure": [1, "MPa"], "n": [3000, "rpm"], "pv_max": 20000000.0}}
```

### `slewing_ring`

Slewing ring, turntable bearing of a crane: moment, axial load, balls, bolts.

In short: F_axial, F_radial, M, d, balls, contact_deg, C0, bolts, bolt_circle: worst ball, static safety, bolts, torque

Keys: C0, F_axial, F_radial, M, ball_max, balls, bolt_circle, bolt_force, bolts, contact_deg, d, friction

```json
{"operation": "slewing_ring", "params": {"F_axial": 5000, "M": 8000, "d": [500, "mm"], "balls": 60, "bolts": 24, "bolt_circle": [560, "mm"], "C0": 400000}}
```

### `cone_taper`

Cone and taper 1:20 or 7/24: angle, diameters, sine bar, compound angle of two tilts, torque held by a cone.

In short: two of D, d, length with taper (1:20, 7/24) or angle_deg; F; sine_bar; or tilt1_deg, tilt2_deg: cone, sine bar, compound angle

Keys: D, F, angle_deg, d, friction, length, sine_bar, taper, tilt1_deg, tilt2_deg, tolerance_deg

```json
{"operation": "cone_taper", "params": {"taper": "7/24", "D": [44.45, "mm"], "length": [65.4, "mm"], "F": 10000, "sine_bar": [100, "mm"]}}
```
