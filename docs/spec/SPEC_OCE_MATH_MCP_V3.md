# `oce-math-mcp` V3 specification: final tool catalogue

Spec version: **5.42.0** of 2026-12-31 (3.1.0: 3D drawing operations in `geom3d_calc` and the
`show_steps` field, decisions D22 and D23; 3.2.0: `date_calc` with recurring events, time zones, real
hours between two instants, age in months and weeks, decision D24; 3.3.0: tool status in server
0.1.0, `lean_check` with code filter and axiom check, decision D36; 3.4.0:
`python_sandbox` with `from ... import *`, `global`, `sympy.S` and `nsimplify`, decision D38; JSON
schemas unchanged; 3.5.0: `eng_calc` area A with the `params` keys, decision D39; 3.6.0: `eng_calc` area B;
3.7.0: `eng_calc` areas C and D, JSON schemas unchanged;
3.8.0: field `events` of `math_numeric.ode_ivp`, decision D41;
3.9.0: `math_verify.check_units` and field `units`, decision D42;
3.10.0: `python_sandbox` allows `vars` as a name and part of the `time` and `datetime` modules, decision
D40; JSON schemas unchanged;
3.11.0: `eng_calc` areas E and F, 8 new operations, decision D43;
3.12.0: the 4 `eng_calc` operations with data tables, decision D44; JSON schemas unchanged;
3.13.0: 10 new modes in `kinematics_dynamics`, `optics_acoustics`, `circuit_ac_dc`, decision D45; JSON schemas unchanged;
3.14.0: 5 new `eng_calc` operations, strength of materials without tables, decision D46;
3.15.0: CODATA physical constants, function `const()` in `math_eval` and `eng_calc.physical_constant`,
decision D47;
3.16.0: 6 chemistry operations in `eng_calc`, decision D48;
3.17.0: 5 operations for nuclear and modern physics and relativity in `eng_calc`, decision D49;
3.18.0: IAPWS-IF97 water and steam in `eng_calc.water_steam`, decision D50;
3.19.0: psychrometrics in `eng_calc.psychrometrics`, decision D51;
3.20.0: Nusselt correlations in `eng_calc.convection_correlation`, decision D52;
3.21.0: e-NTU heat exchangers, fins and lumped-parameter transients, decision D53;
3.22.0: radiation between surfaces in `eng_calc.radiation_exchange`, decision D54;
3.23.0: electrostatics and capacitance in `eng_calc.electrostatics`, decision D55;
3.24.0: magnetism, inductance and electromagnetic induction, decision D56;
3.25.0: linkages and epicyclic gear trains, decision D57;
3.26.0: catenary cables and journal bearings, decision D58;
3.27.0: 2D and 3D trusses, decision D59;
3.28.0: torsion of non-circular sections, decision D60;
4.0.0: everything in English, decision D61 (breaking: `formatted_it` -> `formatted`, step `text_it` -> `text`, English separators and ISO dates in texts, `vat`/`vat_add`/`vat_remove`/`withholding` in `math_eval`, no `weekday_it` in `date_calc`, English text values in `eng_calc`, no Italian particle aliases); 4.1.0: geometric and wave optics, decision D64; 4.2.0: practical electronics, decision D65; 4.3.0: friction in simple machines, decision D66; 4.4.0: electric machines, decision D67; 4.5.0: thin plates, decision D68; 4.6.0: continuous beams, decision D69; 4.7.0: local losses, decision D70; 4.8.0: stress concentration at holes, decision D71; 4.9.0: rotor balancing, decision D72; 4.10.0: rolling without slipping, decision D73; 4.10.1: finite results in eng_calc, decision D74; 4.11.0: kinetic theory of gases, decision D87; 4.12.0: Newtonian gravitation, decision D88; 4.12.1: `gravitation.rotating_body` towards the equator in both hemispheres, decision D89; 4.13.0: corrections of the audit of the repository, decisions D90-D97; 4.14.0: statistical mechanics and thermodynamic relations, decision D98; 4.15.0: quantum angular momentum and wavefunctions, decision D99; 4.16.0: general wave functions and modulation, decision D100; 4.17.0: `check_solution` puts the solution in before the derivatives, decision D101; 4.18.0: Lagrangian mechanics, central forces and reference frames, decision D102; 4.19.0: `lean_check` through a persistent Lean REPL with Mathlib loaded once, decision D103; 4.20.0: `sech`, `csch`, `acoth`, `asech`, `acsch`, `asec`, `acsc`, `legendre`, `hermite`, `laguerre` and exact sums in the numerical evaluation, decision D104; 4.21.0: nuclear scattering (Breit-Wigner, Rutherford, Mott) and the first Born approximation, decision D105; 4.22.0: Poynting vector, plane waves, radiation pressure and astronomical photometry, decision D106; 4.23.0: magnetic dipoles and magnetic circuits, decision D107; 4.24.0: `c_0` as a name of the speed of light and the postulates of special relativity checked on the existing operations, decision D108; 4.25.0: gravitomagnetism of a rotating body, decision D109; 4.26.0: Pauling and Mulliken electronegativity, decision D110; 4.27.0: function plots as SVG, `math_numeric.plot`, decision D111; 4.28.0: density of states, Fermi energy and Fermi-Dirac, Bose-Einstein and Maxwell-Boltzmann occupation, decision D112; 4.29.0: gravitational waves of a circular binary, `gravitation` mode `gw_inspiral`, decision D113; 4.30.0: Larmor precession, electric dipole, inductors and conductances in series and parallel, decision D114; 4.31.0: nuclear radius and semi-empirical mass formula in `nuclide_data`, decision D115; 4.32.0: Joule-Thomson coefficient, Mach angle, Cherenkov radiation, Fick's first law and ionic strength, decision D116; 4.33.0: `thermo_relations` with N (Maxwell relations with N, quantities and relations with a division by zero), decision D117; 4.34.0: `wavefunction` with one mass per space variable (`masses`), decision D118; 4.35.0: relativistic Doppler effect at an angle (`angle_deg`, `angle_frame`), decision D119
4.35.1: wording for any language model that calls the tools, no target model, decision D120
4.35.2: all input keys of `convection_correlation`, `heat_exchanger_ntu` and `psychrometrics` written in the spec, checked by `tests/test_spec_keys.py`
4.36.0: `quad` with 3 or more variables and at most 15 digits integrates with scipy nquad, decision D121
5.0.0: drawers, decision D122: tools/list shows 28 tools of at most 12 operations each; `eng_calc`, `math_solve`, `number_theory` and `geom3d_calc` are split by subject, the 10 tools stay callable and `OCE_MATH_TOOLSET=classic` lists them as before
5.1.0: levels, decision D123: `OCE_MATH_LEVELS` lists only the drawers of the chosen numbered levels (`1,9`, `1-7`, `1,3-5,9`; `0` or unset lists all); a drawer outside them can still be called
5.2.0: robotics, decision D124: 6 operations of `geom3d_calc` in the drawer `robotics`, level 16;
5.3.0: CNC, decision D125: 6 operations of `geom3d_calc` in the drawer `cnc`, level 17;
5.4.0: frames, decision D126: `eng_calc.frame`, 2D and 3D rigid-jointed frames, drawer `eng_structures`;
5.5.0: control systems, signals and PLC timing, decision D127: 9 operations of `eng_calc` in the drawer `control_signals`, level 18;
5.6.0: statistics, decision D128: 8 operations of `eng_calc` in the drawer `statistics`, level 19;
5.7.0: optimization, decision D129: 8 operations of `eng_calc` in the drawer `optimization`, level 20;
5.8.0: finance, decision D130: 8 operations of `eng_calc` in the drawer `finance`, level 21;
5.9.0: vehicles and energy, decision D131: 8 operations of `eng_calc` in the drawer `vehicle_energy`, level 22;
5.10.0: information and codes, decision D132: 8 operations of `eng_calc` in the drawer `information_codes`, level 23;
5.11.0: cryptography for study, decision D133: 8 operations of `eng_calc` in the drawer `cryptography_study`, level 24;
5.12.0: 3D-printer motion, decision D134: 8 operations of `eng_calc` in the drawer `printer_motion`, level 25;
5.13.0: electrical installations, decision D135: 8 operations of `eng_calc` in the drawer `electrical_installations`, level 26;
5.14.0: acoustics and building physics, decision D136: 8 operations of `eng_calc` in the drawer `acoustics_building`, level 27;
5.15.0: materials, decision D137: 8 operations of `eng_calc` in the drawer `materials`, level 28;
5.16.0: reactor physics and radiation protection, decision D138: 8 operations of `eng_calc` in the drawer `nuclear_radiation`, level 29;
5.17.0: first calls that are almost right, decision D139: products without the sign when they have one reading, hints for wrong names, kVA and MVA for apparent power, `radians` and `degrees`, `weekday_holidays_excluded` in `date_calc.diff`;
5.18.0: inputs as models write them, decision D140: the drawers of `eng_calc` give the values allowed for a text (`mode`, `shape`...), the geometry drawers give their keys, quantities as `"1.6 MPa"` and `cm^4`, every order and notation of an ODE, `values` of an ODE at `bounds`, `dft_modulus`, `coefficient_names`;
5.19.0: readings that were wrong in silence, decision D141: a speed called `n`, `n1` or `n2` needs its unit, `at` gives the value of a derivative at a point, a warning when `diff` leaves a variable out, `interface_names`;
5.20.0: bare numbers with two readings, decision D142: temperatures, rates and percentages, values that cannot exist; arguments sent as text;
5.21.0: memory and speed of language models at inference, decision D143: 8 operations of `eng_calc` in the drawer `llm_inference`, level 30; units of data (`GB`, `GiB`), data rate and computing speed;
5.22.0: computer hardware, decision D144: 12 operations of `eng_calc` in the drawer `computer_hardware`, level 31; units of transfer rate;
5.23.0: number formats and quantization, decision D145: 10 operations of `eng_calc` in the drawer `quantization`, level 32;
5.24.0: several cards together, decision D146: 8 operations of `eng_calc` in the drawer `multi_gpu`, level 33;
5.25.0: architecture of language models, decision D147: 10 operations of `eng_calc` in the drawer `model_architecture`, level 34;
5.26.0: tokenizers and context, decision D148: 10 operations of `eng_calc` in the drawer `tokenizers`, level 35;
5.27.0: sampling and quality of the answers, decision D149: 10 operations of `eng_calc` in the drawer `sampling_quality`, level 36;
5.28.0: training of neural networks, decision D150: 12 operations of `eng_calc` in the drawer `model_training`, level 37;
5.29.0: embeddings and search, decision D151: 10 operations of `eng_calc` in the drawer `retrieval`, level 38;
5.30.0: basic and generative neural networks, decision D152: 12 operations of `eng_calc` in the drawer `neural_networks`, level 39;
5.31.0: measurement uncertainty and tolerances, decision D153: 10 operations of `eng_calc` in the drawer `uncertainty_tolerances`, level 40;
5.32.0: guided projects, chains of calculations and the calculations missing from 100 projects of ten trades, decisions D154-D165: 135 operations of `eng_calc`, levels 41-50;
5.33.0: oil hydraulics, decision D167: 10 operations of `eng_calc`, level 51;
5.34.0: parts of hydraulic machines and ISO 286, decision D168: 15 operations of `eng_calc`, level 52;
5.35.0: O-rings, flanges and rings, decision D169: 12 operations of `eng_calc`, level 53;
5.36.0: limit situations of hydraulics, decision D169: 12 operations of `eng_calc`, level 54;
5.37.0: hydrogen, decision D171: 11 operations of `eng_calc`, level 55; `cylinder_pressure` takes `gas_constant`;
5.38.0: `microturbine`, decision D172; 20 operations of `eng_calc` for the energy of a house and the parts of an engine,
decisions D173 and D174; automatic mode, decision D175;
5.39.0: `pv_simulation`, decision D176;
5.40.0: strings with tolerance, batteries, shelter, rain water, machine axes, decisions D177 and D178;
5.41.0: design of 3D-printed parts, `design_rules` in the guided projects, decision D179;
5.42.0: machines with exchangeable heads, checks of a whole engine, coils, frame vibration, decision D180). Server: `oce-math-mcp` (package `oce_math_mcp`).

**This spec replaces V2** (`SPEC_OCE_MATH_MCP_E_PIANO_V2.md`) for the tool catalogue and for the
JSON schemas. The decisions behind it are D13-D21 in `docs/DECISIONS.md`.

Identical copies, to be updated at the same time:

- repo: `docs/spec/SPEC_OCE_MATH_MCP_V3.md`, `docs/spec/oce_math_mcp_tools.json` and `docs/spec/oce_math_mcp_drawers.json`
- dataset: `SPEC_OCE_MATH_MCP_V3.md`, `oce_math_mcp_tools.json` and `oce_math_mcp_drawers.json` in the dataset folder (`OCE_MATH_DATASET_DIR`)
- knowledge base: the spec document of the project knowledge base (`OCE_MATH_RAG_DOC`)

The file `oce_math_mcp_tools.json` is the **machine contract** of the 10 computation tools. The
file `oce_math_mcp_drawers.json` holds the schemas of the drawers (section 1.1): `--sync-spec`
generates it from the contract and the drawer table of `drawers.py`. The command
`oce-math-mcp --dump-schemas` prints the tools that the server lists. Tests check that the files in
the repo, the JSON block at the end of this spec, the drawer table and the schemas exposed by the
server are equal.

---

## 1. Catalogue

| No. | Tool | What it is for | Status |
|---:|---|---|---|
| 1 | `math_eval` | exact arithmetic, functions, statistics, Italian finance, units | done in 0.1.0 |
| 2 | `math_solve` | symbolic SymPy with self-check: Calculus 1 and 2, ODE, transforms, linear algebra, summations, recurrences, polynomials | done in 0.1.0 |
| 3 | `number_theory` | primes, factorisation, modular arithmetic, CRT, Diophantine equations, continued fractions | done in 0.1.0 |
| 4 | `math_numeric` | arbitrary precision (mpmath), integrals, roots, optimisation, LP/ILP, numerical ODE, fit | done in 0.1.0 |
| 5 | `math_verify` | check of an answer before giving it | done in 0.1.0 |
| 6 | `python_sandbox` | short programs for problems without a dedicated tool (counting, brute force, sequences) | done in 0.1.0 |
| 7 | `lean_check` | formal proofs in Lean 4 + Mathlib | done in 0.1.0 |
| 8 | `date_calc` | Italian calendar `Europe/Rome`, age, holidays, daylight saving time, deadlines | done in 0.1.0 |
| 9 | `geom3d_calc` | 3D geometry, CAD, CNC, robotics, calculations for 3D drawing | done in 0.1.0 |
| 10 | `eng_calc` | engineering formulas (840 operations) | done: the first 25 in 0.2.0 and with D44, the others one subject at a time |

Every operation of the contract is implemented. The error `NOT_IMPLEMENTED` stays reserved for an
operation that is in the contract before its code.
The `eng_calc` examples for `mix_v4` are generated only for the ready operations (D12: the answers
come from the real server).

Rule for the model: **the dedicated tool first; `python_sandbox` only if no tool has the requested
operation; `math_verify` before giving an important final answer.**

### 1.1 Drawers (D122)

A model sees **drawers**, not the 10 tools. The 4 largest tools are split by subject:

| Tool | Operations | Drawers |
|---|---:|---:|
| `eng_calc` | 840 | 82 |
| `math_solve` | 39 | 5 |
| `number_theory` | 26 | 3 |
| `geom3d_calc` | 36 | 5 |

The other 6 tools are listed as they are. A drawer has some operations of its
parent tool and only the fields that these operations use; its parent computes, so the results
are the same. The rule comes from an earlier assistant of the maintainer: 167 flat tools made the
local model invent tool names, 14 drawers took the right choice from 52% to 100%. No tool has more
than 12 operations; the split tools give drawers of 5 to 12.

- `OCE_MATH_TOOLSET=auto` (D175) lists `find_calculation` (`query`, or `subject`; `count`), `calculate` (`operation`, `params`) and
  `math_eval`. `calculate` runs every operation of every tool; for the tools without `params` the fields go inside `params`.
  The query is in English. Their names can be called in every mode.
- `OCE_MATH_TOOLSET=drawers` (default) lists the 101 drawers: 28 in D122, the others added one subject at a
  time (D124, D125, D127-D138, D143-D153) or split when full (D182);
  `classic` lists the 10 tools.
- Every name of both sets can always be called; the response carries the name that was called.
- An operation asked of the wrong drawer is refused with the name of the drawer that has it:
  `Operation 'beam_calc' is not in tool 'eng_fluids': call tool 'eng_structures' with operation
  'beam_calc'.`
- A field of the parent that the drawer has not is an unknown field.
- The description of an `eng_*` drawer lists the `params` keys of each of its operations.

<!-- DRAWERS-START -->
| Tool | Computed by | Operations | Characters of the schema |
|---|---|---|---|
| `math_eval` | `math_eval` | all | 733 |
| `math_algebra` | `math_solve` | `solve`, `solve_system`, `inequality`, `simplify`, `factor`, `expand`, `partial_fractions`, `polynomial`, `complex_ops`, `matrix` | 1685 |
| `math_calculus` | `math_solve` | `diff`, `partial_diff`, `integrate`, `multi_integrate`, `limit`, `series`, `summation`, `function_study` | 1940 |
| `math_vector` | `math_solve` | `gradient`, `divergence`, `curl`, `laplacian`, `jacobian`, `hessian`, `line_integral`, `surface_integral`, `lagrange_optimize`, `optimize_num` | 2266 |
| `math_ode_transforms` | `math_solve` | `ode`, `laplace`, `inv_laplace`, `fourier_fft`, `riccati_lqr`, `recurrence` | 1877 |
| `math_physics` | `math_solve` | `thermo_relations`, `wavefunction`, `lagrangian`, `central_force`, `born_scattering` | 4905 |
| `math_numeric` | `math_numeric` | all | 2926 |
| `math_verify` | `math_verify` | all | 1590 |
| `number_primes` | `number_theory` | `is_prime`, `factorint`, `divisors`, `totient`, `mobius`, `next_prime`, `prev_prime`, `nth_prime`, `prime_pi`, `primerange` | 894 |
| `number_modular` | `number_theory` | `mod_pow`, `mod_inv`, `sqrt_mod`, `discrete_log`, `primitive_root`, `multiplicative_order`, `legendre`, `jacobi`, `crt` | 1106 |
| `number_integers` | `number_theory` | `gcd`, `lcm`, `gcd_ext`, `diophantine`, `continued_fraction`, `partitions`, `digits` | 1230 |
| `python_sandbox` | `python_sandbox` | all | 630 |
| `lean_check` | `lean_check` | all | 568 |
| `date_calc` | `date_calc` | all | 2027 |
| `geom3d_transforms` | `geom3d_calc` | `vec_ops`, `angle_between`, `rotate_point`, `transform_4x4`, `quat_euler`, `dh_kinematics`, `coord_convert` | 1581 |
| `geom3d_measure` | `geom3d_calc` | `point_plane_distance`, `line_plane_intersect`, `point_line_distance`, `intersect`, `solid_properties`, `section_properties`, `mesh_properties`, `composite_properties`, `point_cloud` | 2086 |
| `geom3d_sketch` | `geom3d_calc` | `pcd_holes`, `polygon_2d`, `circle_3pts`, `arc_fillet`, `triangle_solve`, `curve_points`, `feature_points`, `pattern` | 1342 |
| `robotics` | `geom3d_calc` | `robot_fk`, `robot_jacobian`, `robot_ik`, `robot_dynamics`, `trajectory`, `mobile_robot` | 1295 |
| `control_signals` | `eng_calc` | `tf_analysis`, `frequency_response`, `routh_hurwitz`, `root_locus`, `state_space`, `discretize`, `filter_design`, `plc_timing`, `kalman_filter`, `sensor_fusion`, `spectrum`, `pid_tuning` | 2933 |
| `outdoor_devices` | `eng_calc` | `lean_sensing`, `lean_switch`, `sealed_box`, `cable_seal` | 1885 |
| `cnc` | `geom3d_calc` | `tool_life`, `surface_finish`, `gcode_arc`, `toolpath_offset`, `thread_geometry`, `five_axis` | 1156 |
| `eng_structures` | `eng_calc` | `hooke_elastic`, `beam_calc`, `continuous_beam`, `plate_bending`, `truss`, `frame`, `frame_vibration`, `cable_catenary`, `euler_buckling`, `torsion_section`, `pressure_vessel`, `steel_profile` | 2649 |
| `eng_stress` | `eng_calc` | `stress_criterion`, `strain_analysis`, `stress_concentration`, `thermal_stress`, `fatigue_life`, `contact_hertz`, `interference_fit`, `material_lookup` | 1977 |
| `eng_machine_design` | `eng_calc` | `bolt_joint`, `weld_fillet`, `spring_helical`, `key_joint`, `bolted_joint`, `bolt_group`, `weld_group`, `pin_joint`, `disc_spring`, `torsion_spring`, `sling_load`, `crane_tipping` | 3925 |
| `eng_dynamics` | `eng_calc` | `kinematics_dynamics`, `vibration_1dof`, `control_system`, `rolling`, `friction`, `linkage`, `rotor_balance`, `reference_frames`, `gravitation`, `orbit_position`, `cam_profile`, `vehicle_suspension` | 3696 |
| `eng_fluids` | `eng_calc` | `fluid_pipe`, `local_loss`, `aero_hydro_force`, `hydrostatics`, `pump_system`, `open_channel`, `flow_meter`, `compressible_flow`, `pneumatic_cylinder`, `valve_flow`, `water_hammer`, `pipe_network` | 2680 |
| `eng_thermo` | `eng_calc` | `ideal_gas`, `thermo_cycle`, `calorimetry`, `water_steam`, `psychrometrics`, `kinetic_theory`, `statistical_mechanics`, `gas_accumulator`, `relief_valve` | 3259 |
| `eng_heat` | `eng_calc` | `heat_transfer`, `heatsink_thermal`, `convection_correlation`, `heat_exchanger_ntu`, `fin_heat_transfer`, `lumped_transient`, `radiation_exchange`, `transient_slab`, `helical_coil`, `heatsink_design` | 3367 |
| `eng_electrical` | `eng_calc` | `circuit_ac_dc`, `rlc_filter`, `electronics`, `electric_machine`, `foc_clarke_park`, `electrostatics`, `magnetism`, `inductance`, `electromagnetic_induction`, `magnetic_dipole`, `magnetic_circuit`, `motor_constants` | 4001 |
| `eng_optics_waves` | `eng_calc` | `optics_acoustics`, `geometric_optics`, `wave_optics`, `waves`, `em_radiation`, `photometry`, `camera_view`, `camera_project`, `stereo_depth`, `color_convert`, `speaker_box` | 3371 |
| `eng_modern_physics` | `eng_calc` | `physical_constant`, `modern_physics`, `special_relativity`, `nuclide_data`, `radioactive_decay`, `nuclear_reaction`, `nuclear_scattering` | 2496 |
| `eng_chemistry` | `eng_calc` | `molar_mass`, `reaction_stoich`, `acid_base`, `solution_prep`, `reaction_kinetics`, `electrochemistry`, `electronegativity`, `titration`, `distillation_stages`, `chemical_reactor`, `chemical_equilibrium` | 2376 |
| `statistics` | `eng_calc` | `hypothesis_test`, `confidence_interval`, `regression`, `anova`, `chi_square`, `sample_size`, `bayes_conjugate`, `correlation`, `markov_chain`, `interpolate`, `doe_design`, `distribution_fit` | 3797 |
| `shapes_tests` | `eng_calc` | `construct_points`, `plane_section`, `fatigue_test`, `encoder`, `flat_belt`, `silent_chain`, `plastic_cutting`, `cycloidal_teeth` | 2602 |
| `optimization` | `eng_calc` | `transportation`, `assignment`, `shortest_path`, `max_flow`, `min_spanning_tree`, `knapsack`, `quadratic_program`, `critical_path`, `game_matrix`, `cutting_stock`, `pareto_front`, `buy_or_rent` | 2608 |
| `finance` | `eng_calc` | `loan_schedule`, `bond`, `cost_of_capital`, `black_scholes`, `depreciation`, `break_even`, `investment_appraisal`, `rates_annuities`, `portfolio_risk`, `scenario_simulation`, `property_return`, `company_value` | 3635 |
| `vehicle_energy` | `eng_calc` | `road_load`, `ev_range`, `battery_pack`, `solar_pv`, `wind_turbine`, `gear_motor`, `energy_storage`, `charging`, `drive_cycle`, `vehicle_braking`, `vehicle_cornering`, `gear_ratios` | 3956 |
| `information_codes` | `eng_calc` | `entropy`, `huffman`, `hamming_code`, `crc`, `checksum`, `channel_capacity`, `link_budget`, `modulation_ber`, `raid_storage`, `ip_subnet`, `network_delay`, `boolean_logic` | 3340 |
| `cryptography_study` | `eng_calc` | `rsa_textbook`, `diffie_hellman`, `elgamal`, `elliptic_curve`, `classical_cipher`, `cryptanalysis`, `hash_digest`, `key_strength` | 2109 |
| `printer_motion` | `eng_calc` | `steps_per_mm`, `trapezoid_move`, `junction_speed`, `input_shaper`, `linear_advance`, `delta_kinematics`, `corexy`, `extrusion_flow`, `hotend_power`, `heated_bed`, `extruder_push`, `print_job` | 3849 |
| `printed_parts` | `eng_calc` | `print_wall`, `print_hole`, `print_screw`, `print_thread`, `snap_arm`, `snap_ring`, `print_strength`, `print_orientation`, `print_press_fit`, `print_size`, `print_overhang`, `living_hinge` | 4204 |
| `electrical_installations` | `eng_calc` | `voltage_drop`, `short_circuit`, `overload_protection`, `earth_electrode`, `disconnection_tn`, `cable_losses`, `cable_ampacity`, `breaker_selectivity`, `transformer_sizing`, `pv_dc_side`, `mains_filter`, `insulation_distance` | 4310 |
| `electrical_loads` | `eng_calc` | `demand_current`, `power_factor_correction`, `motor_starting`, `lighting_lumen`, `lightning_risk`, `pv_string`, `power_budget`, `engine_starting`, `enclosure_cooling`, `inverter_drive`, `harmonic_currents`, `genset_sizing` | 4381 |
| `acoustics_building` | `eng_calc` | `reverberation_time`, `sound_insulation`, `noise_levels`, `room_modes`, `resonant_absorber`, `u_value`, `glaser_condensation`, `building_heat_load`, `roof_geometry`, `floor_heating`, `greenhouse_heat`, `duct_network` | 4087 |
| `materials` | `eng_calc` | `composite_ply`, `laminate_clt`, `fracture_mechanics`, `crack_growth`, `creep`, `strain_life`, `rainflow_count`, `solid_diffusion`, `hydrogen_service`, `solid_fem`, `print_material`, `slotted_profile` | 5023 |
| `nuclear_radiation` | `eng_calc` | `reactor_criticality`, `reactor_kinetics`, `decay_heat`, `photon_shielding`, `gamma_dose`, `dose_weighting`, `neutron_moderation`, `counting_statistics` | 2951 |
| `llm_inference` | `eng_calc` | `llm_memory`, `llm_decode_speed`, `llm_prefill_time`, `llm_request_time`, `llm_conversation`, `speculative_decoding`, `moe_expert_reads`, `llm_serving_queue` | 2976 |
| `computer_hardware` | `eng_calc` | `memory_bandwidth`, `clock_multiplier`, `compute_peak`, `cache_access_time`, `io_rate`, `pcie_link`, `serial_link`, `data_path`, `mixed_memory_speed`, `chip_power_scaling`, `compute_cost`, `power_supply_load` | 3902 |
| `quantization` | `eng_calc` | `float_format`, `quantize_values`, `codebook_quantize`, `quantized_size`, `quantization_noise`, `requantize_multiplier`, `dot_product_width`, `gptq_row`, `smoothquant_scales`, `sparse_storage` | 3110 |
| `multi_gpu` | `eng_calc` | `parallel_speedup`, `collective_time`, `tensor_parallel`, `pipeline_parallel`, `split_layers`, `proportional_split`, `expert_balance`, `split_serving` | 2725 |
| `model_architecture` | `eng_calc` | `transformer_parameters`, `transformer_operations`, `kv_cache_elements`, `rope_frequencies`, `attention_scores`, `alibi_slopes`, `normalize_vector`, `moe_routing`, `ssm_scan`, `image_patches` | 3363 |
| `tokenizers` | `eng_calc` | `bpe_train`, `bpe_encode`, `wordpiece_train`, `wordpiece_encode`, `unigram_encode`, `utf8_bytes`, `token_statistics`, `vocabulary_growth`, `chunk_plan`, `token_budget` | 2525 |
| `sampling_quality` | `eng_calc` | `sampling_distribution`, `perplexity`, `distribution_distance`, `beam_search`, `calibration`, `compare_models`, `arena_rating`, `text_overlap`, `pass_at_k`, `judge_agreement` | 2770 |
| `model_training` | `eng_calc` | `optimizer_step`, `learning_rate_schedule`, `training_run`, `training_memory`, `scaling_law`, `lora_size`, `distillation_loss`, `preference_loss`, `advantages`, `ppo_loss`, `model_merge`, `checkpoint_interval` | 3865 |
| `retrieval` | `eng_calc` | `vector_similarity`, `mmr_select`, `bm25_scores`, `rank_fusion`, `retrieval_metrics`, `index_size`, `search_cost`, `product_quantization`, `maxsim_score`, `contrastive_loss` | 2746 |
| `neural_networks` | `eng_calc` | `activation_value`, `network_pass`, `weight_init`, `convolution_stack`, `convolve_2d`, `recurrent_cell`, `classification_scores`, `roc_curve`, `diffusion_schedule`, `diffusion_step`, `vae_loss`, `audio_frames` | 3775 |
| `uncertainty_tolerances` | `eng_calc` | `standard_uncertainty`, `coverage_factor`, `uncertainty_budget`, `uncertainty_monte_carlo`, `round_uncertainty`, `compare_results`, `conformity`, `process_capability`, `tolerance_stack`, `fit_limits`, `iso_fit`, `position_tolerance` | 3338 |
| `projects` | `eng_calc` | `project_list`, `project_guide`, `project_run`, `chain_run` | 1567 |
| `design_common` | `eng_calc` | `operating_point`, `duty_cycle`, `load_combinations`, `part_cost`, `thermal_rise`, `stiffness_chain`, `motor_selection`, `cost_estimate`, `shaft_guide`, `kinematic_coupling`, `gripper_force`, `stepper_heat` | 3740 |
| `bearings_drives` | `eng_calc` | `shaft_reactions`, `shaft_torsion_bending`, `critical_speed`, `bearing_life`, `bearing_spectrum`, `journal_bearing`, `bushing_wear`, `linear_motion`, `shaft_coupling`, `bearing_pair`, `oil_film`, `spindle_stiffness` | 3922 |
| `gears_belts` | `eng_calc` | `gear_spur`, `gear_contact`, `bevel_gear`, `belt_drive`, `rope_drum`, `brake_clutch`, `gear_tooth`, `gear_strength`, `timing_belt` | 2775 |
| `reducers` | `eng_calc` | `worm_gear`, `cycloidal_drive`, `strain_wave_gear`, `planetary_gear`, `internal_gear`, `planetary_design`, `plastic_gear` | 2623 |
| `constructions` | `eng_calc` | `column_resistance`, `snow_wind_load`, `concrete_section`, `timber_beam`, `stairs_ramp`, `facade_anchors`, `steel_member`, `wind_pressure`, `seismic_load`, `concrete_service`, `timber_connection`, `timber_checks` | 3980 |
| `soil_foundations` | `eng_calc` | `footing_pressure`, `bearing_capacity`, `soil_settlement`, `earth_pressure`, `retaining_wall`, `slope_stability`, `punching_shear`, `masonry_wall`, `pile_capacity` | 2596 |
| `surveying` | `eng_calc` | `geodesic`, `map_projection`, `traverse`, `earthwork`, `weighted_area`, `standard_atmosphere`, `tide_height`, `well_drawdown`, `irrigation_design`, `stormwater_storage`, `levelling`, `curve_setting_out` | 3238 |
| `power_boards` | `eng_calc` | `switching_converter`, `mosfet_losses`, `pcb_track`, `track_impedance`, `preferred_value`, `circuit_solve`, `amplifier_noise`, `active_filter`, `digital_line`, `antenna`, `strain_bridge`, `stepper_driver` | 3597 |
| `electronic_parts` | `eng_calc` | `sampling`, `linear_regulator`, `temperature_probe`, `current_shunt`, `rectifier_filter`, `flyback_converter`, `magnetic_core`, `inductive_clamp`, `battery_runtime`, `field_bus`, `electromagnet`, `audio_amplifier` | 3982 |
| `piston_engines` | `eng_calc` | `engine_power`, `cylinder_pressure`, `crank_torque`, `engine_balance`, `valve_train`, `engine_layout`, `torsional_vibration`, `engine_oil`, `turbocharger` | 3533 |
| `engine_mixture` | `eng_calc` | `fuel_mixture`, `carburettor_jets`, `pipe_tuning`, `knock_margin` | 1549 |
| `boats_aircraft` | `eng_calc` | `hull_stability`, `hull_resistance`, `propeller`, `anchor_chain`, `flight_performance`, `multirotor_hover`, `trailer_load`, `wing_spar_loads`, `aircraft_stability`, `propeller_match` | 3647 |
| `turbines_rockets` | `eng_calc` | `rocket_flight`, `turbine_stage`, `radial_impeller`, `disc_stress`, `rocket_nozzle` | 2390 |
| `processes_plants` | `eng_calc` | `brazing`, `water_jet`, `spark_erosion`, `torque_converter`, `bucket_conveyor`, `smoke_layer`, `escape_time`, `lubrication_system`, `shell_edge`, `heat_plate`, `cathodic_protection`, `rolling_force` | 3448 |
| `forming_molding` | `eng_calc` | `sheet_bend`, `sheet_blanking`, `deep_drawing`, `casting`, `welding_heat`, `hardness_convert`, `adhesive_joint`, `coating_thickness`, `temper_equivalent` | 2698 |
| `molds` | `eng_calc` | `injection_molding`, `mold_filling`, `molded_part`, `mold_vents`, `mold_runners`, `mold_cooling`, `mold_plates`, `mold_ejectors`, `mold_press` | 3595 |
| `machine_tools` | `eng_calc` | `cnc_machining`, `milling_force`, `tool_deflection`, `milled_part`, `gantry_stiffness`, `rail_load`, `laser_spot`, `machining_time`, `workholding_force`, `drilling_tapping`, `chatter_lobes`, `axis_drive` | 4116 |
| `material_choice` | `eng_calc` | `material_data`, `material_select`, `material_name`, `chemical_resistance`, `corrosion_rate`, `wear_rate`, `tensile_test`, `impact_transition`, `steel_phases`, `sliding_material`, `galvanic_pair` | 3262 |
| `drawing_tolerances` | `eng_calc` | `general_tolerance`, `thread_limits`, `form_error`, `virtual_condition`, `fit_choice`, `drawing_sheet`, `drawing_symbols`, `safety_sign`, `sheet_development`, `projection_views`, `roughness_process` | 3580 |
| `reliability_production` | `eng_calc` | `component_reliability`, `system_reliability`, `availability`, `spare_parts`, `replacement_age`, `inventory_lot`, `line_cycle`, `safety_function`, `backup_plan`, `gauge_rr`, `length_measurement`, `safety_distance` | 3466 |
| `building_services` | `eng_calc` | `heat_emitter`, `heat_pump`, `expansion_vessel`, `chimney_draft`, `air_duct`, `cooling_load`, `compressed_air`, `plate_exchanger`, `pipe_insulation`, `refrigerant_properties`, `refrigeration_cycle`, `wood_stove` | 4145 |
| `water_sun` | `eng_calc` | `simultaneous_demand`, `rain_runoff`, `tank_balance`, `solar_tilted`, `solar_collector`, `energy_balance` | 2207 |
| `oil_hydraulics` | `eng_calc` | `hydraulic_cylinders`, `hydraulic_cycle`, `tube_pressure`, `tube_select`, `hose_select`, `hydraulic_pump`, `oil_heating`, `oil_tank`, `pilot_flow`, `terminal_strip`, `oil_viscosity`, `orifice_flow` | 3567 |
| `hydraulic_systems` | `eng_calc` | `hydraulic_motor`, `valve_cylinder`, `cylinder_frequency`, `load_sensing`, `hydrostatic_drive`, `manifold_block`, `vessel_head`, `vessel_opening` | 2703 |
| `hydraulic_parts` | `eng_calc` | `pressure_intensifier`, `accumulator_damper`, `oil_cooler`, `port_select`, `blind_hole`, `thread_shear`, `lifting_lug`, `bend_thrust`, `wound_roll`, `power_unit`, `hand_pump`, `shell_tube_exchanger` | 3407 |
| `seals_flanges` | `eng_calc` | `oring_size`, `oring_select`, `oring_gap`, `oring_groove`, `oring_material`, `sae_flange`, `square_flange`, `pn_flange`, `flange_bolts`, `threaded_sleeve`, `eye_bolt`, `lip_seal` | 2998 |
| `standard_parts` | `eng_calc` | `circlip`, `motor_frame`, `screw_space`, `bearing_size`, `gearbox_heat`, `part_size`, `thread_size`, `set_screw_hold`, `case_gasket`, `motor_mount_heat`, `seat_pressure` | 3610 |
| `semifinished_parts` | `eng_calc` | `stock_weight`, `involute_spline`, `spring_wire`, `blind_rivet`, `stainless_screw` | 1921 |
| `gear_units` | `eng_calc` | `gearbox_interface`, `gear_train`, `plastic_worm`, `compound_planetary`, `shaft_mounted`, `overhung_load`, `friction_drive`, `ratchet_pawl`, `rack_pinion`, `design_rules` | 3401 |
| `belts` | `eng_calc` | `gearbox_selection`, `timing_belt_select`, `v_belt_select`, `chain_drive` | 1670 |
| `machine_elements` | `eng_calc` | `universal_joint`, `geneva_wheel`, `shock_absorber`, `gas_spring`, `leaf_spring`, `linear_motor`, `hydrostatic_pad`, `magnetic_bearing`, `face_seal`, `slewing_ring`, `cone_taper` | 3203 |
| `drive_parts` | `eng_calc` | `flexure`, `locking_assembly`, `bonded_hub`, `freewheel`, `coupling_choice`, `ball_transfer`, `rotary_actuator`, `positioning_error`, `trolley_drive`, `bearing_grease`, `bearing_clearance` | 3873 |
| `thermal_plants` | `eng_calc` | `fuel_analysis`, `furnace_balance`, `steam_line`, `flash_steam`, `cold_room`, `cooling_tower`, `absorption_cooling`, `dust_exhaust`, `phase_change`, `drying`, `exergy` | 3511 |
| `strength_vibration` | `eng_calc` | `curved_beam`, `plate_buckling`, `cylinder_buckling`, `plastic_beam`, `weld_fatigue`, `tilting_pad`, `pipe_flexibility`, `sandwich_panel`, `machine_isolation`, `mass_chain`, `riveted_joint` | 3324 |
| `gears_mechanisms` | `eng_calc` | `involute_function`, `gear_accuracy`, `spiral_bevel`, `face_gear`, `gear_differential`, `intermittent_gear`, `ribbed_belt`, `belt_path`, `link_chain`, `toggle_linkage`, `earth_data`, `mixing` | 2879 |
| `machines_processes` | `eng_calc` | `compressor_stages`, `fan_laws`, `water_turbine`, `fluid_coupling`, `piston_pump`, `grinding`, `forging`, `gear_cutting`, `control_chart`, `acceptance_sampling`, `steam_cycle` | 3236 |
| `conveying_lifting` | `eng_calc` | `belt_conveyor`, `screw_conveyor`, `roller_conveyor`, `pneumatic_conveying`, `lift_hoist`, `crane_drives`, `train_run`, `fire_water`, `fire_load` | 3297 |
| `printed_gearboxes` | `eng_calc` | `gearbox_series`, `right_angle_series`, `print_shaft`, `cross_pin`, `print_seal`, `oil_fill`, `design_name`, `ribbed_wall`, `housing_ribs` | 3590 |
| `hydraulic_limits` | `eng_calc` | `line_shock`, `closed_oil`, `pump_suction`, `valve_cavitation`, `cylinder_limits`, `cylinder_cushion`, `cylinder_load`, `regenerative_circuit`, `oil_cleanliness`, `filter_select` | 3267 |
| `hydrogen` | `eng_calc` | `electrolyzer`, `hydrogen_drying`, `hydrogen_compression`, `hydrogen_storage`, `hydrogen_gas`, `hydrogen_engine`, `hydrogen_injector`, `generator_set`, `fuel_cell`, `hydrogen_leak`, `hydrogen_chain`, `microturbine` | 3622 |
| `home_energy` | `eng_calc` | `fuel_generator`, `energy_loop`, `hydrogen_source`, `cogeneration`, `energy_cost`, `micro_hydro`, `biogas`, `heat_to_power`, `year_balance`, `pv_simulation`, `battery_bank`, `dc_line` | 4067 |
| `engine_design` | `eng_calc` | `two_stroke_ports`, `crankcase_pump`, `expansion_chamber`, `piston_design`, `piston_pin`, `piston_rings`, `connecting_rod`, `crankshaft`, `flywheel_size`, `cylinder_head`, `engine_cooling`, `fuel_injector` | 3927 |
| `shelter_water` | `eng_calc` | `shelter_air`, `overpressure_valve`, `carbon_filter`, `filter_train`, `fallout_decay`, `rain_tank`, `water_disinfection`, `pressure_tank`, `fan_duct`, `dhw_storage` | 3107 |
| **101 tools** | | | **298437** |
<!-- DRAWERS-END -->

### Levels (decision D123)

The drawers are grouped into numbered **levels** by subject, so that an agent lists only what its
work needs: an agent that writes web pages needs level 1 (3 tools), not the 101 drawers.

- `OCE_MATH_LEVELS` chooses the listed levels: a list (`1,9`), a range with both ends included
  (`1-7`) or both (`1,3-5,9`). Spaces are ignored and a level written twice counts once.
- `0`, an empty value or no variable lists every level, as before.
- A drawer outside the chosen levels is not listed, but it can still be called. Some MCP clients log a
  warning for a tool they did not see listed (the Python SDK: "not listed by server, cannot validate any
  structured content"); the call works.
- `--self-check` expects the tools of the chosen levels and still calls `eng_optics_waves`, listed or not.
- A wrong value (unknown level, backward range, empty item, text) stops the server at start with a
  message that gives the valid levels (exit code 2). `--dump-schemas` refuses it the same way.
- The levels group drawers: with `OCE_MATH_TOOLSET=classic` only `0` or no variable is accepted.
- The numbers never change once released: new levels are added at the end.

The characters are those of each drawer schema in the table above, summed (MCP format).

<!-- LEVELS-START -->
| Level | Subject | Tools | Characters of the schemas |
|---|---|---|---|
| 0 | every level | all 101 | 298235 |
| 1 | basic arithmetic and checking | `math_eval`, `math_verify`, `projects` | 3890 |
| 2 | dates and deadlines | `date_calc` | 2027 |
| 3 | algebra: equations, systems, matrices, polynomials | `math_algebra` | 1685 |
| 4 | calculus: derivatives, integrals, limits, series | `math_calculus` | 1940 |
| 5 | vector calculus and optimization | `math_vector` | 2266 |
| 6 | differential equations and transforms | `math_ode_transforms` | 1877 |
| 7 | numerical methods and plots | `math_numeric` | 2926 |
| 8 | number theory | `number_primes`, `number_modular`, `number_integers` | 3230 |
| 9 | 3D geometry and CAD | `geom3d_transforms`, `geom3d_measure`, `geom3d_sketch` | 5009 |
| 10 | mechanics: structures, stress, dynamics, cams | `eng_structures`, `eng_stress`, `eng_dynamics` | 8322 |
| 11 | fluids and heat | `eng_fluids`, `eng_thermo`, `eng_heat` | 9306 |
| 12 | electrical engineering and optics | `eng_electrical`, `eng_optics_waves` | 7372 |
| 13 | modern physics and chemistry | `eng_modern_physics`, `eng_chemistry` | 4872 |
| 14 | theoretical physics | `math_physics` | 4905 |
| 15 | code execution: Python and Lean | `python_sandbox`, `lean_check` | 1198 |
| 16 | robotics: robot arms and wheeled robots | `robotics` | 1295 |
| 17 | CNC: tool life, finish, arcs, offsets, threads, 5 axes | `cnc` | 1156 |
| 18 | control systems, signals, PLC timing; sealed devices, motorcycle lean; flexures, couplings, actuators, bearing grease | `control_signals`, `outdoor_devices`, `drive_parts` | 8691 |
| 19 | statistics: tests, intervals, regression, ANOVA, Bayes; geometry, sections, fatigue tests, encoders, plastics | `statistics`, `shapes_tests` | 6399 |
| 20 | optimization: networks, knapsack, QP, CPM; materials: data, choice, tests; drawing, tolerances, flat patterns | `optimization`, `material_choice`, `drawing_tolerances` | 9450 |
| 21 | finance: loans, bonds, options, cost of capital, appraisal | `finance` | 3635 |
| 22 | vehicle and energy: road load, EV range, batteries, PV, wind, gear motors; conveyors, lifts, cranes, trains, fire | `vehicle_energy`, `conveying_lifting` | 7253 |
| 23 | information and codes: entropy, Huffman, Hamming, CRC, checksums, capacity, link budget, BER | `information_codes` | 3340 |
| 24 | cryptography for study (not for real keys): RSA, DH, ElGamal, elliptic curves, classical ciphers, hashes | `cryptography_study` | 2109 |
| 25 | 3D printing: design of printed parts (walls, fits, snaps, screws, strength), motion of printers, hot end and bed | `printer_motion`, `printed_parts` | 8053 |
| 26 | electrical installations: cables, short circuit, protection, earthing; loads, power factor, motors, light, PV strings | `electrical_installations`, `electrical_loads` | 8691 |
| 27 | acoustics and building physics: reverberation, insulation, noise, U-value, Glaser; furnaces, steam, cold rooms, drying | `acoustics_building`, `thermal_plants` | 7598 |
| 28 | materials: composites, fracture, creep, strain life, diffusion, filaments; slotted profiles; printed gearbox series | `materials`, `printed_gearboxes` | 8613 |
| 29 | reactor physics and radiation protection: criticality, kinetics, decay heat, shielding, dose, counting | `nuclear_radiation` | 2951 |
| 30 | language models at inference: memory, reading and writing speed, drafts, experts, conversations, queues | `llm_inference` | 2976 |
| 31 | computer hardware: memory, processors, caches, PCI Express and other links, disks, power, cost | `computer_hardware` | 3902 |
| 32 | number formats and quantization: fp8, bf16, scales and zero points, GGUF, NF4, noise, GPTQ, sparsity | `quantization` | 3110 |
| 33 | several cards together: speed-up laws, collectives, splits by tensor, layer and expert, pipelines | `multi_gpu` | 2725 |
| 34 | architecture of language models: parameters, operations, attention, RoPE, norms, experts, state spaces, images | `model_architecture` | 3363 |
| 35 | tokenizers and context: BPE, WordPiece, Unigram, UTF-8, token statistics, chunks, context and price | `tokenizers` | 2525 |
| 36 | sampling and quality: temperature, top-p, min-p, beams, perplexity, calibration, model comparison, BLEU, pass@k | `sampling_quality` | 2770 |
| 37 | training: optimizers, schedules, memory, time and cost, scaling laws, LoRA, distillation, DPO, PPO, GRPO, merging | `model_training` | 3865 |
| 38 | embeddings and search: similarity, BM25, rank fusion, recall and nDCG, vector indexes, product quantization, MaxSim | `retrieval` | 2746 |
| 39 | neural networks: activations, backpropagation, convolutions, LSTM, confusion and ROC, diffusion, VAE, audio | `neural_networks` | 3775 |
| 40 | uncertainty and tolerances: budget (GUM), Monte Carlo, conformity, Cpk, tolerance chains, fits; injection moulds | `uncertainty_tolerances`, `molds` | 6933 |
| 41 | shared by many projects: operating point, duty cycle, heating, motor choice, costs; bolts, welds, pins, springs, slings | `design_common`, `eng_machine_design` | 7665 |
| 42 | bearings, bushings, shafts, screws and guides; gears, belts, chains, ropes, brakes | `bearings_drives`, `gears_belts`, `reducers` | 9320 |
| 43 | constructions: columns and scaffolds, snow and wind, concrete, timber, stairs; soils, footings, retaining walls | `constructions`, `soil_foundations` | 6576 |
| 44 | surveying and maps: distances, UTM, traverses, earthwork, altitude, tides; compressors, turbines, quality | `surveying`, `machines_processes` | 6474 |
| 45 | power electronics and circuit boards: converters, MOSFET, tracks, impedance, circuits, noise, filters, antennas | `power_boards`, `electronic_parts` | 7579 |
| 46 | piston engines: power, pressure, balance, valves; two-stroke ports, piston, rod, crankshaft, head, cooling | `piston_engines`, `engine_design`, `engine_mixture` | 9009 |
| 47 | boats, aircraft, drones, rockets: stability, propellers, hover; turbines, nozzles; brazing, erosion, fire, conveyors | `boats_aircraft`, `turbines_rockets`, `processes_plants` | 9485 |
| 48 | forming, casting, welding heat, hardness; milling machines, cutting tools, laser cutting | `forming_molding`, `machine_tools` | 6814 |
| 49 | reliability and production: MTBF, redundancy, spares, lots, OEE, backups; gear units, belts and chains, design rules | `reliability_production`, `gear_units`, `belts` | 8537 |
| 50 | building services: heating, heat pumps, ducts, cooling, flues, water, sun, rain; shelter air, filters, disinfection | `building_services`, `water_sun`, `shelter_water` | 9459 |
| 51 | oil hydraulics: cylinders, cycle and accumulator, pump, tubes, hoses, tank, heating of the oil; pressure vessels | `oil_hydraulics`, `hydraulic_systems` | 6270 |
| 52 | hydraulic parts: intensifiers, dampers, coolers, tube exchangers, ports, blind holes, threads, lugs; machine elements | `hydraulic_parts`, `machine_elements` | 6610 |
| 53 | seals, flanges, standard parts: O-rings, SAE and PN flanges, motor faces, screws, bearings; bars, tubes, splines | `seals_flanges`, `standard_parts`, `semifinished_parts` | 8529 |
| 54 | limits of hydraulics: hammer, cavitation, cushions, valves; buckling, vibration; gears, belts, chains, toggles | `hydraulic_limits`, `strength_vibration`, `gears_mechanisms` | 9470 |
| 55 | energy for a house and hydrogen: costs, cogeneration, water, biogas; cell, tank, engine, fuel cell, microturbine | `home_energy`, `hydrogen` | 7689 |
<!-- LEVELS-END -->

---

## 2. Common rules

### 2.1 Shape of the response

Every tool answers with a JSON object with **9 fields, always present**, in the same order:

```json
{
  "ok": true,
  "tool": "math_solve",
  "operation": "integrate",
  "result": {"integral": "x**3/3", "definite": false, "numeric": null, "verified": true},
  "units": null,
  "formula_used": null,
  "formatted": "∫ x**2 dx = x**3/3 + C",
  "warnings": [],
  "error": null
}
```

| Field | Type | Meaning |
|---|---|---|
| `ok` | boolean | `true` if the calculation succeeded |
| `tool` | string | name of the tool |
| `operation` | string or `null` | operation performed; `null` for `math_eval`, `python_sandbox`, `lean_check` |
| `result` | object or `null` | result; `null` if `ok` is `false` |
| `units` | object or `null` | units of the values in `result`, when meaningful |
| `formula_used` | string or `null` | formula applied, when there is only one |
| `formatted` | string | sentence in English, numbers in English format (`1,234.56`), dates in ISO format |
| `warnings` | list of strings | warnings in English (rounding, conventions, truncated results) |
| `error` | object or `null` | error, see 2.2 |

The exact values in `result` are **strings in SymPy syntax** (`"sqrt(2)/2"`, `"pi/4"`, `"1/3"`),
so they can be passed on to another tool. Values that are only numeric are JSON numbers.

The internal keys of `result` are described in the tool sections. The **input schemas** are
the contract "to the byte"; the keys of `result` are stable from server version 1.0.0.

### 2.2 Errors

```json
{"code": "PARSE_ERROR", "message": "Implicit multiplication not allowed: '2x'. Write the * sign and the parentheses.", "example": "1/2*x + 1"}
```

Since D139 a number followed by a name or a parenthesis is a product (`6x^2`, `2(x + 1)`) when it has
one reading only. After `/` or `^` it has two (`1/2x`, `x^2y`) and stays an error; so do `2j` and `0x1F`.
Wrong keys, fields, operations and functions get the closest valid names; a hint names only what exists.

| Code | When |
|---|---|
| `INVALID_ARGUMENT` | missing field, wrong type, value outside the schema domain |
| `PARSE_ERROR` | unreadable expression |
| `FORBIDDEN` | construct forbidden by security (attributes, `__`, imports not allowed) |
| `LIMIT_EXCEEDED` | a limit of table 2.3 exceeded |
| `TIMEOUT` | calculation over the maximum time; the calculation process is killed |
| `MATH_ERROR` | division by zero, function domain, no convergence |
| `NOT_IMPLEMENTED` | reserved: operation in the contract but not yet written (none today) |
| `UNAVAILABLE` | external component missing (Lean not installed) |
| `INTERNAL_ERROR` | unexpected error; the message contains no traceback or paths |

`example` contains, when possible, a correct value for the same field.

### 2.3 Limits (D6, D16, D21)

| Limit | Value |
|---|---|
| Length of `expr` and of the other expression fields | 2,000 characters |
| Numeric exponent | absolute value <= 10,000 |
| Matrices | <= 50 rows and <= 50 columns |
| Elements in an input list | <= 10,000 |
| Digits of an input integer | <= 10,000 |
| `math_numeric.digits` | <= 1,000 |
| `python_sandbox.code` | <= 8,000 characters; output <= 10,000 characters, beyond that it is truncated with a warning |
| `lean_check.code` | <= 20,000 characters |
| Time per call | 10.0 s (5.0 s before 0.39.1, D170); `lean_check` 60 s (and 300 s once to load Mathlib into the Lean REPL, D103) |
| Memory of the calculation process | 2 GiB (Windows: Job Object; Linux: `RLIMIT_AS`) |

### 2.4 Security (D5, D13)

- No `eval`, `exec`, `compile`, `sympify`, `parse_expr`, `__import__` on the input text.
- Expressions go through `ast.parse` and an allow-list builder that creates the SymPy objects
  directly. Allowed nodes: numeric constants, names, arithmetic operators, comparisons, calls to
  functions of the tool list, lists and tuples as arguments. Everything else is `FORBIDDEN`.
- Every calculation runs in an already started **separate process**. Over the maximum time the process is
  killed and replaced.
- In the calculation process the SymPy string-to-expression conversion (`parse_expr`) is replaced by
  a version that accepts only names and numbers: no string ever reaches `eval`.

### 2.5 Expression syntax

| Element | Rule |
|---|---|
| Numbers | `3`, `-2.5`, `1e-3`; decimals are **exact** (`0.1` = 1/10). The Italian decimal comma is not allowed (`3,5` → `PARSE_ERROR` with example `3.5`) |
| Power | `**` or `^` |
| Operators | `+ - * / // %`, round brackets |
| Multiplication | always explicit: `2*x`, not `2x` |
| Equation | a single `=` (`==` is accepted as `=`) |
| Inequality | `<`, `<=`, `>`, `>=` |
| Several equations or components | separated by `;` |
| Constants | `pi`, `E` (or `e`), `I` (imaginary unit), `oo` (infinity), `tau`, `GoldenRatio` (or `phi`). `e` and `phi` are variables if they appear in `variables` |
| Derivatives in ODEs | `y'`, `y''`, `y'''` or `diff(y(x), x, 2)` |
| Names | letters, digits, `_`; `__` is forbidden |

### 2.6 Output numbers

- `math_eval` in `decimal` mode rounds with `ROUND_HALF_UP` (commercial rounding) to
  `precision` decimal digits and removes useless trailing zeros.
- `formatted` uses the English format: comma for thousands, point for decimals; dates are ISO (`2026-11-24`).
- Integers with more than 10,000 digits: `result` gives the number of digits, the first 50 and the last 50 digits, with a warning.

### 2.7 Steps (`show_steps`, D23)

`math_eval`, `math_solve`, `number_theory` and `geom3d_calc` have the field `show_steps` (default
`false`). With `true`, `result.steps` contains the numbered steps, like a proof written at
school: data, rule or formula applied, intermediate calculations, result, **reverse check**.

```json
"steps": [
  {"n": 1, "text": "Coefficients: a = 1, b = -5, c = 6.", "expr": null},
  {"n": 2, "text": "Discriminant: b^2 - 4ac.", "expr": "1"},
  {"n": 3, "text": "Quadratic formula: x = (-b ± sqrt(Δ)) / (2a).", "expr": "[2, 3]"},
  {"n": 4, "text": "Check: substituting x = 2 and x = 3 the equation gives 0.", "expr": "[0, 0]"}
]
```

Detailed steps for: first and second degree equations, inequalities, linear systems,
derivatives (rule used at every step), integrals (rules of `sympy.integrals.manualintegrate`:
substitution, by parts, partial fractions; definite ones with antiderivative and values at the endpoints), limits
(direct substitution, indeterminate forms, l'Hôpital), arithmetic (fractions, powers,
percentages, VAT), number theory (extended Euclidean algorithm, CRT, modular powers by successive
squaring) and geometry formulas. The other operations give short steps: data, method,
result, check, with a warning.

The steps are generated by the server from the real calculation, never written by a model.

---

## 3. `math_eval`

Evaluates **a scalar expression**. `variables` assigns numeric values (numbers or numeric strings).

Modes: `decimal` (default, exact and then rounded to `precision` digits), `fraction` (exact fraction
`p/q`; if the result is irrational: decimal value and a warning), `float` (floating point).

`result`: `value` (string), `exact` (SymPy string), `float` (number or `null`), `is_exact` (boolean),
`mode` (string).

Allowed functions:

| Group | Functions |
|---|---|
| Basic | `abs` (also `Abs`), `floor`, `ceil` (also `ceiling`), `round(x, n)` (half up), `min`, `max` (also `Min`, `Max`), `sum`, `prod`, `sign`, `Mod(a, m)`, `Heaviside`, `DiracDelta` |
| Powers and roots | `sqrt`, `cbrt`, `root(x, n)`, `exp` |
| Logarithms | `log(x)` natural, `log(x, b)` base b, `ln`, `log10`, `log2` |
| Trigonometry (radians) | `sin`, `cos`, `tan`, `cot`, `sec`, `csc`, `asin`, `acos`, `atan` (also `arcsin`, `arccos`, `arctan`), `acot`, `asec`, `acsc`, `atan2(y, x)` |
| Trigonometry (degrees) | `sind`, `cosd`, `tand`, `asind`, `acosd`, `atand`, `deg(x)` or `degrees(x)`, `rad(x)` or `radians(x)` |
| Hyperbolic | `sinh`, `cosh`, `tanh`, `coth`, `sech`, `csch`, `asinh`, `acosh`, `atanh`, `acoth`, `asech`, `acsch` |
| Complex numbers | `re`, `im`, `arg`, `conjugate` |
| Combinatorics | `factorial`, `comb(n, k)` (also `binomial`), `perm(n, k)`, `gcd`, `lcm`, `mod_inv(a, m)`, `mod(a, m)`, `fibonacci`, `harmonic` |
| Special functions | `gamma`, `beta`, `digamma`, `polygamma(n, x)`, `erf`, `erfc`, `zeta`, `LambertW`, `besselj(n, x)`, `bessely(n, x)`, `Si`, `Ci`, `Ei`, `li` |
| Orthogonal polynomials (D104) | `legendre(n, x)`, `hermite(n, x)`, `laguerre(n, x)`: an integer degree gives the expanded polynomial (degree at most 200, `LIMIT_EXCEEDED` above), a symbolic degree stays as it is |
| Statistics (lists) | `mean`, `median`, `mode`, `stdev` (sample), `pstdev`, `variance`, `pvariance`, `cov(x, y)`, `pearson(x, y)` |
| Distributions | `norm_pdf(x, mu, sigma)`, `norm_cdf`, `norm_ppf(p, mu, sigma)`, `lognorm_pdf(x, mu, sigma)`, `lognorm_cdf`, `t_cdf(x, df)`, `t_ppf(p, df)`, `chi2_cdf(x, df)`, `chi2_ppf(p, df)`, `poisson_pmf(k, lam)`, `poisson_cdf`, `binom_pmf(k, n, p)`, `binom_cdf` |
| Finance | `pmt(rate, nper, pv)` positive instalment for a positive loan; `npv(rate, flows)` with `flows[0]` at time 0; `irr(flows)`; `dcf(rate, flows, g)` flows from time 1 plus Gordon terminal value with growth `g`; `vat(net, rate=22)`, `vat_add`, `vat_remove(gross, rate=22)`, `withholding(net, rate=20)` (default rates: 22 % Italian VAT, 20 % Italian withholding tax) |
| Units | `unit_convert(value, "from", "to")`: length, area, volume, mass, force, pressure (`Pa`, `kPa`, `MPa`, `bar`, `psi`, `atm`, `mmHg`), torque (`Nm`, `kgm`, `lbf_ft`), energy (`J`, `kJ`, `kWh`, `cal`, `kcal`, `BTU`), power (`W`, `kW`, `HP`, `CV`), temperature (`C`, `K`, `F`), angles, speed, flow rate. Exact defining factors (inch 0.0254 m, pound 0.45359237 kg) |
| Constants (D47) | `const("name")`: CODATA 2022 physical constant as an exact number (rational of the decimal notation), by CODATA name (`const("Planck constant")`, any letter case) or short symbol: `c`, `h`, `hbar`, `e`, `N_A`, `k_B`, `R`, `F`, `G`, `g_n`, `m_e`, `m_p`, `m_n`, `m_u`, `u`, `m_d`, `m_alpha`, `alpha`, `R_inf`, `a_0`, `r_e`, `lambda_C`, `E_h`, `epsilon_0`, `mu_0`, `Z_0`, `sigma`, `b_wien`, `c1`, `c2`, `mu_B`, `mu_N`, `Phi_0`, `K_J`, `R_K`, `atm`, `eV`, `V_m`, `m_e_MeV`, `m_p_MeV`, `m_n_MeV`, `u_MeV`; `c_0` and `c0` are other names of `c` (D108). Values in SI units (the `_MeV` ones in MeV); uncertainty with `eng_calc.physical_constant` |

The same names are read by the expression fields of `math_solve`, `math_numeric`, `math_verify` and
`number_theory` (without `round`, `sum`, `prod` and the `math_eval` groups for degrees, statistics,
distributions, finance, units and constants; with `diff`). Numerical evaluation (D104): a sum whose terms cancel (sum of the absolute values more than 100
times the absolute value of the sum) is computed again with exact rationals from the same inputs and rounded
once; a polynomial in one variable goes through Horner on integers. Measured on 2026-11-26: before D104 the
expanded `legendre(100, x)` had in floating point an error 9.2e19 times its largest value on [-1, 1], after
D104 less than 1e-14 times; `x**2 - 2*x + 1` at x = 1 + 1e-8 gave 0.0, now 1.0e-16. The check costs at most
2.8 microseconds per evaluation of a short sum. D105: the mpmath version computes with 10 guard digits and rounds its result once, and each constant is rounded at the working precision of the call (mpmath.quadosc raises it to 340 bits inside); before, the two paths of a sum differed by up to 50 units in the last place, or by 1e-30 at a raised precision, and the Born integral of Woods-Saxon took 17.68 s instead of 1.56 s.

---

## 4. `math_solve`

Every operation that allows it returns `verified`: `true` only if the check succeeded
(substitution of the solution, derivative of the antiderivative, numerical comparison).

| Operation | Fields used | Keys of `result` |
|---|---|---|
| `solve` | `expr` (equation or expression = 0), `variables`, `domain` | `solutions`, `count`, `verified` |
| `solve_system` | `expr` with `;`, `variables`, `domain` | `solutions` (list of variable→value objects), `verified` |
| `inequality` | `expr`, `variables` | `solution_set`, `verified` |
| `diff` | `expr`, `variables` (one), `order`, `at` (a point) | `derivative`, `verified`, with `at` `value`; a warning when more variables are given |
| `partial_diff` | `expr`, `variables` (order of differentiation, e.g. `["x","y","x"]`), `at` | `derivative`, `verified`, with `at` `value` |
| `integrate` | `expr`, `variables`, `bounds` `[a, b]` optional (`"-oo"`, `"oo"` allowed) | `integral`, `definite`, `numeric`, `verified` |
| `multi_integrate` | `expr`, `bounds` `[[x,a,b],[y,c,d],...]` (the first is the innermost), `coords` | `integral`, `numeric`, `verified` |
| `line_integral` | `expr` curve `"x=cos(t); y=sin(t); z=0"`, `variables` `["t"]`, `bounds` `[a, b]`, `vector_field` (3 components: work; 1 component: scalar field integral in ds) | `integral`, `numeric`, `verified` |
| `surface_integral` | `expr` surface `"x=...; y=...; z=..."`, `bounds` `[[u,a,b],[v,c,d]]`, `vector_field` (3: flux; 1: scalar field in dS) | `integral`, `numeric`, `verified` |
| `limit` | `expr`, `variables`, `bounds` `[point, dir]` with dir `"+"`, `"-"`, `"+-"` | `limit`, `verified` |
| `series` | `expr`, `variables`, `bounds` `[x0]` (default 0), `order` = order of the remainder | `series`, `polynomial`, `verified` |
| `function_study` | `expr`, `variables` | `domain`, `zeros`, `y_intercept`, `derivative`, `critical_points`, `inflection_points`, `asymptotes`, `limits` |
| `simplify`, `factor`, `expand`, `partial_fractions` | `expr`, `variables` | `expression`, `verified` |
| `gradient`, `laplacian` | `expr`, `variables` | `gradient` / `laplacian` |
| `divergence`, `curl`, `jacobian` | `vector_field`, `variables`, `at` (also for `gradient`, `laplacian`, `hessian`) | `divergence` / `curl` / `jacobian` and `determinant`; with `at` `value` and, for a square `jacobian`, `determinant_value` |
| `hessian` | `expr`, `variables` | `hessian`, `critical_points` with type `minimum`, `maximum`, `saddle`, `degenerate` |
| `lagrange_optimize` | `expr` objective, `constraints` (equalities; inequalities with KKT, at most 4), `variables` | `candidates`, `maximum`, `minimum` |
| `ode` | `expr` (e.g. `"y'' + y = 0"`), `variables` `["y","x"]` (dependent, then independent), `ics`, `bounds` `[x0, x1]` for the numerical case | `solution`, `method` (`symbolic` or `numeric`), `verified`; numerical: `x`, `y` |
| `laplace` | `expr` f(t), `variables` `["t","s"]` | `transform`, `verified` |
| `inv_laplace` | `expr` F(s), `variables` `["s","t"]` | `transform`, `verified` |
| `fourier_fft` | `numeric_samples` (FFT; `bounds` `[sampling_frequency]` optional) or `expr`, `variables`, `bounds` `[-L, L]`, `order` = number of harmonics (symbolic series) | FFT: `frequencies`, `dft_modulus` (abs(X[k]) of the DFT sum), `magnitudes` (amplitudes of the sinusoids: abs(X[k]) times 2/N, 1/N for k = 0 and N/2), `phases`, `dominant_frequency`; series: `a0`, `an`, `bn`, `series` |
| `riccati_lqr` | `matrix_a`, `matrix_b`, `matrix_q`, `matrix_r`, `time` | `P`, `K`, `closed_loop_eigenvalues`, `residual_norm`, `verified` |
| `matrix` | `matrix_a`, `matrix_b` (for `solve`, `multiply`, `projection`), `matrix_op`; for `norm_p` the norm goes in `expr` (`"1"`, `"2"`, `"oo"`, `"fro"`) | depends on `matrix_op`: `value`, `matrix`, `pivots`, `L`/`U`/`P`, `Q`/`R`, `U`/`S`/`Vt`, `eigenvalues`, `eigenvectors`, `solution`; always `verified` |
| `optimize_num` | as `math_numeric.minimize`; `numeric_samples` = starting point | `x`, `fun`, `success`, `message` |
| `complex_ops` | `expr` with `I` | `rectangular`, `re`, `im`, `modulus`, `argument_rad`, `argument_deg`, `conjugate`, `polar` |
| `summation` | `expr` term, `variables` `["n"]`, `bounds` `[a, b]` (`b` can be `"oo"`) | `sum`, `numeric`, `verified` |
| `recurrence` | `expr` (e.g. `"a(n) = a(n-1) + a(n-2)"`), `variables` `["a","n"]`, `ics` | `solution`, `first_terms`, `verified` |
| `polynomial` | `expr` (two polynomials with `;` for `resultant` and `gcd`), `variables`, `poly_op` | `poly_op`, `value`, `verified` |
| `wavefunction` | `expr` = Psi (with `I`; `t` is the time), `variables` = space variables (at most 6); optional `bounds` `[[x, a, b], ...]` (constants), `momentum_space`, `potential_energy`, `masses` (one per variable) | `density`, `current` (one per variable), `masses` (with `masses`), `probability` (with `bounds`), `momentum_wavefunction` and `momentum_variables` (with `momentum_space`), `schrodinger` (`energy` and `eigenstate`, or `residual` and `satisfied` when `expr` has `t`), `verified` |
| `thermo_relations` | `expr` = a potential or an equation of state, `potential` = `U` (of `S`, `V`), `H` (of `S`, `p`), `A` (of `T`, `V`), `G` (of `T`, `p`), `S` (of `U`, `V`, `N`), `Omega` (grand potential of `T`, `V`, `mu`) or `eos` (`p` of `V`, `T`); optional `at` = numbers for the symbols | `potential`, `variables` (with `N` when U, H, A or G uses it, D117), `quantities` (expressions; with `mu_JT` for A, G, U and H since 4.32.0), `relations` (`relation`, `lhs`, `rhs`, `holds`; `holds` null when a side is not finite, D117), `values` (with `at`), `verified` |
| `lagrangian` | `expr` = L, or `kinetic_energy` (and `potential_energy`) for L = T - V, with `x'` for dx/dt; `variables` = generalized coordinates (at most 6, functions of `t`); optional `domain` (`real` or `positive` constants), `path` = {coordinate: expression of `t`} with `bounds` `[t1, t2]` | `coordinates`, `lagrangian`, `momenta` (`p_x`, ...), `equations` (Euler-Lagrange with `x''` for the acceleration, each `... = 0`), `energy_function`, `hamiltonian` (or null), `hamilton_equations` (`x'` and `p_x'`, or null), `cyclic_coordinates`, `energy_conserved`, `action` (`value`, `stationary`, `residuals`; with `path`), `verified` |
| `central_force` | `orbit` = r(theta), or `force` = F(r) (negative = attractive) with optional `ics` for u = 1/r (e.g. `{"u(0)": 0.5, "u'(0)": 0}`); `mu` = (reduced) mass, `l` = angular momentum, other names positive constants | with `orbit`: `orbit`, `u`, `binet_equation`, `force_theta`, `force` (F(r) or null); with `force`: `force`, `binet_equation`, `u`, `orbit`; `verified` |
| `born_scattering` | `potential_energy` = V(r), r the distance, every other name a positive constant (`q`, `k`, `theta`, `mu`, `hbar` are names of the result); optional `at` = numbers > 0 for every constant, `mu`, `hbar` and `q`, or `k` and `theta` (radians, 0 < theta <= pi) | without `at`: `potential`, `amplitude` = f(q), `dsigma_dOmega` = abs(f)^2, `amplitude_theta`, `dsigma_dOmega_theta` (q = 2 k sin(theta/2)), `regularized`, `verified`; with `at`: `potential`, `regularized`, `values` (`q`, `f`, `dsigma_dOmega`) |

`thermo_relations` (D98, spec 4.14.0): the natural variables keep their names (`T`, `V`, `p` and `N` positive, `S`, `U` and `mu` real); every other name in `expr` is a constant. From `A(T, V)`: S = -dA/dT, p = -dA/dV, U = A + T S, H = U + p V, G = A + p V, C_V = T (dS/dT)_V, kappa_T = -1 / (V (dp/dV)_T), alpha = kappa_T (dp/dT)_V, C_p = C_V + T V alpha^2 / kappa_T. From `G(T, p)`: S = -dG/dT, V = dG/dp, H = G + T S, U = H - p V, A = G - p V, C_p = T (dS/dT)_p. From `U(S, V)`: T = dU/dS, p = -dU/dV, C_V = T / (dT/dS)_V. From `H(S, p)`: T = dH/dS, V = dH/dp, C_p = T / (dT/dS)_p. From `S(U, V, N)`: 1/T = dS/dU, p/T = dS/dV, -mu/T = dS/dN. From `Omega(T, V, mu)`: S = -dOmega/dT, p = -dOmega/dV, N = -dOmega/dmu, U = Omega + T S + mu N, A = Omega + mu N, G = A + p V. With `N` in U, H, A or G also mu = d(potential)/dN; D117: `N` is then listed in `variables`, and the relations include the Maxwell relations with N of the page "Maxwell relations" (section "General Maxwell relationships"): d/dN of the conjugate of each natural variable equals d(mu)/d(that variable), e.g. (dV/dN)_S,p = (dmu/dp)_S,N for H and -(dS/dN)_T,p = (dmu/dT)_p,N for G (before, the only relation compared d(potential)/dN with itself). From A, G, U and H also the Joule-Thomson coefficient mu_JT = (dT/dp)_H (D116, page "Joule-Thomson effect"): V (alpha T - 1) / C_p from A, (T (dV/dT)_p - V) / C_p from G, (dT/dp)_S - (dT/dS)_p V / T from H, the Jacobian d(T, H)/d(p, H) from U; its relation is mu_JT = -(dH/dp)_T / C_p (A, G) or (T (dV/dT)_p - V) / C_p (U, H), computed by the other route. From `eos`: (dp/dT)_V, (dp/dV)_T, (dS/dV)_T = (dp/dT)_V, (dU/dV)_T = T (dp/dT)_V - p, kappa_T, alpha and C_p - C_V = -T (dp/dT)_V^2 / (dp/dV)_T. `relations` are the Maxwell relations and the Gibbs-Helmholtz and related identities of the page, each computed by two routes and compared exactly; `verified` is true when they all hold and the first derivatives agree with a 40-digit numerical derivative. D117: a quantity with a division by zero (C_p = 0 or (dp/dV)_T = 0, as in an expression without heat capacity) is left out of `quantities` with a warning; a relation with a side that is not finite has `holds` null, with a warning; `verified` then needs at least one relation checked and all the checked ones true. The heat capacities, (dp/dV)_T, (dV/dp)_T and the Jacobians are simplified before they divide: a zero that SymPy sees only after simplify (C_p of G = N T log p - c T (atan(T) + atan(1/T))) gave 0 / C_p = 0 before. SymPy takes x / zoo as 0: with an infinite heat capacity the relation (dT/dS) = T / C is 0 = 0, the limit. An expression with oo, zoo or nan is refused (`INVALID_ARGUMENT`): SymPy absorbs the finite terms, -N T log V + oo V gave p = 0. An expression that uses a name the operation computes (for example `p` in A) is INVALID_ARGUMENT.

`wavefunction` (D99, spec 4.15.0): the space variables and `t` are real; every other name (`hbar`, `m`, `a`, `L`, `w`, ...) is a positive constant, so a negative one is written with its sign. rho = Psi* Psi, j = (hbar / m) Im(Psi* grad Psi), probability = integral of rho over the box of `bounds`, Phi(p) = (2 pi hbar)^(-d/2) integral exp(-i p.r / hbar) Psi d^d r with momenta `p_x`, ..., and H Psi = -(hbar^2 / 2 m) laplacian Psi + V Psi: without `t` the energy is H Psi / Psi (an eigenstate when it does not depend on the space variables), with `t` the residual is i hbar dPsi/dt - H Psi. `verified`: rho and j agree with mpmath values and derivatives at 3 points, the probability with a numerical integral (mpmath in 1D, a 48-point Gauss-Legendre grid per dimension up to 3 dimensions; beyond, not verified, with a warning), Phi with mpmath.quad at one momentum (1D). With `masses` (D118, spec 4.34.0) each space variable has its own mass, an expression of positive constants (e.g. `["m1", "m2"]`, or `["m1", "m1", "m1", "m2", "m2", "m2"]` for two particles in 3D): j_n = (hbar / m_n) Im(Psi* dPsi/dx_n) and H Psi = -(hbar^2 / 2) sum_n (1 / m_n) d2Psi/dx_n^2 + V Psi (page "Schroedinger equation", the multi-particle form), and the check of j uses hbar / m_n. A list of another length, a mass with a space variable or `t`, or a mass that SymPy cannot prove positive is an `INVALID_ARGUMENT`. Without `masses` every variable has the mass m, as before.

`lagrangian` and `central_force` (D102, spec 4.18.0): in `lagrangian` the coordinates and `t` are real and the other names are constants, real or (with `domain` = `positive`) positive. The equations are d/dt(dL/dq') - dL/dq = 0 written with `x'` and `x''`, so they can be passed to `math_solve.ode`; H(q, p) comes from solving p = dL/dq' for the velocities, so it is null with a warning when L is singular (the matrix of the second derivatives of L in the velocities has determinant 0) or when the velocities are not one function of the momenta. `verified`: the equations agree with `sympy.calculus.euler.euler_equations`, dL/dq' and dL/dq with mpmath derivatives at 3 points, H(q, p(q, q')) = h and dH/dp = q' (also numerically, at points where L is real, so a relativistic L with |q'| < c passes), and the action with mpmath quad (constants 7/5, 8/5, ...). In `central_force` u = 1/r and ' = d/dtheta: from an orbit F(theta) = -l^2 u^2 (u'' + u) / mu, written as F(r) when the orbit can be solved for theta (null for a circle, where the orbit does not fix F); from a force the Binet equation is solved with dsolve only when it is linear in u (F = a/r^2 + b/r^3), otherwise a MATH_ERROR names the equation for `math_solve.ode`. `verified`: Newton's radial equation mu (r'' - r theta'^2) = F with theta' = l / (mu r^2), and checkodesol for the orbit from a force. Results of `lagrangian` are simplified with `simplify` up to 100 operations and with `cancel` and `factor_terms` above (the double pendulum: 2.34 s instead of 12.08 s, over the 5 s limit).

`born_scattering` (D105, spec 4.21.0): the first Born approximation f(q) = -(2 mu / hbar^2) (1/q) integral_0^oo r sin(q r) V(r) dr, dsigma/dOmega = |f|^2, q = |k - k'| = 2 k sin(theta/2). The integral must converge: r^3 V(r) -> 0 for r -> 0 and r V(r) -> L finite for r -> oo, otherwise MATH_ERROR. A Coulomb tail L / r (L not 0) is taken apart: its part gives L / q, the limit epsilon -> 0+ of the integral with exp(-epsilon*r) (a screened potential), with a warning and `regularized` = true; so V = alpha / r gives the Rutherford cross section of `eng_calc.nuclear_scattering`. The closed form comes from SymPy with the Meijer G method only (`meijerg=True`): on 15 potentials it gave the same results as the default strategy in the same time, and it gives up on Woods-Saxon in 0.10 s instead of more than 12 s; no closed form is a MATH_ERROR that points to `at`. A closed form with a Piecewise (-V0 a^2 sin(r/a) / r^2 gives atanh(a q) or atanh(1 / (a q))) is not simplified (`simplify` took 18.7 s there) and the parser does not read it back. `verified`: the closed form against the numerical integral, constants 7/5, 8/5, ... in name order, q = 3/2 and 7/3, relative 1e-12. With `at` only the numerical integral is computed, for any V(r): mpmath.quad on each interval between the steps of a Heaviside or a Piecewise (there the step is a constant), then mpmath.quadosc with period 2 pi / q, 20 digits; V must be real there.

Coordinates of `multi_integrate` (ISO 80000-2): `polar` and `cylindrical` add the factor `r`;
`spherical` adds `r**2*sin(theta)` with `theta` the polar angle from +z and `phi` the azimuth. The names `r`,
`theta`, `phi` must appear in `bounds`.

Matrices: exact calculation with SymPy if all elements are exact and the matrix has at most 10
rows; otherwise floating-point NumPy, with a warning.

---

## 5. `number_theory`

Exact integers of any size within the limit of 10,000 digits. Large integers can be
passed as a string (`"123456789012345678901234567890"`).

| Operation | Fields | Keys of `result` |
|---|---|---|
| `is_prime` | `n` | `is_prime` |
| `factorint` | `n` | `factors` (prime→exponent, string keys), `factorization` |
| `divisors` | `n`, `limit` | `divisors`, `count`, `sum`, `truncated` |
| `totient`, `mobius` | `n` | `value` |
| `next_prime`, `prev_prime`, `nth_prime`, `prime_pi` | `n` | `value` |
| `primerange` | `n` (start), `m` (end, excluded), `limit` | `primes`, `count`, `truncated` |
| `gcd`, `lcm` | `values` or `n`, `m` | `value` |
| `gcd_ext` | `n`, `m` | `gcd`, `x`, `y` (Bézout: `n*x + m*y = gcd`) |
| `mod_pow` | `n` base, `k` exponent, `m` modulus | `value` |
| `mod_inv` | `n`, `m` | `value` |
| `sqrt_mod` | `n`, `m` | `roots` |
| `discrete_log` | `n` value, `k` base, `m` modulus | `value` |
| `primitive_root`, `multiplicative_order` | `n` (order: `n`, `m`) | `value` |
| `legendre`, `jacobi` | `n`, `m` | `value` |
| `crt` | `values` (remainders), `moduli` | `value`, `modulus` |
| `diophantine` | `expr`, `variables` | `solutions` (parametric forms) |
| `continued_fraction` | `expr` or `n`, `m` (`n/m`), `limit` | `terms`, `periodic`, `convergents` |
| `partitions` | `n` | `value` |
| `digits` | `n`, `k` base (default 10) | `digits`, `digit_sum`, `count` |

---

## 6. `math_numeric`

| Operation | Fields | Keys of `result` |
|---|---|---|
| `evalf` | `expr`, `digits` | `value` (string with `digits` significant digits) |
| `nsum` | `expr`, `variables` `["n"]`, `bounds` `[a, b]` (`"oo"` allowed), `digits` | `value` |
| `quad` | `expr`, `variables`, `bounds` `[a, b]` or `[[x,a,b],[y,c,d]]` (the first bound is the innermost integral), `digits`. With 3 or more variables and `digits` <= 15 the integral is nested QUADPACK (scipy nquad) in double precision, with a warning; the first QUADPACK warning is a `MATH_ERROR` (D121). With more digits, or 1 or 2 variables, nested mpmath `quad` | `value`, `error_estimate` |
| `root` | `expr` (equations with `;`), `variables`, `x0` or `bounds` `[lo, hi]` for `brentq` | `x`, `residual` |
| `minimize` | `expr`, `variables`, `x0`, `bounds`, `constraints`, `method`, `direction` | `x`, `fun`, `success`, `message` |
| `linprog` | `expr` linear objective, linear `constraints`, `variables`, `bounds`, `direction`, `integer` | `x`, `fun`, `success`, `status` |
| `ode_ivp` | `expr` right-hand sides `"y2; -y1"`, `variables` `["t","y1","y2"]`, `x0` initial state, `bounds` `[t0, t1]`, `method`, `samples`, `events` (section 6.1) | `t`, `y`, `final`; with `events` also `t_end`, `t_events`, `y_events`, `stopped_by` |
| `polyroots` | `expr`, `variables`, `digits` | `roots` (complex strings) |
| `identify` | `expr` (numeric value), `digits` | `candidates` (closed forms), `nsimplify` |
| `curve_fit` | `expr` model, `variables` `["x"]` (the other letters are the parameters), `data_x`, `data_y`, `x0` | `params`, `r_squared`, `residuals` |
| `plot` | `expr` (up to 5 functions with `;`), `variables`, `bounds` `[a, b]`, `y_bounds`, `samples`, `digits` (section 6.2) | `svg`, `columns`, `table`, `x_range`, `y_range`, `breaks`, `points` |

`method = "auto"`: `SLSQP` with constraints, `BFGS` without; `RK45` for `ode_ivp`. `ode_ivp` tolerances:
`rtol = 1e-10`, `atol = 1e-12`.

### 6.1 `ode_ivp` events (D41)

Field `events`: list of at most 10 objects `{"expr", "direction", "terminal"}`.

- `expr`: expression in the variables of `variables`; the event fires when it is zero.
- `direction`: `both` (default), `rising` (from negative to positive), `falling` (from positive to
  negative).
- `terminal`: `true` (default) stops the integration at the first zero; `false` only records the
  zeros.
- **A zero exactly at t0 does not count**: the sign just after t0 is obtained from the derivatives
  along the motion (up to the third). So a projectile that starts from the ground (`y = 0`) does not stop
  immediately, even with `direction: "both"`.

With `events` the result also has `t_end` (instant of the stop, or `t1`), `t_events` and
`y_events` (one list per event, at most 1,000 zeros each), `stopped_by` (index of the
event that stopped it, `null` if none). `t` and `y` are `samples` points on `[t0, t_end]`;
`final` is the state at `t_end`. If no terminal event fires before `t1` there is a warning.
Without `events` the result does not change.

Real example (projectile with quadratic air drag, non-terminal apex, stop at the
ground):

```json
{"operation": "ode_ivp", "expr": "vx; vy; -0.01*vx*sqrt(vx**2 + vy**2); -9.80665 - 0.01*vy*sqrt(vx**2 + vy**2)", "variables": ["t", "x", "y", "vx", "vy"], "x0": [0, 0, 21.2132, 21.2132], "bounds": [0, 20], "samples": 3, "events": [{"expr": "vy", "direction": "falling", "terminal": false}, {"expr": "y", "direction": "falling"}]}
```

Result:

```json
{"t": [0.0, 1.8621391019813303, 3.7242782039626605], "y": [[0.0, 32.16552384703345, 55.79402462604384], [0.0, 17.0638469353124, 3.1086244689504383e-15], [21.2132, 14.57969463085615, 10.777223406224802], [21.2132, -1.009460177322496, -16.37244033427797]], "final": [55.79402462604384, 3.1086244689504383e-15, 10.777223406224802, -16.37244033427797], "method": "RK45", "nfev": 314, "t_end": 3.7242782039626605, "t_events": [[1.7584176223552397], [3.7242782039626605]], "y_events": [[[30.641731688073737, 17.116330511736557, 14.803738895279142, 5.551115123125783e-16]], [[55.79402462604384, 3.1086244689504383e-15, 10.777223406224802, -16.37244033427797]]], "stopped_by": 1}
```

---

### 6.2 `plot` (D111)

Function plots as an SVG written by the server (no plotting library), with a table of points.

Fields:

- `expr`: 1 to 5 functions of one variable separated by `;`. `y = f(x)` plots `f(x)` with the label
  `y = f(x)`; any other equation `a = b` plots `a - b`.
- `variables`: optional, one name; otherwise the only free symbol, or `x` for constants.
- `bounds`: `[a, b]`, finite, `a < b`; numbers or expressions such as `"2*pi"`.
- `y_bounds`: optional window `[low, high]`.
- `samples`: rows of the table (default 11); `digits`: significant digits of the table (at most 17: the
  values are double precision).

Result:

- `svg`: 640 px wide, legend on top, ticks 1-2-5, dashed vertical lines at the asymptotes, one `path` per
  curve (class `curve c0`, `curve c1`, ...), colour-blind safe colours and a dash pattern per curve.
- `columns` (`[variable, label 1, ...]`) and `table` (`samples` evenly spaced rows `[x, y1, ...]`, `null`
  where a function has no real value).
- `x_range`, `y_range` (the window), `points` (samples per curve).
- `breaks`: list of `{curve, x, kind, left, right}`; `kind` is `jump`, `asymptote`, `hole`, `domain_edge`
  or `oscillation`; `left` and `right` are the one-sided limits for `jump` and `hole`, otherwise `null`.

Sampling, for each curve:

1. a grid of 513 points, evaluated coarse to fine (a time limit still leaves an even grid);
2. a segment is halved while its midpoint is more than 0.4 px from the chord (at most 12 halvings and
   10,000 evaluations per curve); every tested midpoint stays as a point, so a drawn segment is half of
   an accepted one;
3. breaks: bisection inside the segments still unresolved (jumps, poles with a sign change, oscillation),
   bisection toward each undefined point (domain edges, holes, poles where the function is undefined) and
   golden-section search of |f| around spikes (poles that keep their sign); 60 steps each, at most 50
   searches of each kind per curve. A search decides from the last third of its values: |f| that keeps
   growing is an asymptote, values that stay within 1% of the window height have a limit, anything else is
   an oscillation;
4. drawing: clipping to the window, at most 2 points per pixel column, Ramer-Douglas-Peucker at 0.25 px.

Window without `y_bounds`: the full range of the sampled values plus 5%. Only when an asymptote is found and
the grid values span more than 10 times their 5%-95% quantile range, the window is that quantile range
plus 25% (warning: values cut) and the curves are sampled again in it. So a narrow peak is never cut.
The second pass also matters for the breaks, whose thresholds follow the window height: for
`sin(1/x) + 1/(x - 0.5)` the first window (-281 to 283) turned the oscillation at 0 into a jump.

Limits: at most 5 functions (`LIMIT_EXCEEDED`); the sampling stops at 2.5 s with a warning, so the call
stays within the 10 s timeout (one `besselj` point takes 0.82-2.11 ms); the grid and the refinement stop
at 70% of it, so the break searches always run, and each x is evaluated once (the second pass reuses
the values); SVG at most 120,000 characters
(`LIMIT_EXCEEDED`); no real value on the interval: `MATH_ERROR`; one curve without real values: warning.

## 7. `math_verify`

| Operation | Fields | Keys of `result` |
|---|---|---|
| `equivalent` | `expr`, `expected`, `variables`, `samples`, `tolerance`, `domain` | `equivalent`, `method` (`symbolic` or `numeric`), `counterexample` |
| `check_solution` | `expr` (equations with `;`), `solution` | `valid`, `residuals` |
| `check_derivative` | `expr` f, `expected` f', `variables` | `valid`, `difference` |
| `check_antiderivative` | `expr` F, `expected` f, `variables` | `valid`, `difference` |
| `check_numeric` | `expr` (exact expression), `expected` (stated value), `tolerance` (relative) | `valid`, `exact_value`, `relative_error` |
| `check_inequality` | `expr` inequality, `variables`, `samples`, `domain` | `holds_on_samples`, `counterexample` |
| `check_units` | `expr` formula or equation, `units` (unit of each variable), `expected` optional (section 7.1) | `consistent`, `dimension`, `si_unit`, `scale_to_si`, `problems`, `scale_ratio`, `expected_ok` |

`check_solution` (D101): while the equations are read, each name of `solution` stands for its value, so
`diff(y, x)` acts on the claimed function. `{"expr": "diff(y, x) - y = 0", "solution": {"y": "exp(x)"}}` is
valid; with `{"y": "x**2"}` it is not (residual `x*(2 - x)`). A residual left only in the solution's own
variables (x, t, its parameters) that is not zero makes `valid` false; zero means that SymPy simplifies it
to 0 or that it vanishes on 3 fixed points (relative 1e-20, D90). A name the residual needs and the
solution does not give is an `INVALID_ARGUMENT` error, and so is a value that uses another name of the
solution. A value that makes an equation undefined (1/x at x = 0) gives `valid` false with the residual
`zoo`. Before D101 the derivative was taken on the bare symbol (0), so any function passed the wave equation.

`equivalent` with `method = "numeric"` and `check_inequality` **are not proofs**: they say that
no counterexample was found on `samples` random points (fixed seed, repeatable result).

### 7.1 Unit check: `check_units` (D42)

The model uses it when it writes a formula of its own (outside `eng_calc`): it says whether the dimensions are consistent.

- `expr`: formula or equation (`=`, also `<`, `<=`); the two sides must have the same
  dimension.
- `units`: unit of **every** variable, for example `{"rho": "kg/m^3", "Cd": "1"}`. Units of
  `sympy.physics.units` looked up by name (274 on 2026-11-24), plus the SI prefixes (`kN`, `MPa`,
  `mA`, `uF`), attached exponents (`m2`, `kg/m3`) and the aliases `min`, `rpm`, `rev`, `degC`,
  `degF`, `Nm`, `cP`, `cSt`, `Wh`, `Ohm`. `"C"` is the **coulomb**: for degrees Celsius use `degC`
  (warning if `C` appears). Hand-written parser: no `eval`.
- `expected` (optional): expected unit of the expression; the result says `expected_ok`.

Rules: sums, `Min`, `Max` and comparisons need terms of the same dimension; the arguments
of `sin`, `exp`, `log` and the other functions must be pure numbers (radians included);
a non-numeric exponent is allowed only on a dimensionless base. Equal dimensions with
different units (km/h against m/s, degrees inside `sin`) give a **warning**, not an error.

Result: `consistent`, `dimension` (exponents of the SI base quantities), `si_unit`
(`kg*m/s^2`), `scale_to_si`, `problems`; for an equation also `lhs_dimension`,
`rhs_dimension`, `lhs_si_unit`, `rhs_si_unit`, `scale_ratio` (the value in SI of the right-hand side
relative to the left; `null` if the dimensions differ).

Real examples:

```json
{"operation": "check_units", "expr": "F = 0.5*rho*v**2*Cd*A", "units": {"F": "N", "rho": "kg/m^3", "v": "m/s", "Cd": "1", "A": "m^2"}}
{"consistent": true, "dimension": {"mass": 1, "length": 1, "time": -2}, "si_unit": "kg*m/s^2", "scale_to_si": 1.0, "problems": [], "lhs_dimension": {"mass": 1, "length": 1, "time": -2}, "rhs_dimension": {"mass": 1, "length": 1, "time": -2}, "lhs_si_unit": "kg*m/s^2", "rhs_si_unit": "kg*m/s^2", "scale_ratio": 1.0}
```

```json
{"operation": "check_units", "expr": "F = rho*v*A", "units": {"F": "N", "rho": "kg/m^3", "v": "m/s", "A": "m^2"}}
{"consistent": false, "dimension": null, "si_unit": null, "scale_to_si": null, "problems": ["the two sides have different dimensions: kg*m/s^2 and kg/s"], "lhs_dimension": {"mass": 1, "length": 1, "time": -2}, "rhs_dimension": {"mass": 1, "time": -1}, "lhs_si_unit": "kg*m/s^2", "rhs_si_unit": "kg/s", "scale_ratio": null}
```

```json
{"operation": "check_units", "expr": "v = d/t", "units": {"v": "km/h", "d": "m", "t": "s"}}
{"consistent": true, "dimension": {"length": 1, "time": -1}, "si_unit": "m/s", "scale_to_si": 0.277777777777778, "problems": [], "lhs_dimension": {"length": 1, "time": -1}, "rhs_dimension": {"length": 1, "time": -1}, "lhs_si_unit": "m/s", "rhs_si_unit": "m/s", "scale_ratio": 3.6}
```

Warning of the last example: Same dimensions but different units: in SI the right-hand side is 3.6 times the left one; convert the units before using the formula.

---

## 8. `python_sandbox` (D13)

Our own interpreter of a subset of Python. **No `exec`**: the code is read with
`ast.parse` and every node is executed by the interpreter.

| Allowed | Forbidden |
|---|---|
| assignments, `if`, `for`, `while`, `break`, `continue`, `def` (with decorators `lru_cache`/`cache`), `lambda`, `return`, comprehensions, f-strings, `try`/`except`, `assert`, `del`, `global` inside a function (D38) | `class`, `with`, `yield`, `async`, `nonlocal`, `match`, attribute assignment; `global` of names with `__` or of forbidden names |
| `import`, `from ... import` and `from ... import *` (D38: only the public names that pass the same checks) of the modules: `math`, `cmath`, `fractions`, `decimal`, `itertools`, `functools`, `collections`, `statistics`, `random` (fixed seed 0), `heapq`, `bisect`, `sympy`, `numpy`, `scipy` (calculation submodules), `mpmath`; `time` only for the clocks (`time`, `perf_counter`, `monotonic`, `process_time`, `localtime`, `gmtime`, `strftime` and similar, D40); `datetime` (`date`, `datetime`, `time`, `timedelta`, `timezone`, `tzinfo`, `MINYEAR`, `MAXYEAR`, `UTC`, D40); `vars` as a variable name or argument (D40) | any other module; `time.sleep`; `open`, `eval`, `exec`, `compile`, `getattr`, `setattr`, `type`, `vars()` as a builtin, `globals`, `input` |
| `sympy.S` with constants (`S.Reals`, `S.Half`) and numbers (`S(1)`); `nsimplify` of numbers (D38: the form found by `mpmath.identify` is read by the AST parser) | `S('text')`, `nsimplify('text')`, changes to `S` |
| attributes without a leading `_` | attributes that start with `_`; names with `__`; blacklisted attributes (`format`, `format_map`, `ctypes`, `tofile`, `load`, `save`, `lambdify`, `sympify`, `parse_expr`, `preview`, `plot` and others, list in the code) |

`result`: `stdout` (printed text), `value` (representation of the last expression, or `null`),
`truncated` (boolean). Program errors: `ok: false`, `code = MATH_ERROR` with the exception type
and line.

---

## 9. `lean_check` (D16, D17)

Checks Lean 4 code with Mathlib. If the code contains no `import`, the server adds
`import Mathlib`. Lean and Mathlib live inside the repo in folders excluded from git; the path of the
Lean project can be changed with the variable `OCE_MATH_LEAN_PROJECT`.

`result`: `valid`, `errors`, `warnings`, `has_sorry`, `axioms`, `messages`, `elapsed_s`. Lean
missing: `ok: false`, `code = UNAVAILABLE`.

`valid` is true only if: Lean finishes without errors; the axiom check ran; the axioms
used by the declarations of the code are only `propext`, `Classical.choice`, `Quot.sound`
(plus `sorryAx` if `allow_sorry` is `true`). `axioms` is the sorted list of the axioms used, `null`
if the check did not run (for example a comment left open at the end).

**Security (D36).** Lean runs code while it compiles. Before calling Lean the server rejects with
`FORBIDDEN`:

- commands that run code: `#eval`, `run_cmd`, `run_tac`, `elab`, `macro`, `syntax`,
  `initialize`, `simproc` and the commands `register_*`, `declare_*`; among the commands with `#` only
  `#check`, `#check_failure`, `#print`, `#reduce`, `#synth`, `#simp`, `#norm_num`, `#guard_msgs` are allowed;
- new axioms and proofs entrusted to the compiler: `axiom`, `unsafe`, `implemented_by`, `extern`,
  `native_decide`, `decide +native`, `bv_decide`, `Lean.ofReduceBool`, hand-written `sorryAx`;
- attributes outside an allowed list (`simp`, `ext`, `instance`, `reducible`, `norm_cast`,
  `gcongr` and similar), `set_option` other than `maxHeartbeats`, `maxRecDepth`, `synthInstance.*`,
  `pp.*`, `linter.*`, `trace.*`, `autoImplicit`; `import` of modules outside `Mathlib`;
- `polyrith` (calls a network service).

The filter works on the whole text, comments included. At timeout the server kills the whole tree of
Lean processes.

**Lean REPL (D103).** Code without its own `import` is checked in a persistent
[Lean REPL](https://github.com/leanprover-community/repl) (tag of the pinned Lean version, built by
`--install-lean` next to the elan folder, or in `OCE_MATH_LEAN_REPL_DIR`). The REPL loads Mathlib
once (`import Mathlib` gives environment 0) and every check is a command on environment 0, so a
declaration of one check is not visible in the next one. The axiom trailer and the result fields are
the same as with `lake env lean`; error lines are those of the code sent (no `import` line added).
Limits: 300 s to load Mathlib (`TIMEOUT` naming Mathlib), 60 s per check (`TIMEOUT`; the REPL is
killed and starts again at the next check), restart every 1,000 checks (every environment stays in
memory, about +0.24 MB per check) and after a crash. One check at a time: concurrent calls wait for
the REPL. The `lake env lean` path is used for code with `import` lines, when the REPL is missing,
when `OCE_MATH_LEAN_REPL=0`, and (with a warning) when the REPL cannot start or refuses a command.
`OCE_MATH_LEAN_REPL=warm` loads Mathlib when the server starts; otherwise at the first check.
Measured on 2026-11-26: first check 16.49 s, the next 40 checks 0.039-0.076 s (median 0.049 s),
`lake env lean` 15.46 s for every check; memory of the REPL 3,147 MB in use after the first check.

---

## 10. `date_calc`

Default time zone `Europe/Rome`. Input dates are ISO (`2026-11-23`, `2026-11-23T10:30`) or
`dd/mm/yyyy`. Missing `ref_date` = today in the chosen time zone.

**National holidays** (D19): 1 January (New Year's Day), 6 January (Epiphany), Easter Sunday, Easter Monday,
25 April (Liberation Day), 1 May (Labour Day), 2 June (Republic Day), 15 August (Assumption Day), **4 October (St. Francis of Assisi) from 2026**, 1 November (All Saints' Day), 8 December (Immaculate Conception),
25 December (Christmas Day), 26 December (St. Stephen's Day). Easter with the Gauss algorithm in the anonymous Gregorian form
(Meeus/Jones/Butcher). Local patron saints are not included. **Business day** = Monday-Friday not a
holiday.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `now` | `timezone` | `datetime`, `date`, `time`, `weekday`, `utc_offset`, `is_dst` |
| `age` | `birth_date`, `ref_date` | `years`, `months`, `days`, `total_days`, `birthday_passed_this_year`, `next_birthday`, `days_to_next_birthday`. People born on 29 February: in non-leap years the birthday is 28 February, with a warning |
| `weekday` | `date` | `weekday` (English day name), `iso_week`, `day_of_year`, `is_holiday`, `holiday_name`, `is_business_day` |
| `diff` | `date`, `end_date` | `days` (`end - date`), `weeks`, `business_days` = business days `d` with `date < d <= end_date`, weekends and Italian holidays already excluded; `weekday_holidays_excluded` = the holidays from Monday to Friday left out |
| `add` | `date` + `years`, `months`, `weeks`, `days`, `hours`, `minutes`, `business_days` | `date`. End of month: 31 January + 1 month = 28 February (29 February in leap years). With `business_days: true` the `days` are business days |
| `resolve_relative` | `ref_date`, `target_weekday`, `which`, `nth`; or `days` with `business_days` | `date`. `next` = first after `ref_date` (excluded); `previous` = last before; `this_week` = that day in the ISO week of `ref_date`; `next_week` = in the following ISO week; `nth_next` = the `nth` after |
| `event_schedule` | `date` (local date and time), `duration_minutes`, `reminders_before` (`"48h"`, `"2d"`, `"3bd"`, `"30m"`), `timezone` | `start`, `end`, `reminders` in ISO with offset (`+01:00` CET, `+02:00` CEST). `h` and `m` = absolute time; `d` = same local time N days before; `bd` = N business days before. Non-existent time (March) moved forward with a warning; repeated time (October) = first occurrence with a warning |
| `invoice_due` | `date` (invoice date), `dffm_days`, `business_days` | `due_date`. DFFM rule: invoice date + `dffm_days` days, then the last day of that month. With `business_days: true` a due date on a holiday moves to the first business day after |
| `month_calendar` | `date` (`2026-12` or a date in the month) | `weeks` (Monday-Sunday rows), `holidays`, `business_days_count` |
| `holidays` | `date` (`2027` or a date in the year) | `holidays` (date and name), `easter`, `easter_monday` |
| `recurring` | `date` (first occurrence, with time), `days` or `weeks` or `months` or `years` (interval, only one different from 0), or `target_weekday` + `month_week` (monthly by weekday: `1` = first, `-1` = last); `count` or `end_date`; `timezone` | `occurrences` in ISO with offset. Monthly on day 29-31: in shorter months the last day of the month, with a warning. The local time stays the same even after the clock change |
| `convert_tz` | `date` (date and time in `timezone`), `to_timezone` | `source`, `target` in ISO with offset, `offset_difference_hours`. IANA time zones (`Europe/London`, `America/New_York`) |

Rules added (D24):

- `age` also gives `total_months` (completed months) and `total_weeks` (completed weeks), useful for
  small children.
- `diff` with dates and times also gives **real** `elapsed_hours` and `elapsed_minutes`: the night of the March
  clock change lasts 23 hours, the October one 25.
- `add` adds `days`, `weeks`, `months`, `years` on the **calendar** (same local time) and `hours`,
  `minutes` on **real time** (with the clock change the local time shifts), with a warning.

---

## 11. `geom3d_calc`

Angles in degrees, lengths in the user's unit (mm for CAD). Quaternions `[w, x, y, z]`.
Cylindrical coordinates `[r, theta_deg, z]`; spherical ISO 80000-2 `[r, theta_deg polar, phi_deg azimuth]`.

| Operation | Fields | Keys of `result` |
|---|---|---|
| `vec_ops` | `v1`, `v2` optional | `norm_v1`, `unit_v1`, and with `v2`: `dot`, `cross`, `norm_v2`, `sum`, `difference`, `projection_v1_on_v2` |
| `angle_between` | `v1`, `v2` | `angle_deg`, `angle_rad` |
| `rotate_point` | `v1` point; `axis` + `angles_deg[0]` (Rodrigues) or `angles_deg` `[a, b, c]` with `params.sequence` (default `"XYZ"`, fixed axes in the written order); `params.center` | `point`, `rotation_matrix` |
| `transform_4x4` | `angles_deg`, `translation`, or `params.matrices` to compose; `params.invert`; `v1` point to transform | `matrix`, `inverse`, `point` |
| `quat_euler` | `quat` or `angles_deg` (sequence `params.sequence`) | `quat`, `angles_deg`, `rotation_matrix` |
| `dh_kinematics` | `dh_table` rows `[a, alpha_deg, d, theta_deg]` (classic DH: Rz(theta) Tz(d) Tx(a) Rx(alpha)) | `matrix`, `position`, `frames` |
| `point_plane_distance` | `v1`, `plane_point`, `plane_normal` | `distance`, `signed_distance`, `foot` |
| `line_plane_intersect` | `v1` point of the line, `v2` direction, `plane_point`, `plane_normal` | `intersection` or `parallel`, `contained` |
| `point_line_distance` | `v1` point, `params.line_point`, `params.line_dir` | `distance`, `foot` |
| `coord_convert` | `v1`, `coord_from`, `coord_to` | `coords` |
| `pcd_holes` | `params.n`, `params.pcd_diameter`, `params.start_angle_deg` (0), `params.center` (`[0, 0]`), `params.clockwise` (`false`) | `holes` (list `[x, y]` to 6 decimals), `angle_step_deg` |
| `solid_properties` | `params.shape`: `cylinder` or `cone` (radius, height), `tube` (D, d, height), `box` (size [a, b, c]), `sphere` (radius), `flange` (D, d, thickness, n_holes, hole_d, pcd); `params.density` (kg/m³, optional) | `volume`, `surface_area`, `centroid`, `mass`, `inertia` (tensor at the centre of mass) |
| `section_properties` | `params.shape` (`rectangle`, `circle`, `hollow_circle`, `rect_tube`, `i_beam`, `t_section`, `c_section`), dimensions | `area`, `centroid`, `Ix`, `Iy`, `Wx`, `Wy`, `Ip`, `rx`, `ry` |

**Operations for 3D drawing (D22).** They are used to calculate before drawing with SolidCraft,
SolidWorks or CadQuery: sketch points, coordinates to pick faces and edges, expected volume and
bounding box after each step, to compare with the CAD measurement.

| Operation | `params` | Keys of `result` |
|---|---|---|
| `polygon_2d` | `points` `[[x, y], ...]` | `area`, `signed_area`, `perimeter`, `centroid`, `is_convex`, `orientation`, `Ix`, `Iy`, `Ixy` (at the centre of mass) |
| `circle_3pts` | `points` (3 points, 2D or 3D) | `center`, `radius`, `normal` (3D) |
| `arc_fillet` | `line1` `[[x, y], [x, y]]`, `line2`, `radius` | `center`, `tangent1`, `tangent2`, `start_angle_deg`, `end_angle_deg`, `arc_length` |
| `triangle_solve` | three values among `a`, `b`, `c` (sides) and `A`, `B`, `C` (angles in degrees) | sides, angles, `area`, `perimeter`, `circumradius`, `inradius`; ambiguous case: two solutions |
| `curve_points` | `curve` (`helix`, `involute`, `spline`, `parametric`, `arc`, `circle`, `ellipse`), curve parameters, `n` points | `points`, `length` |
| `intersect` | `a`, `b`: objects `{"type": "line"/"plane"/"sphere"/"cylinder", ...}` | `kind` (`point`, `points`, `line`, `circle`, `none`, `coincident`), geometry of the intersection, `closest_points` and `distance` for skew lines |
| `feature_points` | `shape` (`box`, `cylinder`), dimensions, `origin`, `rotation_deg` | `vertices`, `edge_midpoints`, `face_centers` with face name |
| `pattern` | `kind` (`linear`, `grid`, `circular`), `count`, `spacing` or `angle_deg`, `axis`, `origin` | `points` |
| `point_cloud` | 3D `points` | `bbox_min`, `bbox_max`, `size`, `center`, `centroid`, `hull_volume`, `hull_area` |
| `mesh_properties` | `vertices`, `faces` (triangles, indices from 0) | `volume`, `area`, `centroid`, `bbox_min`, `bbox_max`, `watertight`, `inertia` |
| `composite_properties` | `parts`: list of `{"shape", dimensions, "position", "op": "add"/"subtract"}`, `density` optional | `volume`, `centroid`, `bbox_min`, `bbox_max`, `mass`, `inertia` (tensor at the centre of mass); the `add` parts must not overlap and the `subtract` ones must lie inside an `add` (warning if it cannot be checked) |

The exact parameters of every curve and shape are in the tests and in the docstring of the code; from server
version 1.0.0 they will also be in this spec.

`solid_properties` has no materials database: the density is passed by hand. The densities
of common materials, with their sources, are in `eng_calc.material_lookup` (D44).

### Robotics operations (decision D124, drawer `robotics`, level 16)

Robot arms are described by Denavit-Hartenberg rows. Every input is in `params`.

- `robot`: `convention` (`classic`, default: Rz(theta) Tz(d) Tx(a) Rx(alpha), as `dh_kinematics`; or
  `modified`, Craig: Rx(alpha) Tx(a) Rz(theta) Tz(d)), `links` (1 to 32 objects), `tool` (`[x, y, z]`
  in the last frame), `gravity` (default `[0, 0, -9.80665]` m/s² in the base frame).
- A link: `a`, `alpha_deg`, `d`, `theta_deg` (offsets, default 0), `joint` (`revolute`, default, or
  `prismatic`), `limits` (`[min, max]`), and for `robot_dynamics` `mass` (kg), `com` (m, link frame) and
  `inertia` (3x3 kg m² about the centre of mass, link frame, symmetric).
- Joint values `q`, `qd`, `qdd`: degrees, deg/s, deg/s² for revolute joints, metres for prismatic ones.
  Results are in SI with radians: Jacobian columns per rad, torques in N m (forces in N).
- Results are rounded to 12 decimals, as every `geom3d_calc` result.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `robot_fk` | `params.robot`, `params.q` | `matrix`, `position`, `rotation_matrix`, `quat` `[w, x, y, z]`, `euler_zyx_deg` (intrinsic yaw, pitch, roll), `frames`, `frame_matrices`. A joint outside its limits gives a warning |
| `robot_jacobian` | `params.robot`, `params.q`, `params.qd`, `params.wrench` `[Fx, Fy, Fz, Mx, My, Mz]` | `jacobian` (6 x n geometric, base frame, linear rows first: revolute `[z x (p - o); z]`, prismatic `[z; 0]`), `singular_values`, `manipulability` (product of the singular values: sqrt(det(J Jᵀ)) when J can have full row rank, Yoshikawa), `manipulability_position` (the same on the 3 linear rows), `condition_number`, `singular` and `singular_position` (smallest singular value below 1e-9 times the largest), `twist` = J qd, `joint_torques` = Jᵀ wrench |
| `robot_ik` | `params.robot`, `params.target` (`[x, y, z]` or 4x4), `params.q0` (default zeros), `params.method` (`auto`, `closed_form`, `numeric`), `params.lambda` (0.01), `params.max_iter` (500) | `method`, `solutions`, `q` (closest to `q0`), `residual` (`position`, `orientation_rad`), `iterations`, `converged`. Closed form: planar 2R arm (elbow up and down) and planar 3R arm with a 4x4 target (classic DH, alpha = d = theta = 0, no tool). Numeric: damped least squares with lambda falling with the error, joint limits respected, 5 fixed starts from `q0`; position and orientation error below 1e-10 or MATH_ERROR. A target out of reach is a MATH_ERROR with the reach |
| `robot_dynamics` | `params.robot` with `mass`, `com`, `inertia`; `params.q`, `params.qd`, `params.qdd` | `torques` (recursive Newton-Euler, base frame), `mass_matrix` M(q) (unit accelerations, no speed, no gravity), `gravity_torques` g(q), `coriolis_torques` c(q, qd); tau = M qdd + c + g |
| `trajectory` | `params.profile` (`cubic`, `quintic`, `trapezoid`, `cartesian_line`), `params.q0`, `params.q1` (numbers or lists), `params.t_f` (s), `params.v0`, `params.v1`, `params.a0`, `params.a1`, `params.v_max`, `params.a_max`, `params.T0`, `params.T1` (4x4), `params.n_points` (11, at most 1000) | `t` and the samples `position`, `velocity`, `acceleration`; cubic and quintic: `coefficients` `[a0 ... a5]` from the boundary conditions. Trapezoid with `t_f` and `v_max`: blend time t_acc = (v t_f - D) / v, needs D / t_f < v <= 2 D / t_f (else MATH_ERROR); without `t_f` (one joint): minimum time with `v_max` and `a_max`, `triangular` when the peak speed stays below `v_max`; keys `t_f`, `t_acc`, `v_peak`, `triangular`. `cartesian_line`: straight line from T0 to T1 with quintic time scaling `s` and orientation by SLERP; keys `t`, `s`, `position`, `quat` |
| `mobile_robot` | `params.model` (`differential`), `params.wheel_radius`, `params.track` (m), `params.mode`: `forward` (`params.omega_left`, `params.omega_right`, rad/s), `inverse` (`params.v` m/s, `params.omega` rad/s), `odometry` (`params.pose` `[x, y, theta_deg]`, `params.steps` list of `[omega_left, omega_right, dt]`, at most 10,000) | forward: `v` = r (wr + wl) / 2, `omega` = r (wr - wl) / track, `turning_radius` (null on a straight line); inverse: `omega_left`, `omega_right`; odometry: `pose`, `path`, `distance` with exact arc integration of every step |

Sources: J. J. Craig, Introduction to Robotics (modified DH, Newton-Euler); M. W. Spong, S. Hutchinson,
M. Vidyasagar, Robot Modeling and Control (classic DH, Jacobian, two-link planar dynamics); B. Siciliano
et al., Robotics: Modelling, Planning and Control (trajectories, damped least squares); T. Yoshikawa,
Manipulability of Robotic Mechanisms (1985); R. Siegwart, I. Nourbakhsh, D. Scaramuzza, Introduction to
Autonomous Mobile Robots (differential drive). Out of scope: robot description files (URDF),
simulation, collisions, ROS.

### CNC operations (decision D125, drawer `cnc`, level 17)

Geometry and tooling of CNC machining. Every input is in `params`. Lengths are in the unit of the
program (mm for CNC; the result keeps the same unit), angles in degrees. Cutting data (speed, feed,
material removal, power) stay in `eng_calc.cnc_machining`. Results are rounded to 12 decimals.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `tool_life` | `params.mode`: `life` (`C`, `n`, `Vc` m/min), `speed` (`C`, `n`, `T` min), `economic` (`C`, `n`, `tool_change_time` min, `tool_cost`, `machine_rate` per min) | Taylor Vc T^n = C, 0 < n < 1. life: `T`; speed: `Vc`; economic: `T_min_cost` = (1/n - 1)(t_change + tool_cost / machine_rate), `Vc_min_cost`, `T_max_production` = (1/n - 1) t_change, `Vc_max_production` |
| `surface_finish` | `params.mode`: `turning` (`f` feed per rev, `r_nose`), `scallop` (`R` ball radius, `stepover` or `h`), `chip_thinning` (`D`, `ae`, `fz` or `h_target`) | turning: `Rt` = r - sqrt(r² - f²/4), `Rt_approx` = f²/(8 r), `Ra` of the circular profile (closed form), `Ra_approx` = f²/(32 r) (textbook value; the exact small-feed limit is f²/(18 sqrt(3) r), about 2.6% higher); scallop: `h`, `stepover`; chip_thinning: `engagement_deg` (cos phi = 1 - 2 ae / D), `h_max` = fz sin(phi) for ae < D/2 (fz otherwise), `fz_adjusted` = h_target / sin(phi) |
| `gcode_arc` | `params.start`, `params.end` (`[x, y]`), `params.direction` (`G2` clockwise, `G3` counterclockwise), `params.ij` (centre relative to the start) or `params.R` (negative for the arc over 180 deg), `params.tolerance` (0.01) | `center`, `radius`, `start_angle_deg`, `end_angle_deg`, `sweep_deg` (positive counterclockwise; same start and end with I J = full circle), `length`, `radius_error` (start and end radius), `radius_ok`; a warning above the tolerance. R shorter than half the chord: MATH_ERROR |
| `toolpath_offset` | `params.points` (closed polygon, 3 to 10,000 `[x, y]`), `params.offset` (tool radius), `params.side` (`outside`, `inside`) | `points` (each edge moved along its normal, sharp corners at the crossing of the moved edges), `area`, `perimeter`, `corner` = `sharp`. An offset that removes or reverses an edge: MATH_ERROR. Convex and simple concave profiles; no self-intersection repair |
| `thread_geometry` | `params.size` (`M1` to `M64`, ISO 262 coarse pitch) or `params.d`, `params.P`; optional `params.tool_diameter`, `params.kind` (`internal`, `external`), `params.feed_edge` | ISO 68-1: `H` = sqrt(3)/2 P, `d2` = d - 3H/4, `D1` = d - 5H/4, `d3` = d - 17H/12, `h3` = 17H/24, `tap_drill` = d - P; thread milling: `path_radius` = (d - tool)/2 inside or (d + tool)/2 outside, `lead_per_turn` = P, `feed_center` = feed_edge path_radius / (d/2). A cutter wider than D1 inside: MATH_ERROR |
| `five_axis` | `params.vector` (tool axis in the part frame), `params.kinematics` (`AC`: tilt about X; `BC`: tilt about Y), `params.previous` (`[tilt, C]`, default `[0, 0]`) | `solutions` (both `[tilt, C]` with Rz(C) R(tilt) z = vector), `angles` (closest to `previous`), `singular` (tool along Z: C free, the previous C is kept, warning). Check the sign conventions of the machine |

Sources: F. W. Taylor, On the Art of Cutting Metals (1907); M. P. Groover, Fundamentals of Modern
Manufacturing (economic tool life, surface roughness); ISO 68-1 and ISO 262 (metric threads);
RS-274 / ISO 6983 (G2, G3, I J, R). Out of scope: reading or simulating whole G-code programs, CAM
tool paths, collision checks.

---

### Control and signals operations (decision D127, drawer `control_signals`, level 18)

Linear time-invariant systems with one input and one output, signals and the timing of a PLC. These
are operations of `eng_calc`; every input is in `params`. Polynomials in s (or z) are lists of
coefficients from the highest power. Complex roots are `[re, im]` pairs. Gains are positive; a
`null` error constant means infinite.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `tf_analysis` | `num`, `den`, `K` (default 1), `feedback` (`none` default or `unity`) | `poles`, `zeros`, `order`, `stable`, `dc_gain`, `num_closed`, `den_closed`, `natural_freq`, `damping`, `system_type`, `Kp`, `Kv`, `Ka`, `ess_step`, `ess_ramp`; if stable `final_value`, `overshoot_pct`, `peak_time`, `rise_time_10_90`, `settling_time_2pct` from the step response on a grid of at least 200,001 points. An improper function is refused |
| `frequency_response` | `num`, `den`, one of `w` (rad/s) or `f` (Hz) | `w`, `magnitude`, `magnitude_dB`, `phase_deg` (continuous: sum of the factor angles, also with poles at 0 and zeros in the right half plane), `nyquist`, `bandwidth` (-3 dB from the gain at 0), `resonant_peak_dB`, `resonant_freq` |
| `routh_hurwitz` | `coefficients` | `table` (exact fractions), `first_column`, `sign_changes`, `rhp_roots`, `jw_axis_roots`, `lhp_roots`, `stable`, `marginally_stable`, `auxiliary_polynomial`. A 0 first element: the array of the polynomial times (s + a); a row of zeros: derivative of the auxiliary polynomial; roots at 0 counted on the axis |
| `root_locus` | `num`, `den`, `K` (list, optional) | `open_loop_poles`, `open_loop_zeros`, `asymptote_angles_deg`, `centroid`, `breakaway_points` ([re, im, K]), `jw_crossings` ([w, K]), `stable_gain_intervals` ([K low, K high], `null` = infinite), `closed_loop_poles` per K |
| `state_space` | `num` and `den`, or `A`, `B` (column), `C` (row), `D`; `poles`, `observer_poles` | `A`, `B`, `C`, `D` (controllable canonical form from num / den, as scipy `tf2ss`), `eigenvalues`, `controllability_rank`, `observability_rank`, `controllable`, `observable`, `num`, `den`; `K` and `closed_loop_eigenvalues` (Ackermann); `L` and `observer_eigenvalues`. Complex poles come in conjugate pairs |
| `discretize` | `num`, `den`, `Ts` (s), `method` (`zoh` default, `tustin`, `tustin_prewarp` with `w_prewarp`, `forward_euler`, `backward_euler`) | `num_z`, `den_z` (powers of z from the highest), `poles_z`, `pole_magnitudes`, `stable`, `dc_gain_z`, `dc_gain_s`, `Ts`, `method`. Prewarping must stay below pi / Ts |
| `filter_design` | `family` (`butterworth` default or `chebyshev1`), `band` (`lowpass` default or `highpass`); `order` and `f_cut` (Hz), or `f_pass`, `f_stop`, `rp_dB`, `rs_dB`; `fs` (Hz) for a digital filter | `order`, `cutoff` (rad/s, analog) or `cutoff_prewarped`, `num`, `den`, `poles`, `domain` (`s` or `z`), `gain_dB_at` (gain at the given frequencies). Butterworth `f_cut` is -3 dB, Chebyshev `f_cut` the ripple edge; from a specification the pass band is met exactly. Digital: bilinear transform with prewarping, as scipy `butter` and `cheby1` |
| `sampling` | `fs` (Hz); `f` (Hz, list), `bits`, `full_scale` (V), `bandwidth` (Hz), `f_pass` and `attenuation_dB` | `nyquist_frequency`, `alias_frequency`, `aliased`, `min_sampling_rate`, `sqnr_dB` (20 log10(2^N sqrt 1.5)), `dynamic_range_dB`, `lsb`, `quantization_noise_rms`, `oversampling_ratio`, `oversampling_gain_dB`, `sqnr_in_band_dB`, `anti_alias_stop_frequency` (fs - f_pass), `butterworth_order` |
| `plc_timing` | `mode`: `response` (`scan_time`, `input_filter`, `output_delay`), `analog_scaling` (`raw` or `value`, `raw_min`, `raw_max`, `eng_min`, `eng_max`), `pid` (`scan_time`, `Kp`, `Ti`, `Td`) | `response`: `response_min` (filter + 1 scan + output), `response_max` (filter + 2 scans + output), `min_pulse`, `max_input_frequency`; `analog_scaling`: `raw`, `value`, `resolution`, `in_range`; `pid`: velocity-form coefficients `q0`, `q1`, `q2`, `Ki_discrete`, `Kd_discrete`, `Ts_over_Ti` |

PLC programming languages, bus protocols and functional safety are not calculations and stay out (D127).

### Statistics operations (decision D128, drawer `statistics`, level 19)

Statistical inference. These are operations of `eng_calc`; every input is in `params`. Data are lists
of numbers; where a textbook works from summaries, `mean`, `sd` (sample standard deviation) and `n`
can replace the data. `alternative` is `two-sided` (default), `less` or `greater`; `alpha` defaults
to 0.05 and `confidence` to 0.95. Results are dimensionless.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `hypothesis_test` | `kind`: `z_mean` (`x` or `mean` and `n`; `sigma`, `mu0`), `t_one_sample` (`x` or `mean`, `sd`, `n`; `mu0`), `t_two_sample` (`x`, `y` or `mean1`, `sd1`, `n1`, `mean2`, `sd2`, `n2`; `equal_var`, `delta0`), `t_paired` (`x`, `y`), `proportion` (`successes`, `n`, `p0`), `two_proportions` (`successes1`, `n1`, `successes2`, `n2`), `variance` (`sigma0`), `two_variances`, `mann_whitney`, `wilcoxon` (`x` and `y` or `delta0`); `alternative`, `alpha` | `statistic`, `df`, `p_value`, `critical_value`, `reject`, `alpha` and the estimates; `exact_binomial_p_value` for one proportion. Welch by default for two samples |
| `confidence_interval` | `kind`: `mean` (`x` or `mean`, `sd`, `n`; `sigma` for z), `proportion` (`successes`, `n`, `method` `wilson` default, `wald`, `clopper_pearson`), `variance` (`x` or `sd`, `n`), `mean_difference` (`x`, `y` or `mean1`, `sd1`, `n1`, `mean2`, `sd2`, `n2`; `equal_var`); `confidence` | `estimate`, `lower`, `upper` (`margin`, `sd_lower`, `sd_upper`, `df` where they apply) |
| `regression` | `x` (numbers or rows of predictors), `y`, `intercept` (default true), `x0`, `confidence` | `coefficients` in the order of `coefficient_names` (the intercept first), `std_errors`, `t_values`, `p_values`, `ci_lower`, `ci_upper`, `r_squared`, `adj_r_squared`, `residual_se`, `df_residual`, `residuals`, `f_statistic`, `f_p_value`; at `x0`: `prediction`, `mean_ci`, `prediction_interval`. Collinear predictors are refused |
| `anova` | `groups` (lists), `tukey`, `alpha` | `ss_between`, `ss_within`, `ss_total`, `df_between`, `df_within`, `ms_between`, `ms_within`, `f_statistic`, `p_value`, `critical_value`, `reject`, `eta_squared`, `group_means`; `tukey` pairs with `q` and `p_value` (Tukey-Kramer) |
| `chi_square` | `table` (independence, `yates` default for 2 x 2) or `observed` with `expected` or `probabilities` (uniform by default); `alpha` | `statistic`, `df`, `p_value`, `expected`, `critical_value`, `reject`; `cramers_v`, `yates` for a table. A warning below 5 expected |
| `sample_size` | `kind`: `mean` (`sigma`, `margin`), `proportion` (`p` default 0.5, `margin`, `population`), `two_means` (`sigma`, `delta`), `two_proportions` (`p1`, `p2`); `confidence` or `alpha`, `power` (0.8), `alternative` (`two-sided` or `one-sided`) | `n` or `n_per_group` and `n_total`, `n_exact`; normal approximation, rounded up |
| `bayes_conjugate` | `kind`: `beta_binomial` (`a`, `b`, `successes`, `n`), `normal_known_variance` (`mu0`, `tau0`, `sigma`, `x` or `mean` and `n`), `gamma_poisson` (`a`, rate `b`, `counts` or `total` and `exposure`), `diagnostic_test` (`sensitivity`, `specificity`, `prevalence`); `credible` | `posterior`, `posterior_mean`, `posterior_sd`, `credible_interval` (equal tails), `mode`; for a test `p_positive`, `ppv`, `npv`, `lr_positive`, `lr_negative` |
| `correlation` | `x`, `y`, `method` (`pearson` default, `spearman`, `kendall`), `alternative`, `confidence` | `r`, `p_value`, `t_statistic`, `ci` (Fisher z, Pearson and Spearman), `r_squared` |

### Optimization operations (decision D129, drawer `optimization`, level 20)

Exact algorithms of operations research. These are operations of `eng_calc`; every input is in
`params`. Graph edges are `[from, to, weight]` (or capacity); nodes are integers or strings. Rows and
columns in the results are counted from 1.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `transportation` | `supply`, `demand`, `cost` (supply rows x demand columns), `maximize` | `plan`, `total_cost`, `dummy` (`demand`, `supply` or null), `dummy_amount`, dual prices `u`, `v`. HiGHS; a dummy of cost 0 balances the totals |
| `assignment` | `cost` (matrix, may be rectangular), `maximize` | `pairs` ([row, column]), `total`, `unassigned_rows`, `unassigned_columns` |
| `shortest_path` | `edges`, `source`, `target` (optional), `directed` (default true) | `distances` (null: not reachable), `method` (Dijkstra, or Bellman-Ford with a negative weight), `distance`, `path`. A negative cycle is refused |
| `max_flow` | `edges` (capacities), `source`, `sink` | `max_flow`, `flows`, `min_cut`, `source_side` (Edmonds-Karp) |
| `min_spanning_tree` | `edges`, `maximize` | `edges`, `total_weight`, `components`, `spanning` (Kruskal; a forest if not connected) |
| `knapsack` | `values`, `weights` (positive integers), `capacity` (integer), `kind` (`zero_one` default, `bounded` with `counts`, `unbounded`) | `best_value`, `quantities`, `total_weight`, `kind` (exact dynamic programming) |
| `quadratic_program` | `Q` (positive semidefinite), `c`, `A_eq`, `b_eq`, `A_ub`, `b_ub` (at most 16 rows) | `x`, `objective`, `multipliers_eq`, `multipliers_ub`, `active` (rows from 1), `kkt_residual`, `strictly_convex`. A non-convex Q is refused |
| `critical_path` | `activities`: list of `{name, duration}` or `{name, optimistic, most_likely, pessimistic}` with `after` (names) | `project_duration`, `activities` (ES, EF, LS, LF, slack, duration), `critical_activities`, `critical_path`, `variance` (PERT). A cycle is refused |

### Finance operations (decision D130, drawer `finance`, level 21)

Finance and valuation. These are operations of `eng_calc`; every input is in `params`. Money is a
plain number in any currency; rates are decimals per year (0.05 = 5 %); times are in years.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `loan_schedule` | `principal`, `rate`, `years`, `periods_per_year` (12), `method` (`french` default, `italian`, `bullet`), `fees` | `schedule` (rows of `columns`: period, payment, interest, principal, balance), `first_payment`, `total_paid`, `total_interest`, `periodic_rate`, `effective_annual_rate`, `apr` (with fees) |
| `bond` | `face` (100), `coupon_rate`, `years`, `frequency` (2), one of `yield_rate` or `price` | `price`, `yield_rate`, `coupon`, `current_yield`, `macaulay_duration` (years), `modified_duration`, `convexity`, `dv01` |
| `cost_of_capital` | `rf`, `beta` or `beta_unlevered`, `market_return` or `market_premium`, `equity`, `debt`, `cost_of_debt`, `tax_rate` | `cost_of_equity`, `market_premium`, `beta_levered` or `beta_unlevered`, `wacc`, `weight_equity`, `weight_debt`, `after_tax_cost_of_debt` |
| `black_scholes` | `spot`, `strike`, `time`, `rate`, `dividend_yield`, `kind` (`call` default or `put`), one of `volatility` or `price` | `price`, `delta`, `gamma`, `vega`, `theta`, `rho` (per year and per unit), `d1`, `d2`, `volatility` (implied if a price was given), `parity_other` (price of the other kind). A price outside the no-arbitrage bounds is refused |
| `depreciation` | `cost`, `salvage`, `life`, `method` (`straight_line` default, `declining_balance` with `factor` 2, `sum_of_years`) | `schedule` (period, depreciation, accumulated, book_value), `total`. Declining balance switches to straight line and stops at the salvage value |
| `break_even` | `fixed_costs`, `price`, `variable_cost`, `target_profit`, `expected_units` | `contribution_margin`, `contribution_margin_ratio`, `break_even_units`, `break_even_revenue`, `units_for_target`; with expected units `profit`, `margin_of_safety`, `operating_leverage` |
| `investment_appraisal` | `cash_flows` (from period 0), `rate`, `reinvestment_rate` | `npv`, `irr` (root nearest 0), `mirr`, `payback`, `discounted_payback` (null: never), `profitability_index`, `present_values`. A warning when the flows change sign more than once |
| `rates_annuities` | `mode`: `convert` (`rate`, `periods_per_year`, `to` effective or nominal), `real_rate` (`rate`, `inflation`), `annuity` (`payment`, `rate`, `periods`, `growth`, `due`), `perpetuity` (`payment`, `rate`, `growth`, `due`) | `effective`, `nominal`, `periodic`, `continuous`; `real_rate`, `approximate`; `present_value`, `future_value` |

### Vehicle and energy operations (decision D131, drawer `vehicle_energy`, level 22)

Vehicles, batteries and renewable energy. These are operations of `eng_calc`; every input is in
`params`, as an SI number or `[value, "unit"]`. Results are SI unless the key says otherwise.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `road_load` | `mass`, `cd`, `frontal_area`, `crr` (0.01), `grade` (rise / run), `air_density` (1.225), `speed`, `acceleration`, `rotational_mass_factor` (>= 1), `efficiency`, `power` | with a speed `force_aero`, `force_rolling`, `force_grade`, `force_inertia`, `force_total`, `power_wheels`, `power_source` (divided by the efficiency, multiplied when negative); with a power `top_speed` |
| `ev_range` | `battery_energy`, `usable_fraction`, then `consumption` (J/m) or `mass`, `cd`, `frontal_area`, `crr`, `speed`, `grade`, `air_density`, `drivetrain_efficiency` (0.9), `auxiliary_power` | `range`, `consumption`, `consumption_wh_per_km`, `usable_energy`, `driving_time` |
| `battery_pack` | `cell_voltage`, `cell_capacity` (Ah), `series`, `parallel`, `cell_mass`, `cell_resistance`, `c_rate` or `current`, `peukert`, `rated_hours` (20) | `pack_voltage`, `pack_capacity_ah`, `pack_energy`, `pack_energy_kwh`, `cells`, `cells_mass`, `specific_energy_wh_per_kg`, `current`, `c_rate`, `ideal_time`, `pack_resistance`, `voltage_under_load`, `loss_power`, `output_power`, `peukert_time` |
| `solar_pv` | `mode`: `sun_position` (`latitude`, `day_of_year`, `solar_time` in hours), `module` (`p_stc`, `gamma` per K, `noct`, `irradiance`, `ambient` in C, `area`), `daily_energy` (`p_stc`, `peak_sun_hours`, `performance_ratio`) | `declination_deg`, `hour_angle_deg`, `altitude_deg`, `zenith_deg`, `azimuth_deg` (from south, west positive), `day_length_h`, `sunrise_solar_time`; `cell_temperature_c`, `power`, `efficiency`; `energy`, `energy_kwh`, `annual_energy_kwh` |
| `wind_turbine` | `diameter`, `wind_speed`, `cp` (16/27), `air_density` or `altitude` and `temperature` (C at the site), `rpm`, `weibull_k`, `weibull_c` | `swept_area`, `air_density`, `betz_limit`, `wind_power`, `power`, `power_density`, `tip_speed_ratio`, `torque`, `mean_wind_speed`, `mean_power_density`, `mean_power`, `annual_energy_kwh`. A cp above the Betz limit is refused |
| `gear_motor` | `stall_torque`, `no_load_speed`, `ratio`, `efficiency`, `load_torque`; or `motor_inertia` and `load_inertia` | `max_power_motor`, `speed_at_max_power`, `motor_torque`, `motor_speed`, `output_speed`, `output_power`, `input_power_mech`, `ratio_for_max_power`, `inertia_matched_ratio`. A load above the stall torque is refused |
| `energy_storage` | `kind`: `flywheel` (`inertia` or `mass`, `radius`, `shape` disc or ring; `speed_max`, `speed_min`), `pumped_hydro` (`volume`, `head`, `efficiency`, `density`), `capacitor` (`capacitance`, `voltage_max`, `voltage_min`), `compressed_air` (`volume`, `pressure`, `pressure_min`) | `energy`, `energy_kwh`, and `inertia`, `depth_of_discharge` or `usable_fraction`. Compressed air: isothermal work, an upper bound |
| `charging` | `energy` (battery capacity), `power`, `efficiency` (0.9), `soc_start`, `soc_end`, `price` (per kWh) | `energy_stored`, `energy_from_grid`, `losses`, `time` (constant power), `cost` |

### Information and codes operations (decision D132, drawer `information_codes`, level 23)

Information theory, error-detecting and error-correcting codes, radio links. These are operations
of `eng_calc`; every input is in `params`. Data is `text` (UTF-8) or `hex` (spaces allowed), at most
1 MiB; bits are a string such as `"1011"` or a list of 0 and 1. Levels in dB are plain numbers.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `entropy` | `probabilities` (or counts) with optional `q`; or `text`; or `joint` (matrix P(x, y)) | `entropy_bits`, `entropy_nats`, `max_entropy`, `efficiency`, `redundancy`, `symbols` (text), `kl_divergence` (null when infinite), `cross_entropy`; joint: `h_x`, `h_y`, `h_xy`, `h_x_given_y`, `h_y_given_x`, `mutual_information` |
| `huffman` | `probabilities` with `symbols`, or `text` | `codes` (symbol to bit string), `average_length`, `entropy`, `efficiency`, `kraft_sum`, `fixed_length`, and for a text `encoded_bits`, `original_bits_8` |
| `hamming_code` | `data` (to encode) or `received` with `data_bits` (to decode), `extended` (SECDED) | encode: `codeword` (parity at the powers of two, 1-based), `n`, `k`, `parity_bits`, `rate`, `min_distance`; decode: `status` (ok, corrected, double_error, uncorrectable), `syndrome`, `error_position`, `corrected`, `data` |
| `crc` | `text` or `hex`; `preset` (crc-8, crc-8/maxim, crc-16/arc, crc-16/modbus, crc-16/ibm-3740, crc-16/xmodem, crc-16/kermit, crc-32, crc-32c, crc-32/mpeg-2) or `width`, `poly`, `init`, `refin`, `refout`, `xorout` (integers or strings such as "0x1021") | `crc`, `crc_hex`, `width`, `poly`, `preset`, `check` (CRC of "123456789"), `bytes` |
| `checksum` | `method`: `luhn`, `isbn13`, `isbn10` with `number` (string); `internet`, `adler32`, `fletcher16`, `xor8`, `sum8` with `text` or `hex` | `check_digit_to_append` or `check_digit`, `valid`; or `value`, `hex`, `bytes` |
| `channel_capacity` | `kind`: `awgn` (`bandwidth`, `snr_db` or `snr`, `bit_rate`), `bsc` (`error_probability`), `erasure` (`erasure_probability`) | `capacity` (bit/s), `spectral_efficiency`, `snr`, `snr_db`, `shannon_limit_ebn0_db`, `ebn0_needed_db`, `ebn0_db`, `below_capacity`; or `capacity_bits_per_use` |
| `link_budget` | `bandwidth`, `distance`, `floors`, `frequency`, `indoor_n`, `losses_db`, `noise_figure_db`, `required_snr_db`, `rx_gain_dbi`, `sensitivity_dbm`, `temperature`, `tx_gain_dbi`, `tx_power_dbm`, `walls` | `wavelength`, `eirp_dbm`, `fspl_db`, `rx_power_dbm`, `fresnel_radius`, `noise_floor_dbm`, `sensitivity_dbm`, `snr_db`, `margin_db`, `max_range`. Free space only frequency, distance, tx_power_dbm, gains in dBi, losses_db, bandwidth, noise_figure_db, sensitivity_dbm or required_snr_db; indoors walls [[number, dB]], floors, indoor_n., `obstacles_db` |
| `modulation_ber` | `modulation` (`bpsk`, `qpsk`, `psk`, `qam`, `fsk_coherent`, `fsk_noncoherent`), `order`, `ebn0_db` or `target_ber` | `ber`, `ebn0_needed_db`, `bits_per_symbol`. AWGN with Gray coding; M-PSK and M-QAM are the usual nearest-neighbour approximations |

### Cryptography for study operations (decision D133, drawer `cryptography_study`, level 24)

Cryptography for study, NOT for real keys or real secrets: textbook algorithms with no padding, no
constant-time code and no key generation (the user gives every secret). Every key operation puts
this warning in `warnings`. These are operations of `eng_calc`; every input is in `params`. Integers
up to 4096 bits go in as JSON integers or digit strings (decimal or `0x` hex) and come out as decimal
strings.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `rsa_textbook` | `p`, `q` (distinct primes), `e` (65537), `message`, `ciphertext`, `signature` (each < n) | `n`, `n_bits`, `phi`, `lambda`, `e`, `d` (mod lambda), `d_phi` (mod phi), `dp`, `dq`, `qinv`, `ciphertext`, `signature`, `decrypted` (CRT, Garner), `verified_message`. e must be coprime to lambda |
| `diffie_hellman` | `p` (prime), `g` (2 .. p-2), `a`, `b` (private values) | `A`, `B`, `shared_secret`, `agree`, `p_bits`, `safe_prime`, `g_order` (for a safe prime). A warning below 2048 bits |
| `elgamal` | `p`, `g`, `x` (private key); `k` with `message` (encrypt) or `hash_value` (sign, k coprime to p - 1); `c1`, `c2` (decrypt); `hash_value`, `r`, `s` (verify) | `public_y`, `c1`, `c2`, `decrypted`, `r`, `s`, `signature_valid` |
| `elliptic_curve` | `p` (prime >= 5), `a`, `b` (may be negative), `point` [x, y], `point2`, `scalar`, `count_points` (p <= 200003) | `discriminant_nonzero`, `hasse_bound`, `sum`, `double`, `multiple` (null = point at infinity), `group_order`, `point_order`. A singular curve or a point off the curve is refused |
| `classical_cipher` | `cipher` (`caesar` with `shift`, `rot13`, `atbash`, `affine` with `a`, `b`, `vigenere` with `key`, `rail_fence` with `rails`), `text`, `decrypt` | `result`, `cipher`, `decrypt`. Letters A-Z keep their case; other characters stay (rail fence moves every character) |
| `cryptanalysis` | `text` (at least 20 letters), `key_length`, `max_key_length` (12) | `letters`, `frequencies`, `index_of_coincidence`, `english_ic`, `friedman_key_length`, `column_ic`, `key_length`, `vigenere_key_guess`, `caesar_shift_guess`, `caesar_chi_square` |
| `hash_digest` | `algorithm` (md5, sha1, sha224, sha256, sha384, sha512, sha3_256, sha3_512, blake2b, blake2s), `text` or `hex`, `hmac_key` or `hmac_key_hex` | `algorithm`, `digest` (hex), `bits`, `hmac`. md5 and sha1 carry a warning |
| `key_strength` | `key_bits` or `charset_size` with `length`; `guesses_per_second`; `hash_bits` with `messages` | `password_entropy_bits`, `keyspace_log10`, `mean_time_s`, `mean_time_years`, `worst_time_s`, `messages_for_50pct_collision`, `collision_probability` |

### 3D-printer motion operations (decision D134, drawer `printer_motion`, level 25)

Motion of 3D printers and CNC firmware, with the formulas of Marlin 2.1. These are operations of
`eng_calc`; every input is in `params`. Units are those of the firmware: mm, mm/s, mm/s^2 (a length
may also be `[value, "unit"]`).

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `steps_per_mm` | `drive`: `belt` (`belt_pitch`, `pulley_teeth`), `leadscrew` (`lead`, `gear_ratio`), `extruder` (`drive_diameter`, `gear_ratio`), `calibrate` (`current_steps`, `requested`, `measured`); `motor_steps` (200), `microsteps` (16) | `steps_per_mm`, `resolution_um`, `travel_per_rev_mm`, `full_step_mm`; calibrate: `steps_per_mm`, `error_percent` |
| `trapezoid_move` | `distance`, `feedrate`, `acceleration`, `v_start`, `v_end` | `peak_speed`, `reaches_feedrate`, `accel_distance`, `cruise_distance`, `decel_distance`, `accel_time`, `cruise_time`, `decel_time`, `total_time`, `mean_speed`. A move too short for v_start to v_end is refused |
| `junction_speed` | `angle_deg` (turn between the moves) or `direction_in` and `direction_out`; `acceleration`; `junction_deviation` (0.013) or `jerk` | `junction_deviation`, `cos_theta`, `junction_speed` (null for a reversal or a straight line), `jerk_equivalent`, `note` |
| `input_shaper` | `shaper` (`zv`, `zvd`, `mzv`, `ei`), `frequency` (ringing, damped), `damping` (0.1), `test_frequency`, `max_step_rate`, `min_frequency` (20) | `impulses` ([amplitude, time]), `duration`, `residual_at_frequency`, `residual_at_test_frequency`; zv: `marlin_factor1`, `marlin_factor2` (of 128), `marlin_delay`; `marlin_echo_slots` |
| `linear_advance` | `k`, `print_speed`, `line_width` (0.45), `layer_height` (0.2), `filament_diameter` (1.75), `acceleration`, `e_steps_per_mm` (93), `e_jerk` (5) | `e_d_ratio`, `filament_speed`, `volumetric_flow_mm3_s`, `advance_length`, `advance_steps`, `extra_e_rate_steps_s`, `e_step_rate_cruise`, `max_acceleration_by_e_jerk` |
| `delta_kinematics` | `radius`, `diagonal_rod`, `tower_angle_trim` (3 corrections in degrees, at most 30, added to the tower angles 210, 330, 90), `position` [x, y, z] or `carriages` [a, b, c] | `towers`, `carriages` (inverse) or `position` (forward, below the carriages). An unreachable position is refused |
| `corexy` | `x`, `y` or `a`, `b`; `feed_x`, `feed_y`, `steps_per_mm` | `a`, `b` or `x`, `y`; `motor_speed_a`, `motor_speed_b`, `head_speed`, `step_rate_a`, `step_rate_b` |
| `extrusion_flow` | `print_speed`, `line_width`, `layer_height`, `filament_diameter`, `max_flow`, `steps_per_mm`, `e_steps_per_mm`, `max_step_rate`, `length` | `filament_area_mm2`, `volumetric_flow_mm3_s`, `filament_speed`, `axis_step_rate`, `e_step_rate`, `step_rate_ok`, `max_speed_for_flow`, `filament_length` |
| `milling_force` | `depth`, `efficiency`, `feed`, `feed_per_tooth`, `kc11`, `material`, `mc`, `n`, `runout`, `teeth`, `tool_d`, `width` | material, tool_d, teeth, n, feed, depth, width: force, power. Result: `feed_per_tooth`, `cutting_speed`, `feed`, `chip_thickness`, `force_mean`, `force_peak`, `power`, `spindle_power`, `torque`, `removal_rate` |
| `gantry_stiffness` | `E`, `G`, `I`, `J`, `column_stiffness`, `ends`, `force`, `limit`, `offset`, `rail_stiffness`, `span` | force, span, E, I, J, offset of the tool, ends: deflection of the beam. Result: `deflection`, `stiffness`, `parts`, `weakest`, `ok`, `largest_force` |
| `rail_load` | `C`, `C0`, `carriage_spacing`, `distance`, `force_x`, `force_y`, `force_z`, `point`, `rail_spacing`, `reference_km`, `shock`, `weight` | force_x, force_y, force_z, point, rail_spacing, carriage_spacing, C, C0: load of four carriages, life. Result: `largest_load`, `carriages`, `static_safety`, `life_km`, `life_hours` |
| `axis_drive` | `acceleration`, `efficiency`, `force`, `friction`, `holding_torque`, `inductance`, `lead`, `mass`, `microsteps`, `motor_current`, `motor_inertia`, `pulley_d`, `ratio`, `resistance`, `rotor_teeth`, `screw_d`, `screw_length`, `speed`, `steps`, `supply_voltage`, `type`, `vertical` | type screw or belt, mass, force, speed, acceleration, lead or pulley_d, holding_torque, motor_current, inductance, supply_voltage, motor_inertia: torque of the stepper, lost steps, resonance. Result: `torque`, `torque_cutting`, `motor_speed`, `motor_rpm`, `power`, `resolution`, `full_step`, `step_rate`, `inertia_ratio`, `corner_rpm`, `available_torque`, `margin`, `ok`, `resonance`, `resonance_rpm` |

### Electrical installations operations (decision D135, drawer `electrical_installations`, level 26)

Low-voltage electrical installations after IEC 60364 and IEC 60909. These are operations of
`eng_calc`; every input is in `params`, as an SI number or `[value, "unit"]`; cross-sections are
plain mm^2 numbers. Cable ampacity tables are not included: `tabulated_iz` comes from the table of
the standard.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `voltage_drop` | `system` (`three_phase` default, `single_phase`), `voltage` (400 or 230 V), `current`, `length`, `section`, `material` (copper, aluminium), `cos_phi`, `reactance_per_m` (0.08 mohm/m), `limit_percent` | `u0`, `drop_v` (phase to neutral for three phase), `drop_percent`, `line_drop_v`, `min_section_exact`, `min_section` (IEC 60228 series; null if the reactance alone exceeds the limit) |
| `short_circuit` | `voltage` (400 V), `network_power` (S"kQ, VA or `[500, "MVA"]`), `transformer_power` (VA or `[630, "kVA"]`), `transformer_uk` (%), `transformer_losses`, `length`, `section`, `pe_section`, `material`, `reactance_per_m`, `c_factor` (1.05), `fault_time`, `insulation` | `z_network`, `z_transformer`, `k_t`, `z_line`, `z_total` ([R, X] ohm), `ik3`, `kappa`, `ip`, `ik1_min`, `z_loop`, `k`, `min_section_adiabatic`, `withstands` |
| `power_factor_correction` | `power`, `cos_phi`, `target_cos_phi` (0.95), `voltage` (400 V), `frequency` (50 Hz), `connection` (`delta`, `star`, `single_phase`), `short_circuit_power` | `q_before`, `q_after`, `q_capacitor`, `capacitance_per_unit`, `s_before`, `s_after`, `current_ratio`, `loss_ratio`, `resonance_harmonic` |
| `overload_protection` | `design_current`, `rated_current`, `tabulated_iz`, `ambient` (30 C), `reference_ambient` (30 C), `insulation` (pvc 70 C, xlpe 90 C), `grouping_factor`, `other_factor`, `i2_ratio` (1.45) | `k_temperature`, `iz`, `i2`, `ib_le_in`, `in_le_iz`, `i2_le_1_45_iz`, `coordinated`, `conductor_temperature_at_ib` |
| `earth_electrode` | `electrode` (`rod` with `length`, `diameter`, `count`, `spacing`; `hemisphere` with `radius`; `plate` with `area`), `resistivity` (ohm m), `rcd_current`, `touch_limit` (50 V) | `resistance`, `touch_voltage`, `tt_ok`, `max_resistance` |
| `disconnection_tn` | `voltage` (U0 230 V), `rated_current`, `curve` (B, C, D), `length`, `section`, `pe_section`, `material`, `source_impedance`, `c_factor` (0.95) | `ia`, `max_zs`, `max_length`, `zs`, `fault_current`, `disconnects` |
| `cable_losses` | `system`, `current`, `length`, `section`, `material`, `temperature` (C), `hours`, `price` (per kWh) | `resistance_per_conductor`, `power_loss`, `energy_kwh`, `cost` |
| `lighting_lumen` | `illuminance` (lx), `room_length`, `room_width`, `mounting_height`, `lumens_per_luminaire`, `utilisation_factor` (0.6), `maintenance_factor` (0.8), `luminaire_power` | `room_index`, `area`, `luminaires_exact`, `luminaires` (rounded up), `maintained_illuminance`, `power_density_w_m2`, `power_density_per_100lx` |

### Acoustics and building physics operations (decision D136, drawer `acoustics_building`, level 27)

Room and building acoustics and building physics. These are operations of `eng_calc`; every input
is in `params`, as an SI number or `[value, "unit"]`; levels are in dB and temperatures in C. Rows
are lists of plain numbers.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `reverberation_time` | `volume`, `surfaces` ([[area, alpha], ...]), `air_absorption` (m, 1/m), `speed_of_sound` or `air_temperature` (20 C), `sound_power_level`, `distance`, `directivity` (Q, 1) | `surface`, `absorption_area`, `mean_alpha`, `sabine_constant`, `t_sabine`, `t_eyring`, `room_constant`, `critical_distance`, `spl_at_distance` |
| `sound_insulation` | `surface_mass` (kg/m^2) with `frequency`, or with `mass_2` and `cavity`; `thickness`, `youngs_modulus`, `poisson` (0.2), `density`; `elements` ([[area, R dB], ...]) with `partition_area`, `receiving_volume`, `receiving_t` (0.5 s), `source_level`; `speed_of_sound` (343 m/s) | `mass_law_r`, `mass_air_mass_f0`, `bending_stiffness`, `coincidence_frequency`, `composite_r`, `level_difference`, `d_nt`, `receiving_level` |
| `noise_levels` | `mode`: `a_weighting` (`band_levels`, `bands`, exact octaves from 31.6 Hz by default), `leq` (`segments` [[dB, hours], ...]), `free_field` (`sound_power_level`, `distance`, `directivity_db`, `source` point, point_on_ground or line), `barrier` (`path_difference`, `frequency`, `speed_of_sound`) | `la`, `lz`, `a_corrections`; `leq`, `duration_h`, `lex_8h`; `spl`; `fresnel_number`, `attenuation` |
| `room_modes` | `length`, `width`, `height`, `max_frequency` (200 Hz), `reverberation`, `speed_of_sound` or `air_temperature` | `modes` ([f, nx, ny, nz, axial, tangential or oblique], at most 500), `count`, `lowest`, `volume`, `schroeder_frequency` |
| `resonant_absorber` | `kind`: `helmholtz` (`neck_radius`, `neck_area`, `neck_length`, `cavity_volume`, `flanged` true), `panel` (`panel_mass`, `air_gap`), `perforated` (`porosity`, `plate_thickness`, `hole_diameter`, `air_gap`); `speed_of_sound` | `frequency`, `effective_length`, `rule_60`, `effective_thickness` |
| `u_value` | `layers` ([[thickness m, lambda], ...]), `heat_flow` (horizontal, upward, downward), `rsi`, `rse` (0.04), `inside`, `outside`, `area` | `layer_r`, `r_total`, `u`, `heat_flux`, `interface_names`, `interface_temperatures`, `inner_surface_temperature`, `heat_loss` |
| `glaser_condensation` | `layers` ([[thickness, lambda, mu], ...] from inside), `inside`, `outside`, `inside_rh` (0.5), `outside_rh` (0.8), `rsi` (0.25), `rse` (0.04) | `interface_names`, `interface_temperatures`, `saturation_pressures`, `vapour_pressures`, `sd`, `condensation`, `planes` (interface, sd_from_inside, temperature, rate_g_m2_h), `inner_surface_rh` |
| `building_heat_load` | `air_changes`, `bridges`, `degree_days`, `elements`, `ground`, `inside`, `outside`, `recovery`, `volume` | `h_transmission`, `h_ventilation`, `h_total`, `design_load`, `annual_energy_kwh` elements [[area, U]], bridges [[length, psi]], air_changes, volume, inside, outside, degree_days; ground {area, perimeter, R}, recovery., `U_ground` |

### Materials operations (decision D137, drawer `materials`, level 28)

Composites, fracture mechanics, crack growth, creep, strain life, rainflow counting and diffusion.
These are operations of `eng_calc`; every input is in `params`, as an SI number or
`[value, "unit"]`. Stress intensities are plain numbers in Pa m^0.5 (the Paris constant uses
MPa m^0.5); temperatures are plain numbers in K; rupture times in hours.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `composite_ply` | `fibre_modulus`, `matrix_modulus`, `fibre_poisson` (0.2), `matrix_poisson` (0.35), `fibre_shear`, `matrix_shear`, `fibre_fraction` or `weight_fraction` with `fibre_density`, `matrix_density`; `sigma_1`, `sigma_2`, `tau_12` with `strength_xt`, `strength_xc`, `strength_yt`, `strength_yc`, `strength_s` | `fibre_fraction`, `e1`, `nu12`, `e2_inverse_rule`, `e2_halpin_tsai`, `g12_inverse_rule`, `g12_halpin_tsai`, `density`, `max_stress_index`, `tsai_hill`, `tsai_hill_ratio`, `tsai_wu`, `tsai_wu_ratio` |
| `laminate_clt` | `e1`, `e2`, `g12`, `nu12`, `plies` ([[angle deg, thickness m], ...] bottom to top, at most 200), `forces` ([Nx, Ny, Nxy] N/m), `moments` ([Mx, My, Mxy] N), `strength_xt`, `strength_xc`, `strength_yt`, `strength_yc`, `strength_s` | `thickness`, `a`, `b`, `d`, `symmetric`, `ex`, `ey`, `gxy`, `nuxy`, `midplane_strain`, `curvature`, `plies` (stresses in the material axes at bottom and top, Tsai-Wu ratios), `first_ply_failure_factor` |
| `fracture_mechanics` | `stress`, `crack_length`, `geometry` (`infinite`, `center_finite`, `edge_finite`, `edge_semi_infinite`, `penny`), `width`, `geometry_factor`, `fracture_toughness`, `yield_strength`, `youngs_modulus`, `poisson` (0.3), `condition` (plane_strain, plane_stress) | `y`, `k`, `k_mpa_sqrt_m`, `safety_factor`, `critical_stress`, `critical_crack`, `astm_e399_min_size`, `plastic_zone`, `energy_release_rate` |
| `crack_growth` | `paris_c`, `paris_m`, `stress_range`, `initial_crack`, `final_crack` or `fracture_toughness` with `max_stress`, `geometry`, `width`, `geometry_factor`, `threshold` | `cycles`, `final_crack`, `dk_initial`, `dk_final`, `rate_initial`, `rate_final` |
| `creep` | `mode`: `larson_miller` (two of `temperature`, `rupture_time`, `lmp`; `lmp_constant` 20, `temperature_2`) or `norton` (`coefficient`, `exponent`, `activation_energy`, `stress` in MPa inside the law, `temperature`, `monkman_grant`, `monkman_grant_m`) | `temperature`, `rupture_time`, `lmp`, `rupture_time_2`; `strain_rate`, `rupture_time` |
| `strain_life` | `youngs_modulus`, `fatigue_strength_coefficient`, `fatigue_strength_exponent`, `fatigue_ductility_coefficient`, `fatigue_ductility_exponent`, `strain_amplitude`, `mean_stress`, `correction` (none, morrow, swt), `cyclic_k`, `cyclic_n`, `stress_concentration` with `nominal_amplitude` (Neuber) | `transition_reversals`, `local_stress_amplitude`, `local_strain_amplitude`, `stress_amplitude`, `reversals`, `cycles`, `strain_amplitude` |
| `rainflow_count` | `series` (at most 1,000,000 points), `sn_exponent`, `sn_reference` ([S, N]), `endurance_range` | `reversals`, `cycles` ([range, mean, count], at most 10000), `histogram`, `total_cycles`, `damage`, `repeats_to_failure` |
| `solid_diffusion` | `diffusivity` or `d0` with `activation_energy` and `temperature`; `surface_concentration`, `initial_concentration` (0), `time`, `depth`, `target_concentration` | `diffusivity`, `diffusion_length`, `uptake_per_area`, `concentration`, `depth`, `time`, `similarity_variable` |

### Reactor physics and radiation protection operations (decision D138, drawer `nuclear_radiation`, level 29)

Reactor physics and radiation protection. These are operations of `eng_calc`; every input is in
`params`, as an SI number or `[value, "unit"]` (energies such as `[1.25, "MeV"]`, activities such
as `[1, "GBq"]`). Cross sections are plain numbers in barn. Attenuation coefficients, buildup
coefficients, gamma constants and delayed-neutron groups are inputs.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `reactor_criticality` | `eta`, `thermal_utilisation`, `resonance_escape`, `fast_fission` (1) or `k_infinity`; `diffusion_length`, `fermi_age` (m^2), `geometry` (sphere, cylinder, slab, cube), `size`, `height`, `beta` | `k_infinity`, `migration_area`, `material_buckling`, `critical_size`, `critical_height`, `geometric_buckling`, `fast_non_leakage`, `thermal_non_leakage`, `k_eff`, `k_eff_modified_one_group`, `reactivity`, `reactivity_pcm`, `reactivity_dollars` |
| `reactor_kinetics` | `groups` ([[beta_i, lambda_i 1/s], ...], at most 12), `generation_time`, `reactivity` or `reactivity_dollars`, `times` (s) | `beta`, `reactivity`, `dollars`, `inhour_roots`, `stable_period`, `prompt_critical`, `prompt_jump`, `relative_power` ([t, n / n0]) |
| `decay_heat` | `power`, `operating_time`, `cooling_time` (s, `[1, "d"]`, or a list of seconds) | `decay_heat` (W, or rows [t, P / P0, P]), `fraction` |
| `photon_shielding` | `layers` ([[mu 1/m, thickness m], ...]), `buildup` (none, linear, taylor), `taylor` ([A, a1, a2]), `transmission` (target), `intensity` | `optical_thickness`, `buildup_factor`, `transmission`, `half_value_layers`, `tenth_value_layers`, `transmitted_intensity`, `last_layer_thickness_for_target` |
| `gamma_dose` | `source` (point; line with `length`, `offset`; disk with `radius`), `activity`, `yield` (1), `distance`, `energy` with `mu_en_rho` (m^2/kg) or `gamma_constant` (point), `shield_transmission`, `exposure_time`, `half_life` | `fluence_rate`, `air_kerma_rate`, `air_kerma_rate_uGy_h`, `dose_rate`, `dose_rate_uSv_h`, `dose` |
| `dose_weighting` | `absorbed` ([[radiation, Gy], ["neutron", Gy, MeV]]), `organ_doses` ({tissue: Sv}), `intake` with `dose_coefficient` (Sv/Bq) | `equivalent_dose`, `w_r`, `effective_dose`, `w_t`, `committed_effective_dose` |
| `neutron_moderation` | `mass_number`, `initial_energy` (2 MeV), `final_energy` (0.0253 eV), `density`, `molar_mass` (kg/mol), `sigma_s`, `sigma_a`, `sigma_f`, `flux`, `fission_energy` (200 MeV), `volume` | `alpha`, `xi`, `collisions`, `max_energy_loss_fraction`, `number_density`, `macroscopic_scattering`, `moderating_power`, `scattering_mean_free_path`, `macroscopic_absorption`, `moderating_ratio`, `fission_rate_density`, `power_density`, `power` |
| `counting_statistics` | `gross_counts`, `gross_time`, `background_counts`, `background_time`, `efficiency`, `yield`; `measured_rate`, `dead_time`, `model` (non_paralysable, paralysable) | `net_rate`, `net_rate_sd`, `relative_sd`, `critical_level`, `detection_limit`, `activity`, `mda`, `true_rate`, `true_rate_high_branch`, `dead_fraction` |

### Memory and speed of language models (decision D143, drawer `llm_inference`, level 30)

Operations of `eng_calc`. Sizes, data rates and computing speeds need their unit: `[24, "GiB"]` (2^30 bytes), `[36.9, "GB"]`
(1e9 bytes), `[346, "GB/s"]`, `[11.8, "TFLOPS"]`; a bare number below 1e6 is refused. No table of cards: the speeds are inputs.
`llm_decode_speed` and `llm_prefill_time` give bounds: a real engine reaches a part of them (`efficiency`).

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `llm_memory` | `weight_bytes`, or `parameters` with `bits_per_weight`; `kv_layers`, `kv_heads` (key/value heads), `head_dim`, `kv_bits` (16), `context`, `sequences`, `state_bytes` (a sequence), `overhead` and `available` (a card), `cards` | `weight_bytes`, `kv_bytes_per_token`, `kv_bytes`, `total_bytes`, `total_gib`, `per_card_gib`, `free_bytes`, `fits`, `max_context` |
| `llm_decode_speed` | `bytes_read` (weights used in a step), `kv_read` (a sequence), `bandwidth`, `compute` (one card), `flops_per_token`, `sequences`, `cards`, `split` (tensor: together; layer: in turn), `efficiency`, `fixed_time`, `measured_speed` | `compute_time`, `memory_time`, `limited_by`, `step_time`, `tokens_per_second` (a sequence), `total_tokens_per_second`, `fraction_of_bound` |
| `llm_prefill_time` | `prompt`, `cached`, `chunk`, `flops_per_token`, `compute`, `bytes_read` (a chunk), `bandwidth`, `efficiency`, `fixed_time` (a chunk) | `tokens_read`, `steps`, `time`, `tokens_per_second`, `limited_by` (a full chunk) |
| `llm_request_time` | `prompt`, `cached`, `output`, `read_speed`, `write_speed` (tokens/s), `wait` | `time_to_first_token`, `write_time`, `total_time`, `inter_token_time`, `output_tokens_per_second` |
| `llm_conversation` | `turns`, `first_prompt`, `added` and `output` (a turn), `context_limit`, `read_speed`, `write_speed` | `prompt_tokens_without_cache`, `prompt_tokens_with_cache`, `saved_fraction`, `output_tokens`, `final_context`, `turns_that_fit` (null when nothing grows), `time_without_cache`, `time_with_cache` |
| `speculative_decoding` | `drafts` (a round), `acceptance` or `accepted` with `rounds`, `cost_ratio`, `operations_ratio`, `base_speed`, `max_drafts` (64) | `acceptance`, `tokens_per_round`, `accepted_per_round`, `speedup`, `best_drafts`, `best_speedup`, `operations_factor`, `tokens_per_second` |
| `moe_expert_reads` | `experts`, `used`, `tokens`, `layers`, `expert_bytes`, `bandwidth`, `cards` | `distinct_experts`, `picks`, `share_of_experts`, `reads_per_token`, `saved_by_sharing`, `bytes_read`, `bytes_per_token`, `read_time`; uniform independent picks |
| `llm_serving_queue` | `arrival_rate`, `cv`, `room`, `service_time`, `slots`, `wait_limit` | `utilisation`, `wait_probability`, `mean_wait`, `mean_time`, `mean_waiting`, `mean_in_system`, `wait_p95`, `within_limit`; a load of 1 or more is refused arrival_rate (1/s), service_time, slots, wait_limit, cv (scatter of the service time), room (requests that fit: the others are refused)., `refused_share`, `served_rate` |

### Computer hardware (decision D144, drawer `computer_hardware`, level 31)

Operations of `eng_calc`. A transfer rate (`[2400, "MT/s"]`, `[8, "GT/s"]`, `[7.2, "Gbit/s/pin"]`) is not a clock (`[1200, "MHz"]`): the
units are not interchangeable and a bare number is refused; so is a bare latency from 0.1 up. Links are given for one direction. No
table of products: only the public rates of PCI Express 1 to 7 are in the code.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `memory_bandwidth` | `transfer_rate`, or `clock` with `transfers_per_clock` (2); `bus_width` (bits of a channel, 64), `channels`, `efficiency`, `cas_latency` (cycles, two transfers each), `burst_length` (8), `size`, `measured` | `transfer_rate`, `channel_bandwidth`, `peak_bandwidth`, `bandwidth`, `burst_bytes`, `first_word_latency`, `last_word_latency`, `read_time`, `fraction_of_peak` |
| `clock_multiplier` | `base_clock`, `multiplier` or `clock`, `offset` (steps of the multiplier), `new_base_clock` | `multiplier`, `clock`, `cycle_time`, `new_clock`, `gain` |
| `compute_peak` | `cores`, `sockets`, `clock`, `operations_per_cycle`, or `vector_bits` with `data_bits`, `vector_units` (1), `operations_per_lane` (2); `bandwidth`, `intensity` (operations/B), `measured` | `operations_per_cycle`, `core_peak`, `peak`, `balance` (operations/B where memory stops being the limit), `attainable`, `limited_by`, `fraction_of_limit` |
| `cache_access_time` | `hit_cycles`, `miss_rates` (lists, of the accesses that reach each level), `clock`, `memory_latency` | `average_time`, `average_cycles`, `memory_share_of_accesses`, `time_by_level` (memory last) |
| `io_rate` | `bandwidth_limit`, `block_size`, `cache_hit`, `fill`, `in_flight`, `indexes`, `key_size`, `latency`, `queries`, `row_size`, `rows`, `rows_each`, `size`, `target` | `requests_per_second`, `bandwidth`, `limited_by`, `in_flight_to_fill`, `in_flight_for_target`, `time`, `table_size`, `index_size`, `total_size`, `rows_in_a_page`, `index_depth`, `memory_for_indexes`, `pages_each_query`, `disk_reads_per_second` |
| `pcie_link` | `generation` (1-7), `lanes` (16), `payload_bytes` (256), `overhead_bytes` (24, around each payload), `efficiency`, `latency`, `size`, `measured` | `transfer_rate`, `link_bandwidth` (after the line code), `payload_bandwidth`, `payload_share`, `half_speed_size`, `time`, `effective_bandwidth`, `fraction_of_link` |
| `serial_link` | `lane_rate`, `lanes`, `links`, `line_code` (none, 8b/10b, 64b/66b, 128b/130b, 242b/256b), `payload_bytes` with `overhead_bytes`, `efficiency`, `latency`, `size` | `raw_bandwidth`, `link_bandwidth`, `payload_bandwidth`, `payload_share`, `half_speed_size`, `time`, `effective_bandwidth` |
| `data_path` | `size`, `bandwidths` (list, in order), `chunk`, `latency` | `time`, `effective_bandwidth`, `slowest_link` (from 1), `shortest_time`, `time_one_after_the_other`, `chunks`; without `chunk` each link waits for the whole |
| `mixed_memory_speed` | `sizes`, `bandwidths` (lists), `together` (no: one after the other; yes: at once) | `time`, `passes_per_second`, `effective_bandwidth`, `time_by_memory`, `share_of_data`, `share_of_best` |
| `chip_power_scaling` | `power`, `static_power`, `clock`, `new_clock`, `voltage`, `new_voltage`, `clock_bound` (1) | `new_power`, `dynamic_power`, `power_ratio`, `speed_ratio`, `energy_ratio` (same work), `speed_per_watt_ratio`; static power constant |
| `compute_cost` | `power`, `idle_power`, `speed` (units/s), `utilisation`, `pue`, `energy_price` (a kWh), `hardware_price` with `life_years`, `amount` (1e6), `compare_price` (for the same amount) | `energy_per_unit`, `mean_power`, `time`, `kwh`, `energy_cost`, `hardware_cost`, `total_cost`, `cost_ratio` |
| `power_supply_load` | `loads` (list), `rating`, `supply_efficiency`, `peak_factor`, `mains_voltage`, `power_factor`, `air_rise` (K) | `load`, `load_fraction`, `peak_load`, `fits`, `margin`, `wall_power`, `heat_from_supply`, `mains_current`, `airflow` |

### Number formats and quantization (decision D145, drawer `quantization`, level 32)

Operations of `eng_calc`. Lists of values hold up to 1,024 numbers. `restored` are the values read back, with `mse`, `max_error` and `sqnr_db`
(null when there is no error). Block sizes of the GGUF types are those of gguf-py; a file type such as Q4_K_M is a mix of them and is refused.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `float_format` | `format`, or `exponent_bits`, `mantissa_bits`, `special` (ieee; one_nan: no infinity, one NaN; none); `value` | `bits`, `bias`, `largest`, `smallest_normal`, `smallest_subnormal`, `epsilon`, `decimal_digits`, `finite_values`, `nearest` (ties to even; the largest when beyond), `error`, `relative_error`, `pattern`, `overflow` |
| `quantize_values` | `values`, `bits` (8), `mode` (symmetric, zero_point, min_max, signed_max), `group_size`, `scale_format` (exact, fp16) | `integers`, `scales`, `zero_points`, `offsets`, errors |
| `codebook_quantize` | `values`, `code` (nf4, fp4_e2m1, ternary, levels), `levels`, `scale`, `group_size` | `levels`, `indices`, `scales`, `bits_per_value`, `zero_fraction`, errors |
| `quantized_size` | `parameters`, `types` (GGUF) or `bits` with `group_size`, `scale_bits`, `zero_bits`, `super_group`, `super_bits`; `reference_bits` (16), `target_size` | `bits_per_weight`, `total_bytes`, `total_gib`, `compression`, `bits_by_part`, `bytes_by_part`, `fits`, `bits_that_fit` |
| `quantization_noise` | `bits` or `levels`, `distribution` (gaussian, laplace, uniform, sine), `std` (1), `clip` | `levels`, `clip`, `step`, `mse`, `rounding_mse`, `clipping_mse`, `sqnr_db`, `best_clip`, `best_sqnr_db`; exact integrals |
| `requantize_multiplier` | `input_scale`, `weight_scale`, `output_scale`, `accumulators`, `zero_point`, `low` (-128), `high` (127) | `multiplier`, `mantissa` (int32), `shift`, `relative_error`, `outputs` (integers only, halves up), `saturated` |
| `dot_product_width` | `terms`, `bits_a`, `bits_b` (8), `kind_a`, `kind_b` (signed, symmetric, unsigned), `accumulator_bits` | `smallest_sum`, `largest_sum`, `bits_needed`, `fits`, `terms_that_fit` |
| `gptq_row` | `weights` (up to 64), `inputs` (samples by rows), `bits` (4), `scale`, `damping` (0.01 of the mean diagonal) | `integers`, `scale`, `restored`, `output_mse`, `plain_integers`, `plain_output_mse` |
| `smoothquant_scales` | `activation_max`, `weight_max`, `alpha` (0.5) | `scales`, `new_activation_max`, `new_weight_max`, spreads (largest over smallest) before and after |
| `sparse_storage` | `rows`, `columns`, `sparsity`, `value_bits` (16), `pointer_bits` (32) | `nonzeros`, `dense_bytes`, `bytes_by_format`, `best_format`, `best_compression`, `break_even_sparsity`, `operations_left` |

### Several cards together (decision D146, drawer `multi_gpu`, level 33)

Operations of `eng_calc`. Bandwidths are those of one direction of one card; exchanges are assumed free of traffic jams.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `parallel_speedup` | `cards`, `serial_fraction` or `measured_speedup`, `law` (amdahl, gustafson), `overhead` | `serial_fraction`, `speedup`, `efficiency`, `largest_speedup` (null without a limit) |
| `collective_time` | `collective`, `size` (the whole result; for all_to_all the data of a card), `cards`, `bandwidth`, `latency`, `reduce_rate`, `algorithm` (best) | `algorithm`, `time`, `steps`, `bytes_sent_by_a_card`, `latency_part`, `time_by_algorithm`; the doubling algorithms only with a power of 2 |
| `tensor_parallel` | `step_time` (one card), `layers`, `exchanges` (2), `exchange_bytes`, `cards`, `bandwidth`, `latency`, `serial_fraction`, `overlap` | `step_time`, `work_time`, `exchange_time`, `speedup`, `efficiency`, `exchange_share`; ring all-gather |
| `pipeline_parallel` | `stage_times`, `batches`, `transfer_time` | `total_time`, `first_result`, `time_between_results`, `slowest_stage`, `busy_fraction`, `speedup`, `best_speedup` |
| `split_layers` | `layer_sizes`, `memories`, `speeds`, `layer_times` (relative; the sizes if missing) | `layers_by_card`, `first_layer_by_card`, `bytes_by_card`, `free_by_card`, `relative_times`, `slowest_card`, `balance`; exact optimum |
| `proportional_split` | `size`, `speeds`, `memories` | `bytes_by_card`, `fractions`, `time`, `effective_bandwidth`, `time_even_split`, `full_cards` |
| `expert_balance` | `experts`, `used`, `cards`, `expert_bytes`, `layers`, `bandwidth` | `experts_by_card`, `busiest_card_mean`, `even_share`, `slowdown`, `speedup`, `probability_of_busiest`, `read_time`; exact for uniform routing |
| `split_serving` | `arrival_rate`, `prompt`, `output`, `read_speed`, `write_speed`, `utilisation` (0.8), `kv_bytes_per_token`, `bandwidth` | `read_load`, `write_load`, `read_cards`, `write_cards`, `read_to_write_ratio`, `cards_if_shared`, `cache_bytes`, `cache_traffic`, `cache_transfer_time`, `link_load` |

### Architecture of language models (decision D147, drawer `model_architecture`, level 34)

Operations of `eng_calc`. The shape fields have the meaning of the config files of published models; the parameter counts equal those of their weights.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `transformer_parameters` | the shape: `hidden`, `layers`, `heads`, `kv_heads`, `head_dim`, `ffn`, `vocabulary`, `ffn_type` (gated, plain), `norm` (rms, layer), `bias`, `qk_norm`, `tied`, `positions`, `experts`, `experts_used`, `expert_ffn`, `shared_experts`, `dense_layers`, `attention` (standard, latent), `query_rank`, `kv_rank`, `rope_dim` | `parameters`, `active_parameters`, `by_part`, `attention_per_layer`, `kv_elements_per_token` |
| `transformer_operations` | the shape: `hidden`, `layers`, `heads`, `kv_heads`, `head_dim`, `ffn`, `vocabulary`, `ffn_type`, `norm`, `bias`, `qk_norm`, `tied`, `positions`, `experts`, `experts_used`, `expert_ffn`, `shared_experts`, `dense_layers`, `attention`, `query_rank`, `kv_rank`, `rope_dim`; `context` (all the tokens), `tokens` (computed now, 1) | `operations`, `per_token`, `weights`, `attention_scores`, `output_layer`, `training_step` (3 times), `context_where_scores_equal_weights`; softmax and norms not counted |
| `kv_cache_elements` | `layers`, `heads`, `head_dim`, `kv_heads` or `kv_rank` with `rope_dim`, `context`, `window`, `window_layers`, `bits` (16) | `kind`, `elements_per_layer`, `elements_per_token`, `elements`, `bytes`, `share_of_multi_head`, `equivalent_kv_heads` |
| `rope_frequencies` | `dim`, `base` (10000), `scaling` (none, linear, ntk, yarn, llama3), `factor`, `original_context`, `beta_fast` (32), `beta_slow` (1), `low_factor` (1), `high_factor` (4), `position` | `frequencies`, `wavelengths`, `longest_wavelength`, `attention_factor`, `angles` |
| `attention_scores` | `queries`, `keys`, `values` (rows), `causal`, `window`, `slope` (ALiBi), `scale` | `scores`, `weights`, `entropy_bits`, `output`; the last query stands at the last key |
| `alibi_slopes` | `heads`, `distance` | `slopes`, `biases` |
| `normalize_vector` | `values`, `kind` (rms, layer, group, l2), `epsilon` (1e-6), `gain`, `shift`, `groups` | `output`, `divisors`, `means` |
| `moe_routing` | `logits` (a row a token), `used` (2), `normalize` (yes), `capacity_factor` | `experts` (from 1), `weights`, `load`, `distinct_experts`, `largest_load_over_mean`, `balance_loss` (without its coefficient), `capacity`, `dropped` |
| `ssm_scan` | `a`, `b`, `c` (diagonal), `d`, `step`, `inputs`, `state`, `discretization` (zoh, euler_b) | `outputs`, `state`, `memory_steps` |
| `image_patches` | `height`, `width`, `patch`, `merge`, `channels` (3), `hidden`, `frames`, `frame_patch`, `class_tokens`, `max_tokens` | `tokens`, `grid`, `patches`, `size_used`, `values_per_patch`, `embedding_parameters`, `size_that_fits`, `tokens_that_fit` |

### Tokenizers and context (decision D148, drawer `tokenizers`, level 35)

Operations of `eng_calc`. Texts up to 20,000 characters (5,000 to encode). They show and check the algorithms on small vocabularies; the tokenizer of a real model has its own list of merges, which can be passed.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `bpe_train` | `words` (counts) or `text`, `merges` (10), `unit` (character, byte), `end_of_word`, `min_count` | `merges`, `counts`, `vocabulary`, `words`, `tokens_before`, `tokens_after`; ties: the pair met first |
| `bpe_encode` | `text`, `merges`, `unit`, `end_of_word` | `tokens`, `count`, `merges_used` (from 1), `characters_per_token`; words split at the spaces |
| `wordpiece_train` | `words` or `text`, `merges` (10), `prefix` (##) | `merges`, `scores`, `vocabulary`, `words` |
| `wordpiece_encode` | `text`, `vocabulary`, `prefix`, `unknown` | `tokens`, `count`, `unknown_words`; longest match first |
| `unigram_encode` | `text`, `counts` or `log_probabilities` | `tokens`, `count`, `log_probability`, `probability`, `segmentations`, `text_log_probability` (all the cuts), `share_of_best` |
| `utf8_bytes` | `text` or `hex` | `text`, `code_points`, `bytes`, `utf16_units`, `bytes_per_code_point`, `code_points_by_size`, `first` (50) |
| `token_statistics` | `tokens` or `counts`, `characters` | `tokens`, `different`, `type_token_ratio`, `entropy_bits`, `fixed_length_bits`, `characters_per_token`, `bits_per_character`, `seen_once`, `most_frequent` |
| `vocabulary_growth` | `vocabulary`, `exponent`, `top`, `rank`, `total`; `k`, `beta`; `sizes`, `different` | `most_frequent_share`, `coverage`, `share_of_rank`, `times_of_rank`; `k`, `beta`, `different_tokens` |
| `chunk_plan` | `tokens`, `chunk`, `overlap`, `minimum`, `bytes_per_chunk` | `chunks`, `step`, `last_chunk`, `stored_tokens`, `repeated_fraction`, `starts` (20), `last_joined`, `index_bytes` |
| `token_budget` | `tokens`, or `characters` with `characters_per_token`, or `words` with `tokens_per_word`; `context`, `system`, `output`, `input_price`, `output_price`, `cached`, `cached_price`, `requests` | `text_tokens`, `input_tokens`, `total_tokens`, `room_for_text`, `fits`, `parts`, `context_used`, `cost`, `total_cost` |

### Sampling and quality of the answers (decision D149, drawer `sampling_quality`, level 36)

Operations of `eng_calc`. A quantity that is infinite or has no value is null, with a warning.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `sampling_distribution` | `logits` or `probabilities`, `tokens`, `temperature` (0: the largest), `top_k`, `top_p`, `min_p`, `typical_p`, `order` (temperature_first, temperature_last), `previous`, `repetition_penalty`, `presence_penalty`, `frequency_penalty` | `probabilities`, `kept`, `entropy_bits`, `entropy_bits_before`, `mass_removed`; penalties, top_k, typical_p, top_p, min_p in this order |
| `perplexity` | `log_probabilities`, `probabilities` or `loss`, `base` (e), `tokens`, `characters` | `loss_nats`, `bits_per_token`, `perplexity`, `mean_probability`, `text_log_probability`, `bits_per_character` |
| `distribution_distance` | `p` or `p_logits`, `q` or `q_logits` | `kl_pq_bits`, `kl_qp_bits`, `jensen_shannon_bits`, `jensen_shannon_distance`, `total_variation`, `hellinger`, `same_first`, `acceptance_as_draft` |
| `beam_search` | `start`, `transitions`, `length`, `beams` (2), `length_penalty` (0), `end` | `sequence` (from 1), `log_probability`, `probability`, `greedy_sequence`, `greedy_probability` |
| `calibration` | `confidences`, `correct`, `bins` (10) | `expected_calibration_error`, `maximum_calibration_error`, `brier_score`, `log_loss`, `mean_confidence`, `accuracy`, `bins` |
| `compare_models` | `a` and `b`, or `both`, `only_a`, `only_b`, `neither`; `confidence` (0.95) | `accuracy_a`, `accuracy_b`, `interval_a`, `interval_b` (Wilson), `difference`, `difference_interval`, `only_a`, `only_b`, `p_value` (exact), `chi_square_p_value`, `significant` |
| `arena_rating` | `rating_a`, `rating_b`, `score`, `k_factor` (32), or `wins`, `names`, `mean_rating` (1500) | `expected_a`, `expected_b`, `new_rating_a`, `new_rating_b`; `ratings`, `expected_scores`, `win_rates` |
| `text_overlap` | `candidate`, `references`, `unit` (word, character), `case` (keep, ignore), `max_n` (4) | `bleu` (no smoothing), `ngram_precisions`, `brevity_penalty`, `rouge_1`, `rouge_2`, `rouge_l`, `edit_distance`, `error_rate`, `exact_match`; the best reference for each |
| `pass_at_k` | `samples`, `correct`, `k`, or `probability` with `k` | `pass_at_k`, `by_problem`; `at_least_one`, `all`, `majority`, `expected_tries` |
| `judge_agreement` | `table`, or `a` and `b`; `weights` (none, linear, quadratic) | `agreement`, `agreement_by_chance`, `kappa`, `labels`, `answers` |

### Training of neural networks (decision D150, drawer `model_training`, level 37)

Operations of `eng_calc`. Losses use natural logarithms; the gradients returned are those of the loss.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `optimizer_step` | `parameters`, `gradients` (one step or a list of steps), `optimizer` (adamw), `learning_rate`, `momentum`, `nesterov`, `beta1` (0.9), `beta2` (0.999; lion 0.99), `epsilon` (1e-8), `weight_decay` (adamw 0.01, others 0), `max_norm` | `parameters`, `path` and `gradient_norms` (last 50 steps), `steps_clipped`; rules of torch.optim |
| `learning_rate_schedule` | `kind` (cosine), `peak`, `minimum`, `warmup`, `total`, `every`, `factor`, `power`, `steps` | `steps`, `learning_rates`, `mean`, `last` |
| `training_run` | `examples`, `tokens_per_example`, `batch`, `accumulation`, `cards`, `epochs`, `parameters` (6 operations each and token) or `operations_per_token`, `compute`, `efficiency`, `card_power`, `energy_price` (a kWh), `card_price_per_hour`, `reference_batch`, `reference_rate`, `scaling` (linear, sqrt) | `effective_batch`, `steps_per_epoch`, `steps`, `tokens`, `operations`, `time`, `card_hours`, `tokens_per_second`, `energy_kwh`, `cost`, `learning_rate` |
| `training_memory` | `parameters`, `trainable`, `weight_bits` (16), `gradient_bits` (16), `master_bits` (32), `state_bits` (32), `states` (2), `layers`, `hidden`, `heads`, `sequence`, `batch`, `activation_bits` (16), `checkpointing` (none, selective, full), `cards`, `zero_stage` (0 to 3), `available` | a card: `weights`, `gradients`, `optimizer`, `activations`, `total`, `total_gib`, `bytes_per_parameter`, `fits` |
| `scaling_law` | `parameters` and `tokens`, or `operations` alone or with one of them; `e`, `a`, `b`, `alpha`, `beta` | `loss`, `loss_from_size`, `loss_from_data`, `parameters`, `tokens`, `operations`, `tokens_per_parameter`, `best_parameters`, `best_tokens`, `best_loss` |
| `lora_size` | `shapes`, `copies`, `rank`, `alpha`, `rank_scaling` (rank, sqrt_rank), `parameters`, `bits` (16) | `trainable`, `by_matrix`, `share_of_the_matrices`, `share_of_the_model`, `scaling`, `bytes`, `rank_with_the_same_size` |
| `distillation_loss` | `teacher_logits`, `student_logits`, `temperature`, `label` (from 1), `soft_weight` (0.5 with a label) | `loss`, `soft_loss` (with T^2), `hard_loss`, `gradient`, `teacher`, `student` |
| `preference_loss` | `chosen`, `rejected`, `reference_chosen`, `reference_rejected`, `beta` (0.1), `label_smoothing` | `loss`, `by_pair`, `margins`, `accuracy`, `gradient_chosen` (the opposite for the rejected), `reward_chosen`, `reward_rejected` |
| `advantages` | `rewards`, `values`, `gamma` (0.99), `lam` (0.95), `kind` (gae, group), `final_value` | `advantages`, `returns`, `deltas`; for a group `mean`, `std` |
| `ppo_loss` | `new`, `old`, `advantages`, `clip` (0.2), `normalize` | `loss`, `ratios`, `gradient_new`, `clipped_fraction`, `approximate_kl` |
| `model_merge` | `models`, `weights`, `method` (average, slerp, task), `base`, `t` (0.5) | `merged`, `distances`; for slerp `angle_degrees`, `cosine` |
| `checkpoint_interval` | `save_time`, `failure_time`, `machines`, `restart_time`, `interval`, `work_time` | `interval`, `best_interval`, `simple_rule`, `time_between_failures`, `slowdown`, `best_slowdown`, `wasted_fraction`, `total_time`, `expected_failures` |

### Embeddings and search (decision D151, drawer `retrieval`, level 38)

Operations of `eng_calc`. Items without `names` are numbered from 1. Up to 2,000 vectors or documents.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `vector_similarity` | `query`, `vectors`, `metric` (cosine, dot, euclidean), `dimensions`, `top` (10), `names` | `ranking`, `scores`, `angles_degrees`, `dot`, `euclidean`, `norms`, `query_norm` |
| `mmr_select` | `query`, `vectors`, `count` (5), `balance` (0.5), `names` | `chosen`, `scores`, `similarity_to_query` |
| `bm25_scores` | `query`, `documents`, `method` (bm25, tf_idf), `k1` (1.2), `b` (0.75), `names`, `top` (10) | `ranking`, `scores`, `idf`, `documents_with_word`, `mean_length`; words in small letters, no stemming |
| `rank_fusion` | `rankings` with `k` (60), or `scores`; `weights` | `ranking`, `scores`, `found_by` |
| `retrieval_metrics` | `rankings`, `relevant`, `k` (10), `gain` (exponential, linear) | means of `precision`, `recall`, `hit`, `reciprocal_rank`, `average_precision`, `ndcg`; `queries`, `by_query` |
| `index_size` | `vectors`, `dimensions`, `kind`, `links` (32), `parts` (8), `code_bits` (8), `lists`, `id_bytes` (8), `text_bytes` | `bytes_per_vector`, `shared_bytes` (centres), `index_bytes`, `index_gib`, `compression`, `with_text_bytes` |
| `search_cost` | `vectors`, `dimensions`, `bytes_per_value` (4), `bandwidth`, `queries`, `lists`, `probes`, `links`, `search_width` (64) | `comparisons`, `share_of_vectors`, `best_lists`, `comparisons_with_best_lists`, `levels`, `vectors_by_level`, `bytes_read`, `time`, `queries_per_second`, `total_time` |
| `product_quantization` | `vectors`, `codebooks`, `query` | `codes` (from 1), `restored`, `mse`, `bits_per_vector`, `tables`, `estimated_distances`, `true_distances` (squared) |
| `maxsim_score` | `query`, `document`, `normalize` (yes) | `score`, `mean`, `best_similarity`, `best_token` |
| `contrastive_loss` | `queries` and `documents`, or `similarities`; `temperature` (0.05), `symmetric` | `loss`, `loss_by_chance`, `accuracy`, `right_probability` |

### Basic and generative neural networks (decision D152, drawer `neural_networks`, level 39)

Operations of `eng_calc`, for small examples with every number visible. Matrices are lists of rows, one row for each output.

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `activation_value` | `x`, `function`, `slope` (0.01, leaky_relu) | `values`, `derivatives` |
| `network_pass` | `input`, `layers` (`weights`, `bias`, `activation`), `target`, `loss` (squared, cross_entropy, binary), `learning_rate` | `output`, `signals`, `loss`, `gradients`, `input_gradient`, `new_layers` |
| `weight_init` | `inputs`, `outputs`, `kernel` (square if a number), `groups`, `method` (he, xavier, lecun), `function`, `slope`, `layers` | `fan_in`, `fan_out`, `gain`, `std`, `uniform_bound`, `signal_ratio` (mean square of a layer over the one before), `signal_after_layers` |
| `convolution_stack` | `size`, `channels` (3), `layers` (`kernel`, `stride`, `padding`, `dilation`, `groups`, `channels`, `bias`, `kind`, `output_padding`) | `size`, `channels`, `values`, `parameters`, `multiplications`, `receptive_field` (null after a transposed layer), `by_layer` |
| `convolve_2d` | `image`, `kernel`, or `pool` (max, mean) with `pool_size` (2); `stride`, `padding`, `dilation` | `output`, `rows`, `columns`; the kernel is not flipped |
| `recurrent_cell` | `kind` (lstm, gru, rnn), `inputs`, `input_weights`, `hidden_weights`, `bias`, `hidden`, `cell`; or `input_size`, `hidden_size`, `layers`, `both_ways` | `outputs`, `hidden`, `cell`; `parameters`, `first_layer`, `other_layers`, `output_size`; equations and order of the gates of PyTorch |
| `classification_scores` | `table`, or `truth` and `predicted`; `beta` (1) | `accuracy`, `balanced_accuracy`, `macro_precision`, `macro_recall`, `macro_f`, `weighted_f`, `matthews`, `by_class` |
| `roc_curve` | `scores`, `labels`, `threshold` | `auc`, `average_precision`, `best_threshold`, `best_true_positive_rate`, `best_false_positive_rate`, `positive_share`, `points` (threshold, false and true positive rate), `at_threshold` |
| `diffusion_schedule` | `kind` (linear, scaled_linear, cosine, flow), `steps` (1000), `beta_start` (1e-4), `beta_end` (0.02), `at`, `shift` | `at`, `signal`, `noise`, `beta`, `alpha_bar`, `snr_db`, `equal_step`, `last_signal` |
| `diffusion_step` | `sample`, `prediction`, `unconditional`, `guidance`, `predicts` (noise, clean, velocity), `method` (diffusion, flow), `alpha_bar`, `alpha_bar_next` (1), `eta`, `noise`, `sigma`, `sigma_next` | `guided_prediction`, `clean`, `noise`, `next`, `added_noise` |
| `vae_loss` | `mean`, `log_variance`, `input`, `output`, `reconstruction` (squared: half the sum; binary), `beta`, `noise` | `kl`, `kl_by_dimension`, `unused_dimensions`, `reconstruction`, `loss`, `sample` |
| `audio_frames` | `duration`, `sample_rate`, `window`, `hop`, `fft_size`, `centered`, `mel_bands`, `low`, `high`, `mel_scale` (htk, slaney), `reduction`, `bits` (16) | `samples`, `window_samples`, `hop_samples`, `frames`, `frames_per_second`, `bins`, `bin_width`, `tokens`, `bytes`, `mel_centres`, `mel_values` |

### Measurement uncertainty and tolerances (decision D153, drawer `uncertainty_tolerances`, level 40)

Operations of `eng_calc`. Values are pure numbers in one unit chosen by the caller. `expression` is read by the AST sandbox (names of `inputs`, usual functions).

| Operation | Fields | Keys of `result` and rules |
|---|---|---|
| `standard_uncertainty` | `readings`, `half_width` with `distribution` (rectangular, triangular, u_shaped), `resolution`, `expanded` with `k` (2), `confidence` (0.95) | `mean`, `standard_deviation`, `type_a`, `readings`, `from_limits`, `from_resolution`, `from_certificate`, `u`, `effective_dof` (null: infinite), `coverage_factor`, `expanded_uncertainty` |
| `coverage_factor` | `dof` with `u`, or `components`; `confidence` | `dof`, `k`, `k_whole_dof` (rounded down, as in the GUM), `u`, `expanded` |
| `uncertainty_budget` | `expression`, `inputs`, `correlations`, `confidence`, `second_order` | `value`, `u`, `relative_u`, `sensitivities`, `contributions`, `shares`, `second_order_variance`, `effective_dof`, `coverage_factor`, `expanded` |
| `uncertainty_monte_carlo` | `expression`, `inputs`, `correlations`, `confidence`, `trials` (20000), `seed` (1) | `mean`, `median`, `u`, `low`, `high`, `shortest_interval`, `trials`, `u_of_the_mean`; the same seed gives the same numbers |
| `round_uncertainty` | `value`, `u`, `digits` (2), `rounding` (nearest, up) | `value`, `u`, `text`, `short`, `decimals` |
| `compare_results` | `values`, `uncertainties`, `k` (2), `reference`, `reference_uncertainty` | `weighted_mean`, `u_of_the_mean`, `chi_square`, `probability`, `birge_ratio`, `en`, `agree` |
| `conformity` | `value`, `u`, `lower`, `upper`, `k` (2), `risk` (0.05) | `probability_inside`, `value_inside`, `decision` (conforms, does_not_conform, undecided), `guard_band`, `acceptance_limits`, `capability_ratio` |
| `process_capability` | `chart`, `data`, `lower`, `mean`, `sigma`, `target`, `upper`, `weight` | `mean`, `sigma`, `cp`, `cpk`, `cpm`, `ppm_below`, `ppm_above`, `ppm_outside`, `sigma_level`, `outside_seen`, `range_mean`, `range_upper`, `range_lower`, `range_out`, `centre`, `lower_limits`, `upper_limits`, `points`, `out_of_control`, `long_runs`, `ok` |
| `tolerance_stack` | `parts` (`nominal`, `tolerance` or `plus` and `minus`, `direction`, `count`), `lower`, `upper`, `sigma_level` (3) | `nominal`, `middle`, `worst_case`, `smallest`, `largest`, `root_sum_square`, `statistical_range`, `shares`, `always_inside`, `ppm_outside` |
| `fit_limits` | `nominal`, `hole_upper`, `hole_lower`, `shaft_upper`, `shaft_lower`, `sigma_level` (3) | `kind` (clearance, transition, interference), `largest_clearance`, `smallest_clearance`, `mean_clearance`, `hole`, `shaft`, `hole_tolerance`, `shaft_tolerance`, `fit_tolerance`, `interference_probability` |

### Projects: guided designs and chains of calculations (decision D154, drawer `projects`, level 1)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `project_list` | `profession`, `search` | the projects, by profession or by English words in search. Result: `projects`, `count`, `professions` |
| `project_guide` | `id` | id: the inputs to ask the user, the steps and why, what is not computed. Every step has its `formula` with the `variables`, or its `fixed` values. Result: `id`, `title`, `goal`, `inputs`, `steps`, `not_covered`, and `checked_against` when a published example was compared |
| `project_run` | `id`, `use_examples`, `values` | id and values {input: value}: runs every step; use_examples yes only for a demonstration. Result: `id`, `title`, `inputs`, `steps`, `count` |
| `chain_run` | `steps` | steps [{"name": "pipe", "operation": "fluid_pipe", "params": {...}}, {"name": "pump", "operation": "pump_system", "params": {"mode": "power", "H": "$pipe.h_friction", ...}}]; "$name.field" is a result of an earlier step; tool for a step outside eng_calc, such as math_eval with expr and variables. Result: `steps`, `count` |

### Shared by many projects: operating point, duty cycle, load combinations, heating, motor choice, costs (decision D155, drawer `design_common`, level 41)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `operating_point` | `curve_1`, `curve_2`, `x_max`, `x_min` | where curve_1 and curve_2 meet (pump and pipes, motor and load): points [[x, y], ...] or coefficients [a0, a1, a2]; x_min, x_max. Result: `x`, `y`, `points` |
| `duty_cycle` | `capacity`, `exponent`, `life_target`, `segments`, `usable_fraction` | segments [[value, time], ...]: mean, rms, equivalent of order exponent (3), peak; capacity (Ah with currents in A) gives the hours, life_target the capacity needed. Result: `mean`, `rms`, `equivalent`, `exponent`, `peak`, `period`, `total`, `runtime_hours`, `runtime_days`, `capacity_needed` |
| `load_combinations` | `accidental`, `gamma_g`, `gamma_g_favourable`, `gamma_q`, `permanent`, `variable` | permanent and variable [{value, psi0, psi1, psi2}]: ultimate, characteristic, frequent, quasi-permanent; gamma_g 1.35, gamma_q 1.5. Result: `ultimate_max`, `ultimate_min`, `characteristic`, `frequent`, `quasi_permanent`, `accidental` |
| `part_cost` | `cycle_time`, `extra_cost`, `lot`, `machine_rate`, `margin`, `material_mass`, `material_price`, `operator_rate`, `operator_share`, `scrap_rate`, `setup_time`, `tool_cost` | cost and price of a part: cycle_time, setup_time, lot, machine_rate and operator_rate per hour, material_mass, material_price, scrap_rate, margin. Result: `material`, `machining`, `setup`, `scrap`, `unit_cost`, `price`, `lot_cost`, `lot_hours` |
| `thermal_rise` | `ambient`, `capacity`, `limit`, `off_time`, `on_time`, `power`, `resistance`, `time` | heating of a motor or an oil bath: power lost, resistance (K/W), capacity (J/K), time, ambient (C), on_time and off_time, limit (C). Result: `time_constant`, `steady_rise`, `steady_temperature`, `rise`, `temperature`, `peak_temperature`, `valley_temperature`, `time_to_limit`, `continuous_power` |
| `stiffness_chain` | `force`, `mass`, `springs_parallel`, `stiffnesses` | stiffnesses {name: N/m} in series, springs_parallel; force, mass: which part gives way. Result: `stiffness`, `shares`, `weakest`, `deflection`, `frequency` |
| `motor_selection` | `efficiency`, `load_inertia`, `max_speed`, `motor_inertia`, `peak_torque`, `rated_torque`, `ratio`, `segments` | segments [{time, speed_start, speed_end (rad/s), torque}] at the load, load_inertia, motor_inertia, ratio, efficiency; rated_torque, peak_torque, max_speed to check. Result: `rms_torque`, `peak_torque`, `peak_power`, `motor_speed`, `torques`, `cycle_time`, `inertia_ratio`, `ratio_for_acceleration`, `checks`, `suitable` |
| `cost_estimate` | `contingency`, `items`, `overhead`, `vat` | items [[description, quantity, unit price], ...], contingency, overhead and vat as shares. Result: `rows`, `works`, `contingency`, `overhead`, `taxable`, `vat`, `total`, `largest` |

### Bearings, bushings, shafts and drives: wear, critical speed, chains, worm and bevel gears, keys, brakes (decision D156, drawer `bearings_drives`, level 42)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `shaft_reactions` | `forces`, `support_a`, `support_b` | support_a, support_b, forces [{x, y, z, moment_y, moment_z}]: load on each bearing and largest bending moment. Result: `reaction_a`, `reaction_b`, `a_components`, `b_components`, `bending_max`, `bending_at` |
| `critical_speed` | `E`, `L`, `d`, `d_i`, `masses`, `n`, `rho` | d, L, masses [[kg, position]], n: whirling speed of a shaft on two bearings. Result: `critical_speed`, `critical_rpm`, `shaft_alone_rpm`, `speed_ratio` |
| `bushing_wear` | `F`, `L`, `cycles_per_second`, `d`, `life_required`, `mu`, `n`, `p_limit`, `pv_limit`, `swing_deg`, `v_limit`, `wear_allowed`, `wear_rate` | F, d, L, n or swing_deg with cycles_per_second; wear_rate in mm3/(N m), wear_allowed: life in hours; p_limit, v_limit, pv_limit (MPa m/s). Result: `pressure`, `speed`, `pv`, `wear_per_1000_hours`, `life_hours`, `wear_at_life`, `friction_torque`, `friction_power`, `checks`, `suitable` |
| `bearing_spectrum` | `C`, `C0`, `a1`, `life_required`, `segments`, `static_load`, `type` | segments [[load, speed, share of the time], ...], type ball or roller, C, C0, life_required: equivalent load, life, static safety. Result: `equivalent_load`, `mean_rpm`, `exponent`, `life_hours`, `C_required`, `static_safety` |
| `linear_motion` | `C`, `E`, `F`, `efficiency`, `expansion`, `free_length`, `kind`, `lead`, `n`, `nut_stiffness`, `preload`, `rho`, `root_diameter`, `speed`, `support`, `support_stiffness`, `temperature_rise`, `type` | kind screw (F, lead, C, n, root_diameter, free_length, support; nut_stiffness, support_stiffness, preload, temperature_rise) or guide (C, F, type, speed): life in km, torque, buckling, critical speed, stiffness. Result: `torque`, `screw_rpm`, `power`, `life_km`, `buckling_load`, `buckling_safety`, `critical_rpm`, `life_hours`, `preload_torque`, `screw_stiffness`, `stiffness`, `deflection`, `thermal_growth` |
| `chain_drive` | `P`, `breaking_load`, `center`, `n1`, `pitch`, `service_factor`, `z1`, `z2` | pitch, z1, z2, n1, P, center, breaking_load: links, speed, pull, safety. Result: `d1`, `d2`, `ratio`, `speed_variation`, `speed`, `pull`, `safety`, `links`, `links_even`, `center_exact` |
| `worm_gear` | `P`, `T1`, `alpha_deg`, `d1`, `m`, `mu`, `n1`, `z1`, `z2` | m, z1, z2, d1, mu, T1 or P with n1: ratio, efficiency, self-locking, forces, heat. Result: `ratio`, `lead_angle_deg`, `center_distance`, `efficiency`, `back_efficiency`, `self_locking`, `sliding_speed`, `T2`, `worm_tangential`, `wheel_tangential`, `radial`, `heat` |
| `bevel_gear` | `P`, `T1`, `alpha_deg`, `b`, `m`, `n1`, `shaft_angle_deg`, `z1`, `z2` | m, z1, z2, shaft_angle_deg, b, T1: cone angles and forces. Result: `ratio`, `cone_angle_1_deg`, `cone_angle_2_deg`, `cone_distance`, `d1`, `d2`, `mean_diameter_1`, `tangential`, `radial_1`, `axial_1` |
| `gear_contact` | `E1`, `E2`, `T1`, `alpha_deg`, `b`, `load_factor`, `m`, `nu1`, `nu2`, `sigma_allow`, `z1`, `z2` | m, z1, z2, b, T1, sigma_allow: contact stress of the teeth (pitting). Result: `contact_stress`, `tangential`, `Z_H`, `Z_E`, `safety` |
| `key_joint` | `T`, `b`, `contact_height`, `d`, `h`, `kind`, `l`, `load_share`, `p_allow`, `tau_allow`, `teeth` | kind key (d, T; b and h from DIN 6885 when missing, l) or spline (teeth, contact_height): size, pressure, shear, length. Result: `tangential`, `bearing_pressure`, `shear_stress`, `length_for_p_allow`, `length_for_tau_allow`, `b`, `h`, `t1`, `t2`, `shaft_over_key`, `key_length` |
| `brake_clutch` | `F`, `cp`, `faces`, `heated_mass`, `inertia`, `kind`, `load_torque`, `mu`, `omega`, `r`, `r_i`, `r_o`, `theory`, `torque_needed`, `wrap_deg` | kind disc (r_o, r_i, faces, theory), band (wrap_deg, r) or block (r); mu, F or torque_needed; inertia and omega: stop time and heat. Result: `mean_radius`, `torque`, `pressure_max`, `stop_time`, `turns_to_stop`, `heat`, `temperature_rise`, `tension_ratio`, `force_needed` |
| `rope_drum` | `breaking_load`, `drum_diameter`, `drum_length`, `load`, `parts`, `rope_diameter`, `rope_length`, `sheave_efficiency`, `speed` | load, parts (falls of rope), rope_diameter, drum_diameter, breaking_load, speed, rope_length with drum_length. Result: `rope_pull`, `reeving_efficiency`, `drum_torque`, `diameter_ratio`, `safety`, `drum_rpm`, `power`, `turns_per_layer`, `layers` |

### Constructions: columns and scaffolds, snow and wind, footings, soils, walls, concrete, timber, stairs (decision D157, drawer `constructions`, level 43)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `column_resistance` | `A`, `E`, `I`, `K`, `L`, `N`, `curve`, `end`, `fy`, `gamma_M1` | A, I, L, end or K, fy, curve a0, a, b, c or d, gamma_M1, N: resistance of a real column or scaffold post. Result: `N_b_Rd`, `chi`, `relative_slenderness`, `slenderness`, `N_cr`, `utilisation` |
| `snow_wind_load` | `air_density`, `area`, `b_lower`, `b_upper`, `cd`, `cp`, `drop`, `exposure`, `k_r`, `mode`, `q_ground`, `roof_deg`, `terrain`, `thermal`, `topography`, `v_ref`, `valley`, `z`, `z_0`, `z_min` | mode snow (q_ground, roof_deg) or wind (v_ref, terrain I to V, z, cp, area). Result: `shape_coefficient`, `load`, `reference_pressure`, `exposure_coefficient`, `peak_pressure`, `force` |
| `footing_pressure` | `B`, `L`, `M_B`, `M_L`, `N`, `q_allow` | B, L, N, M_B, M_L: pressure under a footing, lift, effective area. Result: `eccentricity_B`, `eccentricity_L`, `mean_pressure`, `max_pressure`, `min_pressure`, `contact_share`, `effective_B`, `effective_L`, `effective_pressure`, `utilisation` |
| `bearing_capacity` | `B`, `H`, `L`, `N`, `c`, `c_u`, `depth`, `gamma`, `gamma_R`, `gamma_deep`, `phi_deg`, `q` | B, L, depth, gamma (N/m3), phi_deg with c or c_u, H and N, gamma_R: limit pressure of the soil (EN 1997-1 annex D). Result: `N_q`, `N_c`, `N_gamma`, `s_q`, `s_c`, `s_gamma`, `i_q`, `i_c`, `i_gamma`, `bearing_capacity`, `design_capacity`, `capacity_force`, `utilisation` |
| `soil_settlement` | `B`, `E_s`, `L`, `layers`, `nu`, `q`, `shape_factor`, `step` | q, B with E_s, or L with layers [[thickness, oedometric modulus], ...]. Result: `settlement`, `by_layer`, `depth` |
| `earth_pressure` | `H`, `backfill_deg`, `c`, `delta_deg`, `gamma`, `gamma_sat`, `phi_deg`, `q`, `state`, `wall_deg`, `water_depth` | H, gamma (N/m3), phi_deg, delta_deg, backfill_deg, wall_deg, c, q, water_depth with gamma_sat, state active, at_rest or passive. Result: `coefficient`, `soil_force`, `water_force`, `total_force`, `arm`, `pressure_at_base`, `horizontal`, `vertical` |
| `retaining_wall` | `B`, `mu`, `passive`, `q_allow`, `thrust`, `thrust_arm`, `vertical_arm`, `vertical_thrust`, `weights` | weights [[N/m, distance from the toe], ...], thrust, thrust_arm, B, mu: overturning, sliding, pressure. Result: `overturning_safety`, `sliding_safety`, `vertical_load`, `resultant_from_toe`, `eccentricity`, `max_pressure`, `pressure_utilisation` |
| `concrete_section` | `A_s`, `A_s2`, `M`, `V`, `alpha_cc`, `b`, `d`, `d_2`, `f_ck`, `f_yk`, `gamma_c`, `gamma_s`, `h` | b, h, d, f_ck, f_yk, A_s, A_s2, M, V: bending resistance, steel needed, shear without stirrups. Result: `f_cd`, `f_yd`, `A_s_required`, `x_over_d_needed`, `M_Rd`, `neutral_axis`, `x_over_d`, `steel_yields`, `bending_utilisation`, `V_Rd_c`, `shear_utilisation`, `A_s_min` |
| `timber_beam` | `E`, `F`, `L`, `b`, `f_mk`, `f_vk`, `gamma_M`, `h`, `k_cr`, `k_crit`, `k_def`, `k_mod`, `q`, `q_service` | b, h, L, q or F, f_mk, f_vk, k_mod, E, q_service, k_def: bending, shear, deflection. Result: `bending_stress`, `shear_stress`, `f_md`, `f_vd`, `bending_utilisation`, `shear_utilisation`, `deflection`, `final_deflection`, `span_over_deflection` |
| `stairs_ramp` | `going`, `height`, `max_slope`, `rise`, `run` | height with rise and going (stairs) or run, max_slope (ramp). Result: `risers`, `rise`, `treads`, `going`, `blondel`, `run`, `angle_deg`, `slope`, `run_needed`, `ramp_length`, `slope_allowed`, `ramp_length_needed` |
| `facade_anchors` | `anchor_capacity`, `area`, `height`, `safety`, `spacing_x`, `spacing_y`, `width`, `wind_pressure` | wind_pressure, anchor_capacity, spacing_x and spacing_y, area: anchors of a scaffold or a facade. Result: `area_per_anchor`, `force_per_anchor`, `safety`, `anchors` |
| `slope_stability` | `c`, `gamma`, `phi_deg`, `slope_deg`, `water_ratio`, `z` | slope_deg, phi_deg, c, gamma, z, water_ratio: long uniform slope. Result: `safety` |

### Surveying and maps: distances on the Earth, UTM, traverses, earthwork, weighted areas, altitude, tides (decision D158, drawer `surveying`, level 44)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `geodesic` | `from`, `speed`, `to`, `waypoints` | from, to or waypoints; speed: shortest distance, course, constant-course distance. Result: `distance`, `nautical_miles`, `initial_bearing_deg`, `final_bearing_deg`, `rhumb_distance`, `rhumb_bearing_deg`, `hours`, `legs` |
| `map_projection` | `easting`, `hemisphere`, `northing`, `point`, `zone` | point to UTM, or zone, easting, northing, hemisphere back. Result: `zone`, `hemisphere`, `easting`, `northing`, `epsg`, `latitude`, `longitude` |
| `traverse` | `angle_unit`, `end`, `legs`, `start` | legs [[length, azimuth from north], ...], start, end, angle_unit deg or gon: misclosure, adjusted points, area. Result: `misclosure`, `misclosure_east`, `misclosure_north`, `length`, `precision`, `points`, `area` |
| `earthwork` | `cell_x`, `cell_y`, `grid`, `level`, `sections`, `swell`, `truck_volume` | sections [[distance, cut area, fill area], ...] or grid of heights with cell_x, cell_y, level; swell, truck_volume. Result: `cut`, `fill`, `net`, `loose_volume`, `trucks` |
| `weighted_area` | `price_per_area`, `rooms` | rooms [[name, area, weight], ...], price_per_area: commercial area of a property. Result: `weighted_area`, `real_area`, `rows`, `value` |
| `standard_atmosphere` | `altitude`, `pressure`, `sea_level_pressure`, `temperature` | altitude or pressure, sea_level_pressure, temperature: pressure, density, height. Result: `altitude`, `pressure`, `temperature`, `density`, `density_ratio` |
| `tide_height` | `chart_depth`, `constituents`, `depth_needed`, `hours`, `mean_level`, `time` | mean_level, constituents [[amplitude, period, phase deg], ...], time, hours, chart_depth with depth_needed. Result: `height`, `highest`, `lowest`, `turns`, `share_of_time_passable` |

### Power electronics and circuit boards: converters, MOSFET, tracks, impedance, circuits, noise, filters, antennas (decision D159, drawer `power_boards`, level 45)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `switching_converter` | `C`, `I_out`, `L`, `V_drop`, `V_in`, `V_out`, `efficiency`, `esr`, `f`, `ripple_ratio`, `ripple_voltage`, `type` | type buck, boost, buck_boost; V_in, V_out, I_out, f, ripple_ratio or L, ripple_voltage or C, esr: duty, inductor, capacitor, peaks. Result: `duty`, `inductance`, `ripple_current`, `inductor_mean`, `inductor_peak`, `inductor_rms`, `discontinuous_below`, `input_current`, `capacitance`, `capacitor_rms`, `ripple_voltage` |
| `mosfet_losses` | `C_oss`, `I`, `Q_g`, `Q_rr`, `R_ds_on`, `R_th`, `V`, `V_gate`, `ambient`, `duty`, `f`, `t_fall`, `t_rise` | V, I, R_ds_on, duty, f, t_rise, t_fall, Q_g, V_gate, R_th, ambient: losses and junction temperature. Result: `conduction`, `switching`, `gate`, `recovery`, `output_capacitance`, `total`, `junction_temperature` |
| `pcb_track` | `I`, `ambient`, `board_thickness`, `dT`, `layer`, `length`, `plating`, `thickness`, `via_drill`, `width` | I, dT, layer outer or inner, thickness, width, length, via_drill: width, heating, drop, vias. Result: `width_needed`, `area_needed`, `capacity`, `heating`, `resistance`, `voltage_drop`, `power`, `via_capacity`, `vias`, `via_resistance` |
| `track_impedance` | `Z0`, `Z_diff`, `eps_r`, `height`, `length`, `rise_time`, `spacing`, `thickness`, `type`, `width` | type microstrip or stripline, height, eps_r, width or Z0, rise_time. Result: `width`, `impedance`, `effective_permittivity`, `speed`, `delay`, `capacitance`, `inductance`, `critical_length`, `spacing`, `Z_diff` |
| `preferred_value` | `ratio`, `series`, `value` | value or ratio, series E6, E12, E24, E48, E96. Result: `nearest`, `below`, `above`, `error`, `r1`, `r2`, `ratio` |
| `circuit_solve` | `elements`, `f`, `ground`, `outputs` | elements [{type R, C, L, V, I, opamp or vcvs, nodes, value, name}], ground "0", f: voltages and currents of any linear circuit. Result: `voltages`, `currents`, `nodes` |
| `amplifier_noise` | `R_feedback`, `R_ground`, `R_source`, `bandwidth`, `e_n`, `i_n`, `signal`, `temperature` | R_source, R_feedback, R_ground, e_n (nV/sqrt(Hz)), i_n (pA/sqrt(Hz)), bandwidth, signal. Result: `input_density`, `input_noise`, `output_noise`, `gain`, `shares`, `snr_db` |
| `active_filter` | `C`, `C_1`, `C_2`, `Q`, `f_cut` | f_cut, Q, C or C_1 and C_2: Sallen-Key low-pass. Result: `R1`, `R2`, `C_1`, `C_2`, `f_cut`, `Q` |
| `digital_line` | `V`, `V_low`, `baud`, `bus_capacitance`, `clock`, `divider`, `load_capacitance`, `mode`, `rise_time`, `sink_current`, `stray_capacitance` | mode i2c_pullup (V, bus_capacitance, rise_time), crystal (load_capacitance, stray_capacitance), uart (clock, baud). Result: `r_min`, `r_max`, `possible`, `capacitor`, `register_divider`, `real_baud`, `error` |
| `antenna` | `R`, `X`, `Z0`, `distance`, `f`, `gain_dbi`, `power`, `velocity_factor` | f, velocity_factor, R and X of the antenna, Z0, power with distance: lengths, SWR, field. Result: `wavelength`, `quarter_wave`, `half_wave_dipole`, `reflection`, `swr`, `return_loss_db`, `mismatch_loss_db`, `match`, `power_density`, `field` |
| `strain_bridge` | `V_ex`, `V_ref`, `bits`, `bridge`, `capacity`, `gain`, `gauge_factor`, `poisson`, `rated_output`, `strain` | V_ex, gauge_factor and strain with bridge, or rated_output (mV/V); bits, V_ref, gain, capacity: counts of the converter. Result: `linear_output`, `output`, `output_per_volt`, `step`, `counts`, `resolution` |

### Piston engines: power, cylinder pressure, crank torque, balance, valves, tuned pipes, mixture (decision D160, drawer `piston_engines`, level 46)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `engine_power` | `afr`, `air_density`, `bmep`, `bore`, `brake_efficiency`, `compression_ratio`, `cylinders`, `lhv`, `n`, `power`, `stroke`, `strokes`, `torque`, `volumetric_efficiency` | bore, stroke, cylinders, strokes, n and one of bmep, power, torque or volumetric_efficiency with afr and brake_efficiency: power, torque, consumption. Result: `displacement`, `displacement_cm3`, `piston_speed`, `chamber_volume`, `air_flow`, `fuel_flow`, `specific_consumption`, `power`, `torque`, `bmep`, `power_per_litre` |
| `cylinder_pressure` | `T_intake`, `T_wall`, `afr`, `bore`, `combustion_efficiency`, `compression_ratio`, `duration_deg`, `gamma`, `gas_constant`, `heat_loss`, `ignition_deg`, `lhv`, `n`, `p_intake`, `points`, `rod`, `stroke`, `wiebe_a`, `wiebe_m` | bore, stroke, rod, compression_ratio, n, ignition_deg (-20), duration_deg (50), afr, heat_loss: pressure curve, peak, indicated mean pressure. Result: `peak_pressure`, `peak_angle_deg`, `peak_temperature`, `indicated_work`, `imep`, `indicated_efficiency`, `heat_released`, `heat_to_walls`, `curve` |
| `crank_torque` | `bore`, `curve`, `cylinders`, `firing_angles`, `n`, `p_crankcase`, `reciprocating_mass`, `rod`, `speed_fluctuation`, `stroke` | bore, stroke, rod, n, curve [[deg, Pa], ...] of cylinder_pressure, reciprocating_mass, cylinders, speed_fluctuation: torque, rod force, flywheel. Result: `mean_torque`, `max_torque`, `min_torque`, `energy_swing`, `max_gas_force`, `max_inertia_force`, `max_rod_force`, `torque`, `flywheel_inertia` |
| `engine_balance` | `balance_share`, `crank_angles`, `cylinder_spacing`, `n`, `reciprocating_mass`, `rod`, `stroke` | stroke, rod, n, reciprocating_mass, crank_angles [0, 180, ...], cylinder_spacing, balance_share: shaking forces and couples. Result: `first_order_force`, `second_order_force`, `first_order_couple`, `second_order_couple`, `counterweight`, `along_cylinder`, `across_cylinder` |
| `valve_train` | `bore`, `close_abdc`, `duration_deg`, `exhaust_close_atdc`, `exhaust_open_bbdc`, `flow_coefficient`, `lift`, `moving_mass`, `n`, `open_btdc`, `seat_deg`, `spring_preload`, `spring_rate`, `stem_diameter`, `stroke`, `valve_diameter` | lift, duration_deg or open_btdc and close_abdc, n, valve_diameter, moving_mass, spring_rate, bore, stroke: passage, acceleration, valve float. Result: `duration_deg`, `open_time`, `max_velocity`, `max_acceleration`, `overlap_deg`, `spring_force_needed`, `spring_force`, `float_rpm`, `curtain_area`, `mean_area`, `lift_over_diameter`, `inlet_mach_index` |
| `pipe_tuning` | `area`, `delta_deg`, `exhaust_open_deg`, `gamma`, `gas_temperature`, `harmonic`, `kind`, `length`, `n`, `volume` | kind exhaust, intake_wave or intake_helmholtz; n or length: tuned length or speed. Result: `sound_speed`, `length`, `frequency`, `tuned_rpm` |
| `fuel_mixture` | `C`, `H`, `O`, `ambient`, `dry_o2`, `exhaust_temperature`, `lambda`, `lhv`, `p` | atoms C, H, O of the fuel, lambda or dry_o2, exhaust_temperature with lhv: air needed, exhaust gas, flue loss. Result: `stoichiometric_afr`, `lambda`, `afr`, `fuel_air_ratio`, `dry_co2`, `dry_o2`, `water_per_kg_fuel`, `co2_per_kg_fuel`, `flue_loss`, `combustion_efficiency`, `dew_point`, `condensate_per_kg_fuel`, `efficiency_lhv`, `efficiency_hhv` |

### Boats, aircraft, drones and rockets: stability, resistance, propellers, anchoring, flight, hover, rocket flight (decision D161, drawer `boats_aircraft`, level 47)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `hull_stability` | `KB`, `KG`, `beam`, `draft`, `free_surface_inertia`, `heel_deg`, `length`, `mass`, `moved_distance`, `moved_mass`, `rho`, `waterplane_coefficient`, `waterplane_inertia` | mass, waterplane_inertia or length and beam, draft or KB, KG, heel_deg, moved_mass with moved_distance: GM and righting moment. Result: `displaced_volume`, `BM`, `KM`, `GM`, `GZ`, `righting_moment`, `heel_from_moved_mass_deg` |
| `hull_resistance` | `crouch_c`, `mass`, `mode`, `nu`, `power`, `propulsive_efficiency`, `residuary_coefficient`, `rho`, `roughness_allowance`, `speed`, `waterline_length`, `wetted_area` | mode displacement (speed, waterline_length, wetted_area, residuary_coefficient) or planing (mass, power or speed, crouch_c). Result: `reynolds`, `froude`, `friction_coefficient`, `resistance`, `effective_power`, `shaft_power`, `hull_speed`, `knots`, `speed`, `power` |
| `propeller` | `D`, `K_Q`, `K_T`, `mode`, `n`, `pitch`, `power`, `rho`, `slip`, `thrust`, `v` | mode disc (thrust or power, D, v, rho), coefficients (K_T, K_Q, n, D) or pitch (n, slip, v or pitch). Result: `thrust`, `ideal_power`, `induced_speed`, `disc_loading`, `efficiency`, `advance_ratio`, `torque`, `power`, `pitch` |
| `anchor_chain` | `anchor_mass`, `depth`, `drag_coefficient`, `holding_power`, `horizontal_force`, `weight_per_length`, `wind_area`, `wind_speed` | depth, weight_per_length (N/m in water), horizontal_force or wind_speed with wind_area, anchor_mass with holding_power: chain to let out. Result: `horizontal_force`, `chain_length`, `scope`, `horizontal_distance`, `tension_at_bow`, `holding_force`, `holding_safety` |
| `flight_performance` | `CL_max`, `Cd0`, `S`, `bank_deg`, `battery_energy`, `fuel_mass`, `mass`, `oswald`, `power`, `propeller_efficiency`, `rho`, `span`, `specific_consumption`, `speed` | mass, S, span, Cd0, oswald, CL_max, speed, power, bank_deg, battery_energy or fuel_mass: glide, stall, power, climb, range. Result: `aspect_ratio`, `best_glide`, `best_glide_speed`, `min_drag`, `min_sink_speed`, `min_sink`, `min_power`, `stall_speed`, `load_factor`, `drag`, `shaft_power`, `climb_rate`, `range` |
| `multirotor_hover` | `D`, `battery_energy`, `drive_efficiency`, `figure_of_merit`, `mass`, `max_thrust`, `payload`, `rho`, `rotors`, `usable_fraction` | mass, payload, rotors, D, figure_of_merit, battery_energy, max_thrust of a rotor: hover power and time. Result: `thrust_per_rotor`, `ideal_power`, `shaft_power`, `electric_power`, `grams_per_watt`, `hover_minutes`, `thrust_to_weight` |
| `rocket_flight` | `Cd`, `burn_time`, `diameter`, `dry_mass`, `ground_altitude`, `isp`, `launch_deg`, `propellant_mass`, `stages`, `thrust` | dry_mass, propellant_mass, thrust with burn_time or isp, Cd, diameter: speed and height; or stages [[m0, m1, isp], ...]. Result: `delta_v`, `isp`, `burn_time`, `thrust_to_weight`, `burnout_altitude`, `max_speed`, `apogee`, `time_to_apogee`, `downrange`, `by_stage` |

### Forming: sheet metal, deep drawing, injection moulding, casting, welding heat, hardness, tool deflection (decision D162, drawer `forming_molding`, level 48)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `sheet_bend` | `E`, `K`, `Re`, `Rm`, `angle_deg`, `die_width`, `flanges`, `legs_to`, `length`, `r`, `t` | t, angle_deg (how much the sheet turns), r, K, flanges [outer lengths], Rm with length (force), Re (springback): flat length, force, overbend. Result: `K`, `bend_allowance`, `bend_deduction`, `flat_length`, `force`, `die_width`, `smallest_flange`, `springback_ratio`, `final_radius`, `overbend_deg` |
| `sheet_blanking` | `Rm`, `clearance_ratio`, `perimeter`, `shapes`, `shear_factor`, `strip_factor`, `t` | perimeter or shapes [[perimeter, number], ...], t, Rm: force, clearance. Result: `force`, `press_force`, `stripping_force`, `clearance`, `work` |
| `deep_drawing` | `D`, `Rm`, `d`, `first_ratio`, `flange_trim`, `h`, `next_ratio`, `t` | d, h, t, first_ratio, next_ratio, Rm: blank, number of draws, force. Result: `blank_diameter`, `total_ratio`, `draws`, `diameters`, `first_force` |
| `injection_molding` | `cavities`, `cavity_pressure`, `coolant_cp`, `coolant_flow`, `cp`, `criterion`, `diffusivity`, `eject_temperature`, `melt_temperature`, `mold_temperature`, `other_time`, `part_mass`, `part_size`, `projected_area`, `runner_mass`, `safety`, `shrinkage`, `wall` | projected_area, cavities, cavity_pressure; wall, melt_temperature, mold_temperature, eject_temperature, diffusivity; shrinkage with part_size: clamp, cooling, cycle, cavity size. Result: `clamp_force`, `cooling_time`, `cycle_time`, `parts_per_hour`, `shot_mass`, `heat_per_shot`, `cooling_power`, `mold_size` |
| `casting` | `chvorinov`, `density`, `discharge`, `exponent`, `gate_time`, `head`, `riser_ratio`, `shrinkage`, `surface`, `volume` | volume, surface, chvorinov (s/m2), shrinkage, head and gate_time: modulus, riser, solidification, gates. Result: `modulus`, `riser_diameter`, `riser_volume`, `solidification_time`, `feed_volume`, `gate_area` |
| `welding_heat` | `HD`, `I`, `U`, `composition`, `efficiency`, `joint_factor`, `preheat`, `speed`, `thickness` | U, I, speed, efficiency, composition {C, Mn, Cr, Mo, V, Ni, Cu} in %, thickness, preheat, HD (hydrogen of the filler, ml for 100 g): heat input, carbon equivalent, t8/5, preheat needed. Result: `CE_IIW`, `CET`, `heat_input`, `t8_5`, `heat_flow`, `preheat_needed` |
| `hardness_convert` | `HB`, `HRC`, `HV`, `Rm`, `carbon` | one of HV, HB, HRC, Rm; or carbon (%): other scales, strength, hardness after quenching. Result: `HV`, `Rm`, `HRC`, `max_quenched_HRC`, `HB` |
| `tool_deflection` | `E`, `F`, `ap`, `core_ratio`, `d`, `fz`, `holder_stiffness`, `kc`, `mc`, `overhang`, `teeth_engaged`, `tolerance`, `width` | d, overhang, F or kc (chip of 1 mm) with mc, ap, fz, width, holder_stiffness, tolerance: how much a cutter bends. Result: `force`, `stiffness`, `deflection`, `overhang_ratio`, `bending_stress`, `force_allowed` |

### Reliability, maintenance and production: MTBF, redundancy, availability, spares, replacement, lots, OEE, backups (decision D163, drawer `reliability_production`, level 49)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `component_reliability` | `confidence`, `failures`, `hours`, `mtbf`, `scale`, `shape`, `target`, `time`, `units` | mtbf or shape and scale (Weibull), time, target; or a test: hours, failures, confidence. Result: `mean_life`, `scale`, `shape`, `median_life`, `reliability`, `failure_probability`, `failure_rate`, `time_for_target`, `mtbf_lower`, `test_hours`, `mtbf` |
| `system_reliability` | `block`, `common_cause` | block {"series": [0.99, {"parallel": [0.9, 0.9]}, {"k": 2, "of": [...]}]}, common_cause. Result: `reliability`, `failure_probability`, `downtime_hours_per_year` |
| `availability` | `logistic_delay`, `mtbf`, `mttr`, `period`, `preventive_hours`, `target` | mtbf, mttr, logistic_delay, preventive_hours, target: downtime a year, copies needed. Result: `availability`, `downtime_hours_per_year`, `failures_per_year`, `mttr_allowed`, `units_in_parallel` |
| `spare_parts` | `failure_rate`, `mtbf`, `period`, `service_level`, `units` | mtbf or failure_rate, units, period, service_level: spares to keep. Result: `expected_failures`, `spares`, `probability_enough`, `probability_enough_with_one_less` |
| `replacement_age` | `cost_failure`, `cost_planned`, `scale`, `shape` | shape, scale, cost_planned, cost_failure: when to change a part before it breaks. Result: `replace_at`, `cost_rate`, `cost_rate_run_to_failure`, `saving`, `reliability_at_replacement` |
| `inventory_lot` | `demand`, `demand_deviation`, `holding_rate`, `lead_time`, `order_cost`, `periods_per_year`, `service_level`, `unit_cost` | demand a year, order_cost, unit_cost, holding_rate, lead_time, demand_deviation, service_level: lot and reorder point. Result: `lot`, `orders_per_year`, `yearly_cost`, `safety_stock`, `reorder_point` |
| `line_cycle` | `available_time`, `demand`, `downtime`, `good_pieces`, `ideal_cycle`, `pieces`, `planned_time`, `task_times` | available_time, demand, task_times: takt and stations; planned_time, downtime, ideal_cycle, pieces, good_pieces: OEE. Result: `takt_time`, `stations_minimum`, `stations`, `cycle_time`, `balance_efficiency`, `availability`, `performance`, `quality`, `oee` |
| `safety_function` | `beta`, `category`, `ccf_score`, `channels`, `dc`, `mission_time`, `mttf_d`, `mttf_d_2`, `mttf_d_test`, `pfh_parts`, `pl_parts`, `required`, `test_interval` | category B, 1, 2, 3 or 4, mttf_d (years, each channel), dc, ccf_score, mttf_d_test (category 2); or pfh_parts with pl_parts; or channels 1 or 2, beta, test_interval (h): only the number of IEC 62061. required a to e. Result: `pfh_d`, `pfh_range`, `sil_range`, `performance_level` and `reached` (null when a datum is missing), `mttf_d_used` |
| `backup_plan` | `compression`, `copies`, `daily_change`, `daily_kept`, `data`, `keep_fulls`, `rate`, `restore_rate`, `window` | data, daily_change, keep_fulls, daily_kept, compression, rate, window, copies: space and time. Result: `full_size`, `daily_size`, `space`, `full_hours`, `daily_hours`, `restore_hours`, `fits_window` |

### Building services: radiators, heat pumps, ducts, cooling, flues, water demand, sun, batteries, rain, tanks (decision D164, drawer `building_services`, level 50)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `heat_emitter` | `element_power`, `exponent`, `floor_area`, `floor_limit`, `power`, `rated_dT`, `rated_power`, `return`, `room`, `supply` | power, supply, return, room, rated_dT, element_power, floor_area: radiators or heated floor. Result: `mean_difference`, `correction`, `rated_power_needed`, `flow_rate`, `elements`, `floor_flux`, `floor_temperature` |
| `heat_pump` | `bins`, `carnot_share`, `cop`, `electricity_price`, `fuel_efficiency`, `fuel_price`, `heat`, `mode`, `sink`, `source` | source, sink, carnot_share or cop, heat; bins [[outside, kWh, water], ...]; electricity_price, fuel_price: COP, seasonal, cost. Result: `cop`, `electric_power`, `other_side`, `cost_per_kwh_heat`, `fuel_cost_per_kwh_heat`, `break_even_cop`, `seasonal_cop`, `heat`, `electricity` |
| `air_duct` | `D`, `K`, `L`, `Q`, `a`, `b`, `dT`, `density`, `fan_efficiency`, `friction`, `heat`, `roughness`, `speed`, `viscosity` | Q or heat with dT, D or friction (Pa/m) or speed, a and b, L, K: size, speed, pressure, fan. Result: `diameter`, `flow`, `velocity`, `friction_per_metre`, `pressure_drop`, `fan_power`, `air_flow_for_heat`, `equivalent_diameter` |
| `cooling_load` | `air_flow`, `equipment`, `inside`, `inside_humidity`, `margin`, `outside`, `outside_humidity`, `people`, `person_latent`, `person_sensible`, `surfaces`, `windows` | surfaces [[A, U], ...], windows [[A, g, W/m2], ...], people, equipment, air_flow, outside, inside: summer heat to remove. Result: `sensible`, `latent`, `total`, `sensible_share`, `items` |
| `expansion_vessel` | `fill_temperature`, `max_temperature`, `safety_valve`, `static_height`, `water_volume` | water_volume, fill_temperature, max_temperature, static_height, safety_valve (gauge). Result: `expansion`, `expansion_volume`, `precharge`, `final_pressure`, `vessel_volume` |
| `chimney_draft` | `K`, `ambient`, `diameter`, `gas_temperature`, `height`, `mass_flow`, `needed`, `roughness` | height, gas_temperature, ambient, diameter with mass_flow, needed. Result: `static_draft`, `velocity`, `losses`, `net_draft` |
| `simultaneous_demand` | `a`, `b`, `c`, `flows`, `powers`, `speed` | flows [[tap flow, number], ...] with a, b, c; or powers [[W, number, share], ...]. Result: `installed`, `simultaneous`, `factor`, `diameter` |
| `solar_tilted` | `albedo`, `azimuth_deg`, `day_of_year`, `diffuse_share`, `global_horizontal`, `latitude`, `obstacle_height`, `panel_length`, `tilt_deg` | latitude, day_of_year, tilt_deg, azimuth_deg (0 = towards the equator, west positive), global_horizontal (Wh/m2 a day), obstacle_height, panel_length: sun on a panel, shadows, rows. Result: `beam_ratio`, `noon_height_deg`, `day_length_hours`, `extraterrestrial`, `clearness`, `diffuse_share`, `tilted`, `gain`, `shadow_length`, `row_pitch` |
| `energy_balance` | `battery`, `buy_price`, `consumption`, `cyclic`, `efficiency`, `min_share`, `power_limit`, `production`, `sell_price`, `start_share`, `step_hours` | production and consumption (kWh in every hour), battery (kWh), power_limit, efficiency, buy_price, sell_price: self-sufficiency, grid, saving. Result: `produced`, `consumed`, `from_grid`, `to_grid`, `from_battery`, `self_sufficiency`, `self_consumption`, `battery_level`, `cost`, `saving` |
| `rain_runoff` | `area`, `duration`, `filter_efficiency`, `idf_a`, `idf_n`, `intensity`, `n`, `pipe_slope`, `surfaces`, `yearly_rain` | surfaces [[m2, coefficient], ...], intensity (mm/h) or idf_a, idf_n, duration; pipe_slope; yearly_rain (mm): flow, pipe, water to collect. Result: `effective_area`, `runoff_coefficient`, `intensity`, `peak_flow`, `pipe_diameter`, `yearly_volume` |
| `tank_balance` | `capacity`, `inflow`, `outflow`, `start` | inflow and outflow in every step, capacity, start: size of a tank, overflow, shortage. Result: `volume_needed`, `start_needed`, `balance`, `levels`, `overflow`, `shortage`, `served` |
| `solar_collector` | `a1`, `a2`, `ambient`, `area`, `energy_day`, `eta0`, `fluid`, `irradiance`, `start_temperature`, `tank_volume` | area, irradiance, eta0, a1, a2, fluid, ambient, energy_day, tank_volume: efficiency and heat. Result: `efficiency`, `power`, `stagnation_rise`, `heat_per_day`, `tank_temperature` |

### Operations added to existing drawers (decision D165)

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `pneumatic_cylinder` | `D`, `F`, `air_price`, `cycles_per_minute`, `d`, `double_acting`, `load_ratio`, `p`, `stroke`, `tube_diameter`, `tube_length`, `valve_flow` | force, air and time of a cylinder; p is a gauge pressure. Result: `push`, `pull`, `usable_push`, `free_air_per_cycle`, `free_air_flow`, `stroke_time` |
| `valve_flow` | `Cv`, `F_L`, `Kv`, `Q`, `density`, `dp`, `fluid`, `gas_density`, `p1`, `p2`, `temperature`, `vapour_pressure` | liquid from two of Kv, Q, dp; gas from Kv or Q with p1 and p2 absolute. Result: `Kv`, `Cv`, `flow`, `pressure_drop`, `normal_flow`, `choked` |
| `water_hammer` | `D`, `E`, `L`, `bulk_modulus`, `closing_time`, `density`, `pipe_limit`, `static_pressure`, `t_wall`, `v` | pressure wave of a closing valve. Result: `wave_speed`, `critical_time`, `overpressure`, `fast_closing`, `largest_overpressure`, `peak_pressure` |
| `pipe_network` | `nodes`, `pipes`, `roughness`, `sources`, `viscosity` | sources {node: head}, nodes {node: demand}, pipes [[from, to, length, diameter], ...]: heads and flows, closed loops too. Result: `heads`, `flows`, `supply` |
| `gas_accumulator` | `V0`, `n`, `p0`, `p1`, `p2`, `process`, `volume_needed` | volume between two gauge pressures p1 and p2. Result: `V0`, `usable_volume`, `precharge` |
| `refrigeration_cycle` | `T_condensation`, `T_evaporation`, `U_condenser`, `U_evaporator`, `cooling_power`, `dT_condenser`, `dT_evaporator`, `fluid`, `h1`, `h2`, `h2s`, `h3`, `heating_power`, `isentropic_efficiency`, `n`, `subcooling`, `superheat`, `v1`, `volumetric_efficiency` | fluid, T_evaporation, T_condensation, superheat, subcooling (or h1, h2s, h3), cooling_power, isentropic_efficiency, n: COP, compressor, exchangers. Result: `h2`, `cooling_effect`, `work`, `eer`, `cop`, `mass_flow`, `compressor_power`, `evaporator_power`, `condenser_power`, `displacement_flow`, `p_evaporation`, `p_condensation`, `pressure_ratio`, `v1`, `T_discharge`, `displacement`, `evaporator_area`, `condenser_area` |
| `transient_slab` | `T_initial`, `cp`, `k`, `left_h`, `left_temperature`, `nodes`, `rho`, `right_h`, `right_insulated`, `right_temperature`, `source`, `thickness`, `time` | temperatures through a wall in time (C). Result: `left`, `middle`, `right`, `mean`, `fourier`, `profile` |
| `orbit_position` | `a`, `e`, `i_deg`, `mean_anomaly_deg`, `mu`, `node_deg`, `periapsis_deg`, `time_since_periapsis` | a body on its orbit (Kepler). Result: `period`, `eccentric_anomaly_deg`, `true_anomaly_deg`, `distance`, `speed`, `position` |
| `drive_cycle` | `air_density`, `auxiliary_power`, `battery_energy`, `cd`, `crr`, `efficiency`, `frontal_area`, `fuel_lhv`, `grade`, `mass`, `regeneration`, `rotational_mass_factor`, `speeds`, `step` | speeds (m/s) every step s, mass, cd, frontal_area, crr, efficiency, regeneration, auxiliary_power, battery_energy: consumption and range. Result: `distance`, `time`, `mean_speed`, `wheel_energy`, `braking_energy`, `energy`, `consumption`, `kwh_per_100_km`, `peak_wheel_power`, `range` |
| `vehicle_braking` | `brake_front_share`, `cg_height`, `cp`, `deceleration`, `disc_mass`, `discs`, `front_share`, `grade`, `mass`, `mu`, `reaction_time`, `speed`, `wheelbase` | speed, mu, wheelbase, cg_height, front_share, brake_front_share, mass, disc_mass, reaction_time, grade. Result: `front_load_at_limit`, `ideal_front_share`, `locks_first`, `deceleration`, `braking_distance`, `stopping_distance`, `braking_time`, `energy`, `disc_temperature_rise` |
| `vehicle_cornering` | `bank_deg`, `cg_height`, `front_share`, `mass`, `mu`, `radius`, `speed`, `stiffness_front`, `stiffness_rear`, `track`, `wheelbase` | radius, mu, speed, track, cg_height, bank_deg, wheelbase, stiffness_front, stiffness_rear, mass. Result: `slide_speed`, `rollover_speed`, `lateral_acceleration`, `lean_angle_deg`, `lateral_load_transfer`, `understeer_gradient`, `behaviour`, `steer_angle_deg` |
| `motor_constants` | `I`, `I0`, `I_max`, `Kt`, `Kv`, `R`, `V`, `n`, `new_Kv`, `new_turns`, `turns` | Kv (rpm/V) or Kt, R, V, I0, I or n, turns and new_turns: brushless motor, efficiency, rewinding. Result: `Kt`, `Kv`, `no_load_rpm`, `stall_current`, `stall_torque`, `best_efficiency`, `best_current`, `point`, `rewound` |
| `pv_string` | `I_max`, `Isc`, `T_max`, `T_min`, `V_max`, `V_mppt_max`, `V_mppt_min`, `V_start`, `Vmp`, `Voc`, `alpha_isc`, `beta_vmp`, `beta_voc`, `inverter_power`, `module_power`, `mppt_count`, `mppt_power`, `power`, `pv_power_max`, `strings_per_mppt`, `tolerance` | Voc, Vmp, Isc, beta_voc, tolerance (of the data sheet, 0.03), T_min, T_max, V_max, V_mppt_min, V_mppt_max, V_start, I_max, mppt_count, mppt_power, module_power: modules in series and in parallel. Result: `min_modules`, `max_modules`, `possible`, `Voc_cold`, `Voc_worst`, `Vmp_hot`, `Isc_worst`, `parallel_strings`, `cable_current`, `strings_chosen`, `modules_in_series`, `modules_per_inverter`, `power_per_inverter` |
| `motor_starting` | `cos_phi`, `current_ratio`, `efficiency`, `inertia`, `load_torque_ratio`, `method`, `n`, `power`, `source_impedance`, `tap`, `torque_ratio`, `voltage` | power, voltage, current_ratio, method direct, star_delta, autotransformer or soft_starter, source_impedance, inertia. Result: `rated_current`, `starting_current`, `starting_torque_ratio`, `voltage_dip`, `real_starting_current`, `run_up_time` |
| `lightning_risk` | `ground_flash_density`, `height`, `length`, `location_factor`, `tolerable_frequency`, `width` | length, width, height, ground_flash_density, location_factor, tolerable_frequency. Result: `collection_area`, `strikes_per_year`, `years_between_strikes`, `efficiency_needed`, `protection_level` |
| `demand_current` | `breakers`, `diversity`, `growth`, `loads`, `phases`, `voltage` | loads [{name, power, number, cos_phi, use, efficiency}], voltage, phases, diversity: current and breaker. Result: `installed`, `active_power`, `apparent_power`, `cos_phi`, `current`, `breaker` |
| `kalman_filter` | `B`, `F`, `H`, `P0`, `Q`, `R`, `measurements`, `u`, `x0` | F, H, Q, R, x0, P0, measurements (null when missing), B, u. Result: `states`, `state`, `covariance`, `gain`, `outliers` |
| `sensor_fusion` | `deviations`, `dt`, `mode`, `rates`, `references`, `start`, `tau`, `values` | mode weighted (values, deviations) or complementary (rates, references, dt, tau). Result: `value`, `deviation`, `weights`, `chi_square`, `values`, `weight` |
| `spectrum` | `fs`, `peaks`, `samples`, `window` | samples, fs, window hann, rectangular or flattop, peaks. Result: `peaks`, `mean`, `rms`, `resolution` |
| `camera_view` | `blur_pixels`, `distance`, `f_number`, `field_width`, `focal_length`, `pixel_size`, `pixels`, `pixels_per_detail`, `sensor_width`, `smallest_detail`, `speed` | field, lens, pixel on the object, depth of field, exposure. Result: `focal_length`, `field_width`, `angle_deg`, `magnification`, `object_pixel`, `pixels_needed`, `enough`, `hyperfocal`, `near_limit`, `far_limit`, `longest_exposure` |
| `camera_project` | `cx`, `cy`, `depth`, `fx`, `fy`, `k1`, `k2`, `pixels`, `points`, `rotation`, `translation` | points [[X, Y, Z], ...] to pixels and back, with distortion. Result: `pixels`, `depths`, `points` |
| `stereo_depth` | `baseline`, `depth`, `disparity`, `disparity_error`, `focal_pixels` | distance from two cameras. Result: `depth`, `disparity`, `depth_error` |
| `color_convert` | `compare`, `hex`, `lab`, `rgb`, `xyz` | from hex, rgb, lab or xyz to the others; compare: another colour, CIEDE2000 and contrast. Result: `hex`, `rgb`, `hsv`, `xyz`, `lab`, `lch`, `in_srgb`, `delta_e_2000`, `delta_e_76`, `contrast_ratio` |
| `raid_storage` | `afr`, `disk_iops`, `disk_rate`, `disk_size`, `disks`, `groups`, `level`, `read_share`, `rebuild_rate`, `ure_bits` | level 0, 1, 5, 6, 10, 50, 60, z1, z2, z3, disks, disk_size, disk_iops, read_share, afr, rebuild_rate: space, speed, risk. Result: `usable`, `efficiency`, `failures_survived`, `write_penalty`, `iops`, `rebuild_hours`, `read_error_in_rebuild`, `data_loss_per_year` |
| `ip_subnet` | `address`, `hosts`, `network`, `split` | network "192.0.2.0/24", split, hosts [100, 50, 10], address. Result: `network`, `netmask`, `wildcard`, `broadcast`, `first_host`, `last_host`, `hosts`, `private`, `contains`, `plan` |
| `network_delay` | `bandwidth`, `distance`, `hops`, `loss`, `medium_speed`, `mss`, `overhead`, `processing`, `rtt`, `size`, `window` | bandwidth, distance or rtt, size, window, loss: delay, throughput, transfer time. Result: `rtt`, `bandwidth_delay`, `throughput`, `limited_by`, `transfer_time` |
| `boolean_logic` | `dont_care`, `equals`, `expression`, `minterms`, `variables` | expression "A AND (B OR NOT C)", or variables with minterms and dont_care; equals: truth table, simplest form, equivalence. Result: `variables`, `minterms`, `simplified`, `always_true`, `always_false`, `table`, `equivalent`, `counterexample` |
| `markov_chain` | `P`, `start`, `states`, `steps`, `target` | P (rows add up to 1), states, start, steps, target: long run, distribution, mean time. Result: `absorbing`, `stationary`, `distribution`, `mean_steps_to_target` |
| `interpolate` | `at`, `derivative`, `method`, `x`, `y` | x, y, at, method pchip, linear, cubic_spline, akima or polynomial, derivative. Result: `values`, `method`, `derivatives` |
| `game_matrix` | `columns`, `payoff`, `payoff_column`, `rows` | payoff of the row player, payoff_column when the game is not zero-sum, rows, columns: equilibria and mixed strategies. Result: `pure_equilibria`, `value`, `row_strategy`, `column_strategy` |
| `portfolio_risk` | `confidence`, `correlations`, `days`, `history`, `optimise`, `returns`, `risk_free`, `value`, `volatilities`, `weights` | weights or optimise least_risk or best_ratio, returns, volatilities, correlations or history, value, confidence, days: risk, value at risk. Result: `weights`, `return`, `volatility`, `sharpe`, `risk_shares`, `diversification`, `value_at_risk`, `expected_shortfall` |
| `scenario_simulation` | `contribution`, `inflation`, `mean_return`, `paths`, `seed`, `start`, `target`, `volatility`, `withdrawal`, `years` | start, mean_return, volatility, years, contribution or withdrawal, target, inflation, seed: range of results. Result: `percentiles`, `mean`, `paid_in`, `probability_of_ruin`, `median_by_year`, `paths`, `probability_of_target` |
| `property_return` | `comparables`, `growth`, `income`, `loan`, `loan_rate`, `loan_years`, `price`, `purchase_costs`, `sale_costs`, `tax_rate`, `vacancy`, `works`, `yearly_costs`, `yearly_rent`, `years` | price, purchase_costs, works, yearly_rent, vacancy, yearly_costs, tax_rate, loan, loan_rate, loan_years, years, growth, income; comparables [[price, m2, factor], ...]. Result: `unit_price_mean`, `unit_price_low`, `unit_price_high`, `investment`, `own_money`, `gross_yield`, `net_yield`, `monthly_payment`, `yearly_cash_flow`, `cash_on_cash`, `payment_to_income`, `sale_value`, `loan_left`, `irr` |
| `company_value` | `cash_flows`, `cash_start`, `exit_multiple`, `last_ebitda`, `net_debt`, `payments`, `receipts`, `shares`, `terminal_growth`, `wacc` | cash_flows, wacc, terminal_growth or exit_multiple with last_ebitda, net_debt, shares; or receipts, payments, cash_start. Result: `enterprise_value`, `from_flows`, `from_terminal`, `terminal_share`, `equity_value`, `per_share`, `cash`, `lowest`, `lowest_period`, `funding_needed` |
| `titration` | `Kw`, `V_analyte`, `c_analyte`, `c_titrant`, `kind`, `pKa`, `volumes` | pH curve and equivalence; V_analyte with its unit [25, "mL"], pKa a value or a list (pKb for a base). Result: `equivalence_volumes`, `equivalence_pH`, `curve`, `half_way_pH` |
| `distillation_stages` | `alpha`, `efficiency`, `feed`, `q`, `reflux`, `reflux_ratio_to_min`, `x_bottom`, `x_distillate`, `x_feed` | ideal stages of a column (McCabe-Thiele). Result: `minimum_reflux`, `reflux`, `minimum_stages`, `stages`, `feed_stage`, `distillate_share`, `recovery`, `real_trays`, `distillate`, `bottom`, `vapour` |
| `chemical_reactor` | `Q`, `V`, `c0`, `conversion`, `k`, `order`, `tanks`, `time`, `type` | time or volume for a conversion. Result: `time`, `conversion`, `concentration`, `volume` |
| `chemical_equilibrium` | `K`, `coefficients`, `start` | coefficients {species: number, negative for reagents}, start, K. Result: `extent`, `concentrations` |

### Oil hydraulics: cylinders, cycle and accumulator, pump, tubes, hoses, tank, heating of the oil (decision D167, drawer `oil_hydraulics`, level 51)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `hydraulic_cylinders` | `cylinders`, `p`, `pipe_velocity_max` | cylinders [{name, bore, rod, rod_2, stroke, count, time_out or speed_out, time_back or speed_back, pipe_cap, pipe_rod}], p: flows in and out, forces, oil volumes, movement of the tank level. Result: `cylinders`, `tank_swing`, `volume`, `largest_flow`, `largest_return` |
| `hydraulic_cycle` | `cycle_time`, `movements`, `pump_flow` | movements [{name, flow, time, start or after, delay}], cycle_time, pump_flow: mean and peak flow, volume an accumulator must give. Result: `movements`, `profile`, `volume`, `mean_flow`, `peak_flow`, `pump_volume`, `surplus`, `from_accumulator`, `accumulator_volume` |
| `tube_pressure` | `D`, `allowable_stress`, `fatigue_strength`, `p`, `safety`, `t`, `wall_factor`, `yield_strength` | D outer, t wall, p: pressure a steel tube can hold, static and pulsating (DIN 2413) and ASME B31.3. Result: `bore`, `p_static`, `p_pulsating`, `p_asme`, `utilisation` |
| `tube_select` | `L`, `Q`, `allowable_stress`, `fatigue_strength`, `load`, `nu`, `p`, `rho`, `safety`, `series`, `stock`, `v_max`, `wall_factor`, `yield_strength` | Q, v_max, p, nu, L, series metric, sch10, sch40, sch80, sch160 or xxs, or stock [[outer mm, wall mm]]: smallest tubes for flow and pressure, with the loss. Result: `bore_needed`, `load`, `count`, `tubes` |
| `hose_select` | `L`, `Q`, `nu`, `p`, `rho`, `types`, `v_max` | Q, v_max, p, types 1SN, 2SN, 4SP, 4SH, R13: smallest hose of each type, bend radius, loss. Result: `bore_needed`, `hoses` |
| `hydraulic_pump` | `Q`, `curves`, `mechanical_efficiency`, `n`, `p`, `sizes`, `volumetric_efficiency` | Q, n, p, sizes [cm3], curves {name: [[bar, L/min]]}: displacement, pump of a catalogue, power and torque. Result: `displacement_needed`, `displacement`, `flow`, `flow_difference`, `power`, `torque`, `heat_if_relieved`, `curves` |
| `oil_heating` | `ambient`, `c`, `element_diameter`, `element_length`, `elements`, `end`, `heater_power`, `insulation`, `k`, `lambda`, `level`, `oil_moves`, `relief_flow`, `relief_from`, `relief_pressure`, `rho`, `start`, `surface`, `tank`, `time`, `volume` | volume, surface or tank [h, w, d] with level, insulation, ambient, start, end (C), heater_power, relief_pressure, relief_flow, time wanted, element_diameter, element_length: time to heat the oil of a tank, power needed, number of heaters. Result: `surface`, `k`, `heat`, `loss_at_end`, `relief_power`, `balance_temperature`, `reached`, `time`, `power_needed`, `elements`, `elements_least`, `power_each`, `surface_load` |
| `oil_tank` | `depth`, `free_side`, `free_top`, `height`, `levels`, `nominal`, `pump_flow`, `swing`, `wall`, `width` | height, width, depth, wall, free_top, free_side, levels [[name, mm]], nominal, swing (volume of the rods), pump_flow: volume at every level and movement of the level. Result: `base_area`, `volume`, `outer_surface`, `levels`, `level_drop`, `level_after`, `rest_time`, `times_flow` |
| `pilot_flow` | `time`, `valves`, `volume` | volume, time, valves: pilot oil while the spools shift. Result: `volume`, `flow` |
| `terminal_strip` | `devices`, `pitch`, `spare` | devices [[name, quantity, wires, shields, earths]], pitch, spare: terminals and length of rail of the board. Result: `devices`, `terminals`, `length` |

### Hydraulic parts and workshop: intensifiers, dampers, coolers, ports, blind holes, threads, lifting lugs (decision D168, drawer `hydraulic_parts`, level 52)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `pressure_intensifier` | `D`, `air`, `bulk_modulus`, `d`, `efficiency`, `p_out`, `stroke`, `time`, `volume` | D piston, d plunger, stroke, p_out, volume to press, air share, time: ratio, stroke needed to compress oil and air, flows. Result: `ratio`, `p_in`, `compressed_volume`, `from_oil`, `from_air`, `stroke_needed`, `margin`, `enough`, `flow_out`, `flow_in` |
| `accumulator_damper` | `D`, `L`, `Q`, `p0`, `p1`, `p2`, `rho`, `source` | Q, D bore, L of the pipe, p1 working, p2 allowed (gauge), source open or closed: accumulator that stops the shock of a closing valve. Result: `velocity`, `energy`, `V0`, `oil_taken`, `precharge` |
| `oil_cooler` | `U`, `c`, `heat_share`, `oil_flow`, `oil_in`, `power`, `pump_power`, `rho`, `water_flow`, `water_in` | power or pump_power with heat_share, oil_flow, oil_in, water_flow, water_in (C), U: heat, temperatures, UA and surface. Result: `heat`, `oil_out`, `water_out`, `mean_difference`, `UA`, `area` |
| `port_select` | `Q`, `kinds`, `v_max` | Q, v_max, kinds G, SAE, square250, square400: smallest threaded port or flange. Result: `bore_needed`, `ports` |
| `blind_hole` | `length`, `point_deg`, `runout_pitches`, `size`, `thickness` | size (M10, M10x1 or G 1/2), length of thread, thickness: drill, depth of the hole and of the point, metal left. Result: `thread`, `major`, `pitch`, `drill`, `thread_length`, `hole_depth`, `point_depth`, `left` |
| `thread_shear` | `F`, `Rm_hole`, `Rm_screw`, `length`, `safety`, `shear_ratio`, `size` | size, length of thread, Rm_screw, Rm_hole, F: stripping of the thread against the strength of the screw, length needed. Result: `area_screw_teeth`, `area_hole_teeth`, `stress_area`, `force_screw_teeth`, `force_hole_teeth`, `force_screw`, `weakest`, `length_for_full_strength`, `safety` |
| `lifting_lug` | `F`, `Rm`, `angle_in`, `angle_out`, `edge`, `height`, `hole`, `pin`, `safety`, `t`, `weld`, `width` | F on one lug, t, width, hole, edge (centre to rim), pin, Rm, safety, height, angle_in, angle_out, weld throat: weakest section and allowed load. Result: `break_net_section`, `break_tear_out`, `break_bearing`, `stress_base`, `stress_weld`, `safety`, `weakest`, `allowed_load`, `ok` |
| `bend_thrust` | `D`, `Q`, `angle_deg`, `p`, `rho` | p, D bore, angle_deg, Q: force of the pressure on a bend or on a hose joint. Result: `force`, `along_first`, `across_first`, `end_force`, `from_flow` |
| `wound_roll` | `core`, `length`, `outer`, `thickness`, `turns` | core, thickness and one of turns, outer, length: strip, hose or tape wound in a spiral. Result: `turns`, `outer`, `length` |
| `power_unit` | `ambient`, `element_diameter`, `element_length`, `end`, `k`, `level`, `oil_temperature`, `pumps`, `start`, `swing`, `tank`, `time`, `times_flow` | pumps [{name, flow, p, kind variable or fixed}], swing, tank, ambient, start, end, time, element_diameter, element_length: a whole power unit from the flow sucked by the pumps: oil and tank (5-6 times the flow of a minute), pipes, heat, cooler, heaters. Result: `pumps`, `suction_flow`, `power`, `oil_volume`, `oil_least`, `tank_volume`, `return_bore`, `oil_with_rods_out`, `estimated_surface`, `surface`, `heat`, `heat_from_tank`, `cooler`, `heater_power`, `heater_per_m3`, `elements`, `element_power` |
| `hydraulic_motor` | `Q`, `V`, `mechanical_efficiency`, `n`, `p`, `volumetric_efficiency` | V displacement, Q or n, p: speed, torque and power of a hydraulic motor. Result: `rpm`, `Q`, `torque`, `power` |
| `hand_pump` | `displacement`, `p`, `strokes_per_minute`, `volume` | volume to move, displacement of a stroke, strokes_per_minute, p: strokes and time. Result: `strokes`, `time`, `flow`, `work` |

### Operations added to `oil_hydraulics` and `uncertainty_tolerances` (decision D168)

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `oil_viscosity` | `grade`, `nu_max`, `nu_min`, `points`, `rho`, `temperatures` | grade 32, 46, 68 or 100, or points [[C, cSt], [C, cSt]], temperatures, nu_min, nu_max: viscosity of an oil and the temperatures where it can work. Result: `A`, `B`, `table`, `coldest`, `hottest` |
| `orifice_flow` | `Cd`, `Q`, `d`, `dp`, `holes`, `rho` | two of Q, d, dp, with Cd, holes: nozzles and calibrated holes. Result: `Q`, `Q_each`, `d`, `dp`, `jet_velocity`, `heat` |
| `iso_fit` | `hole`, `shaft`, `size` | size in mm, hole (H7), shaft (g6): limits of ISO 286 and clearance. Result: `hole_upper`, `hole_lower`, `hole_max`, `hole_min`, `shaft_upper`, `shaft_lower`, `shaft_max`, `shaft_min`, `largest_clearance`, `smallest_clearance`, `kind` |

### Seals, flanges and rings: O-rings with groove and pressure, SAE, square and PN flanges, sleeves, circlips, eye bolts (decision D169, drawer `seals_flanges`, level 53)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `oring_size` | `count`, `d1`, `d2`, `dash`, `series` | dash (AS568 number) or d1 inner diameter with d2 section, series as568 or metric, count: size of an O-ring, or the nearest ones. Result: `rings` |
| `oring_select` | `D`, `both_sides`, `d2`, `gap`, `hole`, `kind`, `moving`, `p`, `series`, `shaft` | kind piston, rod, face_internal or face_external, D (bore, rod, or groove of a face seal), p, moving, gap or hole and shaft zones, series, d2, both_sides: O-ring, hardness for the pressure, back-up rings and groove. Result: `dash`, `d1`, `d2`, `groove_diameter`, `groove_depth`, `groove_width`, `corner_radius`, `stretch`, `squeeze`, `fill`, `choice`, `clearance`, `backup_rings`, `largest_pressure`, `other_sections` |
| `oring_gap` | `gap`, `moving`, `p`, `silicone` | p, gap (bore minus piston), moving, silicone: extrusion, that is the pressure held by 70 and 90 Shore and by a back-up ring. Result: `largest_gap`, `largest_pressure`, `choice` |
| `oring_groove` | `D`, `d1`, `d2`, `dash`, `depth`, `kind`, `moving`, `swell`, `width` | dash or d1 and d2, kind, D, depth, width, moving, swell: check of a groove already drawn (squeeze, fill, stretch). Result: `seat`, `stretch`, `section`, `squeeze`, `fill`, `ok` |
| `oring_material` | `fluid`, `moving`, `t_max`, `t_min` | fluid, t_min, t_max, moving: NBR, HNBR, FKM, EPDM, VMQ, PTFE. Result: `good`, `fair`, `compounds` |
| `sae_flange` | `Q`, `class`, `p`, `series`, `size`, `v_max` | size or Q with v_max, p, series 3000 or 6000: four-bolt flange of ISO 6162, holes, screws, O-ring, opening force. Result: `ok`, `series`, `size`, `DN`, `bolt_distance_long`, `bolt_distance_short`, `bolt`, `largest_pressure`, `oring`, `groove_outer`, `bore`, `opening_force`, `force_each`, `preload_each`, `torque`, `opening_safety`, `velocity` |
| `square_flange` | `Q`, `class`, `p`, `size`, `v_max` | size or Q with v_max, p: square flange of ISO 6164, 250 and 400 bar. Result: `ok`, `series`, `size`, `DN`, `bolt_circle`, `bolt_side`, `bolt`, `usual_torque`, `oring`, `bore`, `opening_force`, `force_each`, `preload_each`, `torque`, `opening_safety`, `velocity` |
| `pn_flange` | `D`, `DN`, `PN`, `bolt_circle`, `p` | DN with PN, p, or a measured D or bolt_circle: pipe flange of EN 1092-1, PN 6 to 100. Result: `PN`, `DN`, `pipe_outer`, `outer_diameter`, `bolt_circle`, `hole`, `n`, `bolt`, `thickness_welding_neck`, `same_dimensions` |
| `flange_bolts` | `D_seal`, `bolt`, `class`, `gasket_force`, `k`, `n`, `p`, `preload_share` | p, D_seal, bolt, n, class: force that opens a flange or a cover, preload and torque. Result: `opening_force`, `force_each`, `preload_each`, `torque`, `opening_safety` |
| `threaded_sleeve` | `class`, `size` | size, class 3000 or 6000: sleeve to weld, ASME B16.11. Result: `size`, `class`, `outer`, `length`, `half_length` |
| `circlip` | `F`, `Re`, `bore`, `edge`, `heavy`, `layers`, `safety`, `shaft` | shaft or bore, heavy, Re (30 to 70 MPa for a printed plastic), edge, layers, F: ring and groove of DIN 471 and 472, load of the groove. Result: `standard`, `thickness`, `groove_diameter`, `groove_width`, `edge_distance`, `groove_load`, `edge`, `ok` |
| `eye_bolt` | `angle_deg`, `mass`, `n`, `size` | mass, n, angle_deg from the vertical: eye bolt of DIN 580. Result: `ok`, `size`, `share`, `allowed_each`, `allowed_mass` |

### Limit situations of hydraulics: water and oil hammer, closed oil, pump cavitation, cushions, proportional valves, clean oil (decision D169, drawer `hydraulic_limits`, level 54)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `line_shock` | `D`, `E`, `L`, `Q`, `air`, `bulk_modulus`, `closing_time`, `fluid`, `p`, `p_limit`, `rho`, `t_wall`, `temperature`, `v`, `wave_speed` | fluid (mineral_oil, water, water_glycol, oil_water_emulsion, synthetic), Q or v, D, t_wall, L, p, closing_time, p_limit, air: water hammer of oil or water, peak, closing time needed, broken column. Result: `velocity`, `wave_speed`, `critical_time`, `fast_closing`, `overpressure`, `largest_overpressure`, `peak_pressure`, `lowest_pressure`, `column_breaks`, `closing_time_needed`, `velocity_for_any_closing` |
| `closed_oil` | `V`, `air`, `bulk_modulus`, `dT`, `expansion`, `fluid`, `p0`, `p1`, `p_limit`, `rho`, `time`, `wall_expansion` | V, p0 with p1 (oil needed to press it, energy, flow in time) or dT (pressure of closed oil that is heated), air. Result: `pressure_rise`, `final_pressure`, `rise_per_kelvin`, `oil_to_release`, `ok` |
| `pump_suction` | `D`, `L`, `Q`, `altitude`, `filter_dp`, `fittings`, `fluid`, `lift`, `nu`, `p_min`, `p_tank`, `rho`, `temperature` | Q, D, L, nu, fittings, lift of the pump above the level, filter_dp, p_tank, altitude, temperature, p_min absolute: cavitation of the pump, air released, bore and largest lift. Result: `inlet_pressure`, `vacuum`, `velocity`, `losses`, `vapour_pressure`, `margin`, `state`, `air_released`, `largest_lift`, `bore_needed` |
| `valve_cavitation` | `bulk_modulus`, `fluid`, `p1`, `p2`, `rho`, `sigma`, `temperature` | p1, p2, fluid, temperature, sigma: cavitation of a valve or hole, back-pressure or steps needed. Result: `sigma`, `ok`, `back_pressure_needed`, `largest_drop`, `stages`, `jet_velocity` |
| `cylinder_limits` | `D`, `Q`, `d`, `p`, `p_limit`, `pull`, `v` | D, d, p, pull, v, Q, p_limit: pressure multiplied on the closed rod side, empty space behind a load that runs away. Result: `ratio`, `rod_pressure`, `ok`, `largest_supply`, `flow_needed`, `flow_missing` |
| `cylinder_cushion` | `A_drive`, `D`, `angle_deg`, `area`, `d`, `length`, `m`, `p_drive`, `p_limit`, `v` | m, v, length, area or D and d, p_drive, angle_deg, p_limit: braking at the end of the stroke. Result: `kinetic_energy`, `energy`, `mean_pressure`, `deceleration`, `time` |
| `cylinder_load` | `F_extra`, `angle_deg`, `distance`, `efficiency`, `friction`, `m`, `p`, `time`, `v` | m, angle_deg, friction, v with time or distance, F_extra, p: force to push, lift and accelerate, bore. Result: `force`, `slope_force`, `friction_force`, `inertia_force`, `acceleration`, `steady_force`, `bore_needed` |
| `regenerative_circuit` | `D`, `F`, `Q`, `d`, `p` | D, d, Q, p, F: rod side joined to the piston side. Result: `speed`, `force`, `speed_normal`, `force_normal`, `speed_back`, `flow_in_piston`, `flow_from_rod`, `rod_for_equal_speeds` |
| `valve_cylinder` | `D`, `F`, `Q_nominal`, `d`, `dp_nominal`, `opening`, `p_return`, `p_supply`, `ratio`, `way` | Q_nominal at dp_nominal of one edge, p_supply, D, d, F, way, opening, ratio: speed with a proportional or servo valve. Result: `speed`, `flow_in`, `flow_out`, `pressure_in`, `pressure_out`, `stall_force`, `valve_loss`, `ok` |
| `cylinder_frequency` | `D`, `V_piston_side`, `V_rod_side`, `air`, `bulk_modulus`, `d`, `fluid`, `m`, `p`, `residual`, `rho`, `stroke`, `v` | D, d, stroke, m, V_piston_side, V_rod_side, air, v: oil spring, natural frequency, shortest ramp. Result: `stiffness`, `weakest_position`, `angular_frequency`, `frequency`, `ramp_time`, `ramp_distance`, `ramp_force` |
| `oil_cleanliness` | `beta`, `code`, `components`, `counts`, `p` | counts or code (ISO 4406), components with p, beta: class of the oil, target, filter. Result: `code`, `most_particles`, `targets`, `target`, `strictest`, `filter`, `ok` |
| `filter_select` | `Q`, `area_ratio`, `care`, `dp_element`, `dp_housing`, `nu`, `p`, `place`, `rho`, `surroundings` | Q, place suction, return or pressure, area_ratio, nu, dp_housing, dp_element, care, surroundings: size of a filter and loss allowed. Result: `flow`, `flow_for_catalogue`, `factor`, `largest_drop`, `viscosity_factor`, `largest_element_drop_30cSt`, `drop`, `ok` |

### Hydrogen: cell that makes it, drying, compression, tank, engine, fuel cell, generator set, leaks, microturbine (decisions D171 and D172, drawer `hydrogen`, level 55)

Operations of `eng_calc`; pressures are absolute.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `electrolyzer` | `I`, `V_cell`, `area`, `auxiliary`, `cells`, `faraday_efficiency`, `mass`, `time`, `type` | type pem or alkaline, cells, I or mass with time, V_cell, area, auxiliary (kWh/kg): hydrogen, power, water, heat. Result: `current`, `voltage`, `stack_power`, `hydrogen_rate`, `hydrogen_mass`, `normal_flow`, `oxygen_mass`, `water_volume`, `stack_kwh_per_kg`, `system_kwh_per_kg`, `system_power`, `energy`, `efficiency_lhv`, `heat`, `area_needed`, `current_density` |
| `hydrogen_drying` | `dew_point`, `p`, `rate`, `temperature`, `time` | p, temperature, dew_point, rate: water to remove. Result: `water_before`, `water_after`, `water_removed`, `vapour_share`, `water_rate`, `water_mass` |
| `hydrogen_compression` | `T_limit`, `efficiency`, `motor_efficiency`, `p1`, `p2`, `rate`, `stages`, `temperature` | p1, p2, stages, rate: work, outlet temperature. Result: `stages`, `stages_needed`, `stage_ratio`, `outlet_temperature`, `work_per_kg`, `kwh_per_kg`, `share_of_lhv`, `power` |
| `hydrogen_storage` | `T_max`, `consumption`, `mass`, `p`, `p_min`, `temperature`, `volume` | mass or volume, p, p_min, consumption: tank, energy, duration. Result: `volume`, `usable_mass`, `total_mass`, `left_mass`, `usable_energy`, `pressure_when_hot`, `duration` |
| `hydrogen_gas` | `mass`, `p`, `temperature`, `volume` | p, temperature, mass or volume: density, energy. Result: `density`, `compressibility`, `mass`, `volume`, `normal_volume`, `energy_lhv`, `energy_hhv` |
| `hydrogen_engine` | `T_intake`, `bore`, `bore_stroke_ratio`, `brake_efficiency`, `compression_ratio`, `cylinders`, `injection`, `lambda`, `n`, `p_intake`, `power`, `stroke`, `volumetric_efficiency` | four strokes, 100 % hydrogen; power, or bore and stroke; n, lambda (air ratio, about 2.2), injection port or direct, brake_efficiency: displacement, bore, consumption; its afr, lhv and mixture_gas_constant (gas_constant) go to cylinder_pressure. Result: `power`, `torque`, `displacement`, `bore`, `stroke`, `bmep`, `piston_speed`, `fuel_flow`, `fuel_per_cycle`, `afr`, `hydrogen_volume_share`, `mixture_gas_constant`, `lhv`, `heat_rejected`, `exhaust_water`, `compression_temperature` |
| `hydrogen_injector` | `Cd`, `fuel_per_cycle`, `n`, `p`, `p_back`, `temperature`, `window_deg` | fuel_per_cycle, n, p, window_deg: hole. Result: `open_time`, `flow`, `area`, `diameter`, `choked` |
| `generator_set` | `V`, `efficiency`, `f`, `phases`, `poles`, `power`, `power_factor`, `ratio`, `starting_power` | power, power_factor, V, f, poles, phases, starting_power: speed, current, power of the engine. Result: `speed`, `rpm`, `engine_rpm`, `apparent_power`, `current`, `shaft_power`, `shaft_torque`, `engine_power_needed` |
| `fuel_cell` | `I`, `V_cell`, `cells`, `power`, `time`, `utilization` | cells, I or power: hydrogen, heat. Result: `power`, `current`, `voltage`, `hydrogen_rate`, `efficiency_lhv`, `heat`, `air_flow`, `hydrogen_mass` |
| `hydrogen_leak` | `Cd`, `air_flow`, `d`, `limit`, `p`, `p_out`, `rate`, `temperature`, `volume` | d with p, or rate; volume of the room, air_flow: ventilation, time to the 4 % that burns. Result: `leak_rate`, `leak_flow`, `air_flow_needed`, `time_to_limit`, `time_to_flammable`, `air_changes`, `concentration` |
| `hydrogen_chain` | `battery_efficiency`, `compression_kwh_per_kg`, `electrolyzer_kwh_per_kg`, `energy_in`, `energy_out`, `engine_efficiency`, `generator_efficiency`, `heat_recovery`, `losses` | energy_out or energy_in: how much comes back, compared with a battery. Result: `round_trip`, `energy_in`, `energy_out`, `energy_lost`, `hydrogen_mass`, `hydrogen_volume_normal`, `electricity_per_kg`, `useful_heat`, `battery_energy_in`, `times_battery` |
| `microturbine` | `ambient`, `combustion_efficiency`, `compressor_efficiency`, `flow_coefficient`, `fuel`, `generator_efficiency`, `heat_loss`, `impeller_diameter`, `mechanical_efficiency`, `power`, `pressure_loss`, `pressure_ratio`, `recuperator`, `stack_temperature`, `time`, `turbine_efficiency`, `turbine_inlet`, `work_coefficient` | power, fuel hydrogen, methane, propane, diesel or ethanol, pressure_ratio, turbine_inlet, compressor_efficiency, turbine_efficiency, recuperator (0 without), heat_loss, time: efficiency, consumption with every fuel, hot water, wheel, rpm. Result: `electric_efficiency`, `fuel_power`, `fuel_flow`, `air_flow`, `compressor_power`, `turbine_power`, `back_work`, `T_compressor_out`, `T_combustor_in`, `T_turbine_out`, `T_exhaust`, `heat_recovered`, `total_efficiency`, `tip_speed`, `impeller_diameter`, `rpm`, `fuels`, `fuel_mass` |

### Energy for a house: cost of a kWh, cogeneration, small water power, biogas, heat to power, loops that cannot work (decision D173, drawer `home_energy`, level 55)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `fuel_generator` | `consumption`, `density`, `efficiency`, `fuel`, `fuel_price`, `heat_share`, `lhv`, `power`, `stock`, `time`, `volume_consumption` | power, fuel (propane, methane, hydrogen, diesel, kerosene, petrol, ethanol, wood_pellet) and one of efficiency, consumption, volume_consumption; stock, time, fuel_price: efficiency, kg for each kWh, duration. Result: `efficiency`, `fuel_power`, `consumption`, `kg_per_h`, `kg_per_kwh`, `heat`, `duration`, `cost_per_kwh` |
| `energy_loop` | `energy`, `stages` | stages [[name, efficiency], ...], energy: how much comes back when a generator feeds the machine that makes its own fuel (always less than it started with). Result: `returned_share`, `energy_returned`, `energy_missing`, `turns_to_one_percent`, `weakest_stage`, `self_sustaining`, `stages` |
| `hydrogen_source` | `generator_efficiency`, `kwh_per_kg`, `mass`, `source` | source water, methane, methane_steam, ammonia or hydrogen_sulfide, mass, generator_efficiency: least energy to free hydrogen, compared. Result: `least_energy`, `energy`, `feed_mass`, `times_less_than_water`, `electricity_from_hydrogen`, `net_electricity`, `electricity_from_feed`, `sources` |
| `cogeneration` | `boiler_efficiency`, `cost`, `electric_efficiency`, `electricity_price`, `gas_price`, `heat_efficiency`, `hours`, `maintenance`, `power`, `sell_price`, `used_electricity`, `used_heat` | power, electric_efficiency, heat_efficiency, hours, gas_price, electricity_price, used_heat, cost: saving, payback. Result: `electricity`, `heat`, `gas`, `gas_cost`, `heat_credit`, `yearly_saving`, `electricity_cost`, `highest_gas_price`, `payback_years` |
| `energy_cost` | `electricity_price`, `options`, `rate` | options [{name, cost, energy, used_share, sell_price, upkeep, fuel_cost, life, incentive, yearly_loss}], electricity_price, rate: cost of a kWh, payback, best. Result: `options`, `best` |
| `micro_hydro` | `H`, `Q`, `efficiency`, `head_loss`, `hours`, `speed` | Q, H, efficiency: power of a stream. Result: `net_head`, `power`, `energy_year`, `energy_day`, `turbine`, `jet_speed` |
| `biogas` | `dilution`, `feed`, `generator_efficiency`, `heat_share`, `retention_days` | feed [[name, kg a day, volatile share, m3 of methane for each kg], ...]: gas, electricity, digester. Result: `methane_per_day`, `gas_energy_per_day`, `electricity_per_day`, `heat_per_day`, `mean_power`, `digester_volume`, `feeds` |
| `heat_to_power` | `cold`, `heat`, `hot`, `hours`, `share_of_carnot`, `type` | type thermoelectric, stirling, orc or steam, heat, hot, cold: power from a stove or waste heat. Result: `carnot`, `efficiency`, `power`, `heat_left`, `energy` |
| `year_balance` | `backup_efficiency`, `consumption`, `electricity_price`, `fuel_kwh_per_kg`, `sources` | sources {name: 12 kWh}, consumption, electricity_price: months without enough energy. Result: `produced`, `consumed`, `missing`, `surplus`, `covered_share`, `worst_month`, `worst_month_missing`, `months`, `cost_of_missing` |
| `pv_simulation` | `albedo`, `azimuth_deg`, `battery`, `battery_efficiency`, `buy_price`, `consumption`, `horizontal`, `latitude`, `longitude`, `losses`, `noct`, `power`, `profile`, `sell_price`, `temperature_coefficient`, `tilt_deg` | latitude, longitude, power, tilt_deg, azimuth_deg, consumption (kWh a year), profile (24 hours), battery (kWh): photovoltaic production of any place on the Earth, month by month, best tilt, share of the consumption, panels needed. Result: `yearly_energy`, `yearly_per_kw`, `monthly_energy`, `tilt_deg`, `best_tilt_deg`, `share_of_best`, `yearly_light_on_panel`, `yearly_light_horizontal`, `best_day_month`, `worst_day_month`, `months`, `consumption`, `from_grid`, `to_grid`, `self_sufficiency`, `power_for_the_year`, `power_for_worst_month`, `yearly_saving` |
| `battery_bank` | `I_max`, `I_recommended`, `I_short_circuit`, `V_min`, `charge_current`, `count`, `daily_sun`, `daily_use`, `efficiency`, `energy_each`, `load_power`, `max_per_group`, `usable_share`, `voltage` | count, energy_each, voltage, V_min, I_recommended, I_max, load_power, charge_current, daily_use: current, batteries needed, hours, days, short circuit. Result: `energy`, `usable_energy`, `load_current`, `hours_at_load`, `least_batteries`, `advised_batteries`, `enough_current`, `charge_current`, `hours_to_charge`, `short_circuit_current`, `days_without_sun` |
| `dc_line` | `ampacity`, `conductor_temperature`, `current`, `efficiency`, `factor`, `length`, `limit_percent`, `parallel`, `power`, `section`, `voltage` | power with the lowest voltage, or current; length, limit_percent, ampacity, parallel: section of a direct-current cable, drop, fuse. Result: `current`, `current_each`, `section_for_drop`, `standard_section`, `drop`, `drop_percent`, `loss`, `longest_length`, `fuse`, `ok` |

### Parts of a piston engine: two-stroke ports and pipe, piston, pin, rings, rod, crankshaft, flywheel, head, cooling (decision D174, drawer `engine_design`, level 46)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `two_stroke_ports` | `bore`, `chamber_volume`, `exhaust_deg`, `exhaust_height`, `exhaust_width`, `intake_deg`, `intake_height`, `intake_type`, `intake_width`, `n`, `rod`, `shape`, `stroke`, `transfer_deg`, `transfer_height`, `transfer_width` | bore, stroke, rod, n and for exhaust, transfer and intake the opening (exhaust_deg, transfer_deg, intake_deg) or the height, and the width; intake_type, chamber_volume: heights of the ports from the crank angles, time-area against the usual values, width needed, blowdown, trapped compression. Result: `displacement`, `ports`, `blowdown_deg`, `trapped_volume`, `compression_ratio`, `trapped_compression` |
| `crankcase_pump` | `bore`, `delivery_ratio`, `n`, `ratio`, `reed_velocity`, `stroke`, `transfer_area`, `transfer_deg`, `volume` | volume or ratio, n, transfer_area: primary compression, reeds. Result: `displacement`, `ratio`, `volume_piston_up`, `volume_piston_down`, `peak_pressure`, `air_flow`, `reed_area`, `transfer_velocity` |
| `expansion_chamber` | `area_ratio`, `baffle_deg`, `diffuser_deg`, `exhaust_deg`, `header_factor`, `inlet_diameter`, `n`, `port_area`, `stinger_factor`, `wave_speed` | exhaust_deg, n, inlet_diameter or port_area: every length and diameter of the tuned exhaust. Result: `tuned_length`, `inlet_diameter`, `header_length`, `diffuser_length`, `belly_diameter`, `belly_length`, `baffle_length`, `stinger_diameter`, `stinger_length`, `length_to_baffle` |
| `piston_design` | `T_cylinder`, `T_piston`, `bore`, `expansion_cylinder`, `expansion_piston`, `force_ratio`, `heat`, `material`, `p`, `rod`, `running_clearance`, `side_pressure`, `stress`, `stroke` | bore, p, material, heat: crown, skirt, play when cold. Result: `gas_force`, `crown_strength`, `crown_thickness`, `side_force`, `skirt_length`, `cold_clearance`, `cold_diameter` |
| `piston_pin` | `bearing_pressure`, `bore`, `d`, `d_i`, `force`, `length`, `p`, `ratio`, `small_end`, `stress` | p with bore, or force; d: size, stress. Result: `force`, `d`, `d_i`, `bearing_pressure`, `bending_stress`, `shear_stress`, `mass`, `ok` |
| `piston_rings` | `T_cylinder`, `T_ring`, `bore`, `expansion`, `gap_hot`, `rings`, `stress`, `wall_pressure` | bore: section, end gap. Result: `radial_thickness`, `axial_thickness_max`, `axial_thickness_min`, `cold_gap`, `groove_depth` |
| `connecting_rod` | `I`, `area`, `bolt_stress`, `bolts`, `bore`, `fatigue_limit`, `force`, `kf`, `n`, `p`, `rankine`, `reciprocating_mass`, `rho`, `rod`, `safety`, `stroke`, `t`, `ultimate_stress`, `yield_stress` | p with bore, stroke, rod, n, reciprocating_mass: I-section, buckling, fatigue, bolts. Result: `gas_force`, `inertia_force`, `area`, `buckling_load`, `buckling_safety`, `compression_stress`, `tension_stress`, `fatigue_safety`, `t`, `width`, `height`, `whip_stress`, `bolt_core_diameter`, `bolt_diameter` |
| `crankshaft` | `angle_deg`, `bearing_pressure`, `bending_stress`, `bore`, `flywheel_moment`, `force`, `journal_d`, `p`, `p_torque`, `pin_d`, `pin_length`, `rod`, `shear_stress`, `span`, `stroke`, `web_t`, `web_w` | p with bore, stroke, rod, span, p_torque at angle_deg: pin, webs, journals, stresses. Result: `gas_force`, `rod_force`, `tangential_force`, `radial_force`, `torque`, `pin_bending_moment`, `pin_d_top`, `pin_d_torque`, `pin_d`, `pin_length`, `pin_bending_stress`, `pin_shear_stress`, `web_t`, `web_w`, `web_stress`, `journal_moment`, `journal_d`, `journal_shear_stress`, `overlap`, `ok` |
| `flywheel_size` | `D`, `D_i`, `energy_swing`, `fluctuation`, `inertia`, `n`, `poisson`, `rho`, `stress`, `width` | inertia, or energy_swing with fluctuation; n, D: width, mass, burst speed. Result: `inertia_needed`, `inertia`, `width`, `mass`, `rim_speed`, `stress`, `highest_rpm`, `energy` |
| `cylinder_head` | `T_block`, `T_difference`, `T_head`, `bore`, `expansion_block`, `expansion_head`, `gasket_d`, `gasket_m`, `gasket_width`, `gasket_y`, `head_height`, `head_length`, `head_stress`, `p`, `preload_share`, `stud_stress`, `studs`, `wall_stress`, `wear` | bore, p, studs: thickness, studs. Result: `head_thickness`, `wall_thickness`, `gas_force`, `force_each`, `preload_each`, `stud_core`, `stud_diameter`, `bolt_circle`, `pitch`, `pitch_ok`, `clamp_seating`, `clamp_running`, `clamp_each`, `slide`, `bow_free` |
| `engine_cooling` | `T_air`, `T_wall`, `air_speed`, `cp`, `dT`, `dT_radiator`, `efficiency`, `fin_efficiency`, `h`, `heat_share`, `power`, `radiator_U`, `rho`, `type` | power, efficiency, type water or air: coolant, radiator, fins. Power and pressure come from the drawer piston_engines. Result: `fuel_power`, `heat`, `h`, `fin_area` |

### Air of a closed shelter and rain water (decision D177, drawer `shelter_water`, level 50)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `shelter_air` | `air_flow`, `air_per_person`, `co2_limit`, `co2_outside`, `co2_per_person`, `equipment`, `heat_per_person`, `inside_limit`, `outside`, `oxygen_limit`, `oxygen_per_person`, `people`, `volume`, `wall_loss` | people, volume, air_per_person (m3/h) or air_flow, co2_limit (0.01 for 1 %), equipment (W of servers), outside, inside_limit, wall_loss: CO2 reached, time without air, heat, temperature. Result: `air_needed`, `air_needed_per_person`, `closed_time_co2`, `closed_time_oxygen`, `closed_time`, `volume_per_person`, `air_flow`, `co2_reached`, `co2_ppm`, `oxygen_reached`, `air_changes`, `ok`, `heat`, `temperature_reached`, `air_for_heat` |
| `overpressure_valve` | `Cd`, `area`, `count`, `dp`, `flow` | flow with dp, or area of the leaks: openings that keep the over-pressure. Result: `dp`, `area`, `area_each`, `diameter_each`, `speed`, `force_on_door` |
| `carbon_filter` | `area`, `breakthrough`, `bulk_density`, `capacity`, `concentration`, `depth`, `flow`, `rate_constant`, `residence_time` | flow, area, depth or residence_time; concentration, capacity, rate_constant: activated carbon, contact time, life. Result: `depth`, `mass`, `face_velocity`, `residence_time` |
| `filter_train` | `clogging`, `duct_loss`, `fan_efficiency`, `flow`, `overpressure`, `stages` | flow, stages [[name, Pa, at this flow, exponent], ...], overpressure, duct_loss: pressure and power of the fan. Result: `clean_pressure`, `end_pressure`, `fan_power_clean`, `fan_power`, `air_power`, `stages` |
| `fallout_decay` | `at`, `rate`, `shelter_factor`, `stay_from`, `stay_to`, `time` | rate at time, at, stay_from, stay_to, shelter_factor: rule of seven and ten. Result: `exponent`, `after_7_times`, `after_49_times`, `rate_at`, `dose_outside`, `dose_inside` |
| `rain_tank` | `daily_use`, `dry_days`, `first_flush`, `monthly_rain`, `rainy_days`, `roof_area`, `runoff`, `start_share`, `tank` | roof_area, monthly_rain (12 values in mm), rainy_days, tank, daily_use, dry_days: water collected, share covered, roof needed. Result: `collected`, `spilled`, `missing`, `covered_share`, `days_without_water`, `autonomy_days`, `use_to_pass_dry_days`, `roof_needed`, `yearly_rain` |
| `water_disinfection` | `contact_time`, `demand`, `dose`, `flow`, `lamp_hours`, `product_density`, `product_share`, `residual`, `uv_nominal_flow`, `uv_power`, `volume` | volume with residual, demand, product_share: chlorine; or flow with uv_nominal_flow: ultraviolet. Result: `chlorine`, `product_volume`, `contact_value`, `uv_units`, `uv_load`, `energy_per_day`, `lamps_per_year` |
| `pressure_tank` | `flow`, `p_off`, `p_on`, `precharge`, `starts_per_hour`, `volume` | flow, p_on, p_off, starts_per_hour: tank of a water pump. Result: `volume`, `useful_water`, `water_share`, `precharge` |

### Design of 3D-printed parts (decision D179, drawer `printed_parts`, level 25)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `print_wall` | `layer_height`, `line_width`, `nozzle`, `thickness`, `use` | nozzle, layer_height, thickness, use: perimeters and wall. Result: `perimeters`, `wall`, `line_width`, `line_spacing`, `layer_height`, `walls`, `solid_layers`, `pin_min`, `hole_min`, `raised_detail_min` |
| `print_hole` | `axis`, `clearance`, `d`, `fit`, `hole_error`, `layer_height`, `material`, `scatter`, `shaft`, `shaft_error` | d, fit press, snug, sliding, free, print_in_place, hole_error (measured), axis: hole to draw. Result: `hole_cad`, `clearance`, `clearance_min`, `clearance_max`, `hole_error`, `test_holes`, `teardrop_top`, `flat_roof`, `flat_roof_width`, `shaft_cad` |
| `print_screw` | `E`, `axis`, `cycles`, `engagement`, `force`, `friction`, `hole_error`, `insert_diameter`, `insert_length`, `load_type`, `material`, `method`, `safety`, `size`, `strength`, `strength_z`, `temperature` | size, method self_tapping, insert, nut, through, force: hole, boss, pull-out, torque. Result: `hole`, `hole_cad`, `depth`, `boss_diameter`, `force_ultimate`, `force_allowed`, `safety`, `stripping_torque`, `tightening_torque`, `utilisation`, `ok`, `pocket_flats`, `pocket_corners`, `limited_by`, `washer` |
| `print_thread` | `E`, `clearance`, `cycles`, `engagement`, `force`, `layer_height`, `load_type`, `material`, `print`, `safety`, `size`, `strength`, `strength_z`, `temperature` | size, print: printed screw. Result: `external_diameter`, `internal_minor_diameter`, `core_diameter`, `force_core`, `force_bolt_thread`, `force_nut_thread`, `force_allowed`, `limited_by`, `core_break_force`, `core_twist_torque`, `layers_per_pitch`, `safety`, `utilisation`, `ok` |
| `snap_arm` | `E`, `arms`, `friction`, `lead_angle_deg`, `length`, `material`, `print`, `return_angle_deg`, `strain_limit`, `taper`, `thickness`, `undercut`, `use`, `width` | length, thickness, undercut (one may be missing), width, arms, use: snap hook, strain and forces. Result: `length`, `thickness`, `undercut`, `width`, `strain`, `strain_limit`, `undercut_max`, `thickness_max`, `length_min`, `bending_force`, `closing_force`, `opening_force`, `root_fillet`, `ok` |
| `snap_ring` | `E`, `d`, `distance_from_end`, `elastic`, `friction`, `lead_angle_deg`, `material`, `print`, `return_angle_deg`, `strain_limit`, `undercut`, `use`, `wall` | d, wall, undercut: round lid. Result: `undercut`, `undercut_max`, `strain`, `strain_limit`, `geometry_factor`, `position_factor`, `radial_force`, `closing_force`, `opening_force`, `ok` |
| `print_strength` | `E`, `arm`, `b`, `cycles`, `d`, `force`, `h`, `infill`, `layers`, `load`, `load_type`, `material`, `safety`, `strength`, `strength_z`, `stress_concentration`, `support`, `temperature`, `wall` | force, arm, b, h or d, wall, infill, layers along or across, load_type short, sustained, cyclic, temperature: stress, largest force. Result: `stress`, `allowable_stress`, `utilisation`, `force_max`, `safety`, `stiffness_share`, `ok`, `deflection`, `height_if_solid` |
| `print_orientation` | `E`, `cycles`, `load_type`, `material`, `safety`, `sigma_x`, `sigma_y`, `sigma_z`, `strength`, `strength_z`, `tau_xy`, `tau_xz`, `tau_yz`, `temperature` | sigma_x to tau_xz: which side up. Result: `best_vertical_axis`, `axes`, `ideal_vertical_direction`, `ideal_utilisation`, `von_mises`, `ok` |
| `print_press_fit` | `D_o`, `E`, `E_shaft`, `L`, `axis`, `d`, `friction`, `interference`, `material`, `retained`, `safety`, `scatter`, `strength`, `strength_z`, `temperature` | d, D_o, L, interference: shaft in a printed hub. Result: `interference`, `interference_max`, `pressure`, `hoop_stress`, `allowable_stress`, `push_in_force`, `holding_force`, `holding_torque`, `safety`, `ok`, `printable` |
| `print_size` | `T_assembly`, `T_max`, `T_min`, `alpha`, `alpha_other`, `drawn`, `material`, `measured`, `shrinkage`, `size` | size, shrinkage or drawn and measured, T_min, T_max: scale, slots. Result: `shrinkage`, `scale`, `cad_size`, `correction`, `movement_hot`, `movement_cold`, `slot_length_extra` |
| `print_overhang` | `angle_deg`, `bridge`, `layer_height`, `limit_deg`, `line_width`, `material`, `nozzle` | angle_deg, bridge: supports. Result: `angle_max_deg`, `bridge_clean`, `bridge_max`, `foot_chamfer`, `step_per_layer`, `hanging_share`, `needs_support`, `bridge_result` |
| `living_hinge` | `E`, `angle_deg`, `layer_height`, `length`, `material`, `strain_limit`, `thickness`, `use`, `width` | thickness, length, angle_deg. Result: `thickness`, `length`, `length_min`, `bend_radius`, `strain`, `strain_limit`, `layers`, `closing_moment`, `ok` |

### Machines with exchangeable heads, whole engine, coils, frames (decision D180; drawers `design_common`, `forming_molding`, `shelter_water`, `piston_engines`, `eng_heat`, `eng_structures`)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `shaft_guide` | `C`, `E`, `bushing_spacing`, `bushings_per_shaft`, `d`, `distance`, `ends`, `force`, `limit`, `load_factor`, `offset`, `reference_km`, `rho`, `shaft_spacing`, `shafts`, `span`, `tilt_limit_deg` | force, span, d, bushing_spacing, C, limit, ends supported or clamped: bending and tilt of round shafts, life of the bushings. Result: `shaft_force`, `deflection`, `deflection_middle`, `own_weight_deflection`, `bushing_tilt_deg`, `bending_stress`, `stiffness`, `d_needed`, `bushing_force`, `life_km`, `ok` |
| `kinematic_coupling` | `E`, `arm`, `ball_d`, `force`, `nu`, `preload`, `pull`, `radius`, `safety`, `torque`, `yield_stress` | ball_d, radius, force, arm, pull, torque, preload: exchangeable head on three balls and V grooves. Result: `preload`, `preload_needed`, `contact_force_max`, `contact_radius`, `contact_pressure`, `contact_pressure_allowed`, `stiffness`, `ball_d_min`, `ok` |
| `fan_duct` | `Q_max`, `arrangement`, `curve`, `fans`, `known_drop`, `known_flow`, `loss_coefficient`, `outlet_area`, `p_max`, `rho`, `target_speed` | curve or p_max and Q_max, fans, outlet_area, loss_coefficient or known_flow and known_drop, target_speed: working point and air speed. Result: `flow`, `pressure`, `outlet_speed`, `share_of_free_flow`, `air_power`, `jet_force`, `ok`, `outlet_area_max` |
| `hotend_power` | `T_nozzle`, `T_room`, `core_share`, `cp`, `filament_d`, `flow`, `heater_power`, `k`, `layer_height`, `line_width`, `loss`, `material`, `melt_length`, `print_speed`, `rho` | material, flow or print_speed with line_width and layer_height, melt_length, heater_power: heat and largest flow. Result: `flow`, `melt_power`, `power`, `heater_suggested`, `filament_speed`, `heating_time`, `melt_length_needed`, `flow_max`, `ok` |
| `heated_bed` | `E`, `T_bed`, `T_room`, `cp`, `emissivity`, `expansion`, `insulation`, `insulation_k`, `length`, `load`, `mass`, `power`, `supports_span`, `thickness`, `time`, `voltage`, `width` | width, length, T_bed, mass, power or time, voltage, thickness with supports_span (growth, sag). Result: `power`, `holding_power`, `loss_above`, `loss_below`, `heating_time`, `power_density`, `ok`, `current`, `growth`, `sag` |
| `laser_spot` | `M2`, `T_change`, `absorption`, `beam_d`, `contour`, `cp`, `divergence_mrad`, `exposure_limit`, `focal_length`, `latent`, `power`, `rho`, `speed`, `spot_d`, `thickness`, `wavelength` | power, wavelength, beam_d with focal_length or spot_d, speed, absorption, thickness: spot, depth, fastest cut, danger to the eye. Result: `spot_d`, `focus_depth`, `irradiance`, `energy_per_length`, `fluence`, `depth_max`, `eye_hazard_distance`, `divergence_after_focus_mrad`, `speed_max`, `cut_time` |
| `gripper_force` | `acceleration`, `cups`, `friction`, `jaws`, `kind`, `mass`, `offset`, `pad_area`, `pad_length`, `safety`, `surface`, `vacuum` | mass, acceleration, friction, jaws, offset; kind vacuum with cups, vacuum, surface: force of the jaws, size of the cups. Result: `load`, `force_each_jaw`, `force_total`, `pad_pressure`, `cup_area`, `cup_d` |
| `milled_part` | `E_part`, `E_tool`, `corner_radius`, `force`, `limit`, `pocket_depth`, `tool_d`, `wall_h`, `wall_l`, `wall_t` | tool_d or corner_radius, pocket_depth, force, limit, wall_t, wall_h: bending of end mill and wall, corner radius. Result: `tool_d`, `tool_length_out`, `length_over_diameter`, `tool_deflection`, `tool_d_min`, `corner_radius_min`, `tool_d_max`, `wall_deflection`, `wall_t_min`, `ok` |
| `stepper_heat` | `R_th`, `T_limit`, `T_room`, `area`, `current`, `h`, `hold_share`, `length`, `phases`, `resistance`, `size` | current (peak), resistance, R_th or size with length: temperature, largest current. Result: `loss`, `temperature_rise`, `case_temperature`, `R_th`, `current_max`, `ok` |
| `helical_coil` | `D`, `T_in`, `T_out`, `T_wall`, `cp`, `d`, `flow`, `k`, `length`, `m_dot`, `mu`, `pitch`, `rho`, `turns`, `velocity` | d, D, pitch, turns, length or T_out, flow, rho, mu, cp, k, T_in, T_wall: heat and pressure drop of a tube bent into a helix. Result: `length`, `turns`, `height`, `velocity`, `Re`, `Re_critical`, `Dean`, `Pr`, `regime`, `Nu`, `h`, `friction_factor`, `pressure_drop`, `effectiveness`, `friction_ratio`, `T_out`, `heat` |
| `engine_layout` | `bore`, `chamber_volume`, `clearance_min`, `close_abdc`, `compression_height`, `counterweight_radius`, `deck_height`, `exhaust_close_atdc`, `exhaust_lift`, `exhaust_open_bbdc`, `gasket`, `gasket_bore`, `intake_lift`, `open_btdc`, `piston_volume`, `pocket`, `rod`, `skirt_below_pin`, `stroke`, `valve_angle_deg`, `valve_recess` | rod, compression_height, deck_height, gasket, skirt_below_pin, counterweight_radius, chamber_volume, valve lifts and timing: do the parts fit. Result: `deck_clearance`, `squish`, `rod_ratio`, `rod_angle_max_deg`, `deck_height_suggested`, `skirt_counterweight`, `clearance_volume`, `compression_ratio`, `intake_clearance`, `intake_clearance_deg`, `exhaust_clearance`, `exhaust_clearance_deg`, `ok`, `faults` |
| `knock_margin` | `T_intake`, `curve`, `duration_deg`, `gamma`, `ignition_deg`, `n`, `octane` | curve of cylinder_pressure, octane, n, ignition_deg, duration_deg: knock integral, octane needed. Result: `knock_integral`, `knocks`, `octane_needed`, `end_gas_temperature`, `knock_deg` |
| `torsional_vibration` | `G`, `L`, `d`, `inertias`, `margin`, `n_max`, `n_min`, `orders`, `stiffness`, `strokes` | inertias, stiffness or d and L, n_min, n_max, strokes: natural frequencies and critical speeds. Result: `frequencies`, `shapes`, `stiffness`, `critical_speeds`, `ok` |
| `engine_oil` | `T_rise`, `bearings`, `clearance`, `cp`, `d`, `eccentricity`, `efficiency`, `land`, `margin`, `mu`, `n`, `oil_share`, `power`, `pressure`, `pump_efficiency`, `pump_ratio`, `rho` | power, n, T_rise, bearings, d, land, clearance, mu: heat in the oil, flow, pump. Result: `oil_heat`, `flow_cooling`, `flow_each_bearing`, `flow_bearings`, `flow`, `pump_flow`, `pump_displacement`, `oil_volume` |
| `frame_vibration` | `A`, `E`, `G`, `I`, `Iy`, `Iz`, `J`, `divisions`, `excitation`, `masses`, `members`, `modes`, `nodes`, `nu`, `rho`, `supports` | nodes, members, supports, masses, E, A, I or Iy, Iz, J, rho, excitation: natural frequencies of a frame. Result: `frequencies`, `shapes`, `total_mass`, `nearest`, `ok` |

### Mechanics: profiles, joints, teeth, cams, bearings (decision D183)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `steel_profile` | `A_needed`, `I_needed`, `W_needed`, `bend_radius`, `forming`, `fy`, `length`, `plastic`, `profile`, `rho`, `series` | profile (IPE 200, UPE 100, SHS 60x4, L 50x5, FL 50x5, RD 20, T 50x6, U 40x40x3 and C 60x30x10x2 bent) or series with W_needed: A, I, W, mass, class. Result: `name`, `h`, `b`, `tw`, `tf`, `r`, `A`, `Iy`, `Iz`, `Wel_y`, `Wel_z`, `Wpl_y`, `Wpl_z`, `It`, `Iw`, `Av_z`, `i_y`, `i_z`, `mass_per_length`, `class_bending`, `class_compression`, `t`, `mass` |
| `cam_profile` | `E`, `base_radius`, `dwell_deg`, `follower`, `force`, `law`, `lift`, `mass`, `n`, `nu`, `offset`, `points`, `preload`, `return_deg`, `return_law`, `rise_deg`, `roller_radius`, `stiffness`, `width` | lift, rise_deg, dwell_deg, return_deg, law (cycloidal, poly_345, valve), n, base_radius, follower roller or flat, roller_radius, mass, stiffness, preload: acceleration, pressure angle, smallest radius, contact. Result: `velocity_max`, `acceleration_max`, `deceleration_max`, `jerk_max`, `radius_min`, `pressure_angle_deg`, `contact_force_max`, `contact_force_min`, `spring_force_needed`, `torque_max`, `stays_in_contact`, `contact_pressure_max`, `face_width_needed`, `table` |
| `bolted_joint` | `E_bolt`, `E_parts`, `P`, `clamp_force`, `clamp_length`, `d`, `embedding`, `grade`, `head_d`, `hole_d`, `load_introduction`, `load_max`, `load_min`, `mu_head`, `mu_slip`, `mu_thread`, `outer_d`, `preload`, `pressure_limit`, `shank_length`, `shear_force`, `size`, `tapped`, `tightening_factor`, `use` | size, grade, clamp_length, load_max, load_min, clamp_force or shear_force with mu_slip, tightening_factor, embedding: preload, torque, fatigue (VDI 2230). Result: `bolt_compliance`, `parts_compliance`, `load_factor`, `embedding_loss`, `preload_min_needed`, `preload_max_needed`, `preload_allowed`, `preload`, `torque`, `clamp_force_left`, `bolt_force_max`, `stress_equivalent`, `yield_safety`, `alternating_stress`, `fatigue_limit`, `fatigue_safety`, `head_pressure`, `ok` |
| `bolt_group` | `Fx`, `Fy`, `Fz`, `Mx`, `My`, `Mz`, `bolts`, `shear_resistance`, `tension_resistance`, `x`, `y`, `z` | bolts [[x, y], ...], Fx, Fy, Fz, point x, y, z, Mx, My, Mz: force on every bolt. Result: `centre`, `shear_forces`, `tension_forces`, `shear_max`, `tension_max`, `worst_bolt`, `twisting_moment`, `utilisation`, `ok` |
| `weld_group` | `Fx`, `Fy`, `Fz`, `Mx`, `My`, `Mz`, `a`, `beta_w`, `fu`, `gamma_M2`, `steel`, `welds`, `x`, `y`, `z` | welds [[x1, y1, x2, y2], ...], a, load as bolt_group, steel: worst stress, throat needed. Result: `utilisation`, `ok`, `stress_equivalent`, `sigma_perp`, `tau_perp`, `tau_par`, `worst_weld`, `force_per_length`, `throat_needed`, `centre`, `length`, `twisting_moment` |
| `pin_joint` | `F`, `d`, `fu_pin`, `fy_pin`, `fy_plate`, `gamma_M0`, `gamma_M2`, `gap`, `hole_d`, `planes`, `replaceable`, `t_middle`, `t_outer` | F, t_middle, t_outer, gap, d, fy_pin, fu_pin, fy_plate, planes: shear, bearing, bending of a pin. Result: `d_needed`, `pin_moment`, `shear_stress`, `bearing_pressure`, `bending_stress`, `shear_use`, `bearing_use`, `bending_use`, `combined_use`, `ok`, `edge_ahead`, `edge_beside` |
| `disc_spring` | `D_i`, `D_o`, `E`, `F`, `deflection`, `friction`, `h0`, `nu`, `parallel`, `series`, `stress_limit`, `t` | D_o, D_i, t, h0, deflection or F, parallel, series: force, stiffness, stress. Result: `force`, `deflection`, `stiffness`, `force_flat`, `share_of_flat`, `stress_1`, `stress_2`, `stress_3`, `stress_4`, `stack_height`, `energy` |
| `torsion_spring` | `D`, `E`, `F`, `L`, `N`, `angle_deg`, `arm_1`, `arm_2`, `b`, `d`, `full_leaves`, `kind`, `leaves`, `stress_limit`, `t`, `torque` | kind helical (d, D, N, torque or angle_deg, arms) or leaf (L, b, t, leaves, F): rate, stress. Result: `torque`, `angle_deg`, `rate_per_degree`, `active_turns`, `stress`, `inner_diameter_loaded`, `length_loaded`, `force`, `deflection`, `stiffness` |
| `sling_load` | `angle_deg`, `dynamic`, `hitch`, `leg_length`, `legs`, `mass`, `offset`, `spread`, `wll` | mass, legs, angle_deg from the vertical or leg_length with spread, hitch, wll: force in a sling. Result: `leg_force`, `angle_deg`, `horizontal_force`, `wll_needed`, `legs_counted`, `ok` |
| `shaft_coupling` | `J_load`, `J_motor`, `d`, `excitation`, `grade`, `kind`, `length`, `mu`, `peak_torque`, `rated_torque`, `ratio`, `safety`, `screw_force`, `screw_use`, `screws`, `service_factor`, `size`, `stiffness`, `torque` | kind elastic (torque, service_factor, stiffness, J_motor, J_load) or clamp (d, screws, size, grade): size, natural frequency, torque of a split hub. Result: `torque_to_choose`, `ok`, `frequency`, `locked_frequency`, `twist_deg`, `screw_force`, `torque_slip`, `torque_slip_even`, `slip_safety`, `screw_force_needed` |
| `bearing_pair` | `C_A`, `C_B`, `Fa`, `Fr_A`, `Fr_B`, `X`, `Y_A`, `Y_B`, `e_A`, `e_B`, `life_required`, `n`, `type` | Fr_A, Fr_B, Fa, Y_A, Y_B, C_A, C_B, n, type: thrust that tapered or angular bearings give each other, life. Result: `thrust_own_A`, `thrust_own_B`, `axial_A`, `axial_B`, `P_A`, `life_revolutions_A`, `life_hours_A`, `P_B`, `life_revolutions_B`, `life_hours_B`, `life_hours_both` |
| `oil_film` | `E1`, `E2`, `F`, `R_x`, `R_y`, `kind`, `length`, `nu1`, `nu2`, `pressure_viscosity`, `roughness_1`, `roughness_2`, `speed`, `viscosity` | kind line or point, F, length, R_x, speed, viscosity, roughness_1: oil film between rolling surfaces. Result: `film_min`, `film_centre`, `contact_pressure`, `film_ratio`, `regime` |
| `gear_tooth` | `a`, `addendum`, `alpha_deg`, `b`, `beta_deg`, `dedendum`, `k1`, `k2`, `m`, `pin_d`, `thinning`, `x1`, `x2`, `z1`, `z2` | m, z1, z2, x1, x2, beta_deg, a, thinning, pin_d: profile shift, span over teeth, over pins, backlash. Result: `a`, `a_without_play`, `working_angle_deg`, `contact_ratio`, `backlash`, `ratio`, `d1`, `da1`, `df1`, `db1`, `thickness_1`, `tip_thickness_1`, `k1`, `span_1`, `over_pins_1`, `d2`, `da2`, `df2`, `db2`, `thickness_2`, `tip_thickness_2`, `k2`, `span_2`, `over_pins_2` |
| `gear_strength` | `E`, `K_A`, `K_V`, `K_alpha`, `K_beta`, `P`, `S_F_min`, `S_H_min`, `T1`, `a`, `addendum`, `alpha_deg`, `b`, `beta_deg`, `dedendum`, `m`, `n1`, `nu`, `rack_radius`, `sigma_F_lim`, `sigma_H_lim`, `x1`, `x2`, `z1`, `z2` | m, z1, z2, x1, x2, b, T1 or P with n1, K_A, K_V, K_beta, sigma_F_lim, sigma_H_lim: ISO 6336 safety of root and flank. Result: `T1`, `tangential_force`, `contact_ratio`, `overlap_ratio`, `K_total`, `Y_F1`, `Y_S1`, `sigma_F1`, `Y_F2`, `Y_S2`, `sigma_F2`, `sigma_H1`, `sigma_H2`, `Z_H`, `Z_eps`, `S_F1`, `S_F2`, `S_H1`, `S_H2`, `ok` |
| `position_tolerance` | `clearance`, `dx`, `dy`, `fastener`, `hole_actual`, `hole_min`, `modifier`, `pin_max`, `tolerance` | hole_min, pin_max, fastener floating or fixed, tolerance, modifier maximum_material, hole_actual, dx, dy: position tolerance of holes. Result: `tolerance_allowed`, `virtual_size`, `bonus`, `tolerance_total`, `position_error`, `ok` |
| `bearing_life`, `more keys` | `C`, `C0`, `C_u`, `Fa`, `Fr`, `L10h_req`, `P`, `X`, `Y`, `a1`, `d_m`, `e_C`, `f0`, `n`, `p`, `reliability`, `type`, `viscosity` | C, P or Fr with Fa, type ball or roller, n, L10h_req; C0 and f0 (deep groove); reliability; C_u, e_C, viscosity, d_m (oil and dirt, ISO 281): life of a rolling bearing. Result: `P`, `p`, `a1`, `viscosity_needed`, `kappa`, `a_ISO`, `L10`, `L10_mrev`, `L_na`, `L10h`, `L_nah`, `L_nmh` |
| `spring_helical`, `more keys` | `D`, `D_o`, `F`, `F_initial`, `F_max`, `F_min`, `G`, `L0`, `Na`, `R_m`, `d`, `deflection`, `ends`, `excitation`, `peened`, `rho` | d, D, Na, G, F, L0, ends: rate, stress, solid length; F_min, F_max, R_m (fatigue), F_initial (tension spring), rho, excitation. Result: `D`, `C`, `k`, `K_W`, `K_B`, `tau_alternating`, `tau_mean`, `fatigue_safety`, `m_active`, `f_n`, `frequency_ratio`, `F`, `deflection`, `tau`, `tau_wahl`, `sigma_hook` |
| `interference_fit`, `more keys` | `D_o`, `E_hub`, `E_shaft`, `L`, `Re_hub`, `Rz_hub`, `Rz_shaft`, `alpha_hub`, `clearance`, `d`, `d_i`, `delta`, `mu`, `n`, `nu_hub`, `nu_shaft`, `rho` | Rz_hub, Rz_shaft (roughness flattened), n with rho (speed that loosens the hub), Re_hub. Result: `p`, `sigma_t_hub`, `sigma_r_hub`, `sigma_vm_hub`, `sigma_t_shaft`, `sigma_r_shaft`, `delta_effective`, `n_release`, `yield_safety_hub`, `F_axial`, `T` |

### Workshop and 3D printer (decision D184)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `machining_time` | `batch`, `cuts`, `load_time`, `machine_rate`, `rapid`, `setup`, `tool_change` | cuts [{kind turn, face, mill or drill, length, width, D, speed (m/min) or n, f or fz, teeth, stock, depth}], batch, setup, machine_rate: time and cost of a part. Result: `cuts`, `cutting_time`, `rapid_time`, `tool_changes`, `time_each`, `time_batch`, `time_per_part`, `cost_per_part` |
| `workholding_force` | `arm`, `clamps`, `contact_area`, `force`, `height`, `jaw_mass`, `jaws`, `kind`, `lift`, `mu`, `mu_base`, `n`, `pitch`, `pressure_limit`, `radius`, `safety`, `screw_d`, `torque` | kind vise, clamps or chuck, force, lift, torque with radius, mu, safety, height with arm, jaw_mass with n: clamping force. Result: `force_each`, `force_total`, `screw_torque`, `pressure`, `ok`, `centrifugal_loss`, `force_against_tipping` |
| `drilling_tapping` | `P`, `breaking_torque`, `d`, `depth`, `engagement`, `f`, `kc11`, `kind`, `mc`, `n`, `peck`, `pilot_d`, `point_deg`, `size` | kind drill (d, f, n, kc11, mc, depth, pilot_d, peck) or tap (size, kc11, engagement): thrust, torque, time, hole. Result: `thrust`, `torque`, `specific_force`, `power`, `pecks`, `time`, `hole_d`, `safety` |
| `chatter_lobes` | `angle_deg`, `d`, `damping`, `depth`, `frequency`, `kr`, `kt`, `mass`, `milling`, `n`, `n_max`, `n_min`, `process`, `stiffness`, `teeth`, `width` | process milling or turning, frequency, stiffness, damping, kt, kr, teeth, d, width, n, depth: stable depth at every speed. Result: `depth_always_stable`, `best_rpm`, `depth_at_best`, `chatter_frequency`, `table`, `depth_limit`, `stable` |
| `spindle_stiffness` | `E`, `bearing_dn`, `d`, `d_i`, `d_nose`, `dn_limit`, `force`, `friction_torque`, `k_front`, `k_rear`, `n`, `overhang`, `span` | d, span, overhang, k_front, k_rear, force: stiffness at the nose, best span. Result: `stiffness`, `shares`, `best_span`, `deflection`, `dn`, `ok`, `heat` |
| `timing_belt` | `belt_teeth`, `center`, `force`, `loop`, `mass_per_length`, `n1`, `pitch`, `pretension`, `span`, `strand_stiffness`, `tension_allowed`, `torque`, `z1`, `z2` | pitch, z1, z2, center or belt_teeth, force or torque, strand_stiffness, mass_per_length: toothed belt length, tension, stretch. Result: `belt_teeth`, `belt_length`, `center`, `pitch_d1`, `pitch_d2`, `teeth_in_mesh`, `ratio`, `force`, `force_per_tooth`, `pretension`, `tight_side`, `safety`, `ok`, `stiffness`, `stretch`, `pluck_frequency` |
| `cutting_stock` | `kerf`, `pieces`, `price`, `rotate`, `stock` | pieces [[length, number], ...] with stock a length, or [[width, height, number], ...] with stock [width, height], kerf, price: bars or sheets needed, cutting patterns. Result: `stock_needed`, `patterns`, `proven_least`, `waste_share`, `used`, `cost`, `layout` |
| `adhesive_joint` | `E1`, `E2`, `G`, `bond`, `force`, `overlap`, `safety`, `strength`, `t1`, `t2`, `width` | force, width, overlap, t1, t2, E1, E2, G, bond, strength: glued lap joint. Result: `mean_stress`, `peak_stress`, `peak_ratio`, `useful_overlap`, `force_allowed`, `ok` |
| `coating_thickness` | `area`, `current_density`, `d`, `efficiency`, `kind`, `metal`, `thickness`, `time` | metal or kind anodizing, current_density (A/m2), time or thickness, area, d: electroplating. Result: `thickness`, `time`, `growth_diameter`, `current`, `mass`, `d_after` |
| `temper_equivalent` | `T`, `T_new`, `constant`, `curve`, `hardness`, `time`, `time_new` | T, time, T_new or time_new, curve [[T, hardness], ...], hardness: tempering of steel. Result: `parameter`, `hardness`, `time_equal` |
| `mold_filling` | `E_hot`, `K`, `core_d`, `core_length`, `draft_deg`, `flow_length`, `flow_width`, `machine_pressure`, `mu`, `n`, `nu`, `runner_d`, `runner_length`, `shrinkage`, `time`, `volume`, `wall` | volume, time, wall, flow_length, flow_width, K, n, runner_d; core_d, core_length, E_hot, shrinkage: injection pressure, ejection force. Result: `flow`, `shear_rate`, `cavity_drop`, `runner_drop`, `runner_shear_rate`, `injection_pressure`, `mean_cavity_pressure`, `flow_ratio`, `ok`, `core_pressure`, `ejection_force`, `draft_free_deg` |
| `extruder_push` | `K`, `efficiency`, `filament_d`, `flow`, `gear_d`, `grip`, `melt_d`, `melt_length`, `motor_torque`, `n`, `nozzle_d`, `nozzle_length`, `ratio` | flow, nozzle_d, K, n, motor_torque, ratio, gear_d: pressure in the nozzle, push of the extruder, largest flow. Result: `pressure`, `force`, `shear_rate`, `push_of_motor`, `push_available`, `flow_limit`, `margin`, `ok` |
| `print_job` | `acceleration`, `area`, `copies`, `density`, `energy_price`, `filament_d`, `height`, `horizontal_area`, `infill`, `layer_change`, `layer_height`, `line_width`, `max_flow`, `power`, `price`, `segment`, `speed`, `top_bottom`, `travel_share`, `volume`, `walls`, `warm_up`, `waste` | volume, area, height, layer_height, line_width, walls, infill, speed, acceleration, max_flow, price: time, mass, filament, cost. Result: `time`, `mass`, `filament_length`, `plastic_volume`, `layers`, `mean_speed`, `flow`, `solid_share`, `energy`, `cost` |
| `power_budget` | `drop_limit`, `length`, `loads`, `margin`, `simultaneity`, `voltage` | loads [{name, power or current, voltage, duty, peak, length}], voltage, margin: power supply, fuses and wires of a machine. Result: `peak_power`, `mean_power`, `supply_power`, `supply_current`, `branches` |
| `gauge_rr` | `data`, `sigma`, `tolerance` | data [operator][part][reading], tolerance: repeatability and reproducibility of a gauge. Result: `repeatability`, `reproducibility`, `grr`, `part_variation`, `share_of_variation`, `categories`, `share_of_tolerance`, `verdict` |
| `length_measurement` | `P`, `T_part`, `T_scale`, `abbe_offset`, `alpha_part`, `alpha_scale`, `angle_deg`, `blocks`, `length`, `misalign_deg`, `sine_bar`, `thread_d`, `tilt_deg`, `wire_d` | length, T_part, T_scale (to 20 C); thread_d, P (three wires); sine_bar, angle_deg: corrected measures. Result: `length_20`, `correction`, `abbe_error`, `best_wire`, `over_wires`, `pitch_diameter`, `blocks` |

### Heat of motors and electronics, refrigerants, safety valves, systems (decision D185)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `stepper_driver` | `R_on`, `R_th`, `T_motor`, `T_room`, `T_shutdown`, `chop_frequency`, `current`, `driver`, `hold_share`, `holding_torque`, `idle_current`, `load_torque`, `margin`, `microsteps`, `rated_current`, `steps`, `switch_time`, `travel`, `voltage` | driver A4988, DRV8825, TMC2209 or other (R_on), current (peak), voltage, R_th, T_room; holding_torque, load_torque, microsteps, T_motor: chip temperature, overtemperature shutdown and lost steps, safe current, lag. Result: `junction_temperature`, `loss`, `current_safe`, `current_shutdown`, `shuts_down`, `ok`, `R_th_needed`, `torque_share`, `torque_hot`, `torque_microstep`, `lag_microsteps`, `position_error` |
| `refrigerant_properties` | `T`, `fluid`, `p`, `subcooling`, `superheat`, `x` | fluid (R134a, R290, R600a, R32, R410A, R1234yf, R1234ze(E), R744, R717), T or p, x, superheat or subcooling: pressure, enthalpy, density. Result: `fluid`, `T`, `p`, `h_liquid`, `h_vapour`, `latent`, `s_liquid`, `s_vapour`, `rho_liquid`, `rho_vapour`, `v_vapour`, `T_state`, `h`, `s`, `v`, `critical_temperature`, `critical_pressure`, `safety_class`, `gwp_100`, `rho`, `phase` |
| `relief_valve` | `M`, `T`, `Z`, `area`, `bore`, `discharge`, `flow`, `gamma`, `heat`, `kind`, `latent`, `mass_flow`, `overpressure`, `p_back`, `p_set`, `rho` | kind gas, steam or liquid, mass_flow or heat with latent, p_set, T, M, gamma, rho, bore: area and orifice of a safety valve. Result: `relieving_pressure`, `flow_state`, `critical_ratio`, `mass_flow`, `area_needed`, `bore_needed`, `orifice`, `capacity`, `ok` |
| `heatsink_design` | `R_junction`, `T_air`, `T_limit`, `emissivity`, `fin_height`, `fin_thickness`, `fins`, `flow`, `k`, `length`, `power`, `speed`, `width` | power, width, length, fin_height, fins, T_air, T_limit, R_junction; speed or flow with a fan: finned heat sink. Result: `R_th`, `base_temperature`, `junction_temperature`, `fins`, `best_fins`, `gap`, `film_coefficient`, `R_th_allowed`, `ok`, `speed`, `flow`, `pressure_drop` |
| `enclosure_cooling` | `T_in`, `T_out`, `altitude`, `depth`, `filter_factor`, `height`, `k`, `place`, `power`, `sun`, `width` | power, height, width, depth, place, T_out, T_in: closed box, fan or cooling unit. Result: `surface`, `T_closed`, `ok_closed`, `heat_for_the_fan`, `air_flow`, `fan_flow`, `opening_area` |
| `pipe_insulation` | `T_air`, `T_fluid`, `T_surface`, `d`, `dew_point`, `emissivity`, `h_out`, `hours`, `humidity`, `k`, `length`, `loss_max`, `price_energy`, `shape`, `thickness`, `water`, `wind` | shape pipe or flat, d, thickness or loss_max, T_surface or humidity, T_fluid, T_air, k, wind, water: insulation, condensation, freezing. Result: `thickness`, `loss`, `loss_bare`, `saving`, `surface_temperature`, `critical_radius`, `dew_point`, `time_to_zero`, `time_to_freeze` |
| `hydrogen_service` | `HRC`, `Rm`, `T`, `area`, `cycles`, `diffusivity`, `diffusivity_energy`, `material`, `p`, `permeability`, `permeability_energy`, `thickness` | p, T, thickness (300-series steel), Rm, HRC, cycles: permeation of hydrogen, choice of the steel. Result: `fugacity`, `flux`, `time_to_cross`, `loss_a_year`, `steel_accepted` |
| `turbocharger` | `T_charge`, `T_exhaust`, `T_in`, `afr`, `bsfc`, `coolant`, `displacement`, `eta_compressor`, `eta_mechanical`, `eta_turbine`, `intercooler`, `intercooler_drop`, `lambda`, `n`, `p_exhaust_back`, `p_in`, `power`, `strokes`, `ve` | power, displacement, n, ve, lambda, T_in, eta_compressor, intercooler, T_exhaust: boost, air flow, turbine. Result: `pressure_ratio`, `boost`, `air_flow`, `corrected_flow`, `T_compressor_out`, `T_charge`, `compressor_power`, `turbine_expansion`, `p_before_turbine`, `fuel_flow`, `intercooler_heat` |
| `fuel_injector` | `bsfc`, `dead_time`, `discharge`, `dp`, `dp_rated`, `duty`, `flow_rated`, `injectors`, `n`, `power`, `return_share`, `rho`, `strokes` | power, bsfc (g/kWh), injectors, n, duty, dp, flow_rated: injector size, pulse, fuel pump. Result: `fuel_flow`, `injector_flow`, `hole_d`, `pump_flow`, `shot`, `pulse`, `duty_used`, `ok` |
| `engine_starting` | `I_max`, `L`, `R`, `R_battery`, `R_cable`, `T`, `cylinders`, `displacement`, `dwell`, `efficiency`, `fmep`, `gap`, `kind`, `n`, `p`, `strokes`, `torque`, `voltage` | kind ignition (L, R, voltage, dwell or I_max, gap, p, T, n) or starter (displacement, n, R_battery): coil, spark, cranking current. Result: `dwell`, `current`, `energy`, `breakdown_voltage`, `spark_period`, `dwell_share`, `torque`, `mechanical_power`, `electric_power`, `largest_power`, `ok`, `terminal_voltage` |
| `compressed_air` | `duty`, `efficiency`, `kind`, `leak`, `leaks`, `p`, `p_start`, `pipe_d`, `pipe_length`, `pump_flow`, `pump_limit`, `starts_per_hour`, `tank`, `tank_drop`, `users`, `vacuum`, `volume` | p, users [[free air a cycle m3, cycles a minute]], pipe_length: compressor, tank, pipe; kind vacuum: volume, pump_flow, vacuum: time. Result: `air_used`, `compressor_flow`, `power`, `tank`, `energy_per_m3`, `fill_time`, `pipe_needed`, `vacuum_reached`, `ok`, `time` |
| `plate_exchanger` | `T_cold_in`, `T_cold_out`, `T_hot_in`, `T_hot_out`, `chevron`, `drop_max`, `enlargement`, `fouling`, `gap`, `k_plate`, `margin`, `plate_height`, `plate_width`, `plates`, `port_d`, `power`, `thickness` | power, T_hot_in, T_hot_out, T_cold_in, T_cold_out, plates, plate_width, plate_height, chevron: water to water. Result: `plates`, `area`, `U`, `mean_difference`, `h_hot`, `h_cold`, `drop_hot`, `drop_cold`, `Re_hot`, `Re_cold`, `flow_hot`, `flow_cold`, `power_available`, `ok` |
| `load_sensing` | `Q_pump`, `efficiency`, `hours`, `margin`, `p_max`, `price_energy`, `users` | users [{name, Q, p}], margin, p_max, efficiency: pump pressure, heat, saving against a fixed pump. Result: `pump_pressure`, `flow`, `useful_power`, `shaft_power`, `heat`, `losses`, `system_efficiency`, `fixed_pump_power`, `fixed_pump_heat`, `power_saved` |
| `hydrostatic_drive` | `V_motor`, `V_pump`, `em_motor`, `em_pump`, `ev_motor`, `ev_pump`, `flushing`, `gear`, `n_pump`, `p`, `p_charge`, `swash`, `torque_needed`, `wheel_r` | V_pump, V_motor, n_pump, p, p_charge, gear, wheel_r: speed, torque, charge pump, heat of a closed loop. Result: `motor_rpm`, `motor_torque`, `output_rpm`, `output_torque`, `loop_flow`, `charge_flow`, `charge_pump_volume`, `power_in`, `power_out`, `efficiency`, `heat`, `vehicle_speed`, `pull` |
| `manifold_block` | `Re`, `channels`, `rho`, `safety`, `size`, `speed_limit`, `wall_min` | size, Re, channels [{name, line, from, to, d, p, Q}]: walls between drilled channels, speeds. Result: `channels`, `walls`, `mass`, `ok` |

### Cables, drives, sensors, small power electronics, safety distance (decision D186)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `cable_ampacity` | `ambient`, `arrangement`, `breaker`, `circuits`, `conductors`, `current`, `insulation`, `material`, `method`, `section`, `soil_resistivity` | section (mm2) or current with breaker, method A1 to E, insulation pvc or xlpe, conductors 2 or 3, ambient, circuits: current a copper cable carries, smallest section. Result: `temperature_factor`, `group_factor`, `soil_factor`, `section_mm2`, `ampacity_table`, `ampacity`, `ok` |
| `breaker_selectivity` | `downstream`, `fault_current`, `upstream` | upstream and downstream {In, curve or Im, delay, I2t, Icu, Is}, fault_current: which breaker opens. Result: `overload_ratio`, `overload_selective`, `selectivity_limit`, `selectivity`, `breaking_ok`, `ok` |
| `transformer_sizing` | `P_0`, `P_cu`, `S`, `V1`, `V2`, `cos_phi`, `growth`, `hours`, `inrush`, `lagging`, `load`, `phases`, `uk` | S or load, V1, V2, uk, P_cu, P_0, cos_phi: losses, voltage drop, inrush, short circuit of a real transformer. Result: `rated_current`, `load_share`, `voltage_drop_percent`, `voltage_at_load`, `losses`, `efficiency`, `best_load_share`, `short_circuit_current`, `er_percent`, `ex_percent`, `ok`, `primary_current`, `inrush_peak`, `energy_lost_a_year` |
| `pv_dc_side` | `I_mp`, `Isc`, `V_mp`, `V_oc_cold`, `drop_limit`, `fuse_max`, `length`, `section`, `strings` | Isc, strings, fuse_max, V_oc_cold, length, I_mp, V_mp: string fuses, cable, switch of solar panels. Result: `reverse_current`, `fuses_needed`, `fuse`, `design_current`, `main_current`, `dc_voltage`, `section_mm2`, `drop`, `drop_share`, `loss` |
| `inverter_drive` | `I_chopper`, `V_chopper`, `altitude`, `ambient`, `cable_length`, `cos_phi`, `cycle_time`, `efficiency`, `friction_torque`, `inertia`, `motor_current`, `motor_efficiency`, `n1`, `n2`, `overload`, `power`, `stop_time`, `voltage` | power, voltage, altitude, ambient, inertia, n1, stop_time, cycle_time, I_chopper, cable_length: drive size, braking resistor. Result: `motor_current`, `derating`, `drive_current`, `braking_torque`, `braking_peak_power`, `braking_energy`, `resistor_max`, `resistor_min`, `ok`, `resistor_mean_power`, `cable_ok_without_filter` |
| `harmonic_currents` | `Q_capacitor`, `S_short_circuit`, `ampacity`, `current`, `e`, `load`, `phases`, `q`, `spectrum` | current, spectrum {order: percent} or load, S_short_circuit, Q_capacitor: distortion, neutral, cable and transformer derating. Result: `thd`, `rms_current`, `neutral_current`, `k_factor`, `transformer_derating`, `cable_factor`, `cable_current`, `resonance_order` |
| `genset_sizing` | `S`, `altitude`, `ambient`, `aspiration`, `dip_limit`, `loads`, `margin`, `motor_cos_phi`, `motor_efficiency`, `motor_method`, `motor_power`, `motor_ratio`, `nonlinear`, `xd` | loads (VA), motor_power, motor_method, altitude, ambient, dip_limit, S: generator for loads and a starting motor. Result: `running_load`, `starting_load`, `size_for_running`, `size_for_start`, `derating`, `S_needed`, `voltage_dip`, `ok` |
| `linear_regulator` | `I`, `I_q`, `R_junction`, `R_th`, `T_max`, `V_in`, `V_in_min`, `V_out`, `ambient`, `dropout`, `psrr_db`, `ripple` | V_in, V_out, I, R_th or R_junction, ambient, dropout: heat, chip temperature. Result: `loss`, `efficiency`, `headroom`, `R_th_allowed`, `junction_temperature`, `ok` |
| `temperature_probe` | `R`, `T`, `T_cold`, `V_ref`, `bits`, `emf_mV`, `excitation`, `gain`, `self_heating`, `sensor`, `tolerance_class`, `wire_resistance`, `wires` | sensor Pt100, Pt1000, K, J, T, N, E, R, S or B; R, emf_mV or T; T_cold, wires, wire_resistance, excitation, gain, V_ref: temperature and errors. Result: `T`, `R_sensor`, `wire_error`, `sensitivity`, `tolerance`, `self_heating_error`, `emf`, `cold_junction_emf`, `counts`, `resolution` |
| `current_shunt` | `I_check`, `I_max`, `R`, `V_adc`, `V_max`, `bidirectional`, `bits`, `dT`, `drift`, `gain_error`, `offset`, `power_rating`, `tolerance` | I_max, V_max or R, V_adc, bits, offset, tolerance, I_check: shunt, heat, gain, error. Result: `R`, `drop`, `power`, `power_rating_needed`, `gain`, `resolution`, `offset_error`, `error`, `error_share` |
| `rectifier_filter` | `C`, `I`, `R_source`, `T_ambient`, `T_rated`, `V_ac`, `V_diode`, `bridge`, `f`, `life_rated`, `mains_tolerance`, `ripple`, `ripple_rated` | V_ac, I, C or ripple, f, life_rated: bridge rectifier with capacitor, peaks, life. Result: `C_needed`, `V_max`, `V_min`, `ripple`, `V_no_load`, `peak_current`, `capacitor_rms`, `ripple_rule`, `V_capacitor_rating`, `capacitor_life` |
| `flyback_converter` | `I_out`, `V_diode`, `V_in_max`, `V_in_min`, `V_out`, `V_reflected`, `V_spike`, `duty_max`, `efficiency`, `f`, `leakage`, `ripple_ratio`, `turns_ratio` | V_in_min, V_in_max, V_out, I_out, f: turns, inductance, voltages of an isolated converter. Result: `turns_ratio`, `duty_at_min`, `duty_at_max`, `L_primary`, `I_primary_peak`, `I_primary_rms`, `I_secondary_peak`, `I_secondary_rms`, `V_transistor`, `V_diode_reverse`, `energy_each_cycle`, `output_capacitor_rms`, `clamp_power` |
| `magnetic_core` | `A_e`, `A_w`, `B_max`, `I_peak`, `I_rms`, `J`, `L`, `V_e`, `dI`, `f`, `fill`, `l_e`, `mu_r`, `steinmetz`, `turn_length`, `turns` | L, I_peak, I_rms, A_e, A_w, l_e, B_max, f, steinmetz: turns, gap, losses. Result: `area_product`, `energy`, `turns`, `B_peak`, `gap`, `ok`, `wire_area`, `skin_depth`, `strand_d_max`, `B_swing`, `core_loss`, `window_use` |
| `inductive_clamp` | `C`, `I`, `I2t_fuse`, `I_load`, `L`, `R`, `R_inrush`, `V`, `V_clamp`, `ambient`, `clamp`, `kind`, `rate` | kind coil (L, R, V, V_clamp, rate) or fuse (I_load, C, V, R_inrush): diode or clamp of a relay, fuse against inrush. Result: `current`, `energy`, `release_time_diode`, `energy_diode`, `release_time_clamp`, `energy_clamp`, `V_transistor`, `clamp_power`, `fuse_needed`, `fuse`, `inrush_peak`, `I2t_inrush`, `I2t_needed` |
| `battery_runtime` | `V_cutoff`, `ageing`, `capacity`, `chemistry`, `efficiency`, `energy`, `load`, `peukert`, `rated_hours`, `resistance`, `temperature`, `time_needed`, `usable`, `voltage` | capacity or energy, voltage, load, chemistry, temperature, ageing, resistance, time_needed: running time. Result: `energy_stored`, `energy_usable`, `current`, `voltage_under_load`, `temperature_factor`, `time`, `ok`, `energy_needed` |
| `field_bus` | `baud`, `bus`, `extended`, `length`, `messages`, `node_delay`, `nodes`, `polls`, `registers`, `sample_point`, `turnaround` | bus modbus_rtu, rs485 or can, baud, length, nodes, registers, messages: length, cycle time, load. Result: `bit_time`, `length_max`, `termination`, `poll_time`, `cycle_time`, `bus_use`, `ok`, `load` |
| `safety_distance` | `device`, `distance`, `guard_opening`, `height`, `margin`, `resolution`, `t_device`, `t_logic`, `t_machine` | device light_curtain, beams, mat, two_hand or guard, t_device, t_logic, t_machine, resolution, distance: ISO 13855. Result: `total_time`, `distance_min`, `speed`, `added`, `ok`, `time_allowed` |
| `pid_tuning` | `K`, `L`, `T`, `controller`, `lambda`, `method`, `step`, `times`, `values`, `y0` | K, T, L or times, values, step (test), method simc, imc, cohen_coon or ziegler_nichols, lambda, controller: PID and margins. Result: `lambda`, `Kp`, `Ti`, `Td`, `Ki`, `Kd`, `Tt`, `phase_margin`, `crossover`, `gain_margin`, `sensitivity_peak`, `K`, `T`, `L` |

### Building, house and land (decision D187)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `steel_member` | `C1`, `C2`, `C_m`, `E`, `L`, `L_LT`, `L_y`, `L_z`, `M_y`, `M_z`, `N`, `V`, `fy`, `gamma_M0`, `gamma_M1`, `profile`, `psi`, `z_g` | profile (IPE, HE), fy, L, L_LT, N, M_y, M_z, V, psi or C1, z_g: class, lateral buckling, bending with compression. Result: `section_class`, `N_Rd`, `M_y_Rd`, `M_z_Rd`, `V_Rd`, `chi_y`, `chi_z`, `N_b_Rd`, `M_cr`, `lambda_LT`, `chi_LT`, `M_b_Rd`, `section_utilisation`, `buckling_utilisation`, `utilisation`, `ok` |
| `wind_pressure` | `anchor_area`, `anchor_resistance`, `area`, `b`, `d`, `h`, `inside`, `pitch_deg`, `q_p`, `shape`, `site_factor`, `solidity`, `wind_from` | q_p, shape walls, flat_roof, monopitch, duopitch, signboard or scaffold, h, b, d, pitch_deg: wind on each zone, anchors of a scaffold. Result: `zones`, `zone_widths`, `e`, `suction_max`, `pressure_max`, `force_coefficient`, `pressure`, `pressure_along`, `anchor_force`, `ok` |
| `seismic_load` | `F0`, `T1`, `Tc_star`, `a_g`, `code`, `heights`, `importance`, `masses`, `q`, `soil`, `spectrum`, `structure`, `topography` | a_g (in g), soil A to E, q, masses, heights, structure; code ec8 or ntc (F0, Tc_star): base shear, floor forces. Result: `soil_factor`, `T_B`, `T_C`, `T_D`, `plateau`, `T1`, `design_acceleration`, `base_shear`, `floor_forces`, `storey_shears`, `overturning_moment`, `weight_share` |
| `concrete_service` | `A_s`, `A_s2`, `L`, `M`, `b`, `b_w`, `bar_d`, `cover`, `creep`, `d`, `d_2`, `f_ck`, `f_yk`, `good_bond`, `h`, `h_f`, `shape_k`, `short_term`, `stress`, `w_max` | b, h, d, A_s, M in use, f_ck, bar_d, cover, L, f_yk, creep: cracks, deflection, anchorage of the bars. Result: `cracking_moment`, `cracked`, `neutral_axis`, `I_uncracked`, `I_cracked`, `steel_stress`, `concrete_stress`, `crack_width`, `crack_spacing`, `bond_strength`, `anchorage_length`, `lap_length`, `deflection`, `span_over_deflection`, `ok` |
| `timber_connection` | `F`, `F_ax`, `a1`, `angle1_deg`, `angle2_deg`, `d`, `density`, `f_u`, `fastener`, `gamma_M`, `in_row`, `k_mod`, `plate`, `predrilled`, `rows`, `shear`, `t1`, `t2` | fastener bolt, dowel, screw or nail, d, t1, t2, plate, shear, angle1_deg, in_row, a1, k_mod, F: load of a joint in wood. Result: `mode`, `F_v_Rk`, `yield_moment`, `embedment`, `effective_in_row`, `joint_Rk`, `joint_Rd`, `utilisation`, `ok` |
| `timber_checks` | `E_05`, `L_ef`, `L_y`, `L_z`, `M`, `N`, `R`, `b`, `f_c0k`, `f_c90k`, `f_mk`, `f_vk`, `gamma_M`, `h`, `k_c90`, `k_cr`, `k_mod`, `notch_h`, `notch_slope`, `notch_x`, `support`, `wood` | b, h, k_mod with L_ef (side buckling), N, L_y, L_z (column), R, support (bearing), notch_h, notch_x. Result: `lambda_m`, `k_crit`, `bending_utilisation`, `support_resistance`, `support_utilisation`, `utilisation`, `ok`, `lambda_y`, `k_c_y`, `lambda_z`, `k_c_z`, `N_Rd`, `column_utilisation` |
| `punching_shear` | `V`, `beta`, `c1`, `c2`, `d`, `f_ck`, `gamma_c`, `position`, `rho`, `soil_pressure` | V, c1, c2, d, rho, f_ck, position inside, edge or corner, soil_pressure (footing): punching. Result: `control_perimeter`, `control_distance`, `stress`, `resistance`, `face_stress`, `face_resistance`, `utilisation`, `ok` |
| `masonry_wall` | `F_c`, `K`, `L`, `M_middle`, `M_top`, `N`, `V`, `area_load`, `f_b`, `f_k`, `f_m`, `f_vk0`, `gamma_M`, `h`, `rho_n`, `t` | f_b, f_m or f_k, t, h, L, N, V, rho_n: brick or block wall. Result: `f_k`, `f_d`, `slenderness`, `phi_end`, `phi_middle`, `N_Rd`, `utilisation`, `V_Rd`, `shear_utilisation`, `ok` |
| `pile_capacity` | `N`, `N_q`, `alpha`, `columns`, `d`, `layers`, `rows`, `safety`, `spacing`, `tip_limit`, `water_depth` | d, layers [{h, gamma, c_u or phi_deg}], water_depth, safety, rows, columns, spacing: pile. Result: `length`, `side_resistance`, `side_by_layer`, `tip_pressure`, `tip_resistance`, `ultimate`, `allowed`, `group_efficiency`, `group_allowed`, `utilisation`, `ok` |
| `roof_geometry` | `downpipes`, `gauge`, `gutter_d`, `kind`, `length`, `overhang`, `per_m2`, `pitch_deg`, `rain`, `waste`, `width` | kind gable, hip or shed, length, width, pitch_deg, overhang, per_m2, gauge, rain, downpipes. Result: `area`, `plan_area`, `rafter_length`, `rise`, `slope_percent`, `ridge_length`, `eaves_length`, `tiles`, `battens`, `batten_length`, `flow_each_downpipe`, `gutter_d_needed`, `downpipe_d_needed` |
| `floor_heating` | `R_cover`, `R_down`, `area`, `bathroom`, `cover`, `d`, `dT`, `heat`, `inside`, `k_pipe`, `k_screed`, `loop_max`, `pitch`, `supply_line`, `wall` | area, heat, pitch, d, cover, R_cover, dT: water temperature, loops, flow, pressure drop. Result: `heat_flux`, `floor_temperature`, `supply_temperature`, `mean_water_temperature`, `pipe_length`, `loops`, `loop_length`, `flow_each_loop`, `velocity`, `pressure_drop`, `heat_down`, `ok` |
| `greenhouse_heat` | `U`, `cover`, `cover_area`, `dT_max`, `degree_hours`, `efficiency`, `evaporation`, `floor`, `inside`, `outside`, `shade`, `solar`, `transmittance`, `volume`, `wind_leak` | floor, cover_area, volume, cover, inside, outside, solar, dT_max: heating and ventilation. Result: `loss_coefficient`, `heating_power`, `solar_heat`, `ventilation`, `air_changes`, `rise_when_closed` |
| `dhw_storage` | `T_cold`, `T_store`, `T_use`, `draws`, `litres_each`, `loop_length`, `loop_loss`, `loss`, `peak_share`, `peak_time`, `people`, `power`, `usable`, `volume` | people or draws, power, T_store, T_cold: hot water store. Result: `daily_volume_at_use`, `daily_energy`, `volume_needed`, `reheat_time`, `standing_loss_a_day` |
| `wood_stove` | `air_ratio`, `density`, `efficiency`, `gas_speed`, `gas_temperature`, `heat_need`, `hours`, `moisture`, `power`, `price`, `species`, `stack` | power, moisture, heat_need, efficiency: wood, air, flue. Result: `heating_value`, `wood_per_hour`, `combustion_air`, `flue_gas_flow`, `flue_diameter`, `wood_mass`, `solid_volume`, `stacked_volume`, `cost` |
| `duct_network` | `K_throw`, `density`, `fan_efficiency`, `outlet`, `roughness`, `sections`, `v_terminal`, `wall_distance` | sections [{id, after, D, L, K, Q, dp}], outlet: fan, dampers, throw. Result: `sections`, `critical_path`, `fan_pressure`, `fan_flow`, `fan_power`, `damper_drop` |
| `well_drawdown` | `Q`, `R`, `S`, `T`, `aquifer`, `available`, `k`, `loss_C`, `r`, `r_well`, `static_level`, `test_drawdowns`, `test_times`, `time` | Q, T or test_times with test_drawdowns, S, r_well, time or R, static_level, available: level of a pumped well. Result: `u`, `drawdown`, `specific_capacity`, `dynamic_level`, `max_flow`, `ok`, `T` |
| `irrigation_design` | `C`, `ET0`, `Kc`, `T_max`, `T_min`, `area`, `day`, `depletion`, `efficiency`, `emitter_flow`, `emitter_pressure`, `emitter_x`, `hours`, `latitude_deg`, `line_d`, `line_length`, `rain`, `roots`, `slope`, `spacing`, `water_capacity` | T_min, T_max, latitude_deg, day, Kc, rain, area; drip line: emitter_flow, spacing, line_length, line_d. Result: `sky_radiation`, `ET0`, `crop_need`, `irrigation`, `daily_volume`, `flow`, `ready_water`, `interval_days`, `emitters`, `line_flow`, `emitter_min`, `emitter_max`, `flow_variation`, `end_pressure`, `ok` |
| `stormwater_storage` | `area`, `depth`, `duration_max`, `idf_a`, `idf_n`, `kind`, `length`, `outflow`, `permeability`, `runoff`, `safety`, `void`, `width` | area, runoff, idf_a, idf_n, outflow or permeability, width, depth: tank, trench or soakaway. Result: `volume`, `critical_duration`, `emptying_time`, `length`, `soaking_flow` |
| `levelling` | `end`, `length`, `readings`, `start`, `tolerance` | readings [back, fore], start, end, length: heights and closing error. Result: `difference`, `levels`, `closing_error`, `allowed_error`, `ok`, `corrected_levels` |
| `curve_setting_out` | `K`, `L`, `R`, `angle_deg`, `bank`, `friction`, `g1`, `g2`, `kind`, `speed`, `stake`, `transition` | kind circle (R, angle_deg, stake, speed, transition) or vertical (g1, g2, L). Result: `tangent`, `arc_length`, `external`, `middle`, `chord`, `stakes`, `min_radius`, `ok`, `length`, `R`, `middle_offset`, `turning_point` |

### Experiments, distributions, choices (decision D188)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `doe_design` | `alpha`, `centre`, `factors`, `generators`, `goal`, `kind`, `results`, `runs`, `seed` | factors {name: [low, high]}, kind full, fractional (runs or generators), levels, box_behnken, central_composite; results of the runs: effects, best settings. Result: `runs`, `factors`, `plan`, `order`, `effects`, `margin`, `significant`, `best_run` |
| `distribution_fit` | `data`, `kind`, `limit`, `probability`, `return_period` | data, kind best, normal, lognormal, weibull, gamma, exponential or gumbel, return_period, limit: fit, normality, outlier. Result: `best`, `fits`, `p_value`, `normal_p_value`, `grubbs`, `grubbs_limit`, `outlier`, `return_value` |
| `pareto_front` | `goals`, `options`, `weights` | options {name: [values]}, goals [min, max], weights: options that no other beats. Result: `front`, `beaten_by`, `distance_from_ideal`, `compromise` |
| `buy_or_rent` | `energy_buy`, `energy_rent`, `inflation`, `price`, `rate`, `rent`, `residual`, `upkeep`, `years` | price, residual, upkeep, rent, years, rate, inflation: cheaper choice. Result: `cost_buy`, `cost_rent`, `yearly_cost_buy`, `yearly_cost_rent`, `better`, `saving`, `rent_break_even`, `years_break_even` |

### Vehicles, aircraft and boats (decision D189)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `vehicle_suspension` | `anti_dive`, `cg_height`, `damping_ratio`, `deceleration`, `frequency`, `k_spring`, `mass`, `motion_ratio`, `preload`, `sag`, `sprung_mass`, `travel`, `tyre_stiffness`, `unsprung_mass`, `wheelbase`, `wheels` | sprung_mass on a wheel, sag, frequency or k_spring, motion_ratio, travel, damping_ratio, tyre_stiffness, deceleration with mass, cg_height, wheelbase. Result: `k_spring`, `wheel_rate`, `sag`, `frequency`, `c_wheel`, `c_damper`, `sag_share`, `bump_left`, `load_at_stop`, `load_transfer`, `dive` |
| `gear_ratios` | `air_density`, `cd_area`, `clutch`, `crr`, `efficiency`, `final`, `first`, `gears`, `grade`, `last`, `mass`, `primary`, `ratios`, `torque_curve`, `wheel_radius` | torque_curve [[rpm, N m]], ratios (or gears, first, last), final, primary, wheel_radius, mass, cd_area, grade, clutch: speed in each gear, change points. Result: `gears`, `shifts`, `steps`, `top_speed`, `top_gear`, `max_grade` |
| `trailer_load` | `D_value`, `acceleration`, `axles`, `cg_height`, `cg_x`, `grade`, `hook_mass_max`, `mass`, `tow_mass`, `tyre_load_max` | mass, cg_x and axles (distances from the hook), tow_mass, grade, D_value, hook_mass_max: hook, axles, pull. Result: `hook_load`, `hook_mass`, `hook_share`, `axle_load`, `drawbar_pull`, `D_needed`, `ok` |
| `wing_spar_loads` | `CL_max`, `Cm`, `cap_area`, `cl_alpha`, `gust`, `mass`, `n_max`, `points`, `rho`, `root_chord`, `safety`, `shear_strength`, `span`, `spar_height`, `speed`, `strength`, `tip_chord`, `web_thickness`, `wing_mass` | mass, span, root_chord, tip_chord, n_max, gust, speed, CL_max, spar_height, cap_area, strength: shear, moment, spar. Result: `wing_area`, `wing_loading`, `aspect_ratio`, `gust_alleviation`, `gust_load_factor`, `stall_speed`, `manoeuvre_speed`, `load_factor`, `root_shear`, `root_moment`, `stations`, `cap_stress`, `cap_area_needed`, `ok` |
| `aircraft_stability` | `body_shift`, `cg`, `chord`, `fin_area`, `margin_max`, `margin_min`, `parts`, `span`, `tail_area`, `tail_arm`, `tail_efficiency`, `tail_span`, `wing_ac`, `wing_area` | wing_area, chord, span, tail_area, tail_span, tail_arm, parts [[name, mass, x]] or cg: neutral point, static margin. Result: `neutral_point`, `neutral_point_share`, `tail_volume`, `lift_slope_wing`, `downwash_slope`, `cg_rear_limit`, `cg_front_limit`, `mass`, `cg`, `static_margin`, `ok` |
| `propeller_match` | `D`, `K_Q`, `consumption`, `exponent`, `fuel_density`, `pitch`, `power_curve`, `propeller_power`, `propeller_rpm`, `rated_rpm`, `reduction`, `rho`, `slip` | power_curve [[rpm, W]], propeller_power at propeller_rpm (or D, K_Q), reduction, rated_rpm, pitch, slip: engine speed, pitch, fuel. Result: `rpm_full_throttle`, `power`, `shaft_rpm`, `rated_rpm`, `load_ratio`, `ok`, `pitch_advised`, `speed`, `fuel_mass_flow`, `fuel_volume_flow`, `cruise_rpm`, `cruise_power` |

### Turbines, exchangers, vessels and small parts (decision D193)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `turbine_stage` | `T0`, `aspect_ratio`, `blade_density`, `efficiency`, `flow_coefficient`, `gamma`, `mass_flow`, `mean_diameter`, `molar_mass`, `n`, `nozzle_efficiency`, `p0`, `power`, `reaction`, `strength`, `taper`, `zweifel` | power, mass_flow, n, mean_diameter, T0 and p0 of the gas, flow_coefficient, reaction, strength: angles, blades, pull at the root. Result: `blade_speed`, `loading`, `flow_coefficient`, `reaction`, `reaction_hub`, `axial_speed`, `c2`, `nozzle_exit_angle`, `rotor_inlet_angle`, `rotor_exit_angle`, `exit_swirl_angle`, `mach_nozzle`, `mach_rotor`, `T0_out`, `p0_out`, `pressure_ratio`, `p2`, `p3`, `height_nozzle`, `height_rotor`, `tip_diameter`, `hub_tip_ratio`, `axial_chord`, `blades`, `force_per_blade`, `root_stress`, `torque`, `safety_root` |
| `radial_impeller` | `T_in`, `blade_angle`, `blades`, `blockage`, `efficiency`, `flow`, `flow_coefficient`, `gamma`, `head`, `hub_diameter`, `hydraulic_efficiency`, `machine`, `mass_flow`, `molar_mass`, `n`, `p_in`, `pressure_ratio`, `rho`, `volumetric_efficiency` | machine pump (flow, head) or compressor (mass_flow, pressure_ratio), n, blade_angle, blades: diameters, width, angles, power. Result: `specific_speed`, `slip_factor`, `tip_speed`, `outlet_diameter`, `outlet_width`, `eye_diameter`, `eye_speed`, `inlet_blade_angle`, `relative_speed_ratio`, `blades`, `shaft_power`, `torque`, `blades_advised`, `npsh_required`, `T0_out`, `mach_outlet`, `mach_inlet_tip` |
| `disc_stress` | `D`, `D_i`, `E`, `blade_mass`, `blade_radius`, `blades`, `delta_T`, `design_stress`, `expansion`, `n`, `poisson`, `rho`, `thickness`, `ultimate`, `yield` | n, D, thickness, bore D_i, rho, blade_mass, blades, delta_T of the rim, yield, ultimate: stress, growth, burst speed. Result: `stress`, `stress_spin`, `stress_blades`, `stress_heat`, `rim_pull`, `rim_hoop`, `mean_hoop`, `rim_speed`, `rim_growth`, `mass`, `safety_yield`, `burst_speed_ratio`, `burst_rpm`, `profile` |
| `rocket_nozzle` | `L_star`, `ambient_pressure`, `chamber_pressure`, `chamber_temperature`, `combustion_efficiency`, `contraction_ratio`, `exit_pressure`, `expansion_ratio`, `gamma`, `half_angle`, `mixture_ratio`, `molar_mass`, `nozzle_efficiency`, `thrust`, `wall_temperature` | thrust, chamber_pressure, chamber_temperature, gamma, molar_mass, ambient_pressure, expansion_ratio, L_star: throat, exit, chamber, heat. Result: `throat_diameter`, `exit_diameter`, `expansion_ratio`, `exit_pressure`, `exit_mach`, `exhaust_speed_ideal`, `c_star`, `thrust_coefficient`, `mass_flow`, `isp`, `isp_vacuum`, `cone_length`, `oxidizer_flow`, `fuel_flow`, `chamber_volume`, `chamber_diameter`, `chamber_length`, `film_coefficient_throat`, `heat_flux_throat` |
| `vessel_head` | `D`, `S`, `corrosion`, `crown_radius`, `depth`, `flat_factor`, `joint`, `knuckle_radius`, `p`, `thickness`, `thinning`, `type` | type torispherical, ellipsoidal, hemispherical or flat, p, D inside, S allowable, joint, corrosion: thickness, depth, volume. Result: `thickness_needed`, `thickness_sheet`, `thickness_shell`, `factor`, `depth`, `volume`, `end_force`, `pressure_max`, `ok` |
| `vessel_opening` | `D`, `S`, `corrosion`, `joint`, `neck_S`, `neck_thickness`, `opening`, `p`, `pad_thickness`, `pad_width`, `thickness`, `thickness_needed`, `weld_leg` | p, S, D, thickness, opening, neck_thickness, pad_width, pad_thickness: reinforcement around a hole. Result: `area_required`, `area_shell`, `area_neck`, `area_weld`, `area_pad`, `area_available`, `ok`, `thickness_needed`, `limit_from_axis`, `limit_height` |
| `shell_tube_exchanger` | `baffle_spacing`, `d_o`, `k_wall`, `layout`, `length`, `passes`, `pitch`, `shell`, `shell_diameter`, `tube`, `tubes`, `wall` | tube and shell {flow, T_in, T_out, rho, mu, k, cp, fouling}, d_o, wall, length, passes, tubes: size, U, pressure drop. Result: `tubes`, `shell_diameter`, `baffle_spacing`, `baffles`, `speed_tube`, `speed_shell`, `Re_tube`, `Re_shell`, `h_tube`, `h_shell`, `U`, `area`, `area_needed`, `dp_tube`, `dp_shell`, `regime_tube`, `heat`, `lmtd`, `F`, `excess_area`, `ok`, `T_out_tube`, `T_out_shell` |
| `electromagnet` | `B_max`, `ambient`, `coil_temperature`, `cooling_area`, `core_area`, `core_length`, `current`, `duty`, `fill`, `film_coefficient`, `force`, `gap`, `leakage`, `mu_r`, `pole_area`, `turn_length`, `turns`, `voltage`, `window_area` | force or turns and current, pole_area of one pole, gap, core_length, voltage, turn_length, window_area: wire, turns, heat. Result: `force`, `B_poles`, `B_core`, `ampere_turns`, `ampere_turns_gap`, `force_closed`, `wire_diameter`, `turns`, `resistance`, `current`, `power`, `current_density`, `T_coil` |
| `mains_filter` | `C_x`, `C_y`, `L_cm`, `L_dm`, `attenuation_cm`, `attenuation_dm`, `discharge_time`, `frequency`, `leakage_max`, `limit`, `mains_frequency`, `margin`, `noise_cm`, `noise_dm`, `voltage` | frequency, noise_cm, noise_dm, limit, margin, L_cm, L_dm: Cx, Cy, leakage, discharge resistor. Result: `attenuation_dm`, `corner_dm`, `attenuation_cm`, `corner_cm`, `C_x`, `C_y`, `leakage_current`, `C_y_max`, `leakage_ok`, `discharge_resistor`, `discharge_power` |
| `insulation_distance` | `altitude`, `available_clearance`, `available_creepage`, `impulse`, `insulation`, `mains_voltage`, `material_group`, `overvoltage_category`, `peak_voltage`, `pollution`, `voltage` | voltage, mains_voltage, overvoltage_category, pollution, material_group, insulation basic or reinforced: creepage, clearance, tracks. Result: `creepage`, `clearance`, `impulse_used`, `board_internal`, `board_external`, `board_coated`, `creepage_ok`, `clearance_ok` |
| `speaker_box` | `Q_l`, `Q_tc`, `Q_ts`, `S_d`, `V_as`, `f_s`, `port_diameter`, `ports`, `tuning`, `type`, `volume`, `x_max` | type sealed or vented, f_s, Q_ts, V_as, volume, tuning, port_diameter: box, port, -3 dB. Result: `volume`, `Q_tc`, `resonance`, `f3`, `peak`, `tuning`, `compliance_ratio`, `port_length`, `port_volume` |
| `carburettor_jets` | `T_air`, `afr`, `air_flow`, `air_speed`, `displacement`, `jet_coefficient`, `lift`, `n`, `p_air`, `pressure_drop`, `pulse`, `rho_fuel`, `signal_gain`, `strokes`, `ve`, `venturi`, `venturi_coefficient` | displacement, n, strokes, venturi, afr, signal_gain, T_air, p_air: main jet, air speed. Result: `air_flow`, `fuel_flow`, `venturi`, `air_speed`, `pressure_drop`, `jet_diameter`, `jet_number`, `jet_number_rule`, `fuel_volume_flow` |
| `cycloidal_drive` | `E`, `contact_allowable`, `discs`, `eccentricity`, `efficiency`, `n`, `output_circle`, `output_pin_diameter`, `output_pins`, `pin_circle`, `pin_diameter`, `pins`, `points`, `poisson`, `torque`, `width` | pins, pin_circle, pin_diameter, eccentricity, width, torque, output_pins, output_circle, points: ratio, forces, lobe. Result: `ratio`, `lobes`, `shortening`, `pin_force`, `contact_pressure`, `eccentric_force`, `smallest_lobe_radius`, `torque_in`, `n_out`, `power_out`, `output_pin_force`, `output_hole`, `profile` |
| `strain_wave_gear` | `average_limit`, `cycle`, `efficiency`, `life_wanted`, `momentary_limit`, `momentary_torque`, `pause`, `peak_limit`, `rated_life`, `rated_speed`, `rated_torque`, `ratio`, `stiffness`, `teeth_circular`, `teeth_flex` | ratio or teeth, cycle [[torque, output rpm, s]], pause, rated_torque, limits: mean torque, life. Result: `ratio`, `torque_average`, `torque_peak`, `speed_out_average`, `speed_in_average`, `speed_in_max`, `life_L50`, `life_L10`, `torque_in_peak` |

### Crane stability and audio output stage (decision D195)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `crane_tipping` | `back`, `counterweight_x`, `front`, `load`, `pad_area`, `parts`, `radius`, `rated_share`, `slope_deg`, `tip_height`, `wind_force`, `wind_height` | parts [[mass, x], ...], load, radius, front and back supports, counterweight_x, tip_height, slope_deg, wind_force: tipping load, rated load, reactions. Result: `tipping_load`, `rated_load`, `safety`, `ok`, `front_reaction`, `back_reaction`, `front_reaction_empty`, `corner_force`, `crane_mass`, `radius_max`, `counterweight_more`, `ground_pressure` |
| `audio_amplifier` | `R_cs`, `R_jc`, `T_j`, `ambient`, `channels`, `dropout`, `idle_current`, `input_level`, `load`, `mains_rise`, `packages`, `power`, `rail`, `regulation`, `supply` | power or rail, load, supply split, single or bridge, channels, dropout, input_level, R_jc, T_j: supply voltage, heat, heat sink, gain. Result: `power`, `peak_voltage`, `peak_current`, `rail`, `rail_idle`, `rail_max`, `efficiency`, `supply_power`, `supply_power_music`, `rail_current`, `heat_max`, `heat_music`, `heatsink_needed`, `ok`, `gain` |

### Standard parts, printed gearboxes, solid finite elements and filaments (decision D196)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `motor_frame` | `frame`, `mount`, `poles`, `shaft`, `torque` | frame NEMA23 or IEC80 to IEC315M, mount B5, B14, B3, poles, torque: shaft, key, face, feet. Result: `frame`, `width`, `bolt_square`, `bolt_circle`, `pilot`, `pilot_depth`, `hole`, `bolts`, `shaft`, `bolt_force`, `mount`, `shaft_length`, `key_b`, `key_h`, `shaft_over_key`, `keyway_depth`, `hub_keyway_depth`, `shaft_height`, `flange`, `thread`, `foot_A`, `foot_B`, `foot_C` |
| `screw_space` | `fit`, `gap`, `head`, `material`, `size`, `tool` | size M2 to M36, head hex, socket, countersunk, button or low_head, tool, material: head, nut, washer, holes, counterbore, room for the spanner. Result: `pitch`, `hole`, `tap_hole`, `washer_diameter`, `washer_thickness`, `nut_width`, `nut_height`, `head_width`, `head_corners`, `head_height`, `tool_diameter`, `square_drive`, `wall_distance`, `screw_distance`, `height_above`, `head_diameter`, `key_size`, `counterbore`, `counterbore_depth`, `thread_length` |
| `bearing_size` | `C_needed`, `D_max`, `d`, `designation`, `type` | designation (6204, NU210, 22210, HK2020), or d with D_max, C_needed and type (ball, linear, cylindrical_roller, spherical_roller, self_aligning_ball, needle, drawn_cup, crossed_roller, toroidal_roller, thin_ball, miniature_ball). Result: `designation`, `d`, `D`, `width`, `C`, `C0`, `others`, `type`, `rpm_grease`, `rpm_oil` |
| `lip_seal` | `D`, `T_oil`, `count`, `d`, `lip_force`, `material`, `mu`, `n` | d of the shaft, n, material NBR or FKM, count: size ISO 6194, speed, friction. Result: `D`, `width`, `sizes`, `speed`, `speed_limit`, `friction_torque`, `power_loss`, `ok`, `bore_depth`, `shaft_chamfer` |
| `internal_gear` | `alpha_deg`, `backlash`, `m`, `ring_tip`, `x1`, `x2`, `z1`, `z2` | m, z1, z2, x1, x2, ring_tip: ring and pinion, interferences. Result: `a`, `working_angle_deg`, `contact_ratio`, `ratio`, `d1`, `da1`, `df1`, `db1`, `d2`, `da2`, `df2`, `db2`, `loss_factor`, `involute_ok`, `trochoid_ok`, `radial_assembly`, `ok` |
| `planetary_design` | `T_in`, `count`, `load_share`, `m`, `mu`, `n`, `planets`, `ratio`, `ring_max`, `tolerance`, `z_min`, `z_planet`, `z_sun` | ratio or z_sun with z_planet, m, planets, ring_max, T_in, n: teeth that assemble, forces, torque, efficiency. Result: `z_sun`, `z_planet`, `z_ring`, `ratio`, `planets`, `centre_distance`, `sun_tip`, `planet_tip`, `ring_tip`, `ring_addendum`, `ring_root`, `planet_gap`, `assembles`, `efficiency`, `ok`, `others`, `T_out`, `T_ring`, `tooth_force`, `planet_pin_force`, `carrier_speed`, `planet_speed`, `meshes_per_turn` |
| `plastic_gear` | `E1`, `E2`, `K_A`, `P`, `T1`, `a`, `a_max`, `ambient`, `b`, `b_max`, `beta_deg`, `cycles`, `duty`, `hours`, `housing`, `housing_area`, `layer_share`, `lubrication`, `m`, `material1`, `material2`, `mu`, `n1`, `print_axis`, `ratio`, `reversing`, `safety`, `sigma_F_lim`, `softening1`, `softening2`, `strength1`, `strength2`, `teeth`, `wear_rate`, `x1`, `x2`, `z1`, `z2` | P or T1, n1, ratio, teeth spur, helical, herringbone or bevel, material1, lubrication, hours, print_axis. Result: `m`, `b`, `z1`, `z2`, `ratio`, `a`, `da1`, `da2`, `T1`, `tangential_force`, `speed`, `root_stress_1`, `root_stress_2`, `root_temperature_1`, `root_temperature_2`, `flank_temperature_1`, `flank_temperature_2`, `heat`, `tooth_deflection`, `cycles`, `safety`, `ok`, `allowable_1`, `allowable_2`, `others` |
| `gearbox_heat` | `P_in`, `T_max`, `ambient`, `area`, `assembly_temperature`, `duty`, `efficiency`, `extra_loss`, `fill`, `h`, `inner_volume`, `k_wall`, `lubricant`, `parts_volume`, `wall` | P_in, efficiency, area, wall, k_wall, T_max, inner_volume, lubricant: temperature, oil or grease, pressure. Result: `heat`, `thermal_resistance`, `T_inside`, `T_surface`, `heat_allowed`, `ok`, `power_allowed`, `lubricant_volume`, `lubricant_mass`, `pressure_rise` |
| `gearbox_interface` | `T_rated`, `efficiency`, `motor`, `motor_shaft`, `motor_torque`, `output_ends`, `output_frame`, `output_mount`, `output_shaft`, `position`, `ratios`, `service_factor`, `size`, `tau_allow`, `type`, `wheel_side` | size, ratios, motor, motor_torque, output_shaft, output_frame, T_rated, service_factor: code, faces, key, checks. Result: `ratio`, `stages`, `input_shaft`, `input_pilot`, `input_bolt_circle`, `input_bolts`, `input_flange`, `output_shaft`, `output_length`, `output_key_b`, `output_key_h`, `output_over_key`, `output_pilot`, `output_bolt_circle`, `output_flange`, `code`, `T_out`, `T_needed`, `shaft_stress`, `T_motor_max`, `ok` |
| `solid_fem` | `E`, `E_z`, `deflection_max`, `density`, `detail`, `fill`, `fixed`, `gravity`, `loads`, `nu`, `safety`, `shapes`, `strength`, `strength_z` | shapes (box, cylinder, cut), fixed, loads, E, E_z, strength, strength_z, detail: stress, layers, movement, safety. Result: `max_stress`, `max_stress_at`, `max_stress_supports`, `max_layer_tension`, `max_displacement`, `displacement_at`, `displacement`, `volume`, `cubes`, `cube_side`, `stiffness`, `safety`, `safety_layers`, `ok` |
| `print_material` | `E_min`, `conductive`, `count`, `density_max`, `elongation_min`, `family`, `fibre`, `id`, `maker`, `no_enclosure`, `sort`, `strength_min`, `strength_z_min`, `temperature` | id of a filament, or family, maker, fibre, temperature, strength_min, conductive, no_enclosure, sort: data sheets of 116 filaments. Result: `id`, `maker`, `product`, `family`, `strength_kind`, `impact_method`, `specimen`, `specimen_note`, `water_uptake_condition`, `note`, `source`, `density`, `strength`, `strength_z`, `E`, `E_z`, `flexural_strength`, `flexural_strength_z`, `flexural_modulus`, `flexural_modulus_z`, `elongation`, `elongation_z`, `impact`, `impact_z`, `hdt_0_45`, `hdt_1_8`, `vicat`, `glass_transition`, `melting`, `water_uptake`, `print_speed_max`, `nozzle`, `bed`, `chamber`, `fan_percent`, `good`, `bad`, `printing`, `softening`, `use_in`, `found`, `materials`, `families` |

### Gear units of every family, fasteners, split cases (decision D197)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `gear_train` | `E1`, `E2`, `K_A`, `P`, `T1`, `ambient`, `b_max`, `beta_deg`, `cycles`, `duty`, `hours`, `layer_share`, `layout`, `lubrication`, `material1`, `material2`, `mu`, `n1`, `play`, `print_axis`, `ratio`, `reversing`, `safety`, `softening1`, `softening2`, `stages`, `strength1`, `strength2`, `teeth`, `tolerance` | T1 or P, n1, ratio, layout parallel, inline or right_angle, material1, hours: every stage, torque, play. Result: `ratio`, `stages`, `T_out`, `n_out`, `efficiency`, `backlash_deg`, `length`, `safety` |
| `plastic_worm` | `E2`, `K_A`, `T2`, `ambient`, `b2`, `d1`, `duty`, `h`, `hours`, `layer_share`, `lubrication`, `m`, `mu`, `n1`, `print_axis`, `safety`, `sigma_F_lim`, `softening2`, `strength2`, `wheel`, `z1`, `z2` | m, z1, z2, T2, n1, wheel, lubrication, hours: efficiency, self-locking, stress, heat. Result: `ratio`, `a`, `d1`, `d2`, `b2`, `lead_angle_deg`, `efficiency`, `self_locking`, `efficiency_back`, `T1`, `P1`, `heat`, `sliding_speed`, `wheel_tangential_force`, `worm_tangential_force`, `radial_force`, `worm_axial_force`, `root_stress`, `allowable`, `temperature`, `cycles`, `safety`, `ok` |
| `compound_planetary` | `T_in`, `m`, `mu`, `n`, `planets`, `z_planet`, `z_planet_out`, `z_ring_fixed`, `z_ring_out`, `z_sun` | z_sun, z_planet, z_ring_fixed, z_ring_out, z_planet_out, planets, T_in: ratio, assembly, efficiency both ways. Result: `ratio`, `carrier_ratio`, `assembles`, `efficiency`, `efficiency_back`, `self_locking`, `ok`, `T_out`, `T_fixed`, `tooth_force_out` |
| `shaft_mounted` | `D`, `T`, `arm`, `centre`, `d`, `length`, `mount`, `mu`, `p_allow`, `p_max`, `safety`, `tau_allow`, `weight` | T, arm, d, D, length, mount key or shrink_disc: torque arm, key or clamp, hollow shaft. Result: `arm_force`, `shaft_radial_load`, `key_b`, `key_h`, `key_pressure`, `hollow_shaft_stress`, `ok`, `clamp_pressure`, `clamp_force` |
| `overhung_load` | `C`, `D`, `T`, `element`, `factor`, `load_allowed`, `n`, `shaft`, `span`, `weight`, `x`, `x_allowed` | T, D, element gear, chain, v_belt, x, span, C, n: radial load, bearings, life. Result: `radial_load`, `near_bearing`, `far_bearing`, `bending_moment`, `bearing_hours`, `shaft_stress` |
| `gearbox_selection` | `J_load`, `J_motor`, `T_load`, `T_rated`, `efficiency`, `hours_per_day`, `load`, `n_out`, `ratio`, `starts_per_hour` | T_load, ratio, J_load, J_motor, hours_per_day, starts_per_hour: service factor. Result: `J_at_motor`, `inertia_ratio`, `load_class`, `service_factor`, `T_needed`, `T_motor`, `P_motor`, `service_factor_real`, `ok` |
| `friction_drive` | `T_out`, `line_load_max`, `mu`, `n1`, `r_max`, `r_min`, `r_out`, `safety`, `width` | T_out, r_out, r_min, r_max, mu, width: pressing force, range of ratios, sliding. Result: `traction_force`, `normal_force`, `ratio_slow`, `ratio_fast`, `range`, `line_load`, `disc_torque_max`, `slip_edge`, `efficiency_slow`, `n_slow`, `n_fast` |
| `ratchet_pawl` | `D`, `E`, `K_A`, `T`, `b`, `height`, `material`, `mu`, `pawls`, `print_axis`, `root`, `safety`, `strength`, `strength_z`, `teeth` | T, D, teeth, b, material: stress of the teeth. Result: `tooth_force`, `pitch`, `tooth_height`, `tooth_root`, `root_stress`, `allowable`, `contact_pressure`, `step_deg`, `undercut_deg`, `ok` |
| `rack_pinion` | `F`, `acceleration`, `b`, `duty`, `efficiency`, `friction`, `hours`, `layer_share`, `lubrication`, `m`, `mass`, `material1`, `material2`, `play`, `print_axis`, `v`, `vertical`, `z` | F or mass, m, z, v, b, material1: torque, strength. Result: `force`, `torque`, `speed`, `power`, `travel_per_turn`, `radial_force`, `play`, `root_stress`, `tooth_temperature`, `safety`, `ok` |
| `thread_size` | `force`, `grade`, `pitch`, `safety`, `size` | size (M10 or M10x1), grade, force: coarse and fine pitches, drill, stress area, strength. Result: `size`, `series`, `pitch`, `pitch_diameter`, `root_diameter`, `nut_minor_diameter`, `tap_hole`, `stress_area`, `lead_angle_deg`, `pitches`, `yield_force`, `tensile_force`, `ok` |
| `set_screw_hold` | `T_needed`, `count`, `grip`, `mu_point`, `safety`, `seat`, `shaft`, `size`, `torque` | size, shaft, count, torque, seat, T_needed: torque held by set screws. Result: `tightening_torque`, `clamp_force`, `holding_torque`, `holding_force`, `key`, `point_pressure`, `ok` |
| `case_gasket` | `E`, `flange_E`, `flange_thickness`, `flange_width`, `flatness`, `groove`, `hardness`, `height`, `length`, `lip`, `pressure`, `printed`, `screw_force`, `screws`, `section`, `set_share`, `squeeze`, `width` | section round or rectangular, width, height, hardness, squeeze, length, screws, flange_width, lip: groove, least flange, force, screw spacing. Result: `flange_width_min`, `groove_lip`, `modulus`, `force_per_length`, `total_force`, `contact_pressure`, `contact_pressure_later`, `contact_width`, `compressed_height`, `squeeze_least`, `stop_height`, `groove_width`, `groove_depth`, `groove_fill`, `screw_distance`, `force_per_screw`, `gap_between_screws`, `ok` |
| `motor_mount_heat` | `P`, `R_case_air`, `R_motor_air`, `T_motor_max`, `ambient`, `area`, `layers`, `softening` | P, R_motor_air, area, layers [[mm, W/(m K), name]], R_case_air: temperatures. Result: `T_motor`, `T_motor_alone`, `heat_through_mount`, `share_through_mount`, `T_case`, `layers`, `R_mount`, `ok` |
| `part_size` | `kind`, `search`, `size`, `standard` | standard and size, or search (torx, flange, self-locking, set): 200 standards of screws, nuts, washers, pins, plugs, springs, hydraulic and electric parts. Result: `standard`, `title`, `kind`, `size`, `pitch`, `head_d`, `head_h`, `torx`, `corners`, `flats`, `height`, `standards`, `count` |

### Profiles: bent sheet, bars, hollow sizes, slotted aluminium (decision D198)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `slotted_profile` | `F`, `I_needed`, `W_needed`, `axis`, `deflection_max`, `length`, `maker`, `profile`, `pull`, `q`, `safety`, `slot`, `support` | profile (45x45L) or maker, slot, with length, F, q, support, axis, deflection_max, pull: the lightest that holds; I, W, mass, deflection, slot force. Result: `maker`, `profile`, `slot`, `A`, `I`, `W`, `I_other`, `mass_per_length`, `It`, `part_number`, `slot_force_nut`, `slot_force_block`, `deflection`, `stress`, `mass`, `safety`, `ok` |

### Series of gearboxes, design rules, belts (decision D199)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `gearbox_series` | `K_A`, `a`, `ambient`, `b`, `duty`, `hours`, `layer_share`, `lubrication`, `material1`, `material2`, `motor_torque`, `n1`, `print_axis`, `ratios`, `reversing`, `safety`, `teeth`, `tolerance` | a and b (centre distance and width of 1 or 2 stages), ratios, n1, motor_torque, material1, teeth: torque of every ratio in one housing. Result: `series`, `made`, `largest_wheel`, `ok` |
| `design_rules` | `search`, `topics` | topics (gears, screws, bearings, housing, printing...) or search: practical rules of a design. Result: `rules`, `count` |
| `seat_pressure` | `E`, `F`, `count`, `head`, `hole`, `k`, `load_type`, `material`, `p_allow`, `safety`, `size`, `strength`, `strength_z`, `torque`, `washer` | size, head, washer normal, large or none, count, F or torque, material or p_allow: pressure under the head. Result: `force`, `pressure`, `pressure_without_washer`, `pressure_large_washer`, `allowable`, `seat_diameter`, `force_max`, `ok` |

### Printed gearboxes as a product line (decision D200)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `right_angle_series` | `K_A`, `ambient`, `bearing2`, `duty`, `hours`, `housing`, `layer_share`, `lubrication`, `material1`, `material2`, `motor_torque`, `n1`, `overhang2`, `print_axis`, `ratios`, `safety`, `shaft1`, `shaft2`, `shaft2_bore`, `shaft2_material`, `sigma_allow`, `space`, `span2`, `tolerance` | space, ratios, n1, motor_torque, material1, shaft1, shaft2, bearing2, span2, overhang2: bevel teeth, torque, radial load of each ratio. Result: `series`, `made`, `ok` |
| `print_shaft` | `E`, `F`, `M`, `T`, `arm`, `bore`, `d`, `flat`, `hours`, `joint_length`, `length`, `material`, `n`, `print_axis`, `safety`, `section`, `strength`, `strength_z` | d, section round, D, hex, square, T, M or F with arm, n, joint_length, print_axis, material: safety. Result: `bending_stress`, `shear_stress`, `used`, `safety`, `T_max`, `ok`, `joint_pressure`, `joint_allowed` |
| `cross_pin` | `K_A`, `T`, `edge`, `hub`, `hub_d`, `pin_d`, `pin_fy`, `safety`, `shaft_bore`, `shaft_d`, `shaft_fy`, `shaft_material`, `stress_factor` | T, shaft_d, shaft_bore, pin_d, hub_d, hub (filament): pin through shaft and gear, weakest part. Result: `pin_shear`, `shaft_shear`, `shaft_pressure`, `hub_pressure`, `hub_edge_shear`, `pin_d`, `pin_length`, `safeties`, `weakest`, `safety`, `T_max`, `ok` |
| `print_seal` | `E`, `d`, `density`, `gap`, `hardness`, `interference`, `kind`, `length`, `lip_length`, `lip_thickness`, `mu`, `n`, `oil_head`, `runout`, `viscosity` | kind lip or labyrinth, d, n, interference, lip_thickness; gap, length, oil_head: friction, leak. Result: `kind`, `speed`, `line_force`, `friction_torque`, `friction_power`, `stretch`, `bite_left`, `ok`, `gap`, `gap_left` |
| `oil_fill` | `box`, `dip`, `openings`, `positions`, `wheels` | box, wheels [{at, axis, d, b}], openings {name: {at, d}}, positions B3 to V6: level, volume. Result: `positions`, `free_volume`, `grease_volume`, `ok` |

### Belts chosen from the ratings of the makers (decision D201)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `timing_belt_select` | `P`, `T1`, `back_idler`, `belt_teeth`, `center`, `n1`, `profile`, `ratio`, `service`, `width`, `z1`, `z2` | profile (GT3 2M, HTD 5M, T5, AT10...), P or T1, n1, z1, z2 or ratio, center, width, service: width, belt teeth, centre distance, safety. Result: `profile`, `pitch`, `width`, `z1`, `z2`, `ratio`, `belt_teeth`, `length`, `center`, `teeth_in_mesh`, `pitch_d1`, `pitch_d2`, `speed`, `pull`, `T_rated`, `safety`, `ok`, `outside_d1`, `outside_d2` |
| `v_belt_select` | `P`, `T1`, `belts`, `center`, `d1`, `d2`, `length`, `n1`, `profile`, `ratio`, `service` | profile (Z A B C SPZ SPA SPB SPC XPZ...), P, n1, d1, d2 or ratio, center, service: number of belts, length, grooves, force on the shafts. Result: `profile`, `belts`, `power_each`, `ratio`, `length`, `center`, `arc_deg`, `speed`, `static_tension`, `shaft_force`, `safety`, `ok`, `groove_small`, `groove_large` |

### Names of products and parts (decision D202)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `design_name` | `code`, `family`, `parts`, `product`, `size`, `version` | product (R80) and parts [{group, name, material, ratio, variant, quantity}], version: codes and file names; or code: its meaning. Result: `product`, `parts`, `count`, `family`, `size_mm`, `stages`, `ratio`, `motor`, `output_shaft`, `output_ends`, `wheel_side`, `position` |

### Ribs, housings and injection moulds (decisions D203, D204)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `ribbed_wall` | `E`, `F`, `a`, `b`, `creep`, `deflection_max`, `density`, `edges`, `fill`, `load_type`, `material`, `patch`, `q`, `rib_max`, `rib_share`, `ribs_max`, `safety`, `shell`, `strength`, `strength_z`, `wall_max`, `wall_min` | a, b, F with patch or q, edges, material, deflection_max, load_type, rib_share (0.5 if moulded), fill, shell: lightest wall, with or without ribs. Result: `wall`, `ribs_along_a`, `ribs_along_b`, `rib_height`, `rib_thickness`, `mass`, `deflection`, `stress`, `safety`, `tried`, `ok`, `plain_wall`, `plain_mass`, `saved` |
| `housing_ribs` | `E`, `E_z`, `base`, `creep`, `deflection_max`, `density`, `fill`, `inside`, `load_type`, `material`, `print_axis`, `rib_height`, `ribs_max`, `safety`, `seats`, `shell`, `strength`, `strength_z`, `supports`, `wall_max`, `wall_min` | inside [x, y, z], base, seats [{wall (x-, y+ ...), at, d, force}], material, deflection_max; print_axis, fill, shell: lightest gearbox housing, wall and ribs by the bearing loads, printed without supports. Result: `wall`, `ribs`, `mass`, `tried`, `seat_moves`, `deflection`, `stress`, `safety`, `ok`, `plain_wall`, `plain_mass`, `saved`, `shaft_tilt_deg`, `layer_tension`, `layer_safety` |
| `molded_part` | `draft_deg`, `fillet`, `height`, `plastic`, `rib`, `screw_d`, `size`, `texture_depth`, `wall` | plastic, wall, rib, height, size, screw_d, texture_depth, draft_deg: wall range, ribs, bosses, sink, draft, shrinkage. Result: `plastic`, `wall_range`, `shrinkage_range`, `cavity_pressure_range`, `melt_range`, `mold_range`, `rib_thickness`, `rib_height_max`, `rib_spacing_min`, `rib_fillet`, `joint_circle`, `joint_cooling_ratio`, `boss_wall_max`, `boss_d`, `draft_min_deg`, `draft_growth`, `cavity_range`, `size_spread`, `ok` |
| `mold_vents` | `T_mold`, `depth`, `land`, `overpressure`, `perimeter`, `pin_clearance`, `pin_d`, `pin_land`, `pins`, `plastic`, `time`, `volume`, `width` | volume, time, perimeter, plastic or depth; pins: air vents, number, depth, spacing. Result: `vents`, `depth`, `width`, `land`, `relief_depth`, `spacing`, `air_flow`, `flow_per_vent`, `vented_share`, `ok`, `pin_flow` |
| `mold_runners` | `K`, `cavities`, `d_min`, `d_ref`, `density`, `gate`, `gate_land`, `gate_share`, `levels`, `n`, `paths`, `pressure`, `shear_max`, `step`, `time`, `volume`, `wall` | cavities, volume, time, K, n, levels [{branches, length}], pressure, gate, wall, shear_max; or paths [{length, volume}], d_ref: balanced runners, gate. Result: `levels`, `runner_drop`, `runner_volume`, `waste_share`, `runner_mass`, `gate_thickness`, `gate_width`, `gate_shear_rate`, `gate_drop`, `ok`, `diameters`, `drop`, `unbalance` |
| `mold_cooling` | `Re_min`, `T_wall_max`, `T_water`, `area`, `channel_d`, `circuits`, `depth`, `flow`, `k_mold`, `pitch`, `power`, `rise_max`, `spread_max` | power, area, channel_d, pitch, depth, k_mold, T_water, circuits: water channels, flow, temperature of the cavity and its spread. Result: `flow`, `reynolds`, `water_rise`, `h`, `T_surface`, `T_spread`, `channel_length`, `pressure_drop`, `heat_flux`, `ok` |
| `mold_plates` | `E`, `clamp_force`, `contact_area`, `deflection_max`, `depth`, `length`, `nu`, `pillar_d`, `pillar_rows`, `pillars`, `plastic`, `plate_width`, `pressure`, `safety`, `side_wall`, `spacer`, `span`, `step`, `support`, `width`, `yield` | pressure, length, width, depth, E, yield, plastic or deflection_max; span, pillars; clamp_force, contact_area: side walls, support plate. Result: `deflection_max`, `side_wall`, `side_deflection`, `side_stress`, `insert_length`, `insert_width`, `support`, `support_deflection`, `support_stress`, `contact_pressure`, `opening_force`, `closed`, `ok`, `pillar_force`, `pillar_stress`, `pillar_shortening` |
| `mold_ejectors` | `E`, `cavity_pressure`, `clearance`, `ends`, `force`, `height`, `pin_d`, `pin_length`, `pins`, `safety`, `step`, `strength_hot`, `wall`, `yield` | force, pins, pin_length, E, yield, strength_hot, wall, cavity_pressure, height: diameter, marks, buckling, stroke. Result: `pin_d`, `push`, `contact_pressure`, `punching_stress`, `buckling_force`, `buckling_safety`, `ok`, `stroke` |
| `mold_press` | `clamp_force`, `clamp_share`, `cycle`, `gap`, `mold_height`, `mold_thickness`, `mold_width`, `part_height`, `plates`, `presses`, `runner_height`, `shot_range`, `shot_volume` | clamp_force, shot_volume, mold_width, mold_height, mold_thickness, part_height, presses [{name, clamp, shot_volume, tie_bars, opening}]: press that fits. Result: `opening_needed`, `clamp_needed`, `presses`, `ok`, `press`, `shot_volume_range` |

### Printing of housings, devices outdoors and on leaning vehicles (decisions D205, D206)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `lean_sensing` | `cog_height`, `gyro_bias_deg`, `lean_deg`, `radius`, `speed`, `tire_radius` | speed, radius or lean_deg, tire_radius, cog_height, gyro_bias_deg: lean of a motorcycle and what accelerometer and gyroscope read. Result: `lean_deg`, `radius`, `turn_rate_deg`, `gyro_pitch_deg`, `gyro_yaw_deg`, `accel_side`, `accel_down`, `accel_lean_deg`, `gyro_lean_deg`, `gyro_error_deg` |
| `lean_switch` | `delay`, `gyro_bias_deg`, `gyro_noise_deg`, `late_max`, `method`, `off_deg`, `on_deg`, `ride`, `roll_rate_deg`, `tau`, `turn_min_deg`, `vibration` | ride [{time, speed, lean_deg}] (right +, left -), on_deg, off_deg, method (gyro_ratio, complementary, accelerometer), delay, tau: simulated ride, lights on and off, delay. Result: `parts`, `switches`, `late`, `error_deg`, `ok` |
| `sealed_box` | `E`, `T_ambient`, `T_cold`, `T_max`, `T_seal`, `deflection_max`, `depth`, `groove_width`, `h`, `inside`, `k_wall`, `line_width`, `lip`, `material`, `parts_volume`, `power`, `screws`, `strength`, `strength_z`, `vent`, `wall` | inside [x, y, z], material, depth, power, T_ambient, T_cold, screws, vent, parts_volume, groove_width: watertight box, wall, flange, temperature inside, pressure, water sucked by a leak. Result: `flange_width_min`, `flange_extra`, `wall`, `outside`, `T_inside`, `crush_pressure`, `burst_pressure`, `deflection`, `stress`, `lid_force`, `gasket_length`, `water_sucked`, `ok`, `force_per_screw` |
| `cable_seal` | `bond`, `cables`, `density`, `gap`, `hole`, `length`, `pressure`, `pull`, `safety` | cables [diameters], bond, pull, pressure, gap: hole filled with silicone or resin, length, volume. Result: `hole`, `length`, `compound`, `pull_safety`, `push_safety`, `ok` |

### Machine elements of the classic handbooks (decision D207)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `universal_joint` | `J`, `T`, `angle2_deg`, `angle_deg`, `n`, `yokes` | angle_deg, n, T, J; angle2_deg and yokes for two joints: ripple of speed, torque, bending moment. Result: `equivalent_angle_deg`, `speed_max`, `speed_min`, `ripple`, `lag_max_deg`, `acceleration_max`, `torque_max`, `yoke_moment`, `inertia_torque` |
| `geneva_wheel` | `J`, `T_load`, `centre`, `clearance`, `n`, `pin_d`, `slots` | slots, centre, n, J, T_load, pin_d: sizes, time of turn and rest, acceleration, force on the pin. Result: `crank_radius`, `wheel_radius`, `slot_depth`, `index_deg`, `index_time`, `dwell_time`, `speed_ratio_max`, `acceleration_max`, `acceleration_start`, `lock_radius_max`, `torque_max`, `pin_force_max` |
| `shock_absorber` | `J`, `deceleration_max`, `drop`, `efficiency`, `force`, `mass`, `omega`, `per_hour`, `radius`, `stroke`, `v` | mass, v (or drop; or J, omega, radius), force, stroke or deceleration_max, per_hour: energy, force, effective mass. Result: `stroke`, `kinetic_energy`, `work_of_force`, `energy`, `effective_mass`, `force_max`, `deceleration`, `stop_time`, `energy_per_hour` |
| `gas_spring` | `T_cold`, `T_hot`, `cog`, `force`, `frame_point`, `handle`, `hold_from_deg`, `lid_point`, `margin`, `mass`, `open_deg`, `progression`, `springs` | mass, cog, lid_point, frame_point [x, y] from the hinge, open_deg, handle, springs, force: gas spring of a lid, force of the hand. Result: `force`, `length_open`, `length_closed`, `length_max`, `stroke`, `hand_force_max`, `hand_force_closed`, `self_opens_at_deg`, `force_cold`, `force_hot`, `path`, `stays_open_cold`, `fits`, `ok` |
| `leaf_spring` | `E`, `F`, `b`, `deflection`, `full_leaves`, `leaves`, `length`, `safety`, `strength`, `t`, `type` | F or deflection, length, b, t, leaves, full_leaves, type, strength: deflection, stiffness, stress. Result: `force`, `deflection`, `stiffness`, `stress`, `shape_factor`, `energy`, `safety`, `ok` |
| `linear_motor` | `R`, `R_th`, `T_max`, `a`, `ambient`, `attraction`, `dwell`, `force`, `friction`, `incline_deg`, `k_force`, `mass`, `stroke`, `v` | mass, stroke, v, a, dwell, force, incline_deg, k_force, R, R_th: thrust, rms, current, heat. Result: `force_peak`, `force_rms`, `speed`, `move_time`, `cycle_time`, `current_peak`, `current_rms`, `copper_loss`, `T_coil`, `ok` |
| `hydrostatic_pad` | `R`, `gap`, `load`, `mu`, `n`, `r`, `ratio`, `supply` | load, R, r, supply, mu, gap, n: recess pressure, oil flow, stiffness, power. Result: `recess_pressure`, `pressure_ratio`, `effective_area`, `flow`, `stiffness`, `pump_power`, `friction_power`, `oil_warming`, `load_max`, `ok` |
| `magnetic_bearing` | `B_max`, `angle_deg`, `bias`, `current`, `gap`, `load`, `mass`, `pole_area`, `turns` | turns, pole_area, gap, current or bias, load, mass: force, N/A, negative stiffness, saturation. Result: `force_max`, `current_max`, `force_per_ampere`, `negative_stiffness`, `bias_force`, `B_bias`, `control_current`, `unstable_pole`, `ok` |
| `face_seal` | `cp_rho`, `d_balance`, `d_in`, `d_out`, `flow`, `friction`, `n`, `pressure`, `pressure_shape`, `pv_max`, `spring_pressure` | d_out, d_in, d_balance, pressure, n, spring_pressure, pv_max, flow: balance, face pressure, pv, heat. Result: `balance`, `face_pressure`, `speed`, `pv`, `friction_power`, `closing_force`, `ok` |
| `slewing_ring` | `C0`, `F_axial`, `F_radial`, `M`, `ball_max`, `balls`, `bolt_circle`, `bolt_force`, `bolts`, `contact_deg`, `d`, `friction` | F_axial, F_radial, M, d, balls, contact_deg, C0, bolts, bolt_circle: worst ball, static safety, bolts, torque. Result: `ball_load_max`, `equivalent_axial`, `friction_torque`, `static_safety`, `bolt_pull`, `ok` |
| `cone_taper` | `D`, `F`, `angle_deg`, `d`, `friction`, `length`, `sine_bar`, `taper`, `tilt1_deg`, `tilt2_deg`, `tolerance_deg` | two of D, d, length with taper (1:20, 7/24) or angle_deg; F; sine_bar; or tilt1_deg, tilt2_deg: cone, sine bar, compound angle. Result: `angle_deg`, `half_angle_deg`, `taper_1_to`, `D`, `d`, `length`, `self_locking`, `torque`, `release_force`, `sine_blocks`, `true_angle_deg`, `direction_deg`, `second_turn_deg` |

### Conveyors, lifts, thermal plants and fire (decision D208)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `belt_conveyor` | `belt_mass`, `belt_strength`, `density`, `drive_friction`, `efficiency`, `flow`, `friction`, `idler_pitch`, `length`, `lift`, `resistance_factor`, `roller_length`, `roller_mass`, `safety`, `sag`, `surcharge_deg`, `trough_deg`, `v`, `width`, `wrap_deg` | flow, v, length, lift, density, width, trough_deg, belt_strength: section, filling, pull, power. Result: `section`, `flow_max`, `filling`, `load_per_metre`, `drive_force`, `power`, `motor_power`, `slack_tension`, `tight_tension`, `belt_pull_per_width`, `axis_force`, `belt_safety`, `horizontal_length`, `ok` |
| `screw_conveyor` | `D`, `density`, `efficiency`, `filling`, `flow`, `length`, `lift`, `n`, `pitch`, `resistance`, `speed_factor` | density, D, pitch, n, filling, length, lift, resistance: flow, power, torque, largest speed. Result: `flow_max`, `power`, `motor_power`, `torque`, `goods_speed`, `tip_speed`, `n_max`, `ok` |
| `roller_conveyor` | `axle_d`, `bearing_friction`, `efficiency`, `item_length`, `item_mass`, `length`, `roller_d`, `roller_load_max`, `roller_mass`, `roller_pitch`, `rolling_arm`, `slope_deg`, `spacing`, `v` | item_mass, item_length, roller_pitch, roller_d, slope_deg; v, length, spacing: rollers, slope by gravity, motor. Result: `rollers_under`, `roller_load`, `drag`, `slope_needed_deg`, `acceleration`, `speed_final`, `items_per_hour`, `drive_force`, `motor_power`, `ok` |
| `pneumatic_conveying` | `D`, `T`, `air_velocity`, `bends`, `fan_efficiency`, `flow`, `length`, `lift`, `margin`, `particle_d`, `particle_density`, `pressure`, `solid_friction`, `wall_friction` | flow, D, length, lift, bends, particle_d, particle_density, air_velocity: air speed, pressure, blower. Result: `saltation_velocity`, `air_velocity`, `air_flow`, `load_ratio`, `settling_velocity`, `solid_velocity`, `pressure_drop`, `drops`, `blower_power`, `ok` |
| `lift_hoist` | `a`, `balance`, `car_mass`, `efficiency`, `friction_share`, `groove_friction`, `load`, `rope_force`, `rope_mass`, `ropes`, `roping`, `sheave_d`, `travel`, `v`, `wrap_deg` | car_mass, load, v, balance, wrap_deg, groove_friction, ropes, rope_force, sheave_d: counterweight, traction, motor. Result: `counterweight`, `traction_limit`, `cases`, `motor_power`, `power_start`, `travel_time`, `sheave_speed`, `sheave_torque`, `rope_safety`, `ok` |
| `crane_drives` | `a`, `adhesion`, `axle_d`, `bearing_friction`, `crane_mass`, `driven`, `drum_d`, `efficiency`, `falls`, `flange_factor`, `hook_mass`, `load`, `pressure_max`, `rail_width`, `reeving_efficiency`, `rolling_arm`, `slope`, `v_hoist`, `v_travel`, `wheel_d`, `wheels`, `wind_force` | load, v_hoist, falls, drum_d; crane_mass, v_travel, wheels, driven, wheel_d, rail_width: motors, drum, wheels on the rail. Result: `hoist_power`, `rope_pull`, `rope_speed`, `drum_torque`, `drum_speed`, `brake_torque`, `travel_force`, `start_force`, `travel_power`, `start_power`, `grip_safety`, `start_time`, `wheel_load`, `rail_pressure`, `ok` |
| `train_run` | `A`, `B`, `C`, `a`, `adhesion`, `curve_radius`, `driven_mass`, `efficiency`, `gradient`, `mass`, `rotating`, `v` | mass, v, gradient (per mille), curve_radius, A, B, C, driven_mass: resistance, pull, power, adhesion. Result: `rolling_force`, `gradient_force`, `curve_force`, `tractive_force`, `power`, `adhesion`, `force_by_adhesion`, `ok` |
| `fire_water` | `C`, `K`, `area`, `density`, `duration`, `head_area`, `height`, `hydrant_flow`, `hydrants`, `pipe_d`, `pipe_length`, `pressure_min`, `pump_efficiency` | density (mm/min), area, head_area, K; hydrants; height, pipe_length, pipe_d, duration: sprinklers, pump, tank. Result: `heads`, `head_flow`, `head_pressure`, `sprinkler_flow`, `pipe_loss`, `pipe_velocity`, `flow`, `tank`, `pump_pressure`, `pump_power`, `ok` |
| `fire_load` | `area`, `height`, `materials`, `openings`, `protection`, `risk` | materials [{mass, LHV, burning}], area, risk, protection, openings, height: fire load, wood equivalent, power. Result: `energy`, `fire_load`, `design_load`, `wood_equivalent`, `power_by_air`, `burning_time` |
| `fuel_analysis` | `C`, `CO_ppm`, `H`, `LHV`, `N`, `O`, `O2_dry`, `S`, `T_air`, `T_gas`, `ash`, `excess_air`, `fuel_flow`, `moisture`, `shell_loss`, `unburnt` | C, H, O, N, S, moisture, ash (shares by mass), LHV, excess_air or O2_dry, T_gas: air, smoke, CO2, efficiency of a boiler. Result: `LHV`, `HHV`, `air_least`, `air`, `excess_air`, `smoke_dry`, `smoke`, `CO2_dry`, `CO2_max`, `O2_dry`, `CO2_mass`, `water_mass`, `dew_point`, `losses`, `efficiency`, `efficiency_HHV`, `ok`, `power_in`, `power_out`, `smoke_flow` |
| `furnace_balance` | `T_ambient`, `T_in`, `T_inside`, `T_out`, `charge_flow`, `cp`, `fuel_efficiency`, `h_charge`, `h_outside`, `latent`, `lining_start`, `mass`, `openings`, `surface`, `walls` | charge_flow, cp, T_out, T_inside, walls [{area, layers [[thickness, k]]}], openings, fuel_efficiency: fuel power, wall faces. Result: `useful`, `wall_loss`, `opening_loss`, `fuel_power`, `efficiency`, `energy_per_kg`, `walls`, `shell_temperature`, `lining_heat` |
| `steam_line` | `D`, `T`, `T_start`, `fittings`, `flow`, `length`, `loss`, `pipe_mass`, `pressure`, `roughness`, `v`, `warm_time` | flow, pressure (absolute), T, v or D, length, fittings, loss, pipe_mass: pipe, pressure drop, condensate, traps. Result: `D`, `velocity`, `density`, `T_saturation`, `heat_of_evaporation`, `pressure_drop`, `condensate`, `condensate_start`, `trap_flow`, `ok` |
| `flash_steam` | `T`, `flow`, `pressure`, `pressure_after`, `v`, `v_liquid` | flow, pressure, pressure_after (absolute), T: flash steam, condensate line, separator. Result: `flash_share`, `steam`, `liquid`, `volume_flow`, `steam_volume_share`, `line_D`, `liquid_D`, `separator_D`, `heat` |
| `cold_room` | `RH_inside`, `RH_outside`, `T_freeze`, `T_goods`, `T_inside`, `T_outside`, `U`, `air_changes`, `cp_above`, `cp_below`, `fans`, `goods`, `goods_time`, `hours`, `latent`, `lights`, `margin`, `people`, `respiration`, `size` | size, U, T_inside, T_outside, goods, T_goods, people, lights, fans, hours: refrigerating power of a cold store. Result: `volume`, `heat_per_day`, `parts`, `power`, `power_per_volume`, `evaporation_temperature`, `air_changes` |
| `cooling_tower` | `T_cold`, `T_dry`, `T_hot`, `T_wet`, `air_ratio`, `cycles`, `drift`, `flow` | flow, T_hot, T_cold, T_wet, air_ratio, cycles: Merkel number, air, evaporation, make-up water. Result: `heat`, `approach`, `range`, `merkel`, `air_flow`, `air_volume`, `T_air_out`, `evaporation`, `purge`, `make_up`, `ok` |
| `absorption_cooling` | `COP`, `T_cold`, `T_heat`, `T_sink`, `cooling`, `electric`, `share_of_ideal` | cooling, T_heat, T_cold, T_sink, COP: heat needed and rejected, ideal limit. Result: `COP_ideal`, `COP`, `heat`, `rejected`, `ok` |
| `dust_exhaust` | `capture_velocity`, `cyclone_d`, `distance`, `duct_velocity`, `fan_efficiency`, `filter_drop`, `fittings`, `flange`, `flow`, `hood_loss`, `length`, `opening`, `particle_d`, `particle_density`, `turns` | distance, opening, capture_velocity or flow; duct_velocity, length, cyclone_d, particle_density: hood, duct, cyclone, fan. Result: `face_velocity`, `flow`, `cyclone_inlet`, `cut_diameter`, `cyclone_drop`, `collected`, `duct_d`, `pressure`, `fan_power`, `ok` |
| `phase_change` | `T_sat`, `T_wall`, `area`, `cp`, `d`, `h_fg`, `heat_flux`, `k`, `length`, `mode`, `mu`, `rho_l`, `rho_v`, `sigma`, `surface_constant`, `tubes_deep` | mode plate, tube or boiling; T_sat, T_wall or heat_flux, length or d: coefficient, heat flux, condensate, critical flux. Result: `h`, `heat_flux`, `film_reynolds`, `condensate_per_area`, `power`, `superheat`, `critical_heat_flux`, `ok` |
| `drying` | `RH`, `T_air`, `area`, `dry_mass`, `h`, `length`, `moisture_balance`, `moisture_critical`, `moisture_end`, `moisture_start`, `v`, `water` | area, T_air, RH, v, water; or dry_mass, moisture_start, moisture_critical, moisture_end: evaporation, drying time. Result: `T_surface`, `h`, `rate`, `evaporation`, `power`, `time_wet`, `time_falling`, `time` |
| `exergy` | `R`, `T`, `T_0`, `T_heat`, `cp`, `flow`, `p_0`, `power`, `pressure`, `stream`, `x` | stream heat, water or gas; T_heat and power, or pressure, T, flow; T_0: work that can be taken. Result: `enthalpy`, `entropy`, `specific_exergy`, `exergy`, `share` |

### Strength, vibration, machines and processes of the handbooks (decision D209)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `curved_beam` | `F`, `M`, `arm`, `b`, `b_outer`, `d`, `flange_h`, `h`, `r_inner`, `safety`, `shape`, `strength`, `web` | shape, r_inner, h, b (or d; web, flange_h; b_outer), M or F with arm, strength: stress inside and outside the curve. Result: `area`, `r_centroid`, `r_neutral`, `stress_inside`, `stress_outside`, `stress_straight`, `curve_factor`, `safety`, `ok` |
| `plate_buckling` | `E`, `a`, `b`, `bending`, `edges`, `nu`, `safety`, `shear`, `stress`, `t`, `yield` | a, b, t, E, edges, stress, shear, bending, yield: critical stresses, safety, effective width. Result: `k`, `critical_stress`, `critical_shear`, `critical_bending`, `safety`, `slenderness`, `effective_width`, `ultimate_force`, `ok` |
| `cylinder_buckling` | `D`, `E`, `F`, `M`, `T`, `knockdown`, `length`, `nu`, `p_external`, `safety`, `t`, `yield` | D, t, length, E, F, M, p_external, T: loads at which a thin cylinder buckles. Result: `ideal_stress`, `axial_stress`, `bending_stress`, `critical_force`, `critical_moment`, `critical_pressure`, `critical_torque`, `use`, `ok` |
| `plastic_beam` | `F`, `a`, `b`, `d`, `d_inner`, `flange`, `h`, `length`, `load`, `q`, `safety`, `shape`, `support`, `web`, `yield` | shape, sizes, yield; length, support, load, F or q, a: plastic moment and collapse load. Result: `plastic_modulus`, `elastic_modulus`, `shape_factor`, `plastic_moment`, `yield_moment`, `collapse_load`, `safety`, `ok` |
| `weld_fatigue` | `FAT`, `cycles`, `safety`, `shear`, `spectrum`, `stress_range`, `t_ref`, `thickness`, `thickness_exponent` | FAT, stress_range with cycles or spectrum [[range, cycles]], thickness: damage, life, range allowed. Result: `design_class`, `constant_limit`, `cut_off`, `damage`, `life_cycles`, `ok`, `range_allowed` |
| `tilting_pad` | `h_min`, `length`, `load`, `mu`, `pads`, `pivot`, `roughness`, `speed`, `width` | load, pads, length, width, speed, mu, pivot: oil film, friction, oil flow, warming. Result: `gap`, `gap_entry`, `tilt_deg`, `mean_pressure`, `friction_force`, `friction_coefficient`, `power`, `oil_flow`, `oil_warming`, `load_max`, `ok` |
| `pipe_flexibility` | `D`, `E`, `alpha`, `dT`, `leg`, `length`, `shape`, `stress_allowed`, `t` | D, t, E, alpha, dT, length, shape L, Z or U, leg: expansion, leg needed, force on the anchors. Result: `expansion`, `leg_needed`, `stress`, `anchor_force`, `anchor_moment`, `stress_if_blocked`, `force_if_blocked`, `ok` |
| `sandwich_panel` | `E_core`, `E_face`, `F`, `G_core`, `core_shear_strength`, `core_t`, `face_strength`, `face_t`, `load`, `q`, `safety`, `span`, `support`, `width` | span, width, face_t, core_t, E_face, E_core, G_core, F or q, load, support: deflection, faces, core, wrinkling. Result: `deflection`, `deflection_bending`, `deflection_shear`, `face_stress`, `core_shear`, `wrinkling_stress`, `bending_stiffness`, `solid_plate_t`, `ok` |
| `machine_isolation` | `block_mass`, `damping`, `force`, `isolation`, `mass`, `mounts`, `n`, `stiffness`, `unbalance` | mass, n, isolation or stiffness, mounts, damping, unbalance: rubber mounts, force passed, swing. Result: `natural_frequency`, `frequency_ratio`, `transmissibility`, `isolation`, `stiffness_each`, `load_each`, `static_deflection`, `ok`, `force`, `force_passed`, `amplitude`, `amplitude_start` |
| `mass_chain` | `dampers`, `forces`, `frequency`, `masses`, `springs` | masses, springs, dampers, forces, frequency: natural frequencies and forced vibration of several masses. Result: `frequencies`, `shapes`, `amplitudes`, `phases_deg`, `force_ground` |
| `riveted_joint` | `F`, `bearing_strength`, `cover_t`, `d`, `edge`, `hole`, `per_row`, `pitch`, `plate_strength`, `rivet_shear`, `rows`, `safety`, `shear_planes`, `t` | F, d, rows, per_row, pitch, edge, t, rivet_shear, plate_strength, shear_planes: strength, weakest part, efficiency. Result: `strength`, `weakest`, `modes`, `efficiency`, `safety`, `load_each`, `ok` |
| `compressor_stages` | `R`, `T1`, `T_cooled`, `T_max`, `clearance`, `efficiency`, `flow`, `kappa`, `n_poly`, `p1`, `p2`, `speed`, `stages` | flow, p1, p2, T1, T_max, stages, clearance, speed: stages, power, temperatures, cylinder. Result: `stages`, `ratio`, `T_out`, `filling`, `power_shaft`, `power_isothermal`, `efficiency_isothermal`, `mass_flow`, `heat_between`, `rows`, `ok`, `displacement` |
| `fan_laws` | `D`, `D2`, `density`, `density2`, `efficiency`, `flow`, `n`, `n2`, `power`, `pressure` | flow, pressure, n, D; n2, D2, density2: type of fan, power, new point, noise. Result: `speed_number`, `type`, `power`, `air_power`, `efficiency`, `tip_speed`, `pressure_number`, `flow_number`, `flow_2`, `pressure_2`, `power_2`, `noise_change_dB` |
| `water_turbine` | `T`, `altitude`, `efficiency`, `flow`, `head`, `jets`, `n`, `suction_head` | head, flow, n, jets, suction_head: Pelton, Francis or Kaplan, wheel, jets, cavitation, runaway. Result: `power`, `specific_speed`, `type`, `jets`, `jet_d`, `wheel_d`, `jet_speed`, `ratio`, `buckets`, `bucket_width`, `runaway_speed`, `ok`, `thoma`, `suction_head_max` |
| `fluid_coupling` | `D`, `J`, `density`, `k_torque`, `n1`, `power`, `slip`, `start_load`, `start_ratio` | power, n1, slip, D, J, start_load: size, slip, heat, start. Result: `D`, `torque`, `slip`, `output_speed`, `efficiency`, `heat`, `stall_torque`, `ok`, `start_time`, `start_heat` |
| `piston_pump` | `T`, `bore`, `cylinders`, `double_acting`, `n`, `pressure`, `ripple`, `rod_d`, `rod_ratio`, `stroke`, `suction_d`, `suction_height`, `suction_length` | cylinders, bore, stroke, n, pressure, suction_length, suction_d: flow, ripple, air vessel, suction. Result: `flow`, `flow_max`, `flow_min`, `irregularity`, `vessel_swing`, `power`, `vessel_air`, `suction_acceleration`, `suction_margin`, `ok` |
| `grinding` | `depth`, `efficiency`, `feed`, `sparkout`, `specific_energy`, `stock`, `type`, `wheel_b`, `wheel_d`, `wheel_n`, `work_d`, `work_length`, `work_v` | type, wheel_d, wheel_b, wheel_n, work_d, work_length, work_v, depth, stock: power, force, heat, time. Result: `wheel_speed`, `removal_rate`, `removal_per_width`, `power`, `motor_power`, `force_tangent`, `force_normal`, `contact_length`, `heat_flux`, `time`, `speed_ratio`, `ok` |
| `forging` | `b`, `d`, `efficiency`, `flow_stress`, `friction`, `h`, `h_end`, `projected_area`, `ram_mass`, `shape_factor`, `speed`, `type` | type upset, strip or die; d, h, h_end, flow_stress, friction, ram_mass: force, work, blows. Result: `force`, `work`, `size_end`, `strain`, `slenderness`, `ok`, `blow_energy`, `blows` |
| `gear_cutting` | `approach`, `b`, `feed`, `helix_deg`, `hob_d`, `length`, `m`, `passes`, `pitch`, `process`, `rise`, `specific_force`, `starts`, `teeth_cut`, `v`, `z` | process hobbing, shaping or broaching; m, z, b, hob_d, v, feed; pitch, rise, teeth_cut, length: time, force. Result: `hob_speed`, `table_speed`, `approach`, `time`, `ok`, `depth`, `teeth_inside`, `force`, `power`, `stroke`, `chip_room`, `pitch_least` |
| `control_chart` | `data`, `high`, `low`, `mean`, `sigma`, `sizes`, `type` | data, type xbar_r, individuals, p or c, sizes, low, high: limits, signals, Cpk. Result: `range_mean`, `range_low`, `range_high`, `d2`, `d3`, `centre`, `low`, `high`, `sigma`, `outside`, `range_outside`, `nine_on_one_side`, `six_in_a_row`, `in_control`, `Cpk` |
| `acceptance_sampling` | `AQL`, `LTPD`, `alpha`, `beta`, `c`, `lot`, `n`, `p_defective` | AQL, LTPD, alpha, beta, lot; or n and c: sampling plan, chance to accept. Result: `n`, `c`, `accept_good`, `accept_poor`, `curve`, `AOQL`, `ok` |
| `steam_cycle` | `T_boiler`, `T_reheat`, `boiler_efficiency`, `eta_pump`, `eta_turbine`, `gas_efficiency`, `gas_power`, `p_bleed`, `p_boiler`, `p_condenser`, `p_reheat`, `power`, `stack_share` | p_boiler, T_boiler, p_condenser, p_reheat, p_bleed, power, gas_power: efficiency, steam, fuel, combined cycle. Result: `efficiency`, `work`, `heat`, `dryness_end`, `bleed_share`, `steam_rate`, `points`, `ok`, `steam_flow`, `fuel_power`, `condenser_heat`, `steam_power`, `combined_power`, `combined_efficiency` |

### Choice and tests of materials (decision D210)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `material_data` | `T`, `condition`, `count`, `group`, `name`, `size` | name (S355J2, 1.4301, 42CrMo4, 6082, POM, NBR, Copper) or group, with size, condition, T (steels for pressure): strength, E, density, expansion, conductivity, service temperature, source. Result: `rows`, `found`, `other_sizes` |
| `material_select` | `E_min`, `T_service`, `conductivity_min`, `count`, `density_max`, `elongation_min`, `goal`, `groups`, `magnetic`, `prices`, `size`, `tensile_min`, `yield_min` | goal (light_strong_beam, light_stiff_panel, spring, flexure, heat_sink, ...), groups, size, yield_min, E_min, density_max, T_service, magnetic, prices: the best of the table. Result: `materials`, `hold`, `rows_without_data`, `index` |
| `material_name` | `name` | name: what the name of a steel, cast iron, aluminium or copper alloy says. Result: `name`, `kind`, `yield`, `grade`, `treatment`, `composition`, `PREN`, `also_has` |
| `chemical_resistance` | `T`, `material`, `medium` | medium, material, T: which rubbers and plastics resist. Result: `rows`, `found`, `sources` |
| `corrosion_rate` | `M`, `area`, `cathode_ratio`, `current_density`, `density`, `electrons`, `life`, `mass_loss`, `rate`, `thickness`, `time` | mass_loss with area, time, density; or current_density with M, electrons, cathode_ratio; or rate; thickness, life: loss in a year, allowance. Result: `rate`, `loss_per_year`, `allowance`, `time_to_hole`, `ok` |
| `wear_rate` | `F`, `K`, `area`, `depth_max`, `distance`, `duty`, `hardness`, `k`, `speed`, `time`, `volume` | F, K with hardness or k or volume (test), distance or speed with time, area, depth_max: volume, depth, distance allowed. Result: `distance`, `wear_factor`, `volume`, `depth`, `distance_allowed`, `ok` |
| `tensile_test` | `E`, `F_max`, `F_yield`, `L0`, `L_end`, `area_end`, `b`, `curve`, `d`, `d_end`, `forces`, `offset`, `t` | d or b, t, L0, forces [[extension, force], ...] or F_yield, F_max; or curve [[strain, stress], ...]; L_end, d_end: Rm, Rp0.2, E, elongation, reduction, hardening. Result: `Rm`, `yield`, `yield_ratio`, `elongation`, `gauge_factor`, `reduction` |
| `impact_transition` | `T_service`, `energy`, `lower`, `points` | points [[T, J], ...], energy, T_service: transition temperature of Charpy tests. Result: `upper_shelf`, `lower_shelf`, `T_middle`, `spread`, `rms`, `T_energy`, `energy_service`, `ok` |
| `steel_phases` | `T_austenite`, `composition`, `cooling_rate`, `hold` | composition, cooling_rate (K/s), T_austenite, hold: Ac1, Ac3, Ms, pearlite, critical cooling rate, hardness. Result: `Ac1`, `Ms`, `Bs`, `Ac3`, `T_quench`, `pearlite`, `ferrite_free`, `critical_rate`, `hardness_martensite`, `hardness_ferrite_pearlite`, `through` |
| `sliding_material` | `F`, `T`, `area`, `depth_max`, `material`, `p`, `speed` | F with area or p, speed, T, material, depth_max: which dry sliding materials hold, wear in a km. Result: `p`, `pv`, `materials`, `ok` |
| `galvanic_pair` | `metals` | metals: which one corrodes when they touch in the wet. Result: `corrodes`, `protected`, `steps_apart`, `order` |

### Technical drawing and tolerances (decision D211)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `general_tolerance` | `class`, `kind`, `size` | kind (linear, radius, angle, flatness, perpendicularity, symmetry, runout, rubber_fixed, rubber_closure, die_cast_aluminium, casting, weld_linear, weld_flat), class (m, K, M3, CT9, B, F), size. Result: `class`, `plus_minus`, `low`, `high`, `zone` |
| `thread_limits` | `class`, `measured_mid`, `pitch`, `size` | size M10 or M10x1, class 6g or 6H, measured_mid: limits of the diameters, GO and NO GO. Result: `pitch`, `class`, `outside_max`, `outside_min`, `mid_max`, `mid_min`, `root_max`, `root_min`, `inside_min`, `inside_max` |
| `form_error` | `datum_axis`, `datum_points`, `kind`, `points`, `tolerance`, `unit` | kind (straightness, flatness, roundness, cylindricity, parallelism, perpendicularity, runout, total_runout), points, unit, datum_points or datum_axis, tolerance: smallest zone. Result: `centre`, `diameter`, `zone`, `least_squares`, `ok` |
| `virtual_condition` | `hole_actual`, `hole_max`, `hole_min`, `hole_tolerance`, `modifier`, `pin_actual`, `pin_max`, `pin_min`, `pin_tolerance` | hole_min, hole_max, hole_tolerance, pin_min, pin_max, pin_tolerance, hole_actual, modifier: gauge size, bonus, whether pairs always go together. Result: `hole_virtual`, `hole_allowed`, `pin_virtual`, `worst_clearance`, `ok` |
| `fit_choice` | `clearance_max`, `clearance_min`, `count`, `search`, `size`, `use` | use (running, sliding, location, transition, press, bearing_inner, bearing_outer) or search, size, clearance_min, clearance_max: usual fits. Result: `fits` |
| `drawing_sheet` | `gap`, `height`, `length`, `scale`, `sheet`, `smallest`, `views`, `width` | length, width, height of the part, views 1 to 3, scale "1:2", sheet, smallest: sheet, scale, widths of lines, height of text. Result: `sheet`, `sheet_size`, `scale`, `others`, `line_wide`, `line_narrow`, `text_height`, `smallest_drawn` |
| `drawing_symbols` | `group`, `search` | group (lines, dimensions, geometric, surface, welds, parts, hydraulic, electric, piping) or search. Result: `symbols`, `found` |
| `safety_sign` | `area`, `distance`, `factor`, `kind` | kind (prohibition, warning, mandatory, safe_condition, fire), distance, area: shape, colours, size. Result: `area_least`, `height_by_factor`, `shape`, `colours`, `side` |
| `sheet_development` | `D`, `R`, `a`, `angle_deg`, `b`, `count`, `d`, `h`, `offset`, `pieces`, `shape`, `t` | shape (cut_cylinder: D, h, angle_deg; cone: D, d, h; elbow: D, R, angle_deg, pieces; square_to_round: a, b, d, h; tee: D, d, h, angle_deg, offset), t, count: flat pattern. Result: `mitre_deg`, `axis_of_an_end`, `pieces`, `length`, `profile`, `area`, `mass_steel`, `radius_outer`, `radius_inner`, `sector_deg`, `slant`, `chord`, `triangles`, `rays_from_corner`, `box`, `hole`, `hole_size` |
| `projection_views` | `full_scale`, `points`, `unit`, `view` | points [[x, y, z], ...], view (isometric, dimetric, cavalier, cabinet, front, top, left...), full_scale: points on paper, true lengths. Result: `points`, `axis_scale`, `axis_angle_deg`, `true_lengths`, `drawn_lengths` |
| `roughness_process` | `Ra`, `grade`, `process` | Ra, or grade N7, or process: who makes it, grade, microinches. Result: `Ra`, `Ra_microinch`, `grade`, `processes`, `too_rough`, `process`, `Ra_min`, `Ra_max` |

### Semi-finished products and parts by standard (decision D212)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `stock_weight` | `D`, `a`, `b`, `bar_length`, `clamp`, `count`, `d`, `density`, `kerf`, `length`, `material`, `price`, `shape`, `t`, `width` | shape (round, hexagon, flat, tube, square_tube, angle, sheet, disc, ring...), its sizes, length, count, material or density, bar_length, kerf, price: weight, bars to buy. Result: `mass_each`, `mass`, `density`, `material`, `mass_per_metre`, `pieces_per_bar`, `bars`, `left_over`, `used_share`, `mass_to_buy` |
| `involute_spline` | `T`, `length`, `load_share`, `module`, `p_allowed`, `pin`, `reference_d`, `teeth` | reference_d, module, teeth, T, length, p_allowed, pin: sizes of shaft and hub, size over pins, pressure. Result: `module`, `teeth`, `profile_shift`, `pitch_d`, `base_d`, `shaft_outside`, `shaft_root`, `hub_inside`, `hub_root`, `tooth_thickness`, `pin`, `over_pins`, `pressure`, `ok` |
| `spring_wire` | `d`, `grade`, `load`, `stress` | grade SL, SM, SH, d, stress, load static or dynamic: strength of the wire, stress allowed. Result: `Rm`, `shear_allowed`, `shear_at_solid`, `mass_per_metre`, `ok` |
| `blind_rivet` | `F_pull`, `F_shear`, `d`, `grip_max`, `pull_each`, `safety`, `shear_each`, `sheet_strength`, `sheets` | d, sheets [t, ...], F_shear, F_pull, shear_each, pull_each (sheet of the maker), safety, grip_max: number, hole, grip, pitch. Result: `grip`, `hole_min`, `hole_max`, `edge`, `pitch`, `body_length`, `rivets` |
| `stainless_screw` | `F`, `class`, `head_d`, `mu`, `size`, `use` | size, class 50, 70 or 80, mu, use, F: torque and preload of A2 and A4 screws. Result: `preload`, `torque`, `area`, `breaks_at`, `yields_at`, `safety`, `ok` |

### Bought parts, mechanisms, processes of the handbooks (decisions D213-D215)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `flexure` | `E`, `angle_deg`, `b`, `force`, `kind`, `length`, `moment`, `r`, `stress_allowed`, `strips`, `t`, `travel` | kind leaf, cross_pivot, notch (r), parallel_guide (travel or force), E, b, t, length, angle_deg or moment, stress_allowed: stiffness, stress. Result: `stiffness`, `travel`, `force`, `stress`, `drop`, `buckling_load`, `travel_allowed`, `ok`, `angle_deg`, `moment`, `angle_allowed_deg` |
| `locking_assembly` | `D`, `F_axial`, `T`, `cone_deg`, `cones`, `d`, `hub_D`, `hub_factor`, `hub_yield`, `length`, `mu`, `mu_cone`, `p_shaft`, `screw_force`, `screws` | d, D, length, p_shaft or screws, screw_force, cone_deg; T, F_axial, hub_yield, hub_D: torque held, hub needed. Result: `p_shaft`, `p_hub`, `T_max`, `F_max`, `safety`, `ok`, `hub_D_least` |
| `bonded_hub` | `F_axial`, `T`, `T_factor`, `d`, `gap`, `gap_factor`, `length`, `moving`, `safety`, `shear` | d, length, shear, gap, gap_factor, T_factor, moving, safety, T: torque held by a retaining compound. Result: `shear_allowed`, `T_allowed`, `F_allowed`, `volume`, `use`, `ok`, `length_needed` |
| `freewheel` | `E`, `T`, `mu`, `p_allowed`, `ring_d`, `roller_d`, `roller_length`, `rollers`, `wedge_deg` | T, rollers, roller_d, roller_length, ring_d, wedge_deg, mu, p_allowed: pressure, locking. Result: `normal_force`, `pressure_star`, `pressure_ring`, `locks`, `friction_needed`, `ok`, `T_allowed` |
| `coupling_choice` | `P`, `T`, `T_ambient`, `backlash`, `driven`, `driver`, `electric_insulation`, `misalignment`, `n`, `overload`, `shaft_d`, `starts_per_hour`, `torsion_soft` | T or P with n, driver, driven, starts_per_hour, T_ambient, misalignment, backlash, torsion_soft: size and kind. Result: `T_nominal`, `service_factor`, `T_coupling`, `T_coupling_elastomer`, `kinds`, `ok` |
| `ball_transfer` | `length`, `load_each`, `mass`, `pitch`, `speed`, `surface`, `table_length`, `table_width`, `width` | mass, length, width of the load, load_each, table_length, table_width, surface: pitch, load, number. Result: `pitch`, `balls_under_load`, `load_on_a_ball`, `push`, `ok`, `balls` |
| `rotary_actuator` | `D`, `J`, `T`, `angle_deg`, `efficiency`, `energy_allowed`, `kind`, `p`, `pinion_d`, `racks`, `shaft_d`, `time`, `vane_d`, `vane_width`, `vanes` | kind rack (D, pinion_d) or vane (vane_d, shaft_d, vane_width), p, angle_deg, time, J, T, energy_allowed: torque, air, energy at the stop. Result: `T`, `volume`, `free_air`, `use`, `flow`, `speed_mean`, `energy_at_the_stop`, `T_to_accelerate`, `ok` |
| `positioning_error` | `abbe_offsets`, `allowed`, `angles_urad`, `backlash`, `dT`, `encoder_step`, `expansion`, `force`, `pitch_error`, `squareness_urad`, `stiffness`, `travel`, `travel_y` | travel, pitch_error (on 300 mm), backlash, encoder_step, abbe_offsets with angles_urad, dT, force with stiffness, allowed: error budget. Result: `worst`, `likely`, `parts`, `first_cause`, `ok` |
| `trolley_drive` | `acceleration`, `driven_share`, `efficiency`, `mass`, `mu`, `pressed_force`, `rolling`, `safety`, `slope_percent`, `speed`, `wheel_d` | mass, speed, driven_share or pressed_force, mu, slope_percent, acceleration, wheel_d: pull, grip, power. Result: `pull_steady`, `pull_start`, `grip`, `ok`, `pressed_force_needed`, `P_steady`, `P_start`, `slope_most_percent`, `wheel_speed`, `wheel_torque` |
| `bearing_grease` | `B`, `D`, `T`, `d`, `dirty`, `kind`, `n`, `shocks`, `vertical` | kind, d, D, B, n, T, vertical, dirty: interval, quantity. Result: `interval_h`, `refill`, `ndm`, `first_fill`, `ok` |
| `bearing_clearance` | `D`, `class`, `clearance_max`, `clearance_min`, `d`, `dT`, `expansion`, `hollow_d`, `housing_over_max`, `housing_over_min`, `kind`, `shaft_over_max`, `shaft_over_min`, `wanted_min` | d, D, class C3 (kind ball or cylindrical_roller) or clearance_min, clearance_max; shaft_over_max, housing_over_max, dT: clearance at work. Result: `working_min`, `working_max`, `lost_shaft`, `lost_housing`, `lost_heat`, `ok` |
| `involute_function` | `angle_deg`, `at_d`, `base_d`, `inv`, `thickness_d`, `tooth_thickness` | angle_deg, or inv, or base_d with at_d; tooth_thickness at thickness_d. Result: `angle_deg`, `inv` |
| `gear_accuracy` | `b`, `grade`, `m`, `v`, `z` | m, z, b, grade or v: tolerances of pitch, profile, helix, run-out. Result: `grade`, `d`, `single_pitch`, `total_pitch`, `profile`, `helix`, `runout` |
| `spiral_bevel` | `T`, `d_mean`, `gear_spiral_deg`, `n1`, `pinion_hand`, `pinion_turns`, `pressure_deg`, `shaft_angle_deg`, `spiral_deg`, `z1`, `z2` | z1, z2, T, d_mean, spiral_deg, pinion_hand, gear_spiral_deg (hypoid): forces. Result: `ratio`, `cone_pinion_deg`, `cone_gear_deg`, `F_tangent`, `F_axial_pinion`, `F_radial_pinion`, `F_axial_gear`, `F_radial_gear` |
| `face_gear` | `addendum`, `m`, `pressure_deg`, `z1`, `z2` | m, z1, z2, pressure_deg: inner and outer radius of the teeth. Result: `ratio`, `pitch_radius`, `inner_radius_limit`, `outer_radius_pointed`, `width_most`, `tip_at_pitch` |
| `gear_differential` | `T`, `bias`, `grip_left`, `grip_right`, `lock`, `n`, `radius`, `ratio`, `track`, `wheel_r` | T, ratio, n, lock or bias, track, radius, grip_left, grip_right, wheel_r: wheels. Result: `T_case`, `T_slow_most`, `T_fast_least`, `bias`, `w_case`, `w_outer`, `w_inner`, `pull`, `pull_open`, `pull_locked` |
| `intermittent_gear` | `J`, `m`, `n1`, `sectors`, `stops`, `teeth_cut`, `teeth_full`, `z2` | teeth_full, teeth_cut or stops, z2, sectors, n1, J: step, stop, shock. Result: `teeth_cut`, `step_deg`, `move_share`, `stops_in_a_turn`, `turns_for_one`, `w2`, `time_step`, `time_stop`, `energy_of_the_shock` |
| `ribbed_belt` | `C`, `P`, `d1`, `d2`, `mass_per_rib`, `mu`, `n1`, `profile`, `rib_force`, `ribs`, `service` | profile PH to PM, P, n1, d1, d2, C, rib_force: ribs, length, load on shafts. Result: `ribs_needed`, `ribs`, `belt_width`, `length`, `wrap_small_deg`, `v`, `pull`, `tension_still`, `shaft_load`, `ok` |
| `belt_path` | `direction_deg`, `length_wanted`, `move`, `pulleys`, `unit` | pulleys [[x, y, d, "outside"], ...] counterclockwise, length_wanted, move, direction_deg: length, wraps, tensioner. Result: `length`, `wraps_deg`, `spans` |
| `link_chain` | `T`, `angle_deg`, `d`, `grade`, `legs`, `length`, `load`, `pitch`, `pockets` | d, grade 80 or 100, load, legs, angle_deg, pockets, T: working load, pocket wheel. Result: `breaking_force`, `working_load`, `working_mass`, `mass_per_metre`, `force_on_a_leg`, `ok`, `wheel_d`, `advance`, `ripple` |
| `toggle_linkage` | `E`, `F`, `F_out`, `a`, `angle_deg`, `area`, `arms`, `b`, `mu`, `pin_d`, `ratio` | a, b, angle_deg, F or F_out, mu, pin_d, area; or ratio with a (pantograph): gain, stroke. Result: `gain`, `F`, `F_out`, `stroke_left`, `angle_b_deg`, `thrust_on_an_arm` |
| `earth_data` | `altitude`, `latitude_deg` | latitude_deg, altitude: g, radii, length of a degree, mass, rotation. Result: `g`, `radius_equator`, `radius_pole`, `radius_mean`, `flattening`, `mass`, `day_of_the_stars`, `spin`, `speed_of_the_ground`, `degree_of_latitude`, `degree_of_longitude`, `surface`, `volume`, `density` |
| `mixing` | `amount`, `amounts`, `contents`, `prices`, `wanted` | contents, wanted, amount, prices; or amounts: parts of a mixture. Result: `amounts`, `shares`, `content` |
| `brazing` | `F`, `braze_strength`, `contact_deg`, `d`, `gap`, `overlap`, `rho`, `safety`, `sheet_strength`, `t`, `tension`, `width` | t, width or d, braze_strength, sheet_strength or F, gap: overlap, filler. Result: `overlap_needed`, `overlap`, `breaks_at`, `filler_volume`, `ok`, `efficiency` |
| `water_jet` | `Cd`, `abrasive`, `abrasive_price`, `eta_pump`, `length`, `machinability`, `material`, `nozzle_d`, `orifice_d`, `p`, `quality`, `t` | p, orifice_d, t, abrasive, nozzle_d, material: speed, water, power. Result: `v`, `flow`, `jet_power`, `recoil`, `pump_power`, `cutting_speed`, `abrasive_per_metre`, `time` |
| `spark_erosion` | `T_melt`, `area`, `area_speed`, `current`, `depth`, `kind`, `length`, `spark_gap`, `t`, `volume`, `wear_ratio`, `wire_d`, `wire_speed` | kind sinker (current, T_melt, volume) or wire (wire_d, t, area_speed, length): time, kerf. Result: `removal_rate`, `volume`, `time`, `feed`, `kerf`, `offset`, `inner_radius_least` |
| `torque_converter` | `T_engine`, `curve`, `engine`, `lockup`, `output_speed` | curve [[speed ratio, torque ratio, K], ...], engine [[n, T], ...], output_speed: stall, torque, heat. Result: `points`, `stall_speed`, `T_stall`, `coupling_point`, `speed_ratio`, `engine_speed`, `T_output`, `efficiency`, `heat` |
| `bucket_conveyor` | `bucket_pitch`, `bucket_volume`, `chain_mass`, `depth`, `efficiency`, `fill`, `flow`, `friction`, `head_d`, `height`, `kind`, `length`, `rho`, `slope_deg`, `speed`, `width` | kind bucket (height, bucket_volume, bucket_pitch) or drag (width, depth, length), rho, speed: capacity, power. Result: `flow_most`, `flow`, `ok`, `power`, `pull_on_top`, `centrifugal`, `discharge` |
| `smoke_layer` | `Q`, `T_ambient`, `area`, `clear_height`, `convective_share`, `extraction`, `growth`, `height`, `vent_Cd` | Q, clear_height, height, area, extraction: smoke, vents, filling time. Result: `flame_height`, `smoke_mass`, `smoke_volume`, `T_smoke`, `vent_area`, `time_to_fill` |
| `escape_time` | `detect`, `distance`, `exits`, `flow_per_metre`, `margin`, `people`, `react`, `stairs_height`, `time_available`, `walk_speed` | people, exits, distance, time_available: time. Result: `walk`, `through_the_doors`, `movement`, `total`, `total_one_exit_lost`, `ok` |
| `lubrication_system` | `film`, `interval`, `line_d`, `line_length`, `points`, `pulse_time`, `pump_stroke`, `reservoir`, `viscosity` | points [{kind, ...}], interval, reservoir, line_d: oil. Result: `points`, `use_an_hour`, `outlets`, `pulse`, `lasts` |
| `shell_edge` | `E`, `head`, `head_t`, `nu`, `p`, `r`, `rho`, `t`, `wall_height`, `yield` | r, t, p, head (fixed, hemisphere, flat_plate, tank_bottom), yield: bending at the edge of a shell. Result: `decay_length`, `moment_edge`, `shear_edge`, `moment_most`, `where`, `hoop_far`, `axial_far`, `bending`, `axial_most`, `distance_to_forget`, `ok` |
| `heat_plate` | `bottom`, `cells`, `depth`, `height`, `hole`, `k`, `left`, `points`, `q_volume`, `right`, `top`, `width` | width, height, k, left, right, bottom, top ({"T"}, {"h", "T"}, {"q"}), q_volume, hole, points: temperatures. Result: `T_max`, `T_min`, `T_mean`, `heat_in`, `cells`, `hottest_at`, `T_points` |
| `cathodic_protection` | `anode`, `anode_length`, `anode_mass`, `area`, `bare_share`, `capacity`, `current_density`, `life`, `resistivity`, `use` | area, current_density, life, anode, anode_mass: anodes. Result: `current`, `mass`, `resistance`, `current_of_an_anode`, `anodes`, `mass_mounted` |
| `rolling_force` | `R`, `efficiency`, `flow_stress`, `h1`, `h2`, `mu`, `n`, `passes`, `width` | width, h1, h2, R, flow_stress, mu, n: force, torque, power. Result: `passes`, `force`, `torque`, `draft_most`, `ok`, `passes_least`, `power`, `strip_speed` |

### Constructions, sections, fatigue tests, encoders, flat belts (decision D216)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `construct_points` | `a`, `b`, `centre`, `centre2`, `count`, `d_in`, `d_out`, `kind`, `parts`, `pitch`, `point`, `point2`, `r`, `r2`, `side`, `sides`, `turned_deg`, `turns` | kind polygon (sides, d_out, d_in or side), oval (a, b), ellipse (a, b), tangents (centre, r, point or centre2, r2), golden (a), spiral (r, pitch, turns), divide (point, point2, parts): points. Result: `points`, `d_out`, `d_in`, `side`, `area`, `angle_deg`, `r_small`, `r_large`, `centres_small`, `centres_large`, `joints`, `perimeter`, `lines` |
| `plane_section` | `count`, `cut_deg`, `cut_height`, `d`, `d_top`, `h`, `solid` | solid cone (d, h, d_top), cylinder or sphere, cut_height on the axis, cut_deg: curve, axes, true shape. Result: `curve`, `a`, `b`, `area`, `highest`, `lowest`, `true_shape` |
| `fatigue_test` | `N`, `confidence`, `points`, `staircase`, `step`, `survival` | points [[stress, cycles], ...] with N, or staircase [[stress, "fail" or "run"], ...] with step; survival, confidence: stress allowed. Result: `k`, `log_C`, `scatter_log_N`, `r2`, `stress_mean`, `stress_allowed`, `N` |
| `encoder` | `bits`, `channels`, `f_max`, `gear_ratio`, `lead`, `n_max`, `pulses`, `resolution`, `sample_time`, `wheel_d` | pulses or bits or resolution, lead or wheel_d, gear_ratio, n_max, f_max, sample_time: step, frequency. Result: `pulses_needed`, `counts`, `step_angle`, `step`, `count_rate`, `signal_frequency`, `ok` |
| `flat_belt` | `C`, `E_belt`, `P`, `crossed`, `d1`, `d2`, `mass_per_area`, `mu`, `n1`, `pull_per_width`, `service`, `thickness`, `width` | P, n1, d1, d2, C, mu, pull_per_width or width, crossed: width, length, tensions. Result: `length`, `wrap_small_deg`, `v`, `pull`, `flexes_each_second`, `width_needed`, `width`, `pull_tight`, `pull_slack`, `tension_still`, `shaft_load`, `crown` |
| `silent_chain` | `C`, `P`, `n1`, `pitch`, `pull_per_width`, `service`, `width`, `z1`, `z2` | P, n1, z1, z2, pitch, C, pull_per_width: wheels, links, width. Result: `d1`, `d2`, `links`, `C`, `v`, `pull`, `ripple`, `width_needed` |
| `plastic_cutting` | `d`, `length`, `material`, `n_max`, `process` | material (POM, PA, PE, PC, PEEK, PTFE...), process turning, milling, drilling, d, length: speed, feed, angles. Result: `v_min`, `v_max`, `feed_min`, `feed_max`, `rake_deg`, `clearance_deg`, `n`, `time` |

### Clock teeth, movements of a frame, last tables of the handbooks (decision D218)

Operations of `eng_calc`.

| Operation | Keys of `params` | What it does and keys of `result` |
|---|---|---|
| `cycloidal_teeth` | `count`, `m`, `pinion_thickness`, `rolling_share`, `z_pinion`, `z_wheel` | m, z_wheel, z_pinion, rolling_share, pinion_thickness: sizes and points of the faces. Result: `ratio`, `C`, `wheel_d`, `pinion_d`, `wheel_outside`, `wheel_root`, `wheel_tooth`, `pinion_leaf`, `play`, `pinion_outside`, `pinion_root`, `face` |

## 12. `eng_calc`

Schema fixed (JSON block of section 14). The first 25 operations and their formulas are those of spec
V2, section 2, tool 5. D39: all are done, one area at a time; every operation documents here the
keys of `params` before the code. **Ready since 0.2.0: the 6 operations of area A** (table
below), the 6 of area B (mechanics, vibrations, transmissions, CNC), the 4 of area C (fluids and
thermal) and the 5 of area D (circuits, filters, Clarke-Park, controls, optics and acoustics). The
other 4 (`fatigue_life`, `bolt_joint`, `weld_fillet`, `material_lookup`) need data tables
with sources: ready with D44 (below). **Areas E and F (D43, spec
3.11.0)**: 8 new operations from the physics catalogue (in the project knowledge base), in the extension of the
contract approved by the maintainer on 2026-11-24: `hydrostatics`, `pump_system`, `open_channel`,
`flow_meter`, `compressible_flow` (fluids) and `ideal_gas`, `thermo_cycle`, `calorimetry`
(thermodynamics). **Operations with tables (D44, spec 3.12.0)**: `fatigue_life`,
`bolt_joint`, `weld_fillet`, `material_lookup`, with values taken from cited sources.
**Strength of materials without tables (D46, spec 3.14.0)**: `thermal_stress`, `contact_hertz`,
`spring_helical`, `interference_fit`, `strain_analysis`, from the physics catalogue.

**The formula lives in the server**: the model chooses the operation and passes the data; the server applies the
formula, puts the results in `result` in SI units, the unit of each key in `units` and the formulas
used in `formula_used`. `formatted` reports the values in technical units (MPa, mm).

Values in `params`:

- a number is in the SI unit of the quantity: m, m2, m3, m4, N, N/m, Pa, Nm, W, rad/s, K, V, A,
  ohm, H, F, Hz;
- alternatively `[value, "unit"]` with the units of `unit_convert` (section 3) plus `m4`, `cm4`,
  `mm4`, `in4` (area moment of inertia), `N/m`, `kN/m`, `N/mm` (distributed load), `rad/s`,
  `rpm`, `m/min`, `mm/min`, `mm/s` (speed), `kN/mm` (stiffness), `N*s/m`, `kg/s` (damping),
  `Hz`, `kHz`, `m/s2`, `kg*m2`, `kg*cm2`, `kg*mm2` (mass moment of inertia), `kg/m`, `g/m`; areas C and D: `g/cm3`, `kg/L`, `kg/dm3`
  (density), `Pa*s`, `mPa*s`, `cP`, `P` (dynamic viscosity), `m2/s`, `mm2/s`, `cSt`, `St`
  (kinematic viscosity), `cm2/s` (with `m2/s` and `mm2/s` also a diffusion coefficient, D116), `W/(m*K)`, `W/(m2*K)`, `K/W`, `C/W`, `mV`, `kV`, `mA`, `uA`, `kA`,
  `mohm`, `kohm`, `Mohm`, `ohm*m`, `ohm*mm2/m`, `mH`, `uH`, `nH`, `mF`, `uF`, `nF`, `pF`; areas E and F: `J/(kg*K)`, `kJ/(kg*K)` (specific heat, gas constant), `J/kg`,
  `kJ/kg`, `MJ/kg` (heat per kg), `kg/mol`, `g/mol`, `mol`, `kmol`, energies (`J`, `kJ`,
  `kWh`), flow rates (`m3/h`, `L/s`, `L/min`) and volumes (`L`, `dm3`, `cm3`); D45: `ms`, `us` (times);
  temperatures as `[value, "C"]`, `"K"`, `"F"`.
  Example: `"E": [210, "GPa"]`, `"I": [800, "cm4"]`, `"n": [1450, "rpm"]`;
- a speed called `n`, `n1` or `n2` has no default unit (D141): a bare number gives `INVALID_ARGUMENT` with the
  example; `omega` is in rad/s. In `pump_system` `affinity` only the ratio counts: a unit on both or on neither;
- a bare temperature (D142): below 200 it is refused, 200 or more is kelvin and `warnings` says so (no warning for a
  value ending in .15). Keys documented in C (`inside`, `outside`, `ambient`, `noct`, `air_temperature`) refuse a bare
  number of 200 or more. Every temperature takes `[25, "C"]`, `"K"`, `"F"`;
- fractions (D142): `[5, "%"]` and `"5 %"` are 0.05. The rates of `finance`, `grade` and the slip `s` refuse a bare number
  that would be a percentage (from 1, above 1, above 2);
- a unit of the wrong type (`"E": [210, "mm"]`), an unexpected key, a non-finite number or
  a value outside the domain give `INVALID_ARGUMENT` with the reason. Pure numbers (`nu`, `K`,
  `epsilon`) do not accept units.

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `hooke_elastic` | `E`; optional `nu` or `G`; only one of `sigma`, `epsilon`, `F` with `A`; `L` (elongation); one of `tau` and `gamma` (needs `G` or `nu`) | `E`, `sigma`, `epsilon`, `delta_L`, `epsilon_transverse`, `nu`, `G`, `tau`, `gamma` (those that can be calculated) |
| `beam_calc` | `support` (`simply_supported`, `cantilever`, `fixed_fixed`), `load` (`point`, `uniform`), `L`, `E`, `I`; `F` and `a` for `point` (`a` from the left end, default `L/2`, for the cantilever `L`), `q` for `uniform`; optional `W` or `c` for `sigma_max` | `R_A`, `R_B`, `M_A`, `M_B`, `M_mid`, `V_max`, `M_max`, `x_M_max`, `f_max`, `x_f_max`, `sigma_max` |
| `shaft_torsion_bending` | `T` or `P` with `n`; `M` (bending, default 0); `d` (and `d_i` for the hollow shaft) or `sigma_allow` for `d_min` of the solid shaft; `criterion` (`von_mises` default, `tresca`); `L` with `G` for the rotation | `T` (if from `P`), `d_min`, `J`, `I`, `tau_max`, `sigma_b`, `sigma_eq`, `theta`, `theta_deg`, `SF` (`sigma_allow / sigma_eq`) |
| `stress_criterion` | `sx`, `sy`, `sz`, `txy`, `tyz`, `tzx` (default 0, also negative); `Sy` optional | `principal` (`[s1, s2, s3]`, descending), `tau_max`, `sigma_vm`, `sigma_tresca`, `angle_deg` (plane state), `SF_vm`, `SF_tresca` (`null` if the stress is zero) |
| `euler_buckling` | `E`, `I`, `L`; `end` (`pinned_pinned` K = 1, `fixed_free` K = 2, `fixed_pinned` K = pi / 4.4934, `fixed_fixed` K = 0.5) or `K`; optional `A`, `Sy`, `F` | `K`, `L0`, `P_cr_euler`, `P_cr`, `method` (`euler`, `johnson`), `r`, `slenderness`, `sigma_cr`, `slenderness_limit`, `SF` |
| `pressure_vessel` | `p` (internal) and `p_o` (external, default 0); `d_i` or `r_i`; one of `t`, `d_o`, `r_o`; `shape` (`cylinder` default, `sphere`); `ends` (`closed` default, `open`); `Sy` optional | `r_i`, `r_o`, `t`, `t_over_r_i`, `sigma_h_thin`, `sigma_a_thin`, `sigma_t_inner`, `sigma_t_outer`, `sigma_r_inner`, `sigma_r_outer`, `sigma_a`, `sigma_vm_inner`, `SF` |

Area B:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `kinematics_dynamics` | `mode` plus the keys of the mode: `projectile` (`v0`, `angle_deg`, `h0` default 0, `g` default 9.80665); `uniform_acceleration` (3 of `v0`, `v`, `a`, `t`, `s`); `energy` (`m` with `v` and/or `h`, `k` with `x`, `I_m` with `omega`, `g`); `rotation` (2 of `P`, `T`, `omega`); `steiner` (`I_m`, `m`, `d`); `circular` (`r`, `v` or `omega`, `m` optional) | `projectile`: `t_flight`, `range`, `t_apex`, `h_max`, `v_impact`, `impact_angle_deg`; `uniform_acceleration`: the 2 unknowns (lists if there is more than one solution with t >= 0); `energy`: `E_kin`, `E_pot`, `E_spring`, `E_rot`, `E_total`; `rotation`: the missing quantity; `steiner`: `I_axis`; `circular`: `v`, `omega`, `a_c`, `period`, `F_c` |
| `vibration_1dof` | `m`, `k`; one of `c` and `zeta`; optional forcing `omega` or `f` and its amplitude `F0` | `omega_n`, `f_n`, `T_n`, `c_c`, `c`, `zeta`, `regime` (`underdamped`, `critically damped`, `overdamped`), `omega_d`, `f_d`, `T_d`, `log_decrement`, `Q` (`null` where not defined); with forcing `r`, `amplification`, `phase_deg`, `transmissibility`, with `F0` also `X`, `F_T` |
| `bearing_life` | `type` (`ball` p = 3, `roller` p = 10/3) or `p`; `P` or `Fr` with `Fa`, `X`, `Y`; `C`; optional `n`, `a1`, `L10h_req` (with `n`: gives `C_required`) | `P`, `p`, `L10` (revolutions), `L10_mrev`, `L10h` (hours), `L_na`, `L_nah`, `C_required` |
| `belt_drive` | `D` (large pulley), `d`, `C` (centre distance); optional `n` (small pulley), `P` (with `n`), `mu`, `groove_deg` (V-groove), `m_l` (mass per metre) | `L` (exact length), `theta_small`, `theta_small_deg`, `theta_large`, `ratio`, `v`, `n_large`, `F_eff`, `mu_eff`, `tension_ratio`, `T1`, `T2`, `T0`, `F_centrifugal` |
| `cnc_machining` | `mode` (`turning`, `milling`, `drilling`), `D`, one of `Vc` and `n`; turning `f`, `ap`; milling `z`, `fz`, `ap`, `ae`; drilling `f`; optional `kc` (specific cutting pressure), `eta` | `n`, `n_rpm`, `Vc`, `Vc_m_min`, `Vf`, `Vf_mm_min`, `MRR`, `MRR_cm3_min`, `F_c` (turning), `P_cut`, `T_spindle`, `P_motor` |
| `gear_spur` | `m` (normal module), `z1`, `z2` (integers), `alpha_deg` (default 20), `beta_deg` (helix, default 0); optional `n1`, `T1` or `P` with `n1`, `b` with `Y` (Lewis) | `ratio`, `m_t`, `d1`, `d2`, `da1`, `da2`, `df1`, `df2`, `db1`, `db2`, `a`, `contact_ratio`, `n2`, `n2_rpm`, `T1`, `T2`, `Ft`, `Fr`, `Fa`, `sigma_lewis`, `overlap_ratio` |

Area C:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `fluid_pipe` | `D`, one of `Q` and `v`, `rho`, one of `mu` and `nu`; optional `eps` (roughness, default 0), `L` (distributed losses), `K` (sum of the local loss coefficients), `dz` (outlet height minus inlet height), `p1` (upstream pressure) | `A`, `v`, `Q`, `Re`, `regime` (`laminar`, `transitional`, `turbulent`), `relative_roughness`, `f`, `dp_friction`, `h_friction`, `dp_local`, `h_local`, `dp_total`, `H_pump`, `P_hydraulic`, `p2` (those that can be calculated) |
| `aero_hydro_force` | `rho`, `A`; `v` (forces) and/or `m` (terminal fall velocity, needs `Cd`); optional `Cd`, `Cl`, one of `T` (air) and `c` (speed of sound) | `q`, `F_D`, `P_drag`, `F_L`, `c_sound`, `Mach`, `v_terminal` |
| `heat_transfer` | `mode` plus the keys of the mode: `wall` (`layers` = list of `[thickness m, conductivity W/(m K)]`, `A`, `T1`, `T2`, optional `h_in`, `h_out`); `cylinder` (`r1`, `r2`, `k`, `L`, `T1`, `T2`, optional `h_in`, `h_out`); `convection` (`h`, `A`, `T1`, `T2`); `radiation` (`emissivity`, `A`, `T1`, `T2`); `lmtd` (`flow` = `counter` or `parallel`, `Th_in`, `Th_out`, `Tc_in`, `Tc_out`, `U`, one of `Q` and `A`) | `wall`: `R_total`, `U`, `Q`, `q`, `T_interfaces`; `cylinder`: `R_total`, `Q`, `Q_per_m`; `convection`: `R_total`, `Q`, `q`; `radiation`: `Q`, `q`; `lmtd`: `LMTD`, `Q`, `A_required` (with `Q`) or `A`, `C_hot`, `C_cold` |
| `heatsink_thermal` | `P`, `T_a`, `R_jc`; optional `R_cs` (default 0), `R_sa`, `T_j_max` (at least one of `R_sa` and `T_j_max` is needed) | `R_total`, `T_j`, `T_j_C`, `T_case`, `T_case_C`, `T_sink`, `T_sink_C`; with `R_sa` and `T_j_max` also `margin_K`; without `R_sa` also `R_sa_required` |

Area D:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `circuit_ac_dc` | `mode` plus the keys of the mode: `ohm` (2 of `V`, `I`, `R`, `P`); `resistors` (`values` = list in ohm, or `conductances` = list in S since 4.30.0, `connection` = `series` or `parallel`); `inductors` (`values` = list in H, `connection`, optional `M` in H for 2 coupled coils, negative for opposing windings, D114); `divider` (`Vin`, `R1`, `R2`); `ac_single` and `ac_three` (`V`, one of `I` and `P`, one of `cos_phi` and `phi_deg`); `cable_drop` (`phases` = `single` or `three`, `I`, `L`, `A_section`, one of `material` = `copper` and `rho`, optional `cos_phi` default 1, `V`) | `ohm`: `V`, `I`, `R`, `P`; `resistors`: `R_eq`, `G_eq`; `inductors`: `L_eq`, with `M` `k_coupling`; `divider`: `Vout`, `I`; `ac_*`: `V`, `I`, `S`, `P`, `Q`, `cos_phi`, `phi_deg`; `cable_drop`: `rho`, `R_conductor`, `dV`, `P_loss`, `dV_pct` (with `V`) |
| `rlc_filter` | `type` (`rc_lowpass`, `rc_highpass`, `rl_lowpass`, `rl_highpass`, `rlc_bandpass`), `R` with `C` and/or `L` depending on the type; optional `f` | `fc` (RC and RL) or `f0`, `Q`, `bandwidth`, `zeta` (RLC); with `f` also `gain`, `gain_dB`, `phase_deg` |
| `foc_clarke_park` | `mode` (`forward`: `ia`, `ib`, `ic` optional = `-ia - ib`; `inverse`: `d`, `q`, `zero` default 0), `theta_deg`; optional `scaling` (`amplitude` default, `power`) | `forward`: `alpha`, `beta`, `zero`, `d`, `q`; `inverse`: `alpha`, `beta`, `a`, `b`, `c` |
| `control_system` | `mode` plus the keys of the mode: `second_order` (`zeta` > 0, `wn`); `margins` (`num`, `den` = coefficients of the polynomials in s from the highest degree, open loop); `pid_zn` (`method` = `ultimate` with `Ku`, `Tu` or `step` with `K`, `L`, `T`; `controller` = `P`, `PI`, `PID` default) | `second_order`: `wd`, `Mp_pct`, `tp`, `ts_2pct`, `ts_2pct_approx`, `tr_10_90`; `margins`: `wc_gain`, `phase_margin_deg`, `wc_phase`, `gain_margin_dB` (`null` if not defined); `pid_zn`: `Kp`, `Ti`, `Td`, `Ki`, `Kd` |
| `optics_acoustics` | `mode` plus the keys of the mode: `snell` (`n1`, `n2`, `theta1_deg`); `thin_lens` (2 of `f`, `d_o`, `d_i`); `db` (`kind` = `power` or `amplitude`, one of `ratio` and `dB`); `spl` (one of `p` and `SPL_dB`); `sum_levels` (`levels` = list in dB); `inverse_square` (`L1`, `r1`, `r2`); `wave` (`f`, `v`) | `snell`: `theta2_deg` (`null` in total reflection), `total_internal_reflection`, `critical_angle_deg`; `thin_lens`: `f`, `d_o`, `d_i`, `magnification`; `db`: `dB` or `ratio`; `spl`: `SPL_dB` or `p`; `sum_levels`: `L_total_dB`; `inverse_square`: `L2_dB`; `wave`: `wavelength`, `period` |

Area E (fluids, D43):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `hydrostatics` | `mode` plus the keys of the mode: `pressure` (`rho`, `h` depth; optional `p0` pressure at the free surface, default 0, and `g`); `buoyancy` (`rho` of the fluid, `V` volume of the body; optional `m` mass of the body and `g`); `plane_wall` (`rho`; `shape` = `rectangle` with `b` width and `L` length along the wall, or `circle` with `D`; `theta_deg` angle between wall and free surface, 90 = vertical wall; optional `y_top` distance of the top edge from the free surface measured along the wall, default 0, and `g`) | `pressure`: `p_hydro`, `p`; `buoyancy`: `F_b` (body fully submerged), with `m` also `W`, `F_net`, `rho_body`, `floats`, `submerged_fraction`; `plane_wall`: `A`, `I_xc`, `y_c`, `h_c`, `F`, `y_cp`, `h_cp`, `cp_offset` |
| `pump_system` | `mode` plus the keys of the mode: `power` (`Q`, `rho`, one of `H` and `dp`; optional `eta`, default 1, `n` and `g`); `affinity` (`n1`, `n2`, at least one of `Q1`, `H1`, `P1`; optional `D1` and `D2`, default equal, `rho1` and `rho2`, default equal); `npsh` (`p_s` absolute pressure at the free surface, `p_v` vapour pressure of the liquid, `rho`, `z_s` height of the free surface above the pump axis, negative if the pump draws from below; optional `h_loss` losses of the suction pipe, `NPSH_r` and `g`); `cylinder` (`D` bore, `p`; optional `d` rod, `Q` flow rate, `eta` efficiency, default 1) | `power`: `H`, `dp`, `P_hydraulic`, `P_shaft`, `T_shaft` (with `n`); `affinity`: `Q2`, `H2`, `P2` (those given at point 1), `speed_ratio`, `diameter_ratio`; `npsh`: `NPSH_a`, `margin` (with `NPSH_r`); `cylinder`: `A_bore`, `F_push`, `v_out` (with `Q`), with `d` also `A_annulus`, `F_pull`, `v_in`, `area_ratio` |
| `open_channel` | `shape` (`rectangular` with `b`; `trapezoidal` with `b` bottom and `z` side slope, horizontal over vertical; `circular` with `D`, partially full pipe), `n` Manning coefficient, `S` bed slope; one of `y` depth and `Q` (gives the normal depth); optional `g` | `y`, `A`, `P_wet`, `R_h`, `T_top`, `v`, `Q`, `Fr`, `regime` (`subcritical`, `critical`, `supercritical`), `y_critical`; `circular` also `Q_max` and `y_Q_max` |
| `flow_meter` | `type` plus the keys of the type: `orifice`, `nozzle`, `venturi` (`D` pipe, `d` orifice or throat, `Cd`, `rho`, one of `dp` and `Q`; optional `eps` expansibility, default 1 for liquids); `weir_rect` (`b`, `Cd`, one of `h` head and `Q`; optional `g`); `weir_v` (`theta_deg` opening, `Cd`, one of `h` and `Q`; optional `g`) | pipes: `beta`, `A_throat`, `Q`, `dp`, `v_throat`, `v_pipe`, `m_dot`; weirs: `Q`, `h` |
| `compressible_flow` | `mode` plus the keys of the mode, all with `gamma` (default 1.4): `isentropic` (`M`; optional `T0`, `p0`, `R` default air); `area_mach` (`A_ratio` = A/A* >= 1, `branch` = `subsonic` or `supersonic`; optional `T0`, `p0`, `R`); `normal_shock` (`M1` > 1); `choked` (`A` throat area, `p0`, `T0`; optional `R`) | `isentropic` and `area_mach`: `M`, `T_T0`, `p_p0`, `rho_rho0`, `A_Astar`; with M >= 1 `mach_angle_deg` = asin(1/M) (half-angle of the Mach cone, D116); with `T0` also `T`, `a`, `V`; with `p0` also `p`; with `p0` and `T0` also `rho`, `mass_flux`; `normal_shock`: `M2`, `p2_p1`, `T2_T1`, `rho2_rho1`, `p02_p01`; `choked`: `m_dot`, `p_star`, `T_star`, `V_star` |

Area F (thermodynamics, D43):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `ideal_gas` | `mode` plus the keys of the mode: `state` (three of `p`, `V`, `T` and the amount of gas, `m` or `n_mol`; optional `R` gas constant, default air, or `M_molar`); `process` (`process` = `isothermal`, `isobaric`, `isochoric`, `isentropic`, `polytropic` with `n_poly`; `p1`, `T1`, one of `V1` and `m`; one of `p2`, `V2`, `T2`; optional `gamma`, default 1.4, and `R`) | `state`: `p`, `V`, `T`, `m`, `n_mol`, `rho`, `R`, `M_molar`; `process`: `m`, `p1`, `V1`, `T1`, `p2`, `V2`, `T2`, `W` (work done by the gas), `Q` (heat received by the gas), `dU`, `dH`, `dS`, `n_poly` |
| `thermo_cycle` | `cycle` plus the keys of the cycle, all with `gamma` (default 1.4) and `R` (default air): `carnot` (`T_hot`, `T_cold`); `otto` (`r` compression ratio; optional `T1` with one of `T3` and `q_in`, and `p1`); `diesel` (`r`, `rc` cut-off ratio; optional `T1` and `p1`); `brayton` (`rp` pressure ratio; optional `T1` with `T3`, `eta_c` and `eta_t` isentropic efficiencies, default 1, and `p1`) | `efficiency`; `carnot` also `COP_refrigerator`, `COP_heat_pump`; with the temperatures: `T` (list of states 1-4), `q_in`, `q_out`, `w_net`, `efficiency_carnot`; with `p1` also `p` (list) and `mep` (Otto, Diesel); `brayton` also `back_work_ratio` |
| `calorimetry` | `mode` plus the keys of the mode: `sensible` (`m`, `c`, one of `dT` and the pair `T1`, `T2`); `latent` (`m`, `L`); `mixture` (`bodies` = list of at least 2 objects `{"m": ..., "c": ..., "T": ...}`) | `sensible`: `Q`, `dT`; `latent`: `Q`; `mixture`: `T_eq`, `T_eq_C`, `Q` (list: heat received by each body, negative if it gives it up) |

Operations with data tables (D44):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `fatigue_life` | `mode` plus the keys of the mode: `endurance` (`Sut`; `surface` = `ground`, `machined`, `hot_rolled`, `as_forged`; `load` = `bending` default, `axial`, `torsion`; for bending and torsion `d` between 2.79 and 51 mm or `kb`; optional `reliability` in % among 50, 90, 95, 99, 99.9, 99.99 (default 50), `kd` and `kf` (default 1), `Se_prime`); `mean_stress` (`sigma_a`, `sigma_m`, `Se`, `Sut`; optional `Sy` for Soderberg); `sn_life` (`sigma_a`, `Sut`, `Se`, `f` fraction of `Sut` at 1000 cycles); `ec3` (`delta_sigma` with `delta_sigma_C` for normal stresses, or `delta_tau` with `delta_tau_C` for shear; optional `gamma_Ff` and `gamma_Mf`, default 1); `miner` (`blocks` = list of `[n_i, N_i]`) | `endurance`: `Se_prime`, `ka`, `kb`, `kc`, `kd`, `ke`, `kf`, `Se`; `mean_stress`: `n_goodman`, `n_gerber`, `n_soderberg` (with `Sy`), `sigma_ar_goodman`; `sn_life`: `a`, `b`, `N` (`null` = infinite life); `ec3`: `N` (`null` = below the cut-off limit), `delta_sigma_D` and `delta_sigma_L`, or `delta_tau_L`; `miner`: `D`, `remaining`, `ok` |
| `bolt_joint` | `size` (text `"M12"`: ISO 262 coarse pitch, from M1 to M64) or `d` with `P`; `grade` as text (`"4.6"`, `"4.8"`, `"5.6"`, `"5.8"`, `"6.8"`, `"8.8"`, `"10.9"`, `"12.9"`); optional `Fv` (shear) and `Ft` (tension) per bolt, `shear_planes` (default 1), `threads_in_shear` (`true`), `countersunk` (`false`), `gamma_M2` (1.25), `K` tightening factor, `mu_thread` with `mu_head` and `D_km` (VDI 2230 torque), `mu_slip` with `ks` (1) and `gamma_M3` (1.25) | `d`, `P`, `d2`, `d3`, `As`, `A`, `fyb`, `fub`, `Fv_Rd`, `Ft_Rd`, `Fp_C`; with `K` also `T_K`; with the friction coefficients also `T_vdi`; with `mu_slip` also `Fs_Rd`; with the loads `util_shear`, `util_tension`, `util_combined`, `ok` |
| `weld_fillet` | `a` throat or `z` leg of the equal-leg weld; `steel` (`S235`, `S275`, `S355`, `S420`, `S460`) with optional `t`, or `fu` with `beta_w`; optional `gamma_M2` (1.25); for the check `F` with `L` (simplified method) or `sigma_perp`, `tau_perp`, `tau_par` (directional method) | `a`, `fu`, `beta_w`, `fvw_d`, `Fw_Rd` (resistance per metre of weld); with `L` also `F_Rd`; simplified `util`; directional `sigma_eq`, `limit_eq`, `limit_perp`, `util_eq`, `util_perp`; with a check `ok` |
| `material_lookup` | `material` (`S235`, `S275`, `S355`, `C45+N`, `C45+QT`, `AISI304`, `Al6061-T6`, `Ti6Al4V`, `Cu`, `C25/30`, `C24`, `PLA`, `ABS`); optional `t` thickness or diameter (steels) | `material`, `properties` (values in SI; a range is `[min, max]`; `null` = not documented), `source` (URL of the source of each property), `note` |

Modes added by D45 to three existing operations (JSON schemas unchanged):

| Operation and mode | Keys of `params` | Keys of `result` |
|---|---|---|
| `kinematics_dynamics`, `collision` | `m1`, `v1`; optional `m2` (without `m2` the collision is against a fixed wall or one moving at `v2`), `v2` (default 0), `e` coefficient of restitution between 0 and 1 (default 1) | `v1_after`, `v2_after`, `J` (impulse on body 1), `KE_before`, `KE_after`, `KE_lost` (the energies only with `m2`) |
| `kinematics_dynamics`, `orbit` | `mu` (G M) or `M`; then `r` (circular orbit, optional `r_target` for the Hohmann transfer) or `r_p` with `r_a` (ellipse) | circular: `v_circular`, `v_escape`, `period`, `energy`; with `r_target`: `dv1`, `dv2`, `dv_total`, `t_transfer`; ellipse: `a`, `eccentricity`, `v_p`, `v_a`, `h`, `period`, `energy` |
| `kinematics_dynamics`, `gyroscope` | `I_m` (moment of inertia about the spin axis), `omega`; one of `T` (torque), `Omega_p` (precession speed) and the pair `m` with `r` (weight with arm, optional `g`) | `L`, `T`, `Omega_p`, `precession_period` |
| `kinematics_dynamics`, `flywheel` | `omega_max` with `omega_min` and the flywheel (`I_m`, or `shape` = `disk` or `ring` with `m` and `R`); or the design with `dE`, `omega_mean`, `Cs` | `I_m`, `E_max`, `E_min`, `dE`, `omega_mean`, `Cs`; design: `I_required` |
| `optics_acoustics`, `doppler` | `f`, `c` wave speed; optional `v_source` (positive towards the observer) and `v_observer` (positive towards the source), default 0 | `f_observed`, `ratio` |
| `optics_acoustics`, `string` | `L`, `T` tension, `mu` mass per metre; optional `n` harmonic (default 1) | `v`, `f_n`, `wavelength` |
| `optics_acoustics`, `pipe` | `L`, `c`, `ends` = `open_open` or `open_closed`; optional `n` (default 1) | `f_n`, `wavelength` |
| `optics_acoustics`, `intensity` | `W` sound power, `r`; optional `Q_dir` directivity (default 1), `rho` with `c` | `I`, `L_I_dB`, `L_W_dB`; with `rho` and `c` also `Z`, `p_rms`, `SPL_dB` |
| `circuit_ac_dc`, `impedance` | `f`, `elements` = list of objects `{"type": "R"/"L"/"C", "value": ...}`, `connection` (`series`, `parallel`); optional `V` (rms value) | `Z_re`, `Z_im`, `Z_abs`, `phase_deg`, `X` (reactance of each element); with `V` also `I`, `P`, `Q`, `S`, `cos_phi` |
| `circuit_ac_dc`, `transient` | `circuit` = `RC` (`R`, `C`), `RL` (`R`, `L`), `RLC` (`R`, `L`, `C`, in series); `V` step; optional `kind` = `charge` (default) or `discharge` for RC and RL, `t` | `tau` (RC, RL) or `alpha`, `omega0`, `zeta`, `regime`, `omega_d` (RLC); with `t` the value at that instant: `v_C` (RC, RLC), `i` (RL, RLC) |

D46 operations (strength of materials without tables, spec 3.14.0):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `thermal_stress` | `mode` = `free`, `bar`, `plate`; `alpha` (coefficient of linear expansion); `dT` or `T1` with `T2`. `free`: optional `L`. `bar`: `E`; optional `A`, `L`, `gap` (total gap between the bar and two rigid walls, needs `L`). `plate`: `E`, `nu` | `dT`, `epsilon_th`; `free`: `dL` (with `L`); `bar`: `sigma`, `F` (with `A`), `delta_free` (with `L`), `gap_closed` (with `gap`); `plate`: `sigma` |
| `contact_hertz` | `geometry` = `sphere` or `cylinder` (cylinders with parallel axes); `F`, `R1`; optional `R2` (positive convex, negative for a concave seat with `|R2| > R1`, absent for a plane); `E1`, `nu1`; optional `E2` with `nu2` (absent = same material); `cylinder`: `L` | `R`, `E_star`, `p0` (maximum pressure), `p_mean`, `tau_max_1`, `z_tau_max_1`, `tau_max_2`, `z_tau_max_2` (maximum shear stress below the surface and depth, with the `nu` of each body); `sphere`: `a` (contact radius), `d` (approach); `cylinder`: `b` (half-width) |
| `spring_helical` | compression spring of round wire: `d` (wire), `D` (mean diameter) or `D_o` (outer), `Na` (active coils), `G`; optional `F` or `deflection`, `ends` = `plain`, `plain_ground`, `squared`, `squared_ground`, `L0` (free length, needs `ends`), `rho` (wire density) | `D`, `C`, `k`, `K_W` (Wahl), `K_B` (Bergsträsser); with a load `F`, `deflection`, `tau` (with `K_B`), `tau_wahl`; with `ends` `Nt`, `L_solid`; with `L0` `F_solid`, `tau_solid`; with `rho` `m_active`, `f_n` |
| `interference_fit` | `d` (nominal diameter of the contact), `D_o` (outer of the hub), optional `d_i` (bore of the hollow shaft); `delta` **diametral** interference; `E_hub`, `nu_hub`; optional `E_shaft` with `nu_shaft` (absent = same material); optional `mu` with `L` (length of the contact), `alpha_hub` (shrink fit) with optional `clearance` (assembly clearance) | `p` (contact pressure), `sigma_t_hub`, `sigma_r_hub`, `sigma_vm_hub`, `sigma_t_shaft`, `sigma_r_shaft`; with `d_i` `sigma_t_shaft_inner`; with `mu` and `L` `F_axial`, `T`; with `alpha_hub` `dT_assembly` |
| `strain_analysis` | `mode` = `transform`: `ex`, `ey`, `gxy` (engineering shear strain), optional `theta_deg`; `mode` = `rosette`: `ea`, `eb`, `ec` with `rosette` = `rectangular` (0/45/90 degrees) or `delta` (0/60/120 degrees) or `angles_deg` (any 3 angles). Optional `E` with `nu` for the stresses | `e1`, `e2`, `gamma_max`, `theta_p_deg`; `rosette`: also `ex`, `ey`, `gxy`; with `theta_deg` `ex_theta`, `ey_theta`, `gxy_theta`; with `E` and `nu` `sigma1`, `sigma2`, `tau_max`, `e3` |

D47 operations (basic sciences, spec 3.15.0):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `physical_constant` | `name` (CODATA name or short symbol, as `const()` of `math_eval`) or `search` (text searched in the names) | with `name`: `name`, `symbol`, `value`, `value_text` (decimal notation), `unit`, `uncertainty` (standard uncertainty), `relative_uncertainty`, `exact`, `codata` (edition), `source`; with `search`: `matches` (at most 25 names), `count` |

D48 operations (chemistry, spec 3.16.0). Concentrations in **mol/L** (`M`, `mmol/L`, `umol/L`,
`mol/m3` accepted), volumes in m3 in the result:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `molar_mass` | `formula` (e.g. `Ca(OH)2`, `K4[Fe(CN)6]`, `CuSO4·5H2O`; hydrates with `·`, `*`, `.`); optional `m` or `n` | `formula`, `elements` (atoms per element), `M` (kg/mol), `M_g_mol`, `M_uncertainty_g_mol`, `mass_fraction`; with `m` `n`, with `n` `m` |
| `reaction_stoich` | `reaction` (text with `->`, `→`, `=`, `<=>` or `⇌`, species separated by `+`, written coefficients ignored); optional `amounts` = object `{"species": amount}` on the reactants: number in mol, `[value, "g"]` (mass) or `[value, "mmol"]` | `reactants`, `products`, `species`, `coefficients` (smallest integers), `balanced`, `M_g_mol`; with `amounts` `limiting`, `extent`, `n_reacted`, `mass_reacted`, `n_left` |
| `acid_base` | `mode` = `strong`: `kind` (`acid`, `base`), `c`; `weak`: `kind`, `c`, `Ka` or `pKa` (acid), `Kb` or `pKb` (base); `buffer`: `c_acid`, `c_base`, `Ka` or `pKa`. Optional `Kw` (default 1.0e-14 at 25 degrees C, with a warning) | `pH`, `pOH`, `H`, `OH`; `strong` and `weak`: `pH_approx`; `weak`: `alpha` (degree of dissociation); `buffer`: `pH_henderson` |
| `solution_prep` | `mode` = `dilution`: three of `c1`, `V1`, `c2`, `V2`; `molarity`: `V` with `c` or with the amount (`n`, or `m` with `formula` or `M`) | `dilution`: the missing quantity and `n`; `molarity`: `c`, `n`; with the molar mass also `m`, `M` |
| `reaction_kinetics` | `mode` = `arrhenius`: `A`, `Ea`, `T` or `k1`, `T1`, `k2`, `T2` or `k1`, `T1`, `Ea`, `T2`; `integrated`: `order` (0, 1, 2), `k`, `c0`, and `t` or `c` | `arrhenius`: `k`, or `Ea` with `A`, or `k2` with `A`; `integrated`: `c`, `t`, `t_half` |
| `electrochemistry` | `mode` = `nernst`: `E0`, `n`, `Q`, optional `T`; `electrolysis`: `charge` or `I` with `t`, `n` (electrons per ion), and `formula` or `M`; `gibbs`: `n` and one of `E`, `dG`, `K`, optional `T` (default 298.15 K); `ionic_strength` (D116): `ions` = list of `[z, c]`, z the charge number (nonzero integer), c the concentration (mol/L, D48), at most 100 ions | `nernst`: `E`, `slope_per_decade`, `T`; `electrolysis`: `charge`, `n_mol`, `m`; `gibbs`: `E`, `dG`, `K`, `lnK`, `T`; `ionic_strength`: `ionic_strength` = 1/2 sum c z^2, `charge_sum` = sum z c (a warning when it is not zero) |


D49 operations (nuclear and modern physics, special relativity, spec 3.17.0). Nuclides written
as `"U-235"`, `"235U"`, `"Tc-99m"`, `"alpha"`, `"p"`, `"n"`, `"d"`, `"t"`:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `nuclide_data` | `nuclide`, or `Z` (>= 1) with `N` (>= 0) since 4.31.0 (a nucleus outside the table gives only the liquid-drop outputs); optional `r0` (length, default 1.2 fm) and `semf` (object with some of `a_V`, `a_S`, `a_C`, `a_A`, `a_P` in MeV and `k_P`, D115) | `nuclide`, `Z`, `N`, `A`, `symbol`, `isomer`, `mass_excess_keV`, `mass_excess_unc_keV`, `estimated`, `atomic_mass_u`, `atomic_mass_text`, `atomic_mass_unc_u`, `atomic_mass_kg`, `nuclear_mass_MeV`, `binding_energy_MeV`, `binding_per_nucleon_MeV`, `excitation_keV`, `stable`, `half_life_s`, `half_life_text`, `spin_parity`, `decay_modes`, `abundance_percent`, `source`; if unstable `decay_constant`, `mean_life_s`; liquid drop (D115): `r0_fm`, `radius_fm`, `semf_volume_MeV`, `semf_surface_MeV`, `semf_coulomb_MeV`, `semf_asymmetry_MeV`, `semf_pairing_MeV`, `semf_binding_MeV`, `semf_binding_per_nucleon_MeV`, and for a nucleus of the table `semf_minus_ame_MeV`, `semf_error_percent` |
| `radioactive_decay` | `mode` = `law`: one of `nuclide`, `T_half`, `lambda`, `tau`; `t` or `fraction` (N/N0); optional one of `N0`, `A0`, `m0` (with `m0` the nuclide or `M`). `activity`: as above for the time; one of `m`, `N`, `A`; optional `M`. `chain`: `parent` or `T_half1`, `daughter` or `T_half2`, `N1_0` or `A1_0`, `t`; optional `N2_0`, `branching` | `law`: `lambda`, `T_half`, `tau`, `t`, `fraction`, `decayed_fraction`, `half_lives`; with the amount `N0`, `N`, `A0`, `A` (and `m0`, `m`). `activity`: `N`, `A`, `A_Ci`; with the molar mass `m`, `specific_activity`, `M`. `chain`: `lambda1`, `lambda2`, `N1`, `N2`, `A1`, `A2`, `activity_ratio`, `equilibrium` (`secular`, `transient`, `none`), `equilibrium_ratio`, `t_max_daughter` |
| `nuclear_reaction` | `reaction` (text with `->`; coefficients like `3 n`; leptons `e-`, `e+`, `nu`, `anti-nu`, `gamma`); optional `projectile` (for the threshold) | `reaction`, `Q_MeV`, `Q_keV`, `Q_J`, `Q_unc_keV`, `mass_defect_u`, `exothermic`; with Q > 0 `energy_per_kg_reactants_J`; with Q < 0 and two reactants `T_threshold_MeV`, `T_threshold_classical_MeV`; two-body decay `T_products_MeV` |
| `modern_physics` | `mode` = `photon`: one of `wavelength`, `frequency`, `energy`. `photoelectric`: `work_function` or `stopping_voltage`, and the light (`wavelength`, `frequency`, `photon_energy`). `compton`: `wavelength` or `energy`, `angle_deg`, optional `particle`. `de_broglie`: `particle` or `m` (with `charge`), one of `v`, `kinetic_energy`, `p`, `voltage`. `hydrogen_like`: optional `Z`, `nuclide` (reduced mass); `n`, or `n1` and `n2`, or `n1` and `wavelength`. `blackbody`: `T`, optional `wavelength`, `wavelength1` with `wavelength2`, `emissivity`, `area`. `uncertainty`: one of `dx`, `dp`, `dE`, `dt`, optional mass. `cherenkov` (D116): `n` (refractive index, > 1) and one of `beta`, `v`, `kinetic_energy`, `p` (the last two with `particle` or `m`; with `beta` or `v` the mass is optional) | `photon`: `wavelength`, `frequency`, `energy_J`, `energy_eV`, `momentum`, `wavenumber`. `photoelectric`: `work_function_eV`, `f_cutoff`, `wavelength_cutoff`; with the light `photon_energy_eV`, `emits`, `K_max_eV`, `stopping_voltage`. `compton`: `wavelength`, `wavelength_scattered`, `shift`, `max_shift`, `compton_wavelength`, `energy_eV`, `energy_scattered_eV`, `electron_kinetic_eV`, `recoil_angle_deg`. `de_broglie`: `wavelength`, `wavelength_classical`, `p`, `p_MeV_c`, `v`, `beta`, `gamma`, `kinetic_energy_eV`. `hydrogen_like`: `Z`, `reduced_mass_factor` and `E_n_eV`, `ionization_energy_eV`, `r_n`, `v_n`, or `n_lower`, `n_upper`, `E_lower_eV`, `E_upper_eV`, `delta_E_eV`, `wavelength`, `frequency`, `series`, or `photon_energy_eV`, `ionizes`, `n2_exact`, `n2`, `E_n2_eV` (or `ejected_kinetic_eV`). `blackbody`: `wavelength_max`, `frequency_max`, `exitance`; `power`, `spectral_radiance`, `spectral_exitance`, `band_fraction`, `band_exitance`. `uncertainty`: `dp_min` or `dx_min` (with the mass `dv_min`), `dt_min`, `dE_min_J`, `dE_min_eV`. `angular_momentum` (D99, params `l` integer, `s` integer or half-integer, default 1/2, at most 1000; optional `n`, `j`, `B`): `L`, `S`, `m_l`, `m_s`, `L_z`, `S_z`, `j_values`, `J`, `m_j`, `g_J` (null for j = 0), `mu_L`, `mu_l_z`, `mu_S`, `mu_s_z` (and `l_values` with `n`; `U_l`, `U_s`, `zeeman`, `zeeman_eV` with `B`). `cherenkov`: `beta`, `v`, `gamma`, `emits`, `theta_deg` (null below the threshold, with a warning), `theta_max_deg`, `beta_threshold`, `v_threshold`, `gamma_threshold`, with the mass `kinetic_energy_eV`, `kinetic_threshold_eV` |
| `special_relativity` | `mode` = `kinematics`: one of `v`, `beta`, `gamma`, `kinetic_energy`, `p`, `total_energy`; `particle` or `m` (needed with the energies); optional `proper_time`, `proper_length`. `velocity_addition`: `u` or `u_beta`, `v` or `v_beta` (signed). `doppler`: `f` or `wavelength` with `beta` or `v` (positive if the source recedes), or `z`, or source and observed; with `beta` or `v` and the source, optional `angle_deg` (0 to 180) with `angle_frame` = `receiver` or `source` (D119): the angle between the velocity of the source relative to the receiver and the line of sight from the receiver to the source (0 moving away, 90 transverse, 180 approaching), measured in that frame; f_r = f_s / (gamma (1 + beta cos theta_r)) = gamma (1 - beta cos theta_s) f_s, the other angle from the aberration cos theta_r = (cos theta_s - beta) / (1 - beta cos theta_s) (page "Relativistic Doppler effect", section "Motion in an arbitrary direction"). `lorentz`: `x`, `t`, `v` or `beta`. `mass_energy`: `m` or `particle`, or `energy` | `kinematics`: `beta`, `v`, `gamma`; with the mass `E0_J`, `E0_MeV`, `E_J`, `E_MeV`, `K_J`, `K_MeV`, `K_classical_J`, `p`, `p_MeV_c`; `time`, `length`. `velocity_addition`: `beta`, `v`, `beta_classical`. `doppler`: `beta`, `z`, `receding`, `f_observed` or `wavelength_observed` (or `v`); with the angle also `gamma`, `angle_receiver_deg`, `angle_source_deg`, and `receding` is v cos theta_r > 0. `lorentz`: `gamma`, `x_prime`, `t_prime`, `interval_s2`, `interval_type`. `mass_energy`: `m`, `m_u`, `energy_J`, `energy_MeV`, `energy_kWh` |

Particle names accepted by `particle`, `nuclide` and `reaction`: only the English ones (`electron`, `positron`, `proton`, `neutron`, `deuteron`, `triton`, `muon`); the Italian aliases were removed (D61).

D50 operations (water and steam with IAPWS-IF97, spec 3.18.0). Pressures in Pa or
`[value, "MPa"]`, `"bar"`, `"kPa"`; temperatures in K or `[value, "C"]`; `h` in J/kg or
`"kJ/kg"`, `s` in J/(kg K) or `"kJ/(kg*K)"`, `v` in m3/kg or `"L/kg"`, `rho` in kg/m3. The `phase` text is one of: `compressed liquid`, `superheated vapour`, `high-temperature vapour`, `liquid-vapour mixture`, `supercritical fluid`:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `water_steam` | `mode` = `state`: two quantities among the pairs (`p`, `T`), (`p`, `x`), (`T`, `x`), (`p`, `h`), (`p`, `s`), (`p`, `v`), (`T`, `v`); `rho` instead of `v`. `saturation`: one of `p` and `T`. `rankine`: `p_high`, `p_low`; optional `T_high` (without it: saturated steam), `eta_turbine` and `eta_pump` (default 1), `p_reheat` with `T_reheat`, one of `P_net` and `m_dot` | `state`: `region`, `phase`, `p`, `p_bar`, `T`, `T_C`, `v`, `rho`, `h`, `u`, `s`; in a single phase also `cp`, `cv`, `w` (speed of sound); in a mixture `x`. `saturation`: `T_sat`, `T_C`, `p_sat`, `p_bar`, `v_f`, `v_g`, `rho_f`, `rho_g`, `h_f`, `h_g`, `h_fg`, `u_f`, `u_g`, `s_f`, `s_g`, `s_fg`, `cp_f`, `cp_g`. `rankine`: `w_turbine`, `w_pump`, `w_net`, `q_in`, `q_out`, `efficiency`, `efficiency_carnot`, `back_work_ratio`, `x_turbine_exit`, `T_states`, `p_states`, `h_states`, `s_states`, `x_states`; with `P_net` or `m_dot` also `m_dot`, `P_net`, `Q_in`, `Q_out` |

D51 operations (psychrometrics of humid air, spec 3.19.0). Temperatures in K or
`[value, "C"]`; `RH` as a fraction (0.6) or `[60, "%"]`; `W` in kg/kg or `[10, "g/kg"]`;
pressure `p` (default 101,325 Pa) or `altitude` (ISO 2533 standard atmosphere):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `psychrometrics` | `mode` = `state`: `T` and one of `RH`, `W`, `T_wb`, `T_dp`, `h`. `mixing`: `T1` and `T2`, for each one of `RH`, `W`, `T_wb`, `T_dp`, `h` with the suffix 1 or 2 (`RH1`, `W1`, `T_wb1`, `T_dp1`, `h1`; `RH2`, `W2`, `T_wb2`, `T_dp2`, `h2`), dry air flow rates `m1` and `m2` or volume flow rates `V1` and `V2`. `heating_cooling`: state 1 as above, `T2`, optional `RH2` (dehumidifying coil) and `m` or `V1`. `evaporative_cooling`: state 1, optional `eta` (effectiveness, default 1) and `m` or `V1`. All modes: pressure `p` (default 101,325 Pa) or `altitude` in m (-500 to 11,000, ISO 2533 standard atmosphere), not both | `state`: `T`, `T_C`, `p`, `W`, `RH`, `T_dp`, `T_dp_C`, `T_wb`, `T_wb_C`, `h` (J/kg of dry air), `v` (m3/kg of dry air), `rho`, `p_w`, `p_ws`, `mu` (degree of saturation), `q` (specific humidity), `abs_humidity`. In the other modes the same keys with the suffix 1, 2 (and 3 for the mixture); `mixing`: `m_dry_air`; `heating_cooling`: `q_per_kg`, `condensate_per_kg`, with the flow rate `m_dry_air`, `Q`, `condensate`; `evaporative_cooling`: `water_added_per_kg`, with the flow rate `m_dry_air`, `water_added` |

D52 operations (convection coefficient from Nusselt correlations, spec 3.20.0).
Fluid properties given by the caller, at the film temperature: `k`, `Pr`, `nu` or `mu` and
`rho`; `beta` for natural convection (without `beta`, with `T_s` and `T_inf`: `1 / T_film`, ideal gas):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `convection_correlation` | `geometry` = `flat_plate` (`L`), `cylinder_crossflow`, `sphere_forced` (`D`), `pipe` (`D`, optional `L`, `bc` = `uniform_T` or `uniform_q` in the laminar case, `correlation` = `gnielinski`, `dittus_boelter` with `heating`, `sieder_tate` with `mu` and `mu_w`): one of `v` and `Re`. `vertical_plate` (`L`), `horizontal_plate` (`L` or `A` and `P`, `facing` = `up` or `down`), `horizontal_cylinder`, `sphere_natural` (`D`), `horizontal_enclosure` (`L` = distance): `Ra`, or `dT` or `T_s` and `T_inf` with the properties, optional `g`. Always `k`, `Pr`; the viscosity `nu` (m2/s), or `mu` (Pa s) with `rho` (kg/m3), where `Re` comes from `v` or `Gr` from the temperatures; optional `A` and `dT` (or `T_s`, `T_inf`) for the heat | `correlation`, `regime`, `Pr`, `Re` or `Gr` and `Ra`, `Nu`, `h`, `L_char`; `beta` if calculated; plate: `h_local_end`; pipe: `f_darcy` (Gnielinski), `viscosity_ratio` (Sieder-Tate); with the temperature difference `q_flux`, with `A` also `Q` |

D53 operations (heat exchangers with the e-NTU method, fins, lumped-parameter transient, spec 3.21.0).
`flow` = `parallel`, `counter`, `crossflow_unmixed`, `crossflow_mixed` (both mixed),
`crossflow_one_mixed` with `mixed` (`cmin` or `cmax` in the modes `effectiveness` and `ntu`; `hot` or `cold`
in the modes `rating` and `sizing`):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `heat_exchanger_ntu` | `mode` = `effectiveness` (`flow`, `NTU`, `Cr`), `ntu` (`flow`, `epsilon`, `Cr`), `rating` (`flow`, `Th_in`, `Tc_in`, capacities, `UA` or `U` and `A`), `sizing` (`flow`, `Th_in`, `Tc_in`, capacities, one of `Q`, `Th_out`, `Tc_out`, optional `U`). Capacity of each fluid: `C_h` (W/K) or `m_h` and `cp_h`; `C_c` or `m_c` and `cp_c`; `phase_change` = `hot` or `cold` for the fluid that changes phase (infinite capacity, Cr = 0). `flow` = `parallel`, `counter`, `crossflow_unmixed`, `crossflow_mixed` or `crossflow_one_mixed`; with `crossflow_one_mixed` the key `mixed` names the mixed fluid: `cmin` or `cmax` in `effectiveness` and `ntu`, `hot` or `cold` in `rating` and `sizing` | `epsilon`, `NTU`, `Cr`; `NTU_alt` (second root, both mixed); with the fluids: `C_h`, `C_c`, `C_min`, `C_max`, `UA`, `A`, `Q_max`, `Q`, `Th_out`, `Tc_out` |
| `fin_heat_transfer` | `tip` = `convective`, `adiabatic`, `fixed_T` (with `T_L`), `infinite` (without `L`); `shape` = `pin` (`D`), `rectangular` (`w`, `t`), `custom` (`P`, `A_c`); `L`, `h`, `k`, `T_b`, `T_inf`; optional `x` (temperature at that point), `n_fins` and `A_base` (array: `A_base` is the wall with the footprints of the fins) | `P`, `A_c`, `m`, `M`, `mL`, `Q_f`, `eps_f`, `A_f`, `eta_f`, `T_tip`, `T_x`; array: `A_t`, `Q_total`, `eta_o` |
| `lumped_transient` | `shape` = `custom` (default, `V` and `A`) or `sphere` (`D`); `rho`, `cp`, `h`, `T_0`, `T_inf`, one of `t` and `T`; optional `k` for the Biot number | `V`, `A`, `L_c`, `tau`, `Bi`, `t`, `T`, `theta_ratio`, `Q` (heat given up by the body, positive if it cools) |

D54 operations (radiation between grey diffuse surfaces, spec 3.22.0):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `radiation_exchange` | `mode` = `view_factor_2d` with `geometry` = `parallel_plates` (`w_i`, `w_j`, `L`), `inclined_plates` (`w`, `alpha_deg`), `perpendicular_plates` (`w_i`, `w_j`), `three_sided` (`w_i`, `w_j`, `w_k`); `two_surface` with `T1`, `T2`, `eps1`, `eps2` and `config` = `general` (`A1`, `A2`, `F12`), `enclosed` (`A1` inside `A2`, F12 = 1), `parallel_plates` (`A`, optional `n_shields` and `eps_shield`); `enclosure` with the lists `A`, `F` (N x N matrix), `eps`, `T` and `Q` (for each surface one is known and the other `null`) | `view_factor_2d`: `F_ij`, `F_ji`; `two_surface`: `Q` (from 1 to 2), `q1`, `R_total`, `F12`, `F21`, `T_shields`; `enclosure`: lists `J`, `G`, `Q`, `T` |

D55 and D56 operations (electromagnetism, spec 3.23.0 and 3.24.0). Quantities in SI; charges
also accept `mC`, `uC`, `nC`, `pC`; the B field also `mT`, `uT`, `nT`, `G`; vectors and positions are
lists of numbers in SI units:

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `electrostatics` | `mode` = `coulomb` (`q1`, `q2`, `r`, `eps_r`), `point_charges` (`charges` = list of `[q, x, y]` or `[q, x, y, z]`, `point`, optional `q` and `eps_r`), `capacitor` (`geometry` = `parallel_plate` with `A`, `d`; `coaxial` with `R_inner`, `R_outer`, `L`; `eccentric_cylinders` also with `d`; `parallel_wires` and `wire_wall` with `a`, `d`, `L`; `concentric_spheres`; `sphere` and `disc` with `R`; optional `eps_r` and one of `V` and `Q`), `combination` (`values`, `connection` = `series` or `parallel`), `dipole` (one of `p` [3] in C m and `q` with `d` [3] from -q to +q in m; optional `E` [3], a uniform field in V/m; optional `point` [3] with `center` [3], default the origin, and `eps_r`, D114) | `coulomb`: `k_e`, `F` (positive = repulsion), `E1`, `V1`, `U`; `point_charges`: `E`, `E_mag`, `V`, `U_system`, `F`, `F_mag`; `capacitor`: `C`, `Q`, `V`, `U`, `E` (plane); `combination`: `C_eq`; `dipole`: `p` [3], `p_magnitude`, with `E` `tau` [3], `tau_magnitude`, `U`, `angle_deg` (both vectors non-zero), with `point` `R_vector` [3], `R_magnitude`, `E_dipole` [3], `E_dipole_mag`, `V_dipole` |
| `magnetism` | `mode` = `wire` (`I`, `r`, optional `R_wire`), `loop` (`I`, `R`, optional `x`, `N`), `solenoid` (`N`, `I`, `L`, optional `R` and `z` for the finite solenoid, `mu_r`), `toroid` (`N`, `I`, `r`, `mu_r`), `force_wires` (`I1`, `I2`, `d`, optional `L`), `force_on_wire` (`I`, `L`, `B`, `angle_deg`), `lorentz` (`q`, `v`, optional `E`, `B`, `m`) | `B`, `H`, `n`; `F_per_L`, `F` (positive = attraction); `lorentz`: `F`, `F_mag`, with `m` and `B`: `v_perp`, `r_c`, `T_c`, `f_c` |
| `inductance` | `geometry` = `solenoid` (`N`, `A` or `D`, `L`, `mu_r`), `toroid` (`N`, `h`, `r_inner`, `r_outer`, `mu_r`), `coaxial` (`a`, `b`, `L`, `mu_r`), `straight_wire` (`L`, `r`, `hf`), `circular_loop` (`r`, `a`, `Y`), `rectangle` (`l1`, `l2`, `a`, `Y`), `parallel_wires` (`s`, `a`, `L`, `Y` or `hf`), `wheeler` (`N`, `D`, `L`); optional `I` | `L`; with `I`: `flux_linkage`, `W` |
| `electromagnetic_induction` | `mode` = `flux_change` (`N`, `dt`, and `dPhi` or `A` with `B1` and `B2`), `rotating_coil` (`N`, `A`, `B`, one of `omega` and `rpm`), `motional` (`B`, `L`, `v`) | `emf`, `dPhi`; `emf_peak`, `emf_rms`, `omega`, `f` |

D57 operations (linkages and epicyclic gear trains, spec 3.25.0):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `linkage` | `mode` = `grashof` (`a` input crank, `b` output, `g` frame, `h` coupler), `four_bar` (the 4 lengths, `theta2_deg`, `assembly` = 1 or -1, optional `omega2`), `slider_crank` (`r` crank, `l` connecting rod, `angle_deg` from top dead centre, optional one of `omega` and `rpm`), `quick_return` (one of `beta_deg` and `Q`) | `grashof`: `T1`, `T2`, `T3`, `S_plus_L`, `P_plus_Q`, `grashof`, `input`, `output`; `four_bar`: `A`, `B`, `theta3_deg`, `theta4_deg`, `transmission_angle_deg`, `omega3`, `omega4`; `slider_crank`: `x`, `dx_dA`, `d2x_dA2`, `omega`, `v`, `a`; `quick_return`: `Q`, `beta_deg` |
| `planetary_gear` | `mode` = `planetary` (`N_s`, `N_r`, two of `omega_s`, `omega_r`, `omega_c`), `differential` (two of `omega_L`, `omega_R`, `omega_c`); speeds in the same unit | the three speeds; `planetary`: also `N_p`, `omega_p` and the ratio with one member fixed (`ratio_s_to_c`, `ratio_r_to_c`, `ratio_s_to_r`) |

D58 operations (catenary cables and journal bearings, spec 3.26.0):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `cable_catenary` | `mode` = `span_length` (`w`, `H`, `L`, optional `v` height difference), `span_sag` (`w`, `H`, `sag`, supports at the same height), `span_tension` (`w`, `H`, `T0`) | `a`, `T0`, `L`, `sag`, `x_supports`, `y_supports` (heights above the vertex), `T_supports`, `T_max`, `angle_support_deg` |
| `journal_bearing` | `D` or `r`, `c` (radial clearance), `l`, `mu`, `N` (rev/s) or `rpm`, `W` or `P` | `r`, `N`, `omega`, `P`, `hersey`, `S`, `S_omega`, `f`, `T_friction`, `P_loss` |

D59 operations (trusses, spec 3.27.0):

| Operation | Keys of `params` | Keys of `result` |
|---|---|---|
| `truss` | `nodes` ([x, y] or [x, y, z] in m), `members` ([node i, node j], nodes numbered from 1), `supports` ([node, 1 or 0 for each restrained direction]), `loads` ([node, Fx, Fy(, Fz)] in N, optional), `E`, `A` (one value for all members or a list with one value per member) | `forces` (tension positive), `stresses`, `reactions` ([node, Rx, Ry(, Rz)], zero in the free directions), `displacements` (per node), `lengths`, `strain_energy`, `degree`, `determinacy` (`determinate` or `indeterminate`) |
| `frame` | `nodes` ([x, y] or [x, y, z] in m), `members` ([node i, node j], from 1), `supports` (2D [node, fixed_x, fixed_y, fixed_rz]; 3D [node, fixed_x, fixed_y, fixed_z, fixed_rx, fixed_ry, fixed_rz], 1 or 0), `loads` (2D [node, Fx, Fy, Mz]; 3D [node, Fx, Fy, Fz, Mx, My, Mz], N and N m), `member_loads` ([member, wx, wy(, wz)] uniform, N/m along the member, global axes), `settlements` ([node, dx, dy, rz] or [node, dx, dy, dz, rx, ry, rz]: movement given to a support, in a direction that it holds), `dT` (K, one or one for each member) with `alpha`, `E`, `A`; 2D `I`; 3D `Iy`, `Iz`, `J` and `G` or `nu`, `orientation` ([member, vx, vy, vz]: a vector in the local x-z plane, default global Z, global X for members along Z). E, A, I, Iy, Iz, J, G: one value or one per member | `displacements` (2D [ux, uy, rz]; 3D [ux, uy, uz, rx, ry, rz] per node, m and rad), `reactions` ([node, ...] zero in the free directions), `end_forces` (forces of the nodes on each member, local axes, i then j), `axial` ([N_i, N_j], tension positive), 2D `moment_max`; 3D `moment_max_y`, `moment_max_z`, `torsion`, `local_axes` ([x, y, z] per member); `lengths`, `strain_energy` (exact for uniform loads), `degree` (3 m + r - 3 n in 2D, 6 m + r - 6 n in 3D), `determinacy`. Rigid joints, Euler-Bernoulli members, first order; a mechanism is refused (D126) |

D60 operations (torsion of non-circular sections, spec 3.28.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `torsion_section` | `shape` = `circle` (`R` or `D`), `annulus` (`R_e`, `R_i` or `D_e`, `D_i`), `ellipse` (`p`, `q` semi-axes), `equilateral_triangle` (`a`), `rectangle` (`b`, `t`), `thin_open` (`walls` = [[length, thickness], ...]), `thin_closed` (`A_m`, `walls`); optional `T`, `G`, `L` | `J`, `W_t` (= T / tau_max), `beta` (rectangle), `tau_max`, `tau_walls`, `shear_flow` (closed), `GJ`, `k_t`, `twist_rate`, `theta`, `theta_deg` |

D64 operations (geometric and wave optics, spec 4.1.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `geometric_optics` | `mode` = `lensmaker` (`n`; `R1` or `C1` = 1/R1, `R2` or `C2`, 0 = flat face; optional `d` thickness default 0, `n_medium` default 1), `mirror` (exactly two of `f` or `R`, `d_o`, `d_i`), `refracting_surface` (`n1`, `n2`, `R`, one of `d_o` and `d_i`), `two_lenses` (`f1`, `f2`, optional `d` default 0) | `lensmaker`: `afocal`, `f`, `P` (= n_medium / f, dioptres), `BFD`, `FFD`, `H1`, `H2`; `mirror`: `f`, `R`, `d_o`, `d_i`, `magnification`, `real_image`, `upright`; `refracting_surface`: `P`, `f_object`, `f_image`, `d_o`, `d_i`, `magnification`; `two_lenses`: `afocal`, `f`, `P`, `BFD`, `FFD`, `angular_magnification` (afocal) |
| `wave_optics` | `mode` = `malus` (`I0`, `theta_deg`, optional `incident` = `polarized` default or `unpolarized`), `brewster` (`n1`, `n2`), `fresnel` (`n1`, `n2`, optional `theta_deg` default 0), `double_slit` (`wavelength`, `d`, optional `m` default 1, `L`), `single_slit` (`wavelength`, `a`, optional `m` default 1, `L`), `grating` (`wavelength`, `d` or `lines_per_mm`, optional `m` default 1, `theta_i_deg` default 0, `N` lines), `thin_film` (`n_film`, `n2`, `wavelength`, optional `n1` default 1, `theta_deg` default 0, `d`), `rayleigh` (`wavelength`, `D`, optional `L`) | `malus`: `I` (unit of `I0`), `ratio`; `brewster`: `theta_B_deg`, `theta_t_deg`, `R_s`, `R_p`; `fresnel`: `theta_t_deg` (`null` in total reflection), `R_s`, `R_p`, `T_s`, `T_p`, `R_unpolarized`, `T_unpolarized`, `total_internal_reflection`, `critical_angle_deg`; `double_slit`: `theta_deg`, `m_max`, with `L` also `y`, `y_small_angle`, `fringe_spacing`; `single_slit`: `theta_deg`, with `L` also `y`, `central_width`; `grating`: `theta_deg`, `d`, `m_min`, `m_max`, with `N` also `resolving_power`, `delta_lambda`; `thin_film`: `half_wave_shift`, `period`, `d_constructive`, `d_destructive` (thinnest film for a reflected maximum and minimum), with `d` also `opd`, `phase_difference_rad`, `reflection` (`constructive`, `destructive`, `partial`); `rayleigh`: `theta_rad`, `theta_deg`, `theta_arcsec`, with `L` also `x` |

Sign conventions of D64: light travels from left to right. Lenses and the refracting surface: a radius is
positive when its centre of curvature is further along the direction of the light (`R1 > 0`, `R2 < 0` is a
biconvex lens); `d_o > 0` real object on the left, `d_i > 0` real image on the right; `H1`, `H2` are measured
from the first and second vertex, positive to the right; `BFD` from the second vertex, `FFD` in front of the
first. Mirror: real is positive, `f = R/2 > 0` for a concave mirror, `d_o` and `d_i` positive in front of the
mirror. Grating: `sin(theta_i) + sin(theta_m) = m lambda / d`, so `m = 0` gives `theta_m = -theta_i`. Thin film:
`n1` incident medium, `n2` substrate, `theta_deg` angle of incidence in `n1`.

D65 operations (practical electronics, spec 4.2.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `electronics` | `mode` = `led_resistor` (`V_s`, `V_f`, `I`, optional `n` LEDs in series default 1, `V_switch` default 0), `opamp` (`config` = `inverting`: `R_in`, `R_f`; `non_inverting`: `R_g`, `R_f`; both with optional `V_in`, `A` open-loop gain, `GBW`; `summing`: `R_f`, `inputs` = [[V, R], ...]; `difference`: `R_1`, `R_f`, `R_2`, `R_g`, `V_1`, `V_2`; `integrator` and `differentiator`: `R`, `C`, optional `f`), `wheatstone` (`R_1`, `R_2` adjustable, `R_3`; optional `R_x` with `V_s` and `R_G`, or `V_G` with `V_s`), `timer_555` (`circuit` = `astable`: `R1`, `R2`, `C`; `monostable`: `R`, `C`), `thermistor` (`model` = `beta`: `R0`, `T0`, `B`; `steinhart_hart`: `a`, `b`, `c`; both with one of `T` and `R`; `fit`: `points` = 2 or 3 pairs [T in K, R in ohm]) | `led_resistor`: `R`, `V_R`, `P_R`, `P_led`, `efficiency`; `opamp`: `gain`, `R_input`, `noise_gain`, `V_out`, `gain_finite_A`, `V_out_finite_A`, `bandwidth` (inverting and non-inverting), `V_out` (summing), `V_out`, `gain_V1`, `gain_V2`, `common_mode_gain`, `balanced` (difference), `tau`, `f_unity`, `gain_magnitude`, `phase_deg` (integrator, differentiator); `wheatstone`: `R_x_balance`, `V_G` (node D relative to node B), `R_th`, `I_G`, `R_x`; `timer_555`: `t_high`, `t_low`, `period`, `f`, `duty` or `t_pulse`; `thermistor`: `R`, `T`, `T_C`, or `B`, `R0`, `T0` (2 points), `a`, `b`, `c` (3 points) |

D65 conventions: ideal op amp unless `A` is given; noise gain 1/beta = 1 + R_f/R_in (or R_f/R_g); bandwidth = GBW / noise gain
(one dominant pole). Wheatstone bridge with the names of the source: `R_x` unknown, `R_2` adjustable, node D between
`R_1` (top) and `R_2`, node B between `R_3` (top) and `R_x`; `V_G` with the galvanometer open; `I_G` from Thevenin.
Thermistor temperatures in K or [value, "C"]; `points` in K and ohm.

D66 and D67 operations (friction in simple machines, spec 4.3.0; electric machines, spec 4.4.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `friction` | `mode` = `inclined_plane` (`F_w` weight, `theta_deg` slope, `mu`; optional `push` = `parallel` default or `horizontal`), `leadscrew` (`F` load, `d_m` mean diameter, `l` lead, `mu`; optional `alpha_deg` half the thread angle default 0, `mu_c` with `d_c` collar), `rolling_resistance` (`N` normal force with `C_rr`, or with `b` lever arm and `r` wheel radius) | `inclined_plane`: `F_i_up`, `F_i_down` (< 0: a downhill push is needed), `MA_up`, `efficiency_up`, `angle_of_repose_deg`, `self_locking`; `leadscrew`: `T_raise`, `T_lower` (< 0: the load runs back), `lead_angle_deg`, `efficiency`, `self_locking`, with the collar `T_c`, `T_raise_total`; `rolling_resistance`: `F_r`, `C_rr` |
| `electric_machine` | `mode` = `transformer` (`calc` = `ratio` default: `N_p`, `N_s`, optional `V_p`, `I_p`, `Z_s`; `emf`: `f`, `N`, `A` core area, one of `B_peak` and `E_rms`), `dc_motor` (`V_m`, `R_m`, `k` motor constant in N*m/A = V*s/rad, optional `T_load`), `induction_motor` (`f`, `poles`, one of `s` and `n_rpm`; optional circuit per phase `V` line-to-line, `R_s`, `X_s`, `R_r`, `X_r`, `X_m`), `synchronous_machine` (`V`, `E` line-to-line, `X_s`, optional `delta_deg`; and/or `f`, `poles`) | `transformer`: `a` turns ratio, `V_s`, `I_s`, `Z_p`, or `E_rms`, `B_peak`; `dc_motor`: `omega_0`, `n_0_rpm`, `T_stall`, `I_stall`, `P_max`, `T_at_P_max`, with `T_load` also `I_a`, `E_b`, `omega`, `n_rpm`, `T`, `P_out`, `P_in`, `efficiency`; `induction_motor`: `n_s_rpm`, `omega_s`, `s`, `n_rpm`, `f_rotor`, with the circuit `I_stator`, `power_factor`, `P_in`, `P_ag`, `P_cu_rotor`, `P_mech`, `T`, `s_T_max`, `T_max`; `synchronous_machine`: `n_s_rpm`, `omega_s`, `P_max`, `P`, `T_max`, `T` |

D66 and D67 conventions: Coulomb friction against the motion, constant speed. The thread-angle formula of the
leadscrew neglects the effect of the lead angle on the thread angle (warning). Induction motor: star-connected,
per-phase circuit, `V` line-to-line; `poles` is the number of poles (even). Synchronous machine: `P = V E sin(delta) / X_s`
with line-to-line `V` and `E` (= 3 V_ph E_ph sin(delta) / X_s).

D68 and D69 operations (thin plates, spec 4.5.0; continuous beams, spec 4.6.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `plate_bending` | `shape` = `circle` (`a` radius) or `rectangle` (`a`, `b` sides); `support` = `clamped` or `simply_supported` (circle), `simply_supported` (rectangle); `h` thickness, `E`, `nu`, `q` uniform pressure | `D`, `w_max` (centre, along q), `M_max`, `sigma_max` (= 6 M / h^2), `sigma_max_at`; circle also `M_center`, `M_edge`; rectangle also `Mx_center`, `My_center`, `sigma_x_center`, `sigma_y_center` (moments per unit width) |
| `continuous_beam` | `spans` = list of `{L, w, P, EI}` (`w` uniform load per metre, `P` = [[force, a from the left end of the span], ...], loads positive downward), `EI` for the spans without their own; optional `settlements` (one per support, m, positive downward), `left` and `right` = `pinned` (default) or `fixed` | `M_supports` (sagging positive), `reactions` (upward positive), `M_span_max` and `x_span_max` (from the left end of each span), `M_max_abs` |

D68 and D69 conventions: Kirchhoff-Love thin plates (small deflection, warning when w_max > 0.2 h). Continuous beams:
Euler-Bernoulli, moments sagging positive; the settlement term uses the sign checked by the stiffness method,
opposite to the formula printed on the source page (see D69).

D70 operation (local losses at sudden changes of section, spec 4.7.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `local_loss` | `mode` = `sudden_expansion` or `sudden_contraction`: section 1 (`D1` or `A1`), section 2 (`D2` or `A2`), `Q` or `v1`, `rho`, optional `g`; expansion optional `xi` (loss coefficient, default 1); contraction optional `mu` (contraction coefficient, default Weisbach). `mode` = `borda_carnot`: `xi`, `v1`, `v2`, `rho`, optional `g` | `dE` (energy loss per unit volume, Pa), `dH` (head loss), `dp` = p1 - p2 and `dh` (horizontal pipe), `K_1` and `K_2` (loss coefficients referred to v1 and v2), `A1`, `A2`, `Q`, `v1`, `v2`, `xi`; contraction also `mu`, `A3`, `v3` (vena contracta) |

D70 conventions: Borda-Carnot loss Delta E = xi (rho / 2) (v1 - v2)^2, zero with a warning when v1 <= v2.
Weisbach contraction coefficient mu = 0.63 + 0.37 (A2/A1)^3 for a sharp edge. dp = Delta E + (rho / 2) (v2^2 - v1^2)
from the energy balance (no change of elevation).

D71 operation (stress concentration at holes in an infinite plate, spec 4.8.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `stress_concentration` | `mode` = `circular_hole`: `sigma_x` (far-field stress along x), optional `sigma_y`, `a` (hole radius), optional point `r` (>= a) and `theta_deg` (from x). `mode` = `elliptical_hole`: `sigma` (far-field stress), `a` (semi-axis perpendicular to the stress) and one of `b` (other semi-axis) or `rho` (radius of curvature at the end of a) | circular: `sigma_edge_max`, `theta_edge_max_deg`, `sigma_edge_min`, `theta_edge_min_deg`, `Kt`; with a point also `sigma_rr`, `sigma_tt`, `sigma_rt`. Elliptical: `Kt`, `sigma_max`, `b`, `rho` |

D71 conventions: Kirsch field for sigma_x, plus the same field turned by 90 degrees for sigma_y (superposition).
K_t = largest edge stress magnitude / largest applied stress magnitude: 3 uniaxial, 2 equal biaxial, 4 pure shear.
Inglis: K_t = 1 + 2 a/b = 1 + 2 sqrt(a/rho); not usable for a crack (rho -> 0).

D72 operation (unbalance and balancing of rigid rotors, spec 4.9.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `rotor_balance` | `mode` = `unbalance`: `masses` = list of `{m, r, angle_deg, z}` (z axial position, default 0), optional `M` (rotor mass), `n_rpm` or `omega`, `planes` = [z_L, z_R], `r_correction` (one radius or [r_L, r_R]). `mode` = `iso_grade`: `G` (balance grade in mm/s), `M`, `n_rpm` or `omega` | unbalance: `U`, `U_angle_deg`, `C` and `C_angle_deg` (couple about z = 0), `U_correction`, `U_correction_angle_deg`, optional `e`, `F`, `M_couple`, `m_correction`; with planes `U_L`, `U_L_angle_deg`, `U_R`, `U_R_angle_deg`, optional `m_L`, `m_R`. ISO grade: `e_per`, `U_per`, `U_per_g_mm` |

D72 conventions: unbalances as complex numbers m r e^(i theta) in the rotor frame; two-plane correction from
U_L + U_R = -S and z_L U_L + z_R U_R = -C (no resultant centrifugal force or couple). ISO grade: e_per omega = G.

D73 operation (rolling without slipping of a rigid body, spec 4.10.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `rolling` | `mode` = `incline` (`theta_deg`) or `force` (`F` through the centre, level surface); `m`, `r`, one of `I` (about the centre) or `r_g` (radius of gyration), optional `g`, `mu_s` (static friction coefficient), `v` | `a`, `alpha`, `F_net`, `f` (friction at the contact), `N`, `I_over_m_r2`, `mu_min`; with `mu_s` `rolls_without_slipping`; with `v` `K_translation`, `K_rotation`, `K` |

D73 conventions: a = F_along / (m + I / r^2); friction f = F_along - m a; pure rolling while |f| <= mu_s N,
otherwise a warning (the slipping motion is not computed).

D74 (spec 4.10.1): `eng_calc` never answers ok with a non-finite number. An overflow or underflow of the inputs
gives `MATH_ERROR` ("The result is not finite").

D87 operation (kinetic theory of gases, spec 4.11.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `kinetic_theory` | `mode` = `speeds` (`T`; optional `dof`), `pressure` (`rho`, `v_rms`), `distribution` (`T`; `v` and/or `v1` < `v2`), `mean_free_path` (`T`, `p`, one of `d` kinetic diameter, `sigma` cross-section, `mu` dynamic viscosity; optional `L`), `wall_flux` (`T`, `p`; optional `A` hole area), `graham` (`M1` and one of `M2`, `rate_ratio` = rate_1 / rate_2), `equipartition` (one of `gas` = `monatomic` / `diatomic` / `polyatomic` or `dof`; optional `T`, `n_mol`), `diffusion` (D116: `dn_dx` = gradient of the number density along x, and `D`, or the gas with `T`, `p` and one of `d`, `sigma`, `mu` for the kinetic D). The gas is one of `m` (mass of one molecule, also `[28, "u"]`) or `M_molar`; it is optional in `pressure` and `mean_free_path` (with `mu` it is needed) | `speeds`: `m`, `M_molar`, `v_p`, `v_mean`, `v_rms`, `v_rel`, `E_k`, `E_k_molar`, with `dof` `gamma`, `c_sound`; `pressure`: `p`, `K_t_density`, with the gas `T`, `n`; `distribution`: `a`, `v_p`, with `v` `pdf`, `cdf`, `fraction_above`, with `v1`, `v2` `fraction_between`; `mean_free_path`: `n`, `sigma`, `ell`, with the gas `v_mean`, `z`, `tau`, with `L` `Kn`; `wall_flux`: `n`, `v_mean`, `J`, with `A` `Phi`, `mdot`; `graham`: `M1`, `M2`, `rate_ratio`, `time_ratio`; `equipartition`: `dof`, `Cv_molar`, `Cp_molar`, `gamma`, with `T` `U_molar`, `E_molecule`, with `n_mol` `C_V`, `C_p` (and `U`); `diffusion`: `D`, `dn_dx`, `J` = -D dn_dx, with the gas `ell`, `v_mean` |

D87 conventions: Maxwell-Boltzmann speeds of an ideal gas in equilibrium; `v_rel` = sqrt(2) `v_mean`; mean free
path l = 1 / (sqrt 2 n sigma), sigma = pi d^2, or (mu / p) sqrt(pi k T / (2 m)) for hard spheres with the same
viscosity; z = `v_mean` / l; wall flux J = p / sqrt(2 pi m k T); the fraction above v is computed without
cancellation in the tail. Equipartition is classical: 1/2 k T per degree of freedom, vibrational modes only
when counted in `dof`.

D88 operation (Newtonian gravitation, spec 4.12.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `gravitation` | `mode` = `two_bodies` (`m1`, `m2`, `r`), `point_masses` (`masses` = list of `[m, x, y, z]` in kg and m, at most 1000; `point` = `[x, y, z]`; optional `m_test`), `sphere` (one of `M`, `mu`, `rho`; `R`, `r` from the centre; optional `shell` = true for a hollow thin shell, `m_test`), `ring` (one of `M`, `mu`; `R`, `z` on the axis), `rotating_body` (one of `M`, `mu`; `R`; one of `omega`, `T_rot`; `latitude_deg`), `gauss` (one of `M`, `Phi_G`), `potential_difference` (one of `M`, `mu`; `r1`, `r2`; optional `m`), `gravitomagnetism` (`L` [3] angular momentum of the body in kg m2/s, `point` [3] in m, optional `center` [3], optional `v` [3] in m/s with optional `m_test`, optional `normal` [3] with `A` for the flux, D109), `gw_inspiral` (`m1`, `m2`, the separation `r` of a circular orbit, D113) | `two_bodies`: `F`, `U`, `g1`, `g2`, `mu1`, `mu2`; `point_masses`: `g` (vector), `g_magnitude`, `potential`, `M_total`, `center_of_mass`, with `m_test` `F` (vector), `F_magnitude`, `U`; `sphere`: `mu`, `g`, `potential`, `g_surface`, `potential_surface`, with the mass `rho` and (solid) `binding_energy`, `binding_energy_per_kg`, with `m_test` `F`, `U`; `ring`: `mu`, `g`, `potential`, `z_max`, `g_max`; `rotating_body`: `omega`, `g_grav`, `a_centrifugal`, `g_radial`, `g_tangential` (towards the equator, >= 0 in both hemispheres since 4.12.1), `g_eff`, `deflection_deg` (>= 0, towards the equator); `gauss`: `Phi_G`, `M_enclosed`; `potential_difference`: `dPhi`, `g1`, `uniform_field_error`, with `m` `W`, `W_uniform`; `gravitomagnetism`: `r_vector`, `r_magnitude`, `xi` [3] (1/s), `xi_magnitude`, `Omega` [3], `h` [3] (m/s), `gyroscope_precession` [3] (rad/s), with `v` `a_gm` [3], with `m_test` `F_gm` [3], with `normal` and `A` `flux_xi`, `flux_Omega` (m2/s); `gw_inspiral`: `M_total`, `reduced_mass`, `chirp_mass`, `power_gw` (W), `dL_dt` (N m), `dP_orb_dt` (s/s), `dr_dt` (m/s), `t_coalescence` (s), `omega_orb`, `P_orb`, `f_orb`, `f_gw` (Hz), `df_gw_dt` (Hz/s), `E_orb` (J), `v_over_c` |

D88 conventions: `g` in `point_masses` is a vector pointing towards the masses; elsewhere `g` is the magnitude
towards the centre (or the plane of the ring). Potentials are 0 at infinity. A uniform solid sphere has
g = G M r / R^3 inside; a hollow shell has g = 0 inside. The rotating body is a sphere: the centrifugal
acceleration omega^2 R cos(latitude) points away from the axis (no flattening, no J2).

D109 conventions (`gravitation`, mode `gravitomagnetism`, weak field and slow motion): r = point - center, xi = G / (2 c^2) (L - 3 (L . r^) r^) / r^3 (the list page prints the numerator without its minus sign; the article "Gravitoelectromagnetism" has it), h = -G / (2 c^2) L x r / r^3 with xi = curl h, torsion field Omega = 2 xi, gyroscope precession -2 xi = G / (c^2 r^3) (3 (L . r^) r^ - L) (Lense-Thirring, Schiff). The acceleration of a test mass is a = v x 4 xi = v x 2 Omega, as in the article: the list page writes F = m (v x 2 xi), half of it, and only the factor 4 gives the Lense-Thirring precession of an orbital node 2 G J / (c^2 a^3) (tested on a sampled orbit). |v| < c is required. Flux through a flat surface: xi . n A (n normalised); a curved surface is `math_solve.surface_integral`.

D113 conventions (`gravitation`, mode `gw_inspiral`): two point masses on a circular orbit of separation r, Newtonian orbit omega^2 = G (m1 + m2) / r^3, quadrupole formula of Peters (the energy, angular momentum and period loss of the page "Two-body problem in general relativity" with e = 0 and a = r): power P = 32 G^4 m1^2 m2^2 (m1 + m2) / (5 c^5 r^5), dL/dt = -32 G^(7/2) m1^2 m2^2 sqrt(m1 + m2) / (5 c^5 r^(7/2)) = -P / omega, dP_orb/dt = -192 pi G^(5/3) m1 m2 / (5 c^5 (m1 + m2)^(1/3)) omega^(5/3), dr/dt = -64 G^3 m1 m2 (m1 + m2) / (5 c^5 r^3), time to coalescence t = 5 c^5 r^4 / (256 G^3 m1 m2 (m1 + m2)) = r / (4 |dr/dt|), the time to r = 0 of point masses. The waves are at f_gw = 2 f_orb; chirp mass Mc = (m1 m2)^(3/5) / (m1 + m2)^(1/5) and df_gw/dt = 96/5 pi^(8/3) (G Mc / c^3)^(5/3) f_gw^(11/3). E_orb = -G m1 m2 / (2 r). Warnings: G M / (r c^2) = (v/c)^2 above 1% (post-Newtonian corrections of that order are left out) and r inside 6 G M / c^2 (the innermost stable circular orbit of a test mass, where the bodies plunge). Eccentric orbits are not covered.

Corrections of the audit of 2026-11-25 (spec 4.13.0, decisions D90-D97):

- `math_solve` and `math_verify`: `verified` (and `valid`) is true only after a real check. `diff` and
  `partial_diff` compare with a 40-digit numerical derivative; systems of ODEs are checked by substitution;
  `polynomial` nroots, discriminant, resultant, vieta, coeffs and degree have independent numerical checks;
  an empty list of solutions is not verified. A residual that is undefined (`zoo`, `nan`) is not zero.
- `math_eval`: `poisson_pmf`, `poisson_cdf`, `binom_pmf`, `binom_cdf`, `gcd`, `lcm`, `mod_inv` and the decimals
  of `round` need integer counts (INVALID_ARGUMENT otherwise); Poisson mean >= 0, 0 <= p <= 1; outside 0..n
  the probability is 0; the CDFs take the floor of k.
- `math_numeric.quad` and `math_solve.multi_integrate`: the first entry of `bounds` is the innermost integral
  and a bound may use only the variables of the outer entries (INVALID_ARGUMENT otherwise).
- `eng_calc`: `gear_spur` 0 < `alpha_deg` < 45; `belt_drive` `m_l` needs `P` and `n`; `bolt_joint` uses the
  magnitude of `Fv` and needs `Ft` >= 0; `psychrometrics` heating_cooling `RH2` needs `T2` < `T1`; the
  thermistor never answers T <= 0 K; `control_system` second_order times are exact for any damping.
  `kinetic_theory` and `gravitation` give the D74 error for inputs outside the floating-point range.
- `geom3d_calc`: counts (`n`, `count`, `n_holes`) are integers, checked before any list is built;
  `mesh_properties` of a mesh with volume 0 has `centroid` and `inertia` null; a parametric curve with
  non-finite points is INVALID_ARGUMENT, a divergent length MATH_ERROR; any other curve whose points or
  length leave the floating-point range gives the D74 MATH_ERROR.
- `python_sandbox`: numpy integers count for the caps; the shift cap is on the size of the result.

D110 operation (electronegativity, spec 4.26.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `electronegativity` | `mode` = `pauling` (`E_AB`, `E_AA`, `E_BB` bond dissociation energies; optional `mean` = `arithmetic` (default, the page) or `geometric`; optional `chi_B`), `bond_energy` (`delta_chi`, or `chi_A` and `chi_B`; `E_AA`, `E_BB`; optional `mean`), `mulliken` (`E_I` ionization energy, `E_EA` electron affinity, may be negative) | `pauling`: `mean_energy_eV`, `excess_energy_eV`, `delta_chi`, with `chi_B` also `chi_A`; `bond_energy`: `delta_chi`, `mean_energy_eV`, `E_AB_eV`, `E_AB_kJ_mol`; `mulliken`: `E_sum_eV`, `chi_absolute_eV`, `mu_chemical_eV`, `chi_pauling_scale` |

D110 conventions (`electronegativity`): energies per bond or per atom, given as an energy (`J`, `eV`, ...) or per mole (`kJ/mol`, `kcal/mol`, divided by N_A); a plain number is in joules, and a value outside 1e-3 to 1e3 eV adds a warning. Pauling: |chi_A - chi_B| = sqrt(E_d(AB) - [E_d(AA) + E_d(BB)] / 2) with the energies in eV; with `mean` = `geometric` the article's fit sqrt((E_d(AB) - sqrt(E_d(AA) E_d(BB))) / 1.3). The root gives the difference only: A is taken as the more electronegative atom, chi_A = chi_B + delta_chi. A negative excess energy is INVALID_ARGUMENT. `bond_energy` is the inverse, E_d(AB) = mean + (chi_A - chi_B)^2 eV (or 1.3 (chi_A - chi_B)^2 eV with the geometric mean). Mulliken: chi = (E_I + E_EA) / 2 (absolute, eV), chemical potential -chi, Pauling scale 10^-3 [187 (E_I + E_EA) + 170] with the energies in eV. The article's other fit, 1.97e-3 (E_i + E_ea) + 0.19 in kJ/mol, is a separate regression (slope 1.64% above 0.187 per eV converted) and is not used.

D107 operations (magnetic dipoles and magnetic circuits, spec 4.23.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `magnetic_dipole` | `mode` = `field` (`m` [3] in A m2, `x` [3] field point in m, optional `x0` [3] position of the dipole, default the origin), `moment` (`I`, optional `N` turns, default 1, and one of `A` = area of a flat loop with optional `normal` [3], or `vertices` = 3 to 10000 points [x, y, z] of a closed polygon, in the order of the current), `torque` (`m` [3] and `B` [3] in T, or `m` and `B` as lists of the same length: pieces dm_i in their fields B_i), `larmor` (`B` in T, a magnitude or a vector [3], and one of `gamma` in rad/(s T) and `particle` = `electron`, `proton`, `neutron`, `shielded_proton`, `shielded_helion`, D114) | `field`: `r` [3], `r_magnitude`, `A` [3] (vector potential, T m), `B` [3], `B_magnitude`; `moment`: `m_magnitude`, `m` [3] (with `normal` or `vertices`), `vector_area` [3] (`vertices`); `torque`: `tau` [3], `tau_magnitude`, `U`, `angle_deg` (one dipole, both vectors non-zero); `larmor`: `gamma`, `gamma_over_2pi` (Hz/T), `omega` (rad/s), `f` (Hz) |
| `magnetic_circuit` | one of `R` (reluctance, 1/H = A/Wb) or `segments` (1 to 1000 segments [l, A, mu_r] in series, in m, m2 and relative permeability); one of `I` (with `N` turns), `F` (magnetomotive force, A) or `Phi` (flux, Wb); optional `N` | `F`, `Phi`, `R`, with `N` also `I`; with `segments` also `R_segments`, `B_segments`, `H_segments`, `drop_segments` (H l of each segment, summing to F) |

D107 conventions (`magnetic_dipole` and `magnetic_circuit`, SI units, vacuum around the dipole): r = x - x', A = mu0 / (4 pi) m x r / |r|^3, B = curl A = mu0 / (4 pi) (3 r (m . r) / |r|^5 - m / |r|^3); at r = 0 the field of a point dipole is infinite (INVALID_ARGUMENT). The moment m = (1/2) int r x J dV of a closed loop (J dV = I dl) is (N I / 2) sum r_k x r_(k+1) over the vertices of a polygon, exact, and N I A n for a flat loop; the current runs in the order of the vertices (right-hand rule). A volume distribution J(x, y, z) is `math_solve.multi_integrate` of the components of (1/2) r x J. Torque and energy: tau = m x B, U = -m . B (uniform field or point dipole), and the sums over pieces for a distribution (tau = int dm x B, U = -int dm . B). Magnetic circuit: F = N I = Phi R (Hopkinson's law), R = sum l / (mu0 mu_r A) for segments in series, B = Phi / A, H = B / (mu0 mu_r), sum H l = F. New unit kind: reluctance `1/H`, `A/Wb`, `kA/Wb`, `MA/Wb`.

D114 conventions. Larmor precession (`magnetic_dipole`, mode `larmor`, page "Larmor precession"): omega = |gamma B| whatever the angle between the moment and B, f = omega / (2 pi); `B` is a magnitude or a vector (its magnitude); with `particle` gamma is the CODATA 2022 gyromagnetic ratio, a magnitude (the electron, neutron and helion moments point against their spin and precess in the other sense). Electric dipole (`electrostatics`, mode `dipole`, page "Electric dipole moment"): p = q d with d from -q to +q; in a uniform field U = -p . E, tau = p x E, `angle_deg` between p and E; at a point, with R = point - center, the ideal dipole V = k_e p . R / R^3 and E = k_e (3 (p . R^) R^ - p) / R^3, k_e = 1 / (4 pi eps0 eps_r); with `q` and `d` a warning when |d| > 0.1 |R| (the field of the two charges differs by terms of order (d / R)^2; `point_charges` gives it exactly). Inductors (`circuit_ac_dc`, mode `inductors`, page "Inductor"): uncoupled, series sum L_i and parallel (sum 1/L_i)^-1; 2 coupled coils with the mutual inductance M = k sqrt(L1 L2), |k| <= 1, M < 0 for opposing windings (page "Inductance", coupling coefficient): series L1 + L2 + 2 M, parallel (L1 L2 - M^2) / (L1 + L2 - 2 M), as from the inductance matrix [[L1, M], [M, L2]]; L1 = L2 = M in parallel is an error (0/0). Conductances (`resistors` with `conductances`): series 1/G = sum 1/G_i, parallel G = sum G_i; `G_eq` = 1 / `R_eq` in both forms.

D115 conventions (`nuclide_data`, liquid-drop model): r = r0 A^(1/3) with r0 = 1.2 fm, and E_B = a_V A - a_S A^(2/3) - a_C Z (Z - 1) / A^(1/3) - a_A (N - Z)^2 / A + delta a_P A^k_P with delta = +1 for even N and Z, -1 for odd N and Z, 0 for odd A (page "List of equations in nuclear and particle physics"). Default coefficients: the column "Least-squares fit (1)" of the page "Semi-empirical mass formula", a_V = 15.8, a_S = 18.3, a_C = 0.714, a_A = 23.2, a_P = 12 MeV, k_P = -1/2, the set of the list page; over the 2,455 measured ground states of AME2020 with A >= 20 it is off by 3.855 MeV rms. The other columns of that table are not built in: its footnotes (Z^2 in the Coulomb term, (Z - A/2)^2 in the asymmetry term) do not say which columns they belong to; `semf` gives any set in this form. `semf_minus_ame_MeV` = liquid drop minus the AME2020 binding energy. A warning below A = 20 (no shell structure in the model).

D116 conventions. `thermo_relations`: mu_JT = (dT/dp)_H from A, G, U and H (not from `eos`, which has no heat capacity, nor from S and Omega). `compressible_flow`: `mach_angle_deg` only for M >= 1 (90 at M = 1). `modern_physics.cherenkov` (page "Cherenkov radiation"): cos theta = 1 / (n beta) for beta > 1/n; below the threshold `emits` is false and `theta_deg` null, with a warning; `theta_max_deg` is the limit beta -> 1, acos(1/n); the threshold kinetic energy (gamma_t - 1) m c^2 is computed as m c^2 / ((n^2 - 1)(gamma_t + 1)), without cancellation. `kinetic_theory.diffusion` (page "Kinetic theory of gases", section "Diffusion coefficient and diffusion flux"): J = -D dn/dx; the kinetic D_0 = (1/3) <v> l of a dilute gas uses the mean free path of `mean_free_path`; the law is linear, so a molar gradient in mol/m4 gives J in mol/(m2 s). `electrochemistry.ionic_strength` (page "Ionic strength"): I = 1/2 sum c_i z_i^2 with c in mol/L; a warning when |sum z c| > 1e-9 sum |z| c (not electrically neutral).

D106 operations (electromagnetic radiation and photometry, spec 4.22.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `em_radiation` | `mode` = `poynting` (`E` [3] in V/m, one of `B` [3] in T or `H` [3] in A/m; optional `normal` [3] with `A` for the flux through a flat surface), `plane_wave` (one of `E0`, `B0`, `E_rms`, `I`), `radiation_pressure` (one of `I`, `P` with `A`, or `U` with `A` and `t`; optional `R` = reflectance 0..1, default 0, `theta_deg` = angle of incidence 0 <= theta < 90, default 0) | `poynting`: `N` [3], `N_magnitude`, with `normal` and `A` also `flux`; `plane_wave`: `E0`, `E_rms`, `B0`, `B_rms`, `I`, `u`, `g`, `p_absorbed`, `p_reflected`; `radiation_pressure`: `I`, `pressure`, with `A` also `force`, with `A` and `t` also `momentum` and `energy` |
| `photometry` | `mode` = `luminosity_distance` (two of `L`, `F`, `D_L`), `apparent_magnitude` (two of `m`, `F`, `F0`), `distance_modulus` (two of `m`, `M`, `D_L`), `color_index` (`B` with `U` and/or `V`), `bolometric_correction` (two of `BC`, `m_bol`, `V`) | `luminosity_distance`: `L`, `F`, `D_L`, `D_L_pc`, `D_L_ly`; `apparent_magnitude`: `m`, `F`, `F0`; `distance_modulus`: `m`, `M`, `mu`, `D_L`, `D_L_pc`; `color_index`: `U_B`, `B_V`; `bolometric_correction`: `BC`, `m_bol`, `V` |

D106 conventions (`em_radiation` and `photometry`, SI units, vacuum): N = E x B / mu0 = E x H; the flux through a flat surface is N . n A with n the unit normal (a non-unit `normal` is normalised; a curved surface is `math_solve.surface_integral`). A plane wave has B0 = E0 / c, E_rms = E0 / sqrt(2), I = <N> = E0 B0 / (2 mu0), u = I / c, g = I / c^2. Radiation pressure P = (1 + R) I cos^2(theta) / c, the normal component (for R = 0 and theta = 0 the page's P = I / c = p / (A t) with p = U / c); `U` is the energy that falls on `A` in `t`, so the beam intensity is U / (A t cos(theta)). Photometry: D_L = sqrt(L / (4 pi F)); m = -(5/2) log10(F / F0); M = m - 5 (log10 D_L - 1) with D_L in parsec, mu = m - M; U - B and B - V are the same for absolute or apparent magnitudes; BC = m_bol - V = M_bol - M_V. New units: lengths `au` (exact), `ly` (Julian year), `pc` (648000 / pi au), `kpc`, `Mpc`; irradiance `W/m2`, `kW/m2`, `W/cm2`, `mW/cm2`, `W/mm2`; electric field `V/m`, `kV/m`, `MV/m`, `V/cm`, `V/mm`.

D105 operation (nuclear scattering, spec 4.21.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `nuclear_scattering` | `mode` = `breit_wigner` (`J`, `s_a`, `s_b`: spins, multiples of 1/2; `E0`, `Gamma_ab`, `Gamma_c`; optional `E`, default `E0`; one of `k`, e.g. `[0.2, "1/fm"]`, or `mu` = reduced mass for k = sqrt(2 mu E) / hbar), `rutherford` (`E`, `theta_deg`, one of `alpha`, e.g. `[227.5, "MeV*fm"]`, or `Z1` with `Z2`; optional `fluence`, e.g. `[1e10, "1/cm2"]`), `mott` (two identical particles: `E`, `theta_deg`, one of `alpha` or `Z`, spin `s`, one of `m` = mass of each particle or `v` = relative speed) | `breit_wigner`: `g`, `Gamma`, `Gamma_MeV`, `tau`, `k`, `sigma`, `sigma_barn`, `sigma_peak`, `sigma_peak_barn`; `rutherford`: `alpha`, `dsigma_dOmega`, `dsigma_dOmega_barn`, `b`, `r_min`, with `fluence` also `dN_dOmega`; `mott`: `eta`, `A`, `v`, `dsigma_dOmega`, `dsigma_dOmega_barn`, `dsigma_no_interference`, `dsigma_rutherford`, with `m` also `k` |

D105 conventions (`nuclear_scattering`, SI units): E is the kinetic energy and theta (chi on the page) the scattering angle, both in the centre-of-mass frame, 0 < `theta_deg` < 180; alpha = Z1 Z2 e^2 / (4 pi eps0) in J m (1.44 MeV fm for Z1 Z2 = 1) is the coupling of V = alpha / r, positive when repulsive (the page writes -alpha / r: the sign leaves the cross sections and moves the turning point). Breit-Wigner: sigma(E) = (pi g / k^2) Gamma_ab Gamma_c / ((E - E0)^2 + Gamma^2 / 4), g = (2J + 1) / ((2 s_a + 1)(2 s_b + 1)), Gamma = Gamma_ab + Gamma_c, tau = hbar / Gamma; with `mu` k follows E and `sigma_peak` uses k(E0), with `k` it is fixed. Rutherford: dsigma/dOmega = (alpha / (4E))^2 csc^4(theta / 2) = (1/n) dN/dOmega with n the fluence, impact parameter b = |alpha| / (2E) cot(theta / 2), turning point r_min = (alpha + |alpha| csc(theta / 2)) / (2E). Mott: dsigma/dOmega = (alpha / (4E))^2 [csc^4(theta/2) + sec^4(theta/2) + A cos(eta ln tan^2(theta/2)) csc^2(theta/2) sec^2(theta/2)], A = 2 (-1)^(2s) / (2s + 1), eta = alpha / (hbar v), E = mu v^2 / 2 with mu = m / 2; the page prints the argument of the cosine and the last factor with misprints, this is the form of the symmetrized Coulomb amplitudes. The formulas are non-relativistic: a warning when v > 0.1 c. New units: wavenumber (`1/m`, `1/cm`, `1/nm`, `1/pm`, `1/fm`), coupling (`J*m`, `MeV*fm`, `eV*nm`), fluence (`1/m2`, `1/cm2`, `1/mm2`). The 7 Lagrangians of the section "Fundamental forces" (QCD, electroweak, gauge, fermion, Higgs, Yukawa, QED) are field-theory definitions with no number to compute: they are counted as text.

D102 operation (reference frames, spec 4.18.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `reference_frames` | `mode` = `galilean` (`r`, `v`, `a`, `V`, `A`: numbers or lists of 1 to 3 numbers of the same size, default 0; `t`; optional `m`), `rotation` (about one fixed axis: `theta`, `omega`, `alpha`, `Omega`, `Lambda`, `t`; optional `I`), `rotating` (`Omega` [3], optional `Omega_dot` [3]; `T` with `dT_dt` [3], and/or `r` [3] with optional `v` [3] and `m`), `euler_rigid_body` (`I` = 3 principal moments or a symmetric 3 x 3 matrix, `omega` [3], one of `alpha` [3] or `torque` [3]) | `galilean`: `r_prime`, `v_prime`, `a_prime`, with `m` also `F`, `F_app`, `F_prime`; `rotation`: `theta_prime`, `omega_prime`, `alpha_prime`, with `I` also `tau`, `tau_app`, `tau_prime`; `rotating`: `dT_dt_prime`, `a_centrifugal`, `a_euler`, with `v` also `a_coriolis` and `v_inertial`, with `m` also `F_coriolis`, `F_centrifugal`, `F_euler`; `euler_rigid_body`: `torque` or `alpha`, `angular_momentum`, `kinetic_energy`, `gyroscopic_torque` |

D102 conventions (`reference_frames`, SI units): the primed frame moves with velocity -V and acceleration -A relative to the unprimed one, origins together at t = 0, so r' = r + V t + A t^2 / 2, v' = v + V + A t, a' = a + A (the page's r' = r + V t, v' = v + V, a' = a for A = 0) and F' = F - F_app with F = m a and F_app = -m A; the same about one fixed axis with Omega, Lambda and tau_app = -I Lambda. In a frame rotating with Omega: dT'/dt = dT/dt - Omega x T, v_inertial = v + Omega x r, apparent accelerations -2 Omega x v (Coriolis), -Omega x (Omega x r) (centrifugal) and -Omega_dot x r (Euler). Euler's equations I . alpha + omega x (I . omega) = tau in body axes; I must be symmetric, positive definite and its principal moments must satisfy I1 + I2 >= I3.

D100 operation (general wave functions and modulation, spec 4.16.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `waves` | `mode` = `modulation` (`kind` = `AM` with `A_mod`, `A_carrier`; `FM` with `delta_f`, `f_m`; `PM` with `delta_phi`, optional `f_m`), `damped` (`A0`, `b`, `k`, `omega`, optional `phi`, `x`, `t`), `superposition` (`waves` = list of `[A, k, omega, phi]`, k a number or `[kx, ky, kz]`, at most 1000; `point`, `t`), `standing` (`A`, `k` or `wavelength`, `omega` or `f`; optional `x`, `t`, `L`), `beats` (`k1`, `omega1`, `k2`, `omega2`; optional `A`, `x`, `t`), `phase_shift` (`A`, `phi`; optional `k`, `omega`, `x`, `t`), `soliton` (`v`, `alpha`; optional `x`, `t`) | modulation: `h` (AM also `envelope_max`, `envelope_min`, `sideband_power_fraction`; FM `carson_bandwidth`; PM `delta_f`); damped: `A`, `envelope`, `tau`, `half_life`; superposition: `re`, `im`, `amplitude`, `amplitude_pairs`, `phase`; standing: `k`, `omega`, `wavelength` (and `y`, `nodes`, `antinodes`); beats: `omega_mean`, `k_mean`, `delta_omega`, `delta_k`, `f_beat`, `T_beat`, `v_phase`, `v_group` (and `y`, `y_direct`); phase_shift: `amplitude`, `phase` (and `y`, `y_direct`); soliton: `peak`, `fwhm`, `area` (and `y`) |

D100 conventions: h_AM = A_mod / A_carrier, sidebands carry h^2 / (2 + h^2) of the power, a warning above 1; h_FM = delta_f / f_m with the Carson bandwidth 2 (delta_f + f_m); h_PM = delta_phi. Waves are sines A sin(k x - omega t + phi); a superposition sums A_n exp(i (k_n . r - omega_n t + phi_n)) and also gives the page's double-sum amplitude. Beats add two waves travelling the same way (the page misprints + omega2 t). `phase_shift` gives the amplitude >= 0 and the phase of A sin(k x - omega t) + A sin(k x - omega t + phi). The soliton solves dy/dt + alpha y dy/dx + d3y/dx3 = 0. The wave equation itself and the KdV equation are checked by `math_verify.check_solution` with `diff()`. Amplitudes keep the unit of the input amplitude.

D99 conventions (`modern_physics.angular_momentum`): |L| = hbar sqrt(l(l+1)), |S| = hbar sqrt(s(s+1)), j = |l - s| ... l + s, |J| = hbar sqrt(j(j+1)); L_z = m_l hbar, S_z = m_s hbar. Moments of electrons: mu_l,z = -m_l mu_B, mu_s,z = g_e m_s mu_B with the CODATA g_e = -2.00231930436092; `s` may be the total spin of several electrons (LS coupling). Lande g_J with g_L = 1 and g_S = |g_e|. With `B` along z: U = -mu_z B, and the weak-field Zeeman energies g_J m_j mu_B B for each j.

D98 operation (statistical mechanics, spec 4.14.0):

| Operation | `params` keys | `result` keys |
|---|---|---|
| `statistical_mechanics` | `mode` = `entropy` (one of `probabilities` = list adding up to 1, at most 10000; `omega` >= 1; `ln_omega` >= 0), `entropy_heat` (`Q` and `T`, or `C` in J/K with `T1` and `T2`; optional `T_reservoir`), `maxwell_juttner` (`T`, `m`; optional `p` momentum, `gamma` >= 1), `partition_functions` (`T`; translation `m` or `M_molar` with `V`; vibration `nu` or `omega`; rotation `I` with optional integer `sigma`; optional `N` or `n_mol`), `density_of_states` (`particle` or `m`; `E` > 0, or the number density `n` in 1/m3 as a plain number; optional `V`, integer `g_s` >= 1, default 2), `occupation` (`statistics` = `fermi_dirac`, `bose_einstein` or `maxwell_boltzmann`; `E`, `mu`, `T`; optional integer `g` >= 1) | entropy: `S`, `S_over_k`, `S_bits` (and `n_states`, `S_max_over_k`, `uniform`); entropy_heat: `dS`, `Q` (and `dS_reservoir`, `S_generated`); maxwell_juttner: `theta`, `gamma_mean`, `E_mean`, `E_kin_mean`, `E_kin_classical` (and `gamma_p`, `pdf_p`, `pdf_p_magnitude`, `pdf_gamma`); partition_functions: `Lambda`, `Z_t`, `theta_vib`, `Z_v`, `theta_rot`, `Z_r`, `ln_Z`, `Z` (and with N: `N`, `U_trans`, `U_vib`, `U_rot`, `U`, `C_V`, `S`, `A`); density_of_states: `g_s`, with E `g_E`, `N_below` (and with V `g_E_total`, `N_below_total`), with n `k_F`, `E_F`, `E_F_eV`, `T_F`, `g_E_F` (and with V `N_total`, `g_E_F_total`); occupation: `x`, `ln_n`, `n` (and with g `n_total`) |

D98 conventions: S = -k sum P_i ln P_i, equal to k ln Omega for P_i = 1 / Omega; `S_bits` = S / (k ln 2). dS = integral dQ / T: Q / T at constant T, C ln(T2 / T1) at constant C; with a reservoir S_generated = dS - Q / T_reservoir and a warning when it is negative. Maxwell-Juttner: theta = k T / (m c^2), f(p) = exp(-gamma(p) / theta) / (4 pi m^3 c^3 theta K2(1 / theta)), `pdf_p_magnitude` = 4 pi p^2 f(p), `pdf_gamma` = gamma^2 beta exp(-gamma / theta) / (theta K2(1 / theta)), <gamma> = K1(1 / theta) / K2(1 / theta) + 3 theta, computed with mpmath (no underflow for a cold gas). Partition functions per molecule in the high-temperature forms of the page: Z_t = V / Lambda^3, Lambda = h / sqrt(2 pi m k T); Z_v = 1 / (1 - exp(-h nu / k T)) with the energy zero at the ground state; Z_r = 2 I k T / (sigma hbar^2) for a linear molecule, with a warning below T = 10 theta_rot. Z is the product of the parts given; U = N k T^2 d ln Z / dT, S = U / T + N k ln Z - N k ln N + N k (Sackur-Tetrode for translation alone), A = U - T S. Z values beyond the floating-point range are left out with a warning: `ln_Z` is always given.

D112 conventions: density of states of a free non-relativistic particle in 3D, per volume and energy, g(E) = g_s / (4 pi^2) (2 m / hbar^2)^(3/2) sqrt(E); for g_s = 2 (spin 1/2) it is the page's 8 sqrt(2) pi m^(3/2) sqrt(E) / h^3. `N_below` = (2/3) g(E) E states per m3 below E. From the number density n: k_F = (6 pi^2 n / g_s)^(1/3), E_F = hbar^2 k_F^2 / (2 m), T_F = E_F / k, g(E_F) = 3 n / (2 E_F). A warning when the energy is above 1% of m c^2 (relativistic corrections of the order of E / (m c^2)). Occupation of one state with x = (E - mu) / (k T): Fermi-Dirac 1 / (exp(x) + 1), Bose-Einstein 1 / (exp(x) - 1) (an error for E <= mu), Maxwell-Boltzmann exp(-x) with a warning when n > 0.1 (the classical limit needs n << 1). Computed as exp(-x) / (1 + exp(-x)), 1 / expm1(x) and ln n from log1p and expm1: no overflow at large |x|, no cancellation at small x. `ln_n` is always given; `n` is left out with a warning when |ln n| >= 700. `n_total` = g n for a level of g states.

Conventions:

- `beam_calc`: loads downward, reactions upward, moments and deflections in absolute value,
  `x` from the left end; the cantilever has the fixed end at `x = 0`. Formulas: Euler-Bernoulli, closed
  handbook cases.
- `shaft_torsion_bending`: stresses on the outer surface; `sigma_eq = sqrt(sigma_b^2 + 3 tau^2)`
  (Von Mises) or `sqrt(sigma_b^2 + 4 tau^2)` (Tresca).
- `euler_buckling`: with `A` and `Sy`, if the slenderness is below `sqrt(2 pi^2 E / Sy)` the Johnson
  parabola applies (`method: "johnson"`) and there is a warning.
- `pressure_vessel`: thin wall with the **mean diameter** `d_m = d_i + t` and the net pressure
  `p - p_o`; the design values are the Lamé ones (thick wall, exact); warning if
  `t / r_i > 0.1`. Von Mises on the inner surface.
- `kinematics_dynamics`: with `mode` only the keys of the mode apply; `projectile` is without
  air resistance (with air: `math_numeric.ode_ivp` with `events`, section 6.1).
- `vibration_1dof`: forcing `F0 cos(omega t)`; `phase_deg` is the lag of the displacement.
- `belt_drive`: open belt; `n` is of the small pulley; `T1`, `T2` with the centrifugal
  force `m_l v^2` if `m_l` is present.
- `cnc_machining`: `kc` in Pa (`[2000, "MPa"]` = 2000 N/mm2); `P_cut = kc MRR`.
- `gear_spur`: normal teeth (addendum `m`, dedendum `1.25 m`), without profile shift;
  transverse `contact_ratio`; forces on the pinion without losses.
- `fluid_pipe`: laminar below Re = 2300 (`f = 64 / Re`), transition up to 4000 with a warning,
  then turbulent; `f` from Colebrook-White solved with `brentq`; `p2` at constant section (Bernoulli
  with the losses); without `L` no distributed losses.
- `aero_hydro_force`: with `T` the speed of sound is that of dry air (ISO 2533: gamma = 1.4,
  R = 287.05287 J/(kg K)); `v_terminal` without Archimedes buoyancy, g = 9.80665 m/s2.
- `heat_transfer`: temperatures in K as a number or `[value, "C"]`, `"K"`, `"F"`; below absolute
  zero `INVALID_ARGUMENT`. `radiation`: small grey body in a large environment, sigma =
  5.670374419e-8 W/(m2 K4) (CODATA 2018). `lmtd`: `Q = U A LMTD`; in parallel flow the cold outlet
  cannot exceed the hot outlet.
- `heatsink_thermal`: series chain `T_j = T_a + P (R_jc + R_cs + R_sa)`; `R_sa_required <= 0`
  gives `MATH_ERROR` (no heat sink is enough).
- `circuit_ac_dc`: in three-phase `V` is the line-to-line voltage; inductive load (`phi >= 0`).
  `cable_drop` uses only the conductor resistance at 20 degrees (warning), IEC 60028 copper =
  1/58 ohm mm2/m, `dV = k R I cos(phi)` with k = 2 in single-phase and sqrt(3) in three-phase.
- `rlc_filter`: output without load; in the band-pass the output is on the resistor.
- `foc_clarke_park`: `amplitude` (factor 2/3) preserves amplitudes, `power` (factor sqrt(2/3))
  preserves power; with `theta_deg = 0` the d axis coincides with phase a.
- `control_system`: `second_order` is the unit step response of
  `wn^2 / (s^2 + 2 zeta wn s + wn^2)`; `ts_2pct` and `tr_10_90` are calculated on the exact response,
  `ts_2pct_approx = 4 / (zeta wn)` is the short formula. `margins` uses the first crossing.
  `pid_zn` uses the original Ziegler and Nichols tables (1942).
- `optics_acoustics`: angles in degrees; negative `d_i` = virtual image; reference pressure
  20 micropascal (ISO 1683); `sum_levels` for incoherent sources; `inverse_square` in
  free field.
- `hydrostatics`: without `p0` the pressure is relative to the free surface; without `g` it is 9.80665 m/s2
  (also in the other operations of areas E and F). `plane_wall`: force on the wetted face,
  without atmospheric pressure (it acts on both faces); `y` is measured along the wall
  from the free-surface line; `cp_offset = y_cp - y_c = I_xc / (y_c A)`.
- `pump_system`: `affinity` holds for geometrically similar pumps (`Q` proportional to `n D^3`,
  `H` to `n^2 D^2`, `P` to `rho n^3 D^5`); with `D1` different from `D2` there is a warning, because the
  trimming of the impeller of the same pump follows these laws only approximately.
  `npsh`: `NPSH_a = (p_s - p_v) / (rho g) + z_s - h_loss`; negative margin = cavitation, with a
  warning. `cylinder`: theoretical forces multiplied by `eta`, without back pressure.
- `open_channel`: Manning formula in SI, `v = R_h^(2/3) S^(1/2) / n`, uniform flow; critical
  depth from `Q^2 T / (g A^3) = 1`; in the circular pipe the maximum flow rate is reached before the
  pipe is full and a `Q` above `Q_max` gives `MATH_ERROR`.
- `flow_meter`: `Q = Cd eps A_throat sqrt(2 dp / rho) / sqrt(1 - beta^4)`; `Cd` is given by the
  manufacturer or by the ISO 5167 standard, the server does not estimate it. Sharp-edged rectangular weir
  `Q = Cd (2/3) b sqrt(2 g) h^(3/2)`; triangular `Q = Cd (8/15) tan(theta/2) sqrt(2 g) h^(5/2)`.
- `compressible_flow`: perfect gas with constant `gamma`, adiabatic flow; default `R`
  of dry air (ISO 2533); `normal_shock` with the Rankine-Hugoniot relations; `choked` is the
  maximum flow rate, with M = 1 in the throat.
- `ideal_gas`: universal constant `R_u = 8.314462618 J/(mol K)` (CODATA 2018, exact in SI);
  `W` is the work done by the gas, positive in expansion; `Q = dU + W`; `cv = R / (gamma - 1)` and
  `cp = gamma R / (gamma - 1)` constant; `polytropic` with `n_poly = 1` is the isotherm.
- `thermo_cycle`: ideal air-standard cycles with constant specific heats, states numbered from
  1 (start of compression); `q_in`, `q_out`, `w_net` in J/kg. The Rankine cycle needs the
  steam tables and is not here.
- `calorimetry`: `mixture` without phase changes and without exchange with the outside; `dT` is a
  difference in K (a number, without conversion from Celsius).
- `fatigue_life` (D44): Shigley method. `Se_prime = 0.5 Sut` up to 1400 MPa, then 700 MPa;
  `ka = a Sut^b` (MPa) with a, b per finish; `kb = 1.24 d^-0.107` (d in mm, 2.79-51 mm; axial
  `kb = 1`); `kc` 1 bending, 0.85 axial, 0.59 torsion; `ke` from the reliability table.
  Gerber solves `n sa/Se + (n sm/Sut)^2 = 1`. `sn_life`: Basquin line between `(10^3, f Sut)` and
  `(10^6, Se)`, `a = (f Sut)^2 / Se`, `b = -(1/3) log10(f Sut / Se)`, `N = (sa / a)^(1/b)`; `f` has
  no default value. `ec3`: EN 1993-1-9 curves with `delta_sigma_D = (2/5)^(1/3) delta_sigma_C`
  at 5e6 cycles (m = 3 before, m = 5 after) and `delta_sigma_L = (5/100)^(1/5) delta_sigma_D` at 1e8;
  shear m = 5 with `delta_tau_L = (2/100)^(1/5) delta_tau_C`. `miner`: damage `D = sum(n/N)`,
  `ok` if `D <= 1`.
- `bolt_joint` (D44): `d2 = d - 0.649519 P`, `d3 = d - 1.226869 P`, `As = pi/4 ((d2 + d3)/2)^2`
  (ISO 898-1); nominal `fyb`, `fub` from the grade (EN 1993-1-8 table 3.1, 12.9 with the same
  rule as the name and with a warning); EN 1993-1-8 table 3.4: `Fv_Rd = alpha_v fub A / gamma_M2` per
  shear plane (`alpha_v` 0.6 or 0.5; `A = As` if the thread is in the plane, otherwise the area of the
  shank), `Ft_Rd = k2 fub As / gamma_M2` (`k2` 0.9, countersunk 0.63),
  `Fv/Fv_Rd + Ft/(1.4 Ft_Rd) <= 1`, `Fp_C = 0.7 fub As`, `Fs_Rd = ks n mu (Fp_C - 0.8 Ft)/gamma_M3`.
  Torque: `T_K = K d Fp_C`; VDI 2230: `T = Fp_C (0.159 P + 0.578 d2 mu_thread + D_km mu_head / 2)`.
  The bearing resistance of the plate is not here (hole distances are needed).
- `weld_fillet` (D44): EN 1993-1-8 4.5.3; `a = z / sqrt(2)`; simplified
  `fvw_d = fu / (sqrt(3) beta_w gamma_M2)`, `Fw_Rd = fvw_d a`; directional
  `sqrt(sigma_perp^2 + 3 (tau_perp^2 + tau_par^2)) <= fu / (beta_w gamma_M2)` and
  `sigma_perp <= 0.9 fu / gamma_M2`. `fu` (EN 10025-2 for S235-S355, t <= 40 mm or 40-80 mm;
  S420 and S460 only t <= 40 mm) and `beta_w` (0.8; 0.85; 0.9; 1.0; 1.0) of the weaker steel.
- `material_lookup` (D44): values taken from cited sources for each property, also ranges; a
  property with no source found is `null`, never estimated.
- Modes of D45: `collision` is a central collision in one dimension, signed velocities, impulse
  `J = m1 (v1_after - v1)`; `orbit` uses `G = 6.67430e-11 m3/(kg s2)` (CODATA 2018) with `M`,
  Kepler's law `T = 2 pi sqrt(a^3 / mu)` and the vis-viva equation `v^2 = mu (2/r - 1/a)`; `gyroscope`
  `T = I omega Omega_p` (slow precession); `flywheel` `Cs = (omega_max - omega_min) / omega_mean`
  with `omega_mean` the arithmetic mean and `dE = I Cs omega_mean^2`; disk `I = m R^2 / 2`, thin ring
  `I = m R^2`. `doppler` holds for waves in a medium at rest, `|v_source| < c`; `string` and `pipe` without
  end correction; `intensity` in free field with references 1 pW/m2 and 1 pW (ISO 1683).
  `impedance` with reactances `X_L = 2 pi f L`, `X_C = -1 / (2 pi f C)`; `transient` with the circuit at
  rest before the step (`charge`) or the capacitor charged to `V` (`discharge`).
- D46 operations: `thermal_stress` linear (`dL = alpha L dT`); `bar` is a bar with fixed
  ends (`sigma = -E alpha dT`) or between two rigid walls with a gap (stress only
  if `alpha L dT > gap`); `plate` is a plate restrained in both in-plane directions
  (`sigma = -E alpha dT / (1 - nu)`). `alpha` accepts `1/K`, `um/(m*K)`, `ppm/K`. `contact_hertz`
  holds for elastic, smooth, non-conforming bodies (contact area small compared with the radii), with
  `1/E* = (1 - nu1^2)/E1 + (1 - nu2^2)/E2`; spheres `a = (3 F R / (4 E*))^(1/3)`,
  `p0 = 3 F / (2 pi a^2)`, `d = a^2 / R`; cylinders `b = sqrt(4 F R / (pi L E*))`,
  `p0 = 2 F / (pi b L)`; `tau_max` is the numerical maximum of the principal shear stress
  on the axis (Johnson stresses 1985). `spring_helical`: `k = G d^4 / (8 D^3 Na)`, `tau` with the
  Bergsträsser factor (Shigley), `tau_wahl` with the Wahl one; total coils and solid
  length according to the end type; `f_n = (1/2) sqrt(k / m_active)` with the spring between two parallel
  planes; warning if the index `C` falls outside 4-12. `interference_fit`: Lamé thick cylinders in
  plane stress, hub and shaft of the same length, `delta` = shaft diameter minus
  bore diameter; `T = mu p pi d^2 L / 2`, `F_axial = mu p pi d L`;
  `dT_assembly = (delta + clearance) / (alpha_hub d)`. `strain_analysis`: plane strain with
  engineering shear strain `gxy`; `theta_p_deg` from `x` towards the direction of `e1`; rosette
  readings `e(t) = ex cos^2 t + ey sin^2 t + gxy sin t cos t`, three different angles less than 180
  degrees apart; stresses in plane stress.
- D48 operations: **abridged** CIAAW/IUPAC atomic weights, downloaded on 2026-11-24 (`data/atomic_weights.json`,
  118 elements, 84 with an abridged weight; for elements without stable isotopes an error), uncertainty
  of the molar mass as the sum of the uncertainties of the abridged weights. The balancing is the smallest
  integer vector of the kernel of the element-by-species matrix (SymPy); more than one kernel vector or coefficients
  not all positive are an error. `acid_base` solves the exact charge balance (cubic for
  weak acids and bases and for the buffer, quadratic for the strong ones) with the autoionisation of water, and
  also gives the textbook approximation (`pH_approx`, `pH_henderson`). Kinetics: integrated laws of
  order 0, 1, 2 with a single reactant; Arrhenius with CODATA `R`. Electrochemistry: Nernst with the natural
  logarithm, Faraday `n = Q / (z F)`, `dG = -n F E = -R T ln K`; `F` and `R` CODATA 2022.
- D60 operations: formulas from the Wikipedia page «Torsion (mechanics)» (table of sections: exact
  solutions for circle, annulus, ellipse and equilateral triangle; thin-strip sum; Bredt). The rectangle
  uses the Fourier series of the Prandtl stress function written here (the source says alpha comes «from a
  Fourier-series solution»), checked in the tests against finite differences and against the beta table of
  «Torsion constant». Derived here: triangle tau_max = 20 T / a^3 from the cubic stress function, wall
  stresses of open sections tau_i = T t_i / J.
- D59 operations: stiffness method taken from the Wikipedia page «Direct stiffness method»
  (member matrix `(E A / L) [c c^T, -c c^T; -c c^T, c c^T]` with the direction cosines `c`, assembly,
  solution on the free degrees of freedom). Pin-jointed members, loads at the nodes, small displacements (warning).
  Degree of static indeterminacy `m + r - d n` (d = 2 or 3); unstable structure = singular reduced matrix, error.
  Frames with bending are not here: the source writes their matrix only with symbols.
- D58 operations: formulas taken from the Wikipedia pages «Catenary» and «Sommerfeld number».
  Catenary: flexible, inextensible cable with uniform weight `w` per metre; `a` found with brentq
  from the relations of the source; for supports at different heights the vertex comes from
  `v = 2 a sinh((x1 + x2) / (2a)) sinh(H / (2a))` (calculated here), with a warning if it falls outside the
  span. Bearing: `S` with N in revolutions per second (with the angular speed `S_omega` = 2 pi S, as
  the source says), Petroff law for the centred, lightly loaded journal (warning).
- D57 operations: formulas taken from the Wikipedia pages «Four-bar linkage», «Piston
  motion equations» and «Epicyclic gearing». Classification of the four-bar linkage from the signs of T1, T2, T3
  (table of the source); with a zero term there is a warning (change point). Calculated by the server and
  indicated in the field `formula`: position of the four-bar linkage as the intersection of two circles (frame from
  (0, 0) to (g, 0); `assembly` chooses one of the two solutions), velocities from the differentiated
  closure equation (2x2 system), acute transmission angle between coupler and rocker, planet with
  `N_p = (N_r - N_s) / 2` (error if not an integer) and `N_p (w_p - w_c) = -N_s (w_s - w_c)`. Worm
  gears and bevel gears are not here: the pages of the source give no formulas.
- D55 and D56 operations: formulas taken from the Wikipedia pages «Coulomb's law»,
  «Capacitance», «Magnetic field», «Biot–Savart law», «Solenoid», «Ampère's force law», «Lorentz
  force», «Inductance» and «Faraday's law of induction»; CODATA 2022 constants from scipy (eps0, mu0).
  Homogeneous medium with `eps = eps_r eps0` and `mu = mu_r mu0`. The server states in the field `formula` the
  relations derived and not written in the source: cyclotron radius and period (Lorentz force and
  circular motion, non-relativistic, with a warning), inductance of the toroid with rectangular section
  (integrated flux of the toroid field), rotating coil and moving bar (Faraday's law). In the
  thin-wire formulas `Y` is 1 (uniform current) if not given, with a warning; `hf = true`
  uses the high-frequency forms of the source. Wheeler: error within 1 % for `l > 0.4 D` (warning).
- D54 operations: formulas taken from the Wikipedia pages «View factor», «Thermal
  radiation» and «Radiosity (radiometry)»; sigma = 5.670374419e-8 W/(m2 K4). View factors only
  for the infinitely long 2D geometries of the source (the widths act as areas in the
  reciprocity); the 3D ones are not here (the source refers to external tables). Two surfaces:
  formula of the cavity of two grey surfaces; with `general` it holds if 1 and 2 alone form the
  cavity (F11 = 1 - F12, warning), and the server rejects A1 F12 > A2. Shields between parallel plates:
  series resistances of the circuit of the source, `1/e1 + 1/e2 - 1 + N (2/e_s - 1)` per unit area,
  with the temperatures of the shields. Cavity of N surfaces: linear system of the radiosities; the server
  checks the summation rule (rows of F = 1 within 1e-6) and the reciprocity (within 1e-6 relative)
  and asks for at least one known temperature.
- D53 operations: formulas taken from the Wikipedia pages «NTU method», «Fin (extended
  surface)» and «Biot number». e-NTU: `Cr = Cmin / Cmax`, `NTU = U A / Cmin`,
  `Q = e Cmin (Th_in - Tc_in)`; with `Cr = 0` (one fluid changes phase) `e = 1 - exp(-NTU)` for every
  flow. Counterflow calculated in the stable form near `Cr = 1`. Cross flow with
  both unmixed: series of the polynomials `P_n` summed in logarithms, `NTU` up to 500. The
  inverses (NTU from effectiveness) are the formulas of the source inverted with algebra; for both
  unmixed and both mixed with brentq. With both mixed the effectiveness has a maximum:
  above the limit `1 / (1 + Cr)` there are two NTU, the server gives the smaller one in `NTU` and the other in
  `NTU_alt`, with a warning. The LMTD correction factor F and shell-and-tube exchangers are not here
  (no verified source). Constant cross-section fins: `m = sqrt(h P / (k A_c))`, the 4 tip conditions
  of the source (cases A-D), calculated without overflow for large `mL`; fin surface
  `A_f = P L`, plus `A_c` with the convective tip; overall efficiency
  `eta_o = Q_total / (h A_t theta_b)`. Transient: `L_c = V / A`, `Bi = h L_c / k`,
  `tau = rho cp V / (h A)`; warning above `Bi = 0.1` and without `k`.
- D52 operations: correlations taken from the Wikipedia pages «Nusselt number»,
  «Churchill–Bernstein equation», «Heat transfer coefficient» and «Reynolds number», which cite
  Incropera and the original papers. Laminar flat plate `Nu_L = 0.664 Re^1/2 Pr^1/3` with a
  warning above `Re = 5e5` (transition); the turbulent moving plate is not here (no verified
  source). Cylinder: Churchill-Bernstein; forced sphere: Faeth (`Re < 1800`); developed laminar
  pipe 3.66 or 4.36 below `Re = 2300`, then Gnielinski with the Filonenko `f` (default),
  Dittus-Boelter (`n` = 0.4 if the fluid is heated, deduced from `T_s > T_inf` if `heating` is missing),
  Sieder-Tate. Vertical wall: Churchill-Chu laminar below `Ra = 1e9`, the general form
  above. Horizontal plate: `L = A / P`, values from Incropera p. 577 according to the hot side.
  Horizontal cylinder: Churchill-Chu; natural sphere: Yuge (Pr about 1); horizontal layer
  heated from below: Globe-Dropkin. Outside the validity range there is a warning, the calculation goes on.
- D51 operations: ideal-gas model of ASHRAE Handbook - Fundamentals (2017) ch. 1,
  written from scratch: `W = 0.621945 p_w / (p - p_w)`, `h = 1.006 t + W (2501 + 1.86 t)` kJ/kg of
  dry air, `v = 287.042 T (1 + W / 0.621945) / p`. The saturation pressure p_ws comes
  from Eq. 30 of IAPWS-IF97, not from the Hyland-Wexler formula: measured deviation between the two at
  most 0.0176 % from 0 to 100 °C. Thermodynamic wet bulb from the adiabatic saturation balance
  with liquid water `h_w = 4.186 t*`, solved with `brentq`; dew point with
  Eq. 31 of IF97. Range from 0 °C to 200 °C: below 0 °C the saturation over ice would be needed,
  which is not here (dew point and wet bulb below 0 °C give `null` with a warning). Enhancement factor
  neglected, as in ASHRAE. Cooling coil: if T2 is below the dew point the outlet is saturated (or has
  `RH2`), the heat includes the condensate that leaves at T2; negative `Q` = heat removed.
  Evaporative cooling at constant wet bulb, `t2 = t1 - eta (t1 - t_wb)`. States beyond
  saturation (fog) give `INVALID_ARGUMENT`.
- D50 operations: IAPWS-IF97 (IAPWS R7-97(2012)); coefficients of tables 1, 2, 10, 11,
  30, 34, 37 and 38 in `tools/if97_data.py`, generated from the official PDF (exponents read from the glyphs).
  Validity: 273.15 K <= T <= 1,073.15 K with p <= 100 MPa; up to 2,273.15 K with p <= 50 MPa;
  outside `INVALID_ARGUMENT` (below 0 °C there is ice). Region from (p, T) with p_s (Eq. 30) and the
  B23 boundary (Eq. 5). Density of region 3 with `brentq` on the isotherm: densest root for the
  liquid, least dense for the vapour. Saturation in region 3 with p_s of Eq. 30 and the two
  roots of Eq. 28 (like Table 44 of the document). Inputs (p, h), (p, s), (p, v), (T, v)
  inverted with `brentq` on the basic equations, without the backward equations; mixture if the
  value falls between saturated liquid and vapour (relative margin 1e-12, the results have 15 digits).
  On the saturation line (p, T) gives the vapour, with a warning within 0.01 %. Zero of internal
  energy and entropy: saturated liquid at the triple point (IF97 convention). Rankine cycle: 1
  saturated liquid at `p_low`, 2 pump outlet, 3 boiler outlet, turbine with isentropic
  efficiency, optional reheat (states 4 and 5); `efficiency_carnot` between the
  condenser temperature and the highest of the cycle; warning if the exit quality is below
  0.88. For ideal-gas cycles `thermo_cycle` remains. Not included: viscosity and thermal
  conductivity (other IAPWS releases), metastable states and ice.
- D49 operations: data from AME2020 and NUBASE2020 (`data/nuclides.json.gz`, 5,383 nuclides:
  3,558 ground states and 1,825 isomers; CC BY 3.0 licence of the papers, attribution in
  `NOTICE`). Atomic mass excesses: AME2020 for ground states, ground state plus
  excitation energy for isomers. Binding energy `B = Z Delta(1H) + N Delta(n) - Delta`
  (atomic masses, as in AME2020). Q and thresholds with nuclear masses `M_atom - Z m_e`; electrons and
  positrons counted explicitly; the binding of the electrons is neglected (for 4 p -> alpha
  it is 24.6 eV out of 24.687 MeV). Uncertainty of Q as a quadratic sum without correlations. Relativistic
  threshold with the target at rest; two-body decays with relativistic energies.
  The years of NUBASE2020 are tropical (365.2422 d); the years written in the parameters (`y`, `a`,
  `ky`, `My`) are Julian (365.25 d): difference 2.1e-5 relative. Two-member chains with
  Bateman; `secular` equilibrium if `lambda1 / lambda2 < 0.01`. Modern physics with the CODATA 2022
  constants and exact relativistic formulas; hydrogen-like with a nucleus of infinite mass, or
  with the reduced mass if `nuclide` is present; wavelengths in vacuum. Black-body fraction in
  a band with the dimensionless Planck integral (`quad`).

Verification of the formulas (D39): every operation is tested with an independent method. Beams against
SymPy `Beam` (singularity functions) on 8 cases; Von Mises from the eigenvalues against the formula
by components; Lamé with the equilibrium of half a tube and half a sphere; minimum shaft diameter
recomputing the stress; K of the fixed-pinned case from the root of `tan(x) = x`. Area B:
projectile and vibrations against the numerical integration of the equations of motion (`solve_ivp` with
impact event, damping from the peaks, steady-state amplitude); belt length from the tangent
points; contact ratio from the intersections of the line of action with the addendum
circles; bearing life with the round trip of `C_required`. Area C: laminar losses
against Hagen-Poiseuille; Colebrook `f` against the explicit formulas of Haaland and
Swamee-Jain (within 2 %); exchanger area against the numerical integration of the balance
along the area, in parallel flow and in counterflow; layered wall with series resistances.
Area D: filters against the complex impedance divider; cut-off frequency at -3 dB;
Clarke-Park with balanced three-phase currents, round trip and power conservation;
second order against `solve_ivp` (overshoot, `ts`, `tr`); margins on cases with a closed
solution; Ziegler-Nichols against the tables. Areas E and F (D43): force on a plane wall against the numerical integral of the pressure on the
surface; buoyancy against the force equilibrium solved with `brentq`; affinity against the
dimensionless coefficients `Q / (n D^3)` and `g H / (n^2 D^2)`; Manning depth fed back into the
formula and critical depth against the numerical minimum of the specific energy; weirs against
the integral of the Torricelli velocity over the head; pressure meters against Bernoulli and
continuity solved with SymPy; isentropic flow with the continuity calculated from `T`, `p`, `V`;
normal shock against the conservation of mass, momentum and energy; critical flow rate
against the numerical maximum of the isentropic flow rate; work of the processes against the numerical
integral of `p dV`; `dS` against the integral of `dQ / T`; cycles against the sum of works and
heats state by state; mixture with a zero heat balance. Strength of materials without tables (D46): thermal stresses against plane Hooke's law solved as a linear system and the compatibility solved with `brentq`; Hertz against the force-approach relation inverted with `brentq` and the integral of the pressure over the contact area; spring stiffness against the torsion energy integrated along the wire (Castigliano); interference pressure against the Lamé radial displacements at the contact solved with `brentq`; principal strains against the eigenvalues of the tensor (numpy) and rosettes against the readings rebuilt from the tensor. Chemistry (D48): weights of the abridged table against the standard table (same interval); formulas against atom counting; balancing against the conservation of each element; pH against the root of the charge balance found with `brentq`; integrated laws against `solve_ivp`; Nernst against `dG = -n F E`; numerical examples from PubChem, OpenStax, LibreTexts and Chem1 in the tests. Nuclear and modern physics (D49): binding energy from atomic masses in u against the B/A published by AME2020; Q of the proton-proton chain against the CODATA masses of proton, alpha and electron (difference equal to the binding of the electrons); Q of alpha decays against the binding energies; threshold against the invariant mass; decays against `solve_ivp`; maximum of the daughter against `minimize_scalar`; Compton against the conservation of energy and momentum; Wien against the numerical maximum of Planck and the band against the integral in wavelength; composed Lorentz transformations against the velocity addition; velocity addition against the rapidities; numerical examples from OpenStax in the tests. Water and steam (D50): IF97 verification tables (5, 15, 33, 35, 36, 42 and the B23 point) to the 9 published digits; inconsistencies at the boundaries 1/3, 2/3 and 2/5 below the maxima of Table 43 and on the saturation line below those of Table 44; cp and v against the finite differences of h and g; cv of region 3 against the derivative of u; inversions (p, h), (p, s), (p, v), (T, v) against the direct state; Rankine against the energy balance and the isentropic transformations. Psychrometrics (D51): 6 states against PsychroLib 2.5.0 (maximum measured deviations: W 2.5e-4 relative, h 1.2e-4, dew point 0.0011 K, wet bulb 0.00077 K, all due to p_ws); state rebuilt from wet bulb, dew point, enthalpy and W; adiabatic saturation balance; mixture, coil and evaporative cooling against the balances of dry air, water and energy. Convection (D52): laminar plate against the numerical integral of the local coefficient; conduction limit of the sphere (Nu = 2); laminar pipe against the exact value 3.65679 (OEIS A282581); Gnielinski at Pr = 1 against the Reynolds analogy; Sieder-Tate viscosity ratio against the example of the source; Grashof and Rayleigh recomputed from the definitions. Heat exchangers, fins and transient (D53): parallel flow and counterflow against solve_ivp and solve_bvp; cross flow against a numerical grid of 100 x 100 and 200 x 200 cells; both mixed against the mean-temperature model; `rating` against the operation `heat_transfer` mode `lmtd`; fins against solve_bvp and the energy balance integrated with quad; transient against solve_ivp. Radiation (D54): 2D view factors against the integral of the definition (kernel cos f1 cos f2 / (2 r) of long strips, dblquad); equal perpendicular plates against plates inclined at 90 degrees; two surfaces against the radiosity system; three surfaces with one re-radiating against the equivalent circuit; shields against the series resistances. Electromagnetism (D55, D56): field of several charges against the numerical gradient of the potential; capacitance of cylinders and spheres against the integrated potential; wire and wall against two wires with the method of images; loop, wire and finite solenoid against the Biot-Savart law integrated with quad; force between wires against B I L; cyclotron against solve_ivp; inductances of toroid and coaxial cable against the integrated flux linkage and magnetic energy; rotating coil against the numerical derivative of the flux. Linkages and gear trains (D57): four-bar positions against the member lengths for 24 angles; classification against the behaviour (full rotation or lock-up); velocities against finite differences; slider-crank against numerical derivatives; numerical examples of the source for the gear train and the differential; planet against the two meshes. Catenary and bearings (D58): length against the arc-length integral; heights and tensions of the supports against equilibrium; small sag against the parabola; Petroff torque against T = f W r and against the integrated shear stress. Trusses (D59): forces and reactions against the method of joints; displacement against virtual work with a unit load; elastic energy against the work of the loads (Clapeyron); global equilibrium of the indeterminate truss; 3D tripod against the equilibrium of the joint. Torsion (D60): ellipse and triangle against the Prandtl stress function written in the test (Laplacian checked by finite differences, J = 2 int phi dA by dblquad, tau = |grad phi| on the boundary); rectangle against finite differences of the Prandtl equation with Richardson extrapolation and against the beta table of the source; thin walls against the shear strain energy; thin closed tube against the exact annulus; circle against `shaft_torsion_bending`.

---

## 13. Start-up

```powershell
uv run oce-math-mcp
```

```powershell
uv run oce-math-mcp --http --host 127.0.0.1 --port 8012
```

```powershell
uv run oce-math-mcp --dump-schemas
```

`--dump-schemas` prints the schemas of the listed tools (the drawers of `OCE_MATH_LEVELS`, or the
10 tools of section 14 with `OCE_MATH_TOOLSET=classic`).
`--dump-schemas --format openai` prints it in the `{"type": "function", "function": {...}}` format
used in the datasets.

`mix_v4` dataset plan (Pillar 1): the examples use these 10 schemas; the tool answers come
from the real server (D12). The TIR datasets (NuminaMath-TIR,
OpenMathReasoning-tir) become calls to `python_sandbox` after measuring how many examples
the interpreter runs without errors.

---

## 14. JSON-Schema contract (identical to `oce_math_mcp_tools.json`)

<!-- SCHEMAS-START -->
```json
[
  {
    "name": "math_eval",
    "description": "Exact arithmetic and scalar functions: Decimal/Fraction/float modes, logs, roots, trig in rad and deg, hyperbolic, combinatorics, statistics and distributions, Italian finance (VAT, withholding, loans, NPV, IRR, DCF), unit conversion, CODATA physical constants via const(\"h\").",
    "parameters": {
      "type": "object",
      "properties": {
        "expr": {"type": "string"},
        "variables": {"type": "object"},
        "exact_mode": {"type": "string", "enum": ["float", "decimal", "fraction"], "default": "decimal"},
        "precision": {"type": "integer", "default": 6, "minimum": 0, "maximum": 30},
        "show_steps": {"type": "boolean", "default": false, "description": "Add numbered steps to result.steps."}
      },
      "required": ["expr"]
    }
  },
  {
    "name": "math_solve",
    "description": "Symbolic math with SymPy plus SciPy/NumPy: equations, systems, inequalities, derivatives, integrals (single, multiple, line, surface), limits, series, function study, vector calculus, Lagrange, ODE, Laplace, Fourier/FFT, Riccati LQR, linear algebra, sums, recurrences, polynomials, complex numbers, thermodynamic potentials and Maxwell relations from U, H, A, G, S, Omega or an equation of state, with the Joule-Thomson coefficient and, with N, the chemical potential and its Maxwell relations, quantum wavefunctions (probability density and current, probability of a region, momentum space, Schroedinger check), Lagrangian mechanics (Euler-Lagrange equations, generalized momenta, Hamiltonian and Hamilton's equations, action along a path), central-force orbits with the Binet equation (force law from an orbit, orbit from a force law), the first Born approximation of scattering by a central potential V(r) (amplitude and cross section in q or theta, a Coulomb tail regularized; numbers for any V(r), Woods-Saxon too, with at). Results are self-verified.",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "solve", "solve_system", "inequality", "diff", "partial_diff",
            "integrate", "multi_integrate", "line_integral", "surface_integral", "limit", "series",
            "function_study", "simplify", "factor", "expand", "partial_fractions",
            "gradient", "divergence", "curl", "laplacian", "jacobian", "hessian",
            "lagrange_optimize", "ode", "laplace", "inv_laplace", "fourier_fft",
            "riccati_lqr", "matrix", "optimize_num", "complex_ops",
            "summation", "recurrence", "polynomial", "thermo_relations", "wavefunction", "lagrangian", "central_force", "born_scattering"
          ]
        },
        "expr": {"type": "string", "description": "Scalar expression, equation with '=', or ';'-separated equations/vector components."},
        "vector_field": {"type": "array", "items": {"type": "string"}, "description": "3D/nD vector field [Fx, Fy, Fz] for divergence/curl/jacobian/line_integral/surface_integral."},
        "constraints": {"type": "array", "items": {"type": "string"}, "description": "Equality/inequality constraints for lagrange_optimize / optimize_num."},
        "variables": {"type": "array", "items": {"type": "string"}, "description": "Variables of expr; for lagrangian the generalized coordinates, functions of t, with x' for dx/dt in expr (e.g. [\"x\", \"theta\"])."},
        "order": {"type": "integer", "default": 1},
        "bounds": {"type": "array", "description": "[a, b] for integrate/summation, [point, dir] for limit, [x0] for series, [[x,a,b],[y,c,d],...] for multi_integrate/surface_integral, [t0, t1] for numeric ode, [t1, t2] for the action of lagrangian."},
        "ics": {"type": "object", "description": "Initial conditions for ODE e.g. {'y(0)': 1, \"y'(0)\": 0} or recurrence e.g. {'a(0)': 0, 'a(1)': 1}, or u = 1/r for central_force e.g. {'u(0)': 0.5, \"u'(0)\": 0}."},
        "matrix_a": {"type": "array"},
        "matrix_b": {"type": "array"},
        "matrix_q": {"type": "array", "description": "State weight Q for riccati_lqr."},
        "matrix_r": {"type": "array", "description": "Control weight R for riccati_lqr."},
        "matrix_op": {
          "type": "string",
          "enum": ["det", "inv", "pinv", "cofactor", "projection", "norm_p", "transpose", "rank", "rref", "lu", "qr", "svd", "cholesky", "eigenvals", "eigenvects", "solve", "multiply"]
        },
        "poly_op": {
          "type": "string",
          "enum": ["roots", "nroots", "factor_list", "discriminant", "resultant", "gcd", "vieta", "coeffs", "degree"],
          "default": "roots",
          "description": "Sub-operation for polynomial."
        },
        "potential": {"type": "string", "enum": ["U", "H", "A", "G", "S", "Omega", "eos"], "description": "For thermo_relations: what expr is. U(S, V), H(S, p), A(T, V), G(T, p), S(U, V, N), the grand potential Omega(T, V, mu), or eos = an equation of state p(V, T). N (amount) is optional in U, H, A, G and gives mu. Other names in expr are constants."},
        "potential_energy": {"type": "string", "description": "For born_scattering: the central potential V(r), r the distance, every other name a positive constant (q, k, theta, mu, hbar are names of the result), e.g. \"-V0*exp(-r/a)/r\"; a Coulomb tail L/r is regularized with exp(-epsilon*r). For lagrangian: V(q, q', t), with kinetic_energy (L = T - V). For wavefunction: V of the space variables (and t); gives result.schrodinger (energy of an eigenstate, or the residual of the time-dependent equation when expr has t)."},
        "momentum_space": {"type": "boolean", "default": false, "description": "For wavefunction: add the momentum-space wavefunction Phi(p_x, ...)."},
        "masses": {"type": "array", "items": {"type": "string"}, "description": "For wavefunction: one mass for each space variable, expressions of positive constants (e.g. [\"m1\", \"m1\", \"m1\", \"m2\", \"m2\", \"m2\"] for two particles in 3D); without it every variable has the mass m."},
        "kinetic_energy": {"type": "string", "description": "For lagrangian, instead of expr: the kinetic energy T(q, q', t), e.g. \"m*(r'**2 + r**2*phi'**2)/2\"; L = T - potential_energy."},
        "path": {"type": "object", "description": "For lagrangian: a path {coordinate: expression of t}, e.g. {\"x\": \"A*cos(w*t)\"}, with bounds [t1, t2]: gives result.action (S = integral of L dt and whether the path is stationary)."},
        "orbit": {"type": "string", "description": "For central_force: the orbit r(theta), e.g. \"p/(1 + e*cos(theta))\"; gives the force law F(r). mu is the (reduced) mass, l the angular momentum, other names positive constants."},
        "force": {"type": "string", "description": "For central_force: the force F(r), negative = attractive, e.g. \"-k/r**2\"; gives the orbit r(theta) from the Binet equation u'' + u = -mu F/(l^2 u^2), u = 1/r, when it is linear in u."},
        "at": {"type": "object", "description": "A point {name: number}. diff, partial_diff, gradient, divergence, curl, laplacian, jacobian, hessian: adds result.value there. For thermo_relations: numbers for the symbols, e.g. {\"T\": 300, \"V\": 0.0224, \"n\": 1, \"R\": 8.314462618}; adds result.values. For born_scattering: numbers > 0 for every constant of V, mu, hbar and q (or k and theta in radians), e.g. {\"V0\": 50, \"a\": 1.2, \"mu\": 1, \"hbar\": 1, \"q\": 0.8}: gives result.values (q, f, dsigma_dOmega) from the numerical integral, without the closed form."},
        "coords": {"type": "string", "enum": ["cartesian", "polar", "cylindrical", "spherical"], "default": "cartesian", "description": "Coordinate system for multi_integrate (Jacobian added automatically)."},
        "time": {"type": "string", "enum": ["continuous", "discrete"], "default": "continuous", "description": "CARE or DARE for riccati_lqr."},
        "domain": {"type": "string", "enum": ["real", "complex", "positive", "integer"], "default": "real", "description": "Domain of the unknowns for solve; for lagrangian the constants are real (default) or positive (masses, lengths, c: simpler square roots)."},
        "numeric_samples": {"type": "array", "items": {"type": "number"}, "description": "Signal array for fourier_fft, initial guess for optimize_num."},
        "show_steps": {"type": "boolean", "default": false, "description": "Add numbered steps to result.steps."}
      },
      "required": ["operation"]
    }
  },
  {
    "name": "number_theory",
    "description": "Integer and modular arithmetic with exact big integers: primality, factorization, divisors, totient, Mobius, primes, gcd/lcm/extended gcd, modular power/inverse/square root/log, primitive roots, Legendre/Jacobi, CRT, Diophantine equations, continued fractions, partitions, digits.",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "is_prime", "factorint", "divisors", "totient", "mobius",
            "next_prime", "prev_prime", "nth_prime", "prime_pi", "primerange",
            "gcd", "lcm", "gcd_ext", "mod_pow", "mod_inv", "sqrt_mod", "discrete_log",
            "primitive_root", "multiplicative_order", "legendre", "jacobi",
            "crt", "diophantine", "continued_fraction", "partitions", "digits"
          ]
        },
        "n": {"type": ["integer", "string"], "description": "Main integer (decimal string allowed for big numbers)."},
        "m": {"type": ["integer", "string"], "description": "Second integer or modulus."},
        "k": {"type": ["integer", "string"], "description": "Exponent, index or base."},
        "values": {"type": "array", "items": {"type": ["integer", "string"]}, "description": "Integers for gcd/lcm, residues for crt."},
        "moduli": {"type": "array", "items": {"type": ["integer", "string"]}, "description": "Moduli for crt."},
        "expr": {"type": "string", "description": "Equation for diophantine; number for continued_fraction (e.g. 'sqrt(7)', '415/93')."},
        "variables": {"type": "array", "items": {"type": "string"}},
        "limit": {"type": "integer", "default": 1000, "minimum": 1, "maximum": 10000, "description": "Max listed items."},
        "show_steps": {"type": "boolean", "default": false, "description": "Add numbered steps to result.steps."}
      },
      "required": ["operation"]
    }
  },
  {
    "name": "math_numeric",
    "description": "Numerical math with mpmath, SciPy and NumPy: arbitrary precision evaluation (up to 1000 digits), infinite sums, numerical integrals, roots, constrained and global optimization, linear and integer programming, ODE initial value problems with events (stop when an expression reaches zero), polynomial roots, closed-form identification of constants, curve fitting, function plots as SVG with a table of points and the breaks found (jumps, asymptotes, holes, domain edges).",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": ["evalf", "nsum", "quad", "root", "minimize", "linprog", "ode_ivp", "polyroots", "identify", "curve_fit", "plot"]
        },
        "expr": {"type": "string", "description": "Expression, equation with '=', ';'-separated equations, ';'-separated ODE right-hand sides, or for plot up to 5 ';'-separated functions of one variable ('y = ...' allowed)."},
        "variables": {"type": "array", "items": {"type": "string"}},
        "bounds": {"type": "array", "description": "[a, b] or [[x,a,b],...] for quad/nsum, [lo, hi] bracket for root, [[lo, hi], ...] per variable for minimize/linprog, [t0, t1] for ode_ivp, finite [a, b] x range for plot."},
        "y_bounds": {"type": "array", "minItems": 2, "maxItems": 2, "description": "plot: [low, high] of the y window; chosen from the values when missing."},
        "x0": {"type": "array", "items": {"type": "number"}, "description": "Initial guess, or initial state for ode_ivp."},
        "constraints": {"type": "array", "items": {"type": "string"}, "description": "Constraints like 'x + y <= 4' or 'x*y = 1'."},
        "digits": {"type": "integer", "default": 15, "minimum": 1, "maximum": 1000},
        "method": {
          "type": "string",
          "enum": ["auto", "SLSQP", "trust-constr", "Nelder-Mead", "Powell", "BFGS", "L-BFGS-B", "differential_evolution", "brentq", "hybr", "RK45", "DOP853", "Radau", "BDF", "LSODA"],
          "default": "auto"
        },
        "direction": {"type": "string", "enum": ["minimize", "maximize"], "default": "minimize"},
        "integer": {"type": "boolean", "default": false, "description": "linprog: all variables integer (MILP)."},
        "data_x": {"type": "array", "items": {"type": "number"}},
        "data_y": {"type": "array", "items": {"type": "number"}},
        "samples": {"type": "integer", "default": 11, "minimum": 2, "maximum": 1001, "description": "Output points for ode_ivp; rows of the table for plot."},
        "events": {"type": "array", "maxItems": 10, "items": {"type": "object", "properties": {"expr": {"type": "string"}, "direction": {"type": "string", "enum": ["both", "rising", "falling"], "default": "both"}, "terminal": {"type": "boolean", "default": true}}, "required": ["expr"]}, "description": "ode_ivp only: zero crossings of expressions in the variables. A terminal event stops the integration; a zero exactly at t0 does not count. Example: [{\"expr\": \"y\", \"direction\": \"falling\"}] stops when y comes down to 0."}
      },
      "required": ["operation"]
    }
  },
  {
    "name": "math_verify",
    "description": "Check an answer before giving it: symbolic and random-point equivalence of two expressions, substitution of a solution into equations, derivative and antiderivative checks, numeric comparison with tolerance, counterexample search for inequalities, dimensional check of a formula with units (check_units).",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": ["equivalent", "check_solution", "check_derivative", "check_antiderivative", "check_numeric", "check_inequality", "check_units"]
        },
        "expr": {"type": "string", "description": "Expression, ';'-separated equations, or inequality to check."},
        "expected": {"type": "string", "description": "Claimed result to compare with; for check_units the expected unit of the expression, e.g. \"N\"."},
        "variables": {"type": "array", "items": {"type": "string"}},
        "solution": {"type": "object", "description": "Claimed solution: values e.g. {'x': '2', 'y': '-1/3'}, or functions for a differential equation written with diff(), e.g. {'y': 'exp(x)'} for diff(y, x) - y = 0."},
        "tolerance": {"type": "number", "default": 1e-9},
        "samples": {"type": "integer", "default": 64, "minimum": 1, "maximum": 1000},
        "domain": {"type": "string", "enum": ["real", "complex", "positive", "integer"], "default": "real"},
        "units": {"type": "object", "description": "check_units: unit of each variable, e.g. {\"F\": \"N\", \"rho\": \"kg/m^3\", \"v\": \"m/s\", \"Cd\": \"1\"}; SI prefixes allowed (kN, MPa, mA); degC for Celsius, \"C\" is the coulomb."}
      },
      "required": ["operation", "expr"]
    }
  },
  {
    "name": "python_sandbox",
    "description": "Run a short Python program in a restricted interpreter for problems no other tool covers (counting, brute force, sequences, multi-step computations). Allowed imports: math, cmath, fractions, decimal, itertools, functools, collections, statistics, random, heapq, bisect, sympy, numpy, scipy, mpmath. No files, no network, 5 s limit. Returns printed output and the value of the last expression.",
    "parameters": {
      "type": "object",
      "properties": {
        "code": {"type": "string", "description": "Python source, max 8000 characters. Use print() or end with an expression."}
      },
      "required": ["code"]
    }
  },
  {
    "name": "lean_check",
    "description": "Check a formal proof in Lean 4 with Mathlib. Returns whether it compiles without errors, without sorry and with only the standard axioms, with Lean messages. Code that runs programs (#eval, run_cmd, elab, macro), new axioms and native_decide are rejected. 60 s limit.",
    "parameters": {
      "type": "object",
      "properties": {
        "code": {"type": "string", "description": "Lean 4 source, max 20000 characters. 'import Mathlib' is added if no import is present."},
        "allow_sorry": {"type": "boolean", "default": false}
      },
      "required": ["code"]
    }
  },
  {
    "name": "date_calc",
    "description": "Dates and times in the Italian calendar (Europe/Rome): exact age (also in months and weeks), weekday, differences (days, business days, real elapsed hours across DST) and additions, relative dates, events with DST offsets and reminders, recurring events, time zone conversion, invoice due dates (DFFM), month calendar, Italian national holidays including Easter and Easter Monday.",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": ["now", "age", "weekday", "diff", "add", "resolve_relative", "event_schedule", "invoice_due", "month_calendar", "holidays", "recurring", "convert_tz"]
        },
        "date": {"type": "string"},
        "birth_date": {"type": "string"},
        "ref_date": {"type": "string"},
        "end_date": {"type": "string"},
        "years": {"type": "integer", "default": 0},
        "months": {"type": "integer", "default": 0},
        "weeks": {"type": "integer", "default": 0},
        "days": {"type": "integer", "default": 0},
        "hours": {"type": "integer", "default": 0},
        "minutes": {"type": "integer", "default": 0},
        "business_days": {"type": "boolean", "default": false},
        "target_weekday": {"type": "string", "enum": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]},
        "which": {"type": "string", "enum": ["next", "previous", "this_week", "next_week", "nth_next"], "default": "next"},
        "nth": {"type": "integer", "default": 1},
        "duration_minutes": {"type": "integer", "default": 60},
        "reminders_before": {"type": "array", "items": {"type": "string"}},
        "dffm_days": {"type": "integer"},
        "timezone": {"type": "string", "default": "Europe/Rome"},
        "to_timezone": {"type": "string", "description": "Target IANA zone for convert_tz, e.g. 'America/New_York'."},
        "count": {"type": "integer", "minimum": 1, "maximum": 1000, "description": "Number of occurrences for recurring."},
        "month_week": {"type": "integer", "enum": [1, 2, 3, 4, 5, -1], "description": "recurring monthly by weekday: 1 = first, -1 = last target_weekday of the month."}
      },
      "required": ["operation"]
    }
  },
  {
    "name": "geom3d_calc",
    "description": "3D geometry for CAD, CNC and robotics: vector operations, angles, rotations (Euler, axis-angle), 4x4 homogeneous transforms, quaternions, Denavit-Hartenberg forward kinematics, distances and intersections, cylindrical and spherical coordinates, bolt holes, solid and cross-section properties. For 3D drawing: 2D sketch profiles, circles through 3 points, fillets, triangle solving, curves as point lists (helix, involute, spline, parametric), CAD pick points on faces and edges, patterns, point clouds, mesh and composite part checks (volume, centroid, bounding box). Robotics (D124): forward and inverse kinematics with classic or modified DH, Jacobian and singularities, Newton-Euler dynamics, joint and Cartesian trajectories, differential-drive wheeled robots. CNC (D125): Taylor tool life, theoretical surface finish, G2/G3 arcs, tool radius offset, ISO metric threads and thread milling, 5-axis rotary angles.",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "vec_ops", "angle_between", "rotate_point", "transform_4x4", "quat_euler",
            "dh_kinematics", "point_plane_distance", "line_plane_intersect",
            "point_line_distance", "coord_convert", "pcd_holes",
            "solid_properties", "section_properties",
            "polygon_2d", "circle_3pts", "arc_fillet", "triangle_solve", "curve_points",
            "intersect", "feature_points", "pattern", "point_cloud", "mesh_properties",
            "composite_properties", "robot_fk", "robot_jacobian", "robot_ik", "robot_dynamics",
            "trajectory", "mobile_robot", "tool_life", "surface_finish", "gcode_arc",
            "toolpath_offset", "thread_geometry", "five_axis"
          ]
        },
        "v1": {"type": "array", "items": {"type": "number"}},
        "v2": {"type": "array", "items": {"type": "number"}},
        "plane_point": {"type": "array", "items": {"type": "number"}},
        "plane_normal": {"type": "array", "items": {"type": "number"}},
        "angles_deg": {"type": "array", "items": {"type": "number"}},
        "axis": {"type": "array", "items": {"type": "number"}},
        "translation": {"type": "array", "items": {"type": "number"}},
        "quat": {"type": "array", "items": {"type": "number"}},
        "dh_table": {"type": "array", "description": "List of [a, alpha_deg, d, theta_deg] rows for dh_kinematics."},
        "coord_from": {"type": "string", "enum": ["cartesian", "cylindrical", "spherical"]},
        "coord_to": {"type": "string", "enum": ["cartesian", "cylindrical", "spherical"]},
        "params": {"type": "object"},
        "show_steps": {"type": "boolean", "default": false, "description": "Add numbered steps to result.steps."}
      },
      "required": ["operation"]
    }
  },
  {
    "name": "eng_calc",
    "description": "Engineering design formulas: strength of materials (Hooke, beams, shafts, Von Mises/Tresca, Euler buckling, fatigue, pressure vessels, bolts, welds), machine design (dynamics, vibrations, gears, bearings L10, belts, CNC cutting), fluids and heat (pipes, drag/lift, heat transfer, heatsinks), electrical and control (AC/DC with resistors, conductances and coupled inductors, RLC filters, Clarke/Park, second-order systems, PID, optics, acoustics), material properties; hydrostatics, pumps and hydraulic cylinders, open channels (Manning), flow meters and weirs, compressible flow (isentropic with the Mach angle, normal shock, choked), ideal gas states and processes, thermodynamic cycles (Carnot, Otto, Diesel, Brayton), calorimetry; thermal stresses, Hertz contact, helical compression springs, interference (press and shrink) fits, strain transformation and strain-gauge rosettes; CODATA physical constants; chemistry (molar mass from a formula, balancing and stoichiometry, pH of strong and weak acids and bases and buffers, dilution and molarity, Arrhenius and integrated rate laws, Nernst, Faraday electrolysis, Gibbs energy and K, ionic strength); nuclear physics (AME2020/NUBASE2020 nuclide data: masses, binding energy, half-lives, decay modes, nuclear radius r0 A^(1/3) and the semi-empirical mass formula, also for nuclei outside the table; radioactive decay law, activity, parent-daughter chains; reaction and decay Q-values with conservation checks and thresholds); modern physics (photon, photoelectric effect, Compton, relativistic de Broglie wavelength, hydrogen-like atoms, blackbody, uncertainty principle, Cherenkov radiation); special relativity (gamma, energy and momentum, time dilation, length contraction, velocity addition, Doppler, Lorentz transformation, mass-energy); water and steam with IAPWS-IF97 (state from (p,T), (p,x), (T,x), (p,h), (p,s), (p,v), (T,v); saturation tables; Rankine cycle with pump and turbine efficiencies and reheat); psychrometrics of moist air (state from dry bulb and relative humidity, humidity ratio, wet bulb, dew point or enthalpy; mixing of two streams; heating and cooling coils with condensate; evaporative cooling); convection heat transfer coefficients from Nusselt correlations (laminar flat plate, cylinder in crossflow, sphere, pipe flow laminar and turbulent with Gnielinski, Dittus-Boelter, Sieder-Tate; natural convection on vertical and horizontal plates, horizontal cylinders, spheres and horizontal enclosures); heat exchangers with the effectiveness-NTU method (parallel, counter, crossflow mixed and unmixed, phase change; rating and sizing); straight fins of uniform cross-section with the four tip conditions, fin efficiency and overall efficiency of fin arrays; lumped-capacitance transient with the Biot number check); radiation exchange between gray diffuse surfaces (2D view factors, two-surface enclosures and parallel plates with radiation shields, N-surface enclosures with the radiosity method); electrostatics (Coulomb's law, field, potential and energy of point charges, capacitance of parallel plates, coaxial and eccentric cylinders, parallel wires, wire near a wall, concentric spheres, isolated sphere and disc, capacitor combinations, electric dipole: torque, energy, field and potential); magnetism (field of a straight wire, loop, finite and long solenoid, toroid; force between parallel wires and on a wire; Lorentz force and cyclotron motion); inductance of solenoids, toroids, coaxial cables, straight wires, loops, rectangles, wire pairs and Wheeler coils; electromagnetic induction (Faraday flux change, rotating coil, moving rod); linkages (Grashof condition and the eight-case classification of four-bar linkages, four-bar position and velocity, slider-crank piston motion, quick-return time ratio) and planetary gear trains (Willis relation, planet speed, differential); catenary cables (from span and length with level or unequal supports, from sag, from horizontal tension) and journal bearings (Sommerfeld number, Petroff friction torque and power loss); pin-jointed 2D and 3D trusses with the direct stiffness method (member forces and stresses, reactions, nodal displacements, strain energy, degree of static indeterminacy); torsion of non-circular sections (circle, annulus, ellipse, equilateral triangle, rectangle by Fourier series, thin-walled open and closed sections by Bredt: torsion constant, maximum shear stress, twist angle); geometric optics (thick lenses, mirrors, refracting surfaces, lens pairs) and wave optics (Malus, Brewster, Fresnel, slits, gratings, thin films, Rayleigh); practical electronics (LED resistor, op-amp circuits, Wheatstone bridge, 555 timer, thermistors); friction in simple machines (inclined plane, leadscrew, rolling resistance); electric machines (transformer, DC, induction and synchronous motors); thin circular and rectangular plates; continuous beams (three moments); local losses at sudden changes of section (Borda-Carnot); stress concentration at holes (Kirsch, Inglis); rotor balancing (one and two planes, ISO grades); rolling without slipping; kinetic theory of gases (molecular speeds, Maxwell-Boltzmann speed distribution, kinetic pressure, mean free path and collision frequency, wall flux and effusion, Graham's law, equipartition and heat capacities, Fick's first law with the kinetic diffusion coefficient); Newtonian gravitation (two bodies, field and potential of point masses, uniform sphere and hollow shell with the binding energy, ring on its axis, effective gravity on a rotating body, Gauss's law, potential difference and the uniform-field approximation, gravitomagnetism of a rotating body: field xi, potential h, torsion field, Lense-Thirring precession, force on a moving test mass and flux, gravitational waves of a circular binary: power, orbital decay, time to coalescence, wave frequency and chirp mass); statistical mechanics (Gibbs and Boltzmann entropy, entropy from heat and entropy generated, relativistic Maxwell-Juttner gas, translational, vibrational and rotational partition functions with U, S, A and C_V, density of states and Fermi energy of a free gas, Fermi-Dirac, Bose-Einstein and Maxwell-Boltzmann occupation); waves (AM, FM and PM modulation indices, damped waves, superposition of plane waves, standing waves with nodes, beats with phase and group velocity, two waves out of phase, KdV soliton), reference_frames (Galilean frames r', v', a' and the apparent force, rotation about a fixed axis, rotating frames: rate of a vector, Coriolis, centrifugal and Euler accelerations; Euler's equations of a rigid body with the inertia tensor), nuclear_scattering (Breit-Wigner resonance cross section with the statistical factor and the lifetime, Rutherford cross section with impact parameter, turning point and counts from the fluence, Mott cross section of two identical particles of spin s), em_radiation (Poynting vector and its flux through a flat surface, plane-wave fields, intensity, energy and momentum density, radiation pressure with reflectance and angle), photometry (luminosity distance, apparent and absolute magnitudes, distance modulus, colour indices U - B and B - V, bolometric correction), magnetic_dipole (field and vector potential of a point dipole, moment of a flat or polygonal current loop, torque and energy of a dipole or of pieces in their fields, Larmor precession), magnetic_circuit (magnetomotive force N I, reluctance of segments in series, Hopkinson's law, flux, B and H per segment), electronegativity (Pauling difference from bond dissociation energies, arithmetic or geometric mean, and its inverse, the bond energy; Mulliken absolute electronegativity, chemical potential and the Pauling-scale fit; energies in eV, J or kJ/mol); control systems and signals (D127: transfer functions with step-response figures and error constants, frequency response with bandwidth and resonant peak, Routh-Hurwitz, root locus with stable gain intervals, state space with pole placement and observers, discretization by zero-order hold, Tustin and Euler, Butterworth and Chebyshev filters, sampling, aliasing and quantization, PLC scan timing, analog scaling and the discrete PID); statistical inference (D128: z, t, proportion, variance, F, Mann-Whitney and Wilcoxon tests, confidence intervals with Wilson and Clopper-Pearson, multiple linear regression with prediction intervals, one-way ANOVA with Tukey, chi-square tests, sample size and power, conjugate Bayesian updates and diagnostic tests, Pearson, Spearman and Kendall correlation); optimization and operations research (D129: transportation problem with dual prices, assignment, shortest paths with Dijkstra and Bellman-Ford, maximum flow with the minimum cut, minimum spanning tree, 0-1, bounded and unbounded knapsack, convex quadratic programs with KKT multipliers, CPM and PERT); finance and valuation (D130: French, Italian and bullet loan schedules with the APR, bond price, yield, duration and convexity, CAPM, WACC and Hamada betas, Black-Scholes-Merton with Greeks and implied volatility, depreciation schedules, break-even, NPV, IRR, MIRR, payback and profitability index, rate conversions, real rates, growing annuities and perpetuities); vehicles and energy (D131: road load with aerodynamic, rolling, grade and inertia forces and the top speed, electric-vehicle range and consumption, series-parallel battery packs with C-rate, internal resistance and Peukert, sun position, PV module power with NOCT temperature and daily yield, wind power with the Betz limit, tip speed ratio and Weibull energy, DC gear-motor operating point and inertia matching, flywheel, pumped-hydro, capacitor and compressed-air storage, charging time, losses and cost); information and codes (D132: Shannon entropy, KL divergence and mutual information, Huffman codes, Hamming and extended Hamming codes with syndrome decoding, CRC in the Rocksoft model with the reveng presets, Luhn, ISBN, Internet, Adler-32, Fletcher-16 and simple checksums, capacity of the AWGN, binary symmetric and erasure channels, Friis link budget with noise floor, margin and range, bit error rates of PSK, QAM and FSK); cryptography for study, not for real keys (D133: textbook RSA with the CRT form, signatures and checks, Diffie-Hellman with safe-prime checks, ElGamal encryption and signatures, elliptic-curve point addition, doubling, scalar multiples, point counting and orders over small prime fields, Caesar, affine, Atbash, Vigenere and rail fence ciphers, frequency analysis with the index of coincidence, Friedman and a Vigenere key guess, hashlib digests and HMAC, brute-force time, password entropy and the birthday bound); 3D-printer motion (D134, formulas of Marlin 2.1: steps per mm of belts, leadscrews and extruders and their calibration, trapezoidal moves with triangle profiles, junction deviation and its jerk equivalent, ZV, ZVD, MZV and EI input shapers with residual vibration and the Marlin fixed-point factor, linear advance with the extra extruder step rate and the acceleration cap, delta inverse and forward kinematics, CoreXY transforms and motor step rates, volumetric flow and step-rate checks); electrical installations (D135: voltage drop of IEC 60364-5-52 Annex G with the smallest standard section, short-circuit currents of IEC 60909 from the network, transformer and line with the peak current, the phase-to-earth loop and the adiabatic check, power-factor correction with capacitances and the resonance harmonic, overload coordination of IEC 60364-4-43 with the temperature correction, earth electrodes and the TT condition, TN disconnection with the maximum length for curves B, C and D, cable losses, the lumen method of lighting; cable ampacity tables are not included); acoustics and building physics (D136: Sabine and Eyring reverberation with the room constant and the critical distance, mass law, double-wall and coincidence frequencies, composite sound reduction and D_nT, A-weighting, L_eq and L_EX,8h, free-field levels and the Maekawa barrier, the modes of a rectangular room with the Schroeder frequency, Helmholtz, panel and perforated absorbers, U-value of ISO 6946 with the interface temperatures, the Glaser check of ISO 13788, the transmission and ventilation heat loss); materials (D137: micromechanics of a unidirectional ply with Halpin-Tsai and the Tsai-Hill and Tsai-Wu criteria, classical laminate theory with the ABD matrices, ply stresses and first-ply failure, linear elastic fracture mechanics with geometry factors, critical crack and plastic zone, Paris crack growth to a final crack or to K_Ic, Larson-Miller and Norton creep, strain-life fatigue with Morrow, SWT and Neuber, ASTM E1049 rainflow counting with Miner damage, diffusion in a semi-infinite solid; stress-life fatigue stays in fatigue); reactor physics and radiation protection (D138: the six-factor formula with one-group and modified one-group criticality of bare reactors, point kinetics with the inhour roots and the prompt jump, Way-Wigner decay heat, photon attenuation with buildup and the thickness for a target, point, line and disk gamma sources with air kerma and dose, the ICRP 103 radiation and tissue weighting factors, neutron slowing down and macroscopic cross sections, counting statistics with Currie's limits and dead time; attenuation coefficients and gamma constants are inputs).",
    "parameters": {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "hooke_elastic", "beam_calc", "shaft_torsion_bending", "stress_criterion",
            "euler_buckling", "fatigue_life", "pressure_vessel", "bolt_joint", "weld_fillet",
            "kinematics_dynamics", "vibration_1dof", "gear_spur", "bearing_life",
            "belt_drive", "cnc_machining", "fluid_pipe", "aero_hydro_force",
            "heat_transfer", "heatsink_thermal", "circuit_ac_dc", "rlc_filter",
            "foc_clarke_park", "control_system", "optics_acoustics", "material_lookup",
            "hydrostatics", "pump_system", "open_channel", "flow_meter",
            "compressible_flow", "ideal_gas", "thermo_cycle", "calorimetry",
            "thermal_stress", "contact_hertz", "spring_helical", "interference_fit",
            "strain_analysis", "physical_constant",
            "molar_mass", "reaction_stoich", "acid_base", "solution_prep",
            "reaction_kinetics", "electrochemistry", "nuclide_data", "radioactive_decay",
            "nuclear_reaction", "modern_physics", "special_relativity", "water_steam",
            "psychrometrics", "convection_correlation", "heat_exchanger_ntu", "fin_heat_transfer",
            "lumped_transient", "radiation_exchange", "electrostatics", "magnetism", "inductance",
            "electromagnetic_induction", "linkage", "planetary_gear", "cable_catenary", "journal_bearing",
            "truss", "frame", "tf_analysis", "frequency_response", "routh_hurwitz", "root_locus", "state_space", "discretize", "filter_design", "sampling", "plc_timing", "hypothesis_test", "confidence_interval", "regression", "anova", "chi_square", "sample_size", "bayes_conjugate", "correlation", "transportation", "assignment", "shortest_path", "max_flow", "min_spanning_tree", "knapsack", "quadratic_program", "critical_path", "loan_schedule", "bond", "cost_of_capital", "black_scholes", "depreciation", "break_even", "investment_appraisal", "rates_annuities", "road_load", "ev_range", "battery_pack", "solar_pv", "wind_turbine", "gear_motor", "energy_storage", "charging", "entropy", "huffman", "hamming_code", "crc", "checksum", "channel_capacity", "link_budget", "modulation_ber", "rsa_textbook", "diffie_hellman", "elgamal", "elliptic_curve", "classical_cipher", "cryptanalysis", "hash_digest", "key_strength", "steps_per_mm", "trapezoid_move", "junction_speed", "input_shaper", "linear_advance", "delta_kinematics", "corexy", "extrusion_flow", "voltage_drop", "short_circuit", "power_factor_correction", "overload_protection", "earth_electrode", "disconnection_tn", "cable_losses", "lighting_lumen", "reverberation_time", "sound_insulation", "noise_levels", "room_modes", "resonant_absorber", "u_value", "glaser_condensation", "building_heat_load", "composite_ply", "laminate_clt", "fracture_mechanics", "crack_growth", "creep", "strain_life", "rainflow_count", "solid_diffusion", "reactor_criticality", "reactor_kinetics", "decay_heat", "photon_shielding", "gamma_dose", "dose_weighting", "neutron_moderation", "counting_statistics", "llm_memory", "llm_decode_speed", "llm_prefill_time", "llm_request_time", "llm_conversation", "speculative_decoding", "moe_expert_reads", "llm_serving_queue", "memory_bandwidth", "clock_multiplier", "compute_peak", "cache_access_time", "io_rate", "pcie_link", "serial_link", "data_path", "mixed_memory_speed", "chip_power_scaling", "compute_cost", "power_supply_load", "float_format", "quantize_values", "codebook_quantize", "quantized_size", "quantization_noise", "requantize_multiplier", "dot_product_width", "gptq_row", "smoothquant_scales", "sparse_storage", "parallel_speedup", "collective_time", "tensor_parallel", "pipeline_parallel", "split_layers", "proportional_split", "expert_balance", "split_serving", "transformer_parameters", "transformer_operations", "kv_cache_elements", "rope_frequencies", "attention_scores", "alibi_slopes", "normalize_vector", "moe_routing", "ssm_scan", "image_patches", "bpe_train", "bpe_encode", "wordpiece_train", "wordpiece_encode", "unigram_encode", "utf8_bytes", "token_statistics", "vocabulary_growth", "chunk_plan", "token_budget", "sampling_distribution", "perplexity", "distribution_distance", "beam_search", "calibration", "compare_models", "arena_rating", "text_overlap", "pass_at_k", "judge_agreement", "optimizer_step", "learning_rate_schedule", "training_run", "training_memory", "scaling_law", "lora_size", "distillation_loss", "preference_loss", "advantages", "ppo_loss", "model_merge", "checkpoint_interval", "vector_similarity", "mmr_select", "bm25_scores", "rank_fusion", "retrieval_metrics", "index_size", "search_cost", "product_quantization", "maxsim_score", "contrastive_loss", "activation_value", "network_pass", "weight_init", "convolution_stack", "convolve_2d", "recurrent_cell", "classification_scores", "roc_curve", "diffusion_schedule", "diffusion_step", "vae_loss", "audio_frames", "standard_uncertainty", "coverage_factor", "uncertainty_budget", "uncertainty_monte_carlo", "round_uncertainty", "compare_results", "conformity", "process_capability", "tolerance_stack", "fit_limits", "line_shock", "closed_oil", "pump_suction", "valve_cavitation", "cylinder_limits", "cylinder_cushion", "cylinder_load", "regenerative_circuit", "valve_cylinder", "cylinder_frequency", "oil_cleanliness", "filter_select", "electrolyzer", "hydrogen_drying", "hydrogen_compression", "hydrogen_storage", "hydrogen_gas", "hydrogen_engine", "hydrogen_injector", "generator_set", "fuel_cell", "hydrogen_leak", "hydrogen_chain", "microturbine", "fuel_generator", "energy_loop", "hydrogen_source", "cogeneration", "energy_cost", "micro_hydro", "biogas", "heat_to_power", "year_balance", "pv_simulation", "battery_bank", "dc_line", "shelter_air", "overpressure_valve", "carbon_filter", "filter_train", "fallout_decay", "rain_tank", "water_disinfection", "pressure_tank", "milling_force", "gantry_stiffness", "rail_load", "axis_drive", "print_wall", "print_hole", "print_screw", "print_thread", "snap_arm", "snap_ring", "print_strength", "print_orientation", "print_press_fit", "print_size", "print_overhang", "living_hinge", "shaft_guide", "kinematic_coupling", "fan_duct", "hotend_power", "heated_bed", "laser_spot", "gripper_force", "milled_part", "stepper_heat", "helical_coil", "frame_vibration", "engine_layout", "knock_margin", "torsional_vibration", "engine_oil", "two_stroke_ports", "crankcase_pump", "expansion_chamber", "piston_design", "piston_pin", "piston_rings", "connecting_rod", "crankshaft", "flywheel_size", "cylinder_head", "engine_cooling", "oring_size", "oring_select", "oring_gap", "oring_groove", "oring_material", "sae_flange", "square_flange", "pn_flange", "flange_bolts", "threaded_sleeve", "circlip", "eye_bolt", "power_unit", "hydraulic_motor", "hand_pump", "pressure_intensifier", "accumulator_damper", "oil_cooler", "port_select", "blind_hole", "thread_shear", "lifting_lug", "bend_thrust", "wound_roll", "oil_viscosity", "orifice_flow", "iso_fit", "hydraulic_cylinders", "hydraulic_cycle", "tube_pressure", "tube_select", "hose_select", "hydraulic_pump", "oil_heating", "oil_tank", "pilot_flow", "terminal_strip", "project_list", "project_guide", "project_run", "chain_run", "operating_point", "duty_cycle", "load_combinations", "part_cost", "thermal_rise", "stiffness_chain", "motor_selection", "cost_estimate", "shaft_reactions", "critical_speed", "bushing_wear", "bearing_spectrum", "linear_motion", "chain_drive", "worm_gear", "bevel_gear", "gear_contact", "key_joint", "brake_clutch", "rope_drum", "column_resistance", "snow_wind_load", "footing_pressure", "bearing_capacity", "soil_settlement", "earth_pressure", "retaining_wall", "concrete_section", "timber_beam", "stairs_ramp", "facade_anchors", "slope_stability", "geodesic", "map_projection", "traverse", "earthwork", "weighted_area", "standard_atmosphere", "tide_height", "switching_converter", "mosfet_losses", "pcb_track", "track_impedance", "preferred_value", "circuit_solve", "amplifier_noise", "active_filter", "digital_line", "antenna", "strain_bridge", "engine_power", "cylinder_pressure", "crank_torque", "engine_balance", "valve_train", "pipe_tuning", "fuel_mixture", "hull_stability", "hull_resistance", "propeller", "anchor_chain", "flight_performance", "multirotor_hover", "rocket_flight", "sheet_bend", "sheet_blanking", "deep_drawing", "injection_molding", "casting", "welding_heat", "hardness_convert", "tool_deflection", "component_reliability", "system_reliability", "availability", "spare_parts", "replacement_age", "inventory_lot", "line_cycle", "safety_function", "backup_plan", "heat_emitter", "heat_pump", "air_duct", "cooling_load", "expansion_vessel", "chimney_draft", "simultaneous_demand", "solar_tilted", "energy_balance", "rain_runoff", "tank_balance", "solar_collector", "pneumatic_cylinder", "valve_flow", "water_hammer", "pipe_network", "gas_accumulator", "refrigeration_cycle", "transient_slab", "orbit_position", "drive_cycle", "vehicle_braking", "vehicle_cornering", "motor_constants", "pv_string", "motor_starting", "lightning_risk", "demand_current", "kalman_filter", "sensor_fusion", "spectrum", "camera_view", "camera_project", "stereo_depth", "color_convert", "raid_storage", "ip_subnet", "network_delay", "boolean_logic", "markov_chain", "interpolate", "game_matrix", "portfolio_risk", "scenario_simulation", "property_return", "company_value", "titration", "distillation_stages", "chemical_reactor", "chemical_equilibrium", "torsion_section", "geometric_optics", "wave_optics", "electronics",
            "friction", "electric_machine", "plate_bending", "continuous_beam", "local_loss", "stress_concentration", "rotor_balance", "rolling",
            "kinetic_theory", "gravitation", "statistical_mechanics", "waves", "reference_frames", "nuclear_scattering", "em_radiation", "photometry",
             "magnetic_dipole", "magnetic_circuit", "electronegativity", "steel_profile", "cam_profile", "bolted_joint", "bolt_group", "weld_group", "pin_joint", "disc_spring", "torsion_spring", "sling_load", "shaft_coupling", "bearing_pair", "oil_film", "gear_tooth", "gear_strength", "position_tolerance", "machining_time", "workholding_force", "drilling_tapping", "chatter_lobes", "spindle_stiffness", "timing_belt", "cutting_stock", "adhesive_joint", "coating_thickness", "temper_equivalent", "mold_filling", "extruder_push", "print_job", "power_budget", "gauge_rr", "length_measurement", "stepper_driver", "refrigerant_properties", "relief_valve", "heatsink_design", "enclosure_cooling", "pipe_insulation", "hydrogen_service", "turbocharger", "fuel_injector", "engine_starting", "compressed_air", "plate_exchanger", "load_sensing", "hydrostatic_drive", "manifold_block", "cable_ampacity", "breaker_selectivity", "transformer_sizing", "pv_dc_side", "inverter_drive", "harmonic_currents", "genset_sizing", "linear_regulator", "temperature_probe", "current_shunt", "rectifier_filter", "flyback_converter", "magnetic_core", "inductive_clamp", "battery_runtime", "field_bus", "safety_distance", "pid_tuning", "steel_member", "wind_pressure", "seismic_load", "concrete_service", "timber_connection", "timber_checks", "punching_shear", "masonry_wall", "pile_capacity", "roof_geometry", "floor_heating", "greenhouse_heat", "dhw_storage", "wood_stove", "duct_network", "well_drawdown", "irrigation_design", "stormwater_storage", "levelling", "curve_setting_out", "doe_design", "distribution_fit", "pareto_front", "buy_or_rent", "vehicle_suspension", "gear_ratios", "trailer_load", "wing_spar_loads", "aircraft_stability", "propeller_match", "turbine_stage", "radial_impeller", "disc_stress", "rocket_nozzle", "vessel_head", "vessel_opening", "shell_tube_exchanger", "electromagnet", "mains_filter", "insulation_distance", "speaker_box", "carburettor_jets", "cycloidal_drive", "strain_wave_gear", "crane_tipping", "audio_amplifier", "motor_frame", "screw_space", "bearing_size", "lip_seal", "internal_gear", "planetary_design", "plastic_gear", "gearbox_heat", "gearbox_interface", "solid_fem", "print_material", "gear_train", "plastic_worm", "compound_planetary", "shaft_mounted", "overhung_load", "gearbox_selection", "friction_drive", "ratchet_pawl", "rack_pinion", "thread_size", "set_screw_hold", "case_gasket", "motor_mount_heat", "part_size", "slotted_profile", "gearbox_series", "design_rules", "seat_pressure", "right_angle_series", "print_shaft", "cross_pin", "print_seal", "oil_fill", "timing_belt_select", "v_belt_select", "design_name", "ribbed_wall", "housing_ribs", "molded_part", "mold_vents", "mold_runners", "mold_cooling", "mold_plates", "mold_ejectors", "mold_press", "lean_sensing", "lean_switch", "sealed_box", "cable_seal", "universal_joint", "geneva_wheel", "shock_absorber", "gas_spring", "leaf_spring", "linear_motor", "hydrostatic_pad", "magnetic_bearing", "face_seal", "slewing_ring", "cone_taper", "belt_conveyor", "screw_conveyor", "roller_conveyor", "pneumatic_conveying", "lift_hoist", "crane_drives", "train_run", "fire_water", "fire_load", "fuel_analysis", "furnace_balance", "steam_line", "flash_steam", "cold_room", "cooling_tower", "absorption_cooling", "dust_exhaust", "phase_change", "drying", "exergy", "curved_beam", "plate_buckling", "cylinder_buckling", "plastic_beam", "weld_fatigue", "tilting_pad", "pipe_flexibility", "sandwich_panel", "machine_isolation", "mass_chain", "riveted_joint", "compressor_stages", "fan_laws", "water_turbine", "fluid_coupling", "piston_pump", "grinding", "forging", "gear_cutting", "control_chart", "acceptance_sampling", "steam_cycle", "material_data", "material_select", "material_name", "chemical_resistance", "corrosion_rate", "wear_rate", "tensile_test", "impact_transition", "steel_phases", "sliding_material", "galvanic_pair", "general_tolerance", "thread_limits", "form_error", "virtual_condition", "fit_choice", "drawing_sheet", "drawing_symbols", "safety_sign", "sheet_development", "projection_views", "roughness_process", "stock_weight", "involute_spline", "spring_wire", "blind_rivet", "stainless_screw", "flexure", "locking_assembly", "bonded_hub", "freewheel", "coupling_choice", "ball_transfer", "rotary_actuator", "positioning_error", "trolley_drive", "bearing_grease", "bearing_clearance", "involute_function", "gear_accuracy", "spiral_bevel", "face_gear", "gear_differential", "intermittent_gear", "ribbed_belt", "belt_path", "link_chain", "toggle_linkage", "earth_data", "mixing", "brazing", "water_jet", "spark_erosion", "torque_converter", "bucket_conveyor", "smoke_layer", "escape_time", "lubrication_system", "shell_edge", "heat_plate", "cathodic_protection", "rolling_force", "construct_points", "plane_section", "fatigue_test", "encoder", "flat_belt", "silent_chain", "plastic_cutting", "cycloidal_teeth"
          ]
        },
        "params": {
          "type": "object",
          "description": "Operation-specific SI/engineering inputs (all keys explicitly documented & Pydantic-validated)."
        }
      },
      "required": ["operation", "params"]
    }
  }
]
```
<!-- SCHEMAS-END -->
