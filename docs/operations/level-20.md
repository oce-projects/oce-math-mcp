# Level 20: optimization: networks, knapsack, QP, CPM; materials: data, choice, tests; drawing, tolerances, flat patterns

[All the levels](README.md). Generated page.

## `optimization`

### `transportation`

Transport of goods from depots to customers at least cost.

In short: supply, demand, cost (rows x columns), maximize

Keys: cost, demand, maximize, supply

```json
{"operation": "transportation", "params": {"supply": [20, 30, 25], "demand": [10, 35, 30], "cost": [[6.0, 18.0, 3.0], [15.0, 13.0, 16.0], [7.0, 16.0, 18.0]]}}
```

### `assignment`

Assign jobs to workers at least cost.

In short: cost matrix, maximize. Graphs: edges [[from, to, weight or capacity]], nodes are numbers or names

Keys: cost, maximize

```json
{"operation": "assignment", "params": {"cost": [[26.0, 9.0, 8.0, 14.0, 26.0], [4.0, 8.0, 16.0, 8.0, 12.0], [10.0, 3.0, 1.0, 3.0, 20.0], [29.0, 27.0, 21.0, 27.0, 14.0], [16.0, 19.0, 12.0, 8.0, 21.0]]}}
```

### `shortest_path`

Shortest path in a graph, route.

In short: edges, source, target, directed (default true; negative weights by Bellman-Ford)

Keys: directed, edges, source, target

```json
{"operation": "shortest_path", "params": {"edges": [["s", "a", 4], ["s", "b", 5], ["a", "c", -3], ["b", "a", -2], ["c", "t", 2], ["b", "t", 6]], "source": "s", "target": "t"}}
```

### `max_flow`

Maximum flow in a network.

In short: edges, source, sink (min cut too)

Keys: edges, sink, source

```json
{"operation": "max_flow", "params": {"edges": [[0, 1, 1], [1, 2, 1], [2, 3, 1], [1, 5, 1], [5, 3, 1], [0, 4, 1], [4, 2, 1]], "source": 0, "sink": 3}}
```

### `min_spanning_tree`

Minimum spanning tree, shortest cabling that joins all points.

In short: edges, maximize

Keys: edges, maximize

```json
{"operation": "min_spanning_tree", "params": {"edges": [[0, 1, 4], [0, 2, 3], [1, 2, 1], [1, 3, 2], [2, 3, 4], [3, 4, 2], [2, 4, 5]], "maximize": true}}
```

### `knapsack`

Knapsack, choose items within a budget or weight.

In short: values, weights (integers), capacity, kind zero_one, bounded (counts) or unbounded

Keys: capacity, counts, kind (zero_one|bounded|unbounded), values, weights

```json
{"operation": "knapsack", "params": {"values": [60, 100, 120, 30, 70], "weights": [10, 20, 30, 5, 15], "capacity": 50, "kind": "bounded", "counts": [2, 1, 1, 3, 2]}}
```

### `quadratic_program`

Quadratic programming.

In short: Q, c, A_eq, b_eq, A_ub, b_ub (convex, KKT multipliers)

Keys: A_eq, A_ub, Q, b_eq, b_ub, c

```json
{"operation": "quadratic_program", "params": {"Q": [[2.0, 0.5], [0.5, 1.0]], "c": [-1.0, -1.0], "A_ub": [[1, 1], [-1, 0], [0, -1]], "b_ub": [0.5, 0, 0]}}
```

### `critical_path`

Project schedule, critical path, duration of activities, PERT.

In short: activities [{name, duration or optimistic, most_likely, pessimistic, after}]. General LP and MILP: math_numeric linprog

Keys: activities

```json
{"operation": "critical_path", "params": {"activities": [{"name": "X", "optimistic": 2, "most_likely": 4, "pessimistic": 12}]}}
```

### `game_matrix`

Matrix game, Nash strategy.

In short: payoff of the row player, payoff_column when the game is not zero-sum, rows, columns: equilibria and mixed strategies

Keys: columns, payoff, payoff_column, rows

```json
{"operation": "game_matrix", "params": {"payoff": [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]}}
```

### `cutting_stock`

Cut list: bars, planks, plywood panels and sheets needed, cutting plan, waste, nesting.

In short: pieces [[length, number], ...] with stock a length, or [[width, height, number], ...] with stock [width, height], kerf, price: bars or sheets needed, cutting patterns

Keys: kerf, pieces, price, rotate (yes|no), stock

```json
{"operation": "cutting_stock", "params": {"pieces": [[1.2, 4], [0.75, 6], [2.1, 3]], "stock": 6, "kerf": 0.003, "price": 28}}
```

### `pareto_front`

Compare options with several goals, Pareto front, trade-off, best compromise.

In short: options {name: [values]}, goals [min, max], weights: options that no other beats

Keys: goals, options, weights

```json
{"operation": "pareto_front", "params": {"options": {"steel": [12, 40], "aluminium": [5, 70], "wood": [6, 75]}, "goals": ["min", "min"]}}
```

### `buy_or_rent`

Buy or rent, lease or purchase, life cycle cost, break-even years.

In short: price, residual, upkeep, rent, years, rate, inflation: cheaper choice

Keys: energy_buy, energy_rent, inflation, price, rate, rent, residual, upkeep, years

```json
{"operation": "buy_or_rent", "params": {"price": 12000, "residual": 3000, "upkeep": 600, "rent": 2800, "years": 6, "rate": 0.04, "inflation": 0.02}}
```

## `material_choice`

### `material_data`

Data of a material: tensile and yield strength, density, equivalent name of a steel, stainless, cast iron, aluminium, copper, titanium, magnesium, hard metal, white metal, brazing alloy, fibre, plastic, rubber; chemical element: melting and boiling point; steel for pressure at a temperature; heating value of a gas or fuel, density and speed of sound of a substance, Mohs hardness.

In short: name (S355J2, 1.4301, 42CrMo4, 6082, POM, NBR, Copper) or group, with size, condition, T (steels for pressure): strength, E, density, expansion, conductivity, service temperature, source

Keys: T, condition, count, group, name, size

```json
{"operation": "material_data", "params": {"name": "P265GH", "size": [10, "mm"], "T": [300, "C"]}}
```

### `material_select`

Choice of a material by index of merit, light and strong or stiff, spring, cheap.

In short: goal (light_strong_beam, light_stiff_panel, spring, flexure, heat_sink, ...), groups, size, yield_min, E_min, density_max, T_service, magnetic, prices: the best of the table

Keys: E_min, T_service, conductivity_min, count, density_max, elongation_min, goal (light_strong_tie|light_strong_beam|light_strong_panel|light_stiff_tie|light_stiff_beam|light_stiff_panel|spring|flexure|heat_sink|still_with_heat|least_thermal_stress), groups, magnetic (yes|no), prices, size, tensile_min, yield_min

```json
{"operation": "material_select", "params": {"goal": "light_strong_beam", "groups": ["aluminium", "structural steel", "stainless steel"], "size": [10, "mm"], "yield_min": [200, "MPa"]}}
```

### `material_name`

Meaning of the name of a steel or an alloy: what the letters and numbers mean, EN 10027, temper, treatment.

In short: name: what the name of a steel, cast iron, aluminium or copper alloy says

Keys: name

```json
{"operation": "material_name", "params": {"name": "S355J2+N"}}
```

### `chemical_resistance`

Which rubber or plastic is resistant to an acid, oil, fuel, solvent: chemical resistance of NBR, EPDM, FKM, PVC, PP.

In short: medium, material, T: which rubbers and plastics resist

Keys: T, material, medium

```json
{"operation": "chemical_resistance", "params": {"medium": "acetone", "material": "NBR"}}
```

### `corrosion_rate`

Corrosion in a year, allowance of thickness, galvanic couple.

In short: mass_loss with area, time, density; or current_density with M, electrons, cathode_ratio; or rate; thickness, life: loss in a year, allowance

Keys: M, area, cathode_ratio, current_density, density, electrons, life, mass_loss, rate, thickness, time

```json
{"operation": "corrosion_rate", "params": {"mass_loss": [3, "g"], "area": [0.02, "m2"], "time": [90, "day"], "density": 7850, "thickness": [6, "mm"], "life": [20, "year"]}}
```

### `wear_rate`

Wear by sliding, Archard, abrasion, wear factor from a test.

In short: F, K with hardness or k or volume (test), distance or speed with time, area, depth_max: volume, depth, distance allowed

Keys: F, K, area, depth_max, distance, duty, hardness, k, speed, time, volume

```json
{"operation": "wear_rate", "params": {"F": 200, "K": 1e-05, "hardness": [2000, "MPa"], "distance": [50, "km"], "area": [4, "cm2"], "depth_max": [0.5, "mm"]}}
```

### `tensile_test`

Evaluation of a tensile test, proof stress, hardening exponent.

In short: d or b, t, L0, forces [[extension, force], ...] or F_yield, F_max; or curve [[strain, stress], ...]; L_end, d_end: Rm, Rp0.2, E, elongation, reduction, hardening

Keys: E, F_max, F_yield, L0, L_end, area_end, b, curve, d, d_end, forces, offset, t

```json
{"operation": "tensile_test", "params": {"d": [10, "mm"], "L0": [50, "mm"], "F_yield": [28.5, "kN"], "F_max": [41, "kN"], "L_end": [63, "mm"], "d_end": [6.3, "mm"]}}
```

### `impact_transition`

Charpy impact tests, ductile to brittle transition temperature.

In short: points [[T, J], ...], energy, T_service: transition temperature of Charpy tests

Keys: T_service, energy, lower, points

```json
{"operation": "impact_transition", "params": {"points": [[-60, 8], [-40, 15], [-20, 45], [0, 95], [20, 120], [40, 125]], "T_service": -10}}
```

### `steel_phases`

Transformation temperatures of a steel, iron-carbon, hardenability, martensite.

In short: composition, cooling_rate (K/s), T_austenite, hold: Ac1, Ac3, Ms, pearlite, critical cooling rate, hardness

Keys: T_austenite, composition, cooling_rate, hold

```json
{"operation": "steel_phases", "params": {"composition": {"C": 0.42, "Si": 0.25, "Mn": 0.75, "Cr": 1.05, "Mo": 0.22}, "cooling_rate": 30}}
```

### `sliding_material`

Plain bearing material for dry sliding, pv limit of PTFE, POM, nylon, porous bronze, graphite.

In short: F with area or p, speed, T, material, depth_max: which dry sliding materials hold, wear in a km

Keys: F, T, area, depth_max, material, p, speed

```json
{"operation": "sliding_material", "params": {"F": 300, "area": [6, "cm2"], "speed": 0.2, "depth_max": [0.3, "mm"]}}
```

### `galvanic_pair`

Two metals in contact, galvanic series, which one corrodes.

In short: metals: which one corrodes when they touch in the wet

Keys: metals

```json
{"operation": "galvanic_pair", "params": {"metals": ["steel", "copper"]}}
```

## `drawing_tolerances`

### `general_tolerance`

Tolerance of a size without limits, ISO 2768 m K, tolerances of castings CT, welded structures ISO 13920, rubber parts and die castings.

In short: kind (linear, radius, angle, flatness, perpendicularity, symmetry, runout, rubber_fixed, rubber_closure, die_cast_aluminium, casting, weld_linear, weld_flat), class (m, K, M3, CT9, B, F), size

Keys: class, kind (linear|radius|angle|straightness|flatness|perpendicularity|symmetry|runout|rubber_fixed|rubber_closure|die_cast_aluminium|casting|weld_linear|weld_flat), size

```json
{"operation": "general_tolerance", "params": {"kind": "casting", "class": "CT8", "size": [120, "mm"]}}
```

### `thread_limits`

Tolerance limits of a metric thread 6g 6H, go and no-go gauge, pitch diameter.

In short: size M10 or M10x1, class 6g or 6H, measured_mid: limits of the diameters, GO and NO GO

Keys: class, measured_mid, pitch, size

```json
{"operation": "thread_limits", "params": {"size": "M10", "class": "6g"}}
```

### `form_error`

Form error from measured points: flatness, roundness, straightness, cylindricity, run-out, coordinate measuring.

In short: kind (straightness, flatness, roundness, cylindricity, parallelism, perpendicularity, runout, total_runout), points, unit, datum_points or datum_axis, tolerance: smallest zone

Keys: datum_axis, datum_points, kind (straightness|flatness|roundness|cylindricity|parallelism|perpendicularity|runout|total_runout), points, tolerance, unit (mm|um|m|in)

```json
{"operation": "form_error", "params": {"kind": "roundness", "points": [[25.01, 0.0], [21.6506, 12.5], [12.495, 21.642], [0.0, 25.0], [-12.505, 21.6593], [-21.6506, 12.5], [-24.99, 0.0], [-21.6506, -12.5], [-12.505, -21.6593], [-0.0, -25.0], [12.495, -21.642], [21.6506, -12.5]], "tolerance": [0.03, "mm"]}}
```

### `virtual_condition`

Virtual condition, maximum material, envelope requirement, functional gauge.

In short: hole_min, hole_max, hole_tolerance, pin_min, pin_max, pin_tolerance, hole_actual, modifier: gauge size, bonus, whether pairs always go together

Keys: hole_actual, hole_max, hole_min, hole_tolerance, modifier (maximum_material|none), pin_actual, pin_max, pin_min, pin_tolerance

```json
{"operation": "virtual_condition", "params": {"hole_min": [10.2, "mm"], "hole_max": [10.4, "mm"], "hole_tolerance": [0.1, "mm"], "pin_min": [9.8, "mm"], "pin_max": [10, "mm"], "pin_tolerance": [0.05, "mm"], "hole_actual": [10.3, "mm"]}}
```

### `fit_choice`

Choice of a fit by its use: running, sliding, press, fit of a ball bearing on shaft and housing.

In short: use (running, sliding, location, transition, press, bearing_inner, bearing_outer) or search, size, clearance_min, clearance_max: usual fits

Keys: clearance_max, clearance_min, count, search, size, use

```json
{"operation": "fit_choice", "params": {"use": "sliding", "size": [30, "mm"]}}
```

### `drawing_sheet`

Sheet size A3 and scale of a drawing, line widths, lettering.

In short: length, width, height of the part, views 1 to 3, scale "1:2", sheet, smallest: sheet, scale, widths of lines, height of text

Keys: gap, height, length, scale, sheet, smallest, views (3|2|1), width

```json
{"operation": "drawing_sheet", "params": {"length": [300, "mm"], "width": [120, "mm"], "height": [80, "mm"], "smallest": [2, "mm"]}}
```

### `drawing_symbols`

Symbols of drawings: welds, geometric tolerances, surface, lines, threads, hydraulic, electric, piping diagram.

In short: group (lines, dimensions, geometric, surface, welds, parts, hydraulic, electric, piping) or search

Keys: group, search

```json
{"operation": "drawing_symbols", "params": {"group": "welds"}}
```

### `safety_sign`

Safety sign: size for the distance, shape and colour.

In short: kind (prohibition, warning, mandatory, safe_condition, fire), distance, area: shape, colours, size

Keys: area, distance, factor, kind (prohibition|warning|mandatory|safe_condition|fire)

```json
{"operation": "safety_sign", "params": {"kind": "warning", "distance": 20}}
```

### `sheet_development`

Development of sheet metal: cone, elbow in segments, cut cylinder, square to round, tee branch, flat pattern.

In short: shape (cut_cylinder: D, h, angle_deg

Keys: D, R, a, angle_deg, b, count, d, h, offset, pieces, shape (cut_cylinder|cone|elbow|square_to_round|tee), t

```json
{"operation": "sheet_development", "params": {"shape": "elbow", "D": [300, "mm"], "t": [1, "mm"], "R": [450, "mm"], "angle_deg": 90, "pieces": 5}}
```

### `projection_views`

Isometric axonometric orthographic view of points, true length of a line.

In short: points [[x, y, z], ...], view (isometric, dimetric, cavalier, cabinet, front, top, left...), full_scale: points on paper, true lengths

Keys: full_scale (yes|no), points, unit (mm|um|m|in), view

```json
{"operation": "projection_views", "params": {"points": [[0, 0, 0], [100, 0, 0], [100, 50, 0], [100, 50, 30]], "view": "isometric"}}
```

### `roughness_process`

Roughness Ra by process, N grades, microinch.

In short: Ra, or grade N7, or process: who makes it, grade, microinches

Keys: Ra, grade, process

```json
{"operation": "roughness_process", "params": {"Ra": [1.6, "um"]}}
```
