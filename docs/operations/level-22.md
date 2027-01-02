# Level 22: vehicle and energy: road load, EV range, batteries, PV, wind, gear motors; conveyors, lifts, cranes, trains, fire

[All the levels](README.md). Generated page.

## `vehicle_energy`

### `road_load`

Power to move a car or bike: aerodynamic drag, rolling resistance, slope, top speed.

In short: mass, cd, frontal_area, crr, grade (rise/run), speed, acceleration, rotational_mass_factor, or power (top speed)

Keys: acceleration, air_density, cd, crr, efficiency, frontal_area, grade, mass, power, rotational_mass_factor, speed

```json
{"operation": "road_load", "params": {"mass": 140, "cd": 0.8, "frontal_area": 0.6, "crr": 0.015, "power": [2164.0, "W"], "efficiency": 0.85}}
```

### `ev_range`

Range of an electric vehicle or e-bike.

In short: battery_energy, usable_fraction, mass, cd, frontal_area, speed, drivetrain_efficiency, auxiliary_power, or consumption (J/m)

Keys: air_density, auxiliary_power, battery_energy, cd, consumption, crr, drivetrain_efficiency, frontal_area, grade, mass, speed, usable_fraction

```json
{"operation": "ev_range", "params": {"battery_energy": [500, "Wh"], "usable_fraction": 0.9, "mass": 110, "cd": 1.0, "frontal_area": 0.5, "crr": 0.007, "speed": 6, "drivetrain_efficiency": 0.8}}
```

### `battery_pack`

Battery pack: cells in series and parallel, capacity, energy, how long it lasts, autonomy.

In short: cell_voltage, cell_capacity (Ah), series, parallel, cell_mass, cell_resistance, c_rate or current, peukert

Keys: c_rate, cell_capacity, cell_mass, cell_resistance, cell_voltage, current, parallel, peukert, rated_hours, series

```json
{"operation": "battery_pack", "params": {"cell_voltage": 3.7, "cell_capacity": 5.405, "series": 6.0, "parallel": 1, "current": 26.41}}
```

### `solar_pv`

Photovoltaic panel power, daily energy, position of the sun.

In short: mode sun_position (latitude, day_of_year, solar_time), module (p_stc, gamma, noct, irradiance, ambient), daily_energy

Keys: ambient, area, day_of_year, gamma, irradiance, latitude, mode (sun_position|module|daily_energy), noct, p_stc, peak_sun_hours, performance_ratio, solar_time

```json
{"operation": "solar_pv", "params": {"mode": "module", "p_stc": 400, "gamma": -0.0035, "noct": 44, "irradiance": 800, "ambient": 30, "area": 1.9}}
```

### `wind_turbine`

Wind turbine power, energy of the wind in a year.

In short: diameter, wind_speed, cp (<= 16/27), rpm, weibull_k and weibull_c, altitude

Keys: air_density, altitude, cp, diameter, rpm, temperature, weibull_c, weibull_k, wind_speed

```json
{"operation": "wind_turbine", "params": {"diameter": 1, "wind_speed": 10, "cp": 0.2, "air_density": 1.2}}
```

### `gear_motor`

Motor with gearbox: ratio, output torque and speed.

In short: stall_torque, no_load_speed, ratio, efficiency, load_torque, or motor_inertia and load_inertia

Keys: efficiency, load_inertia, load_torque, motor_inertia, no_load_speed, ratio, stall_torque

```json
{"operation": "gear_motor", "params": {"stall_torque": 2.0, "no_load_speed": 300, "ratio": 10, "efficiency": 0.9, "load_torque": 6}}
```

### `energy_storage`

Energy stored in a flywheel, capacitor, pumped water, compressed air.

In short: kind flywheel, pumped_hydro, capacitor, compressed_air

Keys: capacitance, density, efficiency, head, inertia, kind (flywheel|pumped_hydro|capacitor|compressed_air), mass, pressure, pressure_min, radius, shape (disc|ring), speed_max, speed_min, voltage_max, voltage_min, volume

```json
{"operation": "energy_storage", "params": {"kind": "flywheel", "mass": 100, "radius": 0.5, "speed_max": [6000, "rpm"], "speed_min": [3000, "rpm"]}}
```

### `charging`

Time and cost to charge a battery.

In short: energy, power, efficiency, soc_start, soc_end, price per kWh

Keys: efficiency, energy, power, price, soc_end, soc_start

```json
{"operation": "charging", "params": {"energy": [75, "kWh"], "power": [11, "kW"], "efficiency": 0.92, "soc_start": 0.2, "soc_end": 0.8, "price": 0.3}}
```

### `drive_cycle`

Consumption of a vehicle over a drive cycle, regeneration.

In short: speeds (m/s) every step s, mass, cd, frontal_area, crr, efficiency, regeneration, auxiliary_power, battery_energy: consumption and range

Keys: air_density, auxiliary_power, battery_energy, cd, crr, efficiency, frontal_area, fuel_lhv, grade, mass, regeneration, rotational_mass_factor, speeds, step

```json
{"operation": "drive_cycle", "params": {"speeds": [0, 3, 6, 9, 12, 12, 12, 12, 8, 4, 0], "mass": 1400, "cd": 0.3, "frontal_area": 2.2, "crr": 0.01, "regeneration": 0.6, "auxiliary_power": 300, "battery_energy": [50, "kWh"]}}
```

### `vehicle_braking`

Braking distance of a vehicle, brake force, heat of the discs.

In short: speed, mu, wheelbase, cg_height, front_share, brake_front_share, mass, disc_mass, reaction_time, grade

Keys: brake_front_share, cg_height, cp, deceleration, disc_mass, discs, front_share, grade, mass, mu, reaction_time, speed, wheelbase

```json
{"operation": "vehicle_braking", "params": {"speed": 25, "mu": 0.8, "wheelbase": 2.6, "cg_height": 0.55, "front_share": 0.55, "brake_front_share": 0.75, "mass": 1400, "disc_mass": 7}}
```

### `vehicle_cornering`

Cornering speed of a vehicle, rollover, load transfer.

In short: radius, mu, speed, track, cg_height, bank_deg, wheelbase, stiffness_front, stiffness_rear, mass

Keys: bank_deg, cg_height, front_share, mass, mu, radius, speed, stiffness_front, stiffness_rear, track, wheelbase

```json
{"operation": "vehicle_cornering", "params": {"radius": 50, "mu": 0.8, "speed": 15, "track": 1.5, "cg_height": 0.55, "wheelbase": 2.6, "mass": 1400, "front_share": 0.55, "stiffness_front": 90000, "stiffness_rear": 95000}}
```

### `gear_ratios`

Gearbox ratios, final drive, top speed in each gear, gradeability, centrifugal clutch.

In short: torque_curve [[rpm, N m]], ratios (or gears, first, last), final, primary, wheel_radius, mass, cd_area, grade, clutch: speed in each gear, change points

Keys: air_density, cd_area, clutch, crr, efficiency, final, first, gears, grade, last, mass, primary, ratios, torque_curve, wheel_radius

```json
{"operation": "gear_ratios", "params": {"torque_curve": [[3000, 8], [6000, 10], [9000, 9], [10500, 6]], "ratios": [2.8, 1.8, 1.3, 1.0], "final": 3, "primary": 3.4, "wheel_radius": 0.3, "mass": 180, "cd_area": 0.5}}
```

## `conveying_lifting`

### `belt_conveyor`

Belt conveyor: capacity, width, belt pull, drum force, motor power.

In short: flow, v, length, lift, density, width, trough_deg, belt_strength: section, filling, pull, power

Keys: belt_mass, belt_strength, density, drive_friction, efficiency, flow, friction, idler_pitch, length, lift, resistance_factor, roller_length, roller_mass, safety, sag, surcharge_deg, trough_deg, v, width, wrap_deg

```json
{"operation": "belt_conveyor", "params": {"flow": [300, "t/h"], "v": 1.6, "length": 200, "lift": 15, "density": 1500, "width": [800, "mm"], "belt_strength": [400, "N/mm"]}}
```

### `screw_conveyor`

Screw conveyor or auger: flow, power, torque, speed.

In short: density, D, pitch, n, filling, length, lift, resistance: flow, power, torque, largest speed

Keys: D, density, efficiency, filling, flow, length, lift, n, pitch, resistance, speed_factor

```json
{"operation": "screw_conveyor", "params": {"density": 750, "D": [250, "mm"], "n": [60, "rpm"], "length": 6, "lift": 1}}
```

### `roller_conveyor`

Roller conveyor, gravity or driven: pitch of the rollers, slope, load, power.

In short: item_mass, item_length, roller_pitch, roller_d, slope_deg; v, length, spacing: rollers, slope by gravity, motor

Keys: axle_d, bearing_friction, efficiency, item_length, item_mass, length, roller_d, roller_load_max, roller_mass, roller_pitch, rolling_arm, slope_deg, spacing, v

```json
{"operation": "roller_conveyor", "params": {"item_mass": 20, "item_length": [400, "mm"], "roller_pitch": [100, "mm"], "roller_d": [50, "mm"], "roller_mass": 0.8, "slope_deg": 4, "length": 10, "v": 0.5, "spacing": [600, "mm"]}}
```

### `pneumatic_conveying`

Pneumatic conveying of grain or powder in a pipe: air velocity, pressure, blower.

In short: flow, D, length, lift, bends, particle_d, particle_density, air_velocity: air speed, pressure, blower

Keys: D, T, air_velocity, bends, fan_efficiency, flow, length, lift, margin, particle_d, particle_density, pressure, solid_friction, wall_friction

```json
{"operation": "pneumatic_conveying", "params": {"flow": [2, "t/h"], "D": [100, "mm"], "length": 40, "lift": 8, "bends": 3, "particle_d": [3, "mm"], "particle_density": 900}}
```

### `lift_hoist`

Lift or elevator with counterweight: traction of the ropes, motor power, rope safety.

In short: car_mass, load, v, balance, wrap_deg, groove_friction, ropes, rope_force, sheave_d: counterweight, traction, motor

Keys: a, balance, car_mass, efficiency, friction_share, groove_friction, load, rope_force, rope_mass, ropes, roping (1:1|2:1), sheave_d, travel, v, wrap_deg

```json
{"operation": "lift_hoist", "params": {"car_mass": 900, "load": 630, "v": 1, "travel": 20, "ropes": 5, "rope_force": [38, "kN"], "sheave_d": [400, "mm"], "rope_mass": 1.5}}
```

### `crane_drives`

Motors of an overhead crane: hoist power, travel power, wheel slip, wheel on the rail.

In short: load, v_hoist, falls, drum_d; crane_mass, v_travel, wheels, driven, wheel_d, rail_width: motors, drum, wheels on the rail

Keys: a, adhesion, axle_d, bearing_friction, crane_mass, driven, drum_d, efficiency, falls, flange_factor, hook_mass, load, pressure_max, rail_width, reeving_efficiency, rolling_arm, slope, v_hoist, v_travel, wheel_d, wheels, wind_force

```json
{"operation": "crane_drives", "params": {"load": 10000, "hook_mass": 300, "v_hoist": 0.1, "falls": 4, "drum_d": [300, "mm"], "crane_mass": 8000, "v_travel": 0.5, "wheels": 4, "driven": 2, "wheel_d": [315, "mm"], "rail_width": [40, "mm"]}}
```

### `train_run`

Train resistance on a gradient and a curve, tractive force, adhesion of a locomotive.

In short: mass, v, gradient (per mille), curve_radius, A, B, C, driven_mass: resistance, pull, power, adhesion

Keys: A, B, C, a, adhesion, curve_radius, driven_mass, efficiency, gradient, mass, rotating, v

```json
{"operation": "train_run", "params": {"mass": 400000, "v": [120, "km/h"], "gradient": 10, "curve_radius": 800, "driven_mass": 84000}}
```

### `fire_water`

Sprinkler and hydrant system: flow, pump, water tank for fire fighting.

In short: density (mm/min), area, head_area, K; hydrants; height, pipe_length, pipe_d, duration: sprinklers, pump, tank

Keys: C, K, area, density, duration, head_area, height, hydrant_flow, hydrants, pipe_d, pipe_length, pressure_min, pump_efficiency

```json
{"operation": "fire_water", "params": {"density": [5, "mm/min"], "area": 144, "head_area": 12, "height": 8, "pipe_length": 60, "pipe_d": [80, "mm"]}}
```

### `fire_load`

Fire load of a room, wood equivalent, burning time.

In short: materials [{mass, LHV, burning}], area, risk, protection, openings, height: fire load, wood equivalent, power

Keys: area, height, materials, openings, protection, risk

```json
{"operation": "fire_load", "params": {"materials": [{"mass": 800, "LHV": [17.5, "MJ/kg"], "burning": 0.8}, {"mass": 100, "LHV": [40, "MJ/kg"]}], "area": 60, "openings": 4, "height": 2}}
```
