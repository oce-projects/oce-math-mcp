# Level 13: modern physics and chemistry

[All the levels](README.md). Generated page.

## `eng_modern_physics`

### `physical_constant`

Physical constant: speed of light, Planck, Avogadro, gravity.

Keys: name, search

```json
{"operation": "physical_constant", "params": {"name": "Newtonian constant of gravitation"}}
```

### `modern_physics`

Photon, photoelectric effect, Compton, de Broglie, hydrogen atom, blackbody.

Keys: B, T, Z, angle_deg, area, beta, charge, dE, dp, dt, dx, emissivity, energy, frequency, j, kinetic_energy, l, m, mode (photon|photoelectric|compton|de_broglie|hydrogen_like|blackbody|uncertainty|angular_momentum|cherenkov), n, n1, n2, nuclide, p, particle, photon_energy, s, stopping_voltage, v, voltage, wavelength, wavelength1, wavelength2, work_function

```json
{"operation": "modern_physics", "params": {"mode": "blackbody", "T": [0.614, "K"], "wavelength": 4.91e-07}}
```

### `special_relativity`

Relativity: time dilation, length contraction, relativistic energy.

Keys: angle_deg, angle_frame (receiver|source), beta, energy, f, f_observed, gamma, kinetic_energy, m, mode (kinematics|velocity_addition|doppler|lorentz|mass_energy), p, particle, proper_length, proper_time, t, total_energy, u, u_beta, v, v_beta, wavelength, wavelength_observed, x, z

```json
{"operation": "special_relativity", "params": {"mode": "doppler", "wavelength": 5e-07, "wavelength_observed": 5e-07}}
```

### `nuclide_data`

Isotope: mass, half-life, binding energy.

Keys: N, Z, nuclide, r0, semf

```json
{"operation": "nuclide_data", "params": {"nuclide": "Pb-208"}}
```

### `radioactive_decay`

Radioactive decay, activity, dating, half-life.

Keys: A, A0, A1_0, M, N, N0, N1_0, N2_0, T_half, T_half1, T_half2, branching, daughter, fraction, lambda, m, m0, mode (law|activity|chain), nuclide, parent, t, tau

```json
{"operation": "radioactive_decay", "params": {"mode": "chain", "parent": "Mo-99", "daughter": "Tc-99m", "N1_0": 1000000000000000.0, "branching": 0.876, "t": [24, "h"]}}
```

### `nuclear_reaction`

Energy of a nuclear reaction, Q value.

Keys: projectile, reaction

```json
{"operation": "nuclear_reaction", "params": {"reaction": "N-14 + alpha -> O-17 + p", "projectile": "alpha"}}
```

### `nuclear_scattering`

Rutherford scattering, cross section.

Keys: E, E0, Gamma_ab, Gamma_c, J, Z, Z1, Z2, alpha, fluence, k, m, mode (breit_wigner|rutherford|mott), mu, s, s_a, s_b, theta_deg, v

```json
{"operation": "nuclear_scattering", "params": {"mode": "rutherford", "Z1": 2, "Z2": 79, "E": 8.01e-13, "theta_deg": 60}}
```

## `eng_chemistry`

### `molar_mass`

Molar mass of a chemical formula, molecular weight.

Keys: formula, m, n

```json
{"operation": "molar_mass", "params": {"formula": "NaCl", "m": [117, "g"]}}
```

### `reaction_stoich`

Balance a chemical reaction, stoichiometry, limiting reagent, yield.

Keys: amounts ({species: amount}), reaction

```json
{"operation": "reaction_stoich", "params": {"reaction": "C3H8 + O2 -> CO2 + H2O", "amounts": {"C3H8": [44.1, "g"], "O2": 4}}}
```

### `acid_base`

PH of acids, bases and buffers.

Keys: Ka, Kb, Kw, c, c_acid, c_base, kind (acid|base), mode (strong|weak|buffer), pKa, pKb

```json
{"operation": "acid_base", "params": {"kind": "acid", "mode": "weak", "c": 0.05, "Ka": ["1.8e-5", "dimensionless"]}}
```

### `solution_prep`

Prepare a solution, dilution, molarity, concentration.

Keys: M, V, V1, V2, c, c1, c2, formula, m, mode (dilution|molarity), n

```json
{"operation": "solution_prep", "params": {"mode": "molarity", "formula": "CH3COOH", "m": [25.2, "g"], "V": [0.5, "L"]}}
```

### `reaction_kinetics`

Rate of a chemical reaction, Arrhenius, half-life of a reagent.

Keys: A, Ea, T, T1, T2, c, c0, k, k1, k2, mode (arrhenius|integrated), order, t

```json
{"operation": "reaction_kinetics", "params": {"mode": "integrated", "order": 1, "k": 0.5, "c0": 2.0, "c": 0.002}}
```

### `electrochemistry`

Battery cell potential, Nernst, electrolysis, Faraday, mass deposited.

Keys: E, E0, I, K, M, Q, T, charge, dG, formula, ions, mode (nernst|electrolysis|gibbs|ionic_strength), n, t

```json
{"operation": "electrochemistry", "params": {"mode": "electrolysis", "I": 10.23, "t": [1, "h"], "n": 1, "M": [107.9, "g/mol"]}}
```

### `electronegativity`

Electronegativity, polarity of a bond.

Keys: E_AA, E_AB, E_BB, E_EA, E_I, chi_A, chi_B, delta_chi, mean (arithmetic|geometric), mode (pauling|bond_energy|mulliken)

```json
{"operation": "electronegativity", "params": {"mode": "mulliken", "E_I": 13.0, "E_EA": 3.6}}
```

### `titration`

Titration curve, equivalence point.

In short: pH curve and equivalence; V_analyte with its unit [25, "mL"], pKa a value or a list (pKb for a base)

Keys: Kw, V_analyte, c_analyte, c_titrant, kind (acid|base), pKa, volumes

```json
{"operation": "titration", "params": {"c_analyte": 0.1, "V_analyte": [25, "mL"], "c_titrant": 0.1, "pKa": 4.76}}
```

### `distillation_stages`

Distillation column, number of stages, McCabe-Thiele.

In short: ideal stages of a column (McCabe-Thiele)

Keys: alpha, efficiency, feed, q, reflux, reflux_ratio_to_min, x_bottom, x_distillate, x_feed

```json
{"operation": "distillation_stages", "params": {"alpha": 2.5, "x_feed": 0.5, "x_distillate": 0.95, "x_bottom": 0.05, "feed": 100, "efficiency": 0.6}}
```

### `chemical_reactor`

Chemical reactor volume, conversion, CSTR and plug flow.

In short: time or volume for a conversion

Keys: Q, V, c0, conversion, k, order, tanks, time, type (batch|plug_flow|stirred|stirred_series)

```json
{"operation": "chemical_reactor", "params": {"type": "stirred_series", "tanks": 3, "k": 0.002, "c0": 1000, "Q": 0.001, "conversion": 0.9}}
```

### `chemical_equilibrium`

Chemical equilibrium composition, equilibrium constant.

In short: coefficients {species: number, negative for reagents}, start, K

Keys: K, coefficients, start

```json
{"operation": "chemical_equilibrium", "params": {"coefficients": {"N2O4": -1, "NO2": 2}, "start": {"N2O4": 0.1}, "K": 0.0046}}
```
