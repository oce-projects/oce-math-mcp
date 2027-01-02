# Level 55: energy for a house and hydrogen: costs, cogeneration, water, biogas; cell, tank, engine, fuel cell, microturbine

[All the levels](README.md). Generated page.

## `home_energy`

### `fuel_generator`

Generator that burns a fuel: consumption, efficiency, how long the fuel lasts, cost of the kWh.

In short: power, fuel (propane, methane, hydrogen, diesel, kerosene, petrol, ethanol, wood_pellet) and one of efficiency, consumption, volume_consumption; stock, time, fuel_price: efficiency, kg for each kWh, duration

Keys: consumption, density, efficiency, fuel (hydrogen|methane|propane|diesel|ethanol|kerosene|petrol|wood_pellet), fuel_price, heat_share, lhv, power, stock, time, volume_consumption

```json
{"operation": "fuel_generator", "params": {"power": [6, "kW"], "fuel": "kerosene", "volume_consumption": [15.6, "L/h"]}}
```

### `energy_loop`

Perpetual motion check: can a generator feed itself, closed loop, energy that comes back.

In short: stages [[name, efficiency], ...], energy: how much comes back when a generator feeds the machine that makes its own fuel (always less than it started with)

Keys: energy, stages

```json
{"operation": "energy_loop", "params": {"stages": [["generator", 0.16], ["battery", 0.9], ["electrolyser", 0.6]], "energy": [0.5, "kWh"]}}
```

### `hydrogen_source`

Hydrogen from water, methane or ammonia compared, energy to extract it.

In short: source water, methane, methane_steam, ammonia or hydrogen_sulfide, mass, generator_efficiency: least energy to free hydrogen, compared

Keys: generator_efficiency, kwh_per_kg, mass, source (water|methane|methane_steam|ammonia|hydrogen_sulfide)

```json
{"operation": "hydrogen_source", "params": {"source": "methane", "mass": 1}}
```

### `cogeneration`

Cogeneration of electricity and hot water, micro CHP: saving and payback.

In short: power, electric_efficiency, heat_efficiency, hours, gas_price, electricity_price, used_heat, cost: saving, payback

Keys: boiler_efficiency, cost, electric_efficiency, electricity_price, gas_price, heat_efficiency, hours, maintenance, power, sell_price, used_electricity, used_heat

```json
{"operation": "cogeneration", "params": {"power": 1000, "electric_efficiency": 0.25, "heat_efficiency": 0.65, "hours": 2000, "gas_price": 0.12, "electricity_price": 0.4, "cost": 12000}}
```

### `energy_cost`

Cost of a kWh and payback of solar, wind, generator, battery compared, cheapest energy for a house.

In short: options [{name, cost, energy, used_share, sell_price, upkeep, fuel_cost, life, incentive, yearly_loss}], electricity_price, rate: cost of a kWh, payback, best

Keys: electricity_price, options, rate

```json
{"operation": "energy_cost", "params": {"options": [{"name": "solar", "cost": 8000, "energy": 6600, "used_share": 0.35, "sell_price": 0.08, "upkeep": 100, "life": 25}, {"name": "solar and battery", "cost": 14000, "energy": 6300, "used_share": 0.65, "sell_price": 0.08, "upkeep": 100, "life": 20}], "electricity_price": 0.4}}
```

### `micro_hydro`

Electricity from a stream, small hydroelectric turbine.

In short: Q, H, efficiency: power of a stream

Keys: H, Q, efficiency, head_loss, hours, speed

```json
{"operation": "micro_hydro", "params": {"Q": [5, "L/s"], "H": 20}}
```

### `biogas`

Biogas from manure and waste, digester, methane, electricity.

In short: feed [[name, kg a day, volatile share, m3 of methane for each kg], ...]: gas, electricity, digester

Keys: dilution, feed, generator_efficiency, heat_share, retention_days

```json
{"operation": "biogas", "params": {"feed": [["kitchen waste", 2, 0.22, 0.4]], "generator_efficiency": 0.25}}
```

### `heat_to_power`

Electricity from a stove or waste heat: Stirling, thermoelectric, ORC, steam.

In short: type thermoelectric, stirling, orc or steam, heat, hot, cold: power from a stove or waste heat

Keys: cold, heat, hot, hours, share_of_carnot, type (thermoelectric|stirling|orc|steam)

```json
{"operation": "heat_to_power", "params": {"type": "stirling", "heat": 8000, "hot": [600, "C"], "cold": 50, "hours": 1500}}
```

### `year_balance`

Months of the year without enough energy, solar against consumption, off grid.

In short: sources {name: 12 kWh}, consumption, electricity_price: months without enough energy

Keys: backup_efficiency, consumption, electricity_price, fuel_kwh_per_kg, sources

```json
{"operation": "year_balance", "params": {"sources": {"solar": [260, 350, 560, 640, 730, 760, 830, 740, 580, 400, 260, 220]}, "consumption": 400, "electricity_price": 0.4}}
```

### `pv_simulation`

Photovoltaic simulator: solar panels production from latitude and longitude, coordinates, month by month, battery, self-sufficiency, how many panels.

In short: latitude, longitude, power, tilt_deg, azimuth_deg, consumption (kWh a year), profile (24 hours), battery (kWh): photovoltaic production of any place on the Earth, month by month, best tilt, share of the consumption, panels needed

Keys: albedo, azimuth_deg, battery, battery_efficiency, buy_price, consumption, horizontal, latitude, longitude, losses, noct, power, profile, sell_price, temperature_coefficient, tilt_deg

```json
{"operation": "pv_simulation", "params": {"latitude": 45.5, "longitude": 9.5, "power": [6, "kW"], "consumption": 4000, "battery": 10}}
```

### `battery_bank`

Battery bank off grid: lithium batteries in parallel, current, how many, hours and days of autonomy, short circuit.

In short: count, energy_each, voltage, V_min, I_recommended, I_max, load_power, charge_current, daily_use: current, batteries needed, hours, days, short circuit

Keys: I_max, I_recommended, I_short_circuit, V_min, charge_current, count, daily_sun, daily_use, efficiency, energy_each, load_power, max_per_group, usable_share, voltage

```json
{"operation": "battery_bank", "params": {"count": 6, "energy_each": [4.8, "kWh"], "voltage": 48, "V_min": 43.5, "I_recommended": 80, "I_max": 100, "I_short_circuit": 2500, "load_power": [10, "kW"], "charge_current": 200, "daily_use": [20, "kWh"]}}
```

### `dc_line`

Direct current cable: section, voltage drop, fuse, from solar panels or batteries to the inverter.

In short: power with the lowest voltage, or current; length, limit_percent, ampacity, parallel: section of a direct-current cable, drop, fuse

Keys: ampacity, conductor_temperature, current, efficiency, factor, length, limit_percent, parallel, power, section, voltage

```json
{"operation": "dc_line", "params": {"power": [6, "kW"], "efficiency": 0.93, "voltage": 43.5, "length": 2, "limit_percent": 1, "ampacity": 207}}
```

## `hydrogen`

### `electrolyzer`

Electrolyser, electrolysis of water: hydrogen produced, current, power, water used.

In short: type pem or alkaline, cells, I or mass with time, V_cell, area, auxiliary (kWh/kg): hydrogen, power, water, heat

Keys: I, V_cell, area, auxiliary, cells, faraday_efficiency, mass, time, type (pem|alkaline)

```json
{"operation": "electrolyzer", "params": {"type": "pem", "cells": 20, "mass": 0.5, "time": [6, "hour"]}}
```

### `hydrogen_drying`

Drying of hydrogen, moisture, dew point.

In short: p, temperature, dew_point, rate: water to remove

Keys: dew_point, p, rate, temperature, time

```json
{"operation": "hydrogen_drying", "params": {"p": [30, "bar"], "temperature": 60, "dew_point": -40}}
```

### `hydrogen_compression`

Compressor for hydrogen: work, stages, temperature.

In short: p1, p2, stages, rate: work, outlet temperature

Keys: T_limit, efficiency, motor_efficiency, p1, p2, rate, stages, temperature

```json
{"operation": "hydrogen_compression", "params": {"p1": [30, "bar"], "p2": [350, "bar"]}}
```

### `hydrogen_storage`

Hydrogen tank: volume, pressure, how long it lasts.

In short: mass or volume, p, p_min, consumption: tank, energy, duration

Keys: T_max, consumption, mass, p, p_min, temperature, volume

```json
{"operation": "hydrogen_storage", "params": {"mass": 1, "p": [30, "bar"]}}
```

### `hydrogen_gas`

Density and energy content of hydrogen gas.

In short: p, temperature, mass or volume: density, energy

Keys: mass, p, temperature, volume

```json
{"operation": "hydrogen_gas", "params": {"p": [30, "bar"], "mass": 1}}
```

### `hydrogen_engine`

Four-stroke piston engine that burns hydrogen: displacement, bore, consumption.

In short: four strokes, 100 % hydrogen; power, or bore and stroke; n, lambda (air ratio, about 2.2), injection port or direct, brake_efficiency: displacement, bore, consumption; its afr, lhv and mixture_gas_constant (gas_constant) go to cylinder_pressure

Keys: T_intake, bore, bore_stroke_ratio, brake_efficiency, compression_ratio, cylinders, injection (port|direct), lambda, n, p_intake, power, stroke, volumetric_efficiency

```json
{"operation": "hydrogen_engine", "params": {"power": [4, "kW"], "n": [3000, "rpm"], "lambda": 2.2}}
```

### `hydrogen_injector`

Injector hole for a hydrogen engine.

In short: fuel_per_cycle, n, p, window_deg: hole

Keys: Cd, fuel_per_cycle, n, p, p_back, temperature, window_deg

```json
{"operation": "hydrogen_injector", "params": {"fuel_per_cycle": 6e-06, "n": [3000, "rpm"], "p": [5, "bar"]}}
```

### `generator_set`

Generating set: alternator, speed, poles, current, power of the engine.

In short: power, power_factor, V, f, poles, phases, starting_power: speed, current, power of the engine

Keys: V, efficiency, f, phases, poles, power, power_factor, ratio, starting_power

```json
{"operation": "generator_set", "params": {"power": 3000, "V": 230, "f": 50, "poles": 2}}
```

### `fuel_cell`

Fuel cell: electricity from hydrogen, consumption, heat.

In short: cells, I or power: hydrogen, heat

Keys: I, V_cell, cells, power, time, utilization

```json
{"operation": "fuel_cell", "params": {"cells": 20, "power": 500, "time": [4, "h"]}}
```

### `hydrogen_leak`

Hydrogen leak, ventilation of a room, explosion limit.

In short: d with p, or rate; volume of the room, air_flow: ventilation, time to the 4 % that burns

Keys: Cd, air_flow, d, limit, p, p_out, rate, temperature, volume

```json
{"operation": "hydrogen_leak", "params": {"p": [6, "bar"], "d": [1, "mm"], "volume": 30}}
```

### `hydrogen_chain`

How much energy comes back through hydrogen: electrolyser, tank, engine, against a battery.

In short: energy_out or energy_in: how much comes back, compared with a battery

Keys: battery_efficiency, compression_kwh_per_kg, electrolyzer_kwh_per_kg, energy_in, energy_out, engine_efficiency, generator_efficiency, heat_recovery, losses

```json
{"operation": "hydrogen_chain", "params": {"energy_out": [10, "kWh"]}}
```

### `microturbine`

Small gas turbine, microturbine, turbocharger turned into a turbine: efficiency, fuel, wheel, speed.

In short: power, or impeller_diameter of a turbocharger, fuel hydrogen, methane, propane, diesel or ethanol, pressure_ratio, turbine_inlet, compressor_efficiency, turbine_efficiency, recuperator (0 without), heat_loss, time: efficiency, consumption with every fuel, hot water, wheel, rpm

Keys: ambient, combustion_efficiency, compressor_efficiency, flow_coefficient, fuel (hydrogen|methane|propane|diesel|ethanol), generator_efficiency, heat_loss, impeller_diameter, mechanical_efficiency, power, pressure_loss, pressure_ratio, recuperator, stack_temperature, time, turbine_efficiency, turbine_inlet, work_coefficient

```json
{"operation": "microturbine", "params": {"power": 1000, "fuel": "propane", "turbine_inlet": [900, "C"]}}
```
