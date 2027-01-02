# Level 27: acoustics and building physics: reverberation, insulation, noise, U-value, Glaser; furnaces, steam, cold rooms, drying

[All the levels](README.md). Generated page.

## `acoustics_building`

### `reverberation_time`

Reverberation time of a room, Sabine.

In short: volume, surfaces [[area, alpha], ...], air_absorption, sound_power_level with distance and directivity

Keys: air_absorption, air_temperature, directivity, distance, sound_power_level, speed_of_sound, surfaces, volume

```json
{"operation": "reverberation_time", "params": {"volume": 200, "surfaces": [[220, 0.24]], "sound_power_level": 90, "distance": 2, "directivity": 2}}
```

### `sound_insulation`

Sound insulation of a wall.

In short: surface_mass with frequency (mass law) or mass_2 and cavity (double wall), thickness, youngs_modulus, density (coincidence), elements [[area, R dB], ...] with partition_area, receiving_volume, receiving_t

Keys: cavity, density, elements, frequency, mass_2, partition_area, poisson, receiving_t, receiving_volume, source_level, speed_of_sound, surface_mass, thickness, youngs_modulus

```json
{"operation": "sound_insulation", "params": {"thickness": 0.012, "youngs_modulus": 70000000000.0, "density": 2700.0, "poisson": 0.33, "speed_of_sound": 343}}
```

### `noise_levels`

Sum of noise levels in decibel, distance from the source.

In short: mode a_weighting (band_levels, bands), leq (segments [[dB, hours], ...]), free_field (sound_power_level, distance, source point, point_on_ground or line), barrier (path_difference, frequency)

Keys: band_levels, bands, directivity_db, distance, frequency, mode (a_weighting|leq|free_field|barrier), path_difference, segments, sound_power_level, source (point|point_on_ground|line), speed_of_sound

```json
{"operation": "noise_levels", "params": {"mode": "free_field", "sound_power_level": 100, "distance": 1, "source": "point_on_ground"}}
```

### `room_modes`

Acoustic modes of a room.

In short: length, width, height, max_frequency, reverberation

Keys: air_temperature, height, length, max_frequency, reverberation, speed_of_sound, width

```json
{"operation": "room_modes", "params": {"length": 5.0, "width": 4.0, "height": 2.8, "max_frequency": 300, "speed_of_sound": 343.0, "reverberation": 0.5}}
```

### `resonant_absorber`

Acoustic absorber, Helmholtz resonator, panel.

In short: kind helmholtz (neck_radius, neck_length, cavity_volume), panel (panel_mass, air_gap) or perforated

Keys: air_gap, cavity_volume, flanged, hole_diameter, kind (helmholtz|panel|perforated), neck_area, neck_length, neck_radius, panel_mass, plate_thickness, porosity, speed_of_sound

```json
{"operation": "resonant_absorber", "params": {"kind": "helmholtz", "neck_radius": 0.01, "neck_length": 0.05, "cavity_volume": 0.001, "speed_of_sound": 343}}
```

### `u_value`

Thermal transmittance U of a wall, roof or window, insulation thickness, layers.

In short: layers [[thickness m, lambda], ...], heat_flow, inside, outside, area

Keys: area, heat_flow (horizontal|upward|downward), inside, layers, outside, rse, rsi

```json
{"operation": "u_value", "params": {"layers": [[0.015, 0.7], [0.25, 0.3], [0.12, 0.035], [0.015, 0.9]], "inside": 20, "outside": -5, "area": 100}}
```

### `glaser_condensation`

Condensation inside a wall, Glaser, vapour, mould.

In short: layers [[thickness, lambda, mu], ...] inside to outside, inside, outside, inside_rh, outside_rh

Keys: inside, inside_rh, layers, outside, outside_rh, rse, rsi

```json
{"operation": "glaser_condensation", "params": {"layers": [[0.1, 0.035, 1], [0.01, 0.2, 1000]], "inside": 20, "outside": -5, "inside_rh": 0.6, "outside_rh": 0.8}}
```

### `building_heat_load`

Heat load of a building in winter, power of the boiler, heat losses of a house.

In short: elements [[area, U]], bridges [[length, psi]], air_changes, volume, inside, outside, degree_days; ground {area, perimeter, R}, recovery

Keys: air_changes, bridges, degree_days, elements, ground, inside, outside, recovery, volume

```json
{"operation": "building_heat_load", "params": {"elements": [[120, 0.25], [20, 1.3]], "volume": 300, "inside": 20, "outside": -5, "ground": {"area": 80, "perimeter": 36, "R": 2.5}, "recovery": 0.8}}
```

### `roof_geometry`

Roof area, rafters, ridge, number of tiles, battens, gutter and downpipe size.

In short: kind gable, hip or shed, length, width, pitch_deg, overhang, per_m2, gauge, rain, downpipes

Keys: downpipes, gauge, gutter_d, kind (gable|hip|shed), length, overhang, per_m2, pitch_deg, rain, waste, width

```json
{"operation": "roof_geometry", "params": {"length": 12, "width": 8, "pitch_deg": 22, "overhang": 0.6, "per_m2": 14, "gauge": 0.34, "rain": 150, "downpipes": 2}}
```

### `floor_heating`

Radiant floor heating: pipe spacing, loops, supply temperature.

In short: area, heat, pitch, d, cover, R_cover, dT: water temperature, loops, flow, pressure drop

Keys: R_cover, R_down, area, bathroom (yes|no), cover, d, dT, heat, inside, k_pipe, k_screed, loop_max, pitch, supply_line, wall

```json
{"operation": "floor_heating", "params": {"area": 24, "heat": 1300, "pitch": 0.15, "R_cover": 0.02}}
```

### `greenhouse_heat`

Greenhouse heating power and ventilation in the sun.

In short: floor, cover_area, volume, cover, inside, outside, solar, dT_max: heating and ventilation

Keys: U, cover, cover_area, dT_max, degree_hours, efficiency, evaporation, floor, inside, outside, shade, solar, transmittance, volume, wind_leak

```json
{"operation": "greenhouse_heat", "params": {"floor": 50, "cover_area": 110, "volume": 130, "cover": "polycarbonate", "inside": [8, "C"], "outside": [-5, "C"], "solar": 800}}
```

### `duct_network`

Network of air ducts with branches, balancing dampers, fan pressure, throw of a grille.

In short: sections [{id, after, D, L, K, Q, dp}], outlet: fan, dampers, throw

Keys: K_throw, density, fan_efficiency, outlet, roughness, sections, v_terminal, wall_distance

```json
{"operation": "duct_network", "params": {"sections": [{"id": "main", "D": 0.25, "L": 6}, {"id": "room1", "after": "main", "D": 0.16, "L": 4, "K": 1.5, "Q": 0.05, "dp": 20}, {"id": "room2", "after": "main", "D": 0.16, "L": 9, "K": 2, "Q": 0.06, "dp": 20}]}}
```

## `thermal_plants`

### `fuel_analysis`

Combustion of wood, coal or oil from its analysis: air, smoke, heating value, boiler losses and efficiency.

In short: C, H, O, N, S, moisture, ash (shares by mass), LHV, excess_air or O2_dry, T_gas: air, smoke, CO2, efficiency of a boiler

Keys: C, CO_ppm, H, LHV, N, O, O2_dry, S, T_air, T_gas, ash, excess_air, fuel_flow, moisture, shell_loss, unburnt

```json
{"operation": "fuel_analysis", "params": {"C": 0.4, "H": 0.05, "O": 0.35, "moisture": 0.19, "ash": 0.01, "O2_dry": 0.08, "T_gas": 170, "fuel_flow": [20, "kg/h"]}}
```

### `furnace_balance`

Industrial furnace: heat balance, lining of several layers, fuel power, heating time.

In short: charge_flow, cp, T_out, T_inside, walls [{area, layers [[thickness, k]]}], openings, fuel_efficiency: fuel power, wall faces

Keys: T_ambient, T_in, T_inside, T_out, charge_flow, cp, fuel_efficiency, h_charge, h_outside, latent, lining_start, mass, openings, surface, walls

```json
{"operation": "furnace_balance", "params": {"charge_flow": [500, "kg/h"], "cp": 650, "T_out": [850, "C"], "T_inside": [950, "C"], "walls": [{"area": 12, "layers": [[[230, "mm"], 1.4, 2000000.0], [[115, "mm"], 0.25, 600000.0]]}], "openings": 0.05}}
```

### `steam_line`

Steam pipe size, pressure drop, condensate, steam traps.

In short: flow, pressure (absolute), T, v or D, length, fittings, loss, pipe_mass: pipe, pressure drop, condensate, traps

Keys: D, T, T_start, fittings, flow, length, loss, pipe_mass, pressure, roughness, v, warm_time

```json
{"operation": "steam_line", "params": {"flow": [2000, "kg/h"], "pressure": [9, "bar"], "length": 80, "fittings": 8, "loss": 60, "pipe_mass": 900, "warm_time": 1800}}
```

### `flash_steam`

Flash steam from condensate, size of the condensate return line.

In short: flow, pressure, pressure_after (absolute), T: flash steam, condensate line, separator

Keys: T, flow, pressure, pressure_after, v, v_liquid

```json
{"operation": "flash_steam", "params": {"flow": [1000, "kg/h"], "pressure": [8, "bar"], "pressure_after": [1.5, "bar"]}}
```

### `cold_room`

Cold room or freezer store: refrigeration load, goods, air changes, power of the machine.

In short: size, U, T_inside, T_outside, goods, T_goods, people, lights, fans, hours: refrigerating power of a cold store

Keys: RH_inside, RH_outside, T_freeze, T_goods, T_inside, T_outside, U, air_changes, cp_above, cp_below, fans, goods, goods_time, hours, latent, lights, margin, people, respiration, size

```json
{"operation": "cold_room", "params": {"size": [4, 3, 2.5], "U": 0.25, "T_inside": 2, "T_outside": 30, "goods": 500, "T_goods": 20, "people": 2, "lights": 100, "fans": 150}}
```

### `cooling_tower`

Cooling tower: approach, Merkel number, air flow, evaporated water, blowdown.

In short: flow, T_hot, T_cold, T_wet, air_ratio, cycles: Merkel number, air, evaporation, make-up water

Keys: T_cold, T_dry, T_hot, T_wet, air_ratio, cycles, drift, flow

```json
{"operation": "cooling_tower", "params": {"flow": 20, "T_hot": 35, "T_cold": 28, "T_wet": 22, "air_ratio": 1.1}}
```

### `absorption_cooling`

Absorption chiller: COP, heat needed, heat to reject.

In short: cooling, T_heat, T_cold, T_sink, COP: heat needed and rejected, ideal limit

Keys: COP, T_cold, T_heat, T_sink, cooling, electric, share_of_ideal

```json
{"operation": "absorption_cooling", "params": {"cooling": [200, "kW"], "T_heat": 90, "T_cold": 5, "T_sink": 40, "COP": 0.7}}
```

### `dust_exhaust`

Dust extraction: hood, duct, cyclone cut size, fan for a workshop.

In short: distance, opening, capture_velocity or flow; duct_velocity, length, cyclone_d, particle_density: hood, duct, cyclone, fan

Keys: capture_velocity, cyclone_d, distance, duct_velocity, fan_efficiency, filter_drop, fittings, flange, flow, hood_loss, length, opening, particle_d, particle_density, turns

```json
{"operation": "dust_exhaust", "params": {"distance": [200, "mm"], "opening": 0.04, "capture_velocity": 2, "length": 10, "fittings": 1, "cyclone_d": [650, "mm"], "particle_density": 700, "particle_d": [20, "um"]}}
```

### `phase_change`

Condensation of steam and boiling: heat transfer coefficient, critical heat flux.

In short: mode plate, tube or boiling; T_sat, T_wall or heat_flux, length or d: coefficient, heat flux, condensate, critical flux

Keys: T_sat, T_wall, area, cp, d, h_fg, heat_flux, k, length, mode (plate|tube|boiling), mu, rho_l, rho_v, sigma, surface_constant, tubes_deep

```json
{"operation": "phase_change", "params": {"mode": "tube", "T_sat": 100, "T_wall": 80, "d": [25, "mm"], "area": 5}}
```

### `drying`

Drying time, evaporation of water from a wet surface, drier.

In short: area, T_air, RH, v, water; or dry_mass, moisture_start, moisture_critical, moisture_end: evaporation, drying time

Keys: RH, T_air, area, dry_mass, h, length, moisture_balance, moisture_critical, moisture_end, moisture_start, v, water

```json
{"operation": "drying", "params": {"area": 10, "T_air": 60, "RH": 0.1, "v": 2, "length": 1, "dry_mass": 50, "moisture_start": 0.5, "moisture_critical": 0.2, "moisture_end": 0.08, "moisture_balance": 0.03}}
```

### `exergy`

Exergy of heat, steam or hot gas: the most work that can be taken.

In short: stream heat, water or gas; T_heat and power, or pressure, T, flow; T_0: work that can be taken

Keys: R, T, T_0, T_heat, cp, flow, p_0, power, pressure, stream (heat|water|gas), x

```json
{"operation": "exergy", "params": {"stream": "water", "pressure": [60, "bar"], "T": [450, "C"], "flow": 10}}
```
