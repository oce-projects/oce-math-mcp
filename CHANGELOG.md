# Changelog

Format: one entry per version, newest first. Dates in ISO format (yyyy-mm-dd).

## 0.68.0 - 2027-01-02

Documents for AI agents, installation package, an example for every operation (D220).

- **For an AI that uses the server**: `docs/AGENT_GUIDE.md` (steps, units, the nine fields, every error code, guided projects) and `llms.txt`. The calls of the guide run in the tests.
- **Every operation**: `docs/operations/`, one page for each level, with what it computes, its keys and an example that runs. Written by `tools/docs/operations_pages.py`.
- **Examples**: 420 operations had none in the search; now only `lean_check` has none, because it needs Lean 4. The examples come from calls of the test suite, without warnings where possible. Operations of number theory now show their keys.
- **Installation**: `install.sh` and `install.ps1` install, check and print the configuration (or register in Claude Code), update and uninstall; a `Dockerfile` without network; wheel and source attached to the GitHub Release.
- **For an AI that changes the repo**: `AGENTS.md`, with a map and the commands; `CLAUDE.md` points to it.
- **Corrected**: numbers of an older version in the README and in the search, date of the tests, benchmark measured again, origin of six data files missing from `NOTICE`.

## 0.67.1 - 2027-01-02

- **Fixed**: `case_gasket` gave a groove without checking that it fits in the flange. Now it gives `flange_width_min`, and with `flange_width` it refuses a groove that leaves less than `lip` (1.2 mm) on each side. `sealed_box` takes `groove_width` and gives the flange and how much wider than the wall it is.
- **Plan**: six topics go back from covered to partial, after a check name by name against the source list.

## 0.67.0 - 2027-01-02

Movements of supports, heat in frames, last tables (D218).

- `frame`: `settlements` of the supports, `dT` with `alpha` for each member; the strain energy follows them.
- New `cycloidal_teeth` in `shapes_tests`.
- `material_data`: the 118 elements with melting and boiling points, steels for pressure with `T`, galvanized sheet and its coatings, austempered and
  ductile irons, hard metals, white metals, brazing and low melting alloys, fibres, laminates, magnesium castings, forging steels, cold baths, casting shrinkage.
- `part_size`: sealed blind rivets, thread undercuts, BA threads, polyamide screws, preload of spindle bearings.
- `drawing_symbols`: codes of numerical control. `design_rules`: 10 rules on surface treatments.

## 0.66.0 - 2027-01-02

Sizes of bearings, constructions, tests (D216, D217).

- **New drawer `shapes_tests`** in level 19: `construct_points`, `plane_section`, `fatigue_test`, `encoder`, `flat_belt`, `silent_chain`, `plastic_cutting`.
- `bearing_size`: 586 more bearings (cylindrical, spherical and toroidal rollers, self-aligning, needle, drawn cup, crossed rollers, thin, miniature).
- `bearing_clearance`: the classes C2 to C5 by name. `general_tolerance`: castings CT4 to CT12, welded structures A to H.
- `part_size`: pillow blocks UCP, centre holes, undercuts, SK tapers, sheet metal screws and their holes.
- `material_data`: cast aluminium alloys. `chemical_resistance`: stainless steel 304 and 316, PTFE, PEEK.

## 0.65.0 - 2027-01-02

Bought parts, mechanisms, processes (D213, D214, D215).

- **New drawer `drive_parts`** in level 18: `flexure`, `locking_assembly`, `bonded_hub`, `freewheel`, `coupling_choice`, `ball_transfer`, `rotary_actuator`,
  `positioning_error`, `trolley_drive`, `bearing_grease`, `bearing_clearance`.
- **New drawer `gears_mechanisms`** in level 54: `involute_function`, `gear_accuracy`, `spiral_bevel`, `face_gear`, `gear_differential`, `intermittent_gear`,
  `ribbed_belt`, `belt_path`, `link_chain`, `toggle_linkage`, `earth_data`, `mixing`.
- **New drawer `processes_plants`** in level 47: `brazing`, `water_jet`, `spark_erosion`, `torque_converter`, `bucket_conveyor`, `smoke_layer`, `escape_time`,
  `lubrication_system`, `shell_edge`, `heat_plate`, `cathodic_protection`, `rolling_force`.
- New unit `g/min`.

## 0.64.0 - 2027-01-02

Technical drawing, tolerances, semi-finished products (D211, D212).

- **New drawer `drawing_tolerances`** in level 20: `general_tolerance`, `thread_limits`, `form_error`, `virtual_condition`, `fit_choice`, `drawing_sheet`,
  `drawing_symbols`, `safety_sign`, `sheet_development`, `projection_views`, `roughness_process`.
- **New drawer `semifinished_parts`** in level 53: `stock_weight`, `involute_spline`, `spring_wire`, `blind_rivet`, `stainless_screw`.
- `part_size`: Morse tapers, ER collets, HSK, straight splines, EN 10220 and EN 10255 tubes, grease nipples, handwheels, paper sizes.
- `design_rules`: 23 rules on drawings, tolerances, castings, stainless steel.
- Fixed: `N*m`, `N.m`, `l/min` are read as units in every operation; new `deg/s`, `rev/s`, `1/min`.

## 0.63.0 - 2027-01-02

Materials: data, choice, names, tests (D210).

- **New drawer `material_choice`** in level 20: `material_data`, `material_select`, `material_name`, `chemical_resistance`, `corrosion_rate`, `wear_rate`,
  `sliding_material`, `galvanic_pair`, `tensile_test`, `impact_transition`, `steel_phases`.
- New data: `engineering_materials.json` (rows with condition, size and source) and `chemical_resistance.json` (1,077 media).
- `find_calculation` recognises the name of a grade (S355J2, 42CrMo4, 1.4301). New unit `mm/year`.

## 0.62.0 - 2027-01-02

Conveyors, lifts, thermal plants and fire (D208).

- **New drawer `conveying_lifting`** in level 22: `belt_conveyor`, `screw_conveyor`, `roller_conveyor`, `pneumatic_conveying`, `lift_hoist`,
  `crane_drives`, `train_run`, `fire_water`, `fire_load`.
- **New drawer `thermal_plants`** in level 27: `fuel_analysis`, `furnace_balance`, `steam_line`, `flash_steam`, `cold_room`, `cooling_tower`,
  `absorption_cooling`, `dust_exhaust`, `phase_change`, `drying`, `exergy`.
- **New drawer `strength_vibration`** in level 54: `curved_beam`, `plate_buckling`, `cylinder_buckling`, `plastic_beam`, `weld_fatigue`, `tilting_pad`,
  `pipe_flexibility`, `sandwich_panel`, `machine_isolation`, `mass_chain`, `riveted_joint` (D209).
- **New drawer `machines_processes`** in level 44: `compressor_stages`, `fan_laws`, `water_turbine`, `fluid_coupling`, `piston_pump`, `grinding`,
  `forging`, `gear_cutting`, `control_chart`, `acceptance_sampling`, `steam_cycle`.
- Fixed: thermal insulance, resistance of a linear motor and viscosity of an oil seal can be written with their unit. New unit `m3/min`.

## 0.61.0 - 2027-01-02

The plan of the mechanical handbooks, and machine elements that were lacking (D207).

- **`docs/HANDBOOK.md`**: 348 topics of three handbooks, with what is done, what is to do and in which step; kept up to date by a test.
- **New drawer `machine_elements`** in level 52: `universal_joint`, `geneva_wheel`, `shock_absorber`, `gas_spring`, `leaf_spring`, `linear_motor`,
  `hydrostatic_pad`, `magnetic_bearing`, `face_seal`, `slewing_ring`, `cone_taper`.
- `preferred_value`: Renard series R5, R10, R20, R40.

## 0.60.0 - 2027-01-01

Housings optimised for printing, and a device for a motorcycle (D205, D206).

- **`housing_ribs`**: `print_axis`, `E_z`, `strength_z`, `supports`, `fill`, `shell`; results `layer_tension`, `layer_safety`. **`ribbed_wall`**: `fill`, `shell`.
- **New drawer `outdoor_devices`** in level 18: `lean_sensing`, `lean_switch`, `sealed_box`, `cable_seal`.
- Guided project `motorcycle_lean_lights`.

## 0.59.0 - 2027-01-01

Ribs and housings by finite elements, injection moulds from the part to the press (D203, D204).

- **`ribbed_wall`**, **`housing_ribs`** (drawer `printed_gearboxes`): lightest wall and lightest housing, with ribs only where they help.
- **New drawer `molds`** in level 40: `molded_part`, `mold_vents`, `mold_runners`, `mold_cooling`, `mold_plates`, `mold_ejectors`, `mold_press`;
  `injection_molding` and `mold_filling` moved there. Typical data of 22 plastics.
- Guided project `injection_mold` covers the whole mould; `printed_right_angle_series` ends with the housing.
- `design_rules`: 5 rules on moulds and ribs, topic `moulds`.
- `solid_fem` puts whole cubes in the thinnest wall and solves thin parts by factors: a ribbed plate of 2 mm came out 40 % wrong before.
- Finite elements and every operation with large arrays no longer stall on servers with little free memory in one piece.

## 0.58.0 - 2027-01-01

A product line of printed gearboxes, practical rules, belts and names (D199 to D202).

- **Series**: `right_angle_series`, `gearbox_series`. `gearbox_interface` takes type bevel, `output_ends`, `wheel_side`, `position`.
- **New drawer `printed_gearboxes`** in level 28: `right_angle_series`, `print_shaft`, `cross_pin`, `print_seal`, `oil_fill`, `design_name`,
  `gearbox_series`.
- **`print_axis`** and `layer_share` in `plastic_gear`, `gear_train`, `gearbox_series`, `plastic_worm`, `rack_pinion`, `ratchet_pawl`.
- **`design_rules`** (74 rules) and `seat_pressure` (washers). The mechanical guided projects point to the rules.
- **New drawer `belts`** in level 49: `timing_belt_select`, `v_belt_select`; `gearbox_selection` and `chain_drive` moved there. `part_size` has the chains of
  ISO 606 and taper bushes. The drawer `gear_units` is in level 49.
- **`design_name`** and `docs/NAMING.md`.
- Guided project `printed_right_angle_series`.

## 0.57.0 - 2027-01-01

Profiles for welded and bolted frames (D198).

- **`slotted_profile`** (drawer `materials`): 295 slotted aluminium profiles (97 Bosch Rexroth, 152 item, 46 Alusic); by name, or the lightest for a span, a load, a
  deflection and a pull on the slot.
- **`steel_profile`**: UPE, T, FL, SQ, RD, HEX, bent sheet U, C, LB, Z with `bend_radius`; 111 angles with the radii of EN 10056-1;
  1,088 sizes of hollow sections; `series` SHS, RHS, CHS, L, UPE; shear centre and warping constant of UPE.
- **`part_size`**: 9 tables of accessories of slotted profiles.
- Guided projects `slotted_profile_frame`, `welded_tube_frame`.

## 0.56.0 - 2027-01-01

Every family of gearbox designed from start to end, and the standard parts that go with it (D197).

- **New drawer `gear_units`** in level 53: `gear_train`, `plastic_worm`, `compound_planetary`, `shaft_mounted`, `overhung_load`,
  `gearbox_selection`, `friction_drive`, `ratchet_pawl`, `rack_pinion`; `gearbox_interface` moved there.
- **`part_size`**: 137 standards of fasteners (2318 sizes) and 39 tables of components (678 sizes), found by standard, by old DIN or UNI
  name or by words. `thread_size` (coarse and fine pitch) and `set_screw_hold`.
- **`case_gasket`**: groove, force and screw spacing of round and rectangular gaskets, printed or not. **`motor_mount_heat`**: motor,
  mount and case temperatures through pads, plates and conductive filaments.
- `plastic_gear` takes `teeth` spur, helical, herringbone or bevel. `motor_frame`: IEC 225 to 315 and `poles`.
- `print_material`: 116 filaments, `conductive`, thermal conductivity; SUNLU is answered with the reason of its absence.
- Eight guided projects: `inline_gearmotor`, `parallel_shaft_gearmotor`, `bevel_helical_gearmotor`, `worm_gearmotor`,
  `two_stage_planetary`, `split_ring_gearbox`, `friction_variator`, `split_case_sealing`.
- **Corrected**: height of the nut ISO 4032 M24 in `screw_space`, 21.5 mm and not 19.

## 0.55.0 - 2027-01-01

Two machines designed with this server only, a printer with printed supports and a printed planetary gearbox, showed what was missing (D196).

- **Standard parts**: `motor_frame` (NEMA 8 to 42, IEC 56 to 200 with B3, B5 and B14), `screw_space` (heads, nuts, washers, clearance
  holes, counterbores and room for the spanner, M2 to M36), `bearing_size` (77 ball bearings, 8 linear bushings), `lip_seal`; `key_joint`
  chooses the key of DIN 6885; `circlip` works in printed plastic.
- **Gearboxes**: `internal_gear`, `planetary_design`, `plastic_gear` (module, width, temperature and life from the power),
  `gearbox_heat`, `gearbox_interface`.
- **`solid_fem`**: finite elements of a solid part made of boxes and cylinders, with the strength across the printed layers.
- **`print_material`**: 91 filaments of 12 makers from their data sheets; every `print_` operation and `plastic_gear` take the name of
  a filament as `material`.
- Three guided projects: `printed_motion_printer`, `printed_planetary_gearbox`, `plastic_gear_pair`.
- New drawer `standard_parts` in level 53. An input of a project that is a name, as "626", stays a name.

## 0.54.0 - 2027-01-01

- **Cranes and audio amplifiers (D195), 2 new operations**: `crane_tipping` (tipping and rated load, reactions, largest radius,
  counterweight to add, slope, wind, pressure under a pad) and `audio_amplifier` (supply, heat, heat sink and gain of a class AB stage,
  split, single or bridge).
- Two guided projects: `mobile_yard_crane`, `audio_power_amplifier`.
- `mains_filter` moved to the drawer `electrical_installations`.

## 0.53.1 - 2027-01-01

Corrections found by using the server as a client does (D194).

- **Automatic mode**: the geometry operations (`section_properties`, `solid_properties`, `polygon_2d`, ...) take their inputs flat in
  `params`, as the search shows them. Before they answered "Unknown field".
- **Guided projects**: an input may carry its unit also where a formula uses it; the wrong quantity is refused by name. Steps that
  ignored the inputs are corrected in `quadcopter`, `solar_hot_water`, `sheet_box`, `pneumatic_gripper`, `temperature_sensor`; the
  steps that keep typical values are named in a warning. `electric_bike` says if the motor holds the speed on the climb.
- **Impossible parts**: `shell_tube_exchanger` refuses tubes that do not fit in the shell and baffles farther apart than the length;
  `electromagnet` gives `ok` and the largest force of the poles; a screw with a collar gives its whole efficiency.
- **Search**: questions about units find `unit_convert`; "250 bar in Pa" is answered with the call to write. New unit `tf`.
- **Safety**: `lean_check` refuses `include_str`, `by_elab`, `eval%` and `simproc_decl`. A cancelled call frees its process; no process
  outlives the server; a call waits at most 60 s for a free process. Huge factorials are refused at once.
- **Documents**: a quick start with one command; numbers of operations and projects written by the code and checked by a test.

## 0.53.0 - 2027-01-01

- **Turbines, vessels, exchangers and small parts (D193), 14 new operations**: `turbine_stage`, `radial_impeller`, `disc_stress`,
  `rocket_nozzle`, `vessel_head`, `vessel_opening`, `shell_tube_exchanger`, `electromagnet`, `mains_filter`, `insulation_distance`,
  `speaker_box`, `carburettor_jets`, `cycloidal_drive`, `strain_wave_gear`.
- `cable_ampacity` takes `material` aluminium (two public tables that agree on the 55 values they share); `track_impedance` takes
  `spacing` or `Z_diff` of a pair.
- Three new drawers inside their levels: `turbines_rockets` (47), `reducers` (42), `engine_mixture` (46). `rocket_flight`, `worm_gear`,
  `planetary_gear`, `fuel_mixture`, `pipe_tuning` and `knock_margin` moved there.
- Thirteen guided projects: `gas_turbine_rotor`, `centrifugal_pump_wheel`, `shell_tube_cooler`, `pressure_vessel_heads`,
  `lifting_electromagnet`, `mains_supply_safety`, `speaker_cabinet`, `rocket_engine_study`, `cycloidal_joint`, `carburettor_setup`,
  `disc_spring_stack`, `small_lathe_spindle`, `industrial_network`.

## 0.52.3 - 2027-01-01

- **Ignored inputs are named (D192)**: in the tools of geometry and robotics a key of `params` that the operation does not read now
  gives a warning. `robot_dynamics` with `gravity` outside `robot` gave torques of zero without a word.
- Published examples: 81 tests on more than 80 operations; each of the 116 guided projects of 0.45.0 has at least one step compared.

## 0.52.2 - 2027-01-01

- **More published examples (D191)**: 43 tests now compare 44 operations with pages of encyclopedias, universities and engineering
  sites, read again one by one. All agree; no code changed.

## 0.52.1 - 2026-12-31

- **Published examples (D190)**: eleven operations used by the guided projects are compared with examples that anybody can read again
  (tool makers, universities, encyclopedias). All agree; no code changed.

## 0.52.0 - 2026-12-31

- **Vehicles, aircraft and boats (D189), 6 new operations**: `vehicle_suspension`, `gear_ratios` (speed in each gear, change points,
  centrifugal clutch), `trailer_load`, `wing_spar_loads` (Schrenk, gusts, spar), `aircraft_stability` (neutral point, static margin),
  `propeller_match` (engine and propeller of a boat).
- `motor_constants` moved from `vehicle_energy` to `eng_electrical`.
- Four guided projects: `light_aircraft_wing_tail`, `motorcycle_chassis`, `motor_boat_engine_match`, `trailer_complete`.

## 0.51.0 - 2026-12-31

- **Experiments and choices (D188), 4 new operations**: `doe_design` (factorial, fractional, Box-Behnken and central composite plans,
  then effects and best settings), `distribution_fit` (six distributions, normality, outlier, return period), `pareto_front`,
  `buy_or_rent`.
- `process_capability`: control charts. `llm_serving_queue`: constant or scattered service times, limited room with refusals.
  `link_budget`: walls and floors. `io_rate`: size and reads of a database. `solid_properties` and `composite_properties`: frustum,
  torus, ellipsoid, hollow box, half cylinder, prism.
- Two guided projects: `experiment_plan`, `db_server_sizing`.

## 0.50.0 - 2026-12-31

- **Building, house and land (D187), 20 new operations**: `steel_member` (lateral buckling, bending with compression),
  `wind_pressure` (every zone of walls and roofs, scaffolds, signs), `seismic_load`, `concrete_service` (cracks, deflection,
  anchorage), `punching_shear`, `timber_connection`, `timber_checks`, `masonry_wall`, `pile_capacity`, `roof_geometry`,
  `floor_heating`, `greenhouse_heat`, `dhw_storage`, `wood_stove`, `duct_network`, `well_drawdown`, `irrigation_design`,
  `stormwater_storage`, `levelling`, `curve_setting_out`.
- `building_heat_load`: slab on the ground and heat recovery. `snow_wind_load`: valleys and drifts.
- Ten guided projects: `steel_frame_building`, `seismic_house`, `well_and_irrigation`, `hot_water_house`, `floor_heating_house`,
  `wood_stove_cabin`, `greenhouse`, `septic_drainage`, `road_or_path_setting_out`, `rc_slab_house`.

## 0.49.0 - 2026-12-31

- **Electrical work and electronics (D186), 18 new operations**: `cable_ampacity` (the current that a copper cable carries, by laying
  method, IEC 60364-5-52), `breaker_selectivity`, `transformer_sizing`, `pv_dc_side`, `inverter_drive` (with the braking resistor),
  `harmonic_currents`, `genset_sizing`, `linear_regulator`, `temperature_probe` (Pt100 and eight thermocouples), `current_shunt`,
  `rectifier_filter`, `flyback_converter`, `magnetic_core`, `inductive_clamp`, `battery_runtime`, `field_bus`, `safety_distance`
  (ISO 13855), `pid_tuning` (from a step test).
- New drawer `electronic_parts` in level 45: 80 tools.
- Eight guided projects: `control_cabinet`, `vfd_motor_drive`, `servo_axis_sizing`, `pid_loop_tuning`, `safety_function_machine`,
  `pv_dc_side`, `sensor_front_end`, `lithium_battery_pack`.

## 0.48.0 - 2026-12-31

- **`stepper_driver` (D185): the chip that drives a stepper motor overheats, shuts down and steps are lost without an error.** Temperature of
  the chip, safe current, current of the shutdown, thermal resistance needed, torque of one microstep, lag under load, magnets that weaken
  with heat. A4988 and DRV8825 with the data of their makers; other drivers ask for theirs. Guided project `stepper_overheating`, and a
  step in `printer_300_cube` and `multi_tool_base`.
- **`refrigerant_properties`**: nine refrigerants from their equations of state (coefficients collected by CoolProp, MIT licence), and
  `refrigeration_cycle` computes a whole cycle from the fluid and two temperatures.
- New: `relief_valve`, `heatsink_design`, `enclosure_cooling`, `pipe_insulation`, `hydrogen_service`, `turbocharger`, `fuel_injector`,
  `engine_starting`, `compressed_air`, `plate_exchanger`, `load_sensing`, `hydrostatic_drive`, `manifold_block`.
- New drawer `hydraulic_systems` in level 51: 79 tools. `refrigeration_cycle` moves to level 50.
- `fuel_mixture`: dew point and condensing boilers. `cylinder_head`: gasket, slide and bow of a hot head.
- Nine guided projects: `stepper_overheating`, `turbo_engine_boost`, `engine_hot_head`, `refrigeration_cold_room`,
  `hydraulic_load_sensing_machine`, `electronics_fan_cooling`, `hydrogen_storage_safety`, `engine_start_ignition`, `pneumatic_line_vacuum`.

## 0.47.0 - 2026-12-31

- **Workshop and 3D printer (D184), 16 new operations**: `machining_time`, `workholding_force`, `drilling_tapping`, `chatter_lobes`,
  `spindle_stiffness`, `timing_belt`, `cutting_stock` (bars with the least waste, sheets), `adhesive_joint`, `coating_thickness`,
  `temper_equivalent`, `mold_filling`, `extruder_push`, `print_job` (time, filament, cost), `power_budget`, `gauge_rr`, `length_measurement`.
- `axis_drive`: resonance of the stepper. `heated_bed`: growth and sag of the plate. `laser_spot`: fastest cut through a thickness.
- Eleven guided projects, first of all **`printer_300_cube`: from a print volume to a whole CoreXY printer** in 36 steps, with frame,
  belts, motors, bed, hot end, supply and cost. Then `chatter_free_milling`, `vise_fixturing`, `cut_list_job`, `machined_batch_cost`,
  `injection_mold_full`, `quench_temper_shaft`, `plated_part_fit`, `glued_joint`, `sheet_nesting_job`, `inspection_plan`.

## 0.46.0 - 2026-12-31

- **Five full drawers are split inside their level** (D182): 78 tools instead of 73, still 55 levels and at most 12 operations each. New:
  `gears_belts`, `soil_foundations`, `electrical_loads`, `machine_tools`, `water_sun`. Operations keep their names; shafts, bearings, gears
  and belts moved from level 10 to level 42, cutting to level 48, joints and springs to level 41.
- **Mechanics (D183), 15 new operations**: `steel_profile` (IPE, HEA, HEB, HEM, UPN, tubes and angles by name, or the lightest that is
  enough), `bolted_joint` (VDI 2230), `bolt_group`, `weld_group`, `pin_joint`, `disc_spring`, `torsion_spring` (also leaf springs),
  `sling_load`, `shaft_coupling` (also split hubs), `bearing_pair`, `oil_film`, `gear_tooth` (profile shift, span, pins, backlash),
  `gear_strength` (ISO 6336 method B), `cam_profile`, `position_tolerance`.
- `bearing_life`: X and Y of deep groove bearings from C0, reliability, modified life of ISO 281 with oil and dirt. `linear_motion`: stiffness,
  drag of the preload and growth with heat of a ball screw. `spring_helical`: fatigue, tension springs with hooks, surge.
  `interference_fit`: roughness, speed that loosens the hub, yield. `section_properties`: any outline with holes.
- Seven guided projects: `ball_screw_axis`, `bolted_joint_vdi`, `helical_gear_pair`, `engine_valvetrain`, `crane_beam`, `clamp_hub_drive`,
  `flywheel_inertia`.

## 0.45.1 - 2026-12-31

Corrections only (D181). Some answers were wrong or silent on the unsafe side: update if you use one of these operations.

- **Fixed, unsafe side: `safety_function` said that performance level e was reached with one channel.** The level now comes from the
  category of ISO 13849-1 (`category`, `ccf_score`, `mttf_d_test`), with its limits on MTTFd and on the best level; a chain needs the
  level of each part (`pl_parts`). When a datum is missing `performance_level` and `reached` are null. `sil` is now `sil_range` and
  `pfh_range` is the range of the number alone. Checked against 22 published examples of the IFA Report 2/2017e.
- **Fixed, unsafe side: `welding_heat` always used 5 ml of hydrogen** and refused `HD`: with damp or cellulosic electrodes the preheat was
  too low. It also says when the formula is outside its limits.
- **Fixed: 16 keys were accepted and ignored** by 15 operations, for instance an axial load `N` in `concrete_section`. They are now refused, and
  a test compares the declared keys with those that the code reads.
- **Fixed: bodies of a few millimetres had an inertia of 0.0 kg m2** in `geom3d_calc`: rounded to 12 decimals.
- `stairs_ramp` says when the ramp is steeper than `max_slope` (`slope_allowed`), and `ramp_length` is that of the given ramp.
- `concrete_section` gives `x_over_d_needed` with the steel needed and warns above 0.45.
- `tool_deflection` takes `mc` and `width`: same force as `milling_force`. With a constant `kc` it warns.
- `injection_molding` says when it assumes 40 MPa; `bearing_life` refuses `a1` above 1.
- `composite_properties` gives the inertia tensor.
- The guided project `safety_stop` asks for the category, the points against common causes and the level of each part.

## 0.45.0 - 2026-12-31

- **Machines with exchangeable heads** (D180), in the drawers that already existed, no new level: `shaft_guide`,
  `kinematic_coupling`, `gripper_force`, `stepper_heat` in `design_common`; `milled_part`, `laser_spot`, `hotend_power`, `heated_bed` in
  `forming_molding`; `fan_duct` in `shelter_water`.
- **Checks of a whole engine** in `piston_engines`: `engine_layout` (do the parts fit), `knock_margin`, `torsional_vibration`,
  `engine_oil`.
- `helical_coil` in `eng_heat`: heat and pressure drop of a tube bent into a helix. `frame_vibration` in `eng_structures`: natural
  frequencies of 2D and 3D frames with their masses.
- Three guided projects: `multi_tool_base`, `exchangeable_print_head`, `engine_first_start_check`.
- `math_eval` explains assignments and several lines, and names `python_sandbox`. Flow rates in `mm3/s` and `cm3/s`.

## 0.44.0 - 2026-12-30

- **Design of 3D-printed parts**: new drawer `printed_parts` in level 25 (D179), 12 operations for any CAD program and any slicer:
  `print_wall`, `print_hole`, `print_screw`, `print_thread`, `snap_arm`, `snap_ring`, `print_strength`, `print_orientation`,
  `print_press_fit`, `print_size`, `print_overhang`, `living_hinge`. Plastics: PLA, PETG, ABS, ASA, PC, or measured values.
- Four guided projects: `printed_snap_box`, `printed_load_bracket`, `printed_shaft_joint`, `printed_water_vessel`.
- Guided projects can hold `design_rules`: rules for the shape, given with the results.

## 0.43.0 - 2026-12-30

- **Fixed, unsafe side: `pv_string` ignored the tolerance of the data sheet on the voltage of the modules.**
  With modules of 475 W and an inverter of 500 V it allowed 11 in series, up to 503 V in the cold: now 10. New keys: `tolerance`
  (3 % when missing, with a warning), `alpha_isc`, `V_start`, `mppt_count`, `mppt_power`, `strings_per_mppt`, `pv_power_max`; it chooses
  the string for each input. The strings in parallel now use the current of the module in the heat, not 1.25 Isc, which is given
  apart for the cable (D177).
- `battery_bank` and `dc_line` in the drawer `home_energy` (D177): batteries in parallel, direct-current cables and fuses.
- New drawer `shelter_water` in level 50 (D177), 8 operations: `shelter_air`, `overpressure_valve`, `carbon_filter`, `filter_train`,
  `fallout_decay`, `rain_tank`, `water_disinfection`, `pressure_tank`.
- `milling_force`, `gantry_stiffness`, `rail_load` and `axis_drive` in the drawer `printer_motion` (D178).
- Four guided projects: `offgrid_solar`, `shelter_ventilation`, `rain_water_system`, `small_router`.

## 0.42.0 - 2026-12-30

- **`pv_simulation` (D176): photovoltaic production of any place on the Earth from latitude and longitude**, without network: light
  and temperature of NASA POWER on a grid of one degree (578 KB in the package). Best tilt, production month by month, and with a
  consumption: 365 clear and cloudy days, battery, share from the panels, power needed for the year and for the worst month.
- The guided project `home_energy_plan` starts from the coordinates of the house.

## 0.41.0 - 2026-12-30

- **Automatic mode, `OCE_MATH_TOOLSET=auto` (D175):** three tools instead of 71. `find_calculation` searches all the operations in
  plain English words and gives the keys and an example; `calculate` runs any of them. 2,333 characters of schemas
  instead of 187,854. The default mode does not change.
- New drawer `engine_design` in level 46 (D174), 11 operations: `two_stroke_ports`, `crankcase_pump`, `expansion_chamber`,
  `piston_design`, `piston_pin`, `piston_rings`, `connecting_rod`, `crankshaft`, `flywheel_size`, `cylinder_head`, `engine_cooling`.
- New drawer `home_energy` in level 55 (D173), 9 operations: `fuel_generator`, `energy_loop`, `hydrogen_source`, `cogeneration`,
  `energy_cost`, `micro_hydro`, `biogas`, `heat_to_power`, `year_balance`.
- `microturbine` (D172): small gas turbine from the efficiencies of its parts, or from the wheel of a turbocharger; five fuels.
- Four guided projects: `engine_two_stroke`, `engine_four_stroke_parts`, `small_generator`, `home_energy_plan`.
- New units: L/h, mL/min, g/h and g/s.

## 0.40.0 - 2026-12-30

- New drawer `hydrogen`, level 55 (D171), 11 operations: `electrolyzer`, `hydrogen_drying`, `hydrogen_compression`,
  `hydrogen_storage`, `hydrogen_gas` (real gas), `hydrogen_engine` (four strokes, 100 % hydrogen, sized from the power or
  from the bore), `hydrogen_injector`, `generator_set`, `fuel_cell`, `hydrogen_leak` (ventilation of the room) and
  `hydrogen_chain` (energy that comes back at the sockets, against a battery).
- New guided project `hydrogen_generator`: from the loads of a house to alternator, engine, electrolyser, tank and ventilation.
- `cylinder_pressure`: new key `gas_constant`. With a mixture of air and hydrogen the gas constant of air gave too much
  trapped mass (17 % with an air ratio of 2.2); the default, 287 J/(kg K), does not change.

## 0.39.1 - 2026-12-29

- **Fixed, unsafe side:** `oring_select`, `oring_groove`, `oring_gap` and `oring_material` ignored `"moving": "yes"` written as a
  text: the seal counted as still and the back-up ring was missing. Same fault in `silicone`, `both_sides` and `heavy`
  (`circlip`). In `geom3d_calc` the text `"no"` counted as yes (`invert`, `intrinsic`, `clockwise`, `left_hand`). Every
  yes/no input now accepts true, false, "yes", "no", 1 and 0, and refuses any other value (D170).
- `pump_suction`: the atmosphere given as `p_tank` is refused, because `p_tank` is a gauge pressure; a warning tells that
  `fittings` = 1 is assumed. A bare pressure between 1,000 and 10,000 is suggested as Pa turned into bar, not as thousands of bar.
- Limit per call: 10 s, it was 5 (D170).

## 0.39.0 - 2026-12-29

- New drawer `seals_flanges`, level 53 (D169), 12 operations. **`oring_select` chooses an O-ring from the diameter and the
  pressure**: size (AS568 or metric), 70 or 90 Shore, back-up rings, groove, clearance of the fit. Then `oring_size`,
  `oring_gap` (pressure held by a clearance), `oring_groove` (check of a groove already drawn), `oring_material`;
  `sae_flange` (ISO 6162, 3000 and 6000 psi), `square_flange` (ISO 6164, 250 and 400 bar), `pn_flange` (EN 1092-1, PN 6 to
  100, DN 10 to 600), `flange_bolts`, `threaded_sleeve`, `circlip` (DIN 471 and 472), `eye_bolt` (DIN 580).
- New drawer `hydraulic_limits`, level 54 (D169), 12 operations for the situations that break a system: **`line_shock`, the
  water hammer of oil and of water**, with free air, closing time needed and broken column; **`pump_suction`, the cavitation
  of a pump**; `closed_oil` (oil pressed, or closed and heated), `valve_cavitation`, `cylinder_limits` (pressure multiplied on
  the rod side, runaway load), `cylinder_cushion`, `cylinder_load`, `regenerative_circuit`, `valve_cylinder` (proportional and
  servo valves), `cylinder_frequency` (shortest ramp), `oil_cleanliness` (ISO 4406), `filter_select`.
- New table `data/seals_flanges.json`: 349 sizes of AS568, 1,297 metric rings, grooves, extrusion limits, flanges and rings.
  Compared with a second public source, with the exceptions listed in NOTICE.

## 0.38.0 - 2026-12-29

- New drawer `hydraulic_parts`, level 52 (D168), 12 operations. **`power_unit` sizes a whole power unit from the flow that
  its pumps suck**: oil and tank (5-6 times the flow of a minute), pipes, heat, cooler, number of heaters. Then
  `hydraulic_motor`, `hand_pump`, `pressure_intensifier`, `accumulator_damper` (shock of a
  closing valve), `oil_cooler`, `port_select` (threaded ports and flanges for a flow), `blind_hole` (drill and depths,
  metric and G threads), `thread_shear` (stripping), `lifting_lug`, `bend_thrust`, `wound_roll`.
- `oil_heating` takes the sizes of the tank instead of its surface, an insulation, and gives the number of heaters: at most
  0.7 W/cm2 in still oil, 2 when a pump always moves it (0.37.0 warned only above 2). `oil_tank` compares the oil with
  the flow of the pumps.
- `oil_hydraulics`: `oil_viscosity` (ASTM D341, with the temperatures where an oil can work) and `orifice_flow`.
- `uncertainty_tolerances`: **`iso_fit`, the limits of ISO 286** for holes and shafts up to 500 mm (`H7/g6`), with the
  table in `data/iso286.json`. It was among the missing parts since the first projects.
- Projects: `shaft_hole_fit` asks the zones (H7, g6) instead of four deviations; `tapped_hole` gives the depths and says
  if the thread strips before the screw breaks.

## 0.37.0 - 2026-12-29

- New drawer `oil_hydraulics`, level 51 (D167), 10 operations for hydraulic power units and lines, from worksheets used
  in practice: `hydraulic_cylinders` (flows in and out, forces, movement of the tank level), `hydraulic_cycle`
  (flow over a cycle and volume of the accumulator), `tube_pressure` and `tube_select` (steel tubes for flow and
  pressure), `hose_select`, `hydraulic_pump` (displacement, choice from a catalogue, curves), `oil_heating`, `oil_tank`,
  `pilot_flow`, `terminal_strip`.
- New table `data/hydraulic_lines.json`: 92 sizes of precision tubes, pipes of ASME B36.10M in five schedules, hoses 1SN,
  2SN, 4SP, 4SH and R13 with working pressure and bend radius.
- A bare pressure of 180 or a bare flow of 60 in these operations is refused with the unit to write.

## 0.36.1 - 2026-12-29

The guided projects were compared with worked examples published by others, and every formula in them was read again.
**Update if you use the projects marked "wrong": their results were on the unsafe side.**

- Wrong, `glider_wing`: the bending moment at the root of the wing, and its stress, were half of the right value.
- Wrong, `concrete_beam`: the shear used the second span only; with spans of 6 and 4 m it was 30 % too low.
- Wrong, values fixed inside a project that did not follow the inputs: the capacity in `tank_level` (15 m3), the lead for
  the steps in `diy_cnc_router` (5 mm), the centres and inertias of the links in `two_axis_arm`, the moving mass in
  `conveyor`, the outside temperature and floor area in `heat_pump_house`.
- `footing`: the moment now has its partial factor; new checks of shear and punching; bending at the face of the column.
- `diy_cnc_router`: the inertia of the screw, forgotten, is often larger than that of the table; ratio to the motor.
- `conveyor`: mass of the belt and rollers, tension of the belt, load on the drum.
- `portal_frame`: compression and bending together in the posts, free to sway.
- More steps: `timber_floor` (supports, vibration), `concrete_beam` (load on one span only, stirrups, compressed concrete),
  `two_stage_gearbox` (really two stages, with the intermediate shaft), `retaining_wall` (blocked drains),
  `hydraulic_press` (buckling of the rod), `well_pump` (drawdown, pressure at the top), `model_rocket` (centre of
  pressure and stability), `camper_power` (days without sun).
- `project_guide` shows the formula and the fixed values of every step, and the published example when there is one;
  `docs/PROJECTS.md` too.
- Some projects ask new inputs: `project_run` names the missing ones.

## 0.36.0 - 2026-12-29

- New: **guided projects and chains of calculations**, drawer `projects` in level 1 (D154): 100 projects of ten trades
  (from a 50 cc engine to a footing, a circuit board, a heat pump, a mortgage). `project_list` finds them,
  `project_guide` says what to ask and which steps follow, `project_run` runs them, `chain_run` runs any list of
  steps. The result of a step enters the next one with its unit; a missing input is asked, never guessed.
- New: 135 operations in all. Ten new levels, 41-50: calculations shared by many projects, bearings and drives,
  constructions, surveying, power electronics and circuit boards, piston engines, boats and aircraft, forming and
  moulding, reliability and production, building services (D155-D164).
- New operations in 13 existing drawers (D165): pneumatics, valves, water hammer, pipe networks, accumulators,
  refrigeration, heating of a slab, orbits, drive cycles, braking, cornering, brushless motors, solar strings, motor
  starting, lightning, Kalman filter, sensor fusion, spectrum, cameras, colours, RAID, subnets, logic, Markov
  chains, interpolation, games, portfolio, scenarios, property, company value, titration, distillation, reactors,
  equilibrium.
- `euler_buckling` now warns that it describes a perfect member: for a scaffold tube 2 m high it gave 59.3 kN against
  40.0 kN with the imperfections of EN 1993-1-1. `column_resistance` gives the resistance of a real one.
- In the new operations a bare number that cannot be in SI units is refused with the unit to write (a battery of 74, a
  wear of 0.2, a copper layer of 0.035): a local model wrote all three.
- Stiffness accepts N/um.
- Documents: README with contents and a complete example of `project_run`; `docs/PROJECTS.md` with inputs, steps and
  reasons of every project; how to choose the levels in `llms-install.md`; how to add a project in `CONTRIBUTING.md`.
  The JSON examples of the README are now run by a test.

## 0.35.2 - 2026-12-23

- Documents only, no change in the calculations: a check of every published page against the code.
- README: level 0 and the example of `--self-check` said 42 tools, now 53; `eng_structures` has 10 operations, not 9;
  the platforms tested with this version are separate from those of earlier versions.
- Spec: numbers of operations and drawers for each tool, and no more operations "in phase 2": all are done.
- `SECURITY.md` gave support to 0.3.x only: it is the latest release. `llms-install.md`: times of `lean_check` with the REPL.
- `CLAUDE.md` said 29 levels, now 40.
- New `tests/test_doc_numbers.py`: these numbers are now compared with the code.

## 0.35.1 - 2026-12-23

- `round_uncertainty` writes very large and very small results with a power of ten, `(3.00 +- 0.05)e+20`, not a row of zeros.
- `coverage_factor` works with very large degrees of freedom: 1e30 stopped with an error.
- Both found by a probe with 1,194 calls on level 40.

## 0.35.0 - 2026-12-23

- New subject: **measurement uncertainty and tolerances**, level 40, drawer `uncertainty_tolerances`, 10 operations
  (D153, spec 5.31.0): the uncertainty of a formula by the law of propagation of the GUM, with correlations, effective
  degrees of freedom and second order, or by Monte Carlo; standard uncertainty from readings, limits, resolution or a
  certificate; rounding, comparison of results, conformity to limits, Cp and Cpk, tolerance chains, hole and shaft
  fits.
- `tensor_parallel` and `pipeline_parallel` say when a bare time from 1 up is read in seconds; `audio_frames` refuses a
  bare window or hop below 64 samples: 25 is more likely 25 ms. Found by a probe with 9,755 calls on levels 30-39.

## 0.34.0 - 2026-12-23

- New subject: **basic and generative neural networks**, level 39, drawer `neural_networks`, 12 operations (D152, spec
  5.30.0): activations with their slope, a small network forwards and backwards, initial weights, output size,
  receptive field and parameters of a stack of convolutions, convolution and pooling number by number, LSTM, GRU and
  RNN, scores of a classifier, ROC curve, noise schedules, a step of DDPM, DDIM or flow matching with guidance, the
  loss of a VAE, frames and mel bands of a sound.

## 0.33.0 - 2026-12-23

- New subject: **embeddings and search**, level 38, drawer `retrieval`, 10 operations (D151, spec 5.29.0): cosine, dot
  product and distance with shortened embeddings, a choice of relevant but different passages, BM25 and TF-IDF word by
  word, rank fusion, recall, MRR, average precision and nDCG, size and cost of vector indexes, product quantization,
  MaxSim and the contrastive loss.

## 0.32.0 - 2026-12-23

- New subject: **training of neural networks**, level 37, drawer `model_training`, 12 operations (D150, spec 5.28.0):
  SGD, Adam, AdamW and Lion step by step, learning-rate schedules, steps, time, energy and cost of a training, memory
  with ZeRO and activation checkpointing, the Chinchilla law, LoRA sizes, losses of distillation, DPO and PPO with
  their gradients, advantages (GAE and GRPO), merging of models, the best time between two checkpoints.

## 0.31.0 - 2026-12-23

- New subject: **sampling and quality of the answers**, level 36, drawer `sampling_quality`, 10 operations (D149, spec
  5.27.0): the probabilities after temperature, top-k, top-p, min-p, typical sampling and penalties, beam search,
  perplexity, distances between distributions, calibration, a paired test for two models on the same questions, Elo
  ratings, BLEU, ROUGE and edit distance, pass@k, agreement of two judges.

## 0.30.0 - 2026-12-23

- New subject: **tokenizers and context**, level 35, drawer `tokenizers`, 10 operations (D148, spec 5.26.0): byte pair
  encoding and WordPiece, training and encoding, the best cut of a Unigram vocabulary, UTF-8 byte by byte, entropy of
  the tokens, Zipf's and Heaps' laws, chunks with overlap, context and price of a request.

## 0.29.0 - 2026-12-23

No tag and no GitHub release of its own: published inside 0.30.0.

- New subject: **architecture of language models**, level 34, drawer `model_architecture`, 10 operations (D147, spec
  5.25.0): parameters and operations of a transformer from the numbers of its config file (dense, mixture of experts,
  latent attention), the key/value cache of each kind of attention, rotary embeddings with their scalings, attention
  weights with masks and ALiBi, normalizations, routing of the experts, state space layers, tokens of an image. The
  counts equal the published weights of seven models.

## 0.28.0 - 2026-12-23

- New subject: **several cards together**, level 33, drawer `multi_gpu`, 8 operations (D146, spec 5.24.0): Amdahl,
  Gustafson and the serial part from a measure, time of all-reduce and the other collectives by algorithm, a model
  split by tensor or by layer, pipelines, the best run of layers for cards with different memory and speed, one tensor
  over unequal cards, the busiest card of a mixture of experts, separate cards to read and to write.

## 0.27.0 - 2026-12-23

- New subject: **number formats and quantization**, level 32, drawer `quantization`, 10 operations (D145, spec 5.23.0): floating-point
  formats from fp64 to fp4 with the bits of a value, integer quantization with scales and zero points (the GGUF blocks
  Q8_0, Q4_0 and Q4_1 number by number), NF4 and ternary weights, size of a quantized model, noise and best clipping,
  integer-only rescaling, overflow of integer kernels, a row of GPTQ, SmoothQuant scales, storage of pruned matrices.
- Fixed: the largest double, 1.797e308, came out as infinity from every `eng_calc` operation.

## 0.26.0 - 2026-12-23

- New subject: **computer hardware**, level 31, drawer `computer_hardware`, 12 operations (D144, spec 5.22.0): bandwidth and
  latency of memories, base clock and multiplier, peak speed with the roofline, caches, disks and queue depth, PCI Express 1
  to 7, other serial links (NVLink, SATA, Ethernet), chains of links, models split between card and RAM, chip power against
  clock and voltage, energy and cost of computing, power supply.
- Units of transfer rate (`MT/s`, `GT/s`, `Gbit/s/pin`), not interchangeable with a clock in `MHz`.
- The version in the first line of the spec, still 5.4.0, is up to date.

## 0.25.0 - 2026-12-23

- New subject: **language models at inference**, level 30, drawer `llm_inference`, 8 operations (D143, spec 5.21.0): memory of
  weights and key/value cache with the longest context that fits, bounds on writing and reading speed, time of a request,
  conversations with and without a prefix cache, speculative decoding (also from the counts of a real run), distinct
  experts read by a mixture-of-experts model, waiting times of a server.
- Units of data (`GB` = 1e9 bytes, `GiB` = 2^30), of data rate (`GB/s`, `Gbit/s`) and of computing speed (`TFLOPS`). A bare
  `24` for a size is refused.

## 0.24.0 - 2026-12-22

- Bare numbers with two readings are refused or explained, not guessed (D142, spec 5.20.0). They come from a search in
  the inputs of the operations, after the bearing of 0.23.0.
- **Temperatures.** `25` without a unit was 25 K. Below 200 the unit is needed; from 200 up it is kelvin, and a warning says
  it. Keys in C (walls, solar panels, cables) refuse a number that looks like kelvin. `creep` and `link_budget`
  take `[600, "C"]`.
- **Rates and percentages.** A yearly `rate` of `5` was 500 %, a road `grade` of `6` was 600 %, a slip of `4` was 400 %:
  now refused with both ways to write them. `[5, "%"]` and `"5 %"` work for every pure number.
- **Values that cannot exist** were computed: Poisson ratios above 0.5 in `composite_ply`, `fracture_mechanics` and
  `sound_insulation`, efficiencies and utilisation factors above 1 in `counting_statistics` and `reactor_criticality`.
- Arguments that some engines send as text are read: `"True"`, `"[-oo, oo]"`, `"x"` for a list, `params` as JSON text, in a list
  of one or inside the name of the operation. Of 183 refused calls of the last two benches, 31 were `"True"`.
- `Infinity` in the bounds of `nsum` (a bare ValueError before), `year`, `hours`, `days`, `[1440, "rpm"]` for `n_rpm`.

## 0.23.0 - 2026-12-22

- Readings that were wrong in silence (D141, spec 5.19.0), from the same bench of 270 questions run again with
  the local model in 6 and in 8 bits.
- **A speed called `n`, `n1` or `n2` needs its unit** (`[1450, "rpm"]`): a bare number was read as rad/s, 9.5 times
  too fast in rpm (a bearing life of 702.6 h instead of 6,708.9 h). It touches `bearing_life`, `belt_drive`,
  `cnc_machining`, `gear_spur`, `shaft_torsion_bending` and `pump_system`. `omega` stays in rad/s.
- `at` gives the value at a point for `diff`, `partial_diff`, `gradient`, `divergence`, `curl`, `laplacian`,
  `jacobian` (with `determinant_value`) and `hessian`.
- `diff` warns when more than one variable is given: it derives with respect to the first only.
- `glaser_condensation` and `u_value` name the surfaces of their temperatures (`interface_names`).

## 0.22.0 - 2026-12-22

- Inputs as models write them, results that cannot be misread (D140, spec 5.18.0), from a bench
  of levels 3-29 with a local model (Qwen4 35B, reasoning on, 10 questions for each level).
- Results that were misread in silence: `fourier_fft` gives `dft_modulus` next to the amplitudes;
  `regression` gives `coefficient_names` and writes "intercept = ..., slope = ..."; the robot
  operations warn when `theta_deg` repeats `q` (the angles were counted twice);
  `delta_kinematics` refuses a `tower_angle_trim` above 30 degrees.
- `max_flow` writes the minimum cut that proves its result; `tool_life` repeats that `machine_rate`
  is per minute and gives it per hour; `section_properties` gives the unit of the inertia.
- The drawers of `eng_calc` list the values allowed for every text input (`mode`, `shape`,
  `support`...), read from the code by the new module `options.py`; the three geometry drawers
  list their keys.
- Accepted now: quantities as text (`"1.6 MPa"`), units with a power sign (`cm^4`, `m²`), `degC`,
  text values with spaces, hyphens or American spelling, `operation` repeated inside `params`.
- `ode`: `variables` in any order or missing, `dy/dt`, `y'(t)`, initial conditions among the
  equations, and `values` of the solution at `bounds`. `solve` takes an inequality,
  `solve_system` a JSON list, `jacobian` the components in `expr`, `ode_ivp` the unknowns only,
  `wavefunction` `[a, b]` with one variable, `lagrangian` L together with T and V.
- `circuit_ac_dc` impedance takes R, L and C by name; `disconnection_tn` gives the largest loop
  impedance without a cable; `lighting_lumen` works without the mounting height; doses accept
  Sv, mSv, Gy, mGy.
- Fixed: `laplace` with swapped variables ended in an internal error, `hessian` with a line of
  critical points in a bare TypeError, `fluid_pipe` with a roughness in the wrong unit in a bare
  ValueError.
- Small numbers: some engines cut a negative exponent in the arguments of a tool. The grammar of
  llama.cpp (build 7a7142b) refuses a zero at the start of an exponent, so `1.8e-05` arrives as
  `1.8e-0`, that is 1.8, with no error. The server cannot see it: the instructions and the drawers
  ask for decimals (`0.000018`), and text (`"1.8e-05"`) is accepted.
- New `tests/test_bench_levels_d140.py`. No operation added or removed.

## 0.21.0 - 2026-12-22

- First calls that are almost right (D139, spec 5.17.0), from a review of the repo and a bench
  with a local model (Qwen4 35B, reasoning on, levels 1 and 2). `6x^2` and `2(x + 1)` are products
  when they have one reading only (`1/2x`, `x^2y`, `2j` and `0x1F` stay errors). Wrong keys,
  fields, operations and functions get the closest valid names (`current for I`), and an unknown
  operation of `eng_calc` no longer lists all 187 names. `network_power`, `transformer_power` and
  `short_circuit_power` accept VA, kVA, MVA and GVA. `math_eval` has `radians` and `degrees`; an
  angle written `52.5 deg` or `52.5°` and an Italian number (`1.234,56`) get a precise message;
  a sum written as in Python is sent to `binom_cdf` or `summation`: without it the model made 37
  calls and gave no answer, with it 2 calls and the right one.
- `date_calc.diff` says that weekends and Italian holidays are already excluded from the
  business days and lists the holidays (`weekday_holidays_excluded`): the model subtracted them
  again and answered 12 days instead of 15. `month_calendar` says it too.
- The server instructions no longer describe the 9 response fields: the model copied them into
  its answers to the user in 15 answers out of 20.
- New module `hints.py` and `tests/test_first_call_d139.py`. No operation added or removed.

## 0.20.2 - 2026-12-22

- Release process: the GitHub About box (description, homepage, topics) is now kept in
  `docs/github_about.json` and published with `tools/release/publish_github.py`, which also
  pushes `main` and the new tags and creates the GitHub Release (dry run by default). The
  description gives 318 operations in 29 levels (the published one still said 89 engineering
  operations); topics go from 11 to 20. `tests/test_release_publish.py` fails when the
  description no longer matches the contract or the levels, checks the GitHub limits (350
  characters, 20 topics) and the release notes. New `docs/RELEASING.md` and
  `docs/releases/0.20.2.md`; the README says how to be notified of releases; the package
  description and keywords of `pyproject.toml` match the About box.

## 0.20.1 - 2026-12-22

- Documentation brought up to date with levels 16-29. README: the tool table lists the 13
  drawers that were missing (`cnc`, `control_signals`, `statistics` to `nuclear_radiation`),
  `eng_calc` now computes 23 drawers and 187 operations (the text still said 11 drawers and 89
  operations), level 0 lists all 42 tools (it said 30), and the status paragraph points to the
  levels table instead of repeating it. `CLAUDE.md` gives 42 drawers (it said 28) and the rule
  for new levels; `CONTRIBUTING.md` adds the same rule and the 8,000-character limit per level.
  No code change.

## 0.20.0 - 2026-12-22

- Reactor physics and radiation protection (D138, spec 5.16.0, level 29): drawer
  `nuclear_radiation` with 8 new operations of `eng_calc`. `reactor_criticality` (six-factor
  formula, one-group and modified one-group criticality of bare spheres, slabs, cubes and
  minimum-volume cylinders, reactivity in pcm and dollars); `reactor_kinetics` (point kinetics
  with delayed groups, inhour roots, stable period, prompt jump); `decay_heat` (Way-Wigner);
  `photon_shielding` (attenuation with no, linear or Taylor buildup, HVL, TVL, thickness for a
  target); `gamma_dose` (point, line and disk sources, air kerma, gamma constant, dose with decay);
  `dose_weighting` (ICRP 103 radiation and tissue weighting factors, committed dose);
  `neutron_moderation` (logarithmic energy decrement, collisions, macroscopic cross sections,
  moderating ratio, fission power); `counting_statistics` (net rate and its uncertainty, Currie's
  limits, MDA, dead time). Attenuation coefficients, gamma constants and delayed-neutron data are
  inputs. New module `tools/eng_radiation.py` and `tests/test_radiation_d138.py`: k_eff = 1 at
  the critical size, a numerical minimum-volume cylinder, the matrix exponential for the
  kinetics, integration of point sources, the decrement by integration and Lamarsh's collision
  counts. Mutation test: 43 of 43 caught.

## 0.19.0 - 2026-12-22

- Materials (D137, spec 5.15.0, level 28): drawer `materials` with 8 new operations of
  `eng_calc`. `composite_ply` (rule of mixtures, Halpin-Tsai, fibre fraction from weight,
  max-stress, Tsai-Hill and Tsai-Wu with load factors); `laminate_clt` (classical laminate theory:
  ABD matrices, effective moduli, midplane strains and curvatures, ply stresses, first-ply
  failure); `fracture_mechanics` (K with the geometry factors of Tada, critical stress and crack,
  plastic zone, G, ASTM E399 size); `crack_growth` (Paris law to a final crack or to K_Ic);
  `creep` (Larson-Miller, Norton with Monkman-Grant); `strain_life` (Coffin-Manson-Basquin with
  Morrow and SWT, Neuber on the cyclic curve, transition life); `rainflow_count` (ASTM E1049 with
  Miner damage); `solid_diffusion` (Fick's second law in a semi-infinite solid, Arrhenius). New
  module `tools/eng_materials.py` and `tests/test_materials_d137.py`: Voigt and Reuss bounds,
  failure surfaces reached by scaling, the off-axis modulus and the quasi-isotropic invariants,
  Tada's accurate edge-crack formula, an ODE solver for the Paris law, the ASTM E1049 example and
  a Crank-Nicolson solution. Mutation test: 44 of 44 caught.

## 0.18.0 - 2026-12-22

- Acoustics and building physics (D136, spec 5.14.0, level 27): drawer `acoustics_building` with
  8 new operations of `eng_calc`. `reverberation_time` (Sabine, Eyring, air absorption, room
  constant, critical distance, level at a distance); `sound_insulation` (mass law, double-wall
  resonance, coincidence frequency, composite R, level difference and D_nT); `noise_levels`
  (A-weighting of IEC 61672-1 on exact octave centres, L_eq and L_EX,8h, free field point and line
  sources, Maekawa barrier); `room_modes` (all modes of a rectangular room with their type, the
  Schroeder frequency); `resonant_absorber` (Helmholtz, panel, perforated); `u_value` (ISO 6946
  with the interface temperatures); `glaser_condensation` (ISO 13788, the vapour line as a lower
  convex hull, condensation planes and rates); `building_heat_load` (transmission, thermal bridges,
  ventilation, degree days). New module `tools/eng_building.py` and `tests/test_building_d136.py`:
  the normal-incidence mass law, the bending-wave speed at coincidence, the table of IEC 61672-1,
  I = W / (4 pi r^2), a mode enumeration and Weyl's count, finite-difference conduction, the
  saturation pressures of ISO 13788 and hand-built Glaser lines. Mutation test: 35 of 35 caught.

## 0.17.0 - 2026-12-22

- Low-voltage electrical installations (D135, spec 5.13.0, level 26): drawer
  `electrical_installations` with 8 new operations of `eng_calc`. `voltage_drop` (IEC 60364-5-52
  Annex G with reactance, the smallest standard section for a limit); `short_circuit` (IEC 60909
  from the network, the transformer with K_T and the line, peak current, minimum phase-to-earth loop
  current, adiabatic check with k of table 43A); `power_factor_correction` (capacitor power,
  capacitance for delta, star or single phase, current and loss ratios, resonance harmonic);
  `overload_protection` (IEC 60364-4-43 coordination, temperature factor, conductor temperature);
  `earth_electrode` (rod by Dwight, rods in a line, hemisphere, plate, TT condition);
  `disconnection_tn` (Z_s I_a <= U0 for curves B, C, D and the maximum length); `cable_losses`;
  `lighting_lumen` (lumen method and room index). Cable ampacity tables are not included: the
  tabulated I_z is an input. New module `tools/eng_install.py` and
  `tests/test_installations_d135.py`: the exact phasor drop with its second-order term, the reactive
  power of the computed capacitors, the published factors of table B.52.14, the rod by the
  average-potential method, hand-built impedances. Mutation test: 34 of 34 caught.

## 0.16.0 - 2026-12-22

- Motion of 3D printers and CNC firmware (D134, spec 5.12.0, level 25): drawer `printer_motion`
  with 8 new operations of `eng_calc`, formulas read in Marlin 2.1. `steps_per_mm` (belt, leadscrew,
  extruder, calibration); `trapezoid_move` (accelerate, cruise, decelerate, triangle profile, times);
  `junction_speed` (Marlin junction deviation from an angle or two directions, jerk equivalent);
  `input_shaper` (ZV, ZVD, MZV and EI impulses, residual vibration, the Marlin ZV fixed-point
  factor, delay and echo slots); `linear_advance` (advance length, extra extruder step rate,
  acceleration cap from the extruder jerk); `delta_kinematics` (carriage heights and trilateration);
  `corexy` (head to motors and back, motor step rates); `extrusion_flow` (volumetric flow, filament
  speed, step-rate check, speed allowed by the hotend). New module `tools/eng_printer.py` and
  `tests/test_printer_d134.py`: the maintainer's firmware values, a position integral of the speed
  profile, the corner geometry of the junction circle, shapers simulated with scipy.signal.lsim and
  Klipper's shaper definitions, delta by least squares. Mutation test: 36 of 36 caught.

## 0.15.0 - 2026-12-22

- Cryptography for study, not for real keys (D133, spec 5.11.0, level 24): drawer
  `cryptography_study` with 8 new operations of `eng_calc`. `rsa_textbook` (key from p, q, e with
  lambda and phi, CRT values, encryption, CRT decryption, signature and check); `diffie_hellman`
  (public values, shared secret, safe-prime check, order of g); `elgamal` (encryption, decryption,
  signature, verification); `elliptic_curve` (point addition, doubling, scalar multiple by
  double-and-add, Hasse bound, point count and point order over small fields); `classical_cipher`
  (Caesar, ROT13, Atbash, affine, Vigenere, rail fence); `cryptanalysis` (letter frequencies, index
  of coincidence, Friedman estimate, key length, Vigenere key and Caesar shift by chi-square against
  English); `hash_digest` (hashlib digests and HMAC); `key_strength` (password entropy, brute-force
  time, birthday bound). Every key operation warns that it is for study, not for real keys. Big
  integers go in and out as digit strings. New module `tools/eng_crypto.py` and
  `tests/test_crypto_d133.py`: published worked examples (Handbook of Applied Cryptography 8.18 and
  11.65, FIPS 180, RFC 4231, secp256k1 of SEC 2), sympy, brute-force point counts and scipy.
  Mutation test: 33 of 33 caught.

## 0.14.0 - 2026-12-22

- Information theory, codes and radio links (D132, spec 5.10.0, level 23): drawer
  `information_codes` with 8 new operations of `eng_calc`. `entropy` (Shannon entropy, efficiency,
  KL divergence, cross entropy, mutual information and conditional entropies); `huffman` (codes,
  average length, Kraft sum, compressed size of a text); `hamming_code` (encode and decode with the
  syndrome, extended SECDED code that detects double errors); `crc` (Rocksoft model with 10 presets
  of the reveng catalogue or custom parameters, check value); `checksum` (Luhn, ISBN-13, ISBN-10,
  Internet RFC 1071, Adler-32, Fletcher-16, XOR and sum of bytes); `channel_capacity` (AWGN
  Shannon-Hartley with Eb/N0, binary symmetric and erasure channels); `link_budget` (Friis, free
  space path loss, noise floor, sensitivity, margin, range, Fresnel zone); `modulation_ber` (BPSK,
  QPSK, M-PSK, square M-QAM, coherent and non-coherent FSK, and the Eb/N0 for a target BER). New
  module `tools/eng_info.py` and `tests/test_information_d132.py`: expected values from scipy,
  zlib, binascii, the reveng check values, enumeration of every codeword, a brute force over prefix
  codes and a Monte Carlo of BPSK. Mutation test: 36 of 36 caught.

## 0.13.0 - 2026-12-22

- Vehicles, batteries and renewable energy (D131, spec 5.9.0, level 22): drawer `vehicle_energy`
  with 8 new operations of `eng_calc`. `road_load` (aerodynamic, rolling, grade and inertia forces,
  wheel and source power with regeneration, top speed); `ev_range` (consumption and range from the
  road load or a given consumption); `battery_pack` (series-parallel pack, C-rate, internal
  resistance, Peukert); `solar_pv` (sun position, module power with the NOCT cell temperature, daily
  yield); `wind_turbine` (power with the Betz limit, tip speed ratio, torque, Weibull mean power, ISA
  air density); `gear_motor` (DC motor line through a gear, best ratio, inertia matching);
  `energy_storage` (flywheel, pumped hydro, capacitor, compressed air); `charging` (stored and grid
  energy, time, cost). New module `tools/eng_energy.py` and `tests/test_energy_d131.py`: expected
  values from numpy.roots, a rotation of the sun vector, numerical integration and a ratio scan.
  Mutation test: 34 of 34 caught.

## 0.12.0 - 2026-12-22

- Finance and valuation (D130, spec 5.8.0, level 21): drawer `finance` with 8 new operations of
  `eng_calc`. `loan_schedule` (French, Italian and bullet schedules, effective rate, APR with fees);
  `bond` (price from yield or yield from price, current yield, Macaulay and modified duration,
  convexity, DV01); `cost_of_capital` (CAPM, WACC, Hamada levered and unlevered betas);
  `black_scholes` (calls and puts with dividend yield, the five Greeks, implied volatility, parity);
  `depreciation` (straight line, declining balance with the switch, sum of years digits);
  `break_even` (units, revenue, target profit, margin of safety, operating leverage);
  `investment_appraisal` (NPV, IRR, MIRR, payback, discounted payback, profitability index);
  `rates_annuities` (nominal and effective rates, Fisher real rate, growing annuities and
  perpetuities). New module `tools/eng_finance.py` and `tests/test_finance_d130.py`: expected values
  from textbook figures, direct sums, finite differences, a binomial tree and `math_eval`. Mutation
  test: 32 of 32 caught.

## 0.11.0 - 2026-12-22

- Optimization and operations research (D129, spec 5.7.0, level 20): drawer `optimization` with 8 new
  operations of `eng_calc`. `transportation` (balanced or with a dummy row or column, HiGHS, dual
  prices); `assignment` (Hungarian method, rectangular, maximize); `shortest_path` (Dijkstra, and
  Bellman-Ford with negative weights and negative-cycle refusal); `max_flow` (Edmonds-Karp with the
  minimum cut); `min_spanning_tree` (Kruskal, forests, maximize); `knapsack` (0-1, bounded and unbounded
  by exact dynamic programming); `quadratic_program` (convex, KKT multipliers by enumeration of active
  sets); `critical_path` (CPM and PERT). New module `tools/eng_optim.py` and
  `tests/test_optimization_d129.py`: expected values from brute force, scipy.sparse.csgraph, an
  independent LP form, cut enumeration and SLSQP. Mutation test: 25 of 25 caught.

## 0.10.0 - 2026-12-22

- Statistics (D128, spec 5.6.0, level 19): drawer `statistics` with 8 new operations of `eng_calc`.
  `hypothesis_test` (z, one-sample, two-sample pooled and Welch, paired t, one and two proportions with
  the exact binomial p-value, variance, two variances, Mann-Whitney, Wilcoxon signed-rank; raw data or
  summary statistics); `confidence_interval` (mean, proportion by Wilson, Wald or Clopper-Pearson,
  variance, difference of means); `regression` (simple and multiple least squares, standard errors,
  t and p values, R^2, F, mean and prediction intervals); `anova` (one-way with eta squared and
  Tukey-Kramer); `chi_square` (independence with Yates and Cramer's V, goodness of fit);
  `sample_size` (mean, proportion with finite population, two means and two proportions with power);
  `bayes_conjugate` (beta-binomial, normal with known variance, gamma-Poisson, diagnostic tests);
  `correlation` (Pearson with the Fisher interval, Spearman, Kendall). New module
  `tools/eng_inference.py` and `tests/test_statistics_d128.py`: expected values from scipy.stats on
  raw data, exact permutation distributions, Monte Carlo coverage and power, and grid integration of
  the posteriors. Mutation test: 39 of 39 caught.

## 0.9.0 - 2026-12-22

- Control systems, signals and PLC timing (D127, spec 5.5.0, level 18): drawer `control_signals` with 9
  new operations of `eng_calc`. `tf_analysis` (poles, zeros, damping, unity feedback, step-response
  figures, system type and error constants); `frequency_response` (magnitude, continuous phase, Nyquist
  points, bandwidth, resonant peak); `routh_hurwitz` (exact array with the zero-first-element and
  zero-row cases); `root_locus` (asymptotes, breakaway points, j-omega crossings, stable gain
  intervals, closed-loop poles); `state_space` (canonical form, controllability, observability,
  transfer function, Ackermann pole placement and observer gain); `discretize` (zero-order hold, Tustin
  with and without prewarping, forward and backward Euler); `filter_design` (Butterworth and Chebyshev
  type I, low and high pass, analog or digital, order from a specification); `sampling` (aliasing,
  quantization, oversampling, anti-alias filter order); `plc_timing` (scan response times, shortest
  pulse, analog scaling, velocity-form PID). New module `tools/eng_control.py` and
  `tests/test_control_d127.py`: expected values from textbook closed forms, numpy roots, SymPy inverse
  Laplace and scipy.signal. Mutation test: 40 of 40 caught. Counts updated on purpose: 31 drawers, 230
  operations, levels 1-18.

## 0.8.0 - 2026-12-21

- CNC (D125, spec 5.3.0, level 17): drawer `cnc` with 6 new operations of `geom3d_calc`, all inputs in
  `params`. `tool_life` (Taylor life and speed, minimum-cost and maximum-production tool life);
  `surface_finish` (theoretical Rt and Ra of turning, closed-form Ra of the circular profile, scallop
  height of a ball end mill, radial chip thinning); `gcode_arc` (G2/G3 arc from I J or R: centre,
  sweep, length, start and end radius check); `toolpath_offset` (tool radius offset of a closed polygon,
  sharp corners, refusal when an edge would vanish); `thread_geometry` (ISO 68-1 diameters from the ISO
  262 coarse pitches, tap drill, thread milling path and feed); `five_axis` (both tilt and rotary angle
  pairs of AC and BC tables for a tool axis, the one closest to the previous pose, singularity on Z).
  New module `tools/geom3d_cnc.py` and `tests/test_cnc_d125.py`: expected values from the inverse law,
  a grid search of the cost, geometric constructions, adaptive quadrature and scipy rotations. Counts
  updated on purpose: 30 drawers, 220 operations, levels 1-17.
- Frames (D126, spec 5.4.0, level 10): new operation `eng_calc.frame` in the drawer `eng_structures`,
  2D and 3D rigid-jointed frames with the direct stiffness method. Nodal forces and moments, uniform
  member loads in global axes, supports per direction, section data per member, member orientation in
  3D. Results: nodal displacements and rotations, reactions, end forces in local axes, axial force,
  largest bending moment of every member (also inside the span), torsion, local axes, exact strain
  energy, degree of static indeterminacy. A mechanism is refused. New module `tools/eng_frame.py` and
  `tests/test_frame_d126.py`: expected values from SymPy `Beam`, `beam_calc`, textbook cantilever
  formulas, global equilibrium, rigid rotations and the plane frame embedded in 3D. Mutation test: 34 of
  34 caught. The answer of `truss` no longer says that frames are missing. 221 operations.

## 0.7.0 - 2026-12-21

- Robotics (D124, spec 5.2.0, level 16): drawer `robotics` with 6 new operations of `geom3d_calc`, all
  inputs in `params`. `robot_fk` (classic or modified Denavit-Hartenberg, revolute and prismatic joints,
  tool frame, pose as matrix, quaternion and ZYX angles, every link frame); `robot_jacobian` (geometric
  Jacobian, twist, joint torques from a wrench, singular values, manipulability, singularity of the whole
  Jacobian and of its linear rows); `robot_ik` (closed form for planar 2R and 3R arms, damped least
  squares with joint limits otherwise); `robot_dynamics` (recursive Newton-Euler: torques, mass matrix,
  gravity and Coriolis terms); `trajectory` (cubic, quintic, trapezoid with given time or minimum time,
  Cartesian straight line with SLERP); `mobile_robot` (differential drive: forward, inverse, odometry
  with exact arcs). New module `tools/geom3d_robot.py` and `tests/test_robotics_d124.py`: every expected
  value comes from an independent method (closed forms, finite differences of the forward kinematics,
  the Lagrange equations of the two-link arm, energies from the link frames, linear systems solved in
  the test). Counts updated on purpose: 29 drawers, 214 operations, levels 1-16.

## 0.6.0 - 2026-12-21

- Levels (D123, spec 5.1.0): the 28 drawers are grouped into **15 numbered levels** by subject, and
  `OCE_MATH_LEVELS` lists only the chosen ones: a list (`1,9`), a range with both ends included
  (`1-7`) or both (`1,3-5,9`). `0`, an empty value or no variable lists every drawer, as before. An agent
  that only needs arithmetic reads level 1: `math_eval` and `math_verify`, 2,323 characters of schema
  instead of 47,650 for all the drawers. A drawer outside the chosen levels is not listed but can still be
  called. A wrong value (unknown level, backward range, empty item, text) stops the server at start
  with exit code 2 and a message that gives the valid levels; `--dump-schemas` refuses it the same way.
  With `OCE_MATH_TOOLSET=classic` only `0` or no variable is accepted. The numbers are frozen: new
  levels (robotics will be 16) are added at the end. New `levels.py`, the level table in the spec
  (written by `--sync-spec` between the `LEVELS-START/END` markers), the README section "Levels" with a
  client example, new `tests/test_levels_d123.py`. `--self-check` reads the expected tools when it runs
  (before: at import) and calls the optics drawer even when the levels hide it; with level 1 alone it
  stopped with an error.
- Test image (`tools/test-image/`, image 1.0.0): Dockerfile on `python:3.12-slim-bookworm`, the pinned
  requirements exported from `uv.lock` and `build.sh`, for a pipeline that runs the tests in Docker without
  network. Measured on Ubuntu 22.04: build in 72.0 s; full suite inside the image with `--network none`
  (`PYTHONPATH=src python -m pytest -q -p no:cacheprovider`): 1,779 passed, 9 skipped in 154.23 s.

## 0.5.0 - 2026-12-10

Version 0.4.1 was never released: its changes below are part of 0.5.0.

- Drawers (D122, spec 5.0.0): tools/list shows **28 tools** instead of 10, none with more than 12
  operations. `eng_calc` (89 operations) is split by subject into 11 drawers (`eng_structures`,
  `eng_stress`, `eng_machine_design`, `eng_dynamics`, `eng_fluids`, `eng_thermo`, `eng_heat`,
  `eng_electrical`, `eng_optics_waves`, `eng_modern_physics`, `eng_chemistry`), `math_solve` (39) into 5
  (`math_algebra`, `math_calculus`, `math_vector`, `math_ode_transforms`, `math_physics`),
  `number_theory` (26) into 3 (`number_primes`, `number_modular`, `number_integers`) and `geom3d_calc`
  (24) into 3 (`geom3d_transforms`, `geom3d_measure`, `geom3d_sketch`); the other 6 tools are listed as
  they are. A drawer has only the fields that its operations use and its parent tool computes, so the
  results are the same. The description of an `eng_*` drawer lists the `params` keys of each operation.
  An operation asked of the wrong drawer is refused with the name of the drawer that has it.
  `OCE_MATH_TOOLSET=classic` lists the 10 tools as before; every name of both sets can always be called.
  New `drawers.py`, generated `drawers.json` and `docs/spec/oce_math_mcp_drawers.json` (written by
  `--sync-spec`, also in the dataset folder), the drawer table in the spec, `--dump-schemas` and
  `--self-check` on the listed tools. Size of the schemas as OpenAI functions in compact JSON: 48,658
  characters for the 28 drawers, 29,229 for the 10 tools. New `tests/test_drawers_d122.py`.
- Documentation for any language model (D120, spec 4.35.1): the README, `CLAUDE.md`, the spec and the
  package description and docstring no longer name a target model. The server works with any model
  that can call tools, local or hosted, through any MCP client; Qwen3.6 stays only as an example and as
  the model of the measured starting benchmark. New `tests/test_model_neutral_docs.py` (6 tests) keeps
  it so.
- `SECURITY.md` said that the Linux memory limit was not tested, while the README records it as measured
  (`RLIMIT_AS`, 1,073,741,824 bytes for `memory_mb = 1024`). Now both say measured; the process groups that
  stop Lean on Linux stay not tested. New `tests/test_security_doc.py` (2 tests).
- The README says that any AI with MCP access can use the server, local or in the cloud (Claude Code,
  Claude Desktop, OpenAI Codex, Gemini CLI). The README and `llms-install.md` give the Codex entry
  (`~/.codex/config.toml`) and the Gemini CLI file (`~/.gemini/settings.json`); the project has not tested
  these two clients. 3 more tests in `tests/test_model_neutral_docs.py`.
- Spec 4.35.2: 13 input keys that the code accepts were missing from the spec rows of 3 `eng_calc`
  operations: `nu` and `rho` of `convection_correlation`, `mixed` of `heat_exchanger_ntu` (with the 5
  `flow` values) and `altitude` and the suffixed state keys of `psychrometrics`. New
  `tests/test_spec_keys.py` checks every key of the 89 operations against the spec.
- `math_numeric.quad` with 3 or more variables (D121, spec 4.36.0): with at most 15 digits it integrates with
  scipy `nquad` (nested QUADPACK) in double precision. The field of a charged sphere as a triple integral in
  spherical coordinates went over the 5 s limit and now takes 0.45 s (relative error under 1e-10). A QUADPACK
  warning or a non-finite value is a `MATH_ERROR`. 1 and 2 variables and more digits keep mpmath. 8 tests in
  `tests/test_quad_3d_d121.py`; mutation check: 7 caught out of 7.

## 0.4.0 - 2026-11-27

New formulas from the coverage measured on 2026-11-25 (233 formulas missing out of 903 in 11 Wikipedia
pages), one group at a time.

- Kinetic theory of gases (D87, spec 4.11.0, `eng_kinetic.py`): operation `eng_calc.kinetic_theory` with 7
  modes: `speeds` (most probable, mean, rms and mean relative speed, mean translational energy, speed of sound
  from the degrees of freedom), `pressure` (p = rho <v^2> / 3, temperature and number density), `distribution`
  (Maxwell-Boltzmann density, cumulative fraction, fraction above a speed without cancellation in the tail,
  fraction between two speeds), `mean_free_path` (from the kinetic diameter, the cross-section or the
  viscosity; collision frequency, time between collisions, Knudsen number), `wall_flux` (impingement rate,
  effusion through a hole, mass flow), `graham` (rate ratio or unknown molar mass) and `equipartition`
  (molar heat capacities, gamma, internal energy). `eng_calc` 79 operations, contract 192. 7 tests in
  `tests/test_kinetic_theory_d87.py` against the moments of the distribution integrated with mpmath, scipy's
  chi distribution, the double integral of the wall flux and page and NIST values. Mutation check: 38
  changed formulas out of 38 caught. The `eng_calc` description in the contract now also names the
  topics of D64-D73 and D87 (it stopped at D60).
- Newtonian gravitation (D88, spec 4.12.0, `eng_grav.py`): operation `eng_calc.gravitation` with 7 modes:
  `two_bodies` (force, potential energy, fields, mu), `point_masses` (field vector and potential at a point of
  up to 1000 point masses, centre of mass, force and energy of a test mass), `sphere` (uniform solid sphere or
  hollow shell inside and outside, mean density, binding energy), `ring` (field and potential on the axis,
  largest field), `rotating_body` (effective gravity at a latitude, plumb-line deflection), `gauss` (flux and
  enclosed mass) and `potential_difference` (without cancellation for close radii; work and the error of the
  uniform-field approximation). `eng_calc` 80 operations, contract 193. 7 tests in
  `tests/test_gravitation_d88.py` against numpy sums, the gradient of the potential, the shell theorem
  integrated from rings with mpmath, Gauss's flux through a cube with scipy, numpy vectors in the rotating frame
  and page values. Mutation check: 39 changed formulas out of 39 caught.
- Review of D87-D88 (D89, spec 4.12.1): `gravitation.rotating_body` gives `g_tangential` and `deflection_deg`
  towards the equator as values >= 0 in both hemispheres (they had the sign of the latitude, while the spec
  said "towards the equator"). The ideal-gas table of the page (section Kinetic theory) is now checked row by
  row in `tests/test_ideal_gas_table_d89.py` (5 tests); the page's adiabatic cell equates the work done by the
  gas with the work done on it (opposite signs): the server follows C_V (T2 - T1) for the work on the gas.
  `CITATION.cff` describes the last released version (0.3.0); a test reads it from the CHANGELOG. Linux tested
  again on the code of 0.4.0 in progress: 1,045 passed, 7 skipped in 58.30 s, self-check
  7.83 s; `RLIMIT_AS` read from `/proc/<pid>/limits` of a worker (1,073,741,824 bytes for memory_mb = 1024). Mutation check: 7 changed
  lines out of 7 caught.
- Audit of the repository (D90-D97, spec 4.13.0): mechanical checks (every operation of the contract answers,
  the keys of `eng_calc` are all in the spec, no broken link), a robustness exploration of D87-D88 and a
  one-pass review by 10 agents (5 scanners by area, 5 verifiers that reproduced each finding); 23 defects
  confirmed and reproduced, all fixed with tests and a mutation check, together with the defects found
  while fixing them (in D90, D91, D93, D96 and D97).
  - `verified` (D90): `diff` gave false for every derivative (the numerical reference went through
    `complex()` inside `mpmath.diff`); now a 40-digit reference, also for `partial_diff`, which compared the
    derivative with itself. `is_zero` took 1e-11 and an undefined `zoo` as zero (`check_solution` accepted
    x = 0 for 1/x = 1); now exact numbers are compared exactly and the numeric fallback is relative.
    Systems of ODEs and `polynomial` nroots, discriminant, resultant, vieta, coeffs and degree said true
    without a check; now each one has an independent check. No solution found means not verified.
  - Counts and bounds (D91): `poisson_pmf`, `binom_pmf` and their CDFs, `gcd`, `lcm`, `mod_inv` and
    `round` refuse non-integer counts (2.5 gave a gamma-based probability, 12.5 was truncated to 12);
    `quad` and `multi_integrate` refuse bounds in the wrong order (they gave 0.0 and "x" for a triangle);
    `multi_integrate` checks its result with a real numerical integral (before, `evalf` left an `Integral`
    and `verified` was false for every multiple integral).
  - `eng_calc` (D92): `control_system` second_order exact rise and settling times for any damping
    (zeta = 1e-5 gave tr_10_90 = 7.30 s instead of 1.0196 s); the beta thermistor never answers below 0 K;
    `bolt_joint` takes the magnitude of the shear and refuses a negative tension; `gear_spur` needs a
    pressure angle between 0 and 45 degrees; `belt_drive` refuses `m_l` without `P`; `psychrometrics`
    refuses `RH2` (dehumidifying coil) when heating.
  - `geom3d_calc` (D93): counts must be integers and are checked before any list is built; a flat mesh has
    `centroid` and `inertia` null with a warning (they were nan); a parametric curve with non-finite points
    or a divergent length is an error, and any other curve whose points or length leave the floating-point
    range is the D74 MATH_ERROR (an involute with base radius 1e306 gave ok = true with length "oo"); two
    messages of `pattern` were still in Italian.
  - `python_sandbox` (D94): numpy integers count for the sequence cap; the shift cap is on the result.
  - `kinetic_theory` and `gravitation` (D95): extreme inputs give the error of D74 instead of the bare
    Python text (119 cases in 11 groups before, 0 after).
  - Parser and pool (D96): exponent-form imaginary literals such as `1e400j` are exact (they failed on
    `Fraction(repr(inf))`); a redundant branch removed; the pool refuses a size below 1.
  - Messages (D97): twelve texts were still in Italian ("Modulo per zero.", "polyroots non converge.",
    "box o cylinder"...). The language test of D81 read only STRING tokens, and on Python 3.12 and later the
    text of an f-string is an FSTRING_MIDDLE token; now it reads both and looks for more Italian words.
- Statistical mechanics and thermodynamic relations (D98, spec 4.14.0): the 60 formulas of the Termodinamica
  sections still missing (Statistical physics, Thermodynamic potentials, Maxwell's relations, Quantum
  properties). New operation `eng_calc.statistical_mechanics` (`eng_stat.py`) with 4 modes: `entropy` (Gibbs
  from a list of probabilities, Boltzmann from Omega or ln Omega, bits, largest entropy), `entropy_heat`
  (Q / T, C ln(T2 / T1) without cancellation, entropy generated with a reservoir), `maxwell_juttner`
  (relativistic gas with mpmath: theta, <gamma>, mean energy, densities in p and in gamma) and
  `partition_functions` (translational, vibrational and rotational Z of a molecule, U, C_V, S, A).
  New operation `math_solve.thermo_relations`: from U(S, V), H(S, p), A(T, V), G(T, p), S(U, V, N), the grand
  potential Omega(T, V, mu) or an equation of state p(V, T) it gives the other quantities (S, p, V, T, mu,
  U, H, A, G, C_V, C_p, kappa_T, alpha), checks the Maxwell relations and the Gibbs-Helmholtz identities of
  the page by two routes, and evaluates everything at a point with `at`. `eng_calc` 81 operations,
  `math_solve` 35, contract 195. 20 tests in `tests/test_statistical_mechanics_d98.py` and
  `tests/test_thermo_relations_d98.py` against mpmath sums, integrals and finite differences, the
  Sackur-Tetrode equation, the NIST standard entropy of argon (154.846 J/(mol K)) and the van der Waals
  closed forms. Mutation check: 78 changed lines out of 80 caught; the 2 left are the two checks
  (`holds`, the numerical derivative) that cannot fail on correct code. Found while working: the
  `show_steps` field of four tools said "steps in Italian" (they are in English since D61).
- Quantum angular momentum and wavefunctions (D99, spec 4.15.0): the 23 formulas of Meccanica quantistica
  still missing (intro, Wavefunctions, Angular momentum). New mode `modern_physics.angular_momentum`:
  magnitudes of L, S and J, the allowed m_l, m_s, j and m_j, z components, orbital and spin magnetic moments
  with the CODATA electron g factor, the Lande factor g_J and, with a field B, U = -mu_z B and the weak-field
  Zeeman energies. New operation `math_solve.wavefunction`: probability density, probability current,
  probability of a box (also several particles), momentum-space wavefunction and the Schroedinger check
  (energy of an eigenstate, or the residual of the time-dependent equation). Its numerical checks use
  mpmath in 1D and a fixed 48-point Gauss-Legendre grid per dimension up to 3D: scipy nquad needed 2,892,120
  calls (8.09 s) for one 3D probability, beyond the 5 s limit of a call. `math_solve` 36 operations, contract
  196. 15 tests in `tests/test_quantum_angular_momentum_d99.py` and `tests/test_wavefunction_d99.py` against
  Clebsch-Gordan sums of sympy.physics.quantum.cg, closed forms (Gaussian packet, infinite well, harmonic
  oscillator) and mpmath integrals. Mutation check: 43 changed lines out of 44 caught; the one left is the
  tolerance of the multi-dimensional check, which matters only if SymPy's integral were wrong. Found while
  working: `pytest.approx` keeps an absolute tolerance of 1e-12 when only `rel` is given, so comparisons of
  small quantities (hbar, mu_B, energies in J) passed for any value; the tests of D98 and D99 now use abs=0.
- General wave functions and modulation (D100, spec 4.16.0): the 22 formulas of Onde still missing
  (Modulation indices, General wave functions). New operation `eng_calc.waves` with 7 modes: AM, FM and PM
  modulation indices (with the Carson bandwidth), damped waves, superposition of plane waves (also the
  page's double-sum amplitude), standing waves with nodes and antinodes, beats with phase and group
  velocity, two waves out of phase, the KdV soliton (peak, full width at half maximum, area). The wave
  equation and the KdV equation are checked by `math_verify.check_solution`; "n, m in Z" is text. Two
  misprints of the page are corrected and noted in the code (the + omega2 t of the beats, the 2 A of the
  out-of-phase sum). `eng_calc` 82 operations, contract 197. 11 tests in `tests/test_waves_d100.py` against
  direct sums of the sine waves, mpmath integrals and roots and the FM broadcast value (Carson bandwidth
  180 kHz for 75 kHz deviation and 15 kHz audio).
- `math_verify.check_solution` with derivatives (D101, spec 4.17.0), found while testing D100: `diff(y, x)`
  was taken on the bare symbol y (= 0) before the solution was put in, so `exp(-(x - 2 v t)^2)` passed the
  wave equation with residual 0, and `diff(y, x) - y = 0` with y = x**2 or y = exp(x) said that the value of
  x was missing. While the equations are read, each name of the solution now stands for its value; a
  residual left only in the solution's own variables that is not zero gives `valid` false (residual
  `x*(2 - x)` for y = x**2). A value that makes an equation undefined still gives the residual zoo (D90).
  6 tests in `tests/test_check_solution_d101.py`. Mutation check of D100 and D101: 48 changed lines out of
  48 caught (47 at the first run: simplifying the residual before looking for missing names was not
  tested). One check of the KdV soliton takes 0.39 s, of the soliton travelling the wrong way 0.65 s.
- Lagrangian mechanics, central forces and reference frames (D102, spec 4.18.0): the 21 formulas of
  Meccanica classica still missing (Generalized mechanics, Euler's equations for rigid body dynamics,
  Central force motion, Galilean frame transforms). New `math_solve.lagrangian`: L (or T and V) written with
  x' for dx/dt; gives the generalized momenta, the Euler-Lagrange equations in the notation of
  `math_solve.ode`, the energy function, the Hamiltonian by the Legendre transform with Hamilton's equations
  (null with a warning for a singular L), the cyclic coordinates, energy conservation and, along a `path`,
  the action and whether the path is stationary. New `math_solve.central_force`: Binet equation, force law
  from an orbit and orbit from a force law when the equation is linear in u = 1/r (a nonlinear one, as
  F = -k r, ran 247 s in dsolve: the server names the equation for `math_solve.ode`). New
  `eng_calc.reference_frames` with 4 modes: Galilean frames with the apparent force, rotation about a fixed
  axis, rotating frames (rate of a vector, Coriolis, centrifugal and Euler accelerations), Euler's equations
  of a rigid body with the inertia tensor (symmetric, positive definite, triangle inequality). The 4
  notation formulas of the page are text. `eng_calc` 83 operations, contract 200. 54 tests in
  `tests/test_lagrangian_d102.py`, `tests/test_central_force_d102.py` and `tests/test_reference_frames_d102.py`
  against textbook equations of motion, the Legendre transform found with scipy, orbits integrated with
  scipy from the returned force, and the other frame computed with rotation matrices and finite
  differences. Mutation check: 43 changed lines out of 43 caught (38 of 40 at the first run: the explicit
  time derivative in d/dt of the momentum and the case of several velocities for one momentum were not
  tested). One call takes 0.14 to 0.54 s, the double pendulum 2.34 s: simplify is used up to 100 operations,
  cancel and factor_terms above (simplify of the double pendulum Hamiltonian took 2.44 s and the call 12.08
  s, over the 5 s limit). Measuring also showed that the numerical check of the action called the compiled
  function the wrong way and always said not verified; the test now checks `verified`.
- `lean_check` through a persistent Lean REPL (D103, spec 4.19.0, `tools/lean_repl.py`): the Lean tests
  timed out now and then (3, 2 and 0 checks out of 3 in three runs) because `lake env lean` loads Mathlib at
  every check (15.46 s even for `#check Nat`). The server keeps one
  [Lean REPL](https://github.com/leanprover-community/repl) with Mathlib loaded once and checks every proof
  from that environment: first check 16.49 s, the next 40 checks 0.039 to 0.076 s (median 0.049 s). The
  answers are the same as with `lake env lean` (5 cases compared, error lines included) and a definition of
  one check is not visible in the next. The REPL restarts every 1,000 checks (+0.24 MB per check measured),
  after a check over 60 s and after a crash; loading Mathlib has its own 300 s limit. Code with `import`
  lines, a missing or broken REPL (with a warning) and `OCE_MATH_LEAN_REPL=0` use `lake env lean` as
  before; `OCE_MATH_LEAN_REPL=warm` loads Mathlib when the server starts. `--install-lean` clones the REPL
  at the tag of the pinned Lean version and builds it (27 s, 11 MB), and refuses a clone for another
  version. A server killed with `taskkill /F` leaves 0 `repl` processes after 3 s (Job Object). 26 tests
  in `tests/test_lean_repl_d103.py`: 24 with a fake REPL in Python (`tests/fake_lean_repl.py`, same JSON
  protocol: restart after timeout, crash, refusal and recycling, start limit, 16 concurrent checks, fallback,
  warm-up and shutdown in the server, install) and 2 with Lean. The older `lean_check` tests now take less
  than 0.23 s each. Mutation check: 23 changed lines out of 24 caught; the one left (`ensure_ascii=True`,
  surrogate pairs for 𝔸) gives the same answers, because the REPL reads both forms.
- Ten more functions in the parser and exact sums in the numerical evaluation (D104, spec 4.20.0): `sech`,
  `csch`, `acoth`, `asech`, `acsch`, `asec`, `acsc` and the orthogonal polynomials `legendre(n, x)`,
  `hermite(n, x)`, `laguerre(n, x)` (expanded for an integer degree, at most 200; a symbolic degree stays) in
  every expression field. Measuring showed that the expanded polynomials lost their digits in floating point
  (legendre(100, x): error 9.2e19 times its largest value on [-1, 1]); `compile_expr` and `compile_mp` now
  compute a sum that cancels again with exact rationals and round it once, a polynomial in one variable
  through Horner on integers. Error at degree 100 now below 1e-14; `x**2 - 2*x + 1` at 1 + 1e-8 gives 1.0e-16
  instead of 0.0; a short sum costs at most 2.8 microseconds more. `math_numeric.quad` of
  `legendre(200, x)**2` takes 3.23 s. The function table of the spec now lists every name `math_eval` reads
  (43 were missing). 29 tests in `tests/test_parser_functions_d104.py` against mpmath at 30-60 digits, the
  orthogonality integrals and numpy's Gauss-Legendre nodes. Mutation check: 23 changed lines out of 23 caught.
- Nuclear scattering (D105, spec 4.21.0, `eng_scatter.py`): the 15 missing formulas of nuclear physics
  (sections "Nuclear scattering theory" and "Fundamental forces"). New `eng_calc.nuclear_scattering` with
  3 modes: `breit_wigner` (resonance cross section with the statistical factor g, the total width, the
  lifetime and the peak; k given or from the reduced mass), `rutherford` (cross section, impact parameter,
  turning point, counts from the fluence; alpha or Z1 and Z2) and `mott` (two identical particles of spin s
  with the interference term; the misprints of the page corrected). New `math_solve.born_scattering`: the
  first Born approximation for a central potential V(r), amplitude and cross section in q and in theta, a
  Coulomb tail regularized (V = alpha / r gives Rutherford), numbers for any V(r) with `at` (Woods-Saxon has
  no closed form: with `at` 0.31 s to 1.56 s). SymPy integrates with the Meijer G method only: Woods-Saxon gave up in
  0.10 s instead of 16.03 s (over the 5 s limit), the closed forms of 15 potentials are the same. New units:
  wavenumber (`1/fm`), coupling (`MeV*fm`), fluence (`1/cm2`). The 7 Lagrangians of the fundamental forces are
  definitions with no number to compute: counted as text. `eng_calc` 84 operations, contract 202 (the README
  said 82 engineering operations since D102, now 84). Found measuring: `compile_mp` (D104) had a step between the rounded and the exact path of a sum (up to 50 units in the last place, and 1e-30 when mpmath raises the precision, as `quadosc` does to 340 bits, because its constants kept the digits of the compilation), so `quadosc` did not converge: Woods-Saxon with `at` took 17.68 s. Now it computes with 10 guard digits, rounds once and rounds each constant at the working precision: 1.56 s, same value. 65 tests: 37 in `tests/test_nuclear_scattering_d105.py` against the Lorentzian line (half height, area), the neutron de Broglie wavelength, hbar in eV s, the classical relation dsigma/dOmega = b / sin(theta) |db/dtheta| by finite differences, energy conservation at the turning point and the symmetrized Coulomb amplitudes computed with mpmath; 26 in `tests/test_born_d105.py` against the textbook Yukawa, gaussian and square-well amplitudes, the Rutherford cross section of `eng_calc` and the Fourier integral of QUADPACK (QAWF), the time limit and the rounding of `compile_mp`. Mutation check: 59 changed lines out of 59 caught (the first run caught 21 of 33 in `eng_scatter.py`: `pytest.approx` kept its default abs = 1e-12, which accepts any cross section of 1e-28 m2; fixed in the test).
- Electromagnetic radiation and photometry (D106, spec 4.22.0, `eng_photonics.py`): the 12 missing formulas of
  the photonics page (sections "Physical optics (EM luminal waves)" and "Astrophysics definitions"). New
  `eng_calc.em_radiation` with 3 modes: `poynting` (N = E x B / mu0 or E x H, flux through a flat surface),
  `plane_wave` (E0, E_rms, B0, B_rms, intensity, energy and momentum density, pressures) and
  `radiation_pressure` (reflectance, angle of incidence, force, momentum and energy; the page's p = U / c and
  P = I / c = p / (A t)). New `eng_calc.photometry` with 5 modes: `luminosity_distance`,
  `apparent_magnitude`, `distance_modulus`, `color_index` (U - B, B - V), `bolometric_correction`. New units:
  `au`, `ly`, `pc`, `kpc`, `Mpc`, irradiance (`W/m2`, `mW/cm2`, ...), electric field (`V/m`, `kV/m`, ...).
  `eng_calc` 86 operations, contract 204. 31 tests in `tests/test_photonics_d106.py` against the Poynting
  vector by components, its time average over a period with numpy, the IAU 2015 nominal Sun (1 au from L and
  S; M_V = 4.83 from m = -26.74), Sirius (M = 1.43) and the round trips of every relation. Mutation check: 48
  changed lines out of 48 caught.
- Magnetic dipoles and magnetic circuits (D107, spec 4.23.0, `eng_magnetics.py`): the 9 missing formulas of
  the electromagnetism page (sections "Magnetic circuits" and "Magnetic fields and moments"). New
  `eng_calc.magnetic_dipole` with 3 modes: `field` (r = x - x', vector potential A and field B = curl A of a
  point dipole), `moment` (m = (1/2) int r x J dV for a polygonal loop, exact, or N I A n for a flat loop)
  and `torque` (tau = m x B, U = -m . B, also summed over pieces in their own fields). New
  `eng_calc.magnetic_circuit`: magnetomotive force F = N I, reluctance of segments in series, Hopkinson's law
  F = Phi R, B, H and the drop H l of each segment. New unit kind reluctance (`1/H`, `A/Wb`, `kA/Wb`,
  `MA/Wb`). `eng_calc` 88 operations, contract 206. 23 tests in `tests/test_magnetics_d107.py` against the
  dipole field by components with numpy, B = curl A by central differences on the tool's own A, the far field
  of a circular loop (`magnetism.loop`), a 10000-sided polygon against its exact area, the spinning charged
  sphere q omega R^2 / 5 with `math_solve.multi_integrate`, tau = -dU/dtheta and the closed core of
  `magnetism.toroid`. Mutation check: 54 changed lines out of 54 caught.
- Postulates of special relativity (D108, spec 4.24.0): the 5 missing formulas of the relativity page
  (section "Postulates of Special Relativity") are the symbol c_0, the speed of light in vacuum. `c_0` and
  `c0` are now names of the constant `c` in `const()` and `eng_calc.physical_constant` (kept apart from the
  short symbols, so the symbol shown stays `c`). No new operation: 17 tests in `tests/test_postulates_d108.py`
  check both postulates on `special_relativity` (c added to any frame velocity stays c, a light ray stays
  lightlike after a boost, c bounds every speed; the interval is invariant, two boosts make one boost with
  the added velocity, the opposite boost undoes the boost). Fixed: `velocity_addition` with `u` above c said
  "must be less than the speed of light", but u = c is allowed there; it now says "must not exceed".
  Mutation check: 14 changed lines out of 14 caught (the first run left the lightlike tolerance unchecked: an
  exact x = c t gives s2 = 0 for any tolerance; the test now classifies the rounded event of the moving frame).
- Gravitomagnetism (D109, spec 4.25.0): the 5 missing formulas of the gravitation page (sections
  "Gravitoelectromagnetism" and "Weak-field relativistic equations"). New mode `gravitomagnetism` of
  `eng_calc.gravitation`: field xi of a rotating body, potential h (xi = curl h), torsion field Omega = 2 xi,
  gyroscope precession -2 xi, acceleration and force on a moving test mass, flux through a flat surface.
  Two errors of the list page, checked against the article "Gravitoelectromagnetism": the field loses the
  minus sign of L - 3 (L . r^) r^, and the force m (v x 2 xi) is half of the article's m (v x 4 xi); only the
  factor 4 gives the Lense-Thirring precession of an orbital node 2 G J / (c^2 a^3), and the tool uses it.
  9 tests in `tests/test_gravitomagnetism_d109.py` against the field by components, xi = curl h by central
  differences, the article's equator and Earth formulas, the node precession of LAGEOS (30.66 mas per year)
  from the tool's acceleration on 64 points of the orbit and the gyroscope precession averaged on the polar
  orbit of Gravity Probe B. Contract unchanged (206 operations). Mutation check: 25 changed lines out of 25
  caught.
- Electronegativity (D110, spec 4.26.0, `eng_qchem.py`): the 2 missing formulas of the physical chemistry
  page (section "Quantum chemistry"). New `eng_calc.electronegativity` with 3 modes: `pauling` (difference
  from the bond dissociation energies, arithmetic mean as on the page or the article's geometric-mean fit,
  chi_A from chi_B), `bond_energy` (the inverse) and `mulliken` (absolute electronegativity, chemical
  potential, Pauling-scale fit 10^-3 [187 (E_I + E_EA) + 170]). Energies in J, eV or per mole (kJ/mol,
  kcal/mol); a plain number is in joules and a value far from chemical energies is flagged. `eng_calc` 89
  operations, contract 207. 8 tests in `tests/test_electronegativity_d110.py` against the article's H-Br
  example (0.73), Allred's bromine (2.96), the round trips of both means and the per-mole inputs. Mutation
  check: 29 changed lines out of 29 caught.
- Function plots (D111, spec 4.27.0, `plot.py`): new `math_numeric.plot` draws up to 5 functions of one
  variable as an SVG written by the server (no plotting library) and returns a table of points and the
  breaks found: jumps with their one-sided limits, asymptotes, holes, domain edges and oscillation.
  Adaptive sampling (513-point grid, halving to 0.4 px), break searches by bisection and golden
  section, clipping to the window and simplification; the window is cut around poles only when an
  asymptote is found; sampling stops at 2.5 s for slow functions. New field `y_bounds`; `math_numeric`
  11 operations, contract 208. 37 tests in `tests/test_plot_d111.py` read the SVG back and measure the
  distance of every drawn point (0.1 px) and every segment midpoint (0.5 px) from a dense polyline of the
  function, with sin(50x), sin(100x), tan, gamma, zeta, floor, sqrt, log, sin(x)/x, x/abs(x), sin(1/x)
  and a narrow peak. Mutation check: 62 changed lines out of 64 caught; the 2 left are near-equivalent: `TOL_PX` 0.4 to 4.0 (every tested
  midpoint stays as a point, and with about one grid point per pixel the distance stays 0.27-0.31 px) and
  a cut boundary `<` to `<=` (drops one point less than 0.001 px from a jump). Full suite
  1,448 passed in 213.33 s. The
  README counts of `math_solve` (34, now 39) and `eng_calc` (80, now 89) were stale and are corrected.
- Quantum statistics of a free gas (D112, spec 4.28.0): 3 of the 14 gaps of the measure of the 475
  formulas (Fermi-Dirac, Bose-Einstein and the density of states), that were computed only when the model
  wrote the formula in `math_eval`. New modes of `eng_calc.statistical_mechanics`: `density_of_states`
  (g(E) per volume and energy, states below E, Fermi wave number, energy and temperature from the number
  density, totals with V; warning above 1% of m c^2) and `occupation` (Fermi-Dirac, Bose-Einstein and
  Maxwell-Boltzmann mean occupation with ln n, without overflow or cancellation; Bose-Einstein with
  E <= mu is an error, Maxwell-Boltzmann warns when n > 0.1). Contract unchanged (208 operations).
  30 tests in `tests/test_quantum_statistics_d112.py` against the page formula, the mpmath integral of
  g(E) (the states below E_F hold exactly n), the page range of metal Fermi energies (2-10 eV; n =
  8.47e28 per m3 gives 7.03 eV) and mpmath occupation numbers at 60 digits from x = 1e-12 to 800.
  Mutation check: 32 changed lines out of 32 caught. Full suite 1,477 passed and 1 failed in 562.35 s (the real-REPL test of D103 got ok false from lean_check on a loaded machine; alone it passes in 98.07 s).
- Gravitational waves of a circular binary (D113, spec 4.29.0): 1 of the 14 gaps of the measure of the 475
  formulas, with 3 of the 16 formulas (radiated power, orbital decay and time to coalescence), that were computed only when the model
  wrote the formula in `math_eval`. New mode `gw_inspiral` of `eng_calc.gravitation`: from `m1`, `m2` and
  the separation `r`, the power, the angular momentum and period loss, dr/dt, the time to coalescence, the
  orbital and wave frequencies, the chirp mass with df/dt, the orbital energy and v/c (quadrupole formula of
  Peters; warnings above 1% for (v/c)^2 and inside 6 G M / c^2). Contract unchanged (208 operations).
  14 tests in `tests/test_gw_inspiral_d113.py` against the page formulas in mpmath, the integral of
  dr / |dr/dt|, the energy and angular momentum balance, the Kepler chain rule for df/dt and dP/dt, and the
  page values (two solar-mass neutron stars at 1.89e8 m: period 1,002 s and 1.291e13 s to merger, page
  1,000 s and 1.30e13 s; 917 orbits per second at 20 km, page 918; Earth-Sun 196 W, page 200 W).
  Mutation check: 37 changed lines out of 37 caught. Full suite 1,492 passed in 247.27 s.
- Larmor precession, electric dipole, inductors and conductances (D114, spec 4.30.0): 3 of the 14 gaps of
  the measure of the 475 formulas (Larmor precession, torque of an electric dipole, inductors in series)
  and the near case of conductances in series. New modes `magnetic_dipole.larmor` (omega = |gamma B| and f,
  with gamma given or from CODATA 2022 for the electron, proton, neutron, shielded proton and shielded
  helion), `electrostatics.dipole` (p = q d, torque p x E and energy -p . E in a uniform field, field and
  potential of the ideal dipole at a point, warning near two charges) and `circuit_ac_dc.inductors`
  (series, parallel, 2 coupled coils with a signed mutual inductance M); `circuit_ac_dc.resistors` takes
  `conductances` and gives `G_eq`. Contract unchanged (208 operations).
  23 tests in `tests/test_larmor_dipole_inductors_d114.py` against the CODATA values of gamma / (2 pi) in
  MHz/T, numpy cross and dot products, E = -grad V of the tool's own potential, the exact field of two
  charges from `point_charges` at 13,379 times their distance, and the 2 x 2 inductance matrix.
  Mutation check: 49 changed lines out of 49 caught. Full suite 1,515 passed in 246.61 s.
- Nuclear radius and semi-empirical mass formula (D115, spec 4.31.0): 2 of the 14 gaps of the measure of the
  475 formulas. `eng_calc.nuclide_data` gives r = r0 A^(1/3) (r0 = 1.2 fm, changeable) and the liquid-drop
  binding energy term by term (volume, surface, Coulomb, asymmetry, pairing) with its difference from
  AME2020, and takes `Z` with `N` for nuclei outside the table. Coefficients: the column "Least-squares fit
  (1)" of the page, the set of the list page, chosen by measure (3.855 MeV rms off AME2020 over the 2,455
  measured ground states with A >= 20, the other columns 7.2-8.6 MeV); `semf` takes any other set.
  Contract unchanged (208 operations). 14 tests in `tests/test_nuclear_radius_semf_d115.py`: the values of
  the measure for Fe-56 (4.591 fm, 490.608 MeV), the page formula term by term for 7 nuclides, the pairing
  signs, the rms over the whole table, Z = 120 with N = 184 outside the table.
  Mutation check: 31 changed lines out of 31 caught. Full suite 1,528 passed and 1 failed in 374.16 s (the D111 plot test passes alone 3 of 3).
- The plot tests of D111 no longer depend on the load of the machine. In the full suite of D115, with
  another program loading the machine, `math_numeric.plot` reached its 2.5 s time limit on zeta(x) and lost
  the pole at 1, with the warning "Sampling stopped at the time limit"; alone the test passes 3 times of 3,
  and with the limit set to 1.0 s or 0.25 s the pole is lost. The server is unchanged (the limit is the
  D111 choice and the warning says so). An autouse fixture of `tests/test_plot_d111.py` raises the limit
  to 600 s for the checks of the drawing and of the breaks; the time-limit tests give their own deadline to
  `plot.make`. Check: with a pytest plugin that makes `time.monotonic` run 50 times faster, the test fails
  without the fixture and the 37 tests pass with it.
- Joule-Thomson coefficient, Mach angle, Cherenkov radiation, Fick's first law and ionic strength (D116, spec
  4.32.0): 5 of the 14 gaps of the measure of the 475 formulas, the last decision of group A; with D112-D115
  all 14 gaps (16 formulas) have an operation. `math_solve.thermo_relations` gives `mu_JT` = (dT/dp)_H from
  A, G, U and H, with a relation computed by a second route; `eng_calc.compressible_flow` gives
  `mach_angle_deg` = asin(1/M) for M >= 1; `modern_physics` mode `cherenkov` (n with beta, v, kinetic energy
  or momentum): the angle, the threshold speed, gamma and kinetic energy, a warning below the threshold;
  `kinetic_theory` mode `diffusion`: J = -D dn/dx with D given or the kinetic D = (1/3) <v> l;
  `electrochemistry` mode `ionic_strength`: I = 1/2 sum c z^2 with a warning when the ions are not neutral.
  New unit kind `diffusivity` (`m2/s`, `cm2/s`, `mm2/s`). Contract unchanged (208 operations). 21 tests in
  `tests/test_jt_mach_cherenkov_fick_ionic_d116.py`: the 5 values of the measure, the van der Waals gas from
  A and from U against the page formula and its low-pressure limit, the covolume gas from G and H, Cherenkov
  electrons in water (threshold about 0.26 MeV), the kinetic D against the mean free path, the ionic
  strength example of the page (0.17 M). The D113 entry above said "3 of the 14 gaps": it is 1 gap with 3
  formulas, corrected.
  Mutation check: 50 changed lines out of 50 caught. Full suite 1,550 passed in 287.79 s.
- `thermo_relations` with N (D117, spec 4.33.0), the first extension of group B. With N in U, H, A or G the
  relations now include the two Maxwell relations with N of each potential (page "Maxwell relations"),
  e.g. (dV/dN)_S,p = (dmu/dp)_S,N for H, instead of "mu = (dX/dN)", which compared a derivative with
  itself; `N` is listed in `variables`. Fixed: an expression without heat capacity (the 3 expressions of
  the measure of the 475 formulas: C_p = 0, C_V = 0 or (dp/dV)_T = 0) gave `verified` false, or with
  A = -T V log N - N T stopped with KeyError zoo inside sympy.simplify; since D116 also U = S^2/V + N^2 S
  became false through the relation of mu_JT. Now a quantity with a division by zero is left out with a
  warning, a relation with a side that is not finite has `holds` null with a warning, and `verified` needs
  the checked relations only. The heat capacities, (dp/dV)_T, (dV/dp)_T and the Jacobians are simplified
  before they divide: with a C_p that is zero only after simplify, 0 / C_p was taken as 0 and mu_JT came out
  0 instead of undefined. An expression with oo, zoo or nan is refused: SymPy absorbed the finite terms
  (-N T log V + oo V gave p = 0). 19 tests in `tests/test_thermo_n_d117.py`: the 3 expressions of the
  measure, a hidden zero in each denominator of A, G, U, H, S and eos (10 cases with
  (x + 1)^3 - x^3 - 3 x^2 - 3 x = 1, one with atan(T) + atan(1/T)), H of an ideal gas with N (the relation
  of the page, mu = c T - T S / N), A of an ideal gas with N (Euler, G = N mu), U without N, N in the
  variables of U, H, A and G only, the infinite expression.
  Mutation check: 28 changed lines out of 33 caught at the first round; after 4 new tests and 1 equivalent rewrite removed, 7 out of 7. Full suite 1,569 passed in 237.60 s.
- `wavefunction` with one mass per space variable (D118, spec 4.34.0), point 2 of group B (8 formulas of the
  page "Schroedinger equation" in the measure of the 475 formulas). New optional argument `masses`, one
  expression of positive constants per space variable (e.g. ["m1", "m2"], or each mass 3 times for two
  particles in 3D): j_n = (hbar / m_n) Im(Psi* dPsi/dx_n), H Psi = -(hbar^2 / 2) sum_n (1 / m_n) d2Psi/dx_n^2
  + V Psi, and the check of j uses hbar / m_n. Without it every variable has the mass m, as before (5 calls
  compared). 16 tests in `tests/test_wavefunction_masses_d118.py`: the value of the measure (H Psi with
  m1 = 1, m2 = 2), two oscillators with different masses (ground state E = hbar w, time-dependent
  equation), the current with one mass per variable, two particles in 3D (E = 3 hbar w), a mass written as
  an expression, the same mass everywhere equal to the result without `masses`, errors.
  Mutation check: 13 changed lines out of 14 caught at the first round; after a stricter error test, 2 out of 2. Full suite 1,585 passed in 255.75 s.
- `special_relativity.doppler` at an angle (D119, spec 4.35.0), point 3 of group B (5 formulas of the
  measure of the 475 formulas). Optional `angle_deg` (0 to 180) with `angle_frame` = `receiver` or `source`:
  f_r = f_s / (gamma (1 + beta cos theta_r)) or f_r = gamma (1 - beta cos theta_s) f_s, the other angle from
  the relativistic aberration (page "Relativistic Doppler effect"); new outputs `gamma`,
  `angle_receiver_deg`, `angle_source_deg`. Angle 0 is the old case (beta > 0 moving away). 15 tests in
  `tests/test_doppler_angle_d119.py`: the values of the measure (nu' = gamma nu (1 - beta cos theta) at 1 rad,
  transverse gamma nu), the transverse redshift in the frame of the receiver, the two frames through the
  aberration, angles 0 and 180 against the results without angle, a wavelength with a negative beta, small
  beta without cancellation, units, errors.
  Mutation check: 22 changed lines out of 23 caught; the one not caught is the [-1, 1] limit before acos, not reached in 400,000 random cases and kept as a guard. Full suite 1,600 passed in 383.85 s.
- Linux tested on 3f6cc26 (Ubuntu 22.04.5 LTS, x86_64, Python 3.12.13, uv 0.11.20):
  `--self-check` ok in 6.23 s; suite 1,591 passed and 9 skipped
  in 107.44 s (Lean, `pyarrow` and the dataset mirror not installed); `RLIMIT_AS` of a worker
  1,073,741,824 bytes for memory_mb = 1024, a 12.8 GB array refused.
- Linux tested (Ubuntu 22.04, x86_64, Python 3.12.13, uv 0.11.20): `--self-check` ok in 8.65 s; suite
  1,026 passed and 7 skipped in 44.91 s. macOS is not tested.

## 0.3.0 - 2026-11-25

Basic sciences: constants, chemistry, nuclear and modern physics, missing mechanical topics.
The whole repository in English, ready for publication, with an installation that others can follow.

- Installation for others (D85): `oce-math-mcp --self-check` starts the server over stdio as an MCP
  client does and runs initialize, tools/list, `math_eval` (2**100 + 1/3, exact) and `eng_calc` (mirror
  f = 0.1 m, d_o = 0.3 m: d_i = 0.15 m); JSON report, exit code 0 only if all 4 pass; Lean reported
  as information only. README Installation rewritten in 5 steps (uv, clone, sync, self-check, client
  registration for Claude Code, Claude Desktop and `mcpServers` JSON files, common problems); new
  `llms-install.md` for AI agents; `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1 by
  reference), `SECURITY.md` (private reporting, protections, scope), GitHub issue forms (bug or wrong
  result, new formula or operation) and pull request template, `CITATION.cff`, project URLs, keywords
  and classifiers in `pyproject.toml`. `tests/test_install_docs.py`: the documents quote only options
  that `--help` lists, the README options table lists all of them, the issue form lists the 10 real
  tools, `CITATION.cff` follows `VERSION`. The stdio test passes `errlog` explicitly:
  `stdio_client` binds `sys.stderr` when `mcp.client.stdio` is imported, and under pytest that stream
  has no file descriptor.
- Lean after a restart (D86): the `TIMEOUT` answer of `lean_check` says that the first check after a
  restart loads Mathlib from disk and to run it again; README note with the measured times.
- Python 3.12 tested (3.12.13 on Windows): 1,019 tests passed, 2 skipped for `pyarrow`, 3 Lean tests
  over the 60 s limit on a cold start and passed when run again (9 of 9).

- Everything in English (D61, spec 4.0.0, breaking): code names, comments, docstrings, tests,
  documents, file names and all server texts (errors, warnings, steps, `formula`, `formatted`).
  Response field `formatted_it` -> `formatted`, step field `text_it` -> `text`; numbers in texts
  as 1,234.56 and dates as ISO. `math_eval`: `vat`, `vat_add`, `vat_remove`, `withholding`
  (arguments net, gross, rate). `date_calc`: key `weekday_it` removed, English holiday names.
  `eng_calc`: English text values (regimes, damping, steam phases, exothermic/endothermic),
  Italian particle aliases removed. Renamed: `misure.py` -> `benchmark.py` (`--benchmark`,
  `--benchmark-md`, `docs/BENCHMARK.md`), `prova_tir.py` -> `tir_replay.py` (`--tir-replay`,
  `--sample`, `--seed`, `--examples`, English report keys), `docs/DECISIONI.md` ->
  `docs/DECISIONS.md`. A structural comparison of every Python file before and after (AST with
  string texts blanked) shows only text, name and separator changes.
- Publication (D61, D63): README with the support buttons and true badges only; tests
  `test_readme_badge.py` (version badge = `VERSION`, no CI badge) and `test_publishable.py`
  (no private addresses, e-mails, tokens, keys, local paths or personal names in the files git
  would publish). Internal notes moved to the project knowledge base; `CLAUDE.md` generic, private
  pointers in the git-ignored `CLAUDE.local.md`. `--sync-spec` mirrors only from
  `OCE_MATH_DATASET_DIR` and `OCE_MATH_RAG_DOC`, no built-in private paths (`test_sync_spec.py`).

- CODATA 2022 physical constants (D47, spec 3.15.0, `constants.py`, `eng_sci.py`): `const("h")` in
  `math_eval` returns the constant as an exact number; `eng_calc.physical_constant` gives value,
  unit, uncertainty, edition and source, or searches the 445 names. 42 short symbols. 14 tests in
  `tests/test_constants_d47.py`: exact SI 2019 constants, exact relations (R = N_A k), Stefan-
  Boltzmann from the base constants, Rydberg within the propagated uncertainty.
- Chemistry (D48, spec 3.16.0, `eng_chem.py`, `data/atomic_weights.json`): 6 `eng_calc`
  operations. `molar_mass` (formula with brackets, complexes and hydrates; IUPAC abridged weights
  with uncertainty), `reaction_stoich` (exact balancing, limiting reagent, amounts), `acid_base`
  (strong and weak acids and bases, buffers; exact charge balance), `solution_prep`
  (dilution, molarity), `reaction_kinetics` (Arrhenius, integrated laws of order 0, 1, 2),
  `electrochemistry` (Nernst, Faraday, Gibbs energy and K). New units: concentration
  (mol/L), molar energy, charge (C, Ah, mAh), mmol. 46 tests in `tests/test_chem_d48.py`,
  with the numerical examples from PubChem, OpenStax, LibreTexts and Chem1.
- Nuclear and modern physics (D49, spec 3.17.0, `eng_nuc.py`, `eng_modern.py`,
  `data/nuclides.json.gz`): 5 `eng_calc` operations. `nuclide_data` (AME2020 and NUBASE2020:
  masses, binding energy, half-life, decays, abundances of 5,383 nuclides),
  `radioactive_decay` (law, activity, parent-daughter chains with Bateman), `nuclear_reaction`
  (Q with nucleon, charge and lepton number checks, threshold, product energies),
  `modern_physics` (photon, photoelectric effect, Compton, relativistic de Broglie, hydrogen-like
  atoms, black body, uncertainty), `special_relativity` (kinematics, energy and momentum,
  time dilation, length contraction, velocity addition, Doppler, Lorentz, mass-energy).
  New units: keV, MeV, GeV, pm, fm, angstrom, u, Da, MeV/c2, Bq and Ci, years, MeV/c, MHz-PHz,
  km/s, MV, decay constant. 36 tests in `tests/test_nuclear_d49.py`. Data attribution
  in `NOTICE`.
- Water and steam (D50, spec 3.18.0, `eng_steam.py`, `if97_data.py`): operation
  `eng_calc.water_steam` with IAPWS-IF97 (IAPWS R7-97(2012)). `state` from (p, T), (p, x), (T, x),
  (p, h), (p, s), (p, v), (T, v): region, phase, v, rho, h, u, s, cp, cv, speed of sound,
  quality; `saturation` from p or T (saturated steam table); `rankine` with pump and turbine
  efficiencies, reheat, power or flow rate. Coefficients generated from the official PDF.
  New units: specific volume (m3/kg, L/kg, dm3/kg, cm3/g), mass flow rate (kg/s, kg/h,
  t/h, kg/min). 31 tests in `tests/test_steam_d50.py`: verification tables of the document to 9
  digits, inconsistencies at the boundaries (tables 43 and 44), thermodynamic identities with finite
  differences, inversions, cycle balance.
- Date of D49 corrected: 2026-11-24, not 2026-11-25 (DECISIONS and spec).
- Psychrometrics (D51, spec 3.19.0, `eng_psychro.py`): operation `eng_calc.psychrometrics` with the
  ASHRAE 2017 ch. 1 ideal-gas model and p_ws from IAPWS-IF97. `state` from dry bulb and one
  of relative humidity, W, wet bulb, dew point, enthalpy; `mixing` of two streams; `heating_cooling`
  (heating or cooling coil, with condensation); `evaporative_cooling`. Pressure or altitude (ISO 2533).
  14 tests in `tests/test_psychro_d51.py`, with the comparison against PsychroLib 2.5.0 in 6 states.
- Convection (D52, spec 3.20.0, `eng_conv.py`): operation `eng_calc.convection_correlation`, 9
  geometries with the Nusselt correlations (laminar plate, Churchill-Bernstein, Faeth, laminar
  tube, Gnielinski, Dittus-Boelter, Sieder-Tate, Churchill-Chu, Incropera, Yuge,
  Globe-Dropkin); warnings outside the validity range; Q with area and temperature difference.
  10 tests in `tests/test_convection_d52.py`.
- Heat exchangers, fins and transients (D53, spec 3.21.0, `eng_hx.py`): operations
  `eng_calc.heat_exchanger_ntu` (e-NTU method: effectiveness, inverse NTU, `rating`, `sizing`;
  parallel flow, counterflow, cross flow with and without mixing, phase change),
  `eng_calc.fin_heat_transfer` (constant cross-section fins, 4 tip conditions, efficiency,
  arrays) and `eng_calc.lumped_transient` (lumped parameters with the Biot number). New quantity
  type `thermal_conductance` (W/K, kW/K). 16 tests in `tests/test_heat_exchanger_d53.py`.
- Radiation between surfaces (D54, spec 3.22.0, `eng_rad.py`): operation
  `eng_calc.radiation_exchange` with the modes `view_factor_2d` (4 2D geometries), `two_surface` (cavity
  of two grey surfaces, enclosed surface, parallel plates with shields) and `enclosure` (N surfaces,
  radiosity method, with sum and reciprocity checks). 8 tests in `tests/test_radiation_d54.py`.
- Electrostatics (D55, spec 3.23.0, `eng_em.py`): operation `eng_calc.electrostatics` with the modes
  `coulomb`, `point_charges`, `capacitor` (8 geometries) and `combination`; charges also in mC, uC, nC, pC.
  6 tests in `tests/test_electrostatics_d55.py`.
- Magnetism, inductance and induction (D56, spec 3.24.0, `eng_mag.py`): operations `eng_calc.magnetism`
  (7 modes), `eng_calc.inductance` (8 geometries) and `eng_calc.electromagnetic_induction` (3 modes); new
  quantity types `magnetic_flux_density` (T, mT, uT, nT, G) and `magnetic_flux` (Wb, mWb, uWb).
  8 tests in `tests/test_magnetism_d56.py`.
- Mechanisms and gear trains (D57, spec 3.25.0, `eng_linkage.py`): operations `eng_calc.linkage` (Grashof,
  four-bar linkage, slider-crank, time ratio) and `eng_calc.planetary_gear` (epicyclic gear train
  with the planet gear, differential). 7 tests in `tests/test_mechanisms_d57.py`.
- Catenary and bearings (D58, spec 3.26.0, `eng_cable.py`): operations `eng_calc.cable_catenary`
  (3 modes, supports also at different heights) and `eng_calc.journal_bearing` (Sommerfeld, Petroff). 4 tests in
  `tests/test_catenary_bearing_d58.py`.
- Trusses (D59, spec 3.27.0, `eng_truss.py`): operation `eng_calc.truss` (stiffness method
  in 2D and 3D, reactions, displacements, energy, degree of static indeterminacy). 6 tests in
  `tests/test_truss_d59.py`.
- Torsion of non-circular sections (D60, spec 3.28.0, `eng_torsion.py`): operation
  `eng_calc.torsion_section` (7 shapes, torsion constant, maximum shear stress, twist). 7 tests in
  `tests/test_torsion_d60.py`.
- Geometric and wave optics (D64, spec 4.1.0, `eng_optics.py`): operations `eng_calc.geometric_optics`
  (thick lens with principal planes, also in a medium; mirror; refracting surface; two lenses with the
  afocal case) and `eng_calc.wave_optics` (Malus, Brewster, Fresnel, double and single slit, grating with
  resolving power, thin film, Rayleigh). `eng_calc` 69 operations, contract 182. 17 tests in
  `tests/test_optics_d64.py` against exact ray tracing, ABCD matrices, boundary conditions, phasor sums
  and the characteristic matrix of a film.
- Practical electronics (D65, spec 4.2.0, `eng_electronics.py`): operation `eng_calc.electronics` (LED series
  resistor with a switch drop, op amps: inverting, non-inverting with finite open-loop gain and bandwidth,
  summing, difference, integrator, differentiator; Wheatstone bridge balance, output and galvanometer current;
  555 astable and monostable; thermistor B and Steinhart-Hart models both ways and fits from 2 or 3 points).
  `eng_calc` 70 operations, contract 183. 11 tests in `tests/test_electronics_d65.py` against Kirchhoff laws with
  a finite-gain op amp, a single-pole model, nodal analysis of the bridge, the capacitor ODE of the 555 and the
  examples of the source pages; 5 mutations of the formulas out of 5 caught.
- Friction in simple machines (D66, spec 4.3.0, `eng_friction.py`): operation `eng_calc.friction` (inclined plane
  with a parallel or horizontal push, leadscrew with square or trapezoidal thread and collar, rolling resistance).
  4 tests in `tests/test_friction_d66.py` against the equilibrium of the block, the 3D force balance on the thread
  flank (gap of the page formula up to 2.5e-4) and the moment balance of the wheel.
- Electric machines (D67, spec 4.4.0, `eng_machines.py`): operation `eng_calc.electric_machine` (ideal transformer
  and EMF equation, DC motor, induction motor with the per-phase circuit and breakdown torque, synchronous machine).
  `eng_calc` 72 operations, contract 185. 5 tests in `tests/test_machines_d67.py` against the motor ODEs, coupled
  coils, the flux derivative and phasor circuits. Mutation check: 11 changed formulas out of 11 caught (D66 and D67).
- Thin plates (D68, spec 4.5.0, `eng_plates.py`): operation `eng_calc.plate_bending` (circular plate clamped or
  simply supported, rectangular simply supported plate with the Navier series; deflection, moments, stresses).
  2 tests in `tests/test_plates_d68.py` against finite differences of the biharmonic equation with Richardson
  extrapolation and the general axisymmetric solution.
- Continuous beams (D69, spec 4.6.0, `eng_beams.py`): operation `eng_calc.continuous_beam` (theorem of three
  moments with uniform and point loads, different EI, settlements, fixed ends; reactions and span moments).
  `eng_calc` 74 operations, contract 187. 2 tests in `tests/test_continuous_beam_d69.py` against the stiffness
  method in 6 cases. The settlement sign printed on the source page is wrong for its own conventions (D69).
  Mutation check: 10 changed formulas out of 10 caught (D68 and D69).
- Local losses (D70, spec 4.7.0, `eng_losses.py`): operation `eng_calc.local_loss` (Borda-Carnot equation;
  sudden expansion with loss coefficient, sudden contraction with the Weisbach contraction coefficient or a given
  one; head loss, pressure change, loss coefficients referred to both velocities). `eng_calc` 75 operations,
  contract 188. 3 tests in `tests/test_local_loss_d70.py` against the momentum balance of the control volume.
  Mutation check: 8 changed formulas out of 8 caught.
- Stress concentration (D71, spec 4.8.0, `eng_holes.py`): operation `eng_calc.stress_concentration` (Kirsch
  stress field around a circular hole with uniaxial or biaxial far field, edge extremes and K_t; Inglis
  elliptical hole). `eng_calc` 76 operations, contract 189. 3 tests in `tests/test_stress_concentration_d71.py`:
  equilibrium and compatibility by finite differences, traction-free edge, far field, scan of the edge.
  Mutation check: 10 changed formulas out of 10 caught.
- Rotor balancing (D72, spec 4.9.0, `eng_balance.py`): operation `eng_calc.rotor_balance` (static and couple
  unbalance of point masses, centrifugal force and couple, one-plane and two-plane correction, ISO balance
  grade). `eng_calc` 77 operations, contract 190. 3 tests in `tests/test_rotor_balance_d72.py` against the 3D
  vector sum of the centrifugal forces and moments. Mutation check: 12 changed formulas out of 12 caught.
- Rolling without slipping (D73, spec 4.10.0, `eng_rolling.py`): operation `eng_calc.rolling` (incline or force
  through the centre; acceleration, friction needed, minimum static friction, kinetic energy). `eng_calc` 78
  operations, contract 191. 2 tests in `tests/test_rolling_d73.py` against Newton's equations solved as a
  linear system and the energy route. Mutation check: 11 changed formulas out of 11 caught.
- Finite results (D74, spec 4.10.1): a random exploration of the `eng_calc` operations with extreme inputs
  (1e300, 1e-300) found ok answers with "oo" or "nan" (16 cases in D64-D73, 3 in older operations).
  `eng_calc` now turns a non-finite result into `MATH_ERROR`. 20 tests in `tests/test_finite_results.py`;
  mutation check of the guard 4 out of 4 caught.
- Numeric edge cases (D75), found by the random exploration with seeds taken from the test suite: `torsion_section`
  with a zero torque failed with 0/0 (the section modulus does not depend on the torque); `modern_physics`
  blackbody far in the Wien tail overflowed (now e^-x through the logarithm, exact to 1e-12 against mpmath);
  `control_system` second_order heavily overdamped lost digits by cancellation in the slow pole (zeta = 1e4: settling
  time wrong from the 9th digit; zeta = 1e9: division by zero), now the stable form wn / (zeta + sqrt(zeta^2 - 1)).
  3 tests in `tests/test_numeric_edges_d75.py` (references with mpmath at 50 digits); mutation check 10 out of 10.
- Cancellation (D76): four formulas lost digits by subtracting close numbers. Measured against mpmath: Compton
  shift at 0.01 degrees 3.5e-9, view factor of parallel strips with w / L = 1e-6 8.9e-5, perpendicular strips with
  w_j / w_i = 1e-6 1.3e-10, inclined strips at 179.999 degrees 8.0e-7. Now 2 sin^2(theta / 2), rationalised
  differences of roots with `math.hypot` (no overflow: a huge perpendicular strip gives the limit 1/2, before 0 or
  nan) and 180 - alpha computed in degrees: all within 1.5e-15. 2 tests in `tests/test_cancellation_d76.py`;
  mutation check 7 out of 7.
- Cancellation, second group (D77): a search for an exponential or a logarithm followed by a subtraction found
  seven more places. Measured against mpmath: RC and RL charge at t / tau = 1e-8 1.0e-8; RLC step response at
  small times up to 2.2e-8, heavily overdamped circuit 8.6e-9 (root s1 = -alpha + sqrt(alpha^2 - omega0^2)); lumped
  heat Q at small t 1.1e-6, time from a temperature close to T_0 3.6e-8; decayed fraction at small lambda t
  3.8e-8; Bateman chain with half-lives equal within 1e-11 1.6e-5 (t_max 2.5e-6); integrated kinetics of order 1
  and 2 with c = c0 (1 - 1e-12) 1.1e-4; fin temperature ratio 1.6e-11. Now expm1 and log1p, s1 = omega0^2 / s2,
  the Taylor series of the RLC response for (alpha + omega0) t <= 0.5, 2 e^(-alpha t) sinh(s t) near critical
  damping and an exact `d == 0` test for equal half-lives: all within 2.3e-15. 7 tests in
  `tests/test_cancellation_d77.py`; mutation check 18 out of 18.
- Cancellation, third group (D78): kinetic energies and small relative changes. Measured against mpmath:
  relativistic kinetic energy (gamma - 1) m c^2 at beta = 1e-6 8.9e-5, from a small momentum 9.5e-6, de Broglie
  kinetic energy of an electron at 1000 m/s 1.4e-5, a kinetic energy of 1e-19 J through gamma and back 7.4e-11;
  Compton electron energy E - E' at 0.1 degrees 3.3e-9; Doppler z = r - 1 at beta = 1e-9 8.2e-8 and beta from
  f / f_observed = 1 + 1e-9 8.1e-8; damped frequency sqrt(1 - zeta^2) at zeta = 1 - 1e-8 2.8e-10. Now gamma - 1 is
  kept apart ((gamma beta)^2 / (gamma + 1), K / (m c^2), q^2 / (sqrt(1 + q^2) + 1)), E - E' = E shift / (lambda +
  shift), z from a difference of the given values, z = 2 beta / ((1 - beta)(r + 1)) and sqrt((1 - zeta)(1 + zeta)):
  all within 3.6e-15 (Mp within 1.6e-14, where its exponent of about 222 multiplies the rounding). 5 tests in
  `tests/test_cancellation_d78.py`; mutation check 18 out of 18.
- Logarithm of a ratio close to 1 (D79): `log_ratio(a, b)` in `eng_base` gives ln(a / b) as log1p((a - b) / b) when
  b / 2 <= a <= 2 b, where a - b is exact; ln(a / b) loses the digits of the rounding of a / b. Measured against
  mpmath: LMTD with d1 / d2 = 1 + 1e-11 1.1e-5 (a balanced counterflow exchanger), coaxial capacitor with a gap of
  1e-9 8.7e-8, Arrhenius Ea from temperatures 1e-9 apart 4.8e-8, cylindrical wall, toroid, coaxial inductance and
  isothermal work with a ratio 1 + 1e-6 2.8e-11. Also 1/T1 - 1/T2 = (T2 - T1) / (T1 T2) in the two-point fits
  (Arrhenius, thermistor B) and in the capacitance of concentric spheres; the LMTD branch for equal differences
  only for d1 == d2 (before: within 1e-12, an approximation). After: all within 5e-15. 5 tests in
  `tests/test_cancellation_d79.py`; mutation check 15 out of 15.
- Differences of powers and of reciprocals (D80): `sq_diff(a, b)` = (a - b)(a + b) and `pow4_diff(a, b)` =
  (a - b)(a + b)(a^2 + b^2) in `eng_base`. Measured against mpmath: radiation with T1 = T2 (1 + 1e-9) 1.0e-8 (also
  between parallel plates), eccentric cylinders almost touching 1.5e-9 (acosh close to 1, now log1p of an exact
  difference), mirror with the object 1e-8 f beyond the focus 4.5e-9 (1/f - 1/d_o, now (d_o - f) / (f d_o)), thick
  cylinder with t = 1e-6 r_i 4.4e-11, hollow shaft and annulus with d_i = d (1 - 1e-6) 2.1e-11; the interference fit
  uses the same differences. After: all within 4.1e-15. 5 tests in `tests/test_cancellation_d80.py`; mutation
  check 16 out of 16.
- Italian left in five error messages (D81): "Serve ..." and "Per 'multiply' serve matrix_b." in `date_calc`,
  `eng_solid`, `geom3d_calc` and `math_solve`, now in English. The vocabulary check of D61 could not see them,
  because "serve" and "per" are English words too; `tests/test_english_messages.py` reads every string literal
  of the package and fails on such Italian verbs and phrases.
- Lenses, refracting surface, close wires and taut cables (D82). Measured against mpmath, case 1e-8: thin lens
  near the focus and mirror or lens with d_i close to -d_o 4.5e-9 (now f d_o / (d_o - f) and d_o d_i / (d_o +
  d_i)); thin meniscus with R2 = R1 (1 + 1e-8) 4.5e-9 (now (R2 - R1) / (R1 R2)); refracting surface with the
  object near the focus 5.2e-9 (the numerator (n2 - n1) d_o - n1 R now in exact rationals); two wires, wire and
  wall, two-wire line almost touching 1.0e-9 (new `acosh1p(y)` = acosh(1 + y) in `eng_base`); catenary from the
  tension with a = 1e4 H 7.1e-8 in the sag (now 2 a sinh^2(x/(2a))), taut cable with L = H (1 + 1e-8) 4.8e-9 in
  a (the length equation now H (sinh(u)/u - 1) = sqrt(L^2 - v^2) - H, with a series for small u and L^2 - v^2 -
  H^2 in exact rationals), sag of 1e-6 m on a span of 100 m 9.6e-2 in a (acosh of 1 + h/a). After: all within
  4.1e-15. The thin lens now answers d_i = f and d_i = -d_o with a clear message instead of "ZeroDivisionError:
  float division by zero". 9 tests in `tests/test_cancellation_d82.py`; mutation check 20 out of 20.
- Hertz contact in a concave seat close to conforming (D83): 1/R = 1/R1 + 1/R2 lost digits with R2 = -R1 (1 +
  1e-8), 2.7e-9 in R (5.0e-5 with 1e-12); now R = R1 R2 / (R1 + R2), within 1e-13. A last sweep found nothing
  else: the exploration with two parameters tied (equal, opposite, double, half) over 211 modes gave only the
  absurd inputs already accepted in D74 and D75. 1 test in `tests/test_cancellation_d83.py`; mutation check 2
  out of 2.
- Extreme ranges after D79-D83 (D84), found by an independent review: products of two lengths (f d_o, R1 R2,
  n2 R d_o, L^2) overflowed or underflowed where the old reciprocals did not. A mirror with d_o = 1e308 (infinity
  written as a number) answered "at the focus", a thin lens with f = 1e-200 answered d_i = 0, a meniscus with
  radii of 1e160 was "afocal"; now a ratio first and one product, or an exact rational quotient. The thin lens
  refuses f = 0 and d_i = 0. Lame's sigma_r at the walls is now the pressure itself (it lost up to 3e-11 for a
  thin wall), and the thick sphere uses r_o^3 - r_i^3 = (r_o - r_i)(r_o^2 + r_o r_i + r_i^2) (8.6e-12 before).
  `fmt_float` raised decimal.InvalidOperation from 1e22 on (28 digits of the Decimal context), so ten operations
  answered "InvalidOperation" for large finite results (bearing life with P = 1e-9 N, for one); now scientific
  notation there, the same text below. 9 tests in `tests/test_extreme_ranges_d84.py`; mutation check 20 out of 20.

## 0.2.0 - 2026-11-24

`eng_calc` areas A, B, C and D (D39): the formula lives in the server. Spec 3.7.0, JSON schemas unchanged.

- 6 operations ready out of 25: `hooke_elastic`, `beam_calc` (simply supported, cantilever, fixed-fixed;
  point force or uniform load), `shaft_torsion_bending` (also from power and rpm, minimum diameter
  with Von Mises or Tresca), `stress_criterion` (principal stresses, Von Mises, Tresca),
  `euler_buckling` (4 constraints, slenderness, Johnson), `pressure_vessel` (thin wall and Lamé,
  cylinder and sphere).
- Area B, 6 operations: `kinematics_dynamics` (modes `projectile` without air, `uniform_acceleration`,
  `energy`, `rotation`, `steiner`, `circular`), `vibration_1dof` (free and forced), `bearing_life`
  (L10, hours, required C), `belt_drive` (exact length, Euler-Eytelwein, V-groove, centrifugal),
  `cnc_machining` (turning, milling, drilling), `gear_spur` (spur and helical teeth,
  forces, contact ratio, Lewis).
- Area C, 4 operations: `fluid_pipe` (Reynolds, Colebrook-White, Darcy-Weisbach, local
  losses, pump head and power, Bernoulli), `aero_hydro_force` (drag,
  lift, Mach, terminal velocity), `heat_transfer` (layered wall, cylinder, convection,
  radiation, LMTD), `heatsink_thermal` (thermal chain and required R_sa).
- Area D, 5 operations: `circuit_ac_dc` (Ohm, resistors, divider, single-phase and three-phase, voltage
  drop in cables with IEC 60028 copper), `rlc_filter` (RC, RL, RLC), `foc_clarke_park`
  (direct and inverse, amplitude or power scale), `control_system` (second order, gain and phase
  margins, Ziegler-Nichols), `optics_acoustics` (Snell, thin lens, decibel, sound
  pressure level, sum of levels, distance, wavelength).
- The other 4 (`fatigue_life`, `bolt_joint`, `weld_fillet`, `material_lookup`) need data tables
  with sources: they answer `NOT_IMPLEMENTED` with the list of ready ones.
- Code split by area: `eng_base.py` (reading values with units), `eng_struct.py` (area A),
  `eng_mech.py` (area B), `eng_thermo.py` (area C), `eng_elec.py` (area D); `eng_calc.py` loads them.
  New unit categories: density, viscosity, conductivity, heat transfer, thermal
  resistance, electrical quantities; temperatures in C, K and F.
- Values in `params` as an SI number or `[value, "unit"]`; a unit of the wrong type and an
  unexpected key give `INVALID_ARGUMENT` with the reason. Results in SI with `units`,
  formulas in `formula_used`, English text in MPa and mm.
- Every formula tested with an independent method (beams against SymPy `Beam` on 8 cases, Lamé
  with equilibrium, Von Mises from eigenvalues; area B against numerical integration of the motion and the
  geometric construction of belt and gears; area C against Hagen-Poiseuille, Haaland,
  Swamee-Jain and the integration of the exchanger; area D against complex impedances and
  `solve_ivp`): 35 tests in `tests/test_eng_calc.py`, 16 in `tests/test_eng_calc_b.py`, 15 in
  `tests/test_eng_calc_c.py`, 23 in `tests/test_eng_calc_d.py`.
- `math_eval.unit_factor`: SI factor of a `unit_convert` unit, used by `eng_calc`.
- `math_numeric.ode_ivp`: new field `events` (D41, spec 3.8.0): zeros of expressions in the
  variables, terminal or not, with direction; a zero exactly at t0 does not count (sign from the
  derivatives along the motion). Result with `t_end`, `t_events`, `y_events`, `stopped_by`. Without
  `events` nothing changes. 15 tests in `tests/test_ode_events.py` (closed form of the projectile,
  exact linear drag, zeros of the oscillator).
- `math_verify.check_units` (D42, spec 3.9.0) and field `units`: tells whether the dimensions of a
  formula are consistent (sums, functions, exponents, two sides), with the SI factor and a warning for
  units of the same dimension but different scale (km/h, degrees). Units from `sympy.physics.units`
  by name, SI prefixes and aliases; hand-written unit parser (`unitdim.py`). The unit table
  is built at start-up of the calculation process (1.46 s measured), not inside the
  timeout: first call 0.002 s. 43 tests in `tests/test_check_units.py`.
- `python_sandbox` (D40, approved by the maintainer, spec 3.10.0): `vars` as a variable name or argument
  (the builtin stays forbidden), modules `time` (clocks only, no `sleep`) and `datetime` with a
  closed list of attributes. Cases taken from the OpenMathReasoning measurement: 16 tests in
  `tests/test_sandbox_d40.py`.
- `eng_calc` areas E and F (D43, spec 3.11.0, extended contract): 8 new operations from the physics
  catalogue. Fluids (`eng_hydro.py`): `hydrostatics` (pressure, Archimedes, force on a
  flat wall), `pump_system` (power, affinity laws, NPSH, hydraulic cylinder), `open_channel`
  (Manning, normal and critical depth, partially full pipe), `flow_meter` (orifice, nozzle,
  Venturi, weirs), `compressible_flow` (isentropic, A/A*, normal shock, critical flow rate).
  Thermodynamics (`eng_gas.py`): `ideal_gas` (state and 5 processes with W, Q, dU, dH, dS),
  `thermo_cycle` (Carnot, Otto, Diesel, Brayton also with efficiencies), `calorimetry` (sensible,
  latent, mixture). New units: specific heat, energy per kg, molar mass, moles. 29 tests in
  `tests/test_eng_calc_ef.py`, each against an independent method (numerical integrals,
  conservation, balances, CODATA molar volume).
- `eng_calc` complete, 33 operations out of 33 (D44, spec 3.12.0, `eng_tables.py`): `fatigue_life`
  (Marin, Goodman, Gerber, Soderberg, Basquin, EN 1993-1-9 curves, Miner), `bolt_joint` (ISO 262,
  ISO 898-1, EN 1993-1-8 tables 3.1 and 3.4, torque K and VDI 2230, friction), `weld_fillet` (EN
  1993-1-8 4.5.3, simplified and directional method), `material_lookup` (13 materials, source for
  each property, `null` if not documented). Sources collected from the web and the offline library,
  conflicts resolved in D44. 17 tests in `tests/test_eng_calc_tab.py`, with the numerical examples
  of the sources. The contract test now requires that every enum entry has code.
- 10 new modes in existing operations (D45, spec 3.13.0, JSON schemas unchanged, `eng_dyn.py`):
  `kinematics_dynamics` with `collision`, `orbit` (Kepler, vis-viva, Hohmann), `gyroscope`,
  `flywheel`; `optics_acoustics` with `doppler`, `string`, `pipe`, `intensity`; `circuit_ac_dc`
  with `impedance` (R, L, C in series or in parallel) and `transient` (RC, RL, RLC step response).
  Units `ms` and `us`. 19 tests in `tests/test_eng_calc_d45.py` against independent methods
  (integrated two-body problem, wave fronts, string eigenvalues, integrated circuits).
- 5 new `eng_calc` operations, strength of materials without tables (D46, spec 3.14.0, `eng_solid.py`):
  `thermal_stress` (free expansion, constrained bar or with gap, biaxial plate),
  `contact_hertz` (spheres and cylinders, maximum pressure, maximum shear stress below the
  surface from the Johnson stresses), `spring_helical` (stiffness, Wahl and Bergsträsser,
  ends, solid length, natural frequency), `interference_fit` (Lamé, different materials,
  hollow shaft, torque and axial force, fitting temperature), `strain_analysis`
  (transformation, principal strains, rectangular, delta or arbitrary-angle rosettes,
  principal stresses). Thermal expansion units (`1/K`, `um/(m*K)`, `ppm/K`). 34 tests in
  `tests/test_eng_calc_d46.py` against independent methods (plane Hooke as a linear system,
  inverted force-approach with `brentq`, integral of the pressure, torsion energy of the
  wire, Lamé displacements at the contact, tensor eigenvalues, discrete chain for the natural frequency
  of the spring) and 9 with the numerical examples from the sources (Shigley, Univ. of Washington, ANSYS VM27,
  Roylance, TN-515). 20 sources verified in the project knowledge base.
- `--tir-replay`: recognises the truncation of OpenMathReasoning outputs (`<output cut>`, also in
  the middle of a line) and compares the beginning also without spaces (the notebook wraps lines inside long
  dictionaries and matrices).

## 0.1.2 - 2026-11-24

D13 measurement on public TIR datasets. Only the test program changes: tools and schemas unchanged.

- `--tir-replay` reads NuminaMath-TIR (python blocks followed by output) and OpenMathReasoning
  (`<tool_call>` followed by output), `.jsonl` and `.parquet` files (`pyarrow` optional).
- `--sample N` and `--seed S`: repeatable random sample, with a fingerprint of the indices.
- `--examples N`: examples saved for each error type, with the dataset line number.
- The test uses the server process pool: real 5 s timeout and a new process after every
  call (D29); `--no-pool` runs it in the same process.
- Comparison: previous blocks placed first when a block gives `NameError`; expected error outputs
  (traceback, `Timed out after`) counted separately; truncated outputs (`... (output truncated)`)
  compared by their beginning; environment differences (numpy 1 and 2, notebook `Fraction`, tuples over
  several lines, IPython warning) corrected and counted in `equal_after_normalisation`.
- Errors counted by type (`errors_by_kind`).
- Previous blocks run as in a notebook: each inside `try`, so a block that was already failing
  in the dataset does not stop the ones after it. Jupyter tracebacks and `Timed out` (without
  "after") recognised as expected error outputs.
- Sample read in streaming mode: of the `.parquet` files only the row groups that contain the chosen
  indices are read (OpenMathReasoning tir: 72 files, 1,718,466 rows).
- Number comparison: integers compared exactly (no `OverflowError` on huge integers);
  a comparison that fails counts as "different", it does not stop the measurement.
- D37 confirmed by the maintainer: Lean and Mathlib on a local disk.
- D39 (maintainer's choices on physics): all 25 `eng_calc` operations, check of the essential
  formula, FEM on standby. Catalogue of the gaps in the project knowledge base.

## 0.1.1 - 2026-11-24

Sandbox ready for the dataset TIR programs (D13, D38). Spec 3.4.0, JSON schemas unchanged.

- `--tir-replay FILE...`: runs in `python_sandbox` the calculation calls of the TIR JSONL files and
  compares the result with the recorded answer. On the 2 Italian files of the dataset: 120 out of 120
  equal, 0 errors.
- `--benchmark-md FILE`: writes the table of measurements in Markdown (`docs/BENCHMARK.md`).
- D38: `python_sandbox` accepts `from ... import *` (only names that pass the checks), `global`
  inside a function, `sympy.S` with constants and numbers, `nsimplify` of numbers. `class` stays
  forbidden. Probe of 30 TIR constructs: 29 pass (`tests/test_tir_constructs.py`, outputs equal to
  real Python).
- Fixed: comparisons in the sandbox always returned true/false, so `x**2 > 4` did not
  reach `solveset` as a SymPy relation.
- The `sympify` protection reads the numeric forms of `mpmath.identify` with the AST parser
  (`"(sqrt(2)/2)"`), never with `eval`.
- Test D31 extended to the sandbox (star import and `nsimplify`): `eval` and `exec` are used only by SymPy and
  by `namedtuple`/`dataclasses` of the standard library when loading modules, never on the model
  text.
- The real stdio test (`tests/test_lean_server.py`) also runs a TIR program with star import,
  `S.Reals`, comparison and `nsimplify`. HTTP test on port 8012: 10 tools, same result.
- `docs/BENCHMARK.md` regenerated on 0.1.1 with real Lean.
- `.gitignore` excludes `.hypothesis/`: the Hypothesis cache writes full local paths.

## 0.1.0 - 2026-11-24

First working version: 9 tools out of 10 (112 operations out of 137; `eng_calc` in phase 2).

- Code of the tools `math_eval`, `math_solve`, `number_theory`, `math_numeric`, `math_verify`,
  `python_sandbox`, `lean_check`, `date_calc`, `geom3d_calc`; MCP server over stdio and HTTP.
- D27: the `sympify` protection accepts the fraction of two integers (SymPy uses it internally).
- D28, D29: tighter sandbox; calculation process replaced after every `python_sandbox`.
- D30: holidays from 2001 with a warning for earlier years; Easter from 1583.
- D31: test that intercepts `eval` and `exec` during calculations (only SymPy uses them, never on the text
  of the model).
- D32: calculation processes as subprocesses with dedicated pipes. First call over stdio from
  132.15 s to 10.80 s.
- D33: `ruff check`, `ruff format`, `basedpyright` green; lines up to 130 characters; helper
  `rel_parts` for the types of SymPy relations.
- D34: venv from the CPython managed by uv; bytecode compiled at install time (start of a
  calculation process from 4.997 s to 2.853 s, same Python).
- D35: `--install-lean` installs the toolchain before `lake update` and retries the rename that
  fails on the network drive; warning if elan or the Lean project sit on a network drive.
- D36 (security): `lean_check` rejects with `FORBIDDEN` code that runs programs or adds
  axioms, checks the axioms used (new field `axioms`) and at timeout kills the whole process
  tree. Lean is "available" only if Mathlib is compiled. Spec 3.3.0 synchronised to the dataset folder
  and to the project knowledge base.
- D37 (proposal to be confirmed): Lean and Mathlib on a local disk when the repo is on a network drive.
  `lean/lake-manifest.json` in the repo pins the 9 dependencies of Mathlib.
- LF line endings in all text files, as `.gitattributes` requires; `line-ending = "lf"` in ruff.
- Fixes found by the tests: limit with floating-point test point (the exact calculation
  hung), decimals with huge exponent rejected, `brentq` with valid tolerance, non-deprecated
  SymPy functions, `differential_evolution` with `rng` instead of `seed`.
- Command `--benchmark` (start-up, latency, timeout and restart of the calculation processes) and
  `docs/BENCHMARK.md` with the results.
- README rewritten for the working version.

## 0.0.4 - 2026-11-24

Spec 3.2.0 and test suite (TDD: tests before code).

- D24: `date_calc` with `recurring`, `convert_tz`, age in months and weeks, real hours between two instants.
- D25: `mcp` 2.3.0, server on `MCPServer` (formerly FastMCP).
- D26: Python environment on the local drive. `uv sync` measurement: `.venv` on the network drive 210.5 s the first time and 352.3 s with
  a ready cache; venv on the local drive 19.9 s with a ready cache.
- `pyproject.toml` (uv, hatchling, version read from `VERSION`), `.gitignore` for Lean.
- Tests in `tests/`: contract, security and fuzz, sandbox, calculation processes, all tools, real
  stdio and HTTP tests.
- Command `oce-math-mcp --sync-spec`: copies the spec to the dataset folder and rebuilds the spec document in the project knowledge base.

## 0.0.3 - 2026-11-23

Spec 3.1.0. No code.

- D22: 11 operations for 3D drawing in `geom3d_calc` (24 operations in total).
- D23: field `show_steps` in `math_eval`, `math_solve`, `number_theory`, `geom3d_calc`.
- Copies resynchronised to the dataset folder and to the project knowledge base.

## 0.0.2 - 2026-11-23

Final tool catalogue. No code.

- Decisions D13-D21 in `docs/DECISIONS.md`: 10 tools, `python_sandbox` as an AST interpreter,
  `lean_check` with 60 s timeout and Lean inside the repo, `eng_calc` in phase 2, holidays with
  4 October from 2026, people born on 29 February.
- New spec `docs/spec/SPEC_OCE_MATH_MCP_V3.md` and machine contract
  `docs/spec/oce_math_mcp_tools.json` (10 schemas, 127 operations counted from the file).
- Spec V2 marked as superseded; copies synchronised to the dataset folder and to the project knowledge base.

## 0.0.1 - 2026-11-23

Project start. No code.

- Created the repo `oce-math-mcp`, branch `main`.
- Copied the V2 spec into `docs/spec/` (identical to the file in the dataset folder,
  SHA-256 starting with `bc38931bec10d5d5ab4e`).
- Wrote the start-up discussion, the decision log, a new-session prompt, `README.md`, `CLAUDE.md`.
  (In 0.3.0 the V2 spec, the discussion and the prompt moved to the project knowledge base, D63.)
- Apache 2.0 licence like the other public repos of `oce-projects`.
- Repo published on GitHub as `oce-projects/oce-math-mcp` and cloned into the projects folder of
  DevAgentAi on the server.
