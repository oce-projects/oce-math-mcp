# Level 44: surveying and maps: distances, UTM, traverses, earthwork, altitude, tides; compressors, turbines, quality

[All the levels](README.md). Generated page.

## `surveying`

### `geodesic`

Distance and bearing between two points on Earth, GPS.

In short: from, to or waypoints

Keys: from, speed, to, waypoints

```json
{"operation": "geodesic", "params": {"from": [45.4642, 9.19], "to": [41.9028, 12.4964], "speed": [90, "km/h"]}}
```

### `map_projection`

Map projection UTM, coordinates conversion.

In short: point to UTM, or zone, easting, northing, hemisphere back

Keys: easting, hemisphere (north|south), northing, point, zone

```json
{"operation": "map_projection", "params": {"point": [45.4642, 9.19]}}
```

### `traverse`

Survey traverse, closure.

In short: legs [[length, azimuth from north], ...], start, end, angle_unit deg or gon: misclosure, adjusted points, area

Keys: angle_unit (deg|gon), end, legs, start

```json
{"operation": "traverse", "params": {"legs": [[100.02, 0], [80, 90.05], [100, 180], [80.01, 270]]}}
```

### `earthwork`

Earthwork volume, excavation, cut and fill.

In short: sections [[distance, cut area, fill area], ...] or grid of heights with cell_x, cell_y, level; swell, truck_volume

Keys: cell_x, cell_y, grid, level, sections, swell, truck_volume

```json
{"operation": "earthwork", "params": {"sections": [[0, 12, 0], [20, 8, 3], [40, 0, 10]], "truck_volume": 15}}
```

### `weighted_area`

Weighted mean over areas.

In short: rooms [[name, area, weight], ...], price_per_area: commercial area of a property

Keys: price_per_area, rooms

```json
{"operation": "weighted_area", "params": {"rooms": [["flat", 82, 1], ["balcony", 9, 0.3], ["cellar", 6, 0.25]], "price_per_area": 2300}}
```

### `standard_atmosphere`

Air pressure, density and temperature at an altitude.

In short: altitude or pressure, sea_level_pressure, temperature: pressure, density, height

Keys: altitude, pressure, sea_level_pressure, temperature

```json
{"operation": "standard_atmosphere", "params": {"altitude": 1500}}
```

### `tide_height`

Height of the tide at a time.

In short: mean_level, constituents [[amplitude, period, phase deg], ...], time, hours, chart_depth with depth_needed

Keys: chart_depth, constituents, depth_needed, hours, mean_level, time

```json
{"operation": "tide_height", "params": {"mean_level": 1.8, "constituents": [[1.2, [12.4206, "h"], 100], [0.4, [12, "h"], 130]], "time": [3, "h"], "depth_needed": 2, "chart_depth": 0.5}}
```

### `well_drawdown`

Water well: drawdown, pumping test, transmissivity, Theis, dynamic level.

In short: Q, T or test_times with test_drawdowns, S, r_well, time or R, static_level, available: level of a pumped well

Keys: Q, R, S, T, aquifer, available, k, loss_C, r, r_well, static_level, test_drawdowns, test_times, time

```json
{"operation": "well_drawdown", "params": {"Q": [1.5, "L/s"], "T": 0.0008, "S": 0.0002, "r_well": 0.08, "time": [8, "h"], "static_level": 12, "available": 10}}
```

### `irrigation_design`

Irrigation: water needed by a field or vegetable garden, evapotranspiration, drip line uniformity, watering interval.

In short: T_min, T_max, latitude_deg, day, Kc, rain, area; drip line: emitter_flow, spacing, line_length, line_d

Keys: C, ET0, Kc, T_max, T_min, area, day, depletion, efficiency, emitter_flow, emitter_pressure, emitter_x, hours, latitude_deg, line_d, line_length, rain, roots, slope, spacing, water_capacity

```json
{"operation": "irrigation_design", "params": {"T_min": [16, "C"], "T_max": [31, "C"], "latitude_deg": 45, "day": 196, "Kc": 1.05, "area": 200, "hours": 2, "water_capacity": 150, "roots": 0.4, "emitter_flow": [2, "L/h"], "spacing": 0.3, "line_length": 60, "line_d": [13.6, "mm"]}}
```

### `stormwater_storage`

Rainwater detention tank, soakaway, infiltration trench or well.

In short: area, runoff, idf_a, idf_n, outflow or permeability, width, depth: tank, trench or soakaway

Keys: area, depth, duration_max, idf_a, idf_n, kind (trench|well), length, outflow, permeability, runoff, safety, void, width

```json
{"operation": "stormwater_storage", "params": {"area": 300, "idf_a": 45, "idf_n": 0.35, "outflow": [1, "L/s"]}}
```

### `levelling`

Levelling with a level and staff, closing error, heights.

In short: readings [back, fore], start, end, length: heights and closing error

Keys: end, length, readings, start, tolerance

```json
{"operation": "levelling", "params": {"readings": [[1.52, 0.83], [1.61, 1.12], [1.4, 1.37]], "start": 100, "end": 101.2, "length": 400}}
```

### `curve_setting_out`

Road or path curve: tangent, stakes, deflection angles, vertical curve, clothoid.

In short: kind circle (R, angle_deg, stake, speed, transition) or vertical (g1, g2, L)

Keys: K, L, R, angle_deg, bank, friction, g1, g2, kind (circle|vertical), speed, stake, transition

```json
{"operation": "curve_setting_out", "params": {"R": 50, "angle_deg": 40, "stake": 5, "speed": [30, "km/h"]}}
```

## `machines_processes`

### `compressor_stages`

Piston compressor in stages: number of stages, power, discharge temperature, displacement.

In short: flow, p1, p2, T1, T_max, stages, clearance, speed: stages, power, temperatures, cylinder

Keys: R, T1, T_cooled, T_max, clearance, efficiency, flow, kappa, n_poly, p1, p2, speed, stages

```json
{"operation": "compressor_stages", "params": {"flow": [10, "m3/min"], "p1": [1, "bar"], "p2": [31, "bar"], "speed": [900, "rpm"]}}
```

### `fan_laws`

Fan laws: change of speed, diameter or density, type of fan by specific speed.

In short: flow, pressure, n, D; n2, D2, density2: type of fan, power, new point, noise

Keys: D, D2, density, density2, efficiency, flow, n, n2, power, pressure

```json
{"operation": "fan_laws", "params": {"flow": 2, "pressure": 800, "n": [1450, "rpm"], "D": [500, "mm"], "n2": [1740, "rpm"]}}
```

### `water_turbine`

Choice and size of a water turbine: Pelton, Francis, Kaplan, specific speed.

In short: head, flow, n, jets, suction_head: Pelton, Francis or Kaplan, wheel, jets, cavitation, runaway

Keys: T, altitude, efficiency, flow, head, jets, n, suction_head

```json
{"operation": "water_turbine", "params": {"head": 300, "flow": 0.5, "n": [750, "rpm"]}}
```

### `fluid_coupling`

Fluid coupling, hydraulic coupling: diameter, slip, heat, starting time.

In short: power, n1, slip, D, J, start_load: size, slip, heat, start

Keys: D, J, density, k_torque, n1, power, slip, start_load, start_ratio

```json
{"operation": "fluid_coupling", "params": {"power": [45, "kW"], "n1": [1470, "rpm"], "J": 12, "start_load": 150}}
```

### `piston_pump`

Reciprocating piston or plunger pump, duplex or triplex: pulsation and ripple of the flow, air vessel, suction.

In short: cylinders, bore, stroke, n, pressure, suction_length, suction_d: flow, ripple, air vessel, suction

Keys: T, bore, cylinders, double_acting (yes|no), n, pressure, ripple, rod_d, rod_ratio, stroke, suction_d, suction_height, suction_length

```json
{"operation": "piston_pump", "params": {"cylinders": 3, "bore": [50, "mm"], "stroke": [60, "mm"], "n": [200, "rpm"], "pressure": [40, "bar"], "suction_length": 2, "suction_d": [50, "mm"], "suction_height": 1}}
```

### `grinding`

Grinding: wheel speed, power, force, time.

In short: type, wheel_d, wheel_b, wheel_n, work_d, work_length, work_v, depth, stock: power, force, heat, time

Keys: depth, efficiency, feed, sparkout, specific_energy, stock, type (surface|cylindrical|plunge), wheel_b, wheel_d, wheel_n, work_d, work_length, work_v

```json
{"operation": "grinding", "params": {"type": "cylindrical", "wheel_d": [400, "mm"], "wheel_b": [50, "mm"], "wheel_n": [1450, "rpm"], "work_d": [50, "mm"], "work_length": [300, "mm"], "work_v": 0.3, "depth": [0.01, "mm"], "stock": [0.3, "mm"]}}
```

### `forging`

Forging force, upsetting, press or hammer size.

In short: type upset, strip or die; d, h, h_end, flow_stress, friction, ram_mass: force, work, blows

Keys: b, d, efficiency, flow_stress, friction, h, h_end, projected_area, ram_mass, shape_factor, speed, type (upset|strip|die)

```json
{"operation": "forging", "params": {"d": [100, "mm"], "h": [150, "mm"], "h_end": [60, "mm"], "flow_stress": [80, "MPa"], "ram_mass": 1000, "speed": 5}}
```

### `gear_cutting`

Hobbing, gear shaping and broaching: time, force, pitch of the broach.

In short: process hobbing, shaping or broaching; m, z, b, hob_d, v, feed; pitch, rise, teeth_cut, length: time, force

Keys: approach, b, feed, helix_deg, hob_d, length, m, passes, pitch, process (hobbing|shaping|broaching), rise, specific_force, starts, teeth_cut, v, z

```json
{"operation": "gear_cutting", "params": {"m": [3, "mm"], "z": 40, "b": [30, "mm"], "hob_d": [80, "mm"], "v": [80, "m/min"], "feed": [2, "mm"]}}
```

### `control_chart`

Control chart, statistical process control, Xbar R, p chart, c chart.

In short: data, type xbar_r, individuals, p or c, sizes, low, high: limits, signals, Cpk

Keys: data, high, low, mean, sigma, sizes, type (xbar_r|individuals|p|c)

```json
{"operation": "control_chart", "params": {"data": [[10.1, 9.9, 10.0], [10.2, 10.0, 9.8], [10.0, 10.1, 9.9], [9.9, 10.0, 10.1]], "low": 9.5, "high": 10.5}}
```

### `acceptance_sampling`

Acceptance sampling plan: sample size, acceptance number, operating curve.

In short: AQL, LTPD, alpha, beta, lot; or n and c: sampling plan, chance to accept

Keys: AQL, LTPD, alpha, beta, c, lot, n, p_defective

```json
{"operation": "acceptance_sampling", "params": {"AQL": 0.01, "LTPD": 0.05}}
```

### `steam_cycle`

Steam power plant with reheat and feed water heater, combined cycle.

In short: p_boiler, T_boiler, p_condenser, p_reheat, p_bleed, power, gas_power: efficiency, steam, fuel, combined cycle

Keys: T_boiler, T_reheat, boiler_efficiency, eta_pump, eta_turbine, gas_efficiency, gas_power, p_bleed, p_boiler, p_condenser, p_reheat, power, stack_share

```json
{"operation": "steam_cycle", "params": {"p_boiler": [150, "bar"], "T_boiler": [540, "C"], "p_condenser": [0.05, "bar"], "p_reheat": [35, "bar"], "p_bleed": [5, "bar"], "power": [100, "MW"], "gas_power": [200, "MW"]}}
```
