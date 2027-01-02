# Plan: every topic of the mechanical handbooks

Goal of this server: every topic of three classic handbooks of mechanics, as a calculation or a table with its source.
This page is the full list, with what is done and what is to do. It is written by `tools/docs/handbook_page.py` from
`docs/handbook_topics.json`; a test checks that it is up to date and that the named operations exist.
The chapters are those of the handbooks, the division in topics is ours. Nothing is copied from a handbook:
formulas are written anew, tables come from public sources named in the data files. Shared topics are in both.

- **covered** `[x]`: the usual question has an answer
- **partial** `[-]`: some of it; the column *To do* says what is lacking
- **missing** `[ ]`: to write

| Handbook | Topics | Covered | Partial | Missing | Other tool |
| --- | --- | --- | --- | --- | --- |
| Handbook of tables for designers | 222 | 135 | 62 | 24 | 1 |
| Draughtsman's handbook | 14 | 11 | 3 | 0 | 0 |
| Mechanical engineer's handbook | 112 | 100 | 12 | 0 | 0 |
| **All** | **348** | **246** | **77** | **24** | **1** |

## Steps

Each step is one or more versions. A topic becomes *covered* only with its tests and, for a table, with its source.

| Step | Content | To complete | To write |
| --- | --- | --- | --- |
| 2 | Materials and physical tables: steels, irons, light alloys, copper, plastics, rubbers, resistance, elements, choice | 17 | 4 |
| 3 | Tolerances and technical drawing: general, geometric, castings, rubber, threads; lines, symbols, views, developments | 9 | 1 |
| 4 | Standard parts and semi-finished products: stainless fasteners, rivets, splines, undercuts, tapers, tubes, sheets, bars | 10 | 5 |
| 5 | Bearings and industrial products: sizes of every kind, clearance, grease, couplings, locking hubs, actuators, flexures | 17 | 8 |
| 6 | What is left of mathematics, gears, belts, chains and strength: units, face and hypoid gears, ribbed belts, hooks | 15 | 6 |
| 7 | Machines, energy, heat, transport, safety: conveyors, lifts, furnaces, steam, turbines, fire fighting, welds | 9 | 0 |

## Handbook of tables for designers

### Technical drawing

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Computer aided drawing |  | a drawing program; this server gives the numbers |  |
| [x] | Sheet sizes, scales, title block | `drawing_sheet` |  |  |
| [x] | Types and widths of lines | `drawing_symbols`, `drawing_sheet` |  |  |
| [x] | Projections: orthographic, axonometric, perspective | `camera_project`, `projection_views` |  |  |
| [x] | Rules of dimensioning | `design_rules`, `drawing_symbols` |  |  |
| [x] | Tolerances written on drawings | `iso_fit`, `tolerance_stack`, `drawing_symbols`, `design_rules` |  |  |
| [x] | Symbols of welds | `drawing_symbols` |  |  |
| [x] | Conventional drawing of threads, gears, bearings, seals, hatching | `drawing_symbols` |  |  |
| [x] | Lettering | `drawing_sheet` |  |  |
| [-] | Numerical control, manual programming | `gcode_arc`, `five_axis` | cycles and codes as a table | 3 |
| [-] | Numerical control, automatic programming | `toolpath_offset`, `machining_time` | a CAM program is another tool | 3 |
| [x] | Method of mechanical design | `project_guide`, `design_rules`, `design_name` |  |  |
| [-] | Worked designs: harmonic motion, encoder, accelerometer | `cam_profile`, `strain_wave_gear` | encoder and accelerometer | 3 |
| [x] | Design with stainless steel | `design_rules`, `material_data` |  |  |
| [x] | Drawing of structural steelwork | `design_rules`, `drawing_symbols` |  |  |

### Mathematics

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Prime numbers and factors | `factorint`, `is_prime` |  |  |
| [x] | Trigonometric functions | `math_eval` |  |  |
| [x] | Triangles | `triangle_solve` |  |  |
| [x] | Areas of plane figures | `polygon_2d`, `section_properties` |  |  |
| [x] | Surface and volume of solids | `solid_properties` |  |  |
| [x] | Angles and their units | `math_eval` |  |  |
| [-] | Involute function | `curve_points` | inv(a) and its inverse by name | 6 |
| [-] | SI units, inches, English units | `check_units`, `math_eval` | conversion by name of any two units | 6 |
| [x] | Algebra, proportions, powers, roots | `simplify`, `solve` |  |  |
| [-] | Alligation (mixing to a wanted content) | `linprog`, `solve_system` | by name | 6 |
| [x] | Equations | `solve`, `solve_system` |  |  |
| [x] | Preferred numbers | `preferred_value` |  |  |
| [x] | Coordinates of holes on a circle | `pcd_holes` |  |  |
| [x] | Calendars | `weekday`, `month_calendar` |  |  |
| [ ] | Data of the Earth |  | table | 6 |

### Physics

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [-] | Chemical elements | `molar_mass`, `material_data` | boiling point and the rest of the elements | 2 |
| [x] | Density of solids, liquids and gases | `material_data` |  |  |
| [x] | Speed of sound in materials | `material_data` |  |  |
| [x] | Specific heat, melting temperature | `material_data` |  |  |
| [-] | Shrinkage of castings | `casting`, `material_data` | table by alloy, found only for zinc | 2 |
| [x] | Thermal conductivity | `material_data` |  |  |
| [-] | Water with temperature, freezing mixtures | `water_steam` | freezing mixtures | 2 |
| [x] | Heating values | `fuel_mixture`, `material_data`, `fuel_analysis` |  |  |
| [x] | Thermal expansion | `thermal_stress`, `material_data` |  |  |
| [x] | Temperature scales, Mohs hardness | `hardness_convert`, `material_data`, `math_eval` |  |  |

### Gears

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Modules, ratios, basic rack | `gear_spur`, `rack_pinion` |  |  |
| [x] | Spur gears | `gear_spur`, `gear_contact`, `gear_strength` |  |  |
| [ ] | Face gears |  | geometry and limits of the tooth | 6 |
| [ ] | Intermittent gears |  | everything | 6 |
| [x] | Helical gears | `gear_train`, `gear_strength` |  |  |
| [ ] | Accuracy grades of gears |  | tolerances by grade | 6 |
| [x] | Worm gears | `worm_gear`, `plastic_worm` |  |  |
| [x] | Bevel gears | `bevel_gear`, `right_angle_series` |  |  |
| [x] | Plastic gears | `plastic_gear` |  |  |
| [-] | Spiral bevel and hypoid gears | `bevel_gear` | spiral teeth and hypoid offset | 6 |
| [-] | Cast gears, cycloidal teeth | `cycloidal_drive` | old clock and cast profiles | 6 |
| [-] | Differentials | `planetary_gear` | by name, with torque split | 6 |
| [x] | Planetary gear trains | `planetary_gear`, `planetary_design`, `compound_planetary` |  |  |
| [-] | Materials for gears | `gear_strength`, `material_lookup` | table of allowable stress | 6 |
| [x] | Forces on the shafts | `bevel_gear`, `worm_gear`, `shaft_reactions` |  |  |
| [x] | Ratios by change gears | `gear_ratios` |  |  |
| [-] | Gears of rail vehicles | `gear_strength` | worked case of a traction drive | 6 |

### Mechanics and transmissions

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Formulas of mechanics | `kinematics_dynamics`, `energy_balance` |  |  |
| [x] | Lever, pulley, screw, friction, brakes | `friction`, `brake_clutch`, `rope_drum` |  |  |
| [-] | Simple mechanisms | `linkage`, `cam_profile`, `geneva_wheel` | toggle and pantograph | 6 |
| [x] | V belts | `v_belt_select` |  |  |
| [x] | Timing belts | `timing_belt`, `timing_belt_select` |  |  |
| [-] | Flat belts | `belt_drive` | choice by table | 6 |
| [ ] | Ribbed belts |  | ratings and grooves PH to PM | 6 |
| [-] | Centre distance, several pulleys | `belt_drive`, `v_belt_select` | length round several pulleys | 6 |
| [x] | Polyurethane timing belts T and AT | `timing_belt_select` |  |  |
| [x] | Roller chains | `chain_drive`, `part_size` |  |  |
| [-] | Link chains, pocket wheels, hooks | `sling_load`, `eye_bolt` | chain sizes, pocket wheels, hooks | 6 |
| [-] | High strength chains | `sling_load` | table by grade | 6 |
| [ ] | Silent chains |  | everything | 6 |

### Strength of materials

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [-] | Mechanical properties | `material_lookup` | only 13 materials | 6 |
| [x] | Allowable and concentrated stresses | `stress_concentration`, `stress_criterion` |  |  |
| [x] | Elastic moduli, tension and compression | `hooke_elastic`, `material_lookup` |  |  |
| [x] | Inertia and section modulus | `section_properties`, `steel_profile` |  |  |
| [x] | Bending and deflection of beams | `beam_calc`, `continuous_beam` |  |  |
| [x] | Torsion | `torsion_section`, `shaft_torsion_bending` |  |  |
| [x] | Shear and combined stresses | `stress_criterion`, `shaft_torsion_bending` |  |  |
| [x] | Buckling | `euler_buckling`, `steel_member` |  |  |
| [x] | Plates, pipes, vessels | `plate_bending`, `tube_pressure`, `pressure_vessel` |  |  |
| [x] | Comparison of hardness scales | `hardness_convert` |  |  |
| [x] | Coil springs | `spring_helical` |  |  |
| [x] | Torsion and leaf springs, torsion bars | `torsion_spring`, `leaf_spring` |  |  |
| [x] | Disc springs | `disc_spring`, `part_size` |  |  |
| [-] | Shape and stress of parts, castings | `solid_fem`, `design_rules` | rules of cast parts | 6 |

### Standard parts

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Slotted and cross recessed screws | `part_size` |  |  |
| [x] | Hexagon socket screws | `part_size`, `screw_space` |  |  |
| [x] | Hexalobular socket screws | `part_size` |  |  |
| [x] | Set screws | `part_size`, `set_screw_hold` |  |  |
| [x] | Hexagon screws | `part_size` |  |  |
| [-] | Ends, runout and undercut of threads | `thread_geometry` | runout and undercut sizes | 4 |
| [x] | Stainless steel fasteners | `stainless_screw` |  |  |
| [x] | Square, knurled, wing screws | `part_size` |  |  |
| [x] | Studs | `part_size` |  |  |
| [-] | Self tapping and self drilling screws | `part_size` | holes by sheet thickness | 4 |
| [-] | Plastic screws and nuts | `print_screw`, `print_thread` | strength of bought polyamide screws | 4 |
| [x] | Nuts, lifting eyes, turnbuckles | `part_size`, `eye_bolt` |  |  |
| [x] | Strength classes of steel screws | `bolt_joint`, `bolted_joint` |  |  |
| [x] | ISO metric and Whitworth threads | `thread_geometry`, `thread_size` |  |  |
| [-] | Pipe threads, round, BA threads | `threaded_sleeve` | round Rd and BA | 4 |
| [x] | Trapezoidal threads | `part_size` |  |  |
| [x] | Unified threads | `thread_geometry` |  |  |
| [x] | Washers | `part_size` |  |  |
| [x] | Retaining rings | `circlip`, `part_size` |  |  |
| [x] | Pins | `part_size` |  |  |
| [x] | Clevis pins, split pins, rivets | `part_size`, `pin_joint` |  |  |
| [-] | Blind and tubular rivets | `blind_rivet`, `riveted_joint` | sizes and strength by maker | 4 |
| [x] | Keys | `key_joint`, `key_strength` |  |  |
| [x] | Splined shafts | `key_joint`, `involute_spline`, `part_size` |  |  |
| [ ] | Undercuts, centre holes, shaft ends |  | three tables | 4 |
| [-] | Tool tapers, compound angles | `cone_taper`, `part_size` | tapers 7/24 | 4 |
| [x] | Room for spanners | `screw_space` |  |  |
| [x] | Grease nipples | `part_size` |  |  |
| [-] | Handwheels and knobs | `part_size` | knobs and levers | 4 |
| [-] | Shaft heights | `motor_frame` | series by itself | 4 |
| [x] | Comparison of ANSI and ISO roughness | `surface_finish`, `roughness_process` |  |  |
| [x] | O-rings and shaft seals | `oring_select`, `lip_seal` |  |  |
| [-] | Screws for fine mechanics | `thread_size` | below M1.6 | 4 |

### Industrial products

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [-] | Self locking nuts, quick release fasteners | `part_size` | quarter turn fasteners | 5 |
| [x] | Threaded inserts | `part_size`, `print_screw` |  |  |
| [x] | Universal joints | `universal_joint` |  |  |
| [-] | Friction hubs and locking assemblies | `interference_fit`, `shaft_mounted` | sizes and torque of cone rings | 5 |
| [x] | Variators, gear motors, reducers | `gearbox_selection`, `friction_drive`, `gearbox_series` |  |  |
| [-] | Shaft couplings | `shaft_coupling` | choice with service factors by type | 5 |
| [-] | Freewheels and torque limiters | `brake_clutch`, `ratchet_pawl` | sprag and roller freewheels | 5 |
| [x] | Guiding systems | `rail_load`, `shaft_guide`, `linear_motion` |  |  |
| [-] | Threadlockers and retaining compounds | `adhesive_joint` | strength and gap by type | 5 |
| [-] | Seals for pistons and rods | `oring_select` | lip and composite seals | 5 |
| [x] | Mechanical face seals | `face_seal` |  |  |
| [x] | Vibration mounts | `vibration_1dof`, `machine_isolation` |  |  |
| [x] | Industrial shock absorbers | `shock_absorber` |  |  |
| [x] | Geneva movement | `geneva_wheel` |  |  |
| [x] | Ball and roller screws | `linear_motion`, `axis_drive` |  |  |
| [x] | Instruments for quality control | `gauge_rr`, `length_measurement`, `uncertainty_budget` |  |  |
| [x] | Ball and roller rails | `rail_load`, `part_size` |  |  |
| [-] | Linear actuators and modules | `axis_drive`, `linear_motion` | choice of a module | 5 |
| [x] | Gas springs | `gas_spring` |  |  |
| [x] | Machining spindles | `spindle_stiffness`, `cnc_machining` |  |  |
| [x] | Linear motors | `linear_motor` |  |  |
| [ ] | Ball transfer units |  | load and number | 5 |
| [x] | Self lubricating bushings | `bushing_wear` |  |  |
| [-] | Rotary actuators | `pneumatic_cylinder`, `slewing_ring` | torque and time of a rotary actuator | 5 |
| [-] | Positioning tables and guides with built-in measuring | `axis_drive`, `linear_motion` | choice and error budget of a table | 5 |
| [ ] | Flexible pivots and elastic hinges |  | stiffness, angle and stress of a flexure | 5 |
| [-] | Friction drives of monorails | `friction_drive` | by name, with slope and slip | 5 |
| [ ] | Expansion bushings |  | torque and pressure of a split cone bush | 5 |

### Bearings

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Life and load of rolling bearings | `bearing_life`, `bearing_spectrum` |  |  |
| [-] | Fits and internal clearance | `iso_fit` | clearance classes C2 to C5, choice of the fit | 5 |
| [-] | Lubrication | `oil_film`, `oil_fill` | grease interval and quantity | 5 |
| [-] | Ball bearings, rigid and self aligning | `bearing_size` | self aligning | 5 |
| [-] | Four point and crossed roller bearings | `bearing_size` | sizes | 5 |
| [-] | Angular contact and cylindrical roller bearings | `bearing_size`, `bearing_pair` | sizes of cylindrical ones | 5 |
| [-] | Spherical and tapered roller bearings | `bearing_size`, `bearing_pair` | sizes of spherical ones | 5 |
| [ ] | Toroidal roller bearings |  | everything | 5 |
| [x] | Hydrostatic bearings | `hydrostatic_pad` |  |  |
| [ ] | Bearing units |  | sizes | 5 |
| [x] | Balls, rollers, shaft nuts | `part_size` |  |  |
| [ ] | Bearings with sensors, hub units |  | everything | 5 |
| [-] | Bearings for machine tools | `spindle_stiffness`, `bearing_pair` | preload by class | 5 |
| [x] | Active magnetic bearings | `magnetic_bearing` |  |  |
| [ ] | Needle bearings |  | sizes | 5 |
| [ ] | Instrument and thin section bearings |  | sizes | 5 |
| [x] | Rod ends and spherical plain bearings | `part_size` |  |  |
| [x] | Slewing rings | `slewing_ring` |  |  |

### Tolerances

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | ISO system of limits and fits | `iso_fit`, `fit_limits` |  |  |
| [x] | Choice of a fit | `iso_fit`, `interference_fit`, `fit_choice` |  |  |
| [x] | Tolerances of threads, gauges | `thread_geometry`, `thread_limits` |  |  |
| [x] | General tolerances | `general_tolerance` |  |  |
| [x] | Geometric tolerances | `position_tolerance`, `form_error`, `general_tolerance`, `drawing_symbols` |  |  |
| [x] | Parts that are not rigid | `design_rules`, `drawing_symbols` |  |  |
| [x] | Maximum and least material | `position_tolerance` |  |  |
| [x] | Datum systems | `design_rules`, `form_error` |  |  |
| [x] | Envelope requirement | `virtual_condition` |  |  |
| [ ] | Tolerances of castings |  | grades | 3 |
| [x] | Tolerances of die cast aluminium | `general_tolerance` |  |  |
| [x] | Tolerances of rubber parts | `general_tolerance` |  |  |
| [-] | Cones and their tolerances | `cone_taper` | tolerance classes of angles | 3 |
| [x] | Surface texture and its symbols | `surface_finish`, `roughness_process`, `drawing_symbols` |  |  |

### Semi-finished products

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Bright bars | `steel_profile`, `stock_weight`, `iso_fit` |  |  |
| [-] | Spring wire | `spring_helical`, `spring_wire` | oil tempered and stainless wire | 4 |
| [x] | Hot rolled bars | `steel_profile` |  |  |
| [x] | Stainless semi-finished products | `stock_weight`, `material_data` |  |  |
| [ ] | Sheets and strips |  | thickness series, tolerances | 4 |
| [x] | Steel tubes | `tube_pressure`, `part_size`, `stock_weight` |  |  |
| [x] | Hot rolled sections | `steel_profile` |  |  |
| [ ] | Tolerances of sections and bars |  | everything | 4 |
| [x] | Hollow sections | `steel_profile` |  |  |
| [x] | Titanium products | `stock_weight`, `material_data` |  |  |
| [x] | Aluminium products | `slotted_profile`, `stock_weight`, `material_data` |  |  |
| [x] | Weight of semi-finished products | `steel_profile`, `solid_properties`, `stock_weight` |  |  |
| [ ] | Special steel sections, hollow bars |  | series of hollow bars | 4 |
| [ ] | Aluminium forgings, wire, extruded and drawn bars |  | sizes, tolerances, strength by temper | 4 |
| [x] | Zinc sheets | `stock_weight`, `material_data` |  |  |

### Materials

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Designation of steels | `material_name` |  |  |
| [-] | Mechanical tests | `hardness_convert`, `tensile_test`, `impact_transition` | fatigue and creep tests | 2 |
| [x] | Structural steels | `material_lookup`, `material_data` |  |  |
| [x] | Quenched and tempered steels | `material_lookup`, `material_data` |  |  |
| [x] | Case hardening, nitriding, free cutting steels | `material_data` |  |  |
| [x] | Spring, tool, bearing steels | `material_data` |  |  |
| [ ] | Steels for pressure |  | everything | 2 |
| [x] | Stainless steels | `material_lookup`, `material_data` |  |  |
| [-] | Coated sheets | `coating_thickness` | grades and coating masses of galvanized sheet | 2 |
| [-] | Cemented carbides | `material_data` | by cobalt content | 2 |
| [-] | Cast irons | `material_data` | hardness of ductile irons, austempered grades | 2 |
| [x] | Nickel and its alloys | `material_data` |  |  |
| [x] | Equivalent names of steels | `material_data` |  |  |
| [-] | Aluminium alloys and tempers | `material_lookup`, `material_data`, `material_name` | cast alloys | 2 |
| [x] | Copper alloys | `material_lookup`, `material_data`, `material_name` |  |  |
| [x] | Titanium, beryllium copper | `material_lookup`, `material_data` |  |  |
| [-] | Magnesium and zinc alloys, solders | `material_data` | AZ91, AM60, silver brazing alloys | 2 |
| [ ] | Bearing metals |  | everything | 2 |
| [-] | Surface treatments | `coating_thickness` | choice of a treatment | 2 |
| [x] | Engineering plastics | `print_material`, `material_lookup`, `material_data` |  |  |
| [-] | Phenolic, melamine, laminates | `material_data` | melamine, paper laminates | 2 |
| [-] | High performance fibres and elastomers | `composite_ply`, `oring_material`, `material_data` | table of fibres | 2 |
| [x] | Rubbers | `oring_material`, `material_data` |  |  |
| [-] | Chemical resistance | `chemical_resistance` | metals, PA, POM, PEEK | 2 |
| [ ] | Machining of plastics |  | speeds and angles | 2 |
| [x] | Sliding plastics | `bushing_wear`, `sliding_material` |  |  |
| [ ] | Steels for forgings and drop forgings |  | everything | 2 |
| [-] | PTFE compounds | `material_data`, `sliding_material` | bronze and graphite fillers | 2 |
| [-] | Acrylic sheet and its composites | `material_data` | composite panels | 2 |
| [-] | Alloys for special uses | `material_data` | soft magnetic and low melting alloys | 2 |

## Draughtsman's handbook

### Geometry

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [-] | Geometric constructions | `circle_3pts`, `arc_fillet`, `feature_points` | polygons, ovals, tangents by points | 3 |
| [x] | Projections of points, lines, solids | `camera_project`, `transform_4x4`, `projection_views` |  |  |
| [-] | Sections of solids, intersections | `line_plane_intersect`, `sheet_development` | cone with plane and with cylinder | 3 |
| [x] | Developments of sheet shapes | `sheet_development` |  |  |

### Rules and tolerances

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Rules of drawing | `design_rules`, `drawing_symbols` |  |  |
| [x] | ISO tolerances of sizes | `iso_fit`, `fit_limits` |  |  |
| [x] | Geometric tolerances: form, direction, place, run-out | `position_tolerance`, `form_error` |  |  |
| [x] | State of surfaces | `surface_finish`, `roughness_process`, `drawing_symbols` |  |  |
| [x] | Normal numbers and nominal sizes | `preferred_value` |  |  |

### Parts of machines

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Basics of construction, machine parts, transmissions | `design_rules`, `part_size`, `gear_train` |  |  |

### Symbols

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Simplified drawing | `drawing_symbols` |  |  |
| [x] | Schematic drawing: hydraulic, pneumatic, electric, piping | `drawing_symbols` |  |  |
| [x] | Safety signs | `safety_sign` |  |  |

### Appendices

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [-] | Materials, sections, areas, triangles, moments, units | `steel_profile`, `section_properties`, `triangle_solve` | see materials and units | 3 |

## Mechanical engineer's handbook

### Mathematics

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Algebra, sets, functions | `simplify`, `solve`, `boolean_logic` |  |  |
| [x] | Plane, solid and analytic geometry | `polygon_2d`, `intersect`, `line_plane_intersect`, `coord_convert` |  |  |
| [x] | Limits, derivatives, integrals, series | `limit`, `diff`, `integrate`, `series` |  |  |
| [x] | Differential equations | `ode`, `ode_ivp` |  |  |
| [x] | Matrices and vectors | `matrix`, `vec_ops` |  |  |
| [x] | Transforms of Laplace and Fourier | `laplace`, `inv_laplace`, `fourier_fft` |  |  |
| [-] | Partial differential equations: heat, waves, diffusion | `transient_slab`, `solid_diffusion` | two dimensions by a grid | 7 |
| [x] | Statistics and probability | `hypothesis_test`, `regression`, `confidence_interval`, `distribution_fit` |  |  |
| [x] | Numerical methods | `nsum`, `quad`, `interpolate`, `optimize_num` |  |  |

### Applied physics

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Statics and equilibrium | `truss`, `frame`, `shaft_reactions` |  |  |
| [x] | Kinematics and dynamics of rigid bodies | `kinematics_dynamics`, `linkage`, `lagrangian` |  |  |
| [x] | Moments of inertia of bodies | `solid_properties`, `mesh_properties` |  |  |
| [x] | Vibrations of one and more masses | `vibration_1dof`, `frame_vibration`, `torsional_vibration`, `mass_chain`, `machine_isolation` |  |  |
| [x] | Balance of rotors and critical speeds | `rotor_balance`, `critical_speed` |  |  |
| [x] | Fluids at rest | `hydrostatics` |  |  |
| [x] | Flow in pipes, losses, networks | `fluid_pipe`, `local_loss`, `pipe_network` |  |  |
| [x] | Compressible flow | `compressible_flow` |  |  |
| [x] | Drag and lift of bodies | `aero_hydro_force` |  |  |
| [x] | Flow through orifices, nozzles, weirs | `orifice_flow`, `open_channel`, `flow_meter` |  |  |
| [x] | Laws of thermodynamics, gas mixtures | `ideal_gas`, `entropy`, `thermo_relations` |  |  |
| [x] | Steam, moist air | `water_steam`, `psychrometrics` |  |  |
| [x] | Conduction, convection, radiation | `heat_transfer`, `convection_correlation`, `radiation_exchange` |  |  |
| [x] | Boiling and condensation | `phase_change` |  |  |
| [x] | Mass transfer, evaporation, drying | `solid_diffusion`, `drying` |  |  |
| [x] | Electricity and electric machines | `circuit_ac_dc`, `electric_machine`, `motor_selection` |  |  |

### Structures

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Beams, frames, trusses | `beam_calc`, `continuous_beam`, `frame`, `truss` |  |  |
| [x] | Stress and strain, Mohr circle, criteria | `strain_analysis`, `stress_criterion` |  |  |
| [x] | Curved beams, rings, hooks | `curved_beam` |  |  |
| [-] | Plates and shells | `plate_bending`, `pressure_vessel`, `cylinder_buckling` | bending at the edges of cylinders and cones | 7 |
| [x] | Stability of plates and shells | `plate_buckling`, `cylinder_buckling` |  |  |
| [-] | Energy methods, influence of movements | `frame`, `truss` | by name | 7 |
| [x] | Plastic design of beams | `plastic_beam` |  |  |
| [x] | Contact stresses | `contact_hertz` |  |  |
| [x] | Finite elements | `solid_fem` |  |  |

### Industrial drawing

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Drawing of machines and products | `design_rules`, `iso_fit`, `drawing_symbols`, `drawing_sheet` |  |  |
| [x] | Criteria of turning, milling, drilling | `cnc_machining`, `machining_time`, `drilling_tapping`, `tool_life` |  |  |
| [x] | Grinding, broaching, gear cutting | `grinding`, `gear_cutting` |  |  |
| [-] | Casting, forging, pressing, rolling | `casting`, `deep_drawing`, `rolling`, `sheet_bend`, `forging` | rolling force, design of cast parts | 3 |
| [-] | Spark erosion, laser, water jet | `laser_spot` | wire and sinker erosion, water jet | 3 |
| [x] | Additive manufacturing | `print_job`, `print_strength`, `print_orientation` |  |  |

### Materials

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Choice of materials, indices of merit | `material_select` |  |  |
| [x] | Phase diagrams, heat treatment of steels | `temper_equivalent`, `hardness_convert`, `steel_phases` |  |  |
| [x] | Static strength and toughness | `fracture_mechanics`, `material_lookup`, `impact_transition` |  |  |
| [x] | Fatigue | `fatigue_life`, `strain_life`, `rainflow_count` |  |  |
| [x] | Creep and high temperature | `creep` |  |  |
| [x] | Wear | `bushing_wear`, `wear_rate` |  |  |
| [-] | Corrosion and protection | `electrochemistry`, `coating_thickness`, `corrosion_rate`, `galvanic_pair` | cathodic protection | 2 |
| [x] | Composites, sandwich panels | `laminate_clt`, `composite_properties`, `sandwich_panel` |  |  |

### Joints

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Welded joints | `weld_fillet`, `weld_group`, `welding_heat` |  |  |
| [x] | Fatigue of welds | `weld_fatigue` |  |  |
| [x] | Riveted joints | `bolt_group`, `pin_joint`, `riveted_joint` |  |  |
| [-] | Glued and soldered joints | `adhesive_joint` | brazing and soldering | 7 |
| [x] | Press, shrink and cone fits | `interference_fit`, `cone_taper` |  |  |
| [x] | Bolted joints | `bolt_joint`, `bolted_joint`, `flange_bolts` |  |  |
| [x] | Keys, splines, pins | `key_strength`, `cross_pin`, `pin_joint` |  |  |

### Bearings and lubrication

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Rolling bearings | `bearing_life`, `bearing_size`, `bearing_pair` |  |  |
| [x] | Plain bearings | `journal_bearing`, `bushing_wear` |  |  |
| [x] | Thrust bearings with tilting pads | `tilting_pad` |  |  |
| [x] | Ball screws, ball joints | `linear_motion`, `part_size` |  |  |
| [x] | Lubricants, grades, viscosity | `oil_viscosity`, `oil_film` |  |  |
| [-] | Lubricating systems | `oil_fill`, `engine_oil` | flow of a central system, grease | 7 |

### Transmissions

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Belts, chains, ropes | `v_belt_select`, `timing_belt_select`, `chain_drive`, `rope_drum` |  |  |
| [x] | Gears | `gear_strength`, `gear_contact`, `gear_train` |  |  |
| [x] | Couplings, clutches, brakes | `shaft_coupling`, `brake_clutch`, `universal_joint` |  |  |
| [x] | Springs and elastic elements | `spring_helical`, `disc_spring`, `leaf_spring` |  |  |
| [x] | Hydraulic transmission | `hydrostatic_drive`, `hydraulic_pump`, `hydraulic_motor` |  |  |
| [-] | Fluid couplings and torque converters | `fluid_coupling` | converters with a fixed wheel | 7 |
| [x] | Pneumatic drives | `pneumatic_cylinder`, `compressed_air` |  |  |

### Machines

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Piston pumps | `hand_pump`, `hydraulic_pump`, `piston_pump` |  |  |
| [x] | Reciprocating and rotary compressors | `compressed_air`, `hydrogen_compression`, `compressor_stages` |  |  |
| [x] | Piston engines | `engine_power`, `line_cycle`, `crank_torque` |  |  |
| [x] | Centrifugal and axial pumps | `pump_system`, `radial_impeller`, `pump_suction` |  |  |
| [x] | Fans | `fan_duct`, `fan_laws` |  |  |
| [x] | Water turbines | `micro_hydro`, `water_turbine` |  |  |
| [x] | Steam and gas turbines | `turbine_stage`, `microturbine`, `thermo_cycle`, `steam_cycle` |  |  |
| [x] | Wind turbines | `wind_turbine` |  |  |

### Energy

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Energy sources and balances | `energy_balance`, `energy_cost`, `pv_simulation` |  |  |
| [x] | Steam power plants, combined cycles | `thermo_cycle`, `steam_cycle` |  |  |
| [x] | Cogeneration | `cogeneration` |  |  |
| [x] | Energy audit, economics | `energy_cost`, `investment_appraisal` |  |  |
| [x] | Exergy | `exergy` |  |  |

### Heat engineering

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Fuels and combustion | `fuel_mixture`, `fuel_analysis` |  |  |
| [x] | Burners, boilers, chimneys | `chimney_draft`, `wood_stove`, `fuel_analysis` |  |  |
| [x] | Industrial furnaces | `furnace_balance` |  |  |
| [x] | Pressure vessels | `pressure_vessel`, `vessel_head`, `vessel_opening` |  |  |
| [x] | Piping under pressure, expansion loops | `tube_pressure`, `bend_thrust`, `pipe_flexibility` |  |  |
| [x] | Safety valves | `relief_valve`, `overpressure_valve` |  |  |
| [x] | Steam systems, condensate, traps | `steam_line`, `flash_steam` |  |  |
| [x] | Heat exchangers | `shell_tube_exchanger`, `plate_exchanger`, `heat_exchanger_ntu` |  |  |
| [x] | Refrigeration, heat pumps | `refrigeration_cycle`, `heat_pump` |  |  |
| [x] | Absorption and multipurpose units | `absorption_cooling` |  |  |
| [x] | Cold rooms | `cold_room` |  |  |
| [x] | Cooling towers | `cooling_tower` |  |  |
| [x] | Air treatment | `psychrometrics`, `cooling_load`, `air_duct` |  |  |
| [x] | Dust removal, industrial exhaust | `dust_exhaust` |  |  |

### Production

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Time, cost, layout of production | `machining_time`, `part_cost`, `line_cycle` |  |  |
| [x] | Stocks, planning, reliability | `inventory_lot`, `critical_path`, `availability` |  |  |
| [x] | Statistical quality control | `process_capability`, `gauge_rr`, `control_chart`, `acceptance_sampling` |  |  |
| [x] | Automation and robots | `plc_timing`, `robot_dynamics`, `pid_tuning` |  |  |
| [x] | Jigs and fixtures | `workholding_force`, `kinematic_coupling` |  |  |

### Transport

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Cranes and lifting | `crane_tipping`, `sling_load`, `rope_drum`, `crane_drives` |  |  |
| [x] | Belt conveyors | `belt_conveyor` |  |  |
| [-] | Roller, chain and screw conveyors | `roller_conveyor`, `screw_conveyor` | chain and bucket conveyors | 7 |
| [x] | Pneumatic conveying | `pneumatic_conveying` |  |  |
| [x] | Lifts and hoists | `lift_hoist` |  |  |
| [x] | Road and rail vehicles | `road_load`, `vehicle_braking`, `vehicle_cornering`, `train_run` |  |  |

### Measurement and safety

|  | Topic | Operations | To do | Step |
| --- | --- | --- | --- | --- |
| [x] | Measurement of length, force, flow, temperature | `length_measurement`, `strain_bridge`, `flow_meter`, `temperature_probe` |  |  |
| [x] | Uncertainty | `uncertainty_budget`, `uncertainty_monte_carlo` |  |  |
| [x] | Fire fighting: sprinklers, hydrants, extinguishers | `fire_water` |  |  |
| [-] | Fire load, smoke, escape | `fire_load` | smoke and escape | 7 |
| [x] | Safety of machines, noise | `safety_function`, `safety_distance`, `noise_levels` |  |  |
| [-] | Units of measure | `check_units`, `math_eval` | conversion by name of any two units | 7 |
