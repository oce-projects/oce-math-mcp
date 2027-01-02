# Level 11: fluids and heat

[All the levels](README.md). Generated page.

## `eng_fluids`

### `fluid_pipe`

Pressure drop of a liquid or gas in a pipe, friction, Reynolds number, speed, pipe diameter.

Keys: D, K, L, Q, dz, eps, mu, nu, p1, rho, v

```json
{"operation": "fluid_pipe", "params": {"D": 0.032, "L": 80, "Q": [0.0007241, "m3/s"], "rho": 998, "mu": 0.001, "eps": 7e-06}}
```

### `local_loss`

Local loss at a sudden enlargement or narrowing.

Keys: A1, A2, D1, D2, Q, g, mode (sudden_expansion|sudden_contraction|borda_carnot), mu, rho, v1, v2, xi

```json
{"operation": "local_loss", "params": {"mode": "borda_carnot", "xi": 1.0, "v1": 3.0, "v2": 1.0, "rho": 1000.0, "g": 9.81}}
```

### `aero_hydro_force`

Drag and lift force of a body or wing in air or water, terminal velocity.

Keys: A, Cd, Cl, T, c, m, rho, v

```json
{"operation": "aero_hydro_force", "params": {"rho": 1.225, "v": [108, "km/h"], "A": 2.2, "Cd": 0.3, "Cl": 0.1, "T": [15, "C"]}}
```

### `hydrostatics`

Pressure at a depth, force on a wall or gate, buoyancy, floating.

Keys: D, L, V, b, g, h, m, mode (pressure|buoyancy|plane_wall), p0, rho, shape (rectangle|circle), theta_deg, y_top

```json
{"operation": "hydrostatics", "params": {"mode": "plane_wall", "rho": 1000, "shape": "rectangle", "b": 2, "L": 3, "theta_deg": 60, "y_top": 1.5}}
```

### `pump_system`

Pump: power, head, NPSH, similarity laws, hydraulic cylinder force.

Keys: D, D1, D2, H, H1, NPSH_r, P1, Q, Q1, d, dp, eta, g, h_loss, mode (power|affinity|npsh|cylinder), n, n1, n2, p, p_s, p_v, rho, rho1, rho2, z_s

```json
{"operation": "pump_system", "params": {"mode": "cylinder", "D": [63, "mm"], "d": [36, "mm"], "p": [160, "bar"], "Q": [20, "L/min"], "eta": 0.95}}
```

### `open_channel`

Water in an open channel or half full pipe, slope, Manning.

Keys: D, Q, S, b, g, n, shape (rectangular|trapezoidal|circular), y, z

```json
{"operation": "open_channel", "params": {"shape": "circular", "D": 0.1203, "n": 0.011, "S": 0.01, "y": 0.1203}}
```

### `flow_meter`

Flow measured by orifice, venturi, nozzle, weir, Pitot.

Keys: Cd, D, Q, b, d, dp, eps, g, h, rho, theta_deg, type (orifice|nozzle|venturi|weir_rect|weir_v)

```json
{"operation": "flow_meter", "params": {"type": "venturi", "D": 0.1, "d": 0.05, "Cd": 0.98, "rho": 1000.0, "Q": 0.01257}}
```

### `compressible_flow`

Gas at high speed, nozzle, Mach number, shock wave, choked flow.

Keys: A, A_ratio, M, M1, R, T0, branch (subsonic|supersonic), gamma, mode (isentropic|area_mach|normal_shock|choked), p0

```json
{"operation": "compressible_flow", "params": {"mode": "area_mach", "A_ratio": 2.0, "branch": "supersonic"}}
```

### `pneumatic_cylinder`

Pneumatic cylinder with compressed air: force, air consumption, time.

In short: force, air and time of a cylinder; p is a gauge pressure

Keys: D, F, air_price, cycles_per_minute, d, double_acting (yes|no), load_ratio, p, stroke, tube_diameter, tube_length, valve_flow

```json
{"operation": "pneumatic_cylinder", "params": {"D": 0.05, "d": 0.02, "stroke": 0.2, "p": 600000.0, "cycles_per_minute": 15, "valve_flow": [600, "L/min"]}}
```

### `valve_flow`

Flow coefficient Kv Cv of a valve, valve size.

In short: liquid from two of Kv, Q, dp; gas from Kv or Q with p1 and p2 absolute

Keys: Cv, F_L, Kv, Q, density, dp, fluid (liquid|gas), gas_density, p1, p2, temperature, vapour_pressure

```json
{"operation": "valve_flow", "params": {"Kv": 10, "dp": 100000.0}}
```

### `water_hammer`

Water hammer in a pipe when a valve closes.

In short: pressure wave of a closing valve

Keys: D, E, L, bulk_modulus, closing_time, density, pipe_limit, static_pressure, t_wall, v

```json
{"operation": "water_hammer", "params": {"v": 1.5, "L": 500, "D": 0.1, "t_wall": 0.004, "E": 200000000000.0, "closing_time": 0.3, "static_pressure": 500000.0}}
```

### `pipe_network`

Network of pipes with loops, flows and pressures, Hardy Cross.

In short: sources {node: head}, nodes {node: demand}, pipes [[from, to, length, diameter], ...]: heads and flows, closed loops too

Keys: nodes, pipes, roughness, sources, viscosity

```json
{"operation": "pipe_network", "params": {"sources": {"tank": 30}, "nodes": {"A": 0.002, "B": 0.003}, "pipes": [["tank", "A", 100, 0.08], ["A", "B", 80, 0.06], ["tank", "B", 120, 0.06]]}}
```

## `eng_thermo`

### `ideal_gas`

Ideal gas: pressure, volume, temperature, compression, expansion work.

Keys: M_molar, R, T, T1, T2, V, V1, V2, gamma, m, mode (state|process), n_mol, n_poly, p, p1, p2, process (isothermal|isobaric|isochoric|isentropic|polytropic)

```json
{"operation": "ideal_gas", "params": {"mode": "state", "n_mol": 1, "T": 273.15, "p": 101325}}
```

### `thermo_cycle`

Thermodynamic cycle and efficiency: Otto, Diesel, Brayton, Carnot, Rankine.

Keys: R, T1, T3, T_cold, T_hot, cycle (carnot|otto|diesel|brayton), eta_c, eta_t, gamma, p1, q_in, r, rc, rp

```json
{"operation": "thermo_cycle", "params": {"cycle": "brayton", "rp": 10.0}}
```

### `calorimetry`

Heat to warm, melt or mix substances, energy to heat water, specific heat.

Keys: L, T1, T2, bodies, c, dT, m, mode (sensible|latent|mixture)

```json
{"operation": "calorimetry", "params": {"mode": "sensible", "m": 2, "c": [4.186, "kJ/(kg*K)"], "T1": [20, "C"], "T2": [80, "C"]}}
```

### `water_steam`

Properties of water and steam, boiler, enthalpy, saturation.

Keys: P_net, T, T_high, T_reheat, eta_pump, eta_turbine, h, m_dot, mode (state|saturation|rankine), p, p_high, p_low, p_reheat, rho, s, v, x

```json
{"operation": "water_steam", "params": {"mode": "state", "p": [25.0, "MPa"], "v": 0.001792}}
```

### `psychrometrics`

Moist air: relative humidity, dew point, condensation, dehumidification.

Keys: RH, RH1, RH2, T, T1, T2, T_dp, T_dp1, T_dp2, T_wb, T_wb1, T_wb2, V1, V2, W, W1, W2, altitude, eta, h, h1, h2, m, m1, m2, mode (state|mixing|heating_cooling|evaporative_cooling), p

```json
{"operation": "psychrometrics", "params": {"mode": "mixing", "T1": [32, "C"], "RH1": 0.6, "V1": [1, "m3/s"], "T2": [24, "C"], "RH2": 0.5, "V2": [3, "m3/s"]}}
```

### `kinetic_theory`

Speed of the molecules, mean free path, diffusion of a gas.

Keys: A, D, L, M1, M2, M_molar, T, d, dn_dx, dof, gas (monatomic|diatomic|polyatomic), m, mode (speeds|pressure|distribution|mean_free_path|wall_flux|graham|equipartition|diffusion), mu, n_mol, p, rate_ratio, rho, sigma, v, v1, v2, v_rms

```json
{"operation": "kinetic_theory", "params": {"mode": "mean_free_path", "T": [25, "C"], "p": [1, "bar"], "mu": 1.85e-05, "M_molar": 0.02897}}
```

### `statistical_mechanics`

Partition function, Boltzmann, Fermi and Bose distributions, entropy.

Keys: C, E, I, M_molar, N, Q, T, T1, T2, T_reservoir, V, g, g_s, gamma, ln_omega, m, mode (entropy|entropy_heat|maxwell_juttner|partition_functions|density_of_states|occupation), mu, n, n_mol, nu, omega, p, particle, probabilities, sigma, statistics (fermi_dirac|bose_einstein|maxwell_boltzmann)

```json
{"operation": "statistical_mechanics", "params": {"mode": "entropy", "probabilities": [0.5, 0.25, 0.25]}}
```

### `gas_accumulator`

Hydraulic gas accumulator, precharge and volume.

In short: volume between two gauge pressures p1 and p2

Keys: V0, n, p0, p1, p2, process (isothermal|adiabatic), volume_needed

```json
{"operation": "gas_accumulator", "params": {"p1": 10000000.0, "p2": 20000000.0, "volume_needed": 0.002}}
```

### `relief_valve`

Safety relief valve size, tank or boiler pressure relief, orifice area, capacity.

In short: kind gas, steam or liquid, mass_flow or heat with latent, p_set, T, M, gamma, rho, bore: area and orifice of a safety valve

Keys: M, T, Z, area, bore, discharge, flow, gamma, heat, kind (gas|steam|liquid), latent, mass_flow, overpressure, p_back, p_set, rho

```json
{"operation": "relief_valve", "params": {"kind": "gas", "mass_flow": [500, "kg/h"], "p_set": [10, "bar"], "T": [60, "C"], "M": [28.97, "g/mol"]}}
```

## `eng_heat`

### `heat_transfer`

Heat through a wall, insulation, convection, radiation, thermal transmittance.

Keys: A, L, Q, T1, T2, Tc_in, Tc_out, Th_in, Th_out, U, emissivity, flow (counter|parallel), h, h_in, h_out, k, layers ([[thickness m, W/(m K)]]), mode (wall|cylinder|convection|radiation|lmtd), r1, r2

```json
{"operation": "heat_transfer", "params": {"mode": "cylinder", "r1": [10, "mm"], "r2": [30, "mm"], "k": 0.05, "L": 2, "T1": [150, "C"], "T2": [25, "C"]}}
```

### `heatsink_thermal`

Heatsink of a transistor or chip, junction temperature, thermal resistance.

Keys: P, R_cs, R_jc, R_sa, T_a, T_j_max

```json
{"operation": "heatsink_thermal", "params": {"P": 25, "T_a": [40, "C"], "R_jc": 0.8, "R_cs": 0.2, "T_j_max": [125, "C"]}}
```

### `convection_correlation`

Convection coefficient of air or water, Nusselt number, forced and natural.

Keys: A, D, L, P, Pr, Ra, Re, T_inf, T_s, bc (uniform_T|uniform_q), beta, correlation (gnielinski|dittus_boelter|sieder_tate), dT, facing (up|down), g, geometry (flat_plate|cylinder_crossflow|sphere_forced|pipe|vertical_plate|horizontal_plate|horizontal_cylinder|sphere_natural|horizontal_enclosure), heating, k, mu, mu_w, nu, rho, v

```json
{"operation": "convection_correlation", "params": {"geometry": "pipe", "Re": 50000.0, "D": 0.02, "k": 0.6, "Pr": 5.0, "correlation": "dittus_boelter", "heating": false}}
```

### `heat_exchanger_ntu`

Heat exchanger: outlet temperatures, surface, effectiveness, UA.

Keys: A, C_c, C_h, Cr, NTU, Q, Tc_in, Tc_out, Th_in, Th_out, U, UA, cp_c, cp_h, epsilon, flow (parallel|counter|crossflow_unmixed|crossflow_mixed|crossflow_one_mixed), m_c, m_h, mixed, mode (effectiveness|ntu|rating|sizing), phase_change (hot|cold)

```json
{"operation": "heat_exchanger_ntu", "params": {"mode": "effectiveness", "flow": "crossflow_one_mixed", "mixed": "cmin", "NTU": 0.5, "Cr": 0.25}}
```

### `fin_heat_transfer`

Cooling fin: heat, efficiency of the fin.

Keys: A_base, A_c, D, L, P, T_L, T_b, T_inf, h, k, n_fins, shape (pin|rectangular|custom), t, tip (convective|adiabatic|fixed_T|infinite), w, x

```json
{"operation": "fin_heat_transfer", "params": {"tip": "adiabatic", "shape": "pin", "D": 0.005, "L": 0.05, "h": 25.0, "k": 200.0, "T_b": [100, "C"], "T_inf": [25, "C"], "x": 0.025}}
```

### `lumped_transient`

Time to heat or cool a body, lumped capacity, Biot.

Keys: A, D, T, T_0, T_inf, V, cp, h, k, rho, shape (sphere|custom), t

```json
{"operation": "lumped_transient", "params": {"T_0": [200, "C"], "T_inf": [20, "C"], "t": [2, "min"], "shape": "sphere", "D": 0.01, "rho": 8933.0, "cp": 385.0, "k": 401.0, "h": 50.0}}
```

### `radiation_exchange`

Heat radiated between surfaces, emissivity, view factor.

Keys: A, A1, A2, F, F12, L, Q, T, T1, T2, alpha_deg, config (general|parallel_plates|enclosed), eps, eps1, eps2, eps_shield, geometry (parallel_plates|inclined_plates|perpendicular_plates|three_sided), mode (view_factor_2d|two_surface|enclosure), n_shields, w, w_i, w_j, w_k

```json
{"operation": "radiation_exchange", "params": {"mode": "enclosure", "A": [2.0, 5.0], "F": [[0.3, 0.7], [0.28, 0.72]], "eps": [0.6, 0.3], "T": [800.0, 400.0]}}
```

### `transient_slab`

Heating or cooling with time inside a wall, plate, cylinder or sphere.

In short: temperatures through a wall in time (C)

Keys: T_initial, cp, k, left_h, left_temperature, nodes, rho, right_h, right_insulated (yes|no), right_temperature, source, thickness, time

```json
{"operation": "transient_slab", "params": {"thickness": 0.1, "k": 1.5, "rho": 2200, "cp": 900, "T_initial": 20, "left_temperature": 100, "right_temperature": 20, "right_h": 10, "time": 3600}}
```

### `helical_coil`

Helical coil tube, spiral heat exchanger: heat transfer and pressure drop.

In short: tube bent into a helix

Keys: D, T_in, T_out, T_wall, cp, d, flow, k, length, m_dot, mu, pitch, rho, turns, velocity

```json
{"operation": "helical_coil", "params": {"d": [4, "mm"], "D": [60, "mm"], "pitch": [8, "mm"], "turns": 6, "rho": 992, "mu": 0.000655, "cp": 4180, "k": 0.63, "flow": [0.5, "L/min"], "T_in": [60, "C"], "T_wall": [20, "C"]}}
```

### `heatsink_design`

Heat sink design: number and spacing of fins, natural or forced air, thermal resistance.

In short: power, width, length, fin_height, fins, T_air, T_limit, R_junction; speed or flow with a fan: finned heat sink

Keys: R_junction, T_air, T_limit, emissivity, fin_height, fin_thickness, fins, flow, k, length, power, speed, width

```json
{"operation": "heatsink_design", "params": {"power": 20, "width": [100, "mm"], "length": [100, "mm"], "fin_height": [30, "mm"], "T_air": [40, "C"], "R_junction": 0.5}}
```
