# Level 50: building services: heating, heat pumps, ducts, cooling, flues, water, sun, rain; shelter air, filters, disinfection

[All the levels](README.md). Generated page.

## `building_services`

### `heat_emitter`

Radiator and floor heating size for a room.

In short: power, supply, return, room, rated_dT, element_power, floor_area: radiators or heated floor

Keys: element_power, exponent, floor_area, floor_limit, power, rated_dT, rated_power, return, room, supply

```json
{"operation": "heat_emitter", "params": {"power": 1500, "supply": 45, "return": 38, "room": 20, "element_power": 110, "floor_area": 20}}
```

### `heat_pump`

Heat pump COP, seasonal performance, cost against gas boiler.

In short: source, sink, carnot_share or cop, heat; bins [[outside, kWh, water], ...]; electricity_price, fuel_price: COP, seasonal, cost

Keys: bins, carnot_share, cop, electricity_price, fuel_efficiency, fuel_price, heat, mode (heating|cooling), sink, source

```json
{"operation": "heat_pump", "params": {"source": 2, "sink": 45, "heat": 6000, "electricity_price": 0.28, "fuel_price": 0.11}}
```

### `expansion_vessel`

Expansion vessel of a heating system, volume.

In short: water_volume, fill_temperature, max_temperature, static_height, safety_valve (gauge)

Keys: fill_temperature, max_temperature, safety_valve, static_height, water_volume

```json
{"operation": "expansion_vessel", "params": {"water_volume": 0.2, "max_temperature": 70, "static_height": 8, "safety_valve": 300000.0}}
```

### `chimney_draft`

Chimney draught, flue diameter.

In short: height, gas_temperature, ambient, diameter with mass_flow, needed

Keys: K, ambient, diameter, gas_temperature, height, mass_flow, needed, roughness

```json
{"operation": "chimney_draft", "params": {"height": 7, "gas_temperature": 150, "ambient": 10, "diameter": 0.15, "mass_flow": 0.015, "needed": 12}}
```

### `air_duct`

Air duct size, pressure drop, ventilation of a room, fan.

In short: Q or heat with dT, D or friction (Pa/m) or speed, a and b, L, K: size, speed, pressure, fan

Keys: D, K, L, Q, a, b, dT, density, fan_efficiency, friction, heat, roughness, speed, viscosity

```json
{"operation": "air_duct", "params": {"Q": [600, "m3/h"], "friction": 0.8, "L": 25, "K": 6}}
```

### `cooling_load`

Air conditioning cooling load of a room.

In short: surfaces [[A, U], ...], windows [[A, g, W/m2], ...], people, equipment, air_flow, outside, inside: summer heat to remove

Keys: air_flow, equipment, inside, inside_humidity, margin, outside, outside_humidity, people, person_latent, person_sensible, surfaces, windows

```json
{"operation": "cooling_load", "params": {"surfaces": [[60, 0.3], [12, 1.4]], "windows": [[12, 0.35, 450]], "people": 6, "equipment": 900, "air_flow": [180, "m3/h"], "outside": 34, "inside": 26}}
```

### `compressed_air`

Compressed air system: compressor size, air tank, pipe; vacuum time of suction cups and ejectors.

In short: p, users [[free air a cycle m3, cycles a minute]], pipe_length: compressor, tank, pipe; kind vacuum: volume, pump_flow, vacuum: time

Keys: duty, efficiency, kind (plant|vacuum), leak, leaks, p, p_start, pipe_d, pipe_length, pump_flow, pump_limit, starts_per_hour, tank, tank_drop, users, vacuum, volume

```json
{"operation": "compressed_air", "params": {"p": [6, "bar"], "users": [[0.0012, 20], [0.0004, 60]], "pipe_length": 40, "tank": 0.1}}
```

### `plate_exchanger`

Plate heat exchanger: number of plates, pressure drop, water to water.

In short: power, T_hot_in, T_hot_out, T_cold_in, T_cold_out, plates, plate_width, plate_height, chevron: water to water

Keys: T_cold_in, T_cold_out, T_hot_in, T_hot_out, chevron, drop_max, enlargement, fouling, gap, k_plate, margin, plate_height, plate_width, plates, port_d, power, thickness

```json
{"operation": "plate_exchanger", "params": {"power": [35, "kW"], "T_hot_in": [65, "C"], "T_hot_out": [45, "C"], "T_cold_in": [15, "C"], "T_cold_out": [50, "C"]}}
```

### `pipe_insulation`

Insulation thickness of a pipe, heat loss, condensation on cold pipes, freezing of water in a pipe.

In short: shape pipe or flat, d, thickness or loss_max, T_surface or humidity, T_fluid, T_air, k, wind, water: insulation, condensation, freezing

Keys: T_air, T_fluid, T_surface, d, dew_point, emissivity, h_out, hours, humidity, k, length, loss_max, price_energy, shape (pipe|flat), thickness, water (yes|no), wind

```json
{"operation": "pipe_insulation", "params": {"d": [60, "mm"], "T_fluid": [80, "C"], "loss_max": 15}}
```

### `refrigerant_properties`

Refrigerant properties: saturation pressure and temperature, enthalpy, density of R134a, R290, R32, CO2, ammonia.

In short: fluid (R134a, R290, R600a, R32, R410A, R1234yf, R1234ze(E), R744, R717), T or p, x, superheat or subcooling: pressure, enthalpy, density

Keys: T, fluid (R134a|R290|R600a|R32|R410A|R1234yf|R1234ze(E)|R744|R717), p, subcooling, superheat, x

```json
{"operation": "refrigerant_properties", "params": {"fluid": "R134a", "T": [-10, "C"], "superheat": 5}}
```

### `refrigeration_cycle`

Refrigeration cycle, freezer, cold room: COP, compressor displacement with a real refrigerant.

In short: fluid, T_evaporation, T_condensation, superheat, subcooling (or h1, h2s, h3), cooling_power, isentropic_efficiency, n: COP, compressor, exchangers

Keys: T_condensation, T_evaporation, U_condenser, U_evaporator, cooling_power, dT_condenser, dT_evaporator, fluid, h1, h2, h2s, h3, heating_power, isentropic_efficiency, n, subcooling, superheat, v1, volumetric_efficiency

```json
{"operation": "refrigeration_cycle", "params": {"fluid": "R290", "T_evaporation": [-10, "C"], "T_condensation": [40, "C"], "cooling_power": 3000, "n": [2900, "rpm"], "U_evaporator": 30, "dT_evaporator": 8, "U_condenser": 30, "dT_condenser": 10}}
```

### `wood_stove`

Firewood for the winter, wood stove power, moisture of wood, flue diameter.

In short: power, moisture, heat_need, efficiency: wood, air, flue

Keys: air_ratio, density, efficiency, gas_speed, gas_temperature, heat_need, hours, moisture, power, price, species (beech_oak|birch|spruce_fir|poplar), stack

```json
{"operation": "wood_stove", "params": {"power": 8000, "moisture": 0.2, "heat_need": [9000, "kWh"], "price": 0.18}}
```

## `water_sun`

### `simultaneous_demand`

Water demand of taps, simultaneity, pipe.

In short: flows [[tap flow, number], ...] with a, b, c; or powers [[W, number, share], ...]

Keys: a, b, c, flows, powers, speed

```json
{"operation": "simultaneous_demand", "params": {"flows": [[[0.1, "L/s"], 3], [[0.2, "L/s"], 1]]}}
```

### `rain_runoff`

Rain water from a roof, gutter, downpipe, tank.

In short: surfaces [[m2, coefficient], ...], intensity (mm/h) or idf_a, idf_n, duration; pipe_slope; yearly_rain (mm): flow, pipe, water to collect

Keys: area, duration, filter_efficiency, idf_a, idf_n, intensity, n, pipe_slope, surfaces, yearly_rain

```json
{"operation": "rain_runoff", "params": {"surfaces": [[250, 0.95], [400, 0.3]], "intensity": 120, "pipe_slope": 0.01, "yearly_rain": 950}}
```

### `tank_balance`

Water tank balance between inflow and use.

In short: inflow and outflow in every step, capacity, start: size of a tank, overflow, shortage

Keys: capacity, inflow, outflow, start

```json
{"operation": "tank_balance", "params": {"inflow": [5, 5, 5, 5], "outflow": [0, 12, 6, 2], "capacity": 10}}
```

### `solar_tilted`

Sunlight on a tilted panel, best tilt, energy of a day.

In short: latitude, day_of_year, tilt_deg, azimuth_deg (0 = towards the equator, west positive), global_horizontal (Wh/m2 a day), obstacle_height, panel_length: sun on a panel, shadows, rows

Keys: albedo, azimuth_deg, day_of_year, diffuse_share, global_horizontal, latitude, obstacle_height, panel_length, tilt_deg

```json
{"operation": "solar_tilted", "params": {"latitude": 45.5, "day_of_year": 355, "tilt_deg": 35, "global_horizontal": 1300, "obstacle_height": 2, "panel_length": 1.7}}
```

### `solar_collector`

Solar thermal collector, hot water from the sun.

In short: area, irradiance, eta0, a1, a2, fluid, ambient, energy_day, tank_volume: efficiency and heat

Keys: a1, a2, ambient, area, energy_day, eta0, fluid, irradiance, start_temperature, tank_volume

```json
{"operation": "solar_collector", "params": {"area": 4, "irradiance": 800, "fluid": 50, "ambient": 15, "energy_day": 4500, "tank_volume": 0.3}}
```

### `energy_balance`

Hourly energy balance of solar panels, battery and house, self-consumption.

In short: production and consumption (kWh in every hour), battery (kWh), power_limit, efficiency, buy_price, sell_price: self-sufficiency, grid, saving

Keys: battery, buy_price, consumption, cyclic (yes|no), efficiency, min_share, power_limit, production, sell_price, start_share, step_hours

```json
{"operation": "energy_balance", "params": {"production": [0, 0, 0, 0, 0, 0, 0, 0.3, 1, 2, 3, 3.6, 3.8, 3.5, 2.8, 1.8, 0.8, 0.2, 0, 0, 0, 0, 0, 0], "consumption": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.8, 0.5, 0.4, 0.4, 0.6, 1.2, 0.6, 0.4, 0.4, 0.5, 0.8, 1.5, 1.8, 1.4, 0.9, 0.5, 0.4], "battery": 10, "buy_price": 0.28, "sell_price": 0.08, "cyclic": "yes"}}
```

## `shelter_water`

### `shelter_air`

Air for people in a closed shelter, bunker or panic room: CO2, oxygen, ventilation, heat of people and servers.

In short: people, volume, air_per_person (m3/h) or air_flow, co2_limit (0.01 for 1 %), equipment (W of servers), outside, inside_limit, wall_loss: CO2 reached, time without air, heat, temperature

Keys: air_flow, air_per_person, co2_limit, co2_outside, co2_per_person, equipment, heat_per_person, inside_limit, outside, oxygen_limit, oxygen_per_person, people, volume, wall_loss

```json
{"operation": "shelter_air", "params": {"people": 8, "volume": 50, "air_per_person": 3, "equipment": 300, "outside": 20, "inside_limit": 30}}
```

### `overpressure_valve`

Over-pressure of a room, relief valve and leaks, opening area.

In short: flow with dp, or area of the leaks: openings that keep the over-pressure

Keys: Cd, area, count, dp, flow

```json
{"operation": "overpressure_valve", "params": {"flow": [150, "m3/h"], "dp": 50}}
```

### `carbon_filter`

Activated carbon filter: mass, bed depth, contact time, service life.

In short: flow, area, depth or residence_time; concentration, capacity, rate_constant: activated carbon, contact time, life

Keys: area, breakthrough, bulk_density, capacity, concentration, depth, flow, rate_constant, residence_time

```json
{"operation": "carbon_filter", "params": {"flow": [60, "m3/h"], "area": 0.17, "depth": [50, "mm"]}}
```

### `filter_train`

Filters in series, HEPA, prefilter and carbon: pressure drop, fan power.

In short: flow, stages [[name, Pa, at this flow, exponent], ...], overpressure, duct_loss: pressure and power of the fan

Keys: clogging, duct_loss, fan_efficiency, flow, overpressure, stages

```json
{"operation": "filter_train", "params": {"flow": [120, "m3/h"], "stages": [["coarse", 50, [500, "m3/h"], 1.5], ["carbon", 200, [150, "m3/h"], 1], ["HEPA", 250, [300, "m3/h"], 1]], "overpressure": 50}}
```

### `fallout_decay`

Nuclear fallout: dose rate that falls with time, rule of seven and ten, dose in a shelter.

In short: rate at time, at, stay_from, stay_to, shelter_factor: rule of seven and ten

Keys: at, rate, shelter_factor, stay_from, stay_to, time

```json
{"operation": "fallout_decay", "params": {"rate": 80, "time": [3, "h"], "at": [21, "h"], "stay_from": [3, "h"], "stay_to": [48, "h"], "shelter_factor": 40}}
```

### `rain_tank`

Rain water harvesting: roof, storage tank, litres a day, dry spell.

In short: roof_area, monthly_rain (12 values in mm), rainy_days, tank, daily_use, dry_days: water collected, share covered, roof needed

Keys: daily_use, dry_days, first_flush, monthly_rain, rainy_days, roof_area, runoff, start_share, tank

```json
{"operation": "rain_tank", "params": {"roof_area": 120, "monthly_rain": [60, 60, 70, 90, 110, 90, 80, 90, 110, 100, 90, 70], "tank": 10, "daily_use": 0.3, "dry_days": 30}}
```

### `water_disinfection`

Disinfect water with chlorine, bleach dose, or ultraviolet lamp.

In short: volume with residual, demand, product_share: chlorine; or flow with uv_nominal_flow: ultraviolet

Keys: contact_time, demand, dose, flow, lamp_hours, product_density, product_share, residual, uv_nominal_flow, uv_power, volume

```json
{"operation": "water_disinfection", "params": {"volume": 1, "residual": 0.5, "demand": 1.5, "product_share": 0.05}}
```

### `pressure_tank`

Pressure tank of a water pump, autoclave, starts an hour.

In short: flow, p_on, p_off, starts_per_hour: tank of a water pump

Keys: flow, p_off, p_on, precharge, starts_per_hour, volume

```json
{"operation": "pressure_tank", "params": {"flow": [40, "L/min"], "p_on": [2, "bar"], "p_off": [3.5, "bar"]}}
```

### `fan_duct`

Fan with a duct or nozzle: working point, flow and air speed, part cooling.

In short: curve [[m3/s, Pa], ...] or p_max and Q_max, fans, outlet_area, loss_coefficient, target_speed: working point of a fan with its duct, air speed

Keys: Q_max, arrangement (parallel|series), curve, fans, known_drop, known_flow, loss_coefficient, outlet_area, p_max, rho, target_speed

```json
{"operation": "fan_duct", "params": {"curve": [[0, 55], [0.004, 38], [0.008, 24], [0.0118, 0]], "fans": 2, "outlet_area": [300, "mm2"], "loss_coefficient": 0.5, "target_speed": 10}}
```

### `dhw_storage`

Domestic hot water tank size, boiler volume for a family, reheat time.

In short: people or draws, power, T_store, T_cold: hot water store

Keys: T_cold, T_store, T_use, draws, litres_each, loop_length, loop_loss, loss, peak_share, peak_time, people, power, usable, volume

```json
{"operation": "dhw_storage", "params": {"people": 4, "power": 2000, "loop_length": 20}}
```
