# Level 29: reactor physics and radiation protection: criticality, kinetics, decay heat, shielding, dose, counting

[All the levels](README.md). Generated page.

## `nuclear_radiation`

### `reactor_criticality`

Nuclear reactor criticality.

In short: eta, thermal_utilisation, resonance_escape, fast_fission or k_infinity, diffusion_length, fermi_age, geometry sphere, cylinder, slab or cube, size, height, beta

Keys: beta, diffusion_length, eta, fast_fission, fermi_age, geometry (sphere|cylinder|slab|cube), height, k_infinity, resonance_escape, size, thermal_utilisation

```json
{"operation": "reactor_criticality", "params": {"k_infinity": 1.1, "diffusion_length": 0.05, "geometry": "cylinder", "size": 0.4657, "height": 0.8604}}
```

### `reactor_kinetics`

Nuclear reactor kinetics, period.

In short: groups [[beta_i, lambda_i], ...], generation_time, reactivity or reactivity_dollars, times

Keys: generation_time, groups, reactivity, reactivity_dollars, times

```json
{"operation": "reactor_kinetics", "params": {"groups": [[0.000215, 0.0124], [0.001424, 0.0305], [0.001274, 0.111], [0.002568, 0.301], [0.000748, 1.14], [0.000273, 3.01]], "generation_time": 0.0001, "reactivity": -0.01}}
```

### `decay_heat`

Decay heat after shutdown.

In short: power, operating_time, cooling_time

Keys: cooling_time, operating_time, power

```json
{"operation": "decay_heat", "params": {"power": [3000, "MW"], "operating_time": 31560000.0, "cooling_time": [86400, "s"]}}
```

### `photon_shielding`

Shielding of gamma rays, lead thickness.

In short: layers [[mu 1/m, thickness m], ...], buildup none, linear or taylor with taylor [A, a1, a2], transmission (target), intensity

Keys: buildup (none|linear|taylor), intensity, layers, taylor, transmission

```json
{"operation": "photon_shielding", "params": {"layers": [[60.0, 0.0]], "buildup": "taylor", "taylor": [10.0, -0.1, 0.05], "transmission": 0.001}}
```

### `gamma_dose`

Gamma dose rate from a source.

In short: source point, line (length, offset) or disk (radius), activity, yield, distance, energy with mu_en_rho or gamma_constant, shield_transmission, exposure_time, half_life

Keys: activity, distance, energy, exposure_time, gamma_constant, half_life, length, mu_en_rho, offset, radius, shield_transmission, source (point|line|disk), yield

```json
{"operation": "gamma_dose", "params": {"activity": 37000000000.0, "distance": 2, "gamma_constant": 1e-17, "exposure_time": 3600, "half_life": 7200}}
```

### `dose_weighting`

Effective dose, organ weighting.

In short: absorbed [[radiation, Gy], ["neutron", Gy, MeV]], organ_doses {tissue: Sv}, intake with dose_coefficient

Keys: absorbed, dose_coefficient, intake, organ_doses

```json
{"operation": "dose_weighting", "params": {"organ_doses": {"lung": 0.01, "thyroid": 0.02}, "intake": 10000.0, "dose_coefficient": 2e-08}}
```

### `neutron_moderation`

Slowing down of neutrons, moderator.

In short: mass_number, initial_energy, final_energy, density, molar_mass, sigma_s, sigma_a, sigma_f (barn), flux

Keys: density, final_energy, fission_energy, flux, initial_energy, mass_number, molar_mass, sigma_a, sigma_f, sigma_s, volume

```json
{"operation": "neutron_moderation", "params": {"mass_number": 235, "density": 1000, "molar_mass": 0.235, "sigma_f": 585, "flux": 1e+17, "volume": 2}}
```

### `counting_statistics`

Counting statistics of a radiation detector.

In short: gross_counts, gross_time, background_counts, background_time, efficiency, measured_rate, dead_time, model. Decay, activity and nuclide data stay in nuclear_physics

Keys: background_counts, background_time, dead_time, efficiency, gross_counts, gross_time, measured_rate, model (non_paralysable|paralysable), yield

```json
{"operation": "counting_statistics", "params": {"gross_counts": 1000, "gross_time": 100, "background_counts": 400, "background_time": 200, "efficiency": 0.2, "yield": 0.85}}
```
