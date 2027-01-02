# Level 51: oil hydraulics: cylinders, cycle and accumulator, pump, tubes, hoses, tank, heating of the oil; pressure vessels

[All the levels](README.md). Generated page.

## `oil_hydraulics`

### `hydraulic_cylinders`

Hydraulic cylinder: force, speed, bore, oil flow, press.

In short: cylinders [{name, bore, rod, rod_2, stroke, count, time_out or speed_out, time_back or speed_back, pipe_cap, pipe_rod}], p: flows in and out, forces, oil volumes, movement of the tank level

Keys: cylinders, p, pipe_velocity_max

```json
{"operation": "hydraulic_cylinders", "params": {"cylinders": [{"name": "press", "bore": [100, "mm"], "rod": [70, "mm"], "stroke": [240, "mm"], "count": 2, "time_out": 2.4, "speed_back": [100, "mm/s"], "pipe_cap": [16, "mm"]}], "p": [160, "bar"]}}
```

### `hydraulic_cycle`

Hydraulic cycle of movements, mean and peak flow, accumulator.

In short: movements [{name, flow, time, start or after, delay}], cycle_time, pump_flow: mean and peak flow, volume an accumulator must give

Keys: cycle_time, movements, pump_flow

```json
{"operation": "hydraulic_cycle", "params": {"cycle_time": 30, "pump_flow": [60, "L/min"], "movements": [{"name": "close", "flow": [90, "L/min"], "time": 5, "start": 0}, {"name": "press", "flow": [40, "L/min"], "time": 10, "after": "close"}]}}
```

### `tube_pressure`

Pressure held by a hydraulic steel tube, wall thickness.

In short: D outer, t wall, p: pressure a steel tube can hold, static and pulsating (DIN 2413) and ASME B31.3

Keys: D, allowable_stress, fatigue_strength, p, safety, t, wall_factor, yield_strength

```json
{"operation": "tube_pressure", "params": {"D": [16, "mm"], "t": [2, "mm"], "p": [180, "bar"]}}
```

### `tube_select`

Choose a hydraulic tube for flow and pressure.

In short: Q, v_max, p, nu, L, series metric, sch10, sch40, sch80, sch160 or xxs, or stock [[outer mm, wall mm]]: smallest tubes for flow and pressure, with the loss

Keys: L, Q, allowable_stress, fatigue_strength, load (pulsating|static|asme), nu, p, rho, safety, series, stock, v_max, wall_factor, yield_strength

```json
{"operation": "tube_select", "params": {"Q": [60, "L/min"], "v_max": 5, "p": [180, "bar"], "nu": [46, "cSt"], "L": 4}}
```

### `hose_select`

Choose a flexible hydraulic hose.

In short: Q, v_max, p, types 1SN, 2SN, 4SP, 4SH, R13: smallest hose of each type, bend radius, loss

Keys: L, Q, nu, p, rho, types, v_max

```json
{"operation": "hose_select", "params": {"Q": [60, "L/min"], "v_max": 5, "p": [200, "bar"]}}
```

### `hydraulic_pump`

Hydraulic pump: displacement, flow, motor power.

In short: Q, n, p, sizes [cm3], curves {name: [[bar, L/min]]}: displacement, pump of a catalogue, power and torque

Keys: Q, curves, mechanical_efficiency, n, p, sizes, volumetric_efficiency

```json
{"operation": "hydraulic_pump", "params": {"Q": [55, "L/min"], "n": [1450, "rpm"], "p": [180, "bar"], "sizes": [28, 33.5, 40, 45], "curves": {"size 40": [[0, 58], [250, 53]], "size 45": [[0, 65], [250, 60]]}}}
```

### `oil_heating`

Heating of the oil in a hydraulic system.

In short: volume, surface or tank [h, w, d] with level, insulation, ambient, start, end (C), heater_power, relief_pressure, relief_flow, time wanted, element_diameter, element_length: time to heat the oil of a tank, power needed, number of heaters

Keys: ambient, c, element_diameter, element_length, elements, end, heater_power, insulation, k, lambda, level, oil_moves (no|yes), relief_flow, relief_from, relief_pressure, rho, start, surface, tank, time, volume

```json
{"operation": "oil_heating", "params": {"volume": [500, "L"], "surface": 6, "ambient": 10, "start": 10, "end": 35, "heater_power": 4000, "time": [2, "h"], "elements": 4, "element_diameter": [52, "mm"], "element_length": [550, "mm"]}}
```

### `oil_tank`

Size of the oil tank, reservoir.

In short: height, width, depth, wall, free_top, free_side, levels [[name, mm]], nominal, swing (volume of the rods), pump_flow: volume at every level and movement of the level

Keys: depth, free_side, free_top, height, levels, nominal, pump_flow, swing, wall, width

```json
{"operation": "oil_tank", "params": {"height": [900, "mm"], "width": [1500, "mm"], "depth": [1000, "mm"], "wall": [5, "mm"], "free_top": [100, "mm"], "levels": [["max", 750], ["nominal", 700], ["min", 450]], "nominal": "nominal", "swing": [120, "L"], "pump_flow": [150, "L/min"]}}
```

### `pilot_flow`

Pilot flow and pressure of a check valve.

In short: volume, time, valves: pilot oil while the spools shift

Keys: time, valves, volume

```json
{"operation": "pilot_flow", "params": {"volume": [5.7, "cm3"], "time": [50, "ms"], "valves": 2}}
```

### `terminal_strip`

Terminals and wiring of the solenoid valves.

In short: devices [[name, quantity, wires, shields, earths]], pitch, spare: terminals and length of rail of the board

Keys: devices, pitch, spare

```json
{"operation": "terminal_strip", "params": {"devices": [["solenoid", 6, 2], ["pressure transducer", 2, 4, 1]], "spare": 0.2}}
```

### `oil_viscosity`

Viscosity of a hydraulic oil with temperature.

In short: grade 32, 46, 68 or 100, or points [[C, cSt], [C, cSt]], temperatures, nu_min, nu_max: viscosity of an oil and the temperatures where it can work

Keys: grade, nu_max, nu_min, points, rho, temperatures

```json
{"operation": "oil_viscosity", "params": {"grade": 46, "temperatures": [10, 50], "nu_min": [12, "cSt"], "nu_max": [1000, "cSt"]}}
```

### `orifice_flow`

Flow through an orifice, nozzle, calibrated hole.

In short: two of Q, d, dp, with Cd, holes: nozzles and calibrated holes

Keys: Cd, Q, d, dp, holes, rho

```json
{"operation": "orifice_flow", "params": {"d": [1.2, "mm"], "dp": [290, "bar"]}}
```

## `hydraulic_systems`

### `hydraulic_motor`

Hydraulic motor: torque, speed, displacement.

In short: V displacement, Q or n, p: speed, torque and power of a hydraulic motor

Keys: Q, V, mechanical_efficiency, n, p, volumetric_efficiency

```json
{"operation": "hydraulic_motor", "params": {"V": [103, "cm3"], "Q": [100, "L/min"], "p": [150, "bar"]}}
```

### `valve_cylinder`

Speed of a cylinder with a proportional or servo valve.

In short: Q_nominal at dp_nominal of one edge, p_supply, D, d, F, way, opening, ratio: speed with a proportional or servo valve

Keys: D, F, Q_nominal, d, dp_nominal, opening, p_return, p_supply, ratio, way (out|in)

```json
{"operation": "valve_cylinder", "params": {"Q_nominal": [60, "L/min"], "dp_nominal": [5, "bar"], "p_supply": [160, "bar"], "D": [80, "mm"], "d": [56, "mm"], "F": 30000}}
```

### `cylinder_frequency`

Natural frequency of a hydraulic cylinder, oil spring.

In short: D, d, stroke, m, V_piston_side, V_rod_side, air, v: oil spring, natural frequency, shortest ramp

Keys: D, V_piston_side, V_rod_side, air, bulk_modulus, d, fluid (mineral_oil|water|water_glycol|oil_water_emulsion|synthetic), m, p, residual, rho, stroke, v

```json
{"operation": "cylinder_frequency", "params": {"D": [80, "mm"], "d": [56, "mm"], "stroke": 0.5, "m": 1000, "v": 0.5}}
```

### `load_sensing`

Load sensing hydraulics, variable pump, pressure compensated valves, power loss.

In short: users [{name, Q, p}], margin, p_max, efficiency: pump pressure, heat, saving against a fixed pump

Keys: Q_pump, efficiency, hours, margin, p_max, price_energy, users

```json
{"operation": "load_sensing", "params": {"users": [{"name": "boom", "Q": [40, "L/min"], "p": [180, "bar"]}, {"name": "swing", "Q": [25, "L/min"], "p": [60, "bar"]}]}}
```

### `hydrostatic_drive`

Hydrostatic transmission: closed loop pump and motor, wheel speed, charge pump.

In short: V_pump, V_motor, n_pump, p, p_charge, gear, wheel_r: speed, torque, charge pump, heat of a closed loop

Keys: V_motor, V_pump, em_motor, em_pump, ev_motor, ev_pump, flushing, gear, n_pump, p, p_charge, swash, torque_needed, wheel_r

```json
{"operation": "hydrostatic_drive", "params": {"V_pump": [45, "cm3"], "V_motor": [90, "cm3"], "n_pump": [2200, "rpm"], "p": [280, "bar"], "gear": 20, "wheel_r": 0.4}}
```

### `manifold_block`

Drilled hydraulic manifold block: wall between holes, crossing channels.

In short: size, Re, channels [{name, line, from, to, d, p, Q}]: walls between drilled channels, speeds

Keys: Re, channels, rho, safety, size, speed_limit, wall_min

```json
{"operation": "manifold_block", "params": {"size": [0.12, 0.1, 0.08], "Re": [355, "MPa"], "channels": [{"name": "P", "from": [0, 0.05, 0.02], "to": [0.09, 0.05, 0.02], "d": [12, "mm"], "p": [250, "bar"], "Q": [35, "L/min"]}, {"name": "A", "from": [0.05, 0, 0.05], "to": [0.05, 0.08, 0.05], "d": [12, "mm"], "p": [250, "bar"], "Q": [35, "L/min"]}]}}
```

### `vessel_head`

Dished end of a pressure vessel, torispherical or elliptical head thickness, flat cover.

In short: type torispherical, ellipsoidal, hemispherical or flat, p, D inside, S allowable, joint, corrosion: thickness, depth, volume

Keys: D, S, corrosion, crown_radius, depth, flat_factor, joint, knuckle_radius, p, thickness, thinning, type (torispherical|ellipsoidal|hemispherical|flat)

```json
{"operation": "vessel_head", "params": {"p": [10, "bar"], "D": 0.5, "S": [138, "MPa"], "thickness": [5, "mm"]}}
```

### `vessel_opening`

Nozzle on a pressure vessel, reinforcement pad, area replacement.

In short: p, S, D, thickness, opening, neck_thickness, pad_width, pad_thickness: reinforcement around a hole

Keys: D, S, corrosion, joint, neck_S, neck_thickness, opening, p, pad_thickness, pad_width, thickness, thickness_needed, weld_leg

```json
{"operation": "vessel_opening", "params": {"p": [10, "bar"], "S": [138, "MPa"], "D": 0.5, "thickness": [5, "mm"], "opening": [80, "mm"], "neck_thickness": [4, "mm"], "weld_leg": [4, "mm"]}}
```
