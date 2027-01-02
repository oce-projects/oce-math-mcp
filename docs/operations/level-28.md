# Level 28: materials: composites, fracture, creep, strain life, diffusion, filaments; slotted profiles; printed gearbox series

[All the levels](README.md). Generated page.

## `materials`

### `composite_ply`

Elastic properties of a fibre composite ply, carbon fibre.

In short: fibre_modulus, matrix_modulus, fibre_poisson, matrix_poisson, fibre_fraction or weight_fraction with densities; sigma_1, sigma_2, tau_12 with strength_xt, strength_xc, strength_yt, strength_yc, strength_s for Tsai-Hill and Tsai-Wu

Keys: fibre_density, fibre_fraction, fibre_modulus, fibre_poisson, fibre_shear, matrix_density, matrix_modulus, matrix_poisson, matrix_shear, sigma_1, sigma_2, strength_s, strength_xc, strength_xt, strength_yc, strength_yt, tau_12, weight_fraction

```json
{"operation": "composite_ply", "params": {"fibre_modulus": [230, "GPa"], "matrix_modulus": [3.4, "GPa"], "fibre_fraction": 0.6, "matrix_poisson": [30, "%"]}}
```

### `laminate_clt`

Laminate of composite plies, stiffness ABD, failure.

In short: e1, e2, g12, nu12, plies [[angle deg, thickness m], ...] bottom to top, forces [Nx, Ny, Nxy], moments [Mx, My, Mxy], strengths

Keys: e1, e2, forces, g12, moments, nu12, plies, strength_s, strength_xc, strength_xt, strength_yc, strength_yt

```json
{"operation": "laminate_clt", "params": {"e1": 70000000000.0, "e2": 70000000000.0, "g12": 26320000000.0, "nu12": 0.33, "plies": [[0, 0.002], [0, 0.002]]}}
```

### `fracture_mechanics`

Fracture toughness, critical crack length.

In short: stress, crack_length, geometry infinite, center_finite, edge_finite, edge_semi_infinite or penny, width, geometry_factor, fracture_toughness, yield_strength, youngs_modulus

Keys: condition (plane_strain|plane_stress), crack_length, fracture_toughness, geometry (infinite|center_finite|edge_finite|edge_semi_infinite|penny), geometry_factor, poisson, stress, width, yield_strength, youngs_modulus

```json
{"operation": "fracture_mechanics", "params": {"stress": [100, "MPa"], "crack_length": 0.002, "geometry": "infinite", "youngs_modulus": [210, "GPa"], "poisson": 0.3}}
```

### `crack_growth`

Crack growth by fatigue, Paris law.

In short: paris_c, paris_m (dK in MPa m^0.5), stress_range, initial_crack, final_crack or fracture_toughness with max_stress, geometry

Keys: final_crack, fracture_toughness, geometry (infinite|center_finite|edge_finite|edge_semi_infinite|penny), geometry_factor, initial_crack, max_stress, paris_c, paris_m, stress_range, threshold, width

```json
{"operation": "crack_growth", "params": {"paris_c": 1e-11, "paris_m": 3, "stress_range": 100000000.0, "initial_crack": 0.001, "final_crack": 0.01}}
```

### `creep`

Creep at high temperature, life, Larson-Miller.

In short: mode larson_miller (two of temperature, rupture_time in h, lmp) or norton (coefficient, exponent, activation_energy, stress, temperature)

Keys: activation_energy, coefficient, exponent, lmp, lmp_constant, mode (larson_miller|norton), monkman_grant, monkman_grant_m, rupture_time, stress, temperature, temperature_2

```json
{"operation": "creep", "params": {"mode": "larson_miller", "temperature": [600, "C"], "rupture_time": 1000}}
```

### `strain_life`

Low cycle fatigue, strain life.

In short: youngs_modulus, fatigue_strength_coefficient and exponent, fatigue_ductility_coefficient and exponent, strain_amplitude, mean_stress, correction none, morrow or swt, cyclic_k, cyclic_n, stress_concentration with nominal_amplitude (Neuber)

Keys: correction (none|morrow|swt), cyclic_k, cyclic_n, fatigue_ductility_coefficient, fatigue_ductility_exponent, fatigue_strength_coefficient, fatigue_strength_exponent, mean_stress, nominal_amplitude, strain_amplitude, stress_concentration, youngs_modulus

```json
{"operation": "strain_life", "params": {"youngs_modulus": 200000000000.0, "fatigue_strength_coefficient": 900000000.0, "fatigue_strength_exponent": -0.09, "fatigue_ductility_coefficient": 0.5, "fatigue_ductility_exponent": -0.6, "strain_amplitude": 0.01}}
```

### `rainflow_count`

Rainflow cycle counting, Miner damage.

In short: series, sn_exponent, sn_reference [S, N]

Keys: endurance_range, series, sn_exponent, sn_reference

```json
{"operation": "rainflow_count", "params": {"series": [0, 10, 0, 5, 0], "sn_exponent": 3, "sn_reference": [10, 1000], "endurance_range": 6}}
```

### `solid_diffusion`

Diffusion in solids, carburizing depth, Fick.

In short: diffusivity or d0 with activation_energy and temperature, surface_concentration, initial_concentration, time, depth, target_concentration

Keys: activation_energy, d0, depth, diffusivity, initial_concentration, surface_concentration, target_concentration, temperature, time

```json
{"operation": "solid_diffusion", "params": {"diffusivity": 1e-11, "surface_concentration": 1.0, "initial_concentration": 0.2, "time": 14400.0, "depth": 0.0005}}
```

### `hydrogen_service`

Hydrogen embrittlement, permeation through steel, which steel for hydrogen.

In short: p, T, thickness (300-series steel), Rm, HRC, cycles: permeation of hydrogen, choice of the steel

Keys: HRC, Rm, T, area, cycles, diffusivity, diffusivity_energy, material (austenitic|other), p, permeability, permeability_energy, thickness

```json
{"operation": "hydrogen_service", "params": {"p": [350, "bar"], "thickness": [5, "mm"], "area": 1, "Rm": [600, "MPa"], "HRC": 18}}
```

### `solid_fem`

Finite element analysis FEM of a solid part, printed bracket or bearing housing: stress and deflection.

In short: shapes (box, cylinder, cut), fixed, loads, E, E_z, strength, strength_z, detail: stress, layers, movement, safety

Keys: E, E_z, deflection_max, density, detail (low|medium|high), fill, fixed, gravity (x|y|z), loads, nu, safety, shapes, strength, strength_z

```json
{"operation": "solid_fem", "params": {"shapes": [{"at": [0, 0, 0], "size": [0.06, 0.03, 0.008]}, {"at": [0, 0, 0.008], "size": [0.008, 0.03, 0.03]}], "fixed": [{"at": [0, 0, 0], "size": [0.06, 0.03, 0]}], "loads": [{"at": [0, 0, 0.033], "size": [0.008, 0.03, 0.005], "force": [30, 0, 0]}], "E": [2.1, "GPa"], "strength": [50, "MPa"], "strength_z": [25, "MPa"], "detail": "low"}}
```

### `print_material`

Filament for 3D printing: which filament resists heat, thermally conductive filament, data sheets of PLA PETG ABS ASA nylon TPU carbon fibre filaments, strength, modulus, softening temperature, drying.

In short: id of a filament, or family, maker, fibre, temperature, strength_min, conductive, no_enclosure, sort: data sheets of 116 filaments

Keys: E_min, conductive, count, density_max, elongation_min, family, fibre (none|carbon|glass|other), id, maker, no_enclosure, sort (strength|strength_z|E|temperature|elongation|impact), strength_min, strength_z_min, temperature

```json
{"operation": "print_material", "params": {"id": "bambu_petg_hf"}}
```

### `slotted_profile`

Slotted aluminium profile of a frame: T slot extrusion Bosch Rexroth, item, 40x40, 45x45, 8020, inertia, deflection, choose the profile for a span and a load.

In short: profile (45x45L) or maker, slot, with length, F, q, support, axis, deflection_max, pull: the lightest that holds; I, W, mass, deflection, slot force

Keys: F, I_needed, W_needed, axis (strong|weak), deflection_max, length, maker, profile, pull, q, safety, slot, support (cantilever|simple|fixed)

```json
{"operation": "slotted_profile", "params": {"profile": "45x45L", "length": 1, "F": 500}}
```

## `printed_gearboxes`

### `gearbox_series`

Catalogue of a standard series of gearboxes as a maker of gear motors does: one housing, many ratios, torque of each, for a NEMA 17 or 23 motor.

In short: a and b (centre distances and widths of 1 or 2 stages), ratios, n1, motor_torque, material1, teeth, hours: teeth and torque of every ratio in one housing

Keys: K_A, a, ambient, b, duty, hours, layer_share, lubrication, material1, material2, motor_torque, n1, print_axis, ratios, reversing, safety, teeth (spur|herringbone), tolerance

```json
{"operation": "gearbox_series", "params": {"a": [[55, "mm"], [55, "mm"]], "b": [[12, "mm"], [22, "mm"]], "ratios": [5, 10, 20], "n1": [300, "rpm"], "motor_torque": 0.25, "material1": "bambu_pa6_cf"}}
```

### `right_angle_series`

Series of right-angle gearboxes with bevel gears in one housing, catalogue with rated torque and radial load, printed for a NEMA 17.

In short: space, ratios, n1, motor_torque, material1, shaft1, shaft2, bearing2, span2, overhang2: bevel teeth, torque, radial load of each ratio

Keys: K_A, ambient, bearing2, duty, hours, housing, layer_share, lubrication, material1, material2, motor_torque, n1, overhang2, print_axis, ratios, safety, shaft1, shaft2, shaft2_bore, shaft2_material, sigma_allow, space, span2, tolerance

```json
{"operation": "right_angle_series", "params": {"space": [70, "mm"], "ratios": [1, 2, 3], "n1": [300, "rpm"], "motor_torque": 0.25, "material1": "bambu_pa6_cf", "shaft1": [5, "mm"], "shaft2": [12, "mm"], "bearing2": "6001", "span2": [60, "mm"], "overhang2": [20, "mm"]}}
```

### `print_shaft`

3D printed shaft: torsion between the layers, turning bending, hex or D joint with the gear.

In short: d, section round, D, hex, square, T, M or F with arm, n, joint_length, print_axis, material: safety

Keys: E, F, M, T, arm, bore, d, flat, hours, joint_length, length, material, n, print_axis (vertical|horizontal), safety, section (round|D|hex|square), strength, strength_z

```json
{"operation": "print_shaft", "params": {"d": [14, "mm"], "T": 0.6, "F": 40, "arm": [15, "mm"], "n": [150, "rpm"], "section": "hex", "joint_length": [15, "mm"], "material": "bambu_pa6_cf"}}
```

### `cross_pin`

Pin through the motor shaft and the printed gear, better than a set screw; drilled shaft strength, pin in a tube.

In short: T, shaft_d, shaft_bore, pin_d, hub_d, hub (filament): pin through shaft and gear, weakest part

Keys: K_A, T, edge, hub, hub_d, pin_d, pin_fy, safety, shaft_bore, shaft_d, shaft_fy, shaft_material, stress_factor

```json
{"operation": "cross_pin", "params": {"T": 0.4, "shaft_d": [5, "mm"], "pin_d": [1.5, "mm"], "hub_d": [14, "mm"], "hub": "bambu_pa6_cf"}}
```

### `print_seal`

3D printed TPU lip seal or labyrinth seal for a shaft, grease.

In short: kind lip or labyrinth, d, n, interference, lip_thickness; gap, length, oil_head: friction, leak

Keys: E, d, density, gap, hardness, interference, kind (lip|labyrinth), length, lip_length, lip_thickness, mu, n, oil_head, runout, viscosity

```json
{"operation": "print_seal", "params": {"d": [12, "mm"], "n": [150, "rpm"]}}
```

### `oil_fill`

How much oil in a gearbox for each mounting position, oil level, grease.

In short: box, wheels [{at, axis, d, b}], openings {name: {at, d}}, positions B3 to V6: level, volume

Keys: box, dip, openings, positions, wheels

```json
{"operation": "oil_fill", "params": {"box": [[80, "mm"], [60, "mm"], [80, "mm"]], "wheels": [{"at": [[40, "mm"], [30, "mm"], [40, "mm"]], "axis": "y", "d": [60, "mm"], "b": [12, "mm"]}], "openings": {"output": {"at": [[40, "mm"], [0, "mm"], [40, "mm"]], "d": [12, "mm"]}}}}
```

### `design_name`

Name a design: codes of products, parts, files and versions, part numbering scheme, read the code of a gearbox.

In short: product (R80) and parts [{group, name, material, ratio, variant, quantity}], version: codes and file names; or code: its meaning

Keys: code, family, parts, product, size, version

```json
{"operation": "design_name", "params": {"product": "R80", "parts": [{"group": "gears", "name": "pinion", "ratio": 3, "material": "PA6-CF"}, {"group": "housing", "name": "case", "material": "PETG", "quantity": 2}]}}
```

### `ribbed_wall`

Lightest plastic wall or cover with stiffening ribs: number, height and thickness of the ribs, material saved against a flat wall.

In short: a, b, F with patch or q, edges, material, deflection_max, load_type, rib_share (0.5 if moulded), fill, shell: lightest wall, with or without ribs

Keys: E, F, a, b, creep, deflection_max, density, edges (clamped|supported), fill, load_type (sustained|short), material, patch, q, rib_max, rib_share, ribs_max, safety, shell, strength, strength_z, wall_max, wall_min

```json
{"operation": "ribbed_wall", "params": {"a": [80, "mm"], "b": [80, "mm"], "F": 300, "material": "bambu_petg_basic", "deflection_max": [0.4, "mm"], "fill": 0.3}}
```

### `housing_ribs`

Optimise the housing of a gearbox: wall thickness and ribs by the loads of the bearings, movement of the seats, tilt of the shaft, material saved.

In short: inside [x, y, z], base, seats [{wall (x-, y+ ...), at, d, force}], material, deflection_max; print_axis, fill, shell: lightest gearbox housing, wall and ribs by the bearing loads, printed without supports

Keys: E, E_z, base (x-|x+|y-|y+|z-|z+), creep, deflection_max, density, fill, inside, load_type (sustained|short), material, print_axis, rib_height, ribs_max, safety, seats, shell, strength, strength_z, supports, wall_max, wall_min

```json
{"operation": "housing_ribs", "params": {"inside": [[80, "mm"], [80, "mm"], [80, "mm"]], "base": "z-", "material": "bambu_petg_basic", "seats": [{"wall": "y-", "at": [[40, "mm"], [40, "mm"]], "d": [28, "mm"], "force": [50, 150, 0]}], "deflection_max": [0.6, "mm"], "wall_min": [4, "mm"], "print_axis": "z", "fill": 0.3}}
```
