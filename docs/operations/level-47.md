# Level 47: boats, aircraft, drones, rockets: stability, propellers, hover; turbines, nozzles; brazing, erosion, fire, conveyors

[All the levels](README.md). Generated page.

## `boats_aircraft`

### `hull_stability`

Stability of a boat, metacentric height, heel.

In short: mass, waterplane_inertia or length and beam, draft or KB, KG, heel_deg, moved_mass with moved_distance: GM and righting moment

Keys: KB, KG, beam, draft, free_surface_inertia, heel_deg, length, mass, moved_distance, moved_mass, rho, waterplane_coefficient, waterplane_inertia

```json
{"operation": "hull_stability", "params": {"mass": 1800, "length": 6.2, "beam": 2.2, "draft": 0.4, "KG": 0.8, "heel_deg": 10, "moved_mass": 160, "moved_distance": 0.8}}
```

### `hull_resistance`

Resistance and power of a boat hull, planing.

In short: mode displacement (speed, waterline_length, wetted_area, residuary_coefficient) or planing (mass, power or speed, crouch_c)

Keys: crouch_c, mass, mode (displacement|planing), nu, power, propulsive_efficiency, residuary_coefficient, rho, roughness_allowance, speed, waterline_length, wetted_area

```json
{"operation": "hull_resistance", "params": {"speed": [5, "kn"], "waterline_length": 7, "wetted_area": 13, "residuary_coefficient": 0.002}}
```

### `propeller`

Propeller of a boat or aircraft: thrust, diameter, pitch, slip.

In short: mode disc (thrust or power, D, v, rho), coefficients (K_T, K_Q, n, D) or pitch (n, slip, v or pitch)

Keys: D, K_Q, K_T, mode (disc|coefficients|pitch), n, pitch, power, rho, slip, thrust, v

```json
{"operation": "propeller", "params": {"mode": "disc", "thrust": 900, "D": 0.33, "v": 4, "rho": 1025}}
```

### `anchor_chain`

Anchor chain length and holding force.

In short: depth, weight_per_length (N/m in water), horizontal_force or wind_speed with wind_area, anchor_mass with holding_power: chain to let out

Keys: anchor_mass, depth, drag_coefficient, holding_power, horizontal_force, weight_per_length, wind_area, wind_speed

```json
{"operation": "anchor_chain", "params": {"depth": 6, "weight_per_length": 12, "wind_speed": 15, "wind_area": 6, "anchor_mass": 12, "holding_power": 15}}
```

### `flight_performance`

Aircraft: stall speed, range, climb, glide.

In short: mass, S, span, Cd0, oswald, CL_max, speed, power, bank_deg, battery_energy or fuel_mass: glide, stall, power, climb, range

Keys: CL_max, Cd0, S, bank_deg, battery_energy, fuel_mass, mass, oswald, power, propeller_efficiency, rho, span, specific_consumption, speed

```json
{"operation": "flight_performance", "params": {"mass": 450, "S": 12, "span": 9, "Cd0": 0.03, "CL_max": 1.7, "speed": 45, "power": 60000, "bank_deg": 30, "battery_energy": [20, "kWh"]}}
```

### `multirotor_hover`

Drone quadcopter: hover power, thrust, flight time.

In short: mass, payload, rotors, D, figure_of_merit, battery_energy, max_thrust of a rotor: hover power and time

Keys: D, battery_energy, drive_efficiency, figure_of_merit, mass, max_thrust, payload, rho, rotors, usable_fraction

```json
{"operation": "multirotor_hover", "params": {"mass": 1.5, "rotors": 4, "D": 0.254, "battery_energy": [74, "Wh"], "max_thrust": 9}}
```

### `trailer_load`

Trailer: load on the tow hook, axle load, D value, sway.

In short: mass, cg_x and axles (distances from the hook), tow_mass, grade, D_value, hook_mass_max: hook, axles, pull

Keys: D_value, acceleration, axles, cg_height, cg_x, grade, hook_mass_max, mass, tow_mass, tyre_load_max

```json
{"operation": "trailer_load", "params": {"mass": 750, "cg_x": 2.85, "axles": [3.0], "tow_mass": 1500, "grade": 0.1, "hook_mass_max": 75}}
```

### `wing_spar_loads`

Wing spar: lift distribution, bending moment, gust load factor, manoeuvre speed.

In short: mass, span, root_chord, tip_chord, n_max, gust, speed, CL_max, spar_height, cap_area, strength: shear, moment, spar

Keys: CL_max, Cm, cap_area, cl_alpha, gust, mass, n_max, points, rho, root_chord, safety, shear_strength, span, spar_height, speed, strength, tip_chord, web_thickness, wing_mass

```json
{"operation": "wing_spar_loads", "params": {"mass": 600, "span": 9, "root_chord": 1.4, "tip_chord": 0.9, "gust": 15, "speed": 50, "CL_max": 1.6, "spar_height": 0.14, "cap_area": [300, "mm2"], "strength": [250, "MPa"]}}
```

### `aircraft_stability`

Centre of gravity of an aeroplane or model, static margin, neutral point, tail volume.

In short: wing_area, chord, span, tail_area, tail_span, tail_arm, parts [[name, mass, x]] or cg: neutral point, static margin

Keys: body_shift, cg, chord, fin_area, margin_max, margin_min, parts, span, tail_area, tail_arm, tail_efficiency, tail_span, wing_ac, wing_area

```json
{"operation": "aircraft_stability", "params": {"wing_area": 0.45, "chord": 0.25, "span": 1.8, "tail_area": 0.09, "tail_span": 0.6, "tail_arm": 0.75, "parts": [["motor", 0.2, -0.12], ["battery", 0.35, 0.02], ["structure", 0.85, 0.14]]}}
```

### `propeller_match`

Match a boat propeller to the engine, wide open throttle rpm, propeller pitch, fuel use.

In short: power_curve [[rpm, W]], propeller_power at propeller_rpm (or D, K_Q), reduction, rated_rpm, pitch, slip: engine speed, pitch, fuel

Keys: D, K_Q, consumption, exponent, fuel_density, pitch, power_curve, propeller_power, propeller_rpm, rated_rpm, reduction, rho, slip

```json
{"operation": "propeller_match", "params": {"power_curve": [[2000, 12000], [3500, 24000], [4500, 29000], [5500, 30000]], "propeller_power": 30000, "propeller_rpm": 5000, "rated_rpm": 5500, "pitch": [15, "inch"]}}
```

## `turbines_rockets`

### `rocket_flight`

Rocket: thrust, delta v, altitude.

In short: dry_mass, propellant_mass, thrust with burn_time or isp, Cd, diameter: speed and height; or stages [[m0, m1, isp], ...]

Keys: Cd, burn_time, diameter, dry_mass, ground_altitude, isp, launch_deg, propellant_mass, stages, thrust

```json
{"operation": "rocket_flight", "params": {"dry_mass": 0.12, "propellant_mass": 0.012, "thrust": 6, "burn_time": 1.7, "Cd": 0.6, "diameter": 0.03}}
```

### `turbine_stage`

Axial turbine stage: velocity triangles, blade angles, number and height of the blades, root stress.

In short: power, mass_flow, n, mean_diameter, T0 and p0 of the gas, flow_coefficient, reaction, strength: angles, blades, pull at the root

Keys: T0, aspect_ratio, blade_density, efficiency, flow_coefficient, gamma, mass_flow, mean_diameter, molar_mass, n, nozzle_efficiency, p0, power, reaction, strength, taper, zweifel

```json
{"operation": "turbine_stage", "params": {"power": [200, "kW"], "mass_flow": 1.2, "n": [40000, "rpm"], "mean_diameter": 0.18, "T0": [900, "C"], "p0": [4, "bar"], "strength": [350, "MPa"]}}
```

### `radial_impeller`

Impeller of a centrifugal pump, fan or compressor: diameter, width, blade angle, slip.

In short: machine pump (flow, head) or compressor (mass_flow, pressure_ratio), n, blade_angle, blades: diameters, width, angles, power

Keys: T_in, blade_angle, blades, blockage, efficiency, flow, flow_coefficient, gamma, head, hub_diameter, hydraulic_efficiency, machine (pump|compressor), mass_flow, molar_mass, n, p_in, pressure_ratio, rho, volumetric_efficiency

```json
{"operation": "radial_impeller", "params": {"flow": [60, "m3/h"], "head": 30, "n": [2900, "rpm"]}}
```

### `disc_stress`

Rotating disc of a turbine or a saw: centrifugal stress, blades on the rim, burst speed.

In short: n, D, thickness, bore D_i, rho, blade_mass, blades, delta_T of the rim, yield, ultimate: stress, growth, burst speed

Keys: D, D_i, E, blade_mass, blade_radius, blades, delta_T, design_stress, expansion, n, poisson, rho, thickness, ultimate, yield

```json
{"operation": "disc_stress", "params": {"n": [40000, "rpm"], "D": 0.15, "thickness": [15, "mm"], "rho": 8200, "blade_mass": [6, "g"], "blades": 50, "blade_radius": [90, "mm"], "delta_T": 100, "yield": [800, "MPa"], "ultimate": [1000, "MPa"], "design_stress": [400, "MPa"]}}
```

### `rocket_nozzle`

Rocket engine nozzle: throat, expansion ratio, specific impulse, heat at the throat.

In short: thrust, chamber_pressure, chamber_temperature, gamma, molar_mass, ambient_pressure, expansion_ratio, L_star: throat, exit, chamber, heat

Keys: L_star, ambient_pressure, chamber_pressure, chamber_temperature, combustion_efficiency, contraction_ratio, exit_pressure, expansion_ratio, gamma, half_angle, mixture_ratio, molar_mass, nozzle_efficiency, thrust, wall_temperature

```json
{"operation": "rocket_nozzle", "params": {"thrust": 1000, "chamber_pressure": [20, "bar"], "chamber_temperature": [2900, "K"], "gamma": 1.22, "molar_mass": [22, "g/mol"], "mixture_ratio": 2.2, "L_star": 1.1}}
```

## `processes_plants`

### `brazing`

Brazed or soldered joint: overlap, gap, filler.

In short: t, width or d, braze_strength, sheet_strength or F, gap: overlap, filler

Keys: F, braze_strength, contact_deg, d, gap, overlap, rho, safety, sheet_strength, t, tension, width

```json
{"operation": "brazing", "params": {"t": [1, "mm"], "d": [18, "mm"], "braze_strength": [70, "MPa"], "sheet_strength": [220, "MPa"]}}
```

### `water_jet`

Abrasive water jet cutting speed.

In short: p, orifice_d, t, abrasive, nozzle_d, material: speed, water, power

Keys: Cd, abrasive, abrasive_price, eta_pump, length, machinability, material (aluminium|mild_steel|stainless_steel|titanium|copper|glass|granite|acrylic), nozzle_d, orifice_d, p, quality, t

```json
{"operation": "water_jet", "params": {"p": [380, "MPa"], "orifice_d": [0.33, "mm"], "t": [20, "mm"], "abrasive": [450, "g/min"], "nozzle_d": [1, "mm"], "material": "stainless_steel", "length": 2}}
```

### `spark_erosion`

Electrical discharge machining EDM, wire cutting, sinker.

In short: kind sinker (current, T_melt, volume) or wire (wire_d, t, area_speed, length): time, kerf

Keys: T_melt, area, area_speed, current, depth, kind (sinker|wire), length, spark_gap, t, volume, wear_ratio, wire_d, wire_speed

```json
{"operation": "spark_erosion", "params": {"current": 10, "T_melt": [1500, "C"], "volume": [2000, "mm3"]}}
```

### `torque_converter`

Hydrodynamic torque converter with an engine, stall speed.

In short: curve [[speed ratio, torque ratio, K], ...], engine [[n, T], ...], output_speed: stall, torque, heat

Keys: T_engine, curve, engine, lockup (yes|no), output_speed

```json
{"operation": "torque_converter", "params": {"curve": [[0, 2.2, 150], [0.5, 1.6, 155], [0.85, 1, 180], [0.97, 1, 350]], "engine": [[[800, "rpm"], 150], [[2500, "rpm"], 260], [[5500, "rpm"], 220]], "output_speed": [1500, "rpm"]}}
```

### `bucket_conveyor`

Bucket elevator, drag chain conveyor.

In short: kind bucket (height, bucket_volume, bucket_pitch) or drag (width, depth, length), rho, speed: capacity, power

Keys: bucket_pitch, bucket_volume, chain_mass, depth, efficiency, fill, flow, friction, head_d, height, kind (bucket|drag), length, rho, slope_deg, speed, width

```json
{"operation": "bucket_conveyor", "params": {"kind": "bucket", "rho": 750, "height": 20, "speed": 1.8, "bucket_volume": [3, "L"], "bucket_pitch": 0.25, "flow": [40, "t/h"], "head_d": 0.6}}
```

### `smoke_layer`

Smoke of a fire in a room, vents, extraction.

In short: Q, clear_height, height, area, extraction: smoke, vents, filling time

Keys: Q, T_ambient, area, clear_height, convective_share, extraction, growth, height, vent_Cd

```json
{"operation": "smoke_layer", "params": {"Q": [2, "MW"], "clear_height": 3, "height": 6, "area": 400}}
```

### `escape_time`

Evacuation escape time of a room, width of the exits.

In short: people, exits, distance, time_available: time

Keys: detect, distance, exits, flow_per_metre, margin, people, react, stairs_height, time_available, walk_speed

```json
{"operation": "escape_time", "params": {"people": 200, "exits": [1.2, 1.2], "distance": 30, "time_available": 600}}
```

### `lubrication_system`

Central lubrication system, oil consumption of guides and bearings.

In short: points [{kind, ...}], interval, reservoir, line_d: oil

Keys: film, interval, line_d, line_length, points, pulse_time, pump_stroke, reservoir, viscosity

```json
{"operation": "lubrication_system", "params": {"points": [{"kind": "slide", "length": 0.4, "width": 0.05, "count": 4}, {"kind": "rolling", "d": [40, "mm"], "count": 4}], "interval": [20, "min"], "reservoir": [2, "L"]}}
```

### `shell_edge`

Bending at the edge of a cylinder, junction of head and shell, foot of a tank wall.

In short: r, t, p, head (fixed, hemisphere, flat_plate, tank_bottom), yield: bending at the edge of a shell

Keys: E, head (fixed|hemisphere|flat_plate|tank_bottom), head_t, nu, p, r, rho, t, wall_height, yield

```json
{"operation": "shell_edge", "params": {"r": 0.5, "t": [8, "mm"], "p": [10, "bar"], "head": "hemisphere", "yield": [235, "MPa"]}}
```

### `heat_plate`

Two dimensional heat conduction by a grid, temperature in a plate section.

In short: width, height, k, left, right, bottom, top ({"T"}, {"h", "T"}, {"q"}), q_volume, hole, points: temperatures

Keys: bottom, cells, depth, height, hole, k, left, points, q_volume, right, top, width

```json
{"operation": "heat_plate", "params": {"width": 0.1, "height": 0.05, "k": 50, "left": {"T": 100}, "right": {"h": 25, "T": 20}, "points": [[0.05, 0.025]]}}
```

### `cathodic_protection`

Sacrificial anode, cathodic protection.

In short: area, current_density, life, anode, anode_mass: anodes

Keys: anode (zinc|aluminium|magnesium), anode_length, anode_mass, area, bare_share, capacity, current_density, life, resistivity, use

```json
{"operation": "cathodic_protection", "params": {"area": 50, "current_density": 0.1, "bare_share": 0.1, "life": [10, "year"], "anode": "zinc", "anode_mass": 5, "anode_length": 0.4, "resistivity": 0.25}}
```

### `rolling_force`

Rolling of sheet and strip: force, bite, passes.

In short: width, h1, h2, R, flow_stress, mu, n: force, torque, power

Keys: R, efficiency, flow_stress, h1, h2, mu, n, passes, width

```json
{"operation": "rolling_force", "params": {"width": 0.5, "h1": [4, "mm"], "h2": [3, "mm"], "R": 0.2, "flow_stress": [300, "MPa"], "mu": 0.1, "n": [60, "rpm"]}}
```
