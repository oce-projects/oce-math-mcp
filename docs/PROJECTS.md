# Guided projects

100 chains of calculations, run by the tool `projects`. This page is written by
`tools/docs/projects_page.py` from the data of the package: do not edit it by hand.

The projects help and check a design. They do not replace the standards in force or a professional.

How to run one: `project_guide` with its `id` gives the inputs to ask, `project_run` with `id` and `values`
runs the steps. The examples below are only examples: use the values of your own project.

The first part is the list by trade; the second part has the details of every project.

## Construction and surveying

| id | Project | Goal |
|---|---|---|
| [`facade_scaffold`](#facade_scaffold) | Facade scaffold | Is a post strong enough, and how many anchors are needed? |
| [`portal_frame`](#portal_frame) | Frame of a shed | Forces, resistance of the posts and drift of a portal frame. |
| [`footing`](#footing) | Isolated footing | Pressure, resistance of the soil, settlement and steel of a footing. |
| [`retaining_wall`](#retaining_wall) | Gravity retaining wall | Thrust of the soil and safety of the wall. |
| [`timber_floor`](#timber_floor) | Timber floor | Bending, shear and deflection of the joists. |
| [`concrete_beam`](#concrete_beam) | Reinforced concrete beam | Moments, bars and shear of a beam on three supports. |
| [`truss_roof`](#truss_roof) | Roof truss | Forces in the bars, buckling and bolts of a small truss. |
| [`land_survey`](#land_survey) | Survey of a plot | Closing error, area, map position and digging. |
| [`wall_insulation`](#wall_insulation) | Insulation of a wall | U-value, condensation and saving. |
| [`stairs_and_ramp`](#stairs_and_ramp) | Stairs and access ramp | Steps, slope and length. |

## Mechanical design

| id | Project | Goal |
|---|---|---|
| [`engine_50cc`](#engine_50cc) | Four-stroke 50 cc engine | From bore and stroke to power, pressure, torque, flywheel, valves and bearings. |
| [`two_stage_gearbox`](#two_stage_gearbox) | Gearbox | Teeth, shaft and bearings of a stage. |
| [`pump_shaft`](#pump_shaft) | Shaft of a pump | Bearings, stress, critical speed and key. |
| [`bushing_joint`](#bushing_joint) | Joint with a bushing | Pressure, wear life and contact of a pin in a bushing. |
| [`winch`](#winch) | Winch with a brake | Rope, drum, worm gear and brake. |
| [`pressure_tank`](#pressure_tank) | Pressure vessel | Thickness, weld and energy of a small tank. |
| [`hydraulic_press`](#hydraulic_press) | 20 tonne press | Cylinder, frame, accumulator and pump. |
| [`sheet_bracket`](#sheet_bracket) | Bent sheet bracket | Flat length, forces of the press and cost. |
| [`spring_damper`](#spring_damper) | Spring and damper | Spring, vibration and fatigue. |
| [`chain_transmission`](#chain_transmission) | Chain drive | Chain, shaft loads and life of the bearings. |

## Electronics

| id | Project | Goal |
|---|---|---|
| [`buck_supply`](#buck_supply) | Step-down power supply | Inductor, capacitor, transistor, tracks and heat of a buck converter. |
| [`battery_board`](#battery_board) | Battery-powered board | Mean current, life, pull-ups, crystal and tracks. |
| [`audio_preamp`](#audio_preamp) | Audio preamplifier | Gain, bass cut and noise. |
| [`active_lowpass`](#active_lowpass) | Active low-pass filter | Parts of a second-order filter, with commercial values checked. |
| [`motor_driver`](#motor_driver) | Driver of a DC motor | Current, losses, tracks and starting. |
| [`radio_868`](#radio_868) | 868 MHz radio link | Antenna, line on the board and range. |
| [`temperature_sensor`](#temperature_sensor) | Thermistor thermometer | Resistance, converter counts and uncertainty. |
| [`led_blinker`](#led_blinker) | LED with a 555 timer | Resistor of the LED and times of the 555. |
| [`load_cell_scale`](#load_cell_scale) | Load-cell scale | Signal, counts and noise of a scale. |
| [`lithium_charger`](#lithium_charger) | Lithium battery charger | Pack, time, converter and fuse track. |

## Electrical installations

| id | Project | Goal |
|---|---|---|
| [`oven_circuit`](#oven_circuit) | Circuit of an oven | Cable, breaker, voltage drop and protection. |
| [`earthing`](#earthing) | Earthing system | Resistance of the rods and coordination with the residual-current device. |
| [`workshop_panel`](#workshop_panel) | Panel of a workshop | Demand, main cable, short circuit and power factor. |
| [`power_factor`](#power_factor) | Power factor correction | Capacitors and saving on the cable. |
| [`home_solar`](#home_solar) | Home photovoltaic system | Energy, strings, cables and hourly balance. |
| [`car_charger`](#car_charger) | Car charging point | Line, time and cost. |
| [`office_lighting`](#office_lighting) | Lighting of an office | Luminaires, power and circuit. |
| [`motor_start`](#motor_start) | Starting of a motor | Current, voltage dip and run-up. |
| [`ups`](#ups) | Uninterruptible supply | Battery, time and reliability. |
| [`lightning_protection`](#lightning_protection) | Lightning protection | Risk, level and earthing. |

## Heating, cooling and water

| id | Project | Goal |
|---|---|---|
| [`boiler_and_radiators`](#boiler_and_radiators) | Heating of a house | Heat needed, radiators, vessel and cost. |
| [`heat_pump_house`](#heat_pump_house) | Heat pump for a house | Power, COP of the season and cost against gas. |
| [`office_cooling`](#office_cooling) | Air conditioning of an office | Heat to remove, air, duct and electricity. |
| [`water_supply`](#water_supply) | Water supply of a house | Peak flow, pipe and pressure left. |
| [`well_pump`](#well_pump) | Pump of a well | Head, power, meeting point with the curve of the pump, hammer. |
| [`solar_hot_water`](#solar_hot_water) | Solar hot water | Light on the collectors, heat and tank. |
| [`plate_exchanger`](#plate_exchanger) | Plate heat exchanger | Surface and check with the other method. |
| [`rainwater`](#rainwater) | Rainwater collection | Gutter pipe, water of a year and tank. |
| [`stove_flue`](#stove_flue) | Flue of a stove | Combustion, draught and loss. |
| [`heat_recovery_ventilation`](#heat_recovery_ventilation) | Ventilation with heat recovery | Air, ducts, recovery and saving. |

## Workshop and manufacturing

| id | Project | Goal |
|---|---|---|
| [`turned_shaft`](#turned_shaft) | Turning a pin | Speed, power, finish, tool life and cost. |
| [`milled_plate`](#milled_plate) | Milling a plate | Power, tool path, deflection and cost. |
| [`tapped_hole`](#tapped_hole) | M10 thread | Drill, speed and resistance. |
| [`shaft_hole_fit`](#shaft_hole_fit) | Fit of a shaft in a hole | Clearance, chance of interference and process capability. |
| [`sheet_box`](#sheet_box) | Punched and bent sheet part | Holes, flat length, forces and cost. |
| [`injection_mold`](#injection_mold) | Injection mould | Clamp, cooling, cavity and cost of a part. |
| [`printed_bracket`](#printed_bracket) | 3D-printed bracket | Flow, time, bending and cost. |
| [`diy_cnc_router`](#diy_cnc_router) | Axis of a CNC router | Screw, motor, stiffness, guides and resolution. |
| [`welded_frame`](#welded_frame) | Welded frame | Resistance of the weld, heat and preheating. |
| [`hardened_pin`](#hardened_pin) | Hardened pin | Hardness from carbon, strength and depth of case. |

## Automation and robotics

| id | Project | Goal |
|---|---|---|
| [`two_axis_arm`](#two_axis_arm) | Two-axis robot arm | Position, torques and motor of the shoulder. |
| [`conveyor`](#conveyor) | Belt conveyor | Pull, motor, belt and bearings. |
| [`pneumatic_gripper`](#pneumatic_gripper) | Pneumatic cylinder | Bore, air, time and compressor. |
| [`oven_control`](#oven_control) | Temperature control of an oven | PID from the step response, sampling and stability. |
| [`position_axis`](#position_axis) | Position servo | Stability, speed of the answer and profile. |
| [`mobile_robot`](#mobile_robot) | Mobile robot | Wheels, fusion of the sensors and battery. |
| [`vision_check`](#vision_check) | Vision check of a part | Lens, pixels, exposure and trust in the measure. |
| [`three_machine_cell`](#three_machine_cell) | Cell of three machines | Takt, OEE, availability and stock. |
| [`safety_stop`](#safety_stop) | Safety stop | Probability of failure of sensor, logic and contactors, and distance. |
| [`tank_level`](#tank_level) | Level of a tank | Pressure, scaling of the PLC, filling and buffer. |

## Vehicles, boats and aircraft

| id | Project | Goal |
|---|---|---|
| [`electric_bike`](#electric_bike) | Electric bicycle | Power on a climb, motor, battery, brakes. |
| [`kart_50cc`](#kart_50cc) | Kart with a 50 cc engine | Power, top speed, chain, braking and bends. |
| [`quadcopter`](#quadcopter) | Quadcopter | Hover, battery, motor and tracks. |
| [`motor_boat`](#motor_boat) | 7 metre motor boat | Stability, power, propeller and fuel. |
| [`coastal_trip`](#coastal_trip) | Coastal trip | Route, time, fuel, anchoring and tide. |
| [`glider_wing`](#glider_wing) | Wing of a glider | Glide, stall, bending of the spar. |
| [`trailer_axle`](#trailer_axle) | Axle of a trailer | Axle, bearings and braking. |
| [`motorcycle_suspension`](#motorcycle_suspension) | Motorcycle suspension | Spring, sag, damping and bends. |
| [`model_rocket`](#model_rocket) | Model rocket | Speed, height, stability in words and parachute. |
| [`camper_power`](#camper_power) | Power of a camper | Consumption, battery, panels. |

## Computing and AI

| id | Project | Goal |
|---|---|---|
| [`local_llm_server`](#local_llm_server) | Server for a local language model | Memory, speed and power supply. |
| [`storage_array`](#storage_array) | Storage array | Space, speed, risk and backup. |
| [`office_network`](#office_network) | Office network | Subnets, addresses and speed. |
| [`backup_strategy`](#backup_strategy) | Backup strategy | Space, times and chance of losing everything. |
| [`web_service`](#web_service) | Web service | Queue, servers and availability. |
| [`document_search`](#document_search) | Search in documents | Pieces, index and quality. |
| [`lora_training`](#lora_training) | LoRA training | Size, schedule and time. |
| [`password_policy`](#password_policy) | Password policy | Strength and time to break. |
| [`server_room_cooling`](#server_room_cooling) | Cooling of a server room | Heat, air, machine and running cost. |
| [`model_comparison`](#model_comparison) | Comparison of two models | Is the difference real, and how many questions are needed? |

## Finance and property

| id | Project | Goal |
|---|---|---|
| [`home_mortgage`](#home_mortgage) | Mortgage for a home | Payment, cost and margin on the income. |
| [`rental_home`](#rental_home) | Home to rent out | Yield, cash and return on the own money. |
| [`home_appraisal`](#home_appraisal) | Value of a flat | Weighted area, comparables and range. |
| [`fixed_or_variable`](#fixed_or_variable) | Fixed or variable rate | Payments of two loans and break-even. |
| [`savings_plan`](#savings_plan) | Savings plan | Range of results and what is needed for a goal. |
| [`investment_portfolio`](#investment_portfolio) | Portfolio | Risk, best mix by risk and largest loss. |
| [`bond_purchase`](#bond_purchase) | Purchase of a bond | Yield, sensitivity and loss if the rates rise. |
| [`new_business`](#new_business) | New business | Break-even, cash and value. |
| [`renovate_and_sell`](#renovate_and_sell) | Renovate and sell | Works, return and margin. |
| [`company_valuation`](#company_valuation) | Value of a company | Cost of capital, value and sensitivity. |

## Details

### `facade_scaffold`

Facade scaffold. Is a post strong enough, and how many anchors are needed?

Inputs:

- `plank_load`: load on a ledger, N/m (example: `2000`)
- `bay`: distance between posts, m (example: `1.8`)
- `lift`: free height of a post between ties, m (example: `2.0`)
- `post_load`: load on a post with partial factors, N (example: `12000`)
- `wind_speed`: reference wind speed of the place, m/s (example: `25`)
- `terrain`: exposure category I to V (example: `"III"`)
- `height`: height of the scaffold, m (example: `12`)
- `facade`: area of the facade, m2 (example: `150`)
- `anchor`: tested pull-out strength of an anchor, N (example: `12000`)

Steps:

1. `ledger`, with `beam_calc`: bending of the ledger, tube 48.3 x 3.2 mm
2. `post`, with `column_resistance`: buckling with imperfections, not the ideal load
3. `wind`, with `snow_wind_load`: wind on a netted scaffold
4. `anchors`, with `facade_anchors`: number of anchors

Not computed: eccentric couplers and ledger-post interaction; bracing; assembly plan required by law.

### `portal_frame`

Frame of a shed. Forces, resistance of the posts and drift of a portal frame.

Inputs:

- `span`: span, m (example: `8`)
- `height`: height of the posts, m (example: `4`)
- `dead`: permanent load on the beam, N/m (example: `3000`)
- `snow`: snow load on the beam, N/m (example: `6000`)
- `wind`: horizontal wind force at the eaves, N (example: `5000`)
- `area`: area of the profile, m2 (example: `0.00538`)
- `inertia`: second moment of area, m4 (example: `3.69e-05`)
- `modulus`: section modulus, m3 (example: `0.000389`)

Steps:

1. `loads`, with `load_combinations`: design load of the beam
2. `down`, with `None`: downwards, for the frame
3. `side`, with `None`: design wind
4. `frame`, with `frame`: moments and axial forces
5. `stress`, with `None`: bending stress of the beam in MPa: compare with fy
6. `post`, with `column_resistance`: buckling of the posts

Not computed: axial force and bending together; lateral-torsional buckling; joints and earthquake.

### `footing`

Isolated footing. Pressure, resistance of the soil, settlement and steel of a footing.

Inputs:

- `dead`: permanent vertical load, N (example: `250000`)
- `live`: variable vertical load, N (example: `100000`)
- `moment`: moment at the base, N m (example: `30000`)
- `side`: side of the square footing, m (example: `1.8`)
- `depth`: depth of the base, m (example: `1.0`)
- `phi`: friction angle from the geotechnical report, degrees (example: `30`)
- `gamma`: unit weight of the soil, N/m3 (example: `18000`)
- `E_oed`: oedometric modulus, Pa (example: `15000000.0`)
- `d`: effective depth of the concrete, m (example: `0.44`)

Steps:

1. `loads`, with `load_combinations`: design and service loads
2. `pressure`, with `footing_pressure`: pressure and effective area
3. `soil`, with `bearing_capacity`: resistance of the soil
4. `service`, with `footing_pressure`: pressure in service
5. `settle`, with `soil_settlement`: settlement
6. `arm`, with `None`: moment at the middle of the footing, on the safe side
7. `steel`, with `concrete_section`: bars needed

Not computed: punching shear; earthquake; weight of the footing if not in the loads.

### `retaining_wall`

Gravity retaining wall. Thrust of the soil and safety of the wall.

Inputs:

- `height`: height of the soil, m (example: `3`)
- `phi`: friction angle, degrees (example: `30`)
- `gamma`: unit weight of the soil, N/m3 (example: `18000`)
- `surcharge`: load on the soil behind, Pa (example: `5000`)
- `wall_weight`: weight of the wall for a metre, N/m (example: `80000`)
- `wall_arm`: distance of its centre from the toe, m (example: `1.2`)
- `base`: width of the base, m (example: `2.2`)
- `mu`: friction under the base (example: `0.55`)
- `q_allow`: allowed pressure of the soil, Pa (example: `200000`)

Steps:

1. `thrust`, with `earth_pressure`: thrust of the soil
2. `wall`, with `retaining_wall`: overturning, sliding, pressure

Not computed: water behind the wall: drains are taken as working; earthquake; global stability.

### `timber_floor`

Timber floor. Bending, shear and deflection of the joists.

Inputs:

- `span`: span, m (example: `4`)
- `spacing`: distance between joists, m (example: `0.6`)
- `dead`: permanent load, N/m2 (example: `1500`)
- `live`: live load, N/m2 (example: `2000`)
- `b`: width of a joist, m (example: `0.12`)
- `h`: height of a joist, m (example: `0.24`)

Steps:

1. `area`, with `load_combinations`: loads for a square metre
2. `design`, with `None`: design load of a joist
3. `service`, with `None`: service load of a joist
4. `joist`, with `timber_beam`: C24 timber

Not computed: vibration; fire; supports.

### `concrete_beam`

Reinforced concrete beam. Moments, bars and shear of a beam on three supports.

Inputs:

- `span_1`: first span, m (example: `4`)
- `span_2`: second span, m (example: `5`)
- `dead`: permanent load, N/m (example: `15000`)
- `live`: variable load, N/m (example: `10000`)
- `b`: width, m (example: `0.3`)
- `h`: height, m (example: `0.5`)
- `d`: effective depth, m (example: `0.45`)

Steps:

1. `loads`, with `load_combinations`: design load
2. `beam`, with `continuous_beam`: moments
3. `shear`, with `None`: shear near the middle support
4. `bars`, with `concrete_section`: steel needed
5. `check`, with `concrete_section`: is concrete alone enough for the shear?

Not computed: load on one span only; stirrups; cracks and deflection.

### `truss_roof`

Roof truss. Forces in the bars, buckling and bolts of a small truss.

Inputs:

- `span`: span, m (example: `4`)
- `rise`: height, m (example: `1.5`)
- `load`: design load at the ridge, N (example: `20000`)
- `area`: area of a bar, m2 (example: `0.0005`)
- `inertia`: least second moment of area, m4 (example: `8e-08`)

Steps:

1. `mid`, with `None`: position of the ridge
2. `down`, with `None`: downwards
3. `truss`, with `truss`: axial forces
4. `rafter`, with `column_resistance`: buckling of the rafter
5. `force`, with `None`: force to carry in the joint
6. `bolt`, with `bolt_joint`: one bolt in shear

Not computed: wind uplift; secondary bending in the joints; purlins.

### `land_survey`

Survey of a plot. Closing error, area, map position and digging.

Inputs:

- `legs`: sides [[length m, azimuth degrees], ...] (example: `[[40.02, 90], [30.01, 0], [39.98, 270], [30, 180]]`)
- `point`: latitude and longitude of the first corner (example: `[45.4642, 9.19]`)
- `grid`: ground heights at the corners of a grid, m (example: `[[100.2, 100.5, 100.9], [100.0, 100.3, 100.6]]`)
- `cell_x`: grid step along the rows, m (example: `20`)
- `cell_y`: grid step between rows, m (example: `30`)
- `level`: wanted level, m (example: `100.3`)

Steps:

1. `plot`, with `traverse`: error and area
2. `map`, with `map_projection`: UTM coordinates
3. `dig`, with `earthwork`: cut and fill

Not computed: datum of the land registry.

### `wall_insulation`

Insulation of a wall. U-value, condensation and saving.

Inputs:

- `insulation`: thickness of the insulation, m (example: `0.12`)
- `area`: area of the wall, m2 (example: `100`)
- `days`: degree days of the place (example: `2400`)
- `price`: price of a kWh of heat (example: `0.11`)

Steps:

1. `before`, with `u_value`: wall as it is
2. `after`, with `u_value`: insulated wall
3. `damp`, with `glaser_condensation`: water inside the wall
4. `saving`, with `None`: money saved in a year

Not computed: thermal bridges; summer behaviour.

### `stairs_and_ramp`

Stairs and access ramp. Steps, slope and length.

Inputs:

- `height`: height between floors, m (example: `2.9`)
- `ramp_height`: height of the ramp, m (example: `0.5`)
- `max_slope`: largest slope allowed (0.08 = 8 %) (example: `0.08`)

Steps:

1. `stairs`, with `stairs_ramp`: risers and treads
2. `ramp`, with `stairs_ramp`: run needed

Not computed: local rules on widths, landings and railings.

### `engine_50cc`

Four-stroke 50 cc engine. From bore and stroke to power, pressure, torque, flywheel, valves and bearings.

Inputs:

- `bore`: bore, m (example: `0.039`)
- `stroke`: stroke, m (example: `0.0414`)
- `rod`: length of the connecting rod, m (example: `0.078`)
- `rpm`: speed of maximum power, rad/s or [value, "rpm"] (example: `[7500, "rpm"]`)
- `ratio`: compression ratio (example: `10`)
- `recip`: reciprocating mass, kg (example: `0.11`)
- `fluct`: speed fluctuation allowed (example: `0.05`)
- `valve`: inlet valve diameter, m (example: `0.019`)
- `lift`: valve lift, m (example: `0.005`)
- `bearing_C`: dynamic rating of a main bearing, N (example: `12000`)

Steps:

1. `mixture`, with `fuel_mixture`: air for the petrol
2. `power`, with `engine_power`: power, torque, consumption
3. `gas`, with `cylinder_pressure`: pressure degree by degree
4. `crank`, with `crank_torque`: torque, rod force and flywheel
5. `shake`, with `engine_balance`: vibration
6. `valve`, with `valve_train`: passage of the mixture
7. `exhaust`, with `pipe_tuning`: length of the pipe
8. `liner`, with `pressure_vessel`: stress of the cylinder
9. `half`, with `None`: mean load on one of two main bearings, about half of the peak
10. `bearing`, with `bearing_life`: life of the main bearings

Not computed: piston rings and lubrication; carburettor or injection map; knock; thermal deformation of the head; emissions.

### `two_stage_gearbox`

Gearbox. Teeth, shaft and bearings of a stage.

Inputs:

- `power`: power, W (example: `1500`)
- `n1`: input speed (example: `[1400, "rpm"]`)
- `module`: module, m (example: `0.002`)
- `z1`: teeth of the pinion (example: `18`)
- `z2`: teeth of the wheel (example: `54`)
- `face`: face width, m (example: `0.02`)
- `shaft`: diameter of the output shaft, m (example: `0.025`)
- `C`: dynamic rating of the bearings, N (example: `14000`)

Steps:

1. `teeth`, with `gear_spur`: forces and bending
2. `pitting`, with `gear_contact`: wear of the teeth
3. `fy`, with `None`: tangential force on the shaft
4. `supports`, with `shaft_reactions`: loads on the bearings
5. `shaft`, with `shaft_torsion_bending`: stress of the shaft
6. `speed`, with `None`: output speed in rad/s
7. `life`, with `bearing_life`: life of the bearings
8. `key`, with `key_joint`: key of the wheel

Not computed: second stage: run it again with its numbers; heating of the oil; tooth corrections.

### `pump_shaft`

Shaft of a pump. Bearings, stress, critical speed and key.

Inputs:

- `torque`: torque, N m (example: `48`)
- `force`: radial force of the impeller, N (example: `900`)
- `overhang`: distance of the impeller from the near bearing, m (example: `0.08`)
- `span`: distance between the bearings, m (example: `0.2`)
- `d`: shaft diameter, m (example: `0.03`)
- `mass`: mass of the impeller, kg (example: `3`)
- `n`: speed (example: `[2900, "rpm"]`)
- `C`: dynamic rating of the bearings, N (example: `20000`)

Steps:

1. `x`, with `None`: position of the impeller
2. `f`, with `None`: downwards
3. `supports`, with `shaft_reactions`: loads on the bearings
4. `stress`, with `shaft_torsion_bending`: stress
5. `mid`, with `None`: equivalent position of the mass
6. `whirl`, with `critical_speed`: critical speed
7. `life`, with `bearing_life`: life of the loaded bearing
8. `key`, with `key_joint`: key

Not computed: overhung mass: the critical speed is approximate; seals.

### `bushing_joint`

Joint with a bushing. Pressure, wear life and contact of a pin in a bushing.

Inputs:

- `load`: load, N (example: `5000`)
- `d`: pin diameter, m (example: `0.02`)
- `L`: length of the bushing, m (example: `0.025`)
- `swing`: angle of the swing, degrees (example: `60`)
- `rate`: cycles a second (example: `0.5`)
- `wear_rate`: wear rate of the maker, mm3/(N m) (example: `1e-06`)
- `wear`: wear allowed, m (example: `0.0003`)
- `pv`: largest p v of the maker, MPa m/s (example: `0.5`)

Steps:

1. `bush`, with `bushing_wear`: pressure, speed and hours
2. `half`, with `None`: load on one side of the pin
3. `arm`, with `None`: bending of the pin
4. `pin`, with `shaft_torsion_bending`: stress of the pin
5. `shear`, with `None`: shear stress of the pin in MPa

Not computed: dirt, heat and edge loading.

### `winch`

Winch with a brake. Rope, drum, worm gear and brake.

Inputs:

- `load`: load, N (example: `10000`)
- `speed`: lifting speed, m/s (example: `0.1`)
- `rope`: rope diameter, m (example: `0.008`)
- `drum`: drum diameter, m (example: `0.2`)
- `breaking`: breaking load of the rope, N (example: `40000`)
- `z2`: teeth of the worm wheel (example: `40`)

Steps:

1. `rope`, with `rope_drum`: pull and torque
2. `n`, with `None`: speed of the worm
3. `worm`, with `worm_gear`: efficiency and self-locking
4. `t`, with `None`: torque on the motor
5. `motor`, with `None`: power of the motor in W
6. `hold`, with `None`: braking torque with a safety of 2
7. `brake`, with `brake_clutch`: force of the brake

Not computed: lifting rules and tests required by law; dynamic loads; end stops.

### `pressure_tank`

Pressure vessel. Thickness, weld and energy of a small tank.

Inputs:

- `p`: design pressure (gauge), Pa (example: `1100000.0`)
- `d`: inner diameter, m (example: `0.4`)
- `t`: thickness, m (example: `0.005`)
- `Sy`: yield strength, Pa (example: `235000000.0`)
- `volume`: volume, m3 (example: `0.1`)

Steps:

1. `shell`, with `pressure_vessel`: stress of the shell
2. `pull`, with `None`: axial force for a metre of the circular weld
3. `weld`, with `weld_fillet`: circular weld
4. `energy`, with `None`: p V in kJ, for the class of the vessel

Not computed: dished ends, nozzles and flanges; fatigue; certification: a pressure vessel follows the law (PED).

### `hydraulic_press`

20 tonne press. Cylinder, frame, accumulator and pump.

Inputs:

- `force`: force, N (example: `196000`)
- `p`: working pressure, Pa (example: `25000000.0`)
- `stroke`: stroke, m (example: `0.15`)
- `time`: time of the stroke, s (example: `10`)
- `width`: inner width of the frame, m (example: `0.8`)
- `height`: height, m (example: `1.2`)
- `inertia`: second moment of area of the beams, m4 (example: `2e-05`)
- `modulus`: section modulus, m3 (example: `0.0002`)

Steps:

1. `bore`, with `None`: bore of the cylinder in m
2. `flow`, with `None`: flow of oil in m3/s
3. `cyl`, with `pump_system`: force and speed
4. `wall`, with `pressure_vessel`: wall of the cylinder
5. `motor`, with `None`: power of the pump in W
6. `mid`, with `None`: where the cylinder pushes
7. `frame`, with `frame`: moments of the frame
8. `stress`, with `None`: bending stress in MPa: compare with the steel

Not computed: guards and two-hand control required by law; fatigue of the welds; buckling of the rod.

### `sheet_bracket`

Bent sheet bracket. Flat length, forces of the press and cost.

Inputs:

- `t`: thickness, m (example: `0.002`)
- `r`: inner radius, m (example: `0.002`)
- `flanges`: outer lengths of the flanges, m (example: `[0.04, 0.08, 0.04]`)
- `width`: width, m (example: `0.1`)
- `Rm`: tensile strength, Pa (example: `400000000.0`)
- `Re`: yield strength, Pa (example: `250000000.0`)
- `lot`: number of parts (example: `100`)
- `rate`: machine and operator for an hour (example: `55`)
- `price`: price of the sheet for a kg (example: `1.6`)

Steps:

1. `bend`, with `sheet_bend`: flat length, force, springback
2. `edge`, with `None`: perimeter to cut
3. `cut`, with `sheet_blanking`: cutting force
4. `mass`, with `None`: mass of the blank
5. `cost`, with `part_cost`: cost of a part

Not computed: strength of the bracket under its load.

### `spring_damper`

Spring and damper. Spring, vibration and fatigue.

Inputs:

- `mass`: mass on the spring, kg (example: `80`)
- `load`: static load, N (example: `785`)
- `d`: wire diameter, m (example: `0.008`)
- `D`: mean diameter of the coil, m (example: `0.06`)
- `turns`: active turns (example: `7`)
- `damping`: damping, N s/m (example: `600`)

Steps:

1. `spring`, with `spring_helical`: stiffness and stress
2. `move`, with `vibration_1dof`: frequency and damping
3. `alt`, with `None`: alternating stress with half of the load moving
4. `fatigue`, with `fatigue_life`: fatigue in shear

Not computed: buckling of the spring; coil clash.

### `chain_transmission`

Chain drive. Chain, shaft loads and life of the bearings.

Inputs:

- `power`: power, W (example: `1500`)
- `n1`: speed of the small sprocket (example: `[700, "rpm"]`)
- `z1`: teeth of the small sprocket (example: `17`)
- `z2`: teeth of the large sprocket (example: `38`)
- `pitch`: pitch, m (example: `0.0127`)
- `centre`: centre distance, m (example: `0.4`)
- `breaking`: breaking load of the chain, N (example: `18000`)
- `C`: dynamic rating of the bearings, N (example: `14000`)

Steps:

1. `chain`, with `chain_drive`: links, pull, safety
2. `pull`, with `None`: pull on the shaft
3. `supports`, with `shaft_reactions`: overhung sprocket
4. `life`, with `bearing_life`: life
5. `arm`, with `None`: torque of the shaft, N m
6. `key`, with `key_joint`: key

Not computed: lubrication and wear of the chain.

### `buck_supply`

Step-down power supply. Inductor, capacitor, transistor, tracks and heat of a buck converter.

Inputs:

- `V_in`: input voltage, V (example: `12`)
- `V_out`: output voltage, V (example: `5`)
- `I_out`: output current, A (example: `2`)
- `f`: switching frequency, Hz (example: `300000`)
- `ripple`: ripple allowed, V (example: `0.03`)
- `R_ds`: on resistance of the transistor when hot, ohm (example: `0.03`)
- `R_th`: thermal resistance junction to air, K/W (example: `50`)
- `ambient`: air temperature, C (example: `40`)

Steps:

1. `buck`, with `switching_converter`: inductor and capacitor
2. `high`, with `mosfet_losses`: high-side transistor
3. `rest`, with `None`: time of the low side
4. `low`, with `mosfet_losses`: low-side transistor
5. `eff`, with `None`: efficiency without the losses of the inductor
6. `track`, with `pcb_track`: width of the power tracks
7. `uh`, with `None`: inductor in uH
8. `value`, with `preferred_value`: inductor to buy

Not computed: loop compensation; losses of the inductor; layout and interference.

### `battery_board`

Battery-powered board. Mean current, life, pull-ups, crystal and tracks.

Inputs:

- `cycle`: states [[current A, time s], ...] (example: `[[0.08, 2], [0.012, 3], [1e-05, 595]]`)
- `capacity`: battery capacity, Ah (example: `2.6`)
- `usable`: usable share (example: `0.8`)
- `V`: supply voltage, V (example: `3.3`)
- `bus`: capacitance of the I2C bus, F (example: `1e-10`)
- `C_load`: load capacitance of the crystal, F (example: `1.25e-11`)
- `peak`: largest current, A (example: `0.5`)

Steps:

1. `use`, with `duty_cycle`: mean current and hours
2. `i2c`, with `digital_line`: limits of the pull-ups
3. `mean`, with `None`: value in the middle
4. `pull`, with `preferred_value`: resistor to buy
5. `quartz`, with `digital_line`: capacitors of the crystal
6. `track`, with `pcb_track`: supply track

Not computed: self-discharge and cold of the battery; firmware.

### `audio_preamp`

Audio preamplifier. Gain, bass cut and noise.

Inputs:

- `gain`: voltage gain (example: `10`)
- `R1`: resistor to ground, ohm (example: `1000`)
- `signal`: input signal, V rms (example: `0.05`)
- `Rs`: source resistance, ohm (example: `600`)
- `C`: input capacitor, F (example: `1e-06`)
- `R_in`: input resistor, ohm (example: `10000`)
- `e_n`: voltage noise of the amplifier, nV/sqrt(Hz) (example: `5`)

Steps:

1. `rf`, with `None`: feedback resistor
2. `stage`, with `electronics`: output voltage
3. `bass`, with `rlc_filter`: lowest frequency
4. `noise`, with `amplifier_noise`: signal to noise

Not computed: distortion; supply hum.

### `active_lowpass`

Active low-pass filter. Parts of a second-order filter, with commercial values checked.

Inputs:

- `f_cut`: cutoff, Hz (example: `1000`)
- `C`: capacitor to ground, F (example: `1e-08`)

Steps:

1. `filter`, with `active_filter`: exact values
2. `ra`, with `preferred_value`: first resistor to buy
3. `rb`, with `preferred_value`: second resistor
4. `ca`, with `preferred_value`: capacitor of the feedback
5. `check`, with `circuit_solve`: real gain at the cutoff: 0.707 is the goal

Not computed: tolerance of the parts; bandwidth of the amplifier.

### `motor_driver`

Driver of a DC motor. Current, losses, tracks and starting.

Inputs:

- `V`: supply, V (example: `24`)
- `R`: resistance of the motor, ohm (example: `0.5`)
- `k`: torque constant, N m/A (example: `0.05`)
- `load`: torque of the load, N m (example: `0.3`)
- `R_ds`: on resistance, ohm (example: `0.01`)
- `f`: PWM frequency, Hz (example: `20000`)

Steps:

1. `motor`, with `electric_machine`: speed, current, stall
2. `fet`, with `mosfet_losses`: losses in steady running
3. `start`, with `mosfet_losses`: power in the transistor at the start
4. `track`, with `pcb_track`: tracks of the motor

Not computed: energy returned when braking; limit of the current; protection from short circuit.

### `radio_868`

868 MHz radio link. Antenna, line on the board and range.

Inputs:

- `f`: frequency, Hz (example: `868000000.0`)
- `power`: transmitted power, dBm (example: `14`)
- `distance`: distance, m (example: `2000`)
- `sensitivity`: sensitivity of the receiver, dBm (example: `-120`)
- `h`: thickness of the board to the plane, m (example: `0.0002`)
- `er`: permittivity of the board (example: `4.3`)
- `R`: resistance of the antenna, ohm (example: `36`)

Steps:

1. `antenna`, with `antenna`: length and matching
2. `line`, with `track_impedance`: width of a 50 ohm line
3. `link`, with `link_budget`: margin and range in open air

Not computed: walls and hills; legal limits of power and time on air.

### `temperature_sensor`

Thermistor thermometer. Resistance, converter counts and uncertainty.

Inputs:

- `R0`: resistance at 25 C, ohm (example: `10000`)
- `B`: constant B, K (example: `3950`)
- `T`: temperature to check (example: `[60, "C"]`)
- `R_up`: fixed resistor, ohm (example: `10000`)
- `V`: supply, V (example: `3.3`)
- `bits`: bits of the converter (example: `12`)

Steps:

1. `ntc`, with `electronics`: resistance at that temperature
2. `adc`, with `None`: counts
3. `error`, with `uncertainty_budget`: uncertainty from the parts
4. `noise`, with `amplifier_noise`: thermal noise, usually negligible

Not computed: self-heating of the sensor; position of the sensor.

### `led_blinker`

LED with a 555 timer. Resistor of the LED and times of the 555.

Inputs:

- `V`: supply, V (example: `12`)
- `V_f`: voltage of the LED, V (example: `2`)
- `I`: current of the LED, A (example: `0.01`)
- `R1`: R1, ohm (example: `10000`)
- `R2`: R2, ohm (example: `68000`)
- `C`: capacitor, F (example: `1e-05`)

Steps:

1. `led`, with `electronics`: exact resistor
2. `buy`, with `preferred_value`: resistor to buy
3. `timer`, with `electronics`: frequency and duty

Not computed: nothing noted.

### `load_cell_scale`

Load-cell scale. Signal, counts and noise of a scale.

Inputs:

- `output`: rated output, mV/V (example: `2`)
- `V`: excitation, V (example: `5`)
- `capacity`: capacity, kg (example: `50`)
- `gain`: gain (example: `128`)
- `bits`: bits (example: `24`)
- `e_n`: noise of the amplifier, nV/sqrt(Hz) (example: `50`)

Steps:

1. `bridge`, with `strain_bridge`: signal and counts
2. `noise`, with `amplifier_noise`: noise at the input
3. `grams`, with `None`: noise peak to peak in grams: the real resolution

Not computed: creep and temperature of the cell; legal metrology for trade.

### `lithium_charger`

Lithium battery charger. Pack, time, converter and fuse track.

Inputs:

- `cell_V`: cell voltage, V (example: `3.7`)
- `cell_Ah`: cell capacity, Ah (example: `2.6`)
- `series`: cells in series (example: `4`)
- `parallel`: strings in parallel (example: `2`)
- `c_rate`: charging rate (example: `0.5`)
- `V_in`: supply voltage, V (example: `24`)
- `V_full`: voltage of the full pack, V (example: `16.8`)

Steps:

1. `pack`, with `battery_pack`: voltage, energy, current
2. `buck`, with `switching_converter`: inductor and capacitor
3. `p`, with `None`: charging power
4. `time`, with `charging`: time and energy from the mains
5. `track`, with `pcb_track`: tracks

Not computed: balancing and protection of the cells: mandatory; constant-voltage phase: the end is slower.

### `oven_circuit`

Circuit of an oven. Cable, breaker, voltage drop and protection.

Inputs:

- `power`: power, W (example: `3000`)
- `length`: length of the line, m (example: `25`)
- `section`: section, mm2 (example: `2.5`)
- `Iz`: ampacity from the table of the standard, A (example: `24`)
- `breaker`: rated current of the breaker, A (example: `16`)
- `ambient`: temperature, C (example: `30`)

Steps:

1. `load`, with `demand_current`: current
2. `cable`, with `overload_protection`: cable and breaker
3. `drop`, with `voltage_drop`: voltage drop
4. `fault`, with `disconnection_tn`: does the breaker open in time?

Not computed: the ampacity table is in the standard; the residual-current device.

### `earthing`

Earthing system. Resistance of the rods and coordination with the residual-current device.

Inputs:

- `resistivity`: resistivity of the ground, ohm m (example: `100`)
- `length`: length of a rod, m (example: `1.5`)
- `count`: number of rods (example: `3`)
- `spacing`: distance, m (example: `3`)
- `rcd`: rated current of the device, A (example: `0.03`)

Steps:

1. `rods`, with `earth_electrode`: resistance
2. `dry`, with `None`: in a dry season, twice the value
3. `touch`, with `None`: touch voltage in the dry season

Not computed: measure it: the number is only a forecast.

### `workshop_panel`

Panel of a workshop. Demand, main cable, short circuit and power factor.

Inputs:

- `loads`: list of loads with power, cos_phi, use, number (example: `[{"name": "lathe", "power": 5500, "cos_phi": 0.8, "use": 0.75, "number": 2}, {"name": "compressor", "power": 7500, "cos_phi": 0.85, "use": 0.8}, {"name": "lights", "power": 1200}]`)
- `diversity`: share working together (example: `0.7`)
- `length`: length of the main cable, m (example: `30`)
- `section`: section, mm2 (example: `25`)
- `transformer`: power of the transformer, VA (example: `400000`)

Steps:

1. `demand`, with `demand_current`: current and breaker
2. `drop`, with `voltage_drop`: voltage drop
3. `short`, with `short_circuit`: breaking capacity
4. `rephase`, with `power_factor_correction`: capacitors

Not computed: ampacity from the table; selectivity; certification of the panel.

### `power_factor`

Power factor correction. Capacitors and saving on the cable.

Inputs:

- `power`: active power, W (example: `50000`)
- `cos_phi`: present power factor (example: `0.7`)
- `target`: wanted power factor (example: `0.95`)
- `length`: cable, m (example: `60`)
- `section`: section, mm2 (example: `50`)

Steps:

1. `caps`, with `power_factor_correction`: size
2. `before`, with `None`: current before
3. `loss`, with `cable_losses`: losses of the cable before
4. `saved`, with `None`: losses avoided, W

Not computed: harmonics and resonance.

### `home_solar`

Home photovoltaic system. Energy, strings, cables and hourly balance.

Inputs:

- `power`: wanted power, W (example: `6000`)
- `module`: power of a module, W (example: `440`)
- `Voc`: open-circuit voltage, V (example: `49.5`)
- `Vmp`: working voltage, V (example: `41.5`)
- `latitude`: latitude (example: `45.5`)
- `tilt`: tilt, degrees (example: `30`)
- `horizontal`: light on the horizontal in a spring day, Wh/m2 (example: `4800`)
- `use`: consumption of every hour, kWh, 24 values (example: `[0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.8, 0.5, 0.4, 0.4, 0.6, 1.2, 0.6, 0.4, 0.4, 0.5, 0.8, 1.5, 1.8, 1.4, 0.9, 0.5, 0.4]`)
- `battery`: battery, kWh (example: `10`)

Steps:

1. `string`, with `pv_string`: modules in series
2. `sun`, with `solar_tilted`: light on the panels
3. `day`, with `None`: energy of a day, kWh
4. `h1`, with `None`: morning and evening hours
5. `h2`, with `None`: middle hours
6. `h3`, with `None`: hours of noon
7. `house`, with `energy_balance`: grid and self-sufficiency

Not computed: shadows; strength of the roof; rules of the grid operator.

### `car_charger`

Car charging point. Line, time and cost.

Inputs:

- `power`: power, W (example: `22000`)
- `length`: length, m (example: `40`)
- `section`: section, mm2 (example: `10`)
- `battery`: battery of the car (example: `[60, "kWh"]`)
- `price`: price of a kWh (example: `0.25`)

Steps:

1. `load`, with `demand_current`: current
2. `drop`, with `voltage_drop`: voltage drop
3. `loss`, with `cable_losses`: heat in the cable
4. `time`, with `charging`: time and cost

Not computed: protection from direct current faults; power of the contract.

### `office_lighting`

Lighting of an office. Luminaires, power and circuit.

Inputs:

- `lux`: illuminance, lux (example: `500`)
- `length`: length, m (example: `8`)
- `width`: width, m (example: `5`)
- `height`: height over the desks, m (example: `2`)
- `lumen`: lumens of a luminaire (example: `3600`)
- `watt`: power of a luminaire, W (example: `30`)

Steps:

1. `lamps`, with `lighting_lumen`: number
2. `power`, with `None`: power, W
3. `line`, with `demand_current`: current

Not computed: glare and uniformity; emergency lighting.

### `motor_start`

Starting of a motor. Current, voltage dip and run-up.

Inputs:

- `power`: power, W (example: `15000`)
- `rpm`: speed (example: `[1460, "rpm"]`)
- `inertia`: inertia, kg m2 (example: `0.8`)
- `load`: load torque over rated torque (example: `0.3`)
- `length`: cable, m (example: `50`)
- `section`: section, mm2 (example: `10`)

Steps:

1. `z`, with `None`: resistance of the cable when warm, ohm
2. `direct`, with `motor_starting`: direct on line
3. `star`, with `motor_starting`: star-delta
4. `run`, with `voltage_drop`: drop in service

Not computed: protection curve; number of starts in an hour.

### `ups`

Uninterruptible supply. Battery, time and reliability.

Inputs:

- `load`: load, W (example: `400`)
- `minutes`: time wanted, minutes (example: `15`)
- `V`: battery voltage, V (example: `48`)
- `mtbf`: MTBF of the UPS, h (example: `100000`)
- `mttr`: time to repair, h (example: `24`)

Steps:

1. `energy`, with `None`: energy of the battery in Wh, with losses and fast discharge
2. `ah`, with `None`: capacity, Ah
3. `i`, with `None`: current of the battery
4. `life`, with `duty_cycle`: check of the hours
5. `one`, with `availability`: availability of one unit
6. `two`, with `system_reliability`: two units

Not computed: ageing of the battery: change it every 3 to 5 years.

### `lightning_protection`

Lightning protection. Risk, level and earthing.

Inputs:

- `length`: length of the building, m (example: `20`)
- `width`: width, m (example: `12`)
- `height`: height, m (example: `9`)
- `Ng`: flashes for km2 a year (example: `4`)
- `location`: location factor (example: `1`)
- `rho`: resistivity of the ground, ohm m (example: `200`)

Steps:

1. `risk`, with `lightning_risk`: strikes and level
2. `earth`, with `earth_electrode`: earthing
3. `volts`, with `None`: voltage on the earthing with 100 kA, kV: why everything must be bonded

Not computed: full risk analysis of IEC 62305-2; surge arresters.

### `boiler_and_radiators`

Heating of a house. Heat needed, radiators, vessel and cost.

Inputs:

- `walls`: surfaces [[m2, U], ...] (example: `[[120, 0.3], [20, 1.4], [90, 0.35]]`)
- `volume`: volume, m3 (example: `270`)
- `outside`: design outside temperature, C (example: `-5`)
- `days`: degree days (example: `2400`)
- `supply`: supply temperature, C (example: `55`)
- `back`: return temperature, C (example: `45`)
- `water`: water in the system, m3 (example: `0.2`)
- `price`: price of a kWh of gas (example: `0.11`)

Steps:

1. `house`, with `building_heat_load`: power and energy
2. `radiators`, with `heat_emitter`: size
3. `vessel`, with `expansion_vessel`: expansion vessel
4. `cost`, with `None`: cost of a year

Not computed: hot water for the taps; balancing of the circuits.

### `heat_pump_house`

Heat pump for a house. Power, COP of the season and cost against gas.

Inputs:

- `walls`: surfaces [[m2, U], ...] (example: `[[120, 0.3], [20, 1.4], [90, 0.35]]`)
- `volume`: volume, m3 (example: `270`)
- `bins`: season [[outside C, kWh, water C], ...] (example: `[[-5, 1200, 40], [2, 5200, 37], [8, 4100, 34]]`)
- `electricity`: price of electricity (example: `0.28`)
- `gas`: price of gas (example: `0.11`)

Steps:

1. `house`, with `building_heat_load`: power on the coldest day
2. `cold`, with `heat_pump`: electric power on that day
3. `season`, with `heat_pump`: season and cost
4. `floor`, with `heat_emitter`: is a heated floor enough?

Not computed: defrosting; noise; data of the real machine.

### `office_cooling`

Air conditioning of an office. Heat to remove, air, duct and electricity.

Inputs:

- `windows`: windows [[m2, solar factor, W/m2], ...] (example: `[[12, 0.35, 450]]`)
- `walls`: surfaces [[m2, U], ...] (example: `[[60, 0.3], [12, 1.4]]`)
- `people`: people (example: `6`)
- `machines`: equipment, W (example: `900`)
- `fresh`: fresh air, m3/s (example: `0.05`)

Steps:

1. `load`, with `cooling_load`: heat
2. `air`, with `air_duct`: air and duct
3. `machine`, with `heat_pump`: electricity

Not computed: mass of the building; noise.

### `water_supply`

Water supply of a house. Peak flow, pipe and pressure left.

Inputs:

- `taps`: taps [[flow m3/s, number], ...] (example: `[[0.0001, 3], [0.0002, 1], [0.00015, 2]]`)
- `length`: length to the farthest tap, m (example: `30`)
- `lift`: height of that tap, m (example: `6`)
- `pressure`: pressure at the meter, Pa (example: `350000`)
- `D`: inner diameter, m (example: `0.02`)

Steps:

1. `peak`, with `simultaneous_demand`: flow together
2. `q`, with `None`: in m3/s
3. `pipe`, with `fluid_pipe`: friction
4. `left`, with `None`: pressure left at the tap in bar, with 30 % for the fittings
5. `hammer`, with `water_hammer`: a tap that closes fast

Not computed: rules on drinking water; hot water recirculation.

### `well_pump`

Pump of a well. Head, power, meeting point with the curve of the pump, hammer.

Inputs:

- `Q`: flow, m3/s (example: `0.001`)
- `L`: length of the pipe, m (example: `60`)
- `D`: inner diameter, m (example: `0.04`)
- `dz`: height to lift with the pressure wanted, m (example: `30`)
- `curve`: curve of the pump [[m3/s, m], ...] (example: `[[0, 48], [0.0005, 45], [0.001, 38], [0.0015, 27]]`)

Steps:

1. `pipe`, with `fluid_pipe`: friction
2. `head`, with `None`: total head, with 10 % for the fittings
3. `k`, with `None`: resistance of the pipe
4. `point`, with `operating_point`: where pump and pipe meet
5. `power`, with `pump_system`: power
6. `hammer`, with `water_hammer`: when the pump stops

Not computed: level of the water while pumping; permits for the well.

### `solar_hot_water`

Solar hot water. Light on the collectors, heat and tank.

Inputs:

- `area`: collectors, m2 (example: `4`)
- `tank`: tank, m3 (example: `0.3`)
- `latitude`: latitude (example: `45.5`)
- `tilt`: tilt, degrees (example: `40`)
- `day`: day of the year (example: `105`)
- `horizontal`: light on the horizontal, Wh/m2 a day (example: `4800`)

Steps:

1. `sun`, with `solar_tilted`: light on the plane
2. `heat`, with `solar_collector`: heat and temperature
3. `need`, with `calorimetry`: heat for four people
4. `share`, with `None`: share of the need

Not computed: losses of the tank; overheating in summer; legionella.

### `plate_exchanger`

Plate heat exchanger. Surface and check with the other method.

Inputs:

- `Q`: power, W (example: `30000`)
- `Th_in`: hot side in, C (example: `[70, "C"]`)
- `Th_out`: hot side out, C (example: `[50, "C"]`)
- `Tc_in`: cold side in, C (example: `[40, "C"]`)
- `Tc_out`: cold side out, C (example: `[60, "C"]`)
- `U`: overall coefficient, W/(m2 K) (example: `3000`)

Steps:

1. `size`, with `heat_transfer`: surface
2. `ua`, with `None`: conductance
3. `ntu`, with `None`: number of transfer units
4. `cr`, with `None`: ratio of the capacities
5. `check`, with `heat_exchanger_ntu`: effectiveness: must agree

Not computed: fouling; pressure drop.

### `rainwater`

Rainwater collection. Gutter pipe, water of a year and tank.

Inputs:

- `roof`: roof in plan, m2 (example: `150`)
- `intensity`: strong rain, mm/h (example: `120`)
- `rain`: rain of a year, mm (example: `950`)
- `inflow`: water of every month, m3 (example: `[8, 7, 9, 11, 12, 10, 7, 8, 11, 14, 14, 10]`)
- `use`: use of every month, m3 (example: `[4, 4, 5, 8, 12, 18, 20, 18, 9, 5, 4, 4]`)
- `tank`: tank, m3 (example: `15`)

Steps:

1. `pipe`, with `rain_runoff`: flow and volume
2. `tank`, with `tank_balance`: is the tank enough?

Not computed: filters and first flush; rules on the use of rainwater.

### `stove_flue`

Flue of a stove. Combustion, draught and loss.

Inputs:

- `power`: heat of the stove, W (example: `8000`)
- `lhv`: heating value of the wood, J/kg (example: `15000000.0`)
- `lam`: excess air (example: `2.0`)
- `height`: height of the flue, m (example: `6`)
- `D`: diameter, m (example: `0.15`)
- `gas`: mean temperature of the gas, C (example: `160`)

Steps:

1. `burn`, with `fuel_mixture`: air for the wood
2. `m`, with `None`: smoke, kg/s
3. `draft`, with `chimney_draft`: draught

Not computed: distance from what can burn; the installer and the rules decide: carbon monoxide kills.

### `heat_recovery_ventilation`

Ventilation with heat recovery. Air, ducts, recovery and saving.

Inputs:

- `volume`: volume of the house, m3 (example: `270`)
- `changes`: air changes an hour (example: `0.4`)
- `ntu`: size of the exchanger, NTU (example: `5`)
- `outside`: winter temperature, C (example: `0`)

Steps:

1. `q`, with `None`: air, m3/s
2. `duct`, with `air_duct`: duct and fan
3. `exchange`, with `heat_exchanger_ntu`: recovery
4. `saved`, with `None`: heat recovered, W

Not computed: noise in the bedrooms; condensate and frost.

### `turned_shaft`

Turning a pin. Speed, power, finish, tool life and cost.

Inputs:

- `D`: diameter, m (example: `0.04`)
- `Vc`: cutting speed, m/min (example: `180`)
- `f`: feed for a turn, m (example: `0.0002`)
- `ap`: depth of cut, m (example: `0.002`)
- `length`: length to turn, m (example: `0.1`)
- `passes`: passes (example: `3`)
- `lot`: parts (example: `50`)
- `rate`: cost of an hour (example: `60`)

Steps:

1. `cut`, with `cnc_machining`: power and speed
2. `fmm`, with `None`: feed in mm
3. `finish`, with `surface_finish`: roughness
4. `tool`, with `tool_life`: minutes of an edge
5. `time`, with `None`: seconds for a part
6. `cost`, with `part_cost`: cost

Not computed: bending of a long, thin part; cost of the material.

### `milled_plate`

Milling a plate. Power, tool path, deflection and cost.

Inputs:

- `d`: diameter of the cutter, m (example: `0.012`)
- `overhang`: overhang of the tool, m (example: `0.036`)
- `fz`: feed for a tooth, m (example: `6e-05`)
- `z`: teeth (example: `3`)
- `ap`: depth, m (example: `0.004`)
- `ae`: width of cut, m (example: `0.004`)
- `Vc`: cutting speed, m/min (example: `200`)
- `length`: length of the path, m (example: `2.5`)
- `kc`: specific cutting force, Pa (example: `900000000.0`)

Steps:

1. `cut`, with `cnc_machining`: power and feed
2. `bend`, with `tool_deflection`: bending of the cutter
3. `time`, with `None`: seconds for a part
4. `cost`, with `part_cost`: cost

Not computed: chatter; clamping.

### `tapped_hole`

M10 thread. Drill, speed and resistance.

Inputs:

- `size`: thread (example: `"M10"`)
- `Vc`: cutting speed, m/min (example: `25`)
- `f`: feed for a turn, m (example: `0.00015`)
- `load`: pull on the bolt, N (example: `15000`)

Steps:

1. `thread`, with `thread_geometry`: tap drill
2. `d`, with `None`: drill in m
3. `drill`, with `cnc_machining`: speed and torque
4. `bolt`, with `bolt_joint`: bolt under the pull

Not computed: length of the thread in soft metals.

### `shaft_hole_fit`

Fit of a shaft in a hole. Clearance, chance of interference and process capability.

Inputs:

- `size`: nominal size, mm (example: `30`)
- `hole_up`: upper deviation of the hole, mm (example: `0.021`)
- `hole_low`: lower deviation of the hole, mm (example: `0.0`)
- `shaft_up`: upper deviation of the shaft, mm (example: `-0.007`)
- `shaft_low`: lower deviation of the shaft, mm (example: `-0.02`)
- `mean`: mean of the measured shafts, mm (example: `29.987`)
- `sigma`: standard deviation, mm (example: `0.0018`)

Steps:

1. `fit`, with `fit_limits`: clearance
2. `lo`, with `None`: lower limit
3. `hi`, with `None`: upper limit
4. `process`, with `process_capability`: does the machine hold the tolerance?

Not computed: the deviations come from the tables of ISO 286.

### `sheet_box`

Punched and bent sheet part. Holes, flat length, forces and cost.

Inputs:

- `t`: thickness, m (example: `0.0015`)
- `flanges`: outer lengths, m (example: `[0.03, 0.1, 0.03]`)
- `width`: width, m (example: `0.15`)
- `holes`: number of holes (example: `6`)
- `hole`: diameter of a hole, m (example: `0.008`)
- `pcd`: diameter of the circle of the holes, mm (example: `60`)
- `Rm`: tensile strength, Pa (example: `360000000.0`)

Steps:

1. `circle`, with `pcd_holes`: positions of the holes
2. `bend`, with `sheet_bend`: flat length and force
3. `around`, with `None`: outer perimeter
4. `one`, with `None`: perimeter of a hole
5. `punch`, with `sheet_blanking`: force
6. `cost`, with `part_cost`: cost of the work

Not computed: holes too near the bend.

### `injection_mold`

Injection mould. Clamp, cooling, cavity and cost of a part.

Inputs:

- `area`: projected area of a part, m2 (example: `0.006`)
- `cavities`: cavities (example: `2`)
- `wall`: wall, m (example: `0.002`)
- `melt`: melt temperature (example: `[230, "C"]`)
- `mold`: mould temperature, C (example: `50`)
- `eject`: ejection temperature, C (example: `90`)
- `mass`: mass of a part, kg (example: `0.025`)
- `shrink`: shrinkage (example: `0.005`)
- `size`: main size, m (example: `0.1`)
- `price`: price of the plastic for a kg (example: `1.8`)
- `mould_cost`: cost of the mould (example: `15000`)
- `lot`: parts in all (example: `20000`)

Steps:

1. `press`, with `injection_molding`: press, cycle, cavity
2. `each`, with `None`: seconds for a part
3. `tool`, with `None`: mould for each part
4. `cost`, with `part_cost`: cost

Not computed: filling and weld lines; warping; cooling channels.

### `printed_bracket`

3D-printed bracket. Flow, time, bending and cost.

Inputs:

- `speed`: print speed, mm/s (example: `80`)
- `width`: line width, mm (example: `0.45`)
- `layer`: layer height, mm (example: `0.2`)
- `volume`: volume of plastic, cm3 (example: `30`)
- `load`: load, N (example: `20`)
- `arm`: length of the arm, m (example: `0.06`)
- `b`: width, m (example: `0.02`)
- `h`: height, m (example: `0.01`)

Steps:

1. `flow`, with `extrusion_flow`: flow of the nozzle
2. `time`, with `None`: seconds, with 40 % for moves
3. `section`, with `section_properties`: section
4. `beam`, with `beam_calc`: stress and deflection
5. `mass`, with `None`: kg of PLA
6. `cost`, with `part_cost`: cost

Not computed: between the layers the part is weaker, often by half; creep and heat.

### `diy_cnc_router`

Axis of a CNC router. Screw, motor, stiffness, guides and resolution.

Inputs:

- `mass`: moving mass, kg (example: `25`)
- `force`: cutting force, N (example: `200`)
- `lead`: lead of the screw, m (example: `0.005`)
- `root`: root diameter of the screw, m (example: `0.0135`)
- `length`: free length, m (example: `0.8`)
- `speed`: fast speed, m/s (example: `0.1`)
- `acc`: acceleration, m/s2 (example: `0.5`)
- `C_screw`: dynamic rating of the screw, N (example: `9000`)
- `C_guide`: dynamic rating of a carriage, N (example: `12000`)

Steps:

1. `push`, with `None`: largest force on the screw
2. `n`, with `None`: speed of the screw, rpm
3. `screw`, with `linear_motion`: life, torque, buckling, critical speed
4. `jl`, with `None`: inertia of the table at the screw
5. `w`, with `None`: screw speed, rad/s
6. `ta`, with `None`: time to accelerate
7. `motor`, with `motor_selection`: torque of the motor
8. `guide`, with `linear_motion`: life of the guides
9. `ks`, with `None`: axial stiffness of the screw
10. `stiff`, with `stiffness_chain`: deflection under the cut
11. `steps`, with `steps_per_mm`: resolution with a 5 mm lead

Not computed: spindle and vibration; torque of a stepper falls with the speed.

### `welded_frame`

Welded frame. Resistance of the weld, heat and preheating.

Inputs:

- `force`: force on the weld, N (example: `40000`)
- `length`: length of the weld, m (example: `0.1`)
- `throat`: throat, m (example: `0.004`)
- `t`: thickness, m (example: `0.012`)
- `steel`: composition in % (example: `{"C": 0.18, "Mn": 1.4, "Cr": 0.1}`)
- `U`: voltage, V (example: `26`)
- `I`: current, A (example: `240`)
- `v`: speed, m/s (example: `0.006`)

Steps:

1. `weld`, with `weld_fillet`: resistance
2. `heat`, with `welding_heat`: heat and preheating
3. `fatigue`, with `None`: stress in the throat in MPa: with repeated loads the limit is far lower

Not computed: distortion; fatigue class of the detail; qualification of the welder.

### `hardened_pin`

Hardened pin. Hardness from carbon, strength and depth of case.

Inputs:

- `carbon`: carbon, % (example: `0.45`)
- `HRC`: hardness wanted (example: `55`)
- `hours`: hours of carburising (for a case-hardened steel) (example: `4`)
- `load`: shear load, N (example: `20000`)
- `d`: diameter, m (example: `0.012`)

Steps:

1. `quench`, with `hardness_convert`: reachable hardness and strength
2. `s`, with `None`: seconds
3. `case`, with `solid_diffusion`: carbon at 0.5 mm
4. `shear`, with `None`: share of the shear strength used

Not computed: tempering and toughness; distortion in the bath.

### `two_axis_arm`

Two-axis robot arm. Position, torques and motor of the shoulder.

Inputs:

- `l1`: length of the first link, m (example: `0.3`)
- `l2`: length of the second link, m (example: `0.25`)
- `m1`: mass of the first link, kg (example: `2`)
- `m2`: mass of the second link with the tool, kg (example: `1.5`)
- `q`: position of the two joints, degrees (example: `[0, 0]`)
- `angle`: move of the shoulder, degrees (example: `90`)
- `time`: time of the move, s (example: `1`)
- `ratio`: ratio of the gearbox (example: `50`)

Steps:

1. `place`, with `robot_fk`: position of the hand
2. `hold`, with `robot_dynamics`: torques to stand still, arm stretched
3. `w`, with `None`: peak speed with a triangular profile
4. `half`, with `None`: half of the move
5. `j`, with `None`: inertia at the shoulder, estimate
6. `motor`, with `motor_selection`: motor

Not computed: real inertia in every position (robot_dynamics gives the matrix); vibration; safety around the robot.

### `conveyor`

Belt conveyor. Pull, motor, belt and bearings.

Inputs:

- `load`: load on the belt, kg (example: `200`)
- `speed`: speed, m/s (example: `0.5`)
- `drum`: diameter of the drum, m (example: `0.1`)
- `mu`: friction of the belt on its table (example: `0.3`)
- `slope`: slope (rise over run) (example: `0.05`)
- `C`: dynamic rating of the bearings, N (example: `9000`)

Steps:

1. `pull`, with `None`: pull, N
2. `torque`, with `None`: torque, N m
3. `w`, with `None`: speed of the drum, rad/s
4. `motor`, with `motor_selection`: motor with a 1:20 gearbox
5. `life`, with `bearing_life`: bearings: the belt pulls twice, on two bearings

Not computed: tension of the belt; guards.

### `pneumatic_gripper`

Pneumatic cylinder. Bore, air, time and compressor.

Inputs:

- `force`: force, N (example: `800`)
- `p`: pressure (gauge), Pa (example: `600000`)
- `stroke`: stroke, m (example: `0.1`)
- `cycles`: cycles a minute (example: `20`)
- `number`: cylinders (example: `4`)
- `valve`: flow of the valve, m3/s of free air (example: `0.008`)

Steps:

1. `size`, with `pneumatic_cylinder`: smallest bore
2. `mm`, with `None`: in mm: take the next commercial bore
3. `air`, with `pneumatic_cylinder`: air and time
4. `all`, with `None`: compressor, L/min, with 30 % for leaks
5. `plc`, with `plc_timing`: delay of the control

Not computed: what happens when the air fails; cushioning.

### `oven_control`

Temperature control of an oven. PID from the step response, sampling and stability.

Inputs:

- `K`: gain, C for each % of power (example: `2`)
- `L`: dead time, s (example: `30`)
- `T`: time constant, s (example: `300`)

Steps:

1. `pid`, with `control_system`: first tuning
2. `ts`, with `None`: sampling time
3. `digital`, with `discretize`: digital model
4. `warm`, with `None`: rise after a time constant for each % of power

Not computed: Ziegler-Nichols overshoots: halve the gain for a soft response; safety thermostat apart.

### `position_axis`

Position servo. Stability, speed of the answer and profile.

Inputs:

- `gain`: gain of the loop (example: `10`)
- `pole`: pole of the motor, 1/s (example: `5`)
- `travel`: travel, m (example: `0.5`)
- `v`: largest speed, m/s (example: `0.4`)
- `acc`: largest acceleration, m/s2 (example: `2`)

Steps:

1. `loop`, with `tf_analysis`: overshoot and settling
2. `bode`, with `frequency_response`: bandwidth
3. `move`, with `trajectory`: time of the move

Not computed: mechanical resonance; saturation of the drive.

### `mobile_robot`

Mobile robot. Wheels, fusion of the sensors and battery.

Inputs:

- `v`: speed, m/s (example: `0.4`)
- `omega`: turning speed, rad/s (example: `0.5`)
- `wheel`: radius of a wheel, m (example: `0.05`)
- `track`: distance between the wheels, m (example: `0.3`)
- `odometry`: position from the wheels and its deviation, m (example: `[2.05, 0.05]`)
- `lidar`: position from the lidar and its deviation, m (example: `[2.0, 0.02]`)
- `use`: power [[W, s], ...] (example: `[[25, 300], [8, 300]]`)
- `battery`: battery, Wh (example: `74`)

Steps:

1. `wheels`, with `mobile_robot`: speed of the wheels
2. `fuse`, with `sensor_fusion`: best position
3. `run`, with `duty_cycle`: hours

Not computed: mapping and obstacles.

### `vision_check`

Vision check of a part. Lens, pixels, exposure and trust in the measure.

Inputs:

- `sensor`: width of the sensor, m (example: `0.0071`)
- `pixels`: pixels across (example: `2448`)
- `distance`: distance, m (example: `0.5`)
- `field`: field to see, m (example: `0.15`)
- `detail`: smallest detail, m (example: `0.0002`)
- `speed`: speed of the part, m/s (example: `0.3`)
- `mean`: mean of the measures, mm (example: `10.01`)
- `sigma`: deviation, mm (example: `0.01`)
- `low`: lower limit, mm (example: `9.95`)
- `high`: upper limit, mm (example: `10.05`)

Steps:

1. `camera`, with `camera_view`: lens and light
2. `parts`, with `process_capability`: parts outside
3. `u`, with `None`: uncertainty of a pixel, mm
4. `accept`, with `conformity`: is the part surely good?

Not computed: lighting; calibration.

### `three_machine_cell`

Cell of three machines. Takt, OEE, availability and stock.

Inputs:

- `demand`: parts a day (example: `450`)
- `day`: working time, s (example: `27000`)
- `tasks`: times of the operations, s (example: `[25, 40, 18, 32, 12]`)
- `mtbf`: MTBF of a machine, h (example: `300`)
- `mttr`: time to repair, h (example: `3`)

Steps:

1. `line`, with `line_cycle`: stations
2. `one`, with `availability`: one machine
3. `cell`, with `system_reliability`: three in a row
4. `real`, with `None`: parts a day with the stops
5. `spares`, with `spare_parts`: spares for 1000 hours

Not computed: buffers between the machines.

### `safety_stop`

Safety stop. Probability of failure of sensor, logic and contactors, and distance.

Inputs:

- `sensor`: dangerous failures an hour of the light curtain (example: `3e-08`)
- `logic`: dangerous failures an hour of the safety PLC (example: `1e-08`)
- `mttf`: MTTFd of a contactor, years (example: `80`)
- `dc`: diagnostic coverage (example: `0.9`)
- `level`: required performance level (example: `"d"`)
- `stop`: stopping time of the machine with the delays, s (example: `0.25`)
- `C`: added distance of the standard, m (example: `0.0`)

Steps:

1. `output`, with `safety_function`: two contactors
2. `chain`, with `safety_function`: the whole function
3. `distance`, with `None`: distance of the curtain, m, with a hand at 2 m/s (ISO 13855)

Not computed: category, software and validation; risk assessment by qualified people.

### `tank_level`

Level of a tank. Pressure, scaling of the PLC, filling and buffer.

Inputs:

- `level`: level, m (example: `2.5`)
- `D`: diameter, m (example: `2`)
- `raw`: value read by the PLC (example: `13824`)
- `range`: range of the sensor, m (example: `5`)
- `inflow`: water in, m3 for each hour (example: `[5, 5, 5, 5, 5, 5]`)
- `outflow`: water out, m3 for each hour (example: `[0, 8, 10, 6, 4, 2]`)

Steps:

1. `p`, with `hydrostatics`: pressure on the sensor
2. `read`, with `plc_timing`: level from the value
3. `v`, with `None`: volume, m3
4. `buffer`, with `tank_balance`: next hours

Not computed: protection from overflow.

### `electric_bike`

Electric bicycle. Power on a climb, motor, battery, brakes.

Inputs:

- `mass`: mass with the rider, kg (example: `110`)
- `speed`: speed on the climb, m/s (example: `5`)
- `grade`: slope (example: `0.06`)
- `battery`: battery (example: `[500, "Wh"]`)
- `V`: battery voltage, V (example: `36`)
- `Kv`: motor constant, rpm/V (example: `9`)
- `R`: resistance between two phases, ohm (example: `0.12`)
- `wheel`: radius of the wheel, m (example: `0.34`)

Steps:

1. `climb`, with `road_load`: force and power
2. `rpm`, with `None`: speed of a hub motor
3. `torque`, with `None`: torque with 60 % from the motor
4. `k`, with `motor_constants`: torque constant
5. `amp`, with `None`: current of the motor
6. `motor`, with `motor_constants`: what the motor does at full voltage
7. `range`, with `ev_range`: range on the flat without pedalling
8. `brake`, with `vehicle_braking`: braking

Not computed: legal limits of power and speed; heat of the motor on a long climb.

### `kart_50cc`

Kart with a 50 cc engine. Power, top speed, chain, braking and bends.

Inputs:

- `bore`: bore, m (example: `0.039`)
- `stroke`: stroke, m (example: `0.0414`)
- `rpm`: speed of maximum power in rpm (example: `7500`)
- `mass`: mass with the driver, kg (example: `140`)
- `wheel`: radius of the driven wheel, m (example: `0.14`)
- `track`: track, m (example: `1.1`)
- `wheelbase`: wheelbase, m (example: `1.05`)
- `h`: height of the centre of gravity, m (example: `0.25`)

Steps:

1. `engine`, with `engine_power`: power
2. `top`, with `road_load`: top speed on the flat
3. `bend`, with `vehicle_cornering`: speed in a bend of 10 m
4. `brake`, with `vehicle_braking`: braking, mostly on the rear axle
5. `counter`, with `None`: speed after a first reduction of 3
6. `chain`, with `chain_drive`: chain after a first reduction of 3
7. `wheelspeed`, with `None`: road speed at that ratio, m/s: compare with the top speed

Not computed: clutch; steering geometry; race rules.

### `quadcopter`

Quadcopter. Hover, battery, motor and tracks.

Inputs:

- `mass`: mass, kg (example: `1.5`)
- `D`: propeller diameter, m (example: `0.254`)
- `battery`: battery (example: `[74, "Wh"]`)
- `V`: battery voltage, V (example: `14.8`)
- `Kv`: motor constant, rpm/V (example: `900`)
- `R`: motor resistance, ohm (example: `0.1`)
- `K_T`: thrust coefficient (example: `0.11`)
- `K_Q`: torque coefficient (example: `0.0075`)

Steps:

1. `hover`, with `multirotor_hover`: power and time
2. `n`, with `None`: speed in hover, rpm
3. `prop`, with `propeller`: torque and power of a propeller
4. `k`, with `motor_constants`: torque constant
5. `amp`, with `None`: current of a motor
6. `volt`, with `None`: share of the battery voltage used in hover: about half leaves room to climb
7. `cell`, with `battery_pack`: battery

Not computed: flight control and vibration; rules for drones.

### `motor_boat`

7 metre motor boat. Stability, power, propeller and fuel.

Inputs:

- `mass`: mass, kg (example: `1800`)
- `length`: waterline length, m (example: `6.2`)
- `beam`: waterline beam, m (example: `2.2`)
- `draft`: draught, m (example: `0.4`)
- `KG`: height of the centre of gravity, m (example: `0.8`)
- `power`: power at the shaft, W (example: `85000`)
- `rpm`: speed of the propeller (example: `[2700, "rpm"]`)
- `fuel`: fuel, kg (example: `100`)

Steps:

1. `hull`, with `hull_stability`: stability
2. `speed`, with `hull_resistance`: speed on the plane
3. `pitch`, with `propeller`: pitch of the propeller
4. `use`, with `None`: petrol, kg for each hour at full power
5. `range`, with `None`: nautical miles, with 30 % in reserve

Not computed: strength of the hull; trim; rules and certification.

### `coastal_trip`

Coastal trip. Route, time, fuel, anchoring and tide.

Inputs:

- `route`: points [[latitude, longitude], ...] (example: `[[45.46, 10.55], [45.55, 10.68], [45.7, 10.7]]`)
- `speed`: speed (example: `[18, "kn"]`)
- `fuel`: fuel for each hour, kg (example: `22`)
- `depth`: depth of the anchorage, m (example: `6`)
- `wind`: wind, m/s (example: `15`)
- `chain`: weight of the chain in water, N/m (example: `12`)

Steps:

1. `route`, with `geodesic`: distance and time
2. `fuel`, with `None`: fuel with a reserve, kg
3. `anchor`, with `anchor_chain`: chain to let out

Not computed: chart, weather, depths and safety equipment.

### `glider_wing`

Wing of a glider. Glide, stall, bending of the spar.

Inputs:

- `mass`: mass, kg (example: `350`)
- `S`: wing area, m2 (example: `11`)
- `span`: span, m (example: `15`)
- `Cd0`: parasite drag (example: `0.012`)
- `CL`: largest lift coefficient (example: `1.4`)
- `load`: load factor (example: `5.3`)
- `modulus`: section modulus of the spar at the root, m3 (example: `0.00012`)

Steps:

1. `polar`, with `flight_performance`: glide and stall
2. `root`, with `None`: bending at the root with elliptical lift, N m, weight of the wing not counted
3. `stress`, with `None`: stress of the spar in MPa
4. `va`, with `None`: manoeuvring speed, m/s

Not computed: flutter, torsion, certification.

### `trailer_axle`

Axle of a trailer. Axle, bearings and braking.

Inputs:

- `load`: load on the axle, N (example: `7000`)
- `track`: distance between the wheels, m (example: `1.4`)
- `springs`: distance of the springs from the wheels, m (example: `0.2`)
- `W`: section modulus of the axle, m3 (example: `2.2e-05`)
- `C`: dynamic rating of a bearing, N (example: `25000`)
- `speed`: speed, m/s (example: `22`)
- `wheel`: radius of the wheel, m (example: `0.28`)

Steps:

1. `f`, with `None`: load of a spring
2. `x2`, with `None`: second spring
3. `axle`, with `shaft_reactions`: bending of the axle
4. `stress`, with `None`: stress in MPa with a dynamic factor of 2.5
5. `w`, with `None`: speed of the wheel, rad/s
6. `life`, with `bearing_life`: life
7. `km`, with `None`: life in km

Not computed: approval of the vehicle; fatigue.

### `motorcycle_suspension`

Motorcycle suspension. Spring, sag, damping and bends.

Inputs:

- `mass`: mass on the wheel, kg (example: `120`)
- `travel`: static sag wanted, m (example: `0.035`)
- `ratio`: motion ratio spring/wheel (example: `0.5`)
- `zeta`: damping ratio wanted (example: `0.3`)
- `speed`: speed in the bend, m/s (example: `20`)
- `radius`: radius of the bend, m (example: `60`)

Steps:

1. `k`, with `None`: stiffness at the wheel, N/m
2. `spring`, with `None`: stiffness of the spring, N/m
3. `c`, with `None`: damping at the wheel
4. `move`, with `vibration_1dof`: frequency
5. `bend`, with `vehicle_cornering`: lean angle

Not computed: travel and bump stops; geometry of the fork.

### `model_rocket`

Model rocket. Speed, height, stability in words and parachute.

Inputs:

- `dry`: mass without propellant, kg (example: `0.12`)
- `prop`: propellant, kg (example: `0.012`)
- `thrust`: mean thrust, N (example: `6`)
- `burn`: burn time, s (example: `1.7`)
- `d`: diameter, m (example: `0.03`)
- `descent`: descent speed wanted, m/s (example: `5`)

Steps:

1. `flight`, with `rocket_flight`: height
2. `para`, with `None`: diameter of the parachute, m
3. `drift`, with `None`: drift with 5 m/s of wind, m

Not computed: centre of pressure behind the centre of gravity by at least one diameter; laws and safety distances.

### `camper_power`

Power of a camper. Consumption, battery, panels.

Inputs:

- `use`: loads [[W, h], ...] of a day (example: `[[45, 10], [20, 5], [3, 9]]`)
- `battery`: battery, Wh (example: `1280`)
- `panel`: power of the panels, W (example: `300`)
- `sun`: sun hours of the season (example: `3.5`)

Steps:

1. `day`, with `duty_cycle`: energy of a day and hours
2. `make`, with `solar_pv`: energy of the panels
3. `left`, with `None`: left over in a day, Wh (negative: it is not enough)
4. `current`, with `demand_current`: current of the 12 V line

Not computed: shade and winter; fuses near the battery.

### `local_llm_server`

Server for a local language model. Memory, speed and power supply.

Inputs:

- `params`: parameters (example: `35000000000.0`)
- `bits`: bits for a weight (example: `8`)
- `card`: memory of a card (example: `[24, "GiB"]`)
- `cards`: cards (example: `3`)
- `bandwidth`: memory bandwidth of a card (example: `[346, "GB/s"]`)
- `read`: bytes read for a token (example: `[4, "GB"]`)
- `context`: context, tokens (example: `32768`)
- `watts`: loads, W (example: `[250, 250, 250, 150]`)

Steps:

1. `memory`, with `llm_memory`: does it fit?
2. `speed`, with `llm_decode_speed`: tokens a second
3. `supply`, with `power_supply_load`: power supply
4. `cost`, with `None`: electricity of a year at full load
5. `air`, with `air_duct`: air to take the heat away

Not computed: quality of the answers.

### `storage_array`

Storage array. Space, speed, risk and backup.

Inputs:

- `level`: RAID level (example: `"6"`)
- `disks`: disks (example: `8`)
- `size`: size of a disk (example: `[16, "TB"]`)
- `iops`: operations a second of a disk (example: `150`)
- `rebuild`: rebuild speed (example: `[150, "MB/s"]`)
- `data`: data to protect (example: `[60, "TB"]`)

Steps:

1. `array`, with `raid_storage`: space, speed, risk
2. `backup`, with `backup_plan`: copy elsewhere
3. `free`, with `None`: share of the array left free

Not computed: integrity checks; same batch of disks.

### `office_network`

Office network. Subnets, addresses and speed.

Inputs:

- `network`: network (example: `"192.0.2.0/24"`)
- `hosts`: hosts of every subnet (example: `[100, 50, 10]`)
- `bandwidth`: line (example: `[1, "Gbit/s"]`)
- `size`: file to send (example: `[10, "GB"]`)
- `snr`: signal to noise of the Wi-Fi, dB (example: `25`)

Steps:

1. `plan`, with `ip_subnet`: subnets
2. `line`, with `network_delay`: transfer
3. `wifi`, with `channel_capacity`: upper limit of the Wi-Fi
4. `real`, with `None`: about half in practice, Mbit/s

Not computed: firewall; coverage.

### `backup_strategy`

Backup strategy. Space, times and chance of losing everything.

Inputs:

- `data`: data (example: `[4, "TB"]`)
- `change`: daily change (example: `0.02`)
- `rate`: speed (example: `[110, "MB/s"]`)
- `window`: night window (example: `[8, "h"]`)
- `fail`: chance that a copy is unusable (example: `0.02`)

Steps:

1. `plan`, with `backup_plan`: space and time
2. `ok`, with `None`: a copy is good
3. `safe`, with `system_reliability`: at least one of three copies is good

Not computed: try a restore.

### `web_service`

Web service. Queue, servers and availability.

Inputs:

- `rate`: requests a second (example: `2`)
- `time`: time for a request, s (example: `1.5`)
- `slots`: requests together (example: `5`)
- `mtbf`: MTBF of a server, h (example: `2000`)
- `mttr`: time to repair, h (example: `4`)

Steps:

1. `queue`, with `llm_serving_queue`: waiting
2. `one`, with `availability`: one server
3. `two`, with `system_reliability`: two servers behind a balancer

Not computed: peaks of traffic; database.

### `document_search`

Search in documents. Pieces, index and quality.

Inputs:

- `tokens`: tokens of all the documents (example: `500000`)
- `chunk`: tokens of a piece (example: `512`)
- `overlap`: overlap (example: `64`)
- `dim`: dimensions of the vectors (example: `1024`)
- `ranked`: answers in order (example: `["a", "b", "c"]`)
- `good`: right documents (example: `["a", "c"]`)

Steps:

1. `cut`, with `chunk_plan`: pieces
2. `index`, with `index_size`: memory
3. `quality`, with `retrieval_metrics`: quality on a question

Not computed: a test set of real questions.

### `lora_training`

LoRA training. Size, schedule and time.

Inputs:

- `rank`: rank (example: `16`)
- `shapes`: matrices [[rows, columns], ...] (example: `[[4096, 4096]]`)
- `copies`: how many of each (example: `72`)
- `steps`: steps (example: `2000`)
- `seconds`: seconds for a step (example: `1.2`)
- `watts`: power, W (example: `600`)

Steps:

1. `size`, with `lora_size`: parameters
2. `rate`, with `learning_rate_schedule`: learning rate
3. `hours`, with `None`: hours
4. `cost`, with `None`: electricity

Not computed: quality of the data; evaluation.

### `password_policy`

Password policy. Strength and time to break.

Inputs:

- `charset`: different characters (example: `72`)
- `length`: length (example: `14`)
- `speed`: guesses a second (example: `100000000000.0`)

Steps:

1. `key`, with `key_strength`: random password
2. `short`, with `key_strength`: the same with 8 characters
3. `gain`, with `None`: bits gained

Not computed: passwords chosen by people are far weaker; second factor.

### `server_room_cooling`

Cooling of a server room. Heat, air, machine and running cost.

Inputs:

- `heat`: power of the machines, W (example: `6000`)
- `dT`: warming of the air, K (example: `12`)
- `outside`: hot day, C (example: `34`)
- `price`: price of a kWh (example: `0.25`)

Steps:

1. `load`, with `cooling_load`: heat
2. `air`, with `air_duct`: air
3. `machine`, with `heat_pump`: electricity
4. `pue`, with `None`: all the power over that of the machines
5. `year`, with `None`: cost of a year of cooling

Not computed: a second machine for when the first stops.

### `model_comparison`

Comparison of two models. Is the difference real, and how many questions are needed?

Inputs:

- `both`: both right (example: `70`)
- `a`: only the first right (example: `15`)
- `b`: only the second right (example: `6`)
- `neither`: both wrong (example: `9`)

Steps:

1. `test`, with `compare_models`: is it chance?
2. `size`, with `sample_size`: questions to be sure with independent sets

Not computed: questions like the real use.

### `home_mortgage`

Mortgage for a home. Payment, cost and margin on the income.

Inputs:

- `price`: price of the home (example: `200000`)
- `costs`: taxes and costs of the purchase (example: `15000`)
- `loan`: loan (example: `150000`)
- `rate`: yearly rate (example: `0.035`)
- `years`: years (example: `25`)
- `income`: net income of a month (example: `2600`)

Steps:

1. `loan`, with `loan_schedule`: payment
2. `home`, with `property_return`: share of the income
3. `up`, with `None`: rate two points higher
4. `worse`, with `loan_schedule`: payment if a variable rate rises by 2 points

Not computed: insurance and bank costs; the bank decides.

### `rental_home`

Home to rent out. Yield, cash and return on the own money.

Inputs:

- `price`: price (example: `150000`)
- `costs`: purchase costs (example: `12000`)
- `rent`: rent of a year (example: `8400`)
- `yearly`: costs of a year (example: `1500`)
- `tax`: tax on the rent (example: `0.21`)
- `loan`: loan (example: `100000`)
- `rate`: rate of the loan (example: `0.035`)
- `years`: years before selling (example: `10`)
- `growth`: yearly growth of the price (example: `0.01`)

Steps:

1. `home`, with `property_return`: yields
2. `bad`, with `property_return`: with a quarter of the time empty and prices still
3. `even`, with `None`: payments of a year, to compare with the rent

Not computed: taxes change with the law and the buyer.

### `home_appraisal`

Value of a flat. Weighted area, comparables and range.

Inputs:

- `rooms`: rooms [[name, m2, weight], ...] (example: `[["flat", 82, 1], ["balcony", 9, 0.3], ["cellar", 6, 0.25]]`)
- `comparables`: sales [[price, m2, factor], ...] (example: `[[210000, 95, 1.0], [185000, 80, 0.95], [240000, 102, 0.97]]`)

Steps:

1. `area`, with `weighted_area`: commercial area
2. `market`, with `property_return`: price for a m2
3. `value`, with `None`: value
4. `low`, with `None`: low end
5. `high`, with `None`: high end

Not computed: state, floor, light, documents: they are in the factors.

### `fixed_or_variable`

Fixed or variable rate. Payments of two loans and break-even.

Inputs:

- `loan`: loan (example: `180000`)
- `fixed`: fixed rate (example: `0.033`)
- `variable`: variable rate today (example: `0.028`)
- `years`: years (example: `25`)

Steps:

1. `fixed`, with `loan_schedule`: fixed
2. `today`, with `loan_schedule`: variable, if it never moves
3. `r2`, with `None`: two points more
4. `bad`, with `loan_schedule`: variable after a rise, on the whole loan
5. `gain`, with `None`: interest saved if the rates stay still
6. `risk`, with `None`: interest lost if they rise at once

Not computed: when the rates move decides the result.

### `savings_plan`

Savings plan. Range of results and what is needed for a goal.

Inputs:

- `start`: money today (example: `10000`)
- `yearly`: money added every year (example: `3600`)
- `mean`: mean return (example: `0.05`)
- `vol`: volatility (example: `0.12`)
- `years`: years (example: `20`)
- `target`: goal in today's money (example: `100000`)
- `inflation`: inflation (example: `0.02`)

Steps:

1. `range`, with `scenario_simulation`: range
2. `more`, with `None`: a quarter more every year
3. `better`, with `scenario_simulation`: with more savings

Not computed: costs and taxes of the products.

### `investment_portfolio`

Portfolio. Risk, best mix by risk and largest loss.

Inputs:

- `weights`: shares (example: `[0.6, 0.4]`)
- `returns`: expected yearly returns (example: `[0.07, 0.03]`)
- `vol`: volatilities (example: `[0.16, 0.06]`)
- `corr`: correlations (example: `[[1, 0.1], [0.1, 1]]`)
- `value`: value (example: `50000`)

Steps:

1. `now`, with `portfolio_risk`: risk in a year
2. `least`, with `portfolio_risk`: mix with the least risk
3. `future`, with `scenario_simulation`: ten years

Not computed: crashes are larger than the normal law says; costs and taxes.

### `bond_purchase`

Purchase of a bond. Yield, sensitivity and loss if the rates rise.

Inputs:

- `face`: face value (example: `1000`)
- `coupon`: coupon rate (example: `0.03`)
- `years`: years (example: `7`)
- `price`: price (example: `970`)

Steps:

1. `bond`, with `bond`: yield
2. `y`, with `None`: rates one point higher
3. `then`, with `bond`: price after the rise
4. `loss`, with `None`: loss if sold then

Not computed: risk of the issuer; taxes.

### `new_business`

New business. Break-even, cash and value.

Inputs:

- `fixed`: fixed costs of a year (example: `60000`)
- `price`: price of a piece (example: `25`)
- `variable`: cost of a piece (example: `10`)
- `units`: pieces expected in a year (example: `5500`)
- `receipts`: receipts of every month (example: `[6000, 7000, 8500, 10000, 11500, 12500]`)
- `payments`: payments of every month (example: `[9500, 9500, 9800, 10000, 10200, 10400]`)
- `cash`: money at the start (example: `12000`)

Steps:

1. `even`, with `break_even`: pieces to break even
2. `cash`, with `company_value`: does the money run out?
3. `profit`, with `None`: profit of a year before taxes

Not computed: taxes and VAT; demand.

### `renovate_and_sell`

Renovate and sell. Works, return and margin.

Inputs:

- `price`: purchase price (example: `110000`)
- `costs`: purchase costs (example: `11000`)
- `works`: works [[name, quantity, price], ...] (example: `[["floors", 80, 55], ["bathroom", 1, 9000], ["paint", 250, 9], ["windows", 6, 650]]`)
- `sale`: sale price (example: `185000`)
- `months`: months in all (example: `10`)

Steps:

1. `works`, with `cost_estimate`: cost of the works
2. `all`, with `None`: all the costs, 4 % for the sale
3. `profit`, with `None`: profit before taxes
4. `year`, with `None`: return for a year
5. `bad`, with `None`: profit if the sale is 8 % lower and the works 10 % dearer

Not computed: taxes on the gain; time to sell.

### `company_valuation`

Value of a company. Cost of capital, value and sensitivity.

Inputs:

- `flows`: free cash flows of the next years (example: `[90000, 95000, 100000, 104000, 108000]`)
- `beta`: beta (example: `1.2`)
- `equity`: value of the equity today, estimate (example: `700000`)
- `debt`: debt (example: `300000`)
- `cash`: cash (example: `50000`)
- `growth`: growth for ever (example: `0.015`)

Steps:

1. `capital`, with `cost_of_capital`: discount rate
2. `net`, with `None`: net debt
3. `value`, with `company_value`: value
4. `w2`, with `None`: one point more
5. `low`, with `company_value`: value if the rate is one point higher

Not computed: quality of the forecast; comparables of the market.
