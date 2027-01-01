# Guided projects

197 chains of calculations, run by the tool `projects`. This page is written by
`tools/docs/projects_page.py` from the data of the package: do not edit it by hand.

The projects help and check a design. They do not replace the standards in force or a professional.

How to run one: `project_guide` with its `id` gives the inputs to ask, `project_run` with `id` and `values`
runs the steps. The examples below are only examples: use the values of your own project.

The first part is the list by trade; the second part has the details of every project: also the
formulas and the fixed values, such as the class of a steel, that are not asked. If yours are different,
run the same steps with `chain_run`.

8 projects are compared with a worked example published by others, in the
steps that it contains; it is named in their details. The others have no such comparison yet.

## Construction and surveying

| id | Project | Goal |
|---|---|---|
| [`facade_scaffold`](#facade_scaffold) | Facade scaffold | Is a post strong enough, and how many anchors are needed? |
| [`portal_frame`](#portal_frame) | Frame of a shed | Forces, resistance of the posts and beam of a portal frame. |
| [`footing`](#footing) | Isolated footing | Pressure, resistance of the soil, settlement, steel and punching of a square footing. |
| [`retaining_wall`](#retaining_wall) | Gravity retaining wall | Thrust of the soil and safety of the wall, with the drains working and blocked. |
| [`timber_floor`](#timber_floor) | Timber floor | Bending, shear, deflection, supports and vibration of the joists. |
| [`concrete_beam`](#concrete_beam) | Reinforced concrete beam | Moments, bars and stirrups of a beam on three supports, also with the load on one span only. |
| [`truss_roof`](#truss_roof) | Roof truss | Forces in the bars, buckling and bolts of a small truss. |
| [`land_survey`](#land_survey) | Survey of a plot | Closing error, area, map position and digging. |
| [`wall_insulation`](#wall_insulation) | Insulation of a wall | U-value, condensation and saving. |
| [`stairs_and_ramp`](#stairs_and_ramp) | Stairs and access ramp | Steps, slope and length. |
| [`shelter_ventilation`](#shelter_ventilation) | Ventilation of a closed shelter | Air for the people, heat, over-pressure, filters and fan of a room that is closed in an emergency. |
| [`cut_list_job`](#cut_list_job) | Cut list for a frame | How many bars and boards to buy, how to cut them, and what it costs. |
| [`steel_frame_building`](#steel_frame_building) | Small steel building | Snow, wind, beam and column of a shed with steel frames. |
| [`seismic_house`](#seismic_house) | Earthquake on a masonry house | Forces on the floors, shear and compression of the walls, pressure on the ground. |
| [`wood_stove_cabin`](#wood_stove_cabin) | Cabin with a wood stove | Heat needed, wood for the winter, flue and air. |
| [`septic_drainage`](#septic_drainage) | Rain water into the ground | Peak flow, pipe, tank or trench that lets the water soak in. |
| [`road_or_path_setting_out`](#road_or_path_setting_out) | Country road: levels, curve, earthwork | Close a levelling, stake a curve and a hump, count the earth to move. |
| [`rc_slab_house`](#rc_slab_house) | Concrete slab of a house | Moment, bars, cracks, deflection and punching of a slab. |

## Mechanical design

| id | Project | Goal |
|---|---|---|
| [`engine_50cc`](#engine_50cc) | Four-stroke 50 cc engine | From bore and stroke to power, pressure, torque, flywheel, valves and bearings. |
| [`two_stage_gearbox`](#two_stage_gearbox) | Two-stage gearbox | Two pairs of gears, intermediate shaft and its bearings. |
| [`pump_shaft`](#pump_shaft) | Shaft of a pump | Bearings, stress, critical speed and key. |
| [`bushing_joint`](#bushing_joint) | Joint with a bushing | Pressure, wear life and contact of a pin in a bushing. |
| [`winch`](#winch) | Winch with a brake | Rope, drum, worm gear and brake. |
| [`pressure_tank`](#pressure_tank) | Pressure vessel | Thickness, weld and energy of a small tank. |
| [`hydraulic_press`](#hydraulic_press) | 20 tonne press | Cylinder, rod, frame and pump. |
| [`sheet_bracket`](#sheet_bracket) | Bent sheet bracket | Flat length, forces of the press and cost. |
| [`spring_damper`](#spring_damper) | Spring and damper | Spring, vibration and fatigue. |
| [`chain_transmission`](#chain_transmission) | Chain drive | Chain, shaft loads and life of the bearings. |
| [`hydrogen_generator`](#hydrogen_generator) | Hydrogen engine generator for a house | From the loads of the house to alternator, four-stroke hydrogen engine, electrolyser, tank, ventilation and energy to give. |
| [`engine_two_stroke`](#engine_two_stroke) | Two-stroke engine with ports and tuned exhaust | From bore and stroke to ports, transfers, crankcase, expansion chamber, piston, pin, rod, crankshaft, head and cooling. |
| [`engine_four_stroke_parts`](#engine_four_stroke_parts) | Parts of a four-stroke engine | From bore, stroke and speed to piston, pin, rings, rod, crankshaft, flywheel, head and cooling. |
| [`small_generator`](#small_generator) | Small generator compared: engine, gas turbine, fuel cell | Fuel that 500 W to a few kW need with a piston engine, a microturbine and a fuel cell, and why no set can feed itself. |
| [`small_router`](#small_router) | Small milling machine for aluminium | Cutting force, stiffness of the gantry, rails, screw and motor of a small CNC machine. |
| [`printed_shaft_joint`](#printed_shaft_joint) | Printed knob, wheel or pulley on a metal shaft | Hold a shaft and a bearing in a printed part: press fit, screw on a flat, and holes to draw. |
| [`printed_water_vessel`](#printed_water_vessel) | 3D-printed container for water, outdoors | Wall and bottom of a round container, leaks, sun and movement with the temperature. |
| [`engine_first_start_check`](#engine_first_start_check) | Four-stroke engine: checks before the first start | Do the parts of the engine fit together, will it knock, does the shaft resonate, is there enough oil? |
| [`ball_screw_axis`](#ball_screw_axis) | Axis with a ball screw | Which ball screw, supports and coupling move a load along an axis, and how much does it give? |
| [`bolted_joint_vdi`](#bolted_joint_vdi) | Preloaded bolts of a flange under a changing force | Which bolts and which torque hold a flange pulled by a force that changes? |
| [`helical_gear_pair`](#helical_gear_pair) | Pair of helical gears | Do these gears carry the torque, how are they measured, and what do they ask of the bearings? |
| [`clamp_hub_drive`](#clamp_hub_drive) | Hub on a shaft without a key | Split hub, press fit or key: which one carries the torque? |
| [`flywheel_inertia`](#flywheel_inertia) | Flywheel made of simple bodies | Mass, inertia and stored energy of a wheel with rim, disc and hub, and the time to start it. |
| [`engine_hot_head`](#engine_hot_head) | Head machined from solid: hot gasket | Does the gasket hold when the head is hot? |
| [`hydraulic_load_sensing_machine`](#hydraulic_load_sensing_machine) | Oil machine with load sensing | Pump, power, heat and drilled block of a machine with several users. |
| [`hydrogen_storage_safety`](#hydrogen_storage_safety) | Hydrogen tank: steel, wall and safety valve | Which steel, how thick, and which safety valve for a small hydrogen tank? |
| [`quench_temper_shaft`](#quench_temper_shaft) | Quenched and tempered shaft | Which tempering gives the strength wanted, and how strong is the shaft? |
| [`plated_part_fit`](#plated_part_fit) | Plated shaft in its hole | Does a plated shaft still enter its hole, and how should it be turned? |
| [`glued_joint`](#glued_joint) | Glued lap joint | Does a glued overlap hold the load, and is a longer one of any use? |
| [`gas_turbine_rotor`](#gas_turbine_rotor) | Small gas turbine: cycle, blades, disc and compressor wheel | From the power wanted to the blades, the disc and the compressor wheel of a single-shaft turbine. |
| [`centrifugal_pump_wheel`](#centrifugal_pump_wheel) | Centrifugal pump from flow and head | Wheel, shaft power and suction of a pump to build or to print. |
| [`pressure_vessel_heads`](#pressure_vessel_heads) | Pressure vessel with heads and a pipe connection | Shell, dished ends, reinforcement of an opening and safety valve of an air receiver. |
| [`disc_spring_stack`](#disc_spring_stack) | Stack of disc springs that keeps a clamp tight | Springs, number in the stack and travel for a clamp that must not loosen. |
| [`printed_planetary_gearbox`](#printed_planetary_gearbox) | Printed planetary gearbox for a NEMA motor | From motor and ratio to teeth, strength at temperature, pins, bearings, shaft, key, seals, grease, heat, flange and the code of a modular series. |
| [`plastic_gear_pair`](#plastic_gear_pair) | Pair of printed gears that holds a power | Module, teeth, width and plastic for a power, a speed, a ratio, a life and a temperature. |
| [`inline_gearmotor`](#inline_gearmotor) | Helical in-line gearmotor | Motor and output on one line: two or three stages, the last two on the same centre distance. |
| [`parallel_shaft_gearmotor`](#parallel_shaft_gearmotor) | Parallel-shaft gearmotor with hollow shaft | Flat gearbox that hangs on the machine shaft with a torque arm. |
| [`bevel_helical_gearmotor`](#bevel_helical_gearmotor) | Right-angle gearmotor: bevel and cylindrical gears | Output at 90 degrees from the motor with a good efficiency. |
| [`worm_gearmotor`](#worm_gearmotor) | Worm gearmotor with a printed wheel | Right angle, large ratio, quiet, perhaps self-locking: does the plastic wheel hold and stay cool? |
| [`two_stage_planetary`](#two_stage_planetary) | Two-stage planetary gearbox | Coaxial gearbox with a large ratio and torque: two planetary stages, the second wider. |
| [`split_ring_gearbox`](#split_ring_gearbox) | Compound planetary gearbox with two rings | Ratio of 40 to 200 in one flat printed stage. |
| [`friction_variator`](#friction_variator) | Mechanical speed variator with a friction wheel | Speed changed by hand while it turns, and a gearbox behind it. |
| [`split_case_sealing`](#split_case_sealing) | Split case: gasket, screws and heat of the motor | Two printed halves that close without leaks, and a motor that does not soften them. |
| [`slotted_profile_frame`](#slotted_profile_frame) | Bench or machine frame of slotted aluminium profiles | Choose the profile of the beams, check the posts, the brackets and the feet of a bolted frame. |
| [`welded_tube_frame`](#welded_tube_frame) | Welded frame of square tube | Choose the tube of the beams and the welds of a welded frame. |
| [`printed_right_angle_series`](#printed_right_angle_series) | Series of printed right-angle gearboxes in one housing | A product line as in a catalogue: one printed housing for a NEMA motor, several ratios, single or double output shaft, every mounting position. Bought: motor, bearings, grease, a steel bar, pins. |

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
| [`stepper_overheating`](#stepper_overheating) | Stepper motor and driver that do not overheat | Do motor and driver stay cool with this current, or do they shut down and lose steps? |
| [`electronics_fan_cooling`](#electronics_fan_cooling) | Cooling a box of electronics | Heat sink, fan and temperature inside a box. |
| [`sensor_front_end`](#sensor_front_end) | From the sensor to the number | Pt100 and shunt read by a converter: resolution and errors. |
| [`lithium_battery_pack`](#lithium_battery_pack) | Lithium battery for a robot | Cells, voltage under load, running time, shunt and regulator. |
| [`mains_supply_safety`](#mains_supply_safety) | Mains side of a power supply | Filter against disturbances, leakage current and insulation distances on the board. |
| [`speaker_cabinet`](#speaker_cabinet) | Loudspeaker cabinet | Box, port, panels and crossover frequency from the data of the speaker. |
| [`audio_power_amplifier`](#audio_power_amplifier) | Audio power amplifier | Supply, heat sink and gain from the watts and the loudspeaker. |
| [`motorcycle_lean_lights`](#motorcycle_lean_lights) | Cornering lights switched by the lean of a motorcycle | A device that lights the lamp on the inside of a curve: sensors, program, 12 V supply, outputs, watertight printed box under the seat with two screws, sealed cables. Every part is bought, the box is printed. |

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
| [`home_energy_plan`](#home_energy_plan) | Energy plan of a house | Which source costs less for a house: solar, battery, cogeneration, stream, and the months without enough energy. |
| [`offgrid_solar`](#offgrid_solar) | Off-grid photovoltaic system with batteries | From the coordinates and the data sheets to strings, production, battery bank, cables and fuses. |
| [`vfd_motor_drive`](#vfd_motor_drive) | Motor with a frequency converter | Drive, braking resistor, cable and harmonics for a motor. |
| [`pv_dc_side`](#pv_dc_side) | Direct-current side of a solar plant | Strings, fuses, cables and switch between panels and inverter. |
| [`lifting_electromagnet`](#lifting_electromagnet) | Holding electromagnet | Poles, turns, wire, heat and switch-off of a magnet that holds a load. |

## Heating, cooling and water

| id | Project | Goal |
|---|---|---|
| [`boiler_and_radiators`](#boiler_and_radiators) | Heating of a house | Heat needed, radiators, vessel and cost. |
| [`heat_pump_house`](#heat_pump_house) | Heat pump for a house | Power, COP of the season and cost against gas. |
| [`office_cooling`](#office_cooling) | Air conditioning of an office | Heat to remove, air, duct and electricity. |
| [`water_supply`](#water_supply) | Water supply of a house | Peak flow, pipe and pressure left. |
| [`well_pump`](#well_pump) | Well pump | Head with the water level while pumping, working point and power. |
| [`solar_hot_water`](#solar_hot_water) | Solar hot water | Light on the collectors, heat and tank. |
| [`plate_exchanger`](#plate_exchanger) | Plate heat exchanger | Surface and check with the other method. |
| [`rainwater`](#rainwater) | Rainwater collection | Gutter pipe, water of a year and tank. |
| [`stove_flue`](#stove_flue) | Flue of a stove | Combustion, draught and loss. |
| [`heat_recovery_ventilation`](#heat_recovery_ventilation) | Ventilation with heat recovery | Air, ducts, recovery and saving. |
| [`rain_water_system`](#rain_water_system) | Rain water for a house | Tank, share of the use, pump tank and disinfection of rain water. |
| [`refrigeration_cold_room`](#refrigeration_cold_room) | Cold room | Load, refrigerant, compressor, exchangers and insulation of a small cold room. |
| [`well_and_irrigation`](#well_and_irrigation) | Well and drip irrigation | Water needed by a field, level in the well, line of drippers, pump and pressure tank. |
| [`hot_water_house`](#hot_water_house) | Hot water of a house | Store, expansion vessel, insulation of the pipe and cost with a heat pump. |
| [`floor_heating_house`](#floor_heating_house) | Heated floor of a room | Heat needed, loops, pump and heat pump. |
| [`greenhouse`](#greenhouse) | Greenhouse | Heating in winter, air in summer, fan and water. |
| [`shell_tube_cooler`](#shell_tube_cooler) | Shell-and-tube cooler | Number of tubes, shell and pressure drops to cool oil with water. |

## Workshop and manufacturing

| id | Project | Goal |
|---|---|---|
| [`turned_shaft`](#turned_shaft) | Turning a pin | Speed, power, finish, tool life and cost. |
| [`milled_plate`](#milled_plate) | Milling a plate | Power, tool path, deflection and cost. |
| [`tapped_hole`](#tapped_hole) | Threaded blind hole | Drill, depth, cutting data, screw and stripping of the thread. |
| [`shaft_hole_fit`](#shaft_hole_fit) | Fit of a shaft in a hole | Limits of ISO 286, clearance and whether the machine holds the tolerance. |
| [`sheet_box`](#sheet_box) | Punched and bent sheet part | Holes, flat length, forces and cost. |
| [`printed_bracket`](#printed_bracket) | 3D-printed bracket | Flow, time, bending and cost. |
| [`diy_cnc_router`](#diy_cnc_router) | Home-made CNC router | Screw, motor, guides and stiffness of an axis. |
| [`welded_frame`](#welded_frame) | Welded frame | Resistance of the weld, heat and preheating. |
| [`hardened_pin`](#hardened_pin) | Hardened pin | Hardness from carbon, strength and depth of case. |
| [`printed_snap_box`](#printed_snap_box) | 3D-printed box with a snap lid | Walls, snap hooks, play of the lid and screws of a printed box that opens and closes. |
| [`printed_load_bracket`](#printed_load_bracket) | 3D-printed bracket for a constant load | Is a printed bracket strong enough for years, how to orient it, and which screws? |
| [`multi_tool_base`](#multi_tool_base) | Base of a machine with exchangeable heads | One frame and three axes that print, cut with a laser and mill lightly: are the shafts, the frame, the motors and the bed enough? |
| [`exchangeable_print_head`](#exchangeable_print_head) | Exchangeable print head: mount, hot end, air, motor | A head that goes on and off a machine in the same place: size the mount, the heater, the cooling air and the motor. |
| [`crane_beam`](#crane_beam) | Lifting beam with slings | Which profile, welds and slings lift a load hung under a beam? |
| [`printer_300_cube`](#printer_300_cube) | CoreXY printer from its print volume | From a print volume to a whole CoreXY printer: is it feasible, how large, which motors, belts, bed, hot end, supply, and what does it cost? |
| [`chatter_free_milling`](#chatter_free_milling) | Milling without chatter | At which speed and depth does this end mill cut without vibrating? |
| [`vise_fixturing`](#vise_fixturing) | Holding a part in a vise | Does the vise hold the part while it is milled and drilled, without crushing it? |
| [`machined_batch_cost`](#machined_batch_cost) | Cost of a batch of machined parts | How long and how much for a batch of turned parts, tools and set-up included? |
| [`injection_mold_full`](#injection_mold_full) | Injection mould: pressure, clamping, cooling, ejection | Will the part fill, with which press, how long is the cycle, and does it come off the core? |
| [`sheet_nesting_job`](#sheet_nesting_job) | Batch of bent sheet parts | Sheets needed, laser time, bending force and cost of a batch of brackets. |
| [`inspection_plan`](#inspection_plan) | Can this gauge check this tolerance? | Is the instrument good enough for the size, and where do the limits of acceptance go? |
| [`experiment_plan`](#experiment_plan) | Plan and read an experiment | Few runs that tell which factor matters, the best settings, and what the part is worth afterwards. |
| [`small_lathe_spindle`](#small_lathe_spindle) | Spindle of a small lathe | Cut, stiffness, bearings and speed of a spindle to build. |
| [`mobile_yard_crane`](#mobile_yard_crane) | Small mobile crane or engine hoist | Does it tip, how much counterweight does it need, and does the boom hold? |
| [`printed_motion_printer`](#printed_motion_printer) | 3D printer with printed supports: round rods, ball screws, belts | Every part that moves and holds: linear bushings with their circlips, rods, printed housings checked with finite elements, belts for X and Y, ball screw for Z, motors, screws and tolerances. |
| [`injection_mold`](#injection_mold) | Injection mould | A whole mould for a plastic part: rules of the part, filling, runners and gates, air vents, press, cooling channels, plates, ejector pins, cost. |

## Automation and robotics

| id | Project | Goal |
|---|---|---|
| [`two_axis_arm`](#two_axis_arm) | Two-axis robot arm | Position, torques and motor of the shoulder. |
| [`conveyor`](#conveyor) | Belt conveyor | Pull, belt tension, motor and bearings. |
| [`pneumatic_gripper`](#pneumatic_gripper) | Pneumatic cylinder | Bore, air, time and compressor. |
| [`oven_control`](#oven_control) | Temperature control of an oven | PID from the step response, sampling and stability. |
| [`position_axis`](#position_axis) | Position servo | Stability, speed of the answer and profile. |
| [`mobile_robot`](#mobile_robot) | Mobile robot | Wheels, fusion of the sensors and battery. |
| [`vision_check`](#vision_check) | Vision check of a part | Lens, pixels, exposure and trust in the measure. |
| [`three_machine_cell`](#three_machine_cell) | Cell of three machines | Takt, OEE, availability and stock. |
| [`safety_stop`](#safety_stop) | Safety stop | Probability of failure of sensor, logic and contactors, and distance. |
| [`tank_level`](#tank_level) | Level of a tank | Pressure, scaling of the PLC, filling and buffer. |
| [`pneumatic_line_vacuum`](#pneumatic_line_vacuum) | Compressed air and suction cups | Compressor, tank and pipes for some cylinders, and time to grip with suction cups. |
| [`control_cabinet`](#control_cabinet) | Control cabinet of a machine | Breaker and cable for the loads, selectivity with the supply, and temperature inside the cabinet. |
| [`servo_axis_sizing`](#servo_axis_sizing) | Servo axis with a screw | Motor, reduction, resolution and tuning of an axis with a ball screw. |
| [`pid_loop_tuning`](#pid_loop_tuning) | PID from a step test | From a step test to the numbers of the controller, and the sampling time. |
| [`safety_function_machine`](#safety_function_machine) | Light curtain on a machine | Performance level of the stop, and the distance of the curtain. |
| [`cycloidal_joint`](#cycloidal_joint) | Joint of a robot with a cycloidal reducer | Disc, pins and contact of a cycloidal reducer, and a strain wave gear as the alternative. |
| [`industrial_network`](#industrial_network) | Network of a cell with more machines | Cycle time, cable and stop of machines on a serial bus. |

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
| [`model_rocket`](#model_rocket) | Model rocket | Height, parachute and stability. |
| [`camper_power`](#camper_power) | Power of a camper | Energy of a day, battery for the days without sun, and panels. |
| [`engine_valvetrain`](#engine_valvetrain) | Valve train of an engine | Does the valve follow the cam and does the spring last at the highest speed? |
| [`turbo_engine_boost`](#turbo_engine_boost) | Turbocharging an engine | Which boost gives the power wanted, and do injectors, head and cooling follow? |
| [`engine_start_ignition`](#engine_start_ignition) | Cold start and spark | Does the engine turn fast enough when cold, and is the spark strong enough? |
| [`light_aircraft_wing_tail`](#light_aircraft_wing_tail) | Wing and tail of a light aircraft or large model | Speeds, load on the wing, spar, tail and centre of gravity. |
| [`motorcycle_chassis`](#motorcycle_chassis) | Motorcycle or kart | Gears, suspension, braking and cornering. |
| [`motor_boat_engine_match`](#motor_boat_engine_match) | Motor boat: hull, engine, propeller | Power for a speed, propeller that lets the engine reach its speed, fuel and range. |
| [`trailer_complete`](#trailer_complete) | Small trailer | Balance, hook, axle, suspension and bearings. |
| [`rocket_engine_study`](#rocket_engine_study) | Study of a small rocket engine | Nozzle, chamber, heat and flight on paper, from data of a combustion program. |
| [`carburettor_setup`](#carburettor_setup) | Carburettor of a small engine | Venturi, main jet and air for full power, at home and in the mountains. |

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
| [`db_server_sizing`](#db_server_sizing) | Server for a database | Disk, memory, reads, power and cooling of a small database server. |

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

1. `ledger`, with `beam_calc`: bending of the ledger, tube 48.3 x 3.2 mm. Fixed: `support = "simply_supported", load = "uniform", E = 210000000000.0, I = 1.15857e-07, W = 4.797e-06`
2. `post`, with `column_resistance`: buckling with imperfections, not the ideal load. Fixed: `A = 0.0004534, I = 1.15857e-07, fy = 235000000.0, curve = "c", gamma_M1 = 1.05`
3. `wind`, with `snow_wind_load`: wind on a netted scaffold. Fixed: `mode = "wind", cp = 1.3`
4. `anchors`, with `facade_anchors`: number of anchors. Fixed: `safety = 1.5`

Not computed: eccentric couplers and ledger-post interaction; bracing; assembly plan required by law.

### `portal_frame`

Frame of a shed. Forces, resistance of the posts and beam of a portal frame.

Inputs:

- `span`: span, m (example: `8`)
- `height`: height of the posts, m (example: `4`)
- `dead`: permanent load on the beam, N/m (example: `3000`)
- `snow`: snow load on the beam, N/m (example: `6000`)
- `wind`: horizontal wind force at the eaves, N (example: `5000`)
- `area`: area of the profile, m2 (example: `0.00538`)
- `inertia`: second moment of area, m4 (example: `3.69e-05`)
- `modulus`: section modulus, m3 (example: `0.000389`)
- `fy`: yield strength of the steel, Pa (example: `275000000.0`)

Steps:

1. `loads`, with `load_combinations`: design load of the beam
2. `down`, with `math_eval`: downwards, for the frame. Formula: `-q`, q = `loads.ultimate_max`
3. `side`, with `math_eval`: design wind, together with all the snow: on the safe side. Formula: `1.5*w`, w = `wind`
4. `frame`, with `frame`: moments and axial forces. Fixed: `members = [[1, 2], [2, 3], [3, 4]], supports = [[1, 1, 1, 1], [4, 1, 1, 1]], E = 210000000000.0`
5. `beam`, with `math_eval`: bending of the beam: share of the strength used. Formula: `M/W/(f/1.05)`, M = `frame.moment_max.1`, W = `modulus`, f = `fy`
6. `force`, with `math_eval`: axial force of the most loaded post, N. Formula: `max(abs(a),abs(b))`, a = `frame.axial.0.0`, b = `frame.axial.2.0`
7. `post`, with `column_resistance`: buckling of a post free to sway. Fixed: `K = 2, curve = "b"`
8. `both`, with `math_eval`: compression and bending together in a post: keep it below 1. Formula: `n+max(a,b)/W/(f/1.05)/(1-min(0.9,N/c))`, n = `post.utilisation`, a = `frame.moment_max.0`, b = `frame.moment_max.2`, W = `modulus`, f = `fy`, N = `force`, c = `post.N_cr`

Not computed: buckling in the weak direction and lateral-torsional buckling: they need the profile and the restraints; joints and base plates; earthquake.

### `footing`

Isolated footing. Pressure, resistance of the soil, settlement, steel and punching of a square footing.

Inputs:

- `dead`: permanent vertical load, N (example: `250000`)
- `live`: variable vertical load, N (example: `100000`)
- `moment`: characteristic moment at the base, N m (example: `30000`)
- `side`: side of the square footing, m (example: `1.8`)
- `column`: side of the square column, m (example: `0.3`)
- `depth`: depth of the base, m (example: `1.0`)
- `phi`: friction angle from the geotechnical report, degrees (example: `30`)
- `gamma`: unit weight of the soil, N/m3 (example: `18000`)
- `E_oed`: oedometric modulus, Pa (example: `15000000.0`)
- `d`: effective depth of the concrete, m (example: `0.44`)
- `f_ck`: strength of the concrete f_ck, Pa (example: `25000000.0`)

Steps:

1. `loads`, with `load_combinations`: design and service loads
2. `m_design`, with `math_eval`: design moment, all taken as variable: on the safe side. Formula: `1.5*M`, M = `moment`
3. `pressure`, with `footing_pressure`: pressure and effective area
4. `soil`, with `bearing_capacity`: resistance of the soil. Fixed: `c = 0, gamma_R = 2.3`
5. `service`, with `footing_pressure`: pressure in service
6. `settle`, with `soil_settlement`: settlement
7. `arm`, with `math_eval`: moment at the face of the column, N m. Formula: `p*b*((b-a)/2)^2/2`, p = `pressure.max_pressure`, b = `side`, a = `column`
8. `steel`, with `concrete_section`: bars needed. Fixed: `f_yk = 450000000.0`
9. `v_min`, with `math_eval`: least shear strength of concrete without stirrups, Pa (EN 1992-1-1, 6.2.2). Formula: `0.035*min(2,1+sqrt(0.2/d))^1.5*sqrt(f/1e6)*1e6`, d = `d`, f = `f_ck`
10. `one_way`, with `math_eval`: shear across the footing: share of the resistance used. Formula: `p*b*max(0,(b-a)/2-d)/(v*b*d)`, p = `pressure.max_pressure`, b = `side`, a = `column`, d = `d`, v = `v_min`
11. `punch_force`, with `math_eval`: punching force outside the perimeter at 2d, N. Formula: `p*max(0,b^2-(a^2+8*a*d+4*pi*d^2))`, p = `pressure.max_pressure`, b = `side`, a = `column`, d = `d`
12. `perimeter`, with `math_eval`: perimeter at 2d from the column, m. Formula: `4*a+4*pi*d`, a = `column`, d = `d`
13. `punch_far`, with `math_eval`: punching at 2d: share of the resistance used. Formula: `F/(u*d*v)`, F = `punch_force`, u = `perimeter`, d = `d`, v = `v_min`
14. `punch_near`, with `math_eval`: punching at d, where the concrete resists twice as much: share used. Formula: `p*max(0,b^2-(a^2+4*a*d+pi*d^2))/((4*a+2*pi*d)*d*2*v)`, p = `pressure.max_pressure`, b = `side`, a = `column`, d = `d`, v = `v_min`

Not computed: punching with a large moment: the stress is not even; earthquake; weight of the footing if not in the loads.

Checked against a published example: [Mosley, Bungey and Hulse, Reinforced Concrete Design to Eurocode 2, p. 300, quoted by SkyCiv](https://skyciv.com/docs/skyciv-foundation/isolated-footings/verification-2/en-1992-verification-1/).

### `retaining_wall`

Gravity retaining wall. Thrust of the soil and safety of the wall, with the drains working and blocked.

Inputs:

- `height`: height of the soil, m (example: `3`)
- `phi`: friction angle, degrees (example: `30`)
- `gamma`: unit weight of the soil, N/m3 (example: `18000`)
- `gamma_sat`: unit weight of the soil full of water, N/m3 (example: `20000`)
- `surcharge`: load on the soil behind, Pa (example: `5000`)
- `wall_weight`: weight of the wall for a metre, N/m (example: `80000`)
- `wall_arm`: distance of its centre from the toe, m (example: `1.2`)
- `base`: width of the base, m (example: `2.2`)
- `mu`: friction under the base (example: `0.55`)
- `q_allow`: allowed pressure of the soil, Pa (example: `200000`)

Steps:

1. `thrust`, with `earth_pressure`: thrust of the soil, dry
2. `wall`, with `retaining_wall`: overturning, sliding, pressure
3. `water`, with `earth_pressure`: thrust with the drains blocked and water up to the top. Fixed: `water_depth = 0`
4. `slide_wet`, with `math_eval`: safety against sliding with the drains blocked: below 1 the wall moves. Formula: `mu*W/T`, mu = `mu`, W = `wall_weight`, T = `water.total_force`
5. `turn_wet`, with `math_eval`: safety against overturning with the drains blocked. Formula: `W*x/(T*a)`, W = `wall_weight`, x = `wall_arm`, T = `water.total_force`, a = `water.arm`

Not computed: water pressure under the base, which makes it worse; earthquake; global stability.

### `timber_floor`

Timber floor. Bending, shear, deflection, supports and vibration of the joists.

Inputs:

- `span`: span, m (example: `4`)
- `spacing`: distance between joists, m (example: `0.6`)
- `dead`: permanent load, N/m2 (example: `1500`)
- `live`: live load, N/m2 (example: `2000`)
- `b`: width of a joist, m (example: `0.12`)
- `h`: height of a joist, m (example: `0.24`)
- `bearing`: length of the support of a joist, m (example: `0.08`)
- `width`: width of the room, across the joists, m (example: `4`)
- `deck_t`: thickness of the boards, m (example: `0.022`)
- `deck_E`: elastic modulus of the boards along the room width, Pa (example: `4900000000.0`)
- `f_mk`: bending strength, Pa (C24: 24e6) (example: `24000000.0`)
- `E`: mean elastic modulus of the joists, Pa (C24: 11e9) (example: `11000000000.0`)
- `k_def`: creep factor: 0.6 indoors, 0.8 under a roof (example: `0.6`)

Steps:

1. `area`, with `load_combinations`: loads for a square metre
2. `design`, with `math_eval`: design load of a joist, N/m. Formula: `q*s`, q = `area.ultimate_max`, s = `spacing`
3. `service`, with `math_eval`: service load of a joist, N/m. Formula: `q*s`, q = `area.characteristic`, s = `spacing`
4. `joist`, with `timber_beam`: bending, shear and deflection. Fixed: `f_vk = 4000000.0, k_mod = 0.8`
5. `support`, with `math_eval`: crushing at the supports, f_c90 of 2.5 MPa: share used. Formula: `q*L/2/(b*l)/(0.8*2.5e6/1.3)`, q = `design`, L = `span`, b = `b`, l = `bearing`
6. `stiff`, with `math_eval`: stiffness of a joist, N m2. Formula: `E*b*h^3/12`, E = `E`, b = `b`, h = `h`
7. `deck`, with `math_eval`: stiffness of the boards for a metre, N m2/m. Formula: `E*t^3/12`, E = `deck_E`, t = `deck_t`
8. `f1`, with `math_eval`: natural frequency, Hz: below 8 Hz a special study is needed. Formula: `pi/(2*L^2)*sqrt(EI/s/(g/9.81))`, L = `span`, EI = `stiff`, s = `spacing`, g = `dead`
9. `beta`, with `math_eval`: how much the boards share a load. Formula: `EI/s/D*(s/L)^4`, EI = `stiff`, s = `spacing`, D = `deck`, L = `span`
10. `w1`, with `math_eval`: deflection under one person (1 kN), mm: 1.5 mm or less is a usual limit. Formula: `(-4.7*min(b,0.3)^2+2.9*min(b,0.3)+0.4+0.2*max(0,b-0.3))*1000*L^3/(48*EI)*1000`, b = `beta`, L = `span`, EI = `stiff`
11. `modes`, with `math_eval`: modes below 40 Hz. Formula: `(max(0,(40/f)^2-1)*(B/L)^4*EI/s/D)^0.25`, f = `f1`, B = `width`, L = `span`, EI = `stiff`, s = `spacing`, D = `deck`
12. `v`, with `math_eval`: speed after a blow, m/(N s2). Formula: `4*(0.4+0.6*n)/(g/9.81*B*L+200)`, n = `modes`, g = `dead`, B = `width`, L = `span`
13. `v_max`, with `math_eval`: largest speed allowed, with 1 % of damping and b = 100. Formula: `100^(f*0.01-1)`, f = `f1`

Not computed: fire; partitions and concentrated loads; national limits for vibration.

Checked against a published example: [Swedish Wood, Design of timber structures, volume 3, example 7.2](https://www.svenskttra.se/siteassets/5-publikationer/pdfer/sw-design-of-timber-structures-vol3-2022.pdf).

### `concrete_beam`

Reinforced concrete beam. Moments, bars and stirrups of a beam on three supports, also with the load on one span only.

Inputs:

- `span_1`: first span, m (example: `4`)
- `span_2`: second span, m (example: `5`)
- `dead`: permanent load, N/m (example: `15000`)
- `live`: variable load, N/m (example: `10000`)
- `b`: width, m (example: `0.3`)
- `h`: height, m (example: `0.5`)
- `d`: effective depth, m (example: `0.45`)
- `f_ck`: strength of the concrete f_ck, Pa (example: `25000000.0`)
- `f_yk`: strength of the steel f_yk, Pa (example: `450000000.0`)

Steps:

1. `loads`, with `load_combinations`: largest and smallest design load
2. `both`, with `continuous_beam`: load on both spans. Fixed: `EI = 10000000.0, left = "pinned", right = "pinned"`
3. `first`, with `continuous_beam`: load on the first span only. Fixed: `EI = 10000000.0, left = "pinned", right = "pinned"`
4. `second`, with `continuous_beam`: load on the second span only. Fixed: `EI = 10000000.0, left = "pinned", right = "pinned"`
5. `top`, with `math_eval`: largest moment over the middle support: bars at the top. Formula: `abs(M)`, M = `both.M_supports.1`
6. `bottom`, with `math_eval`: largest moment in the spans: bars at the bottom. Formula: `max(a,b)`, a = `first.M_span_max.0`, b = `second.M_span_max.1`
7. `shear`, with `math_eval`: largest shear, beside the middle support, N. Formula: `max(q*a-r,q*b-s)`, q = `loads.ultimate_max`, a = `span_1`, b = `span_2`, r = `both.reactions.0`, s = `both.reactions.2`
8. `bars_top`, with `concrete_section`: steel at the top
9. `bars_bottom`, with `concrete_section`: steel at the bottom
10. `check`, with `concrete_section`: is concrete alone enough for the shear?
11. `stirrups`, with `math_eval`: area of the stirrups for a metre of beam, mm2/m, counting all the legs. Formula: `max(V/(0.9*d*2.5*f/1.15),0.08*sqrt(c/1e6)*1e6/f*b)*1e6`, V = `shear`, d = `d`, f = `f_yk`, c = `f_ck`, b = `b`
12. `strut`, with `math_eval`: compressed concrete: share used; above 1 the beam is too small. Formula: `V/(b*0.9*d)/(0.6*(1-c/250e6)*c/1.5/2.9)`, V = `shear`, b = `b`, d = `d`, c = `f_ck`

Not computed: cracks and deflection; anchorage and spacing of the bars; national reduction of the strength of concrete (0.85).

Checked against a published example: [The Concrete Centre, shear to Eurocode 2 (stirrups and strut limit)](https://www.concretecentre.com/Codes/Eurocode-2/Shear.aspx).

### `truss_roof`

Roof truss. Forces in the bars, buckling and bolts of a small truss.

Inputs:

- `span`: span, m (example: `4`)
- `rise`: height, m (example: `1.5`)
- `load`: design load at the ridge, N (example: `20000`)
- `area`: area of a bar, m2 (example: `0.0005`)
- `inertia`: least second moment of area, m4 (example: `8e-08`)

Steps:

1. `mid`, with `math_eval`: position of the ridge. Formula: `L/2`, L = `span`
2. `down`, with `math_eval`: downwards. Formula: `-F`, F = `load`
3. `truss`, with `truss`: axial forces. Fixed: `members = [[1, 2], [2, 3], [1, 3]], supports = [[1, 1, 1], [2, 0, 1]], E = 210000000000.0`
4. `rafter`, with `column_resistance`: buckling of the rafter. Fixed: `fy = 235000000.0, curve = "c"`
5. `force`, with `math_eval`: force to carry in the joint. Formula: `abs(F)`, F = `truss.forces.1`
6. `bolt`, with `bolt_joint`: one bolt in shear. Fixed: `size = "M12", grade = "8.8"`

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
3. `dig`, with `earthwork`: cut and fill. Fixed: `truck_volume = 15`

Not computed: datum of the land registry.

### `wall_insulation`

Insulation of a wall. U-value, condensation and saving.

Inputs:

- `insulation`: thickness of the insulation, m (example: `0.12`)
- `area`: area of the wall, m2 (example: `100`)
- `days`: degree days of the place (example: `2400`)
- `price`: price of a kWh of heat (example: `0.11`)

Steps:

1. `before`, with `u_value`: wall as it is. Fixed: `layers = [[0.015, 0.7], [0.25, 0.3], [0.015, 0.9]], inside = 20, outside = -5`
2. `after`, with `u_value`: insulated wall. Fixed: `inside = 20, outside = -5`
3. `damp`, with `glaser_condensation`: water inside the wall. Fixed: `inside = 20, outside = 0, inside_rh = 0.6, outside_rh = 0.8`
4. `saving`, with `math_eval`: money saved in a year. Formula: `(a-b)*A*d*24/1000*p`, a = `before.u`, b = `after.u`, A = `area`, d = `days`, p = `price`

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

1. `mixture`, with `fuel_mixture`: air for the petrol. Fixed: `C = 8, H = 15, lambda = 0.95`
2. `power`, with `engine_power`: power, torque, consumption. Fixed: `volumetric_efficiency = 0.8, brake_efficiency = 0.24`
3. `gas`, with `cylinder_pressure`: pressure degree by degree. Fixed: `p_intake = 80000.0, points = 120`
4. `crank`, with `crank_torque`: torque, rod force and flywheel
5. `shake`, with `engine_balance`: vibration. Fixed: `balance_share = 0.5`
6. `valve`, with `valve_train`: passage of the mixture. Fixed: `open_btdc = 10, close_abdc = 40, exhaust_close_atdc = 10`
7. `exhaust`, with `pipe_tuning`: length of the pipe. Fixed: `kind = "exhaust", exhaust_open_deg = 50`
8. `liner`, with `pressure_vessel`: stress of the cylinder. Fixed: `shape = "cylinder", ends = "open", t = 0.004`
9. `half`, with `math_eval`: mean load on one of two main bearings, about half of the peak. Formula: `F/2*0.5`, F = `crank.max_rod_force`
10. `bearing`, with `bearing_life`: life of the main bearings. Fixed: `type = "ball"`

Not computed: piston rings and lubrication; carburettor: guided project carburettor_setup; injection map; knock; thermal deformation of the head; emissions.

### `two_stage_gearbox`

Two-stage gearbox. Two pairs of gears, intermediate shaft and its bearings.

Inputs:

- `power`: power, W (example: `1500`)
- `n1`: speed of the input, rad/s or [value, "rpm"] (example: `[1400, "rpm"]`)
- `m1`: module of the first pair, m (example: `0.002`)
- `z1`: teeth of the first pinion (example: `18`)
- `z2`: teeth of the first wheel (example: `54`)
- `b1`: face width of the first pair, m (example: `0.02`)
- `m2`: module of the second pair, m (example: `0.0025`)
- `z3`: teeth of the second pinion (example: `18`)
- `z4`: teeth of the second wheel (example: `54`)
- `b2`: face width of the second pair, m (example: `0.03`)
- `x1`: distance of the first wheel from the left bearing, m (example: `0.03`)
- `x2`: distance of the second pinion from the left bearing, m (example: `0.08`)
- `L`: distance between the bearings, m (example: `0.11`)
- `shaft`: diameter of the intermediate shaft, m (example: `0.025`)
- `C`: dynamic rating of its bearings, N (example: `14000`)
- `key`: key: width, height, length, m (example: `[0.008, 0.007, 0.03]`)

Steps:

1. `first`, with `gear_spur`: first pair. Fixed: `Y = 0.3`
2. `n2`, with `math_eval`: speed of the intermediate shaft, rad/s. Formula: `n*pi/30`, n = `first.n2_rpm`
3. `second`, with `gear_spur`: second pair, with more torque. Fixed: `Y = 0.3`
4. `wear_1`, with `gear_contact`: wear of the first pair. Fixed: `load_factor = 1.5, sigma_allow = 1100000000.0`
5. `wear_2`, with `gear_contact`: wear of the second pair, usually the hardest. Fixed: `load_factor = 1.5, sigma_allow = 1100000000.0`
6. `back`, with `math_eval`: the two tangential forces are opposite on the intermediate shaft. Formula: `-F`, F = `first.Ft`
7. `supports`, with `shaft_reactions`: loads on the bearings, input and output shaft in line. Fixed: `support_a = 0`
8. `shaft`, with `shaft_torsion_bending`: stress of the intermediate shaft. Fixed: `sigma_allow = 120000000.0`
9. `worst`, with `math_eval`: load on the most loaded bearing, N. Formula: `max(a,b)`, a = `supports.reaction_a`, b = `supports.reaction_b`
10. `life`, with `bearing_life`: life of that bearing. Fixed: `type = "ball"`
11. `key`, with `key_joint`: key of a gear. Fixed: `p_allow = 100000000.0`

Not computed: fatigue and deflection of the shaft at the shoulders and keyways; input and output shaft: only their gears are here; heating of the oil; tooth corrections.

Checked against a published example: [Shigley's Mechanical Engineering Design, chapter 18, power transmission case study](https://highered.mheducation.com/sites/dl/free/0073398209/1036702/Chapter18.pdf).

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

1. `x`, with `math_eval`: position of the impeller. Formula: `a+b`, a = `span`, b = `overhang`
2. `f`, with `math_eval`: downwards. Formula: `-F`, F = `force`
3. `supports`, with `shaft_reactions`: loads on the bearings. Fixed: `support_a = 0`
4. `stress`, with `shaft_torsion_bending`: stress. Fixed: `sigma_allow = 80000000.0`
5. `mid`, with `math_eval`: equivalent position of the mass. Formula: `L/2`, L = `span`
6. `whirl`, with `critical_speed`: critical speed
7. `life`, with `bearing_life`: life of the loaded bearing. Fixed: `type = "ball"`
8. `key`, with `key_joint`: key. Fixed: `b = 0.008, h = 0.007, l = 0.04, p_allow = 100000000.0`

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

1. `bush`, with `bushing_wear`: pressure, speed and hours. Fixed: `mu = 0.12`
2. `half`, with `math_eval`: load on one side of the pin. Formula: `F/2`, F = `load`
3. `arm`, with `math_eval`: bending of the pin. Formula: `F*L/8`, F = `load`, L = `L`
4. `pin`, with `shaft_torsion_bending`: stress of the pin. Fixed: `T = 0.001, sigma_allow = 150000000.0`
5. `shear`, with `math_eval`: shear stress of the pin in MPa. Formula: `4*F/(3*pi*d^2/4)/1e6`, F = `half`, d = `d`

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

1. `rope`, with `rope_drum`: pull and torque. Fixed: `parts = 2`
2. `n`, with `math_eval`: speed of the worm. Formula: `n*z`, n = `rope.drum_rpm`, z = `z2`
3. `worm`, with `worm_gear`: efficiency and self-locking. Fixed: `m = 0.006, z1 = 1, d1 = 0.05, mu = 0.06, T1 = 1`
4. `t`, with `math_eval`: torque on the motor. Formula: `T/(z*e)`, T = `rope.drum_torque`, z = `z2`, e = `worm.efficiency`
5. `motor`, with `math_eval`: power of the motor in W. Formula: `T*n*pi/30`, T = `t`, n = `n`
6. `hold`, with `math_eval`: braking torque with a safety of 2. Formula: `2*T/z`, T = `rope.drum_torque`, z = `z2`
7. `brake`, with `brake_clutch`: force of the brake. Fixed: `kind = "disc", mu = 0.35, r_o = 0.06, r_i = 0.04`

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

1. `shell`, with `pressure_vessel`: stress of the shell. Fixed: `shape = "cylinder", ends = "closed"`
2. `pull`, with `math_eval`: axial force for a metre of the circular weld. Formula: `p*d/4`, p = `p`, d = `d`
3. `weld`, with `weld_fillet`: circular weld. Fixed: `a = 0.004, steel = "S235", L = 1`
4. `energy`, with `math_eval`: p V in kJ, for the class of the vessel. Formula: `p*V/1000`, p = `p`, V = `volume`

Not computed: dished ends and openings: guided project pressure_vessel_heads; flanges: flange_bolts; fatigue; certification: a pressure vessel follows the law (PED).

### `hydraulic_press`

20 tonne press. Cylinder, rod, frame and pump.

Inputs:

- `force`: force, N (example: `196000`)
- `p`: pressure, Pa (example: `25000000.0`)
- `stroke`: stroke, m (example: `0.15`)
- `time`: time of the stroke, s (example: `10`)
- `rod`: diameter of the rod, m (example: `0.056`)
- `wall`: thickness of the cylinder, m (example: `0.015`)
- `width`: width of the frame, m (example: `0.8`)
- `height`: height of the frame, m (example: `1.2`)
- `inertia`: second moment of area of the frame, m4 (steel_profile gives it) (example: `2e-05`)
- `modulus`: section modulus of the frame, m3 (steel_profile gives it) (example: `0.0002`)

Steps:

1. `bore`, with `math_eval`: bore of the cylinder in m. Formula: `sqrt(4*F/(pi*p))`, F = `force`, p = `p`
2. `flow`, with `math_eval`: flow of oil in m3/s. Formula: `F/p*s/t`, F = `force`, p = `p`, s = `stroke`, t = `time`
3. `cyl`, with `pump_system`: force and speed. Fixed: `mode = "cylinder"`
4. `wall`, with `pressure_vessel`: wall of the cylinder. Fixed: `shape = "cylinder", ends = "open", Sy = 355000000.0`
5. `section`, with `math_eval`: area of the rod, m2. Formula: `pi*d^2/4`, d = `rod`
6. `i_rod`, with `math_eval`: second moment of area of the rod, m4. Formula: `pi*d^4/64`, d = `rod`
7. `rod`, with `column_resistance`: buckling of the rod all out, with its end free to move. Fixed: `K = 2, fy = 355000000.0, curve = "c"`
8. `motor`, with `math_eval`: power of the pump in W. Formula: `p*Q/0.85`, p = `p`, Q = `flow`
9. `mid`, with `math_eval`: where the cylinder pushes. Formula: `L/2`, L = `width`
10. `frame`, with `frame`: moments of the frame. Fixed: `members = [[1, 2], [2, 3], [3, 4], [4, 5]], supports = [[1, 1, 1, 1], [5, 1, 1, 1]], E = 210000000000.0, A = 0.004`
11. `stress`, with `math_eval`: bending stress in MPa: compare with the steel. Formula: `M/W/1e6`, M = `frame.moment_max.1`, W = `modulus`

Not computed: guards and two-hand control required by law; fatigue of the welds; side loads on the rod.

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

1. `bend`, with `sheet_bend`: flat length, force, springback. Fixed: `angle_deg = 90`
2. `edge`, with `math_eval`: perimeter to cut. Formula: `2*(a+b)`, a = `bend.flat_length`, b = `width`
3. `cut`, with `sheet_blanking`: cutting force
4. `mass`, with `math_eval`: mass of the blank. Formula: `a*b*t*7850`, a = `bend.flat_length`, b = `width`, t = `t`
5. `cost`, with `part_cost`: cost of a part. Fixed: `cycle_time = 90, setup_time = [45, "min"], scrap_rate = 0.03`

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

1. `spring`, with `spring_helical`: stiffness and stress. Fixed: `G = 79000000000.0`
2. `move`, with `vibration_1dof`: frequency and damping
3. `alt`, with `math_eval`: alternating stress with half of the load moving. Formula: `t*0.5`, t = `spring.tau_wahl`
4. `fatigue`, with `fatigue_life`: fatigue in shear. Fixed: `mode = "mean_stress", Se = 310000000.0, Sut = 1000000000.0, Sy = 700000000.0`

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

1. `chain`, with `chain_drive`: links, pull, safety. Fixed: `service_factor = 1.3`
2. `pull`, with `math_eval`: pull on the shaft. Formula: `-F`, F = `chain.pull`
3. `supports`, with `shaft_reactions`: overhung sprocket. Fixed: `support_a = 0, support_b = 0.1`
4. `life`, with `bearing_life`: life. Fixed: `type = "ball"`
5. `arm`, with `math_eval`: torque of the shaft, N m. Formula: `P*d/(2*v)`, P = `power`, d = `chain.d1`, v = `chain.speed`
6. `key`, with `key_joint`: key. Fixed: `d = 0.02, b = 0.006, h = 0.006, l = 0.025, p_allow = 100000000.0`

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

1. `buck`, with `switching_converter`: inductor and capacitor. Fixed: `type = "buck"`
2. `high`, with `mosfet_losses`: high-side transistor. Fixed: `t_rise = 1e-08, t_fall = 1e-08, Q_g = 1e-08, V_gate = 5`
3. `rest`, with `math_eval`: time of the low side. Formula: `1-D`, D = `buck.duty`
4. `low`, with `mosfet_losses`: low-side transistor
5. `eff`, with `math_eval`: efficiency without the losses of the inductor. Formula: `V*I/(V*I+a+b)`, V = `V_out`, I = `I_out`, a = `high.total`, b = `low.total`
6. `track`, with `pcb_track`: width of the power tracks. Fixed: `dT = 10`
7. `uh`, with `math_eval`: inductor in uH. Formula: `L*1e6`, L = `buck.inductance`
8. `value`, with `preferred_value`: inductor to buy. Fixed: `series = "E12"`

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
2. `i2c`, with `digital_line`: limits of the pull-ups. Fixed: `mode = "i2c_pullup", rise_time = 3e-07`
3. `mean`, with `math_eval`: value in the middle. Formula: `sqrt(a*b)`, a = `i2c.r_min`, b = `i2c.r_max`
4. `pull`, with `preferred_value`: resistor to buy. Fixed: `series = "E12"`
5. `quartz`, with `digital_line`: capacitors of the crystal. Fixed: `mode = "crystal", stray_capacitance = 4e-12`
6. `track`, with `pcb_track`: supply track. Fixed: `dT = 5`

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

1. `rf`, with `math_eval`: feedback resistor. Formula: `(g-1)*r`, g = `gain`, r = `R1`
2. `stage`, with `electronics`: output voltage. Fixed: `mode = "opamp", config = "non_inverting"`
3. `bass`, with `rlc_filter`: lowest frequency. Fixed: `type = "rc_highpass"`
4. `noise`, with `amplifier_noise`: signal to noise. Fixed: `i_n = 0.5, bandwidth = 20000`

Not computed: distortion; supply hum.

### `active_lowpass`

Active low-pass filter. Parts of a second-order filter, with commercial values checked.

Inputs:

- `f_cut`: cutoff, Hz (example: `1000`)
- `C`: capacitor to ground, F (example: `1e-08`)

Steps:

1. `filter`, with `active_filter`: exact values
2. `ra`, with `preferred_value`: first resistor to buy. Fixed: `series = "E24"`
3. `rb`, with `preferred_value`: second resistor. Fixed: `series = "E24"`
4. `ca`, with `preferred_value`: capacitor of the feedback. Fixed: `series = "E24"`
5. `check`, with `circuit_solve`: real gain at the cutoff: 0.707 is the goal. Fixed: `outputs = ["out"]`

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

1. `motor`, with `electric_machine`: speed, current, stall. Fixed: `mode = "dc_motor"`
2. `fet`, with `mosfet_losses`: losses in steady running. Fixed: `t_rise = 5e-08, t_fall = 5e-08, R_th = 50, ambient = 40`
3. `start`, with `mosfet_losses`: power in the transistor at the start
4. `track`, with `pcb_track`: tracks of the motor. Fixed: `dT = 20, length = 0.05`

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

1. `antenna`, with `antenna`: length and matching. Fixed: `X = 0`
2. `line`, with `track_impedance`: width of a 50 ohm line. Fixed: `Z0 = 50, thickness = 3.5e-05`
3. `link`, with `link_budget`: margin and range in open air. Fixed: `tx_gain_dbi = 0, rx_gain_dbi = 0, losses_db = 3`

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

1. `ntc`, with `electronics`: resistance at that temperature. Fixed: `mode = "thermistor", model = "beta", T0 = [25, "C"]`
2. `adc`, with `math_eval`: counts. Formula: `V*r/(r+u)/V*2^n`, V = `V`, r = `ntc.R`, u = `R_up`, n = `bits`
3. `error`, with `uncertainty_budget`: uncertainty from the parts. Fixed: `expression = "r/(r+u)"`
4. `source`, with `math_eval`: resistance seen by the converter, ohm. Formula: `r*u/(r+u)`, r = `ntc.R`, u = `R_up`
5. `noise`, with `amplifier_noise`: thermal noise, usually negligible. Fixed: `bandwidth = 100`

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

1. `led`, with `electronics`: exact resistor. Fixed: `mode = "led_resistor"`
2. `buy`, with `preferred_value`: resistor to buy. Fixed: `series = "E12"`
3. `timer`, with `electronics`: frequency and duty. Fixed: `mode = "timer_555", circuit = "astable"`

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
2. `noise`, with `amplifier_noise`: noise at the input. Fixed: `R_source = 1000, bandwidth = 10`
3. `grams`, with `math_eval`: noise peak to peak in grams: the real resolution. Formula: `6.6*n/v*m*1000`, n = `noise.input_noise`, v = `bridge.output`, m = `capacity`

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
2. `buck`, with `switching_converter`: inductor and capacitor. Fixed: `type = "buck", f = 300000, ripple_voltage = 0.05`
3. `p`, with `math_eval`: charging power. Formula: `V*I`, V = `pack.pack_voltage`, I = `pack.current`
4. `time`, with `charging`: time and energy from the mains. Fixed: `efficiency = 0.9, soc_start = 0.1, soc_end = 1`
5. `track`, with `pcb_track`: tracks. Fixed: `dT = 10`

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

1. `load`, with `demand_current`: current. Fixed: `phases = 1`
2. `cable`, with `overload_protection`: cable and breaker
3. `drop`, with `voltage_drop`: voltage drop. Fixed: `system = "single_phase", voltage = 230, material = "copper", cos_phi = 1`
4. `fault`, with `disconnection_tn`: does the breaker open in time?. Fixed: `voltage = 230, curve = "C", material = "copper"`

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

1. `rods`, with `earth_electrode`: resistance. Fixed: `electrode = "rod", diameter = 0.02`
2. `dry`, with `math_eval`: in a dry season, twice the value. Formula: `r*2`, r = `rods.resistance`
3. `touch`, with `math_eval`: touch voltage in the dry season. Formula: `r*i`, r = `dry`, i = `rcd`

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

1. `demand`, with `demand_current`: current and breaker. Fixed: `growth = 0.2`
2. `drop`, with `voltage_drop`: voltage drop. Fixed: `system = "three_phase", voltage = 400, material = "copper"`
3. `short`, with `short_circuit`: breaking capacity. Fixed: `voltage = 400, transformer_uk = 4`
4. `rephase`, with `power_factor_correction`: capacitors. Fixed: `target_cos_phi = 0.95, voltage = 400, frequency = 50, connection = "delta"`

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

1. `caps`, with `power_factor_correction`: size. Fixed: `voltage = 400, frequency = 50, connection = "delta"`
2. `before`, with `math_eval`: current before. Formula: `P/(sqrt(3)*400*c)`, P = `power`, c = `cos_phi`
3. `loss`, with `cable_losses`: losses of the cable before. Fixed: `hours = 2000, price = 0.25`
4. `saved`, with `math_eval`: losses avoided, W. Formula: `p*(1-k)`, p = `loss.power_loss`, k = `caps.loss_ratio`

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

1. `string`, with `pv_string`: modules in series. Fixed: `V_max = 1000, V_mppt_min = 200, V_mppt_max = 800, tolerance = 0.03`
2. `sun`, with `solar_tilted`: light on the panels. Fixed: `day_of_year = 105`
3. `day`, with `math_eval`: energy of a day, kWh. Formula: `n*w*h/1000*0.8/1000`, n = `string.modules`, w = `module`, h = `sun.tilted`
4. `h1`, with `math_eval`: morning and evening hours. Formula: `e*0.05`, e = `day`
5. `h2`, with `math_eval`: middle hours. Formula: `e*0.10`, e = `day`
6. `h3`, with `math_eval`: hours of noon. Formula: `e*0.15`, e = `day`
7. `house`, with `energy_balance`: grid and self-sufficiency. Fixed: `cyclic = "yes", buy_price = 0.28, sell_price = 0.08`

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
2. `drop`, with `voltage_drop`: voltage drop. Fixed: `system = "three_phase", voltage = 400, material = "copper", cos_phi = 1`
3. `loss`, with `cable_losses`: heat in the cable. Fixed: `hours = 500`
4. `time`, with `charging`: time and cost. Fixed: `efficiency = 0.9, soc_start = 0.2, soc_end = 0.8`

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

1. `lamps`, with `lighting_lumen`: number. Fixed: `utilisation_factor = 0.6, maintenance_factor = 0.8`
2. `power`, with `math_eval`: power, W. Formula: `n*w`, n = `lamps.luminaires`, w = `watt`
3. `line`, with `demand_current`: current. Fixed: `phases = 1`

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

1. `z`, with `math_eval`: resistance of the cable when warm, ohm. Formula: `0.0225*l/s`, l = `length`, s = `section`
2. `direct`, with `motor_starting`: direct on line. Fixed: `method = "direct"`
3. `star`, with `motor_starting`: star-delta. Fixed: `method = "star_delta"`
4. `run`, with `voltage_drop`: drop in service. Fixed: `system = "three_phase", voltage = 400, material = "copper", cos_phi = 0.85`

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

1. `energy`, with `math_eval`: energy of the battery in Wh, with losses and fast discharge. Formula: `P*t/60/0.9/0.7`, P = `load`, t = `minutes`
2. `ah`, with `math_eval`: capacity, Ah. Formula: `E/V`, E = `energy`, V = `V`
3. `i`, with `math_eval`: current of the battery. Formula: `P/0.9/V`, P = `load`, V = `V`
4. `life`, with `duty_cycle`: check of the hours. Fixed: `usable_fraction = 0.7`
5. `one`, with `availability`: availability of one unit. Fixed: `target = 0.9999`
6. `two`, with `system_reliability`: two units. Fixed: `common_cause = 1e-05`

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

1. `risk`, with `lightning_risk`: strikes and level. Fixed: `tolerable_frequency = 0.005`
2. `earth`, with `earth_electrode`: earthing. Fixed: `electrode = "rod", length = 2.5, diameter = 0.02, count = 4, spacing = 5`
3. `volts`, with `math_eval`: voltage on the earthing with 100 kA, kV: why everything must be bonded. Formula: `r*100000/1000`, r = `earth.resistance`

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

1. `house`, with `building_heat_load`: power and energy. Fixed: `bridges = [[30, 0.1]], air_changes = 0.5, inside = 20`
2. `radiators`, with `heat_emitter`: size. Fixed: `room = 20, element_power = 110`
3. `vessel`, with `expansion_vessel`: expansion vessel. Fixed: `max_temperature = 80, static_height = 6, safety_valve = 300000.0`
4. `cost`, with `math_eval`: cost of a year. Formula: `E/0.95*p`, E = `house.annual_energy_kwh`, p = `price`

Not computed: hot water for the taps; balancing of the circuits.

### `heat_pump_house`

Heat pump for a house. Power, COP of the season and cost against gas.

Inputs:

- `walls`: surfaces [[m2, U], ...] (example: `[[120, 0.3], [20, 1.4], [90, 0.35]]`)
- `volume`: volume, m3 (example: `270`)
- `bins`: season [[outside C, kWh, water C], ...] (example: `[[-5, 1200, 40], [2, 5200, 37], [8, 4100, 34]]`)
- `electricity`: price of electricity (example: `0.28`)
- `gas`: price of gas (example: `0.11`)
- `outside`: coldest temperature of the place, C (example: `-5`)
- `floor`: heated floor, m2 (example: `100`)

Steps:

1. `house`, with `building_heat_load`: power on the coldest day. Fixed: `air_changes = 0.5, inside = 20`
2. `cold`, with `heat_pump`: electric power on that day. Fixed: `sink = 40`
3. `season`, with `heat_pump`: season and cost
4. `floor`, with `heat_emitter`: is a heated floor enough?. Fixed: `supply = 40, room = 20, return = 34`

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

1. `load`, with `cooling_load`: heat. Fixed: `outside = 34, inside = 26`
2. `air`, with `air_duct`: air and duct. Fixed: `dT = 10, speed = 4, L = 20, K = 5`
3. `machine`, with `heat_pump`: electricity. Fixed: `mode = "cooling", source = 8, sink = 45`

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
2. `q`, with `math_eval`: in m3/s. Formula: `x/1000`, x = `peak.simultaneous`
3. `pipe`, with `fluid_pipe`: friction. Fixed: `rho = 1000, mu = 0.001, eps = 7e-06`
4. `left`, with `math_eval`: pressure left at the tap in bar, with 30 % for the fittings. Formula: `(p-1000*9.81*h-1.3*d)/100000`, p = `pressure`, h = `lift`, d = `pipe.dp_friction`
5. `hammer`, with `water_hammer`: a tap that closes fast. Fixed: `t_wall = 0.002, E = 110000000000.0, closing_time = 0.05`

Not computed: rules on drinking water; hot water recirculation.

### `well_pump`

Well pump. Head with the water level while pumping, working point and power.

Inputs:

- `Q`: wanted flow, m3/s (example: `0.001`)
- `level`: depth of the water when the pump is still, m (example: `18`)
- `drawdown`: how much the level falls while pumping, m: from the test of the well (example: `4`)
- `rise`: height of the tank or tap above the ground, m (example: `8`)
- `tap`: pressure wanted at the top, Pa (0 for an open tank) (example: `0`)
- `L`: length of the pipe, m (example: `60`)
- `D`: inner diameter, m (example: `0.04`)
- `curve`: curve of the pump [[flow m3/s, head m], ...] (example: `[[0, 48], [0.0005, 45], [0.001, 38], [0.0015, 27]]`)

Steps:

1. `lift`, with `math_eval`: head without friction, with the level while pumping, m. Formula: `a+b+c+p/(1000*9.81)`, a = `level`, b = `drawdown`, c = `rise`, p = `tap`
2. `pipe`, with `fluid_pipe`: friction. Fixed: `rho = 1000, mu = 0.001, eps = 1e-05`
3. `head`, with `math_eval`: total head, with 10 % for the fittings. Formula: `z+1.1*h`, z = `lift`, h = `pipe.h_friction`
4. `k`, with `math_eval`: resistance of the pipe. Formula: `1.1*h/q^2`, h = `pipe.h_friction`, q = `Q`
5. `point`, with `operating_point`: where pump and pipe meet
6. `power`, with `pump_system`: power. Fixed: `mode = "power", rho = 1000, eta = 0.55`
7. `hammer`, with `water_hammer`: when the pump stops. Fixed: `t_wall = 0.003, E = 900000000.0, static_pressure = 300000.0`

Not computed: the test of the well: only that gives the drawdown; permits for the well; voltage drop in the long cable: see voltage_drop.

### `solar_hot_water`

Solar hot water. Light on the collectors, heat and tank.

Inputs:

- `area`: collectors, m2 (example: `4`)
- `tank`: tank, m3 (example: `0.3`)
- `latitude`: latitude (example: `45.5`)
- `tilt`: tilt, degrees (example: `40`)
- `day`: day of the year (example: `105`)
- `horizontal`: light on the horizontal, Wh/m2 a day (example: `4800`)
- `use`: hot water of a day, L: about 50 a person (example: `200`)
- `hot`: temperature of the hot water, C (example: `45`)
- `cold`: temperature of the cold water, C (example: `10`)

Steps:

1. `sun`, with `solar_tilted`: light on the plane
2. `heat`, with `solar_collector`: heat and temperature. Fixed: `irradiance = 700, fluid = 45, ambient = 15`
3. `rise`, with `math_eval`: the water warms by, K. Formula: `h-c`, h = `hot`, c = `cold`
4. `need`, with `calorimetry`: heat for the hot water of a day. Fixed: `mode = "sensible", c = 4186`
5. `share`, with `math_eval`: share of the need. Formula: `min(1, q*3600/n)`, q = `heat.heat_per_day`, n = `need.Q`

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

1. `size`, with `heat_transfer`: surface. Fixed: `mode = "lmtd", flow = "counter"`
2. `ua`, with `math_eval`: conductance. Formula: `U*A`, U = `U`, A = `size.A_required`
3. `ntu`, with `math_eval`: number of transfer units. Formula: `x/c`, x = `ua`, c = `size.C_hot`
4. `cr`, with `math_eval`: ratio of the capacities. Formula: `min(a,b)/max(a,b)`, a = `size.C_hot`, b = `size.C_cold`
5. `check`, with `heat_exchanger_ntu`: effectiveness: must agree. Fixed: `mode = "effectiveness", flow = "counter"`

Not computed: fouling; pressure drop; shell and tubes: guided project shell_tube_cooler.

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

1. `pipe`, with `rain_runoff`: flow and volume. Fixed: `pipe_slope = 0.01`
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

1. `burn`, with `fuel_mixture`: air for the wood. Fixed: `C = 1, H = 1.44, O = 0.66`
2. `m`, with `math_eval`: smoke, kg/s. Formula: `P/0.75/L*(1+a)`, P = `power`, L = `lhv`, a = `burn.afr`
3. `draft`, with `chimney_draft`: draught. Fixed: `ambient = 5, needed = 12`

Not computed: distance from what can burn; the installer and the rules decide: carbon monoxide kills.

### `heat_recovery_ventilation`

Ventilation with heat recovery. Air, ducts, recovery and saving.

Inputs:

- `volume`: volume of the house, m3 (example: `270`)
- `changes`: air changes an hour (example: `0.4`)
- `ntu`: size of the exchanger, NTU (example: `5`)
- `outside`: winter temperature, C (example: `0`)

Steps:

1. `q`, with `math_eval`: air, m3/s. Formula: `V*n/3600`, V = `volume`, n = `changes`
2. `duct`, with `air_duct`: duct and fan. Fixed: `speed = 3, L = 25, K = 8`
3. `exchange`, with `heat_exchanger_ntu`: recovery. Fixed: `mode = "effectiveness", flow = "counter", Cr = 1`
4. `saved`, with `math_eval`: heat recovered, W. Formula: `1.2*1006*q*(20-t)*e`, q = `q`, t = `outside`, e = `exchange.epsilon`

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

1. `cut`, with `cnc_machining`: power and speed. Fixed: `mode = "turning", kc = 2000000000.0, eta = 0.8`
2. `fmm`, with `math_eval`: feed in mm. Formula: `f*1000`, f = `f`
3. `finish`, with `surface_finish`: roughness
4. `tool`, with `tool_life`: minutes of an edge
5. `time`, with `math_eval`: seconds for a part. Formula: `p*l*1000/v*60+60`, p = `passes`, l = `length`, v = `cut.Vf_mm_min`
6. `cost`, with `part_cost`: cost. Fixed: `setup_time = [30, "min"], scrap_rate = 0.02`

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

1. `cut`, with `cnc_machining`: power and feed. Fixed: `mode = "milling", eta = 0.8`
2. `bend`, with `tool_deflection`: bending of the cutter. Fixed: `tolerance = 2e-05`
3. `time`, with `math_eval`: seconds for a part. Formula: `l*1000/v*60+90`, l = `length`, v = `cut.Vf_mm_min`
4. `cost`, with `part_cost`: cost. Fixed: `lot = 20, setup_time = [40, "min"], machine_rate = 60`

Not computed: chatter; clamping.

### `tapped_hole`

Threaded blind hole. Drill, depth, cutting data, screw and stripping of the thread.

Inputs:

- `size`: thread, such as M10 (example: `"M10"`)
- `length`: length of complete thread in the hole, m (example: `0.015`)
- `thickness`: thickness of the part, m (example: `0.03`)
- `Vc`: cutting speed, m/min (example: `25`)
- `f`: feed, m/rev (example: `0.00015`)
- `load`: pull on the screw, N (example: `15000`)
- `Rm_part`: tensile strength of the part, Pa (example: `250000000.0`)

Steps:

1. `hole`, with `blind_hole`: drill, depths and metal left under the point
2. `drill`, with `cnc_machining`: speed and torque. Fixed: `mode = "drilling", kc = 2000000000.0`
3. `bolt`, with `bolt_joint`: screw under the pull. Fixed: `grade = "8.8"`
4. `strip`, with `thread_shear`: does the thread strip before the screw breaks?. Fixed: `Rm_screw = 800000000.0`

Not computed: tightening torque; threaded inserts for soft metals.

### `shaft_hole_fit`

Fit of a shaft in a hole. Limits of ISO 286, clearance and whether the machine holds the tolerance.

Inputs:

- `size`: nominal size, mm (example: `30`)
- `hole`: zone of the hole, capital letter, such as H7 (example: `"H7"`)
- `shaft`: zone of the shaft, small letter, such as g6 (example: `"g6"`)
- `mean`: mean of the measured shafts, mm (example: `29.987`)
- `sigma`: standard deviation of the shafts, mm (example: `0.0018`)

Steps:

1. `fit`, with `iso_fit`: limits and clearance
2. `lo`, with `math_eval`: lower limit of the shaft, mm. Formula: `1000*x`, x = `fit.shaft_min`
3. `hi`, with `math_eval`: upper limit of the shaft, mm. Formula: `1000*x`, x = `fit.shaft_max`
4. `process`, with `process_capability`: does the machine hold the tolerance?

Not computed: temperature: the limits are at 20 C; form and roughness; sizes above 500 mm.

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
- `lot`: pieces of the lot (example: `200`)
- `cycle`: time for a piece, s (example: `60`)
- `rate`: cost of an hour of the machine (example: `55`)

Steps:

1. `circle`, with `pcd_holes`: positions of the holes
2. `bend`, with `sheet_bend`: flat length and force. Fixed: `angle_deg = 90`
3. `around`, with `math_eval`: outer perimeter. Formula: `2*(a+b)`, a = `bend.flat_length`, b = `width`
4. `one`, with `math_eval`: perimeter of a hole. Formula: `pi*d`, d = `hole`
5. `punch`, with `sheet_blanking`: force
6. `cost`, with `part_cost`: cost of the work. Fixed: `setup_time = [1, "h"]`

Not computed: holes too near the bend.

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

1. `flow`, with `extrusion_flow`: flow of the nozzle. Fixed: `filament_diameter = 1.75`
2. `time`, with `math_eval`: seconds, with 40 % for moves. Formula: `V*1000/q*1.4`, V = `volume`, q = `flow.volumetric_flow_mm3_s`
3. `section`, with `section_properties`: section
4. `beam`, with `beam_calc`: stress and deflection. Fixed: `support = "cantilever", load = "point", E = 2300000000.0`
5. `mass`, with `math_eval`: kg of PLA. Formula: `V*1.24/1000`, V = `volume`
6. `cost`, with `part_cost`: cost. Fixed: `machine_rate = 1.5, material_price = 22`

Not computed: between the layers the part is weaker, often by half; creep and heat.

### `diy_cnc_router`

Home-made CNC router. Screw, motor, guides and stiffness of an axis.

Inputs:

- `mass`: moving mass, kg (example: `25`)
- `force`: cutting force, N (example: `200`)
- `lead`: lead of the screw, m (example: `0.005`)
- `root`: root diameter of the screw, m (example: `0.0135`)
- `length`: free length of the screw, m (example: `0.8`)
- `speed`: rapid speed, m/s (example: `0.1`)
- `acc`: acceleration, m/s2 (example: `0.5`)
- `C_screw`: dynamic rating of the screw, N (example: `9000`)
- `C_guide`: dynamic rating of a carriage, N (example: `12000`)
- `J_motor`: inertia of the motor, kg m2 (example: `3e-05`)

Steps:

1. `push`, with `math_eval`: largest force on the screw. Formula: `F+m*(a+9.81*0.01)`, F = `force`, m = `mass`, a = `acc`
2. `n`, with `math_eval`: speed of the screw, rpm. Formula: `v/p*60`, v = `speed`, p = `lead`
3. `screw`, with `linear_motion`: life, torque, buckling, critical speed: stay below 80 % of it. Fixed: `kind = "screw", support = "fixed_supported"`
4. `j_table`, with `math_eval`: inertia of the table at the screw, kg m2. Formula: `m*(p/(2*pi))^2`, m = `mass`, p = `lead`
5. `j_screw`, with `math_eval`: inertia of the steel screw, kg m2: often larger than the table. Formula: `pi*7850*l*d^4/32`, l = `length`, d = `root`
6. `j_load`, with `math_eval`: inertia moved by the motor. Formula: `a+b`, a = `j_table`, b = `j_screw`
7. `ratio`, with `math_eval`: inertia of the load over that of the motor: better below 10. Formula: `j/m`, j = `j_load`, m = `J_motor`
8. `w`, with `math_eval`: screw speed, rad/s. Formula: `n*pi/30`, n = `n`
9. `ta`, with `math_eval`: time to accelerate. Formula: `v/a`, v = `speed`, a = `acc`
10. `motor`, with `motor_selection`: torque of the motor
11. `on_guide`, with `math_eval`: cut and weight on one carriage: on the safe side. Formula: `F+m*9.81`, F = `force`, m = `mass`
12. `guide`, with `linear_motion`: life of the guides. Fixed: `kind = "guide"`
13. `ks`, with `math_eval`: axial stiffness of the screw. Formula: `2.1e11*pi*d^2/4/l`, d = `root`, l = `length`
14. `stiff`, with `stiffness_chain`: deflection under the cut
15. `mm`, with `math_eval`: lead in mm. Formula: `1000*p`, p = `lead`
16. `steps`, with `steps_per_mm`: steps for a mm. Fixed: `drive = "leadscrew"`

Not computed: spindle and vibration; torque of a stepper falls with the speed: read its curve; tilting moments on the guides.

Checked against a published example: [European Spallation Source, motor sizing exercise (inertia)](https://indico.ess.eu/event/1123/sessions/3983/attachments/8333/12286/Motor_sizing_exercise_Solution.pdf).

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

1. `weld`, with `weld_fillet`: resistance. Fixed: `steel = "S275"`
2. `heat`, with `welding_heat`: heat and preheating
3. `fatigue`, with `math_eval`: stress in the throat in MPa: with repeated loads the limit is far lower. Formula: `F/(a*l)/1e6`, F = `force`, a = `throat`, l = `length`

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
2. `s`, with `math_eval`: seconds. Formula: `h*3600`, h = `hours`
3. `case`, with `solid_diffusion`: carbon at 0.5 mm. Fixed: `diffusivity = 1e-11, surface_concentration = 1.0, initial_concentration = 0.2, depth = 0.0005`
4. `shear`, with `math_eval`: share of the shear strength used. Formula: `F/(pi*d^2/4)/(0.577*R)`, F = `load`, d = `d`, R = `quench.Rm`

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

1. `c1`, with `math_eval`: centre of the first link, from its end. Formula: `-l/2`, l = `l1`
2. `c2`, with `math_eval`: centre of the second link. Formula: `-l/2`, l = `l2`
3. `i1`, with `math_eval`: inertia of the first link as a rod. Formula: `m*l^2/12`, m = `m1`, l = `l1`
4. `i2`, with `math_eval`: inertia of the second link as a rod. Formula: `m*l^2/12`, m = `m2`, l = `l2`
5. `place`, with `robot_fk`: position of the hand
6. `hold`, with `robot_dynamics`: torques to stand still, arm stretched
7. `w`, with `math_eval`: peak speed with a triangular profile. Formula: `2*a*pi/180/t`, a = `angle`, t = `time`
8. `half`, with `math_eval`: half of the move. Formula: `t/2`, t = `time`
9. `j`, with `math_eval`: inertia at the shoulder, arm stretched, kg m2. Formula: `a*l^2/3+b*((l+k/2)^2+k^2/12)`, a = `m1`, b = `m2`, l = `l1`, k = `l2`
10. `motor`, with `motor_selection`: motor. Fixed: `motor_inertia = 2e-05, efficiency = 0.7`

Not computed: real inertia in every position (robot_dynamics gives the matrix); vibration; safety around the robot.

### `conveyor`

Belt conveyor. Pull, belt tension, motor and bearings.

Inputs:

- `load`: mass on the belt, kg (example: `200`)
- `belt`: mass of the whole belt, kg (example: `15`)
- `rollers`: mass of the rollers that turn, without the drive drum, kg (example: `20`)
- `speed`: speed, m/s (example: `0.5`)
- `drum`: diameter of the drum, m (example: `0.1`)
- `mu`: friction of the belt on its table (example: `0.33`)
- `mu_r`: friction on the rollers (example: `0.033`)
- `slope`: slope: rise over length (example: `0.05`)
- `grip`: grip factor of the drum C1: 1.6 rubber and half a turn, more if smooth or wet (example: `1.6`)
- `ratio`: ratio of the gearbox (example: `20`)
- `C`: dynamic rating of a bearing, N (example: `9000`)

Steps:

1. `pull`, with `math_eval`: effective pull, N. Formula: `9.81*(mu*(m+b/2)+r*(b/2+k)+m*s)`, m = `load`, b = `belt`, k = `rollers`, mu = `mu`, r = `mu_r`, s = `slope`
2. `tight`, with `math_eval`: largest pull in the belt, N. Formula: `F*c`, F = `pull`, c = `grip`
3. `on_drum`, with `math_eval`: load of the belt on the drive drum, N: about twice the pull. Formula: `F*(2*c-1)`, F = `pull`, c = `grip`
4. `drive`, with `math_eval`: power of the motor, W, with 0.8 of efficiency. Formula: `F*v/0.8`, F = `pull`, v = `speed`
5. `torque`, with `math_eval`: torque at the drum, N m. Formula: `F*d/2`, F = `pull`, d = `drum`
6. `w`, with `math_eval`: speed of the drum, rad/s. Formula: `2*v/d`, v = `speed`, d = `drum`
7. `inertia`, with `math_eval`: inertia seen by the drum, kg m2. Formula: `(m+b+k)*(d/2)^2`, m = `load`, b = `belt`, k = `rollers`, d = `drum`
8. `motor`, with `motor_selection`: torque of the motor. Fixed: `efficiency = 0.8`
9. `half`, with `math_eval`: load on one bearing of the drum. Formula: `F/2`, F = `on_drum`
10. `life`, with `bearing_life`: life of the bearings. Fixed: `type = "ball"`

Not computed: goods that pile up against a stop: they add friction; strength of the belt: compare the largest pull with the catalogue; guards.

Checked against a published example: [Forbo Siegling, calculation methods, example for unit goods](https://forbo.com/media/document/4ebaace0-008f-466a-b319-6313530e12d8).

### `pneumatic_gripper`

Pneumatic cylinder. Bore, air, time and compressor.

Inputs:

- `force`: force, N (example: `800`)
- `p`: pressure (gauge), Pa (example: `600000`)
- `stroke`: stroke, m (example: `0.1`)
- `cycles`: cycles a minute (example: `20`)
- `number`: cylinders (example: `4`)
- `valve`: flow of the valve, m3/s of free air (example: `0.008`)
- `scan`: scan time of the PLC, s (example: `0.01`)

Steps:

1. `size`, with `pneumatic_cylinder`: smallest bore
2. `mm`, with `math_eval`: in mm: take the next commercial bore. Formula: `d*1000`, d = `size.bore_needed`
3. `air`, with `pneumatic_cylinder`: air and time
4. `all`, with `math_eval`: compressor, L/min, with 30 % for leaks. Formula: `q*n*60000*1.3`, q = `air.free_air_flow`, n = `number`
5. `plc`, with `plc_timing`: delay of the control. Fixed: `mode = "response", input_filter = 0.003, output_delay = 0.01`

Not computed: what happens when the air fails; cushioning.

### `oven_control`

Temperature control of an oven. PID from the step response, sampling and stability.

Inputs:

- `K`: gain, C for each % of power (example: `2`)
- `L`: dead time, s (example: `30`)
- `T`: time constant, s (example: `300`)

Steps:

1. `pid`, with `control_system`: first tuning. Fixed: `mode = "pid_zn", method = "step", controller = "PID"`
2. `ts`, with `math_eval`: sampling time. Formula: `L/10`, L = `L`
3. `digital`, with `discretize`: digital model. Fixed: `method = "zoh"`
4. `warm`, with `math_eval`: rise after a time constant for each % of power. Formula: `K*0.632`, K = `K`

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

1. `loop`, with `tf_analysis`: overshoot and settling. Fixed: `feedback = "unity"`
2. `bode`, with `frequency_response`: bandwidth. Fixed: `w = [1, 3, 10]`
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
3. `run`, with `duty_cycle`: hours. Fixed: `usable_fraction = 0.8`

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

1. `camera`, with `camera_view`: lens and light. Fixed: `f_number = 8`
2. `parts`, with `process_capability`: parts outside
3. `u`, with `math_eval`: uncertainty of a pixel, mm. Formula: `p*1000/sqrt(12)`, p = `camera.object_pixel`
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
3. `cell`, with `system_reliability`: three in a row. Fixed: `common_cause = 0.0001`
4. `real`, with `math_eval`: parts a day with the stops. Formula: `T/t*a`, T = `day`, t = `line.cycle_time`, a = `cell.reliability`
5. `spares`, with `spare_parts`: spares for 1000 hours. Fixed: `units = 3, period = 1000, service_level = 0.95`

Not computed: buffers between the machines.

### `safety_stop`

Safety stop. Probability of failure of sensor, logic and contactors, and distance.

Inputs:

- `sensor`: dangerous failures an hour of the light curtain (example: `3e-08`)
- `logic`: dangerous failures an hour of the safety PLC (example: `1e-08`)
- `sensor_level`: performance level of the light curtain, from its certificate (example: `"e"`)
- `logic_level`: performance level of the safety PLC, from its certificate (example: `"e"`)
- `mttf`: MTTFd of a contactor, years (example: `80`)
- `dc`: diagnostic coverage (example: `0.9`)
- `category`: category of the two contactors: 3 or 4 (example: `"3"`)
- `ccf`: points against common causes (ISO 13849-1, annex F), at least 65 (example: `65`)
- `level`: required performance level (example: `"d"`)
- `stop`: stopping time of the machine with the delays, s (example: `0.25`)
- `C`: added distance of the standard, m (example: `0.0`)

Steps:

1. `output`, with `safety_function`: two contactors
2. `chain`, with `safety_function`: the whole function
3. `distance`, with `math_eval`: distance of the curtain, m, with a hand at 2 m/s (ISO 13855). Formula: `2.0*t+c`, t = `stop`, c = `C`

Not computed: proof of the category and of the points against common causes; software and validation; risk assessment by qualified people.

### `tank_level`

Level of a tank. Pressure, scaling of the PLC, filling and buffer.

Inputs:

- `level`: level, m (example: `2.5`)
- `D`: diameter, m (example: `2`)
- `raw`: value read by the PLC (example: `13824`)
- `range`: range of the sensor, m (example: `5`)
- `inflow`: water in, m3 for each hour (example: `[5, 5, 5, 5, 5, 5]`)
- `outflow`: water out, m3 for each hour (example: `[0, 8, 10, 6, 4, 2]`)
- `tall`: height of the tank, m (example: `4.8`)

Steps:

1. `size`, with `math_eval`: volume of the full tank, m3. Formula: `pi*d^2/4*h`, d = `D`, h = `tall`
2. `p`, with `hydrostatics`: pressure on the sensor. Fixed: `mode = "pressure", rho = 1000`
3. `read`, with `plc_timing`: level from the value. Fixed: `mode = "analog_scaling", raw_min = 0, raw_max = 27648, eng_min = 0`
4. `v`, with `math_eval`: volume, m3. Formula: `pi*d^2/4*h`, d = `D`, h = `read.value`
5. `buffer`, with `tank_balance`: next hours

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

1. `climb`, with `road_load`: force and power. Fixed: `cd = 1.0, frontal_area = 0.5, crr = 0.007`
2. `rpm`, with `math_eval`: speed of a hub motor. Formula: `v/r*30/pi`, v = `speed`, r = `wheel`
3. `torque`, with `math_eval`: torque with 60 % from the motor. Formula: `F*r*0.6`, F = `climb.force_total`, r = `wheel`
4. `k`, with `motor_constants`: torque constant
5. `amp`, with `math_eval`: current of the motor. Formula: `T/k+0.5`, T = `torque`, k = `k.Kt`
6. `motor`, with `motor_constants`: what the motor does at full voltage. Fixed: `I0 = 0.5`
7. `reserve`, with `math_eval`: speed the motor can hold with that torque over the speed needed: below 1 it cannot climb so fast. Formula: `a/n`, a = `motor.point.rpm`, n = `rpm`
8. `range`, with `ev_range`: range on the flat without pedalling. Fixed: `usable_fraction = 0.9, cd = 1.0, frontal_area = 0.5, crr = 0.007, speed = 6, drivetrain_efficiency = 0.8`
9. `brake`, with `vehicle_braking`: braking. Fixed: `speed = 7, mu = 0.7, wheelbase = 1.1, cg_height = 1.1, front_share = 0.45`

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

1. `engine`, with `engine_power`: power. Fixed: `bmep = 700000.0`
2. `top`, with `road_load`: top speed on the flat. Fixed: `cd = 0.8, frontal_area = 0.6, crr = 0.015, efficiency = 0.85`
3. `bend`, with `vehicle_cornering`: speed in a bend of 10 m. Fixed: `radius = 10, mu = 1.0`
4. `brake`, with `vehicle_braking`: braking, mostly on the rear axle. Fixed: `speed = 15, mu = 1.0, front_share = 0.43, brake_front_share = 0.2`
5. `counter`, with `math_eval`: speed after a first reduction of 3. Formula: `n/3`, n = `rpm`
6. `chain`, with `chain_drive`: chain after a first reduction of 3. Fixed: `pitch = 0.0127, z1 = 14, z2 = 30, breaking_load = 18000`
7. `wheelspeed`, with `math_eval`: road speed at that ratio, m/s: compare with the top speed. Formula: `n*14/30*pi/30*r`, n = `counter`, r = `wheel`

Not computed: clutch; steering geometry; race rules.

### `quadcopter`

Quadcopter. Hover, battery, motor and tracks.

Inputs:

- `mass`: mass, kg (example: `1.5`)
- `D`: propeller diameter, m (example: `0.254`)
- `battery`: energy of the battery, Wh (example: `74`)
- `V`: battery voltage, V (example: `14.8`)
- `Kv`: motor constant, rpm/V (example: `900`)
- `R`: motor resistance, ohm (example: `0.1`)
- `K_T`: thrust coefficient (example: `0.11`)
- `K_Q`: torque coefficient (example: `0.0075`)

Steps:

1. `hover`, with `multirotor_hover`: power and time. Fixed: `rotors = 4`
2. `n`, with `math_eval`: speed in hover, rpm. Formula: `sqrt(T/(k*1.225*D^4))*60`, T = `hover.thrust_per_rotor`, k = `K_T`, D = `D`
3. `prop`, with `propeller`: torque and power of a propeller. Fixed: `mode = "coefficients", rho = 1.225`
4. `k`, with `motor_constants`: torque constant
5. `amp`, with `math_eval`: current of a motor. Formula: `Q/k+0.6`, Q = `prop.torque`, k = `k.Kt`
6. `volt`, with `math_eval`: share of the battery voltage used in hover: about half leaves room to climb. Formula: `(I*R+n/K)/V`, I = `amp`, R = `R`, n = `n`, K = `Kv`, V = `V`
7. `series`, with `math_eval`: cells in series. Formula: `round(V/3.7,0)`, V = `V`
8. `ah`, with `math_eval`: capacity of the battery, Ah. Formula: `E/(s*3.7)`, E = `battery`, s = `series`
9. `all`, with `math_eval`: current of the four motors in hover, A. Formula: `4*I`, I = `amp`
10. `cell`, with `battery_pack`: battery. Fixed: `cell_voltage = 3.7, parallel = 1`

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

1. `hull`, with `hull_stability`: stability. Fixed: `heel_deg = 10, moved_mass = 160, moved_distance = 0.8`
2. `speed`, with `hull_resistance`: speed on the plane. Fixed: `mode = "planing", crouch_c = 180`
3. `pitch`, with `propeller`: pitch of the propeller. Fixed: `mode = "pitch", slip = 0.12`
4. `use`, with `math_eval`: petrol, kg for each hour at full power. Formula: `P/1000*0.27`, P = `power`
5. `range`, with `math_eval`: nautical miles, with 30 % in reserve. Formula: `f/u*k*0.7`, f = `fuel`, u = `use`, k = `speed.knots`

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
2. `fuel`, with `math_eval`: fuel with a reserve, kg. Formula: `h*f*1.3`, h = `route.hours`, f = `fuel`
3. `anchor`, with `anchor_chain`: chain to let out. Fixed: `wind_area = 6, anchor_mass = 12, holding_power = 15`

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

1. `polar`, with `flight_performance`: glide and stall. Fixed: `oswald = 0.9`
2. `root`, with `math_eval`: bending at the root, N m: half of the lift at 4/(3 pi) of the half span; weight of the wing not counted, on the safe side. Formula: `n*m*9.80665*b/(3*pi)`, n = `load`, m = `mass`, b = `span`
3. `stress`, with `math_eval`: stress of the spar in MPa. Formula: `M/W/1e6`, M = `root`, W = `modulus`
4. `va`, with `math_eval`: manoeuvring speed, m/s. Formula: `v*sqrt(n)`, v = `polar.stall_speed`, n = `load`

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

1. `f`, with `math_eval`: load of a spring. Formula: `-F/2`, F = `load`
2. `x2`, with `math_eval`: second spring. Formula: `L-a`, L = `track`, a = `springs`
3. `axle`, with `shaft_reactions`: bending of the axle. Fixed: `support_a = 0`
4. `stress`, with `math_eval`: stress in MPa with a dynamic factor of 2.5. Formula: `2.5*M/W/1e6`, M = `axle.bending_max`, W = `W`
5. `w`, with `math_eval`: speed of the wheel, rad/s. Formula: `v/r`, v = `speed`, r = `wheel`
6. `life`, with `bearing_life`: life. Fixed: `type = "ball"`
7. `km`, with `math_eval`: life in km. Formula: `h*3600*v/1000`, h = `life.L10h`, v = `speed`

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

1. `k`, with `math_eval`: stiffness at the wheel, N/m. Formula: `m*9.80665/s`, m = `mass`, s = `travel`
2. `spring`, with `math_eval`: stiffness of the spring, N/m. Formula: `k/r^2`, k = `k`, r = `ratio`
3. `c`, with `math_eval`: damping at the wheel. Formula: `2*z*sqrt(k*m)`, z = `zeta`, k = `k`, m = `mass`
4. `move`, with `vibration_1dof`: frequency
5. `bend`, with `vehicle_cornering`: lean angle. Fixed: `mu = 0.9`

Not computed: travel and bump stops; geometry of the fork.

### `model_rocket`

Model rocket. Height, parachute and stability.

Inputs:

- `dry`: mass without propellant, kg (example: `0.12`)
- `prop`: mass of the propellant, kg (example: `0.012`)
- `thrust`: mean thrust, N (example: `6`)
- `burn`: burn time, s (example: `1.7`)
- `d`: diameter of the body, m (example: `0.03`)
- `descent`: speed wanted under the parachute, m/s (example: `5`)
- `nose`: length of the nose (ogive), m (example: `0.1`)
- `fins`: number of fins, 3 or 4 (example: `3`)
- `root`: root chord of a fin, m (example: `0.06`)
- `tip`: tip chord of a fin, m (example: `0.03`)
- `fin_span`: height of a fin from the body, m (example: `0.04`)
- `sweep`: how far back the tip starts, along the body, m (example: `0.03`)
- `fin_x`: distance from the tip of the nose to the front of the fins, m (example: `0.38`)
- `balance`: distance from the tip of the nose to the balance point, ready to fly, m (example: `0.28`)

Steps:

1. `flight`, with `rocket_flight`: height. Fixed: `Cd = 0.6`
2. `cn_fins`, with `math_eval`: lift slope of the fins (Barrowman); the nose has 2. Formula: `(1+d/2/(s+d/2))*4*n*(s/d)^2/(1+sqrt(1+(2*sqrt(s^2+(x+t/2-r/2)^2)/(r+t))^2))`, d = `d`, s = `fin_span`, n = `fins`, x = `sweep`, t = `tip`, r = `root`
3. `x_fins`, with `math_eval`: where the fins push, m from the tip. Formula: `X+x*(r+2*t)/(3*(r+t))+(r+t-r*t/(r+t))/6`, X = `fin_x`, x = `sweep`, r = `root`, t = `tip`
4. `pressure`, with `math_eval`: centre of pressure, m from the tip. Formula: `(2*0.466*l+c*x)/(2+c)`, l = `nose`, c = `cn_fins`, x = `x_fins`
5. `margin`, with `math_eval`: stability in body diameters: at least 1, below 0 it tumbles. Formula: `(p-g)/d`, p = `pressure`, g = `balance`, d = `d`
6. `para`, with `math_eval`: diameter of the parachute, m. Formula: `sqrt(8*m*9.81/(pi*1.225*1.5*v^2))`, m = `dry`, v = `descent`
7. `drift`, with `math_eval`: drift with 5 m/s of wind, m. Formula: `h/v*5`, h = `flight.apogee`, v = `descent`

Not computed: speed at the end of the launch rod; laws and safety distances; nozzle and chamber: guided project rocket_engine_study.

Checked against a published example: [R. Culp, Barrowman equations, spreadsheet of the MinieMagg](https://www.rocketmime.com/rockets/Barrowman.html).

### `camper_power`

Power of a camper. Energy of a day, battery for the days without sun, and panels.

Inputs:

- `use`: loads [[W, hours a day], ...], with the losses of the inverter (example: `[[45, 10], [20, 5], [3, 9]]`)
- `battery`: energy of the battery, Wh (example: `1280`)
- `depth`: share of the battery you can use: 0.8 lithium, 0.5 lead (example: `0.8`)
- `autonomy`: days without sun (example: `2`)
- `panel`: power of the panels, W (example: `300`)
- `sun`: hours of full sun of the worst month you travel in (example: `3.5`)
- `V`: voltage of the battery, V (example: `12.8`)

Steps:

1. `day`, with `duty_cycle`: energy of a day and hours
2. `need`, with `math_eval`: battery needed for the days without sun, Wh. Formula: `E*n/k`, E = `day.total`, n = `autonomy`, k = `depth`
3. `need_ah`, with `math_eval`: the same in Ah. Formula: `E/V`, E = `need`, V = `V`
4. `panels`, with `math_eval`: panels needed, W: 0.85 for the battery, 0.9 for the heat. Formula: `E/0.85/(h*0.9)`, E = `day.total`, h = `sun`
5. `make`, with `solar_pv`: energy of your panels in a day. Fixed: `mode = "daily_energy", performance_ratio = 0.765`
6. `left`, with `math_eval`: left over in a day, Wh (negative: it is not enough). Formula: `m*1000-u`, m = `make.energy_kwh`, u = `day.total`
7. `current`, with `demand_current`: current of the line from the panels. Fixed: `phases = 1`

Not computed: shade, and panels lying flat in winter; fuses near the battery; charging from the engine.

Checked against a published example: [CED Engineering R08-002, annexure 3, stand-alone system](https://www.cedengineering.com/userfiles/R08-002%20-%20Design%20and%20Sizing%20of%20Solar%20Photovoltaic%20Systems%20-%20US.pdf).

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

1. `memory`, with `llm_memory`: does it fit?. Fixed: `kv_layers = 36, kv_heads = 4, head_dim = 128, kv_bits = 16`
2. `speed`, with `llm_decode_speed`: tokens a second. Fixed: `efficiency = 0.6`
3. `supply`, with `power_supply_load`: power supply. Fixed: `rating = 1200`
4. `cost`, with `math_eval`: electricity of a year at full load. Formula: `w*24*365/1000*0.25`, w = `supply.wall_power`
5. `air`, with `air_duct`: air to take the heat away. Fixed: `dT = 12`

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

1. `array`, with `raid_storage`: space, speed, risk. Fixed: `afr = 0.015`
2. `backup`, with `backup_plan`: copy elsewhere. Fixed: `daily_change = 0.01, rate = [110, "MB/s"], keep_fulls = 2, daily_kept = 14`
3. `free`, with `math_eval`: share of the array left free. Formula: `1-d/u`, d = `backup.full_size`, u = `array.usable`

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
2. `line`, with `network_delay`: transfer. Fixed: `rtt = 0.02`
3. `wifi`, with `channel_capacity`: upper limit of the Wi-Fi. Fixed: `kind = "awgn", bandwidth = 80000000.0`
4. `real`, with `math_eval`: about half in practice, Mbit/s. Formula: `c*0.5/1e6`, c = `wifi.capacity`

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

1. `plan`, with `backup_plan`: space and time. Fixed: `compression = 1.4, copies = 2`
2. `ok`, with `math_eval`: a copy is good. Formula: `1-f`, f = `fail`
3. `safe`, with `system_reliability`: at least one of three copies is good. Fixed: `common_cause = 0.001`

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
2. `one`, with `availability`: one server. Fixed: `target = 0.9999`
3. `two`, with `system_reliability`: two servers behind a balancer. Fixed: `common_cause = 0.0002`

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
3. `quality`, with `retrieval_metrics`: quality on a question. Fixed: `k = 3`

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
2. `rate`, with `learning_rate_schedule`: learning rate. Fixed: `peak = 0.0002, warmup = 100, steps = [0, 100, 1000]`
3. `hours`, with `math_eval`: hours. Formula: `n*s/3600`, n = `steps`, s = `seconds`
4. `cost`, with `math_eval`: electricity. Formula: `h*w/1000*0.25`, h = `hours`, w = `watts`

Not computed: quality of the data; evaluation.

### `password_policy`

Password policy. Strength and time to break.

Inputs:

- `charset`: different characters (example: `72`)
- `length`: length (example: `14`)
- `speed`: guesses a second (example: `100000000000.0`)

Steps:

1. `key`, with `key_strength`: random password
2. `short`, with `key_strength`: the same with 8 characters. Fixed: `length = 8`
3. `gain`, with `math_eval`: bits gained. Formula: `a-b`, a = `key.password_entropy_bits`, b = `short.password_entropy_bits`

Not computed: passwords chosen by people are far weaker; second factor.

### `server_room_cooling`

Cooling of a server room. Heat, air, machine and running cost.

Inputs:

- `heat`: power of the machines, W (example: `6000`)
- `dT`: warming of the air, K (example: `12`)
- `outside`: hot day, C (example: `34`)
- `price`: price of a kWh (example: `0.25`)

Steps:

1. `load`, with `cooling_load`: heat. Fixed: `surfaces = [[40, 0.5]], inside = 24`
2. `air`, with `air_duct`: air. Fixed: `speed = 5, L = 10, K = 5`
3. `machine`, with `heat_pump`: electricity. Fixed: `mode = "cooling", source = 12, sink = 45`
4. `pue`, with `math_eval`: all the power over that of the machines. Formula: `(h+w+f)/h`, h = `heat`, w = `machine.electric_power`, f = `air.fan_power`
5. `year`, with `math_eval`: cost of a year of cooling. Formula: `w*8760/1000*p`, w = `machine.electric_power`, p = `price`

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
2. `size`, with `sample_size`: questions to be sure with independent sets. Fixed: `kind = "two_proportions", power = 0.8, alpha = 0.05`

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

1. `loan`, with `loan_schedule`: payment. Fixed: `method = "french"`
2. `home`, with `property_return`: share of the income
3. `up`, with `math_eval`: rate two points higher. Formula: `r+0.02`, r = `rate`
4. `worse`, with `loan_schedule`: payment if a variable rate rises by 2 points. Fixed: `method = "french"`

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

1. `home`, with `property_return`: yields. Fixed: `vacancy = 0.05, loan_years = 20, sale_costs = 0.03`
2. `bad`, with `property_return`: with a quarter of the time empty and prices still. Fixed: `vacancy = 0.25, loan_years = 20, growth = 0, sale_costs = 0.03`
3. `even`, with `math_eval`: payments of a year, to compare with the rent. Formula: `12*p`, p = `home.monthly_payment`

Not computed: taxes change with the law and the buyer.

### `home_appraisal`

Value of a flat. Weighted area, comparables and range.

Inputs:

- `rooms`: rooms [[name, m2, weight], ...] (example: `[["flat", 82, 1], ["balcony", 9, 0.3], ["cellar", 6, 0.25]]`)
- `comparables`: sales [[price, m2, factor], ...] (example: `[[210000, 95, 1.0], [185000, 80, 0.95], [240000, 102, 0.97]]`)

Steps:

1. `area`, with `weighted_area`: commercial area
2. `market`, with `property_return`: price for a m2
3. `value`, with `math_eval`: value. Formula: `a*p`, a = `area.weighted_area`, p = `market.unit_price_mean`
4. `low`, with `math_eval`: low end. Formula: `a*p`, a = `area.weighted_area`, p = `market.unit_price_low`
5. `high`, with `math_eval`: high end. Formula: `a*p`, a = `area.weighted_area`, p = `market.unit_price_high`

Not computed: state, floor, light, documents: they are in the factors.

### `fixed_or_variable`

Fixed or variable rate. Payments of two loans and break-even.

Inputs:

- `loan`: loan (example: `180000`)
- `fixed`: fixed rate (example: `0.033`)
- `variable`: variable rate today (example: `0.028`)
- `years`: years (example: `25`)

Steps:

1. `fixed`, with `loan_schedule`: fixed. Fixed: `method = "french"`
2. `today`, with `loan_schedule`: variable, if it never moves. Fixed: `method = "french"`
3. `r2`, with `math_eval`: two points more. Formula: `r+0.02`, r = `variable`
4. `bad`, with `loan_schedule`: variable after a rise, on the whole loan. Fixed: `method = "french"`
5. `gain`, with `math_eval`: interest saved if the rates stay still. Formula: `a-b`, a = `fixed.total_interest`, b = `today.total_interest`
6. `risk`, with `math_eval`: interest lost if they rise at once. Formula: `b-a`, a = `fixed.total_interest`, b = `bad.total_interest`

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
2. `more`, with `math_eval`: a quarter more every year. Formula: `1.25*c`, c = `yearly`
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

1. `now`, with `portfolio_risk`: risk in a year. Fixed: `days = 252`
2. `least`, with `portfolio_risk`: mix with the least risk. Fixed: `optimise = "least_risk"`
3. `future`, with `scenario_simulation`: ten years. Fixed: `years = 10`

Not computed: crashes are larger than the normal law says; costs and taxes.

### `bond_purchase`

Purchase of a bond. Yield, sensitivity and loss if the rates rise.

Inputs:

- `face`: face value (example: `1000`)
- `coupon`: coupon rate (example: `0.03`)
- `years`: years (example: `7`)
- `price`: price (example: `970`)

Steps:

1. `bond`, with `bond`: yield. Fixed: `frequency = 2`
2. `y`, with `math_eval`: rates one point higher. Formula: `y+0.01`, y = `bond.yield_rate`
3. `then`, with `bond`: price after the rise. Fixed: `frequency = 2`
4. `loss`, with `math_eval`: loss if sold then. Formula: `1-b/a`, a = `price`, b = `then.price`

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
3. `profit`, with `math_eval`: profit of a year before taxes. Formula: `n*(p-v)-f`, n = `units`, p = `price`, v = `variable`, f = `fixed`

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

1. `works`, with `cost_estimate`: cost of the works. Fixed: `contingency = 0.15, vat = 0.1`
2. `all`, with `math_eval`: all the costs, 4 % for the sale. Formula: `p+c+w+0.04*s`, p = `price`, c = `costs`, w = `works.total`, s = `sale`
3. `profit`, with `math_eval`: profit before taxes. Formula: `s-a`, s = `sale`, a = `all`
4. `year`, with `math_eval`: return for a year. Formula: `(1+g/a)^(12/m)-1`, g = `profit`, a = `all`, m = `months`
5. `bad`, with `math_eval`: profit if the sale is 8 % lower and the works 10 % dearer. Formula: `0.92*s-1.0*a-0.1*w`, s = `sale`, a = `all`, w = `works.total`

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

1. `capital`, with `cost_of_capital`: discount rate. Fixed: `rf = 0.03, market_premium = 0.05, cost_of_debt = 0.05, tax_rate = 0.24`
2. `net`, with `math_eval`: net debt. Formula: `d-c`, d = `debt`, c = `cash`
3. `value`, with `company_value`: value
4. `w2`, with `math_eval`: one point more. Formula: `w+0.01`, w = `capital.wacc`
5. `low`, with `company_value`: value if the rate is one point higher

Not computed: quality of the forecast; comparables of the market.

### `hydrogen_generator`

Hydrogen engine generator for a house. From the loads of the house to alternator, four-stroke hydrogen engine, electrolyser, tank, ventilation and energy to give.

Inputs:

- `load`: power of the loads on together, W (example: `3000`)
- `start`: largest power at the start of a motor, W (example: `4500`)
- `pf`: power factor of the loads (example: `0.9`)
- `hours`: hours of use a day at that power (example: `3`)
- `rpm`: speed of the alternator with 2 poles at 50 Hz, rpm (example: `3000`)
- `air`: air ratio lambda, 2 to 2.5 (example: `2.2`)
- `ratio`: compression ratio (example: `11`)
- `eta`: brake efficiency of the engine, measured or assumed (example: `0.28`)
- `cells`: cells of the electrolyser (example: `40`)
- `make`: hours a day in which the hydrogen is made (example: `6`)
- `p_tank`: pressure of the tank, absolute, Pa (example: `3000000`)
- `room`: volume of the engine room, m3 (example: `30`)

Steps:

1. `set`, with `generator_set`: alternator and power of the engine. Fixed: `V = 230, f = 50, poles = 2`
2. `engine`, with `hydrogen_engine`: bore, stroke, consumption
3. `gas`, with `cylinder_pressure`: pressure degree by degree. Fixed: `p_intake = 86000, ignition_deg = -15, duration_deg = 40, points = 120`
4. `crank`, with `crank_torque`: rod force, and a flywheel for a steady voltage. Fixed: `reciprocating_mass = 0.5, speed_fluctuation = 0.01`
5. `liner`, with `pressure_vessel`: stress of the cylinder. Fixed: `shape = "cylinder", ends = "open", t = 0.006`
6. `injector`, with `hydrogen_injector`: hole of the injector. Fixed: `p = 500000, window_deg = 120`
7. `fuel`, with `math_eval`: hydrogen of a day, kg. Formula: `P*h*3600/(L*e)`, P = `set.shaft_power`, h = `hours`, L = `engine.lhv`, e = `eta`
8. `make_s`, with `math_eval`: seconds in which it is made. Formula: `h*3600`, h = `make`
9. `cell`, with `electrolyzer`: current, power and water of the electrolyser. Fixed: `type = "pem"`
10. `dry`, with `hydrogen_drying`: water to take out. Fixed: `temperature = 60, dew_point = -40`
11. `tank`, with `hydrogen_storage`: tank for one day. Fixed: `p_min = 600000`
12. `leak`, with `hydrogen_leak`: fresh air for a leak of 1 mm in the line of the engine. Fixed: `p = 600000, d = 0.001`
13. `day`, with `math_eval`: energy at the sockets, J. Formula: `P*h*3600`, P = `load`, h = `hours`
14. `chain`, with `hydrogen_chain`: energy to give, against a battery. Fixed: `generator_efficiency = 0.85`

Not computed: safety assessment of the site, explosive zones and permits: a qualified designer; certified tank, valves and materials against hydrogen embrittlement; engine control: injection, ignition and speed governor; backfire and knock: only a test bench shows them; lubrication, cooling circuit and life of the engine; wear and curve of the real electrolyser; change-over switch and electrical protections of the house.

### `engine_two_stroke`

Two-stroke engine with ports and tuned exhaust. From bore and stroke to ports, transfers, crankcase, expansion chamber, piston, pin, rod, crankshaft, head and cooling.

Inputs:

- `bore`: bore, m (example: `0.054`)
- `stroke`: stroke, m (example: `0.0545`)
- `rod`: length of the rod between the centres, m (example: `0.105`)
- `rpm`: speed of maximum power, rpm (example: `9000`)
- `exhaust`: exhaust open, degrees of the crank in all (example: `184`)
- `transfer`: transfers open, degrees in all (example: `128`)
- `ex_w`: width of the exhaust port, m (example: `0.033`)
- `tr_w`: width of all the transfer ports together, m (example: `0.062`)
- `chamber`: volume of the combustion chamber, m3 (example: `1.1e-05`)
- `bmep`: mean effective pressure expected, Pa: 5e5 quiet, 8e5 sport, 1.1e6 racing (example: `700000`)
- `recip`: mass of piston, rings, pin and a third of the rod, kg (example: `0.2`)
- `pipe`: inner diameter of the exhaust pipe at the cylinder, m (example: `0.038`)
- `span`: distance between the main bearings, m (example: `0.07`)

Steps:

1. `ports`, with `two_stroke_ports`: heights of the ports, time-area, blowdown, compression. Fixed: `intake_type = "reed"`
2. `case`, with `crankcase_pump`: volume of the crankcase and reeds. Fixed: `ratio = 1.45`
3. `power`, with `engine_power`: power and torque. Fixed: `strokes = 2`
4. `gas`, with `cylinder_pressure`: estimate of the peak pressure from the trapped compression; its mean pressure is too high, because the ports open before the end of the stroke. Fixed: `p_intake = 110000, ignition_deg = -18, duration_deg = 50, points = 120`
5. `pipe`, with `expansion_chamber`: every length of the exhaust. Fixed: `header_factor = 7`
6. `piston`, with `piston_design`: crown, skirt, play. Fixed: `T_piston = 230`
7. `rings`, with `piston_rings`: rings. Fixed: `rings = 2`
8. `pin`, with `piston_pin`: pin on a needle cage. Fixed: `stress = 200000000.0, bearing_pressure = 50000000.0`
9. `rod`, with `connecting_rod`: section and fatigue of the rod, one-piece big end. Fixed: `yield_stress = 600000000.0, bolts = 0`
10. `crank`, with `crankshaft`: crank pin and journals of a pressed crank in case-hardened steel. Fixed: `bending_stress = 250000000.0, shear_stress = 120000000.0, bearing_pressure = 45000000.0, web_t = 0.014, web_w = 0.04`
11. `shake`, with `engine_balance`: vibration. Fixed: `balance_share = 0.5`
12. `head`, with `cylinder_head`: head and studs. Fixed: `studs = 4, stud_stress = 200000000.0`
13. `cool`, with `engine_cooling`: heat, coolant and radiator. Fixed: `efficiency = 0.22, type = "water"`

Not computed: direction and shape of the transfer ducts: flow bench; interference of the crank pin: interference_fit; carburettor: guided project carburettor_setup, ignition map and lubrication; torsional vibration of the crankshaft; temperatures of the piston: measured on the first engine.

### `engine_four_stroke_parts`

Parts of a four-stroke engine. From bore, stroke and speed to piston, pin, rings, rod, crankshaft, flywheel, head and cooling.

Inputs:

- `bore`: bore, m (example: `0.07`)
- `stroke`: stroke, m (example: `0.055`)
- `rod`: length of the rod between the centres, m (example: `0.095`)
- `rpm`: speed of maximum power, rpm (example: `3600`)
- `ratio`: compression ratio (example: `9`)
- `bmep`: mean effective pressure expected, Pa: 7e5 quiet, 1e6 good (example: `750000`)
- `recip`: mass of piston, rings, pin and a third of the rod, kg (example: `0.3`)
- `span`: distance between the main bearings, m (example: `0.1`)
- `fly`: outer diameter of the flywheel, m (example: `0.2`)

Steps:

1. `power`, with `engine_power`: displacement, power, torque. Fixed: `strokes = 4`
2. `gas`, with `cylinder_pressure`: pressure degree by degree. Fixed: `points = 120`
3. `turn`, with `crank_torque`: torque and energy that the flywheel must store. Fixed: `speed_fluctuation = 0.02`
4. `piston`, with `piston_design`: crown, skirt, play
5. `rings`, with `piston_rings`: rings. Fixed: `rings = 3`
6. `pin`, with `piston_pin`: piston pin
7. `rod`, with `connecting_rod`: section, fatigue, bolts. Fixed: `bolt_stress = 150000000.0`
8. `crank`, with `crankshaft`: crank pin, webs, journals. Fixed: `bending_stress = 150000000.0, shear_stress = 70000000.0, bearing_pressure = 25000000.0, web_t = 0.018, web_w = 0.06`
9. `wheel`, with `flywheel_size`: width, mass and burst speed of the flywheel
10. `head`, with `cylinder_head`: head and studs. Fixed: `studs = 4, stud_stress = 150000000.0`
11. `cool`, with `engine_cooling`: surface of the fins. Fixed: `efficiency = 0.25, type = "air", air_speed = 12`

Not computed: valves and camshaft: guided project engine_50cc; knock; oil pump and oil film of the bearings: journal_bearing; torsional vibration of the crankshaft; casting and machining of the parts.

### `small_generator`

Small generator compared: engine, gas turbine, fuel cell. Fuel that 500 W to a few kW need with a piston engine, a microturbine and a fuel cell, and why no set can feed itself.

Inputs:

- `power`: electric power wanted, W (example: `500`)
- `hours`: hours of use a day (example: `4`)
- `engine`: efficiency of the engine with its generator, measured or assumed (example: `0.16`)
- `wheel`: compressor wheel of the turbocharger, m (example: `0.06`)
- `cells`: cells of the fuel cell (example: `20`)

Steps:

1. `seconds`, with `math_eval`: seconds of a day of use. Formula: `h*3600`, h = `hours`
2. `piston`, with `fuel_generator`: propane for a piston engine, with its hot water. Fixed: `fuel = "propane", heat_share = 0.5`
3. `turbine`, with `microturbine`: a turbine made for this power. Fixed: `fuel = "propane", turbine_inlet = [900, "C"]`
4. `turbo`, with `microturbine`: what a car turbocharger gives without a recuperator. Fixed: `pressure_ratio = 2, recuperator = 0, compressor_efficiency = 0.74, turbine_efficiency = 0.67, heat_loss = 0.1, fuel = "propane"`
5. `cell`, with `fuel_cell`: hydrogen for a fuel cell
6. `loop`, with `energy_loop`: share that comes back if the set makes its own hydrogen. Fixed: `stages = [["fuel cell", 0.49], ["inverter", 0.95], ["battery", 0.9], ["electrolyser", 0.6]], energy = [1, "kWh"]`
7. `source`, with `hydrogen_source`: hydrogen from methane instead of water. Fixed: `source = "methane", generator_efficiency = 0.49`

Not computed: measured efficiency of the machine: ask the maker, or measure fuel and power; exhaust gas, noise and permits; burner of the turbine and its control; safety of hydrogen: guided project hydrogen_generator; blades, disc and wheel of the turbine: guided project gas_turbine_rotor.

### `home_energy_plan`

Energy plan of a house. Which source costs less for a house: solar, battery, cogeneration, stream, and the months without enough energy.

Inputs:

- `latitude`: latitude of the house, degrees, north positive (example: `45.5`)
- `longitude`: longitude, degrees, east positive (example: `9.5`)
- `panels`: power of the panels, W (example: `6000`)
- `tilt`: tilt of the roof, degrees (example: `25`)
- `azimuth`: direction of the roof: 0 south, 90 west, -90 east (example: `0`)
- `use`: consumption in a year, kWh (example: `4000`)
- `battery`: battery, kWh, 0 without (example: `10`)
- `buy`: price paid for a kWh of electricity (example: `0.35`)
- `sell`: price received for a kWh sold (example: `0.08`)
- `gas`: price of a kWh of gas (example: `0.12`)
- `cost_pv`: price of the panels, installed (example: `9000`)
- `cost_bat`: price of panels and battery, installed (example: `15000`)
- `incentive`: share of the price given back by the state (example: `0`)

Steps:

1. `bare`, with `pv_simulation`: production from the coordinates, without battery. Fixed: `battery = 0`
2. `sun`, with `pv_simulation`: the same with the battery
3. `used`, with `math_eval`: share used in the house without battery. Formula: `(e-g)/e`, e = `bare.yearly_energy`, g = `bare.to_grid`
4. `used_bat`, with `math_eval`: share used with the battery. Formula: `(e-g)/e`, e = `sun.yearly_energy`, g = `sun.to_grid`
5. `month`, with `math_eval`: consumption of a month. Formula: `u/12`, u = `use`
6. `year`, with `year_balance`: months in which the sun is not enough
7. `compare`, with `energy_cost`: cost of a kWh and years to pay back
8. `winter`, with `cogeneration`: a small cogenerator in the hours in which heat is needed. Fixed: `power = 1000, electric_efficiency = 0.25, heat_efficiency = 0.65, hours = 1500, cost = 12000, maintenance = 300`
9. `stream`, with `micro_hydro`: what a stream would give, if there is one. Fixed: `Q = [5, "L/s"], H = 20`
10. `stove`, with `heat_to_power`: electricity from a stove in a winter. Fixed: `type = "thermoelectric", heat = 8000, hot = [250, "C"], cold = 50, hours = 1500`

Not computed: real prices: three written offers; taxes and incentives of the year: ask an accountant; shadows, roof and grid connection; wind: measure it for a year first.

### `offgrid_solar`

Off-grid photovoltaic system with batteries. From the coordinates and the data sheets to strings, production, battery bank, cables and fuses.

Inputs:

- `latitude`: latitude, degrees, north positive (example: `45.5`)
- `longitude`: longitude, degrees, east positive (example: `9.5`)
- `tilt`: tilt of the panels, degrees (example: `25`)
- `azimuth`: direction: 0 south, 90 west, -90 east (example: `0`)
- `use`: consumption in a year, kWh (example: `6000`)
- `Voc`: open-circuit voltage of the module, V (example: `41.24`)
- `Vmp`: working voltage of the module, V (example: `34.8`)
- `Isc`: short-circuit current of the module, A (example: `14.35`)
- `beta`: temperature coefficient of Voc, share for each kelvin (-0.0022 for -0.22 %/K) (example: `-0.0022`)
- `tol`: tolerance of the data sheet on Voc and Isc, share (example: `0.03`)
- `module`: power of a module, W (example: `475`)
- `cold`: lowest temperature of the place, C (example: `-10`)
- `vmax`: highest open-circuit voltage of the inverter, V (example: `500`)
- `vlow`: lower limit of the MPPT, V (example: `120`)
- `vhigh`: upper limit of the MPPT, V (example: `450`)
- `imax`: highest current of each MPPT, A (example: `16`)
- `inputs`: number of MPPT of an inverter (example: `2`)
- `pmppt`: highest power of each MPPT, W (example: `4000`)
- `inverters`: number of inverters (example: `1`)
- `pinv`: power of an inverter, W (example: `6000`)
- `batteries`: number of batteries (example: `5`)
- `ebat`: energy of a battery, kWh (example: `4.8`)
- `vbat`: voltage of the bank, V (example: `48`)
- `vend`: lowest voltage of the bank, V (example: `43.5`)
- `irec`: recommended current of a battery, A (example: `80`)
- `ibat`: highest current of a battery, A (example: `100`)
- `lstring`: length of the cable from the panels, one way, m (example: `20`)
- `lbat`: length of the battery cable, one way, m (example: `2`)

Steps:

1. `string`, with `pv_string`: modules in series that the inverter bears in the cold. Fixed: `T_max = 70, strings_per_mppt = 1`
2. `power`, with `math_eval`: power of all the panels, W. Formula: `p*n`, p = `string.power_per_inverter`, n = `inverters`
3. `kwh`, with `math_eval`: usable energy of the batteries, kWh. Formula: `n*e*0.95`, n = `batteries`, e = `ebat`
4. `sun`, with `pv_simulation`: production of the year and share of the consumption. Fixed: `battery_efficiency = 0.88`
5. `load`, with `math_eval`: power of all the inverters, W. Formula: `p*n`, p = `pinv`, n = `inverters`
6. `day`, with `math_eval`: energy of a day, J. Formula: `u/365*3600000`, u = `use`
7. `bank`, with `battery_bank`: current, batteries needed, days without sun
8. `vstring`, with `math_eval`: working voltage of the string in the heat, V. Formula: `n*v`, n = `string.modules_in_series`, v = `string.Vmp_hot`
9. `cable_pv`, with `dc_line`: cable of a string. Fixed: `limit_percent = 1`
10. `cable_bat`, with `dc_line`: cable from the bank to each inverter. Fixed: `efficiency = 0.93, limit_percent = 1`

Not computed: current that the cable carries in its place: ampacity of the maker; earthing, surge protection and switches for direct current; shadows and wind load on the roof; connection to the grid and rules of the operator: a qualified installer signs the system.

### `shelter_ventilation`

Ventilation of a closed shelter. Air for the people, heat, over-pressure, filters and fan of a room that is closed in an emergency.

Inputs:

- `people`: people (example: `8`)
- `volume`: volume of the room, m3 (example: `50`)
- `fresh`: filtered air for each person, m3/h: 3 is the Swiss minimum, more in the heat (example: `6`)
- `equipment`: heat of machines and servers, W (example: `200`)
- `outside`: outside temperature, C (example: `25`)
- `walls`: heat that the walls let out, W/K (example: `60`)
- `over`: over-pressure wanted, Pa (example: `50`)
- `area`: area of the carbon bed, m2 (example: `0.17`)
- `depth`: depth of the carbon bed, m (example: `0.05`)

Steps:

1. `air`, with `shelter_air`: CO2, time without air, temperature. Fixed: `inside_limit = 32`
2. `valve`, with `overpressure_valve`: openings that keep the over-pressure
3. `carbon`, with `carbon_filter`: mass of carbon and contact time
4. `filters`, with `filter_train`: pressure and power of the fan. Fixed: `stages = [["coarse", 50, [500, "m3/h"], 1.5], ["carbon", 200, [150, "m3/h"], 1], ["HEPA", 250, [300, "m3/h"], 1]], duct_loss = 50`
5. `fan`, with `battery_bank`: hours of the fan on one battery. Fixed: `count = 1, energy_each = [4.8, "kWh"], efficiency = 0.9`

Not computed: certified filters and their tests: only those protect from toxic gas; tightness of doors and passages: measured with a manometer; blast, radiation and structure; batteries, engines and stoves stay out of the room; orders of the authorities in a real emergency.

### `rain_water_system`

Rain water for a house. Tank, share of the use, pump tank and disinfection of rain water.

Inputs:

- `roof`: roof that collects, m2 (example: `100`)
- `rain`: rain of the twelve months, mm, January first (example: `[60, 60, 70, 90, 110, 90, 80, 90, 110, 100, 90, 70]`)
- `tank`: tank, m3 (example: `10`)
- `use`: use in a day, m3 (example: `0.3`)
- `dry`: longest spell without rain, days (example: `30`)
- `flow`: flow of the pump, m3/s or [value, "L/min"] (example: `[40, "L/min"]`)

Steps:

1. `balance`, with `rain_tank`: water of the year, dry spell, roof needed
2. `vessel`, with `pressure_tank`: pressure tank of the pump. Fixed: `p_on = [2, "bar"], p_off = [3.5, "bar"]`
3. `chlorine`, with `water_disinfection`: chlorine for the whole tank, only in an emergency. Fixed: `residual = 0.5, demand = 1.5`
4. `light`, with `water_disinfection`: ultraviolet lamp on the line. Fixed: `uv_nominal_flow = [38, "L/min"], uv_power = 60`

Not computed: rain water is not drinking water: analysis and health authority; no pipe in common with the mains: free outlet; filters before the lamp, 20 and 5 um; frost and pipes: fluid_pipe and pump_system.

### `small_router`

Small milling machine for aluminium. Cutting force, stiffness of the gantry, rails, screw and motor of a small CNC machine.

Inputs:

- `tool`: diameter of the tool, m (example: `0.006`)
- `teeth`: teeth of the tool (example: `2`)
- `rpm`: speed of the spindle, rpm (example: `18000`)
- `feed`: feed, m/s or [value, "mm/min"] (example: `[1200, "mm/min"]`)
- `depth`: depth of the cut, m (example: `0.001`)
- `width`: width of the cut, m (example: `0.003`)
- `span`: span of the gantry, m (example: `0.35`)
- `I`: second moment of area of the gantry, m4 (example: `6e-07`)
- `J`: torsion constant of the gantry, m4 (example: `8e-07`)
- `offset`: distance of the tool below the gantry, m (example: `0.1`)
- `mass`: moving mass, kg (example: `10`)
- `lead`: lead of the screw, m (example: `0.005`)
- `rapid`: rapid speed, m/s (example: `0.05`)
- `hold`: holding torque of the stepper, N m (example: `1.9`)

Steps:

1. `cut`, with `milling_force`: force and power of the spindle. Fixed: `material = "aluminium"`
2. `design`, with `math_eval`: design force: twice the peak, N. Formula: `2*f`, f = `cut.force_peak`
3. `gantry`, with `gantry_stiffness`: how much the tool moves. Fixed: `E = 70000000000.0, limit = 5e-05`
4. `rails`, with `rail_load`: load of the carriages. Fixed: `rail_spacing = 0.12, carriage_spacing = 0.1, C = 5000, C0 = 8000`
5. `axis`, with `axis_drive`: torque of the motor and lost steps. Fixed: `type = "screw", acceleration = 0.5, motor_current = 2.8, inductance = 0.0032, resistance = 1.1, supply_voltage = 36`

Not computed: joints, spindle holder and tool: the real machine is softer; vibration and chatter: tool_deflection and a tap test; chips, coolant, guards and emergency stop; tolerances of the assembly.

### `printed_snap_box`

3D-printed box with a snap lid. Walls, snap hooks, play of the lid and screws of a printed box that opens and closes.

Inputs:

- `material`: plastic: PLA, PETG, ABS, ASA or PC (example: `"PETG"`)
- `nozzle`: diameter of the nozzle, m (example: `0.0004`)
- `layer`: layer height, m (example: `0.0002`)
- `size`: longest inside dimension of the box, m (example: `0.12`)
- `arm`: length available for the snap arm, m (example: `0.02`)
- `undercut`: how far the hook holds, m (example: `0.001`)
- `width`: width of a hook, m (example: `0.008`)
- `hooks`: number of hooks (example: `2`)
- `screw`: screw that holds the board inside, M2 to M6 (example: `"M3"`)
- `hole_error`: how much smaller a printed hole comes out, m (measure a test piece) (example: `0.0002`)

Steps:

1. `wall`, with `print_wall`: wall made of whole perimeters. Fixed: `use = "functional"`
2. `hook`, with `snap_arm`: thickness of the hook, strain, forces to close and to open. Fixed: `use = "often"`
3. `hook_lines`, with `print_wall`: the hook too is made of whole perimeters: take the nearest value below thickness_max. Fixed: `use = "visual"`
4. `lid`, with `print_hole`: play between the lid and the box: use the clearance, not the diameter. Fixed: `fit = "sliding", shaft = "printed", hole_error = 0`
5. `size`, with `print_size`: shrinkage on the longest side
6. `post`, with `print_screw`: hole and post for the screws of the board
7. `slot`, with `print_overhang`: the slot above the hook is a bridge

Rules for the shape:

- Print the hooks lying: the layers must run along the arm. If the box stands upright, make the hooks as separate parts or bend the wall sideways.
- Fillet at the root of the hook of half its thickness; no sharp corner.
- Entry slope 30 degrees; return slope 45 degrees if it must open, 90 if it must never open.
- A stop behind the hook limits the bending; when closed the hook is free of stress.
- A step all around, not the hooks, centres the lid; round the vertical corners, 2 mm or more, against warping.
- Chamfer the lower edge by 0.3-0.5 mm: the first layer comes out wider.

Not computed: impact when the box falls; dust and water: a seal needs its own groove; heat of the electronics.

### `printed_load_bracket`

3D-printed bracket for a constant load. Is a printed bracket strong enough for years, how to orient it, and which screws?

Inputs:

- `material`: plastic: PLA, PETG, ABS, ASA or PC (example: `"PETG"`)
- `force`: load, N (example: `40`)
- `arm`: distance of the load from the wall, m (example: `0.08`)
- `b`: width of the bracket, m (example: `0.03`)
- `h`: height at the root, m (example: `0.03`)
- `infill`: infill, share from 0 to 1 (example: `0.3`)
- `notch`: stress concentration at the root: 1.5 with a good fillet, 3 with a sharp corner (example: `1.5`)
- `spacing`: vertical distance between the upper screw and the lower edge, m (example: `0.05`)
- `screw`: screw, M2 to M12 (example: `"M5"`)
- `temperature`: highest temperature of use, C (example: `40`)
- `nozzle`: diameter of the nozzle, m (example: `0.0004`)
- `layer`: layer height, m (example: `0.0002`)

Steps:

1. `wall`, with `print_wall`: structural wall. Fixed: `use = "structural"`
2. `root`, with `print_strength`: root with the layers along the arm: this is the design. Fixed: `load_type = "sustained", layers = "along"`
3. `wrong`, with `print_strength`: the same bracket printed so that the load opens the layers: to compare. Fixed: `load_type = "sustained", layers = "across"`
4. `side`, with `print_orientation`: which axis must be vertical: x along the arm, y sideways, z upwards. Fixed: `load_type = "sustained"`
5. `pull`, with `math_eval`: pull on the upper screw, N. Formula: `F*L/a`, F = `force`, L = `arm`, a = `spacing`
6. `head`, with `print_screw`: plastic under the washer of the upper screw. Fixed: `method = "through", load_type = "sustained"`
7. `brace`, with `print_overhang`: a brace under the arm prints without support up to this angle. Fixed: `angle_deg = 45`

Rules for the shape:

- Lay the bracket on its side: the layers follow the L from the wall to the load.
- Fillet the inner corner with a radius of at least half the thickness, better a triangular brace.
- Put material far from the centre: more perimeters and more height before more infill.
- Solid plastic (perimeters only) around the screws, a wide washer or a metal sleeve under each head.
- Hang twice the load for some days before use; for a load above people use metal.

Not computed: anchors in the wall: use the operations for anchors; shocks and vibration; sunlight and ageing.

### `printed_shaft_joint`

Printed knob, wheel or pulley on a metal shaft. Hold a shaft and a bearing in a printed part: press fit, screw on a flat, and holes to draw.

Inputs:

- `material`: plastic: PLA, PETG, ABS, ASA or PC (example: `"PETG"`)
- `d`: diameter of the shaft, m (example: `0.008`)
- `D`: outside diameter of the hub, m (example: `0.024`)
- `L`: length of the hub, m (example: `0.015`)
- `torque`: torque to transmit, N m (example: `0.5`)
- `bearing`: outside diameter of the bearing, m (example: `0.022`)
- `bearing_width`: width of the bearing, m (example: `0.007`)
- `bearing_hub`: outside diameter of the plastic around the bearing, m (example: `0.032`)
- `screw`: screw on the flat of the shaft, M2 to M6 (example: `"M4"`)
- `hole_error`: how much smaller a printed hole comes out, m (measure a test piece) (example: `0.0002`)
- `temperature`: highest temperature of use, C (example: `40`)

Steps:

1. `press`, with `print_press_fit`: does friction alone hold the torque after creep?
2. `share`, with `math_eval`: torque asked / torque held by the press fit: above 1 the screw is needed. Formula: `T/H`, T = `torque`, H = `press.holding_torque`
3. `hole`, with `print_hole`: hole for the shaft. Fixed: `fit = "snug"`
4. `push`, with `math_eval`: force of the screw on the flat of the shaft, N. Formula: `2*T/d`, T = `torque`, d = `d`
5. `nut`, with `print_screw`: nut in a pocket of the hub against that force. Fixed: `method = "nut", axis = "horizontal"`
6. `seat`, with `print_hole`: seat of the bearing. Fixed: `fit = "snug"`
7. `seat_force`, with `print_press_fit`: largest interference of the seat of the bearing
8. `heat`, with `print_size`: play lost or gained with the temperature against steel. Fixed: `T_min = 0, alpha_other = 1.2e-05`

Rules for the shape:

- Print with the axis of the hole vertical: the hub is made of closed rings.
- A flat, a square or a key carries the torque; friction in plastic fades with time.
- Print the test holes first and keep the measured error for that plastic and that printer.
- Chamfer the entry by 0.5 mm; stop the bearing with a shoulder that touches only its outer ring.
- Three thin ribs in the hole that crush give a better press fit than an exact diameter.

Not computed: teeth of a printed gear or pulley; heat of a motor shaft; balance at high speed.

### `printed_water_vessel`

3D-printed container for water, outdoors. Wall and bottom of a round container, leaks, sun and movement with the temperature.

Inputs:

- `material`: plastic: PLA, PETG, ABS, ASA or PC (example: `"ASA"`)
- `nozzle`: diameter of the nozzle, m (example: `0.0004`)
- `layer`: layer height, m (example: `0.0002`)
- `depth`: depth of the water, m (example: `0.3`)
- `d`: inside diameter, m (example: `0.2`)
- `wall`: thickness wanted for the wall, m (example: `0.004`)
- `bottom`: thickness of the bottom, m (example: `0.008`)
- `E`: elastic modulus of the plastic, Pa (example: `2380000000.0`)
- `fixing`: distance between the outer screws of the support, m (example: `0.25`)
- `T_min`: lowest temperature, C (example: `-10`)
- `T_max`: highest temperature in the sun, C (example: `50`)

Steps:

1. `pressure`, with `math_eval`: pressure at the bottom, Pa. Formula: `1000*9.81*h`, h = `depth`
2. `wall`, with `print_wall`: watertight wall. Fixed: `use = "watertight"`
3. `shell`, with `pressure_vessel`: stress in the wall
4. `radius`, with `math_eval`: radius, m. Formula: `d/2`, d = `d`
5. `base`, with `plate_bending`: bottom resting on its edge: stress in the middle, along the layers. Fixed: `shape = "circle", support = "simply_supported", nu = 0.35`
6. `soft`, with `math_eval`: how fast the bending of the wall fades with the height, 1/m. Formula: `(3*(1-v**2))**(1/4)/sqrt(r*t)`, v = `0.35`, r = `radius`, t = `wall.wall`
7. `ratio`, with `math_eval`: stiffness of the wall against the bottom. Formula: `2*k*r*(t/h)**3/(1+v)`, k = `soft`, r = `radius`, t = `wall.wall`, h = `bottom`, v = `0.35`
8. `corner`, with `math_eval`: bending stress of the wall where it meets the bottom, Pa: it opens the layers. Formula: `6*(c*p*r**2/8+p/(2*k**2))/(1+c)/t**2`, c = `ratio`, p = `pressure`, r = `radius`, k = `soft`, t = `wall.wall`
9. `layers`, with `print_orientation`: printed upright, look at the axis z: the ring stress is in the layers, the bending in the corner is across them. Fixed: `load_type = "sustained"`
10. `strip`, with `math_eval`: force that gives the same stress in the strip, N. Formula: `s*0.01*h`, s = `base.sigma_max`, h = `bottom`
11. `floor`, with `print_strength`: strip of the bottom 1 cm wide with the stress of the step base, along the layers. Fixed: `load = "tension", b = 0.01, load_type = "sustained"`
12. `move`, with `print_size`: slots for the screws against a steel support. Fixed: `alpha_other = 1.2e-05`

Rules for the shape:

- ASA outdoors; PETG only in the shade or in a light colour; not PLA: it softens in the sun and ages in the wet.
- Print it upright, round, with one closed line for each perimeter: seams and square corners are where it leaks.
- Fillet between wall and bottom of at least the thickness of the wall.
- Holes for pipes: a flat face with a rubber seal and a nut on both sides, never a thread alone.
- Leave room for ice, or empty it in winter; fill it for a day before use.
- Not for drinking water: layer lines hold dirt and the plastic may not be certified.

Not computed: ageing in the sun: published losses go from 0 to 40 % of the strength; wind and impact; pressure from a pump: do not use a printed vessel.

### `multi_tool_base`

Base of a machine with exchangeable heads. One frame and three axes that print, cut with a laser and mill lightly: are the shafts, the frame, the motors and the bed enough?

Inputs:

- `width`: distance between the posts, x, m (example: `0.5`)
- `depth`: distance between the posts, y, m (example: `0.5`)
- `height`: height of the frame, m (example: `0.6`)
- `area`: area of the section of the profile, m2 (example: `0.00064`)
- `inertia`: second moment of area of the profile, m4 (example: `9e-08`)
- `torsion`: torsion constant of the profile, m4 (example: `1.4e-08`)
- `span`: free length of the round shafts, m (example: `0.39`)
- `d`: diameter of the round shafts, m (example: `0.02`)
- `bushing`: distance between the two bushings of a shaft, m (example: `0.06`)
- `C`: dynamic rating of a bushing, N (example: `1370`)
- `head`: mass of the heaviest head with its carriage, kg (example: `2.5`)
- `tool`: diameter of the end mill, m (example: `0.006`)
- `teeth`: teeth of the end mill (example: `2`)
- `rpm`: speed of the spindle, rpm (example: `12000`)
- `feed`: feed, mm/min (example: `600`)
- `cut`: depth of cut, m (example: `0.001`)
- `cut_w`: width of cut, m (example: `0.003`)
- `limit`: bending allowed at the tool, m (example: `5e-05`)
- `speed`: fastest move, m/s (example: `0.15`)
- `acc`: acceleration, m/s2 (example: `2`)
- `pulley`: pitch diameter of the pulley, m (example: `0.01273`)
- `holding`: holding torque of the motor, N m (example: `1.9`)
- `current`: peak current of the motor, A (example: `2.8`)
- `ohm`: resistance of a phase, ohm (example: `1.1`)
- `henry`: inductance of a phase, H (example: `0.0036`)
- `volt`: supply of the drivers, V (example: `36`)
- `rth`: thermal resistance of the motor driver to the air, K/W (example: `25`)
- `bed_w`: width of the heated bed, m (example: `0.35`)
- `bed_l`: length of the heated bed, m (example: `0.35`)
- `bed_t`: temperature of the bed, K or [value, "C"] (example: `[100, "C"]`)
- `bed_m`: mass of the bed with the glass, kg (example: `1.6`)
- `warm`: heating time wanted, s (example: `420`)

Steps:

1. `cut`, with `milling_force`: force of the hardest job: it sizes the machine. Fixed: `material = "aluminium"`
2. `milling`, with `shaft_guide`: bending of the shafts at the peak of the cut
3. `weight`, with `math_eval`: weight of the head. Formula: `m*9.80665`, m = `head`
4. `carry`, with `shaft_guide`: bending under the weight of the head, and life of the bushings
5. `frame`, with `frame_vibration`: lowest natural frequency of the frame with the head at the top. Fixed: `members = [[1, 5], [2, 6], [3, 7], [4, 8], [5, 6], [6, 7], [7, 8], [8, 5]], supports = [[1, 1, 1, 1, 1, 1, 1], [2, 1, 1, 1, 1, 1, 1], [3, 1, 1, 1, 1, 1, 1], [4, 1, 1, 1, 1, 1, 1]], E = 70000000000.0, nu = 0.33, rho = 2700, divisions = 3`
6. `drive`, with `axis_drive`: torque and lost steps of the belt axis. Fixed: `type = "belt"`
7. `motor`, with `stepper_heat`: temperature of a NEMA 23 motor. Fixed: `size = "NEMA23", length = 0.076`
8. `driver`, with `stepper_driver`: heat of the driver: above its limit it shuts down and steps are lost. Fixed: `driver = "other", R_on = 0.05, T_room = [40, "C"]`
9. `bed`, with `heated_bed`: power of the bed. Fixed: `voltage = 230`

Rules for the shape:

- Drill the frame from the start for round shafts and for linear rails: the second version then keeps the base.
- The hardest head sizes the base: if milling metal is not needed, say so and the machine becomes light and cheap.
- Shafts in the middle of their travel bend with the cube of the length: shorten the free span before thickening them.
- Close the frame with panels or diagonals: they raise the natural frequency more than thicker profiles.
- Choose the controller for the largest number of axes wanted, the fourth and fifth included.

Not computed: clearance of the bushings and stiffness of the corners: measured; kinematics and firmware of the fourth and fifth axis: five_axis gives the positions; dust, chips and coolant on belts and shafts; electrical safety of the bed on mains voltage: a qualified electrician.

### `exchangeable_print_head`

Exchangeable print head: mount, hot end, air, motor. A head that goes on and off a machine in the same place: size the mount, the heater, the cooling air and the motor.

Inputs:

- `mass`: mass of the head, kg (example: `0.9`)
- `acc`: acceleration of the machine, m/s2 (example: `5`)
- `push`: force on the nozzle sideways, N (example: `10`)
- `arm`: distance of the nozzle from the plane of the balls, m (example: `0.07`)
- `ball`: diameter of the balls of the mount, m (example: `0.01`)
- `radius`: radius of the circle of the balls, m (example: `0.035`)
- `material`: plastic: PLA, PETG, ABS, ASA, PC or PA (example: `"PETG"`)
- `speed`: printing speed, m/s (example: `0.06`)
- `line`: width of the line, m (example: `0.00045`)
- `layer`: layer height, m (example: `0.0002`)
- `melt`: length of the heated channel, m (example: `0.02`)
- `heater`: power of the heater, W (example: `40`)
- `curve`: curve of the fan, rows [m3/s, Pa] from zero flow to zero pressure (example: `[[0, 55], [0.004, 38], [0.008, 24], [0.0118, 0]]`)
- `fans`: number of fans side by side (example: `2`)
- `outlet`: area of the outlet of the duct, m2 (example: `0.0012`)
- `losses`: losses of the duct: 0.2 smooth, 0.5 usual, 1.5 with bends (example: `0.5`)
- `air`: air speed wanted on the part, m/s (example: `5`)
- `current`: peak current of the extruder motor, A (example: `1.0`)
- `ohm`: resistance of a phase, ohm (example: `2.4`)
- `length`: length of the motor, m (example: `0.034`)

Steps:

1. `side`, with `math_eval`: side force on the mount, N. Formula: `m*a + F`, m = `mass`, a = `acc`, F = `push`
2. `weight`, with `math_eval`: weight that pulls the head off, N. Formula: `m*9.80665`, m = `mass`
3. `mount`, with `kinematic_coupling`: preload that keeps the head seated
4. `melt`, with `hotend_power`: heater and melt zone
5. `air`, with `fan_duct`: air speed on the part
6. `motor`, with `stepper_heat`: temperature of the extruder motor. Fixed: `size = "NEMA17"`

Rules for the shape:

- The same three balls and grooves on every head: printing, laser, gripper and probe go back to the same place.
- Keep the nozzle close to the plane of the balls: the arm multiplies the side force.
- A duct tapers smoothly to the outlet, with a radius of at least one duct width in the bends; two outlets facing each other cool better than one.
- The outlet points just below the nozzle, never at the heated block.
- Test the duct with a flow simulation, then put the measured drop in known_flow and known_drop.
- Leave room for the electrical connector and give each head a code that the controller reads.

Not computed: shape of the duct and of the mount: a drawing and a flow simulation; dripping between two nozzles and their height difference: a wiper and a calibration; repeatability of the mount: measured with a dial gauge.

### `engine_first_start_check`

Four-stroke engine: checks before the first start. Do the parts of the engine fit together, will it knock, does the shaft resonate, is there enough oil?

Inputs:

- `bore`: bore, m (example: `0.07`)
- `stroke`: stroke, m (example: `0.055`)
- `rod`: length of the rod between the centres, m (example: `0.095`)
- `rpm`: highest speed, rpm (example: `3600`)
- `height`: height of the piston above the centre of the pin, m (example: `0.03`)
- `deck`: distance from the axis of the shaft to the deck, m (example: `0.1527`)
- `gasket`: thickness of the pressed gasket, m (example: `0.001`)
- `skirt`: length of the piston below the centre of the pin, m (example: `0.02`)
- `web`: outer radius of the counterweights, m (example: `0.038`)
- `chamber`: volume of the chamber in the head, m3 (example: `2.2e-05`)
- `lift_in`: lift of the intake valve, m (example: `0.007`)
- `lift_ex`: lift of the exhaust valve, m (example: `0.0065`)
- `io`: intake opens, deg before the top (example: `10`)
- `ic`: intake closes, deg after the bottom (example: `40`)
- `eo`: exhaust opens, deg before the bottom (example: `45`)
- `ec`: exhaust closes, deg after the top (example: `10`)
- `pocket`: depth of the pockets in the piston, m (example: `0.0015`)
- `octane`: octane number of the fuel (example: `95`)
- `spark`: ignition at 1200 rpm, deg from the top dead centre, negative before (example: `-5`)
- `wheel`: inertia of the flywheel, kg m2 (example: `0.0886`)
- `crank`: inertia of the crank with part of the rod, kg m2 (example: `0.004`)
- `load`: inertia of the driven side, kg m2 (example: `0.002`)
- `journal`: diameter of the main journals, m (example: `0.0255`)
- `l1`: shaft between flywheel and crank, m (example: `0.06`)
- `l2`: shaft between crank and load, m (example: `0.12`)
- `power`: power, W (example: `4760`)
- `land`: length of one half of a main bearing, m (example: `0.009`)
- `play`: clearance of the main bearings on the diameter, m (example: `3e-05`)

Steps:

1. `fit`, with `engine_layout`: clearances and compression ratio
2. `gas`, with `cylinder_pressure`: pressure with the real compression ratio. Fixed: `points = 120`
3. `knock`, with `knock_margin`: knock at the highest speed
4. `slow_gas`, with `cylinder_pressure`: pressure at a third of the speed. Fixed: `n = [1200, "rpm"], points = 120`
5. `slow_knock`, with `knock_margin`: knock at 1200 rpm: at low speed the gas has more time, so the spark comes later. Fixed: `n = [1200, "rpm"]`
6. `twist`, with `torsional_vibration`: critical speeds of the shaft
7. `oil`, with `engine_oil`: pump and oil. Fixed: `bearings = 2, mu = 0.01`

Rules for the shape:

- Size the parts with engine_four_stroke_parts, then come back here with the drawn dimensions.
- Turn the first engine by hand with clay on the piston before any fuel.
- Screws of the rod: take a real size with tested preload, never the bare minimum of the formula.
- The spark must come later at low speed: an engine that does not knock at full speed can knock when it is pulled down.
- Give every inner corner of a milled part a radius larger than the end mill (milled_part).

Not computed: casting, heat treatment and grinding of the parts; deformation of head and cylinder when hot: finite elements and measurements; emissions and approval; first start: protected test bench, remote stop, extinguisher, nobody beside the engine.

### `ball_screw_axis`

Axis with a ball screw. Which ball screw, supports and coupling move a load along an axis, and how much does it give?

Inputs:

- `mass`: moving mass, kg (example: `30`)
- `force`: working force along the axis, N (example: `500`)
- `mu`: friction of the guides (example: `0.01`)
- `lead`: lead of the screw, m (example: `0.005`)
- `root`: root diameter of the screw, m (example: `0.0169`)
- `length`: free length between the supports, m (example: `0.5`)
- `C`: dynamic rating of the nut, N (example: `13100`)
- `nut`: stiffness of the nut, N/m (example: `300000000.0`)
- `support`: stiffness of the fixed bearing, N/m (example: `150000000.0`)
- `preload`: preload of the nut, N (example: `600`)
- `rpm`: highest speed, rpm (example: `2000`)
- `acc`: acceleration, m/s2 (example: `3`)
- `warm`: warming of the screw, K (example: `8`)
- `torque`: rated torque of the motor, N m (example: `1.3`)
- `J_motor`: inertia of the motor, kg m2 (example: `3e-05`)
- `J_load`: inertia of the screw with the load seen from it, kg m2 (example: `6e-05`)
- `coupling`: torsional stiffness of the coupling, N m/rad (example: `1500`)
- `rated`: rated torque of the coupling, N m (example: `5`)

Steps:

1. `push`, with `math_eval`: largest force on the nut: work, acceleration, friction. Formula: `f+m*a+m*9.80665*u`, f = `force`, m = `mass`, a = `acc`, u = `mu`
2. `screw`, with `linear_motion`: life, buckling, critical speed, stiffness and growth with heat. Fixed: `kind = "screw", support = "fixed_supported"`
3. `turn`, with `math_eval`: torque at the screw with the drag of the preload. Formula: `a+b`, a = `screw.torque`, b = `screw.preload_torque`
4. `joint`, with `shaft_coupling`: size of the coupling and torsional resonance
5. `margin`, with `math_eval`: rated torque of the motor over the torque needed: 1.3 or more. Formula: `t/n`, t = `torque`, n = `turn`

Rules for the shape:

- Fix one end with two angular bearings and let the other slide: the heat needs room.
- A shorter lead gives force and resolution, a longer one speed: the critical speed decides on long axes.
- Measure the position on the slide, not on the motor, when a few hundredths matter.

Not computed: life of the guides: rail_load; tuning of the drive; lead error of the screw: from its class.

### `bolted_joint_vdi`

Preloaded bolts of a flange under a changing force. Which bolts and which torque hold a flange pulled by a force that changes?

Inputs:

- `force`: largest pull on the whole flange, N (example: `60000`)
- `low`: smallest pull on the whole flange, N (example: `0`)
- `bolts`: number of bolts (example: `6`)
- `size`: thread (example: `"M12"`)
- `grade`: class of the bolts (example: `"10.9"`)
- `clamp`: thickness clamped by a bolt, m (example: `0.04`)
- `seal`: clamping force that must stay under each bolt, N (example: `4000`)
- `engaged`: depth of thread in the part, m (example: `0.018`)
- `strength`: tensile strength of the threaded part, Pa (example: `360000000.0`)
- `mu`: friction of thread and head (example: `0.12`)

Steps:

1. `each`, with `math_eval`: largest pull of a bolt. Formula: `f/n`, f = `force`, n = `bolts`
2. `least`, with `math_eval`: smallest pull of a bolt. Formula: `f/n`, f = `low`, n = `bolts`
3. `joint`, with `bolted_joint`: preload, torque, force left, fatigue of the bolt. Fixed: `tapped = "yes"`
4. `thread`, with `thread_shear`: the thread in the part must not strip. Fixed: `Rm_screw = 1040000000.0`

Rules for the shape:

- A long thin bolt feels less of the changing force than a short thick one: use sleeves.
- Tighten crosswise in three rounds. Tighten again after the first warm run if there is a gasket.

Not computed: eccentric load and prying of a thin flange; gasket: flange_bolts; relaxation at high temperature.

### `helical_gear_pair`

Pair of helical gears. Do these gears carry the torque, how are they measured, and what do they ask of the bearings?

Inputs:

- `m`: normal module, m (example: `0.0025`)
- `z1`: teeth of the pinion (example: `21`)
- `z2`: teeth of the wheel (example: `63`)
- `beta`: helix angle, degrees (example: `12`)
- `x1`: profile shift of the pinion (example: `0.3`)
- `x2`: profile shift of the wheel (example: `0.0`)
- `b`: face width, m (example: `0.03`)
- `T`: torque of the pinion, N m (example: `90`)
- `rpm`: speed of the pinion, rpm (example: `1450`)
- `KA`: application factor: 1 even, 1.25 light shocks, 1.75 heavy (example: `1.25`)
- `root`: bending limit of the steel sigma_F_lim, Pa (example: `430000000.0`)
- `flank`: contact limit of the steel sigma_H_lim, Pa (example: `1500000000.0`)
- `play`: thinning of each tooth for the play, m (example: `5e-05`)
- `side`: distance of the gear from each bearing, m (example: `0.03`)
- `C`: dynamic rating of the bearing, N (example: `29600`)
- `C0`: static rating of the bearing, N (example: `16600`)

Steps:

1. `shape`, with `gear_tooth`: centre distance, play and the measures for the workshop
2. `strength`, with `gear_strength`: safety of root and flank
3. `forces`, with `gear_spur`: forces between the teeth
4. `radial`, with `math_eval`: radial load of the worse bearing, gear in the middle, tilting of the axial force added. Formula: `sqrt(t^2+r^2)/2+a*d/2/(2*s)`, t = `forces.Ft`, r = `forces.Fr`, a = `forces.Fa`, d = `forces.d1`, s = `side`
5. `bearing`, with `bearing_life`: life of the bearing that takes the thrust. Fixed: `type = "ball"`

Rules for the shape:

- Shift the pinion by 0.2 to 0.5: stronger root and no undercut below 17 teeth.
- Make the pinion 5 mm wider than the wheel.
- Use a coprime number of teeth: each tooth meets all the others.

Not computed: heat and oil of the gearbox; stiffness of the shafts, that spreads the load on the width; certification to ISO 6336 or AGMA.

### `engine_valvetrain`

Valve train of an engine. Does the valve follow the cam and does the spring last at the highest speed?

Inputs:

- `rpm`: highest speed of the crankshaft, rpm (example: `7500`)
- `lift`: valve lift, m (example: `0.005`)
- `duration`: opening, degrees of the crankshaft with the ramps (example: `250`)
- `mass`: moving mass: valve, retainer, bucket, a third of the spring, kg (example: `0.04`)
- `base`: base radius of the cam, m (example: `0.014`)
- `width`: width of the cam, m (example: `0.009`)
- `wire`: wire of the spring, m (example: `0.0026`)
- `D`: mean diameter of the spring, m (example: `0.0185`)
- `coils`: active coils (example: `5.5`)
- `G`: shear modulus, Pa (example: `81500000000.0`)
- `preload`: spring force with the valve closed, N (example: `90`)
- `Rm`: strength of the wire, Pa (example: `1950000000.0`)

Steps:

1. `half`, with `math_eval`: rise of the cam: half of the opening, and the camshaft turns at half speed. Formula: `d/4`, d = `duration`
2. `camshaft`, with `math_eval`: speed of the camshaft, rpm. Formula: `n/2`, n = `rpm`
3. `beat`, with `math_eval`: valve openings a second. Formula: `n/60`, n = `camshaft`
4. `spring`, with `spring_helical`: stiffness and natural frequency of the spring. Fixed: `rho = 7850`
5. `cam`, with `cam_profile`: acceleration, contact, smallest radius with a flat bucket. Fixed: `law = "valve", follower = "flat"`
6. `open`, with `math_eval`: spring force with the valve open. Formula: `p+k*h`, p = `preload`, k = `spring.k`, h = `lift`
7. `fatigue`, with `spring_helical`: fatigue and surge of the spring. Fixed: `peened = "yes", rho = 7850`

Rules for the shape:

- Leave 1 mm between the coils at full lift.
- If the valve leaves the cam, lighten the parts before stiffening the spring.

Not computed: stiffness of rockers and rods; oil and hardness of the cam; clearance and its ramps; contact between valves and piston: engine_layout.

### `crane_beam`

Lifting beam with slings. Which profile, welds and slings lift a load hung under a beam?

Inputs:

- `load`: mass to lift, kg (example: `1500`)
- `span`: distance between the two lifting points of the beam, m (example: `2.5`)
- `kick`: dynamic factor: 1.3 for a workshop hoist (example: `1.3`)
- `fy`: yield strength of the steel, Pa (example: `235000000.0`)
- `safe`: safety on the yield strength (example: `2.5`)
- `angle`: angle of the upper slings from the vertical, degrees (example: `30`)
- `a`: throat of the lug welds, m (example: `0.005`)
- `lug`: length of the lug along the beam, m (example: `0.08`)

Steps:

1. `force`, with `math_eval`: force of the load with its shock. Formula: `m*9.80665*k`, m = `load`, k = `kick`
2. `modulus`, with `math_eval`: section modulus needed, load in the middle. Formula: `f*l/4/(s/n)`, f = `force`, l = `span`, s = `fy`, n = `safe`
3. `beam`, with `steel_profile`: lightest profile. Fixed: `series = "HEA"`
4. `bend`, with `beam_calc`: deflection. Fixed: `support = "simply_supported", load = "point", E = 210000000000.0`
5. `slings`, with `sling_load`: force in the upper slings, and push along the beam. Fixed: `legs = 2`
6. `weld`, with `weld_group`: welds of the middle lug, 12 mm thick. Fixed: `x = 0.006, y = 0.04, steel = "S235"`

Rules for the shape:

- Hang the load in the middle and mark the largest mass on the beam.
- Weld the lug along the web, never across a flange alone.

Not computed: lateral buckling of a long beam; fatigue of a beam used many times a day; the load test and the marking that the law asks for.

### `clamp_hub_drive`

Hub on a shaft without a key. Split hub, press fit or key: which one carries the torque?

Inputs:

- `T`: torque, N m (example: `25`)
- `d`: shaft diameter, m (example: `0.02`)
- `D`: outer diameter of the hub, m (example: `0.04`)
- `L`: length of the hub, m (example: `0.03`)
- `screws`: screws across the slit (example: `2`)
- `size`: size of the screws (example: `"M6"`)
- `mu`: friction between hub and shaft (example: `0.12`)
- `delta`: interference of the press fit, m (example: `2.5e-05`)
- `Rz`: roughness of hub and shaft Rz, m (example: `4e-06`)
- `fy`: yield strength of the hub, Pa (example: `355000000.0`)

Steps:

1. `clamp`, with `shaft_coupling`: split hub closed by screws. Fixed: `kind = "clamp"`
2. `press`, with `interference_fit`: press fit, and heating to mount it. Fixed: `E_hub = 205000000000.0, nu_hub = 0.3, alpha_hub = 1.15e-05, clearance = 2e-05`
3. `reserve`, with `math_eval`: torque of the press fit over the torque needed. Formula: `t/n`, t = `press.T`, n = `T`
4. `key`, with `key_joint`: the same torque with a key 6 x 6. Fixed: `kind = "key", b = 0.006, h = 0.006`

Rules for the shape:

- A clamped hub can be moved and has no play: good for motors that reverse.
- Degrease the shaft: oil halves the torque.
- A key loosens when the torque changes sign at every turn.

Not computed: fatigue of the shaft at the edge of the hub; conical locking rings: from the catalogue.

### `flywheel_inertia`

Flywheel made of simple bodies. Mass, inertia and stored energy of a wheel with rim, disc and hub, and the time to start it.

Inputs:

- `R`: outer radius, m (example: `0.15`)
- `rim`: inner radius of the rim, m (example: `0.12`)
- `width`: width of the rim, m (example: `0.05`)
- `web`: thickness of the disc, m (example: `0.01`)
- `hub`: radius of the hub, m (example: `0.03`)
- `bore`: radius of the bore, m (example: `0.0125`)
- `rho`: density, kg/m3 (example: `7200`)
- `rpm`: speed, rpm (example: `1500`)
- `T`: torque of the motor, N m (example: `10`)
- `strength`: tensile strength of the material, Pa (example: `250000000.0`)

Steps:

1. `body`, with `composite_properties`: mass and inertia of rim, disc and hub. Fixed: `length_unit = "m"`
2. `energy`, with `math_eval`: stored energy, J. Formula: `j*(n*pi/30)^2/2`, j = `body.inertia.2.2`, n = `rpm`
3. `start`, with `math_eval`: time to reach the speed, s. Formula: `j*n*pi/30/t`, j = `body.inertia.2.2`, n = `rpm`, t = `T`
4. `stress`, with `math_eval`: hoop stress of the rim, Pa. Formula: `r*(n*pi/30*x)^2`, r = `rho`, n = `rpm`, x = `R`
5. `margin`, with `math_eval`: strength over stress: at least 8 for cast iron. Formula: `s/t`, s = `strength`, t = `stress`

Rules for the shape:

- Most of the inertia is in the rim: mass near the axis only loads the bearings.
- Guard it: a rim that breaks is a bullet.

Not computed: balancing: rotor_balance; stress at the joint of disc and rim; critical speed of the shaft.

### `stepper_overheating`

Stepper motor and driver that do not overheat. Do motor and driver stay cool with this current, or do they shut down and lose steps?

Inputs:

- `amps`: peak current of a phase, A (the rms value times 1.41) (example: `1.4`)
- `rated`: rated current of the motor, A peak (example: `2.0`)
- `ohm`: resistance of a phase, ohm (example: `1.5`)
- `size`: size of the motor (example: `"NEMA17"`)
- `length`: length of the motor, m (example: `0.048`)
- `volts`: supply voltage, V (example: `24`)
- `driver`: driver: A4988, DRV8825, TMC2209 or other (example: `"TMC2209"`)
- `rth`: thermal resistance of the driver to the air, K/W: 40 to 60 bare module, 20 to 30 with heat sink and fan (example: `45`)
- `box`: air around the drivers, K or [value, "C"] (example: `[45, "C"]`)
- `room`: air around the motor, K or [value, "C"] (example: `[30, "C"]`)
- `limit`: highest temperature of the motor case, K or [value, "C"]: 80 on metal, 55 on a PLA bracket (example: `[80, "C"]`)
- `hold`: holding torque of the motor, N m (example: `0.45`)
- `load`: largest torque of the load, N m (example: `0.12`)
- `micro`: microsteps (example: `16`)

Steps:

1. `motor`, with `stepper_heat`: temperature of the case and largest current for it
2. `driver`, with `stepper_driver`: temperature of the chip, shutdown, lag of the microsteps
3. `best`, with `math_eval`: largest peak current that motor and driver both stand, A. Formula: `min(a,b,c)`, a = `motor.current_max`, b = `driver.current_safe`, c = `rated`
4. `rms`, with `math_eval`: the same as rms value, the one many firmwares ask for. Formula: `x/sqrt(2)`, x = `best`
5. `torque`, with `math_eval`: holding torque with that current, N m. Formula: `h*min(1,x/r)`, h = `hold`, x = `best`, r = `rated`
6. `margin`, with `math_eval`: torque over load: more than 2, or steps are lost with the first jerk. Formula: `t/l`, t = `torque`, l = `load`

Rules for the shape:

- Set the current from the torque needed, not from the plate of the motor: heat grows with its square.
- Lower the current when the motor stands still: half of it takes away three quarters of the heat.
- A fan on the drivers is worth more than a larger heat sink.
- Metal brackets cool the motor; a printed one insulates it and softens.
- More microsteps make less noise, not more torque: each one adds a few thousandths.
- Overtemperature leaves no error on simple boards: read the flags of the driver if it has them.

Not computed: heat of the iron at high speed; resonance: axis_drive; cooling of a closed chamber: enclosure_cooling.

### `turbo_engine_boost`

Turbocharging an engine. Which boost gives the power wanted, and do injectors, head and cooling follow?

Inputs:

- `power`: power wanted, W (example: `110000`)
- `cc`: displacement, m3 (example: `0.0014`)
- `rpm`: speed at that power, rpm (example: `5500`)
- `ve`: volumetric efficiency (example: `0.9`)
- `bore`: bore, m (example: `0.076`)
- `cylinders`: cylinders (example: `4`)
- `peak`: peak pressure in the cylinder for each bar of absolute charge, bar (example: `48`)
- `studs`: studs for each cylinder (example: `4`)
- `stud`: size of the studs (example: `"M10"`)
- `T_in`: air temperature, K or [value, "C"] (example: `[25, "C"]`)

Steps:

1. `turbo`, with `turbocharger`: boost, air flow, temperatures
2. `fuel`, with `fuel_injector`: injectors and fuel pump. Fixed: `bsfc = 300`
3. `peak`, with `math_eval`: peak pressure, Pa. Formula: `k*(b/1e5+1.013)*1e5`, k = `peak`, b = `turbo.boost`
4. `head`, with `cylinder_head`: studs and gasket at the new pressure. Fixed: `stud_stress = 250000000.0, gasket_width = 0.006, gasket_y = 25000000.0`
5. `stud`, with `bolted_joint`: preload and fatigue of a stud. Fixed: `grade = "10.9", clamp_length = 0.08, tapped = "yes"`
6. `cooling`, with `engine_cooling`: heat for the radiator

Rules for the shape:

- Raise the boost in steps and measure the mixture at every step.
- Put the wheel right of the surge line at half speed too.
- Lower the compression ratio before asking more than 0.8 bar.

Not computed: map of the compressor: from the maker; knock: knock_margin with the pressure curve; gearbox, clutch and approval for the road.

### `engine_hot_head`

Head machined from solid: hot gasket. Does the gasket hold when the head is hot?

Inputs:

- `bore`: bore, m (example: `0.08`)
- `p`: peak pressure, Pa (example: `8000000.0`)
- `studs`: studs around the cylinder (example: `6`)
- `size`: size of the studs (example: `"M10"`)
- `clamp`: height clamped by the studs, m (example: `0.07`)
- `width`: width of the gasket ring, m (example: `0.006`)
- `y`: seating pressure of the gasket, Pa (example: `25000000.0`)
- `T_head`: mean temperature of the head, K or [value, "C"] (example: `[180, "C"]`)
- `T_block`: mean temperature of the block, K or [value, "C"] (example: `[95, "C"]`)
- `length`: length of the head, m (example: `0.12`)
- `height`: height of the head, m (example: `0.05`)
- `dT`: difference between flame side and top, K (example: `50`)

Steps:

1. `head`, with `cylinder_head`: gasket load, slide and bow. Fixed: `stud_stress = 250000000.0`
2. `stud`, with `bolted_joint`: preload, torque, fatigue. Fixed: `grade = "10.9", E_parts = 70000000000.0, tapped = "yes"`
3. `growth`, with `math_eval`: force added when the aluminium grows more than the steel studs, about 160 C. Formula: `(23e-6-11.5e-6)*(t-20)*l/(a+b)`, t = `160`, l = `clamp`, a = `stud.bolt_compliance`, b = `stud.parts_compliance`
4. `total`, with `math_eval`: force of a stud when hot, N. Formula: `a+b`, a = `stud.preload`, b = `growth`

Rules for the shape:

- Tighten cold and in the order of a spiral from the middle.
- Mill the sealing face last, after the holes and a stress relief.
- Tighten again after the first hot run if the gasket is not of steel.

Not computed: stress around the valve seats: a finite element model; flow of the coolant.

### `refrigeration_cold_room`

Cold room. Load, refrigerant, compressor, exchangers and insulation of a small cold room.

Inputs:

- `A`: surface of walls, floor and ceiling, m2 (example: `52`)
- `U`: transmittance of the panels, W/(m2 K) (example: `0.25`)
- `T_room`: temperature inside, C (example: `2`)
- `T_out`: temperature outside, C (example: `30`)
- `goods`: warm goods a day, kg (example: `300`)
- `cp`: specific heat of the goods, J/(kg K) (example: `3600`)
- `dT`: cooling of the goods, K (example: `15`)
- `extra`: light, fan, people, door, W (example: `300`)
- `fluid`: refrigerant (example: `"R290"`)
- `rpm`: speed of the compressor, rpm (example: `2900`)
- `pipe`: diameter of the suction pipe, m (example: `0.022`)
- `damp`: humidity outside, share (example: `0.7`)

Steps:

1. `walls`, with `math_eval`: heat through the panels, W. Formula: `a*u*(o-i)`, a = `A`, u = `U`, o = `T_out`, i = `T_room`
2. `food`, with `math_eval`: heat of the goods, W. Formula: `m*c*d/86400`, m = `goods`, c = `cp`, d = `dT`
3. `load`, with `math_eval`: power of the machine that works 16 hours a day. Formula: `(a+b+c)*24/16`, a = `walls`, b = `food`, c = `extra`
4. `evap`, with `math_eval`: evaporation 8 K below the room. Formula: `t-8`, t = `T_room`
5. `cond`, with `math_eval`: condensation 12 K above the outside air. Formula: `t+12`, t = `T_out`
6. `cycle`, with `refrigeration_cycle`: compressor, consumption, exchangers. Fixed: `U_evaporator = 25, dT_evaporator = 8, U_condenser = 30, dT_condenser = 10`
7. `pipe`, with `pipe_insulation`: insulation of the suction pipe without condensation
8. `energy`, with `math_eval`: electricity a day, kWh. Formula: `p*16/1000`, p = `cycle.compressor_power`

Rules for the shape:

- Defrost the evaporator: ice takes away a third of the power.
- Seal every joint of the panels on the warm side.

Not computed: charge of flammable refrigerant allowed in the room; expansion valve and oil return; work on refrigerants: a certified technician.

### `hydraulic_load_sensing_machine`

Oil machine with load sensing. Pump, power, heat and drilled block of a machine with several users.

Inputs:

- `Q1`: flow of the first user, m3/s (example: `0.00066`)
- `p1`: pressure of the first user, Pa (example: `18000000.0`)
- `Q2`: flow of the second user, m3/s (example: `0.0004`)
- `p2`: pressure of the second user, Pa (example: `7000000.0`)
- `rpm`: speed of the motor, rpm (example: `1450`)
- `hours`: hours a year (example: `1500`)
- `price`: price of a kWh (example: `0.25`)
- `Re`: yield strength of the block, Pa (example: `355000000.0`)
- `d`: diameter of the channels, m (example: `0.016`)

Steps:

1. `system`, with `load_sensing`: pressure, power, heat, saving
2. `size`, with `math_eval`: displacement of the pump, cm3. Formula: `q/(n/60)/0.95*1e6`, q = `system.flow`, n = `rpm`
3. `block`, with `manifold_block`: walls and speeds of the drilled block. Fixed: `size = [0.14, 0.1, 0.08]`
4. `cooler`, with `oil_cooler`: cooler for the losses. Fixed: `oil_in = [55, "C"], water_flow = 0.00025, water_in = [20, "C"]`

Rules for the shape:

- Users that work together should have similar pressures.
- Keep the sensing line short and clean.

Not computed: stability of the pump controller; hoses and cylinders: the hydraulics projects.

### `electronics_fan_cooling`

Cooling a box of electronics. Heat sink, fan and temperature inside a box.

Inputs:

- `P`: power of the component on the heat sink, W (example: `40`)
- `others`: power of the rest, W (example: `20`)
- `H`: height of the box, m (example: `0.25`)
- `W`: width, m (example: `0.3`)
- `D`: depth, m (example: `0.15`)
- `T_out`: air outside, C (example: `30`)
- `T_in`: air allowed inside, C (example: `45`)
- `T_chip`: highest temperature of the chip, C (example: `100`)
- `R`: thermal resistance from chip to heat sink, K/W (example: `0.6`)
- `w`: width of the heat sink, m (example: `0.1`)
- `l`: length of the heat sink, m (example: `0.1`)
- `h`: height of the fins, m (example: `0.03`)

Steps:

1. `all`, with `math_eval`: heat in the box. Formula: `a+b`, a = `P`, b = `others`
2. `box`, with `enclosure_cooling`: temperature closed, or fan needed. Fixed: `place = "free"`
3. `still`, with `heatsink_design`: heat sink in still air
4. `blown`, with `heatsink_design`: the same with 2 m/s of air. Fixed: `speed = 2`

Rules for the shape:

- Air in at the bottom, out at the top, filter at the entrance.
- Fins along the flow of the air.
- Leave the electrolytic capacitors in the coolest corner.

Not computed: paths of the air inside the box; noise of the fan.

### `hydrogen_storage_safety`

Hydrogen tank: steel, wall and safety valve. Which steel, how thick, and which safety valve for a small hydrogen tank?

Inputs:

- `p`: working pressure, gauge, Pa (example: `3000000.0`)
- `D`: inner diameter, m (example: `0.3`)
- `S`: allowed stress, Pa (example: `120000000.0`)
- `Rm`: strength of the steel, Pa (example: `520000000.0`)
- `HRC`: hardness, HRC (example: `15`)
- `A`: surface, m2 (example: `1.2`)
- `m`: largest flow that can enter, kg/s (example: `0.002`)

Steps:

1. `wall`, with `math_eval`: wall with 1 mm for corrosion, m. Formula: `p*d/(2*s-1.2*p)+0.001`, p = `p`, d = `D`, s = `S`
2. `steel`, with `hydrogen_service`: choice of the steel and hydrogen lost through the wall
3. `set`, with `math_eval`: opening pressure, 10 % above the working one. Formula: `1.1*p`, p = `p`
4. `valve`, with `relief_valve`: safety valve. Fixed: `kind = "gas", T = [60, "C"], M = 0.00201588, gamma = 1.41`

Rules for the shape:

- Outside, high, away from windows and sparks.
- No valve between tank and safety valve; its pipe goes up to the open air.

Not computed: a pressure vessel is certified: directive 2014/68/EU; leaks and ventilation: hydrogen_leak; explosion vents: a specialist.

### `engine_start_ignition`

Cold start and spark. Does the engine turn fast enough when cold, and is the spark strong enough?

Inputs:

- `cc`: displacement, m3 (example: `0.0005`)
- `rpm`: cranking speed, rpm (example: `300`)
- `fmep`: drag with cold oil, Pa (example: `400000.0`)
- `volts`: battery voltage, V (example: `12.4`)
- `rb`: resistance of the battery, ohm (example: `0.012`)
- `L`: inductance of the coil, H (example: `0.004`)
- `R`: resistance of the coil, ohm (example: `0.6`)
- `I`: current of the coil, A (example: `7`)
- `gap`: gap of the plug, m (example: `0.0008`)
- `p`: pressure at the spark, Pa (example: `1000000.0`)
- `T`: gas temperature at the spark, K or [value, "C"] (example: `[300, "C"]`)
- `top`: highest speed, rpm (example: `7000`)

Steps:

1. `crank`, with `engine_starting`: torque, current, voltage left. Fixed: `kind = "starter"`
2. `spark`, with `engine_starting`: energy, dwell, voltage of the spark. Fixed: `kind = "ignition"`

Rules for the shape:

- The coil must charge also with the voltage that is left while cranking.
- A decompressor halves the starter of a single cylinder.

Not computed: mixture for the cold start; map of the ignition advance.

### `pneumatic_line_vacuum`

Compressed air and suction cups. Compressor, tank and pipes for some cylinders, and time to grip with suction cups.

Inputs:

- `p`: working pressure, gauge, Pa (example: `600000.0`)
- `D`: bore of the cylinders, m (example: `0.05`)
- `stroke`: stroke, m (example: `0.2`)
- `n`: number of cylinders (example: `3`)
- `rate`: cycles a minute (example: `15`)
- `pipe`: length of the main pipe, m (example: `40`)
- `mass`: mass to lift with the cups, kg (example: `3`)
- `cups`: number of cups (example: `4`)
- `volume`: volume of cups and hoses, m3 (example: `8e-05`)
- `suck`: suction of the ejector, m3/s (example: `0.0005`)

Steps:

1. `cylinder`, with `pneumatic_cylinder`: force and air of a cylinder
2. `air`, with `math_eval`: air of a cycle, m3. Formula: `q*n`, q = `cylinder.free_air_per_cycle`, n = `n`
3. `plant`, with `compressed_air`: compressor, tank, pipe
4. `grip`, with `gripper_force`: size of the cups. Fixed: `kind = "vacuum", vacuum = 60000, surface = "horizontal"`
5. `time`, with `compressed_air`: time to reach 60 kPa of vacuum. Fixed: `kind = "vacuum", vacuum = 60000`

Rules for the shape:

- One bar less saves about 7 % of the energy.
- Put the ejector near the cups.

Not computed: air treatment: dryer and filters; safety of the machine when the air fails.

### `printer_300_cube`

CoreXY printer from its print volume. From a print volume to a whole CoreXY printer: is it feasible, how large, which motors, belts, bed, hot end, supply, and what does it cost?

Inputs:

- `x`: print volume along x, m (example: `0.3`)
- `y`: print volume along y, m (example: `0.3`)
- `z`: print volume along z, m (example: `0.3`)
- `head_w`: width of the print head, m (example: `0.07`)
- `head_h`: height of the head with its beam above the nozzle, m (example: `0.09`)
- `profile`: side of the aluminium profile, m (example: `0.02`)
- `area`: area of the section of the profile, m2 (example: `0.000161`)
- `inertia`: second moment of area of the profile, m4 (example: `7e-09`)
- `torsion`: torsion constant of the profile, m4 (example: `2e-09`)
- `head`: moving mass of the head, kg (example: `0.45`)
- `beam`: moving mass of the x beam with its carriages, kg (example: `0.55`)
- `speed`: print speed, m/s (example: `0.15`)
- `fast`: travel speed, m/s (example: `0.3`)
- `acc`: acceleration, m/s2 (example: `5`)
- `teeth`: teeth of the motor pulleys (example: `20`)
- `belt_k`: stiffness of the belt for a strain of 1, N (example: `12000`)
- `belt_m`: mass of the belt, kg/m (example: `0.009`)
- `tension`: pretension of the belt, N (example: `35`)
- `hold`: holding torque of an XY motor with this current, N m (example: `0.32`)
- `amps`: peak current of a phase, A: it decides the heat of motor and driver (example: `1.4`)
- `rth`: thermal resistance of the driver to the air, K/W: 40 to 60 bare module, 20 to 30 with heat sink and fan (example: `35`)
- `ohm`: resistance of a phase, ohm (example: `1.4`)
- `henry`: inductance of a phase, H (example: `0.003`)
- `volts`: supply voltage, V (example: `24`)
- `rail_C`: dynamic rating of a rail carriage, N (example: `1470`)
- `rail_C0`: static rating of a rail carriage, N (example: `2210`)
- `plate`: thickness of the aluminium bed, m (example: `0.005`)
- `T_bed`: temperature of the bed, K or [value, "C"] (example: `[100, "C"]`)
- `warm`: heating time wanted for the bed, s (example: `480`)
- `z_lead`: lead of the z screws, m (example: `0.004`)
- `z_screws`: number of z screws (example: `3`)
- `z_root`: root diameter of the z screws, m (example: `0.006`)
- `z_hold`: holding torque of a z motor, N m (example: `0.4`)
- `nozzle`: nozzle diameter, m (example: `0.0004`)
- `line`: line width, m (example: `0.00045`)
- `layer`: layer height, m (example: `0.0002`)
- `K`: consistency of the melt, Pa s^n (example: `4000`)
- `n`: exponent of the melt (example: `0.5`)
- `E_torque`: torque of the extruder motor, N m (example: `0.09`)
- `E_ratio`: ratio of the extruder (example: `3`)
- `E_gear`: diameter of the drive gear, m (example: `0.011`)
- `price`: cost of the parts besides profiles, bed and electronics, currency (example: `420`)

Steps:

1. `travel`, with `math_eval`: stroke of x with room to park the nozzle beside the bed: half a head on each side. Formula: `x+w`, x = `x`, w = `head_w`
2. `rail_x`, with `math_eval`: length of the x rail: stroke and carriage. Formula: `t+0.06`, t = `travel`
3. `outer_x`, with `math_eval`: outer width: rail, two profiles, belts and motors beside them. Formula: `r+4*p+0.04`, r = `rail_x`, p = `profile`
4. `rail_y`, with `math_eval`: length of the y rails. Formula: `y+0.05+0.06`, y = `y`
5. `outer_y`, with `math_eval`: outer depth: rail, profiles, motors at the back. Formula: `r+4*p+0.03`, r = `rail_y`, p = `profile`
6. `outer_z`, with `math_eval`: outer height: stroke, head, bed with its frame, supply below. Formula: `z+h+0.16`, z = `z`, h = `head_h`
7. `cuts`, with `cutting_stock`: profiles to cut from bars of 2 m. Fixed: `stock = 2.0, kerf = 0.003`
8. `frame`, with `frame_vibration`: lowest natural frequency of the bare frame: panels raise it a lot. Fixed: `members = [[1, 2], [2, 3], [3, 4], [4, 1], [1, 5], [2, 6], [3, 7], [4, 8], [5, 6], [6, 7], [7, 8], [8, 5]], supports = [[1, 1, 1, 1, 0, 0, 0], [2, 1, 1, 1, 0, 0, 0], [3, 1, 1, 1, 0, 0, 0], [4, 1, 1, 1, 0, 0, 0]], E = 70000000000.0, nu = 0.33, rho = 2700, divisions = 2`
9. `inertia`, with `math_eval`: force of the head when it accelerates. Formula: `m*a`, m = `head`, a = `acc`
10. `weight`, with `math_eval`: weight of the head. Formula: `-9.80665*m`, m = `head`
11. `beam`, with `gantry_stiffness`: bending of the x beam when the head accelerates. Fixed: `E = 70000000000.0, offset = 0.03`
12. `rail`, with `rail_load`: load of the carriage of x. Fixed: `force_x = 0, point = [0, 0.03, -0.04], rail_spacing = 0.02, carriage_spacing = 0.03`
13. `moving`, with `math_eval`: mass that y moves. Formula: `a+b`, a = `head`, b = `beam`
14. `pull`, with `math_eval`: pull of the belts. Formula: `m*a`, m = `moving`, a = `acc`
15. `belt_c`, with `math_eval`: half of the closed path of one belt. Formula: `x+y`, x = `outer_x`, y = `outer_y`
16. `belt`, with `timing_belt`: closed length, stretch and the note to tune each belt. Fixed: `pitch = 0.002`
17. `steps`, with `steps_per_mm`: firmware setting of x and y. Fixed: `drive = "belt", belt_pitch = 2, microsteps = 16`
18. `motor`, with `axis_drive`: one motor moves everything on a diagonal: the worst case of CoreXY. Fixed: `type = "belt", motor_inertia = 5.4e-06`
19. `heat`, with `stepper_heat`: temperature of the motors. Fixed: `size = "NEMA17", length = 0.048`
20. `driver`, with `stepper_driver`: temperature of the drivers: above the limit they shut down and steps are lost. Fixed: `driver = "TMC2209", T_room = [45, "C"], microsteps = 16`
21. `swing`, with `math_eval`: frequency of the moving mass on its belts. Formula: `sqrt(k/m)/(2*pi)`, k = `belt.stiffness`, m = `moving`
22. `shaker`, with `input_shaper`: shaper for the ringing of head on belt. Fixed: `shaper = "mzv"`
23. `sheet`, with `math_eval`: mass of the bed: plate 10 mm wider on each side, magnet and sheet. Formula: `(x+0.02)*(y+0.02)*t*2700+0.5`, x = `x`, y = `y`, t = `plate`
24. `bed_x`, with `math_eval`: width of the plate. Formula: `x+0.02`, x = `x`
25. `bed_y`, with `math_eval`: depth of the plate. Formula: `y+0.02`, y = `y`
26. `span`, with `math_eval`: distance between the supports. Formula: `0.8*x`, x = `x`
27. `bed`, with `heated_bed`: power, growth and sag of the bed. Fixed: `insulation = 0.005`
28. `lift`, with `math_eval`: load of a z screw: bed, its frame 1 kg, a print of 2 kg. Formula: `(m+1.0+2.0)*9.80665/n`, m = `sheet`, n = `z_screws`
29. `z_len`, with `math_eval`: free length of the screws. Formula: `z+0.05`, z = `z`
30. `screw`, with `linear_motion`: each z screw: buckling and torque. Fixed: `kind = "screw", efficiency = 0.4, support = "fixed_free"`
31. `z_margin`, with `math_eval`: usable torque of a z motor over the torque needed: more than 2. Formula: `0.7*h/t`, h = `z_hold`, t = `screw.torque`
32. `flow`, with `math_eval`: melt needed at the print speed, m3/s. Formula: `v*w*h`, v = `speed`, w = `line`, h = `layer`
33. `hot`, with `hotend_power`: heater and largest flow of the hot end. Fixed: `material = "PLA", melt_length = 0.02, heater_power = 50`
34. `push`, with `extruder_push`: push of the extruder against the nozzle. Fixed: `melt_length = 0.02`
35. `supply`, with `power_budget`: low-voltage supply, fuses and wires; the bed has its own circuit. Fixed: `length = 0.8, loads = [{"name": "hot end", "power": 50}, {"name": "motors", "power": 50}, {"name": "fans and board", "power": 25}]`
36. `job`, with `print_job`: a usual part of 150 cm3: time and mass. Fixed: `volume = 0.00015, area = 0.045, height = 0.1, price = 22`
37. `cost`, with `cost_estimate`: budget. Fixed: `contingency = 0.15`

Rules for the shape:

- Set the motor current for the torque needed: heat grows with its square, and a hot driver loses steps without an error. Blow air on the drivers.
- Put the motors and the supply outside a closed chamber: they do not like 50 C.
- Fix the bed on three points: three screws can level it alone.
- The two belts of a CoreXY must have the same length and the same note.
- Close the back and the sides with panels screwed on every side: the frame becomes several times stiffer.
- Square the frame before the belts: measure the diagonals.

Not computed: shape of the head, ducts and cable chains; firmware and its thermal protections; mains wiring of a bed at 230 V: a qualified electrician; noise and fumes.

### `chatter_free_milling`

Milling without chatter. At which speed and depth does this end mill cut without vibrating?

Inputs:

- `d`: diameter of the end mill, m (example: `0.01`)
- `teeth`: teeth (example: `3`)
- `overhang`: length out of the holder, m (example: `0.035`)
- `E`: modulus of the tool, Pa (example: `600000000000.0`)
- `mass`: moving mass at the tip, kg (example: `0.035`)
- `damping`: damping ratio measured with a hammer (example: `0.03`)
- `kt`: cutting force of the material, Pa (example: `800000000.0`)
- `ae`: width of cut, m (example: `0.004`)
- `fz`: feed per tooth, m (example: `4e-05`)
- `rpm`: speed you would like, rpm (example: `14000`)
- `top`: highest speed of the spindle, rpm (example: `24000`)
- `ap`: depth you would like, m (example: `0.0015`)

Steps:

1. `bend`, with `tool_deflection`: stiffness and bending of the tool. Fixed: `mc = 0.25`
2. `own`, with `math_eval`: natural frequency of tool and holder; a measured one is better. Formula: `sqrt(k/m)/(2*pi)`, k = `bend.stiffness`, m = `mass`
3. `lobes`, with `chatter_lobes`: stable depth at this speed and the best speed near it
4. `safe`, with `math_eval`: depth to use at the best speed, with 30 % of margin. Formula: `0.7*a`, a = `lobes.depth_at_best`
5. `power`, with `milling_force`: force and power at the best speed. Fixed: `material = "aluminium"`

Rules for the shape:

- Shorten the tool first: its stiffness grows with the cube.
- If it screams, change the speed by 10 %, not only the feed.
- Tools with uneven teeth break the rhythm.

Not computed: modes of the part and of the machine; process damping at low speed: real cuts there bear more.

### `vise_fixturing`

Holding a part in a vise. Does the vise hold the part while it is milled and drilled, without crushing it?

Inputs:

- `tool`: end mill, m (example: `0.016`)
- `teeth`: teeth (example: `4`)
- `rpm`: speed, rpm (example: `3000`)
- `fz`: feed per tooth, m (example: `8e-05`)
- `ap`: depth of cut, m (example: `0.004`)
- `ae`: width of cut, m (example: `0.008`)
- `drill`: drill, m (example: `0.012`)
- `f`: feed of the drill a turn, m (example: `0.0002`)
- `kc`: cutting force kc1.1 of the material, Pa (example: `1700000000.0`)
- `mu`: friction between jaws and part (example: `0.15`)
- `safety`: safety factor (example: `2.5`)
- `wide`: width of the part in the jaws, m (example: `0.08`)
- `high`: height of the part in the jaws, m (example: `0.015`)
- `limit`: pressure that marks the part, Pa (example: `120000000.0`)
- `screw`: screw of the vise, m (example: `0.02`)
- `pitch`: pitch of the screw, m (example: `0.005`)

Steps:

1. `cut`, with `milling_force`: largest side force. Fixed: `material = "steel"`
2. `lift`, with `math_eval`: pull upwards of a helical end mill, about 0.4 of the side force. Formula: `0.4*f`, f = `cut.force_peak`
3. `hole`, with `drilling_tapping`: thrust and torque of the drill
4. `spin`, with `math_eval`: force on the jaws when the drill grabs. Formula: `t/(w/4)`, t = `hole.torque`, w = `wide`
5. `worst`, with `math_eval`: worse of the two. Formula: `max(a,b)`, a = `cut.force_peak`, b = `spin`
6. `face`, with `math_eval`: area in the jaws. Formula: `w*h`, w = `wide`, h = `high`
7. `grip`, with `workholding_force`: clamping force, torque on the handle, pressure on the part. Fixed: `kind = "vise"`

Rules for the shape:

- Push the cut towards the fixed jaw.
- Put a stop at the end of the part: friction then only helps.
- Deburr the faces: a chip under the part takes away the grip.

Not computed: bending of thin parts; vibration of parts that stick out of the jaws.

### `cut_list_job`

Cut list for a frame. How many bars and boards to buy, how to cut them, and what it costs.

Inputs:

- `bar`: length of the bars, m (example: `4.0`)
- `price`: price of a bar (example: `18.0`)
- `a`: first length, m (example: `2.4`)
- `na`: number of first length (example: `6`)
- `b`: second length, m (example: `1.15`)
- `nb`: number of second length (example: `10`)
- `c`: third length, m (example: `0.6`)
- `nc`: number of third length (example: `12`)
- `sheet_w`: width of a board, m (example: `2.5`)
- `sheet_h`: height of a board, m (example: `1.25`)
- `sheet_price`: price of a board (example: `42.0`)
- `w`: width of the panels, m (example: `1.15`)
- `h`: height of the panels, m (example: `0.6`)
- `n`: number of panels (example: `8`)
- `kerf`: width of the saw cut, m (example: `0.003`)

Steps:

1. `bars`, with `cutting_stock`: bars and how to cut each
2. `boards`, with `cutting_stock`: boards and where each panel goes
3. `total`, with `cost_estimate`: cost with a reserve. Fixed: `contingency = 0.05`

Rules for the shape:

- Cut the longest pieces first.
- Look at the grain: for visible panels set the rotation off.

Not computed: defects of the wood: choose the bars in the shop; screws and glue.

### `machined_batch_cost`

Cost of a batch of machined parts. How long and how much for a batch of turned parts, tools and set-up included?

Inputs:

- `L`: length of the part, m (example: `0.08`)
- `D`: diameter of the bar, m (example: `0.04`)
- `finish`: finished diameter, m (example: `0.032`)
- `speed`: cutting speed, m/min (example: `180`)
- `f`: feed a turn, m (example: `0.0002`)
- `ap`: depth of a pass, m (example: `0.002`)
- `holes`: number of holes (example: `4`)
- `hd`: diameter of the holes, m (example: `0.0068`)
- `hl`: depth of the holes, m (example: `0.02`)
- `lot`: parts (example: `50`)
- `setup`: set-up time, s (example: `2700`)
- `load`: loading time of a part, s (example: `45`)
- `rate`: machine rate, currency an hour (example: `45`)
- `labour`: operator rate, currency an hour (example: `28`)
- `mat`: price of the material, currency a kg (example: `2.8`)
- `rho`: density, kg/m3 (example: `7850`)
- `tools`: tools for the batch, currency (example: `60`)

Steps:

1. `stock`, with `math_eval`: material to take off on the radius. Formula: `(a-b)/2`, a = `D`, b = `finish`
2. `time`, with `machining_time`: time of a part and of the batch
3. `mass`, with `math_eval`: mass of the bar for a part, with 5 mm to cut it off. Formula: `pi/4*d^2*(l+0.005)*r`, d = `D`, l = `L`, r = `rho`
4. `tool_each`, with `math_eval`: tools for a part. Formula: `t/n`, t = `tools`, n = `lot`
5. `cost`, with `part_cost`: cost and price of a part. Fixed: `operator_share = 0.5, scrap_rate = 0.03, margin = 0.2`

Rules for the shape:

- Large batches pay the set-up; many small ones do not.

Not computed: inspection and packaging; heat treatment.

### `injection_mold_full`

Injection mould: pressure, clamping, cooling, ejection. Will the part fill, with which press, how long is the cycle, and does it come off the core?

Inputs:

- `volume`: volume of the part, m3 (example: `2.4e-05`)
- `area`: projected area, m2 (example: `0.0064`)
- `wall`: wall, m (example: `0.002`)
- `path`: longest flow from the gate, m (example: `0.11`)
- `wide`: width of the flow, m (example: `0.08`)
- `fill`: filling time, s (example: `1.0`)
- `K`: consistency of the melt, Pa s^n (example: `9000`)
- `n`: exponent of the melt (example: `0.35`)
- `runner`: diameter of the runner, m (example: `0.006`)
- `runner_l`: length of the runner, m (example: `0.09`)
- `melt`: melt temperature, C (example: `230`)
- `mold`: mould temperature, C (example: `40`)
- `eject`: ejection temperature, C (example: `85`)
- `core`: diameter of the core, m (example: `0.05`)
- `deep`: depth of the core, m (example: `0.04`)
- `E`: modulus at ejection, Pa (example: `1000000000.0`)
- `shrink`: shrinkage, share (example: `0.006`)
- `draft`: draft, degrees (example: `1.0`)
- `size`: size to hold, m (example: `0.08`)

Steps:

1. `fill`, with `mold_filling`: pressure to fill
2. `press`, with `math_eval`: pressure in the cavity while packing: twice the mean of the filling, at least 30 MPa. Formula: `max(2*p,30e6)`, p = `fill.mean_cavity_pressure`
3. `mould`, with `injection_molding`: press, cooling, cycle, size of the cavity. Fixed: `other_time = 6`
4. `out`, with `mold_filling`: force of the ejectors

Rules for the shape:

- Keep the wall even: a thick spot sinks.
- Ribs at most 0.6 of the wall, with 1 degree of draft.
- Put the gate where the wall is thickest.

Not computed: weld lines, air traps and warping: a simulation; steel, wear and life of the mould.

### `quench_temper_shaft`

Quenched and tempered shaft. Which tempering gives the strength wanted, and how strong is the shaft?

Inputs:

- `carbon`: carbon of the steel, % (example: `0.42`)
- `want`: hardness wanted, HRC (example: `36`)
- `curve`: hardness after one hour at each temperature, rows [C, HRC] of the data sheet (example: `[[300, 52], [400, 46], [500, 39], [600, 32]]`)
- `time`: time in the furnace, s (example: `5400`)
- `d`: diameter, m (example: `0.03`)
- `T`: torque, N m (example: `500`)
- `M`: bending moment, N m (example: `250`)

Steps:

1. `quench`, with `hardness_convert`: hardness of a full quench
2. `temper`, with `temper_equivalent`: temperature of tempering for this time
3. `strength`, with `hardness_convert`: tensile strength
4. `allowed`, with `math_eval`: allowed stress: yield about 0.8 of the strength, safety 2.5. Formula: `0.8*r/2.5`, r = `strength.Rm`
5. `shaft`, with `shaft_torsion_bending`: stress of the shaft
6. `margin`, with `math_eval`: allowed stress over real stress: 1 or more. Formula: `a/s`, a = `allowed`, s = `shaft.sigma_eq`

Rules for the shape:

- Avoid 250 to 400 C with many steels: they become brittle.
- Leave 0.3 mm to grind: the quench bends and scales.

Not computed: depth of the quench in thick parts; fatigue at shoulders and keys.

### `plated_part_fit`

Plated shaft in its hole. Does a plated shaft still enter its hole, and how should it be turned?

Inputs:

- `size`: nominal diameter, mm (example: `20`)
- `hole`: class of the hole (example: `"H7"`)
- `shaft`: class of the finished shaft (example: `"g6"`)
- `j`: current density, A/m2 (example: `200`)
- `thick`: thickness of the coating, m (example: `8e-06`)
- `T`: temperature in the workshop, C (example: `26`)

Steps:

1. `fit`, with `iso_fit`: limits of the finished fit
2. `coat`, with `coating_thickness`: time in the bath and growth. Fixed: `metal = "zinc"`
3. `turn`, with `math_eval`: micrometres to take off the diameter before plating. Formula: `g*1e6`, g = `coat.growth_diameter`
4. `metres`, with `math_eval`: size in m. Formula: `s/1000`, s = `size`
5. `check`, with `length_measurement`: what a gauge at 20 C should read on a warm part. Fixed: `T_scale = [20, "C"]`

Rules for the shape:

- Round the edges: the current builds the coating there.
- Bake high-strength steel within 4 hours after plating.

Not computed: spread of the thickness: ask the plater for the least and the most.

### `glued_joint`

Glued lap joint. Does a glued overlap hold the load, and is a longer one of any use?

Inputs:

- `F`: force, N (example: `1500`)
- `b`: width, m (example: `0.03`)
- `t`: thickness of the sheets, m (example: `0.002`)
- `E`: modulus of the sheets, Pa (example: `70000000000.0`)
- `G`: shear modulus of the glue, Pa (example: `900000000.0`)
- `bond`: thickness of the glue, m (example: `0.0002`)
- `tau`: shear strength of the glue, Pa (example: `25000000.0`)
- `L`: overlap, m (example: `0.02`)
- `Re`: yield strength of the sheets, Pa (example: `160000000.0`)

Steps:

1. `joint`, with `adhesive_joint`: mean and peak stress, force allowed
2. `sheet`, with `math_eval`: safety of the sheet itself. Formula: `r*b*t/f`, r = `Re`, b = `b`, t = `t`, f = `F`
3. `best`, with `adhesive_joint`: the same joint with the largest useful overlap

Rules for the shape:

- Sand, degrease and glue at once: the surface decides.
- Widen the joint rather than lengthen it.
- Keep the glue between 0.1 and 0.3 mm with wires or beads.

Not computed: peeling and bending of a single lap; years in water, heat and creep.

### `sheet_nesting_job`

Batch of bent sheet parts. Sheets needed, laser time, bending force and cost of a batch of brackets.

Inputs:

- `a`: first flange, outside, m (example: `0.06`)
- `b`: second flange, outside, m (example: `0.09`)
- `wide`: width of the bracket, m (example: `0.05`)
- `t`: thickness, m (example: `0.002`)
- `r`: inner radius, m (example: `0.002`)
- `n`: number of parts (example: `120`)
- `W`: width of the sheet, m (example: `2.0`)
- `H`: height of the sheet, m (example: `1.0`)
- `price`: price of a sheet (example: `38`)
- `P`: power of the laser, W (example: `1500`)
- `spot`: width of the cut, m (example: `0.00015`)
- `rate`: machine rate, currency an hour (example: `90`)
- `Rm`: strength of the sheet, Pa (example: `400000000.0`)

Steps:

1. `flat`, with `sheet_bend`: flat length and bending force. Fixed: `angle_deg = 90`
2. `nest`, with `cutting_stock`: sheets, with 8 mm between the parts. Fixed: `kerf = 0.008`
3. `edge`, with `math_eval`: contour of a part. Formula: `2*(l+w)`, l = `flat.flat_length`, w = `wide`
4. `laser`, with `laser_spot`: fastest cut. Fixed: `wavelength = 1.07e-06, absorption = 0.4, rho = 7850, cp = 600, T_change = 1500, latent = 270000`
5. `time`, with `math_eval`: seconds for the batch: real speed 40 % of the limit, 12 s to bend each. Formula: `n*(2.5*c+12)`, n = `n`, c = `laser.cut_time`
6. `hours`, with `math_eval`: hours. Formula: `t/3600`, t = `time`
7. `total`, with `cost_estimate`: cost of the batch. Fixed: `contingency = 0.05`

Rules for the shape:

- Keep the bends across the rolling direction.
- Holes at least 2.5 thicknesses from the bend.

Not computed: set-up of the press brake; gas and electricity of the laser.

### `inspection_plan`

Can this gauge check this tolerance?. Is the instrument good enough for the size, and where do the limits of acceptance go?

Inputs:

- `size`: nominal size, mm (example: `20`)
- `hole`: class (example: `"H7"`)
- `data`: readings [operator][part][repeat], mm (example: `[[[20.004, 20.005], [20.011, 20.01], [20.017, 20.018], [20.008, 20.008], [20.014, 20.013]], [[20.005, 20.005], [20.011, 20.012], [20.018, 20.017], [20.008, 20.009], [20.014, 20.015]]]`)
- `u`: standard uncertainty of the instrument, mm (example: `0.0008`)
- `value`: a reading to judge, mm (example: `20.0195`)

Steps:

1. `limits`, with `iso_fit`: limits of the size
2. `band`, with `math_eval`: width of the tolerance, mm. Formula: `(u-l)*1000`, u = `limits.hole_max`, l = `limits.hole_min`
3. `study`, with `gauge_rr`: share of the tolerance used by the gauge
4. `total`, with `math_eval`: uncertainty with people and repeats. Formula: `sqrt(a^2+b^2)`, a = `study.grr`, b = `u`
5. `low`, with `math_eval`: lower limit, mm. Formula: `1000*x`, x = `limits.hole_min`
6. `high`, with `math_eval`: upper limit, mm. Formula: `1000*x`, x = `limits.hole_max`
7. `judge`, with `conformity`: accept or refuse

Rules for the shape:

- Measure at 20 C, or correct with length_measurement.
- A gauge should take less than a tenth of the tolerance.

Not computed: calibration of the instrument; sampling of a lot.

### `control_cabinet`

Control cabinet of a machine. Breaker and cable for the loads, selectivity with the supply, and temperature inside the cabinet.

Inputs:

- `motor`: power of the largest motor, W (example: `4000`)
- `others`: power of the other loads, W (example: `2500`)
- `ambient`: temperature around the cables, C (example: `35`)
- `circuits`: circuits in the same conduit (example: `4`)
- `length`: length of the supply cable, m (example: `35`)
- `main`: rated current of the breaker upstream, A (example: `63`)
- `icc`: short-circuit current at the cabinet, A (example: `3500`)
- `H`: height of the cabinet, m (example: `1.2`)
- `W`: width, m (example: `0.8`)
- `D`: depth, m (example: `0.3`)
- `heat`: heat of the components inside, W (example: `220`)
- `T_in`: highest temperature inside, C (example: `45`)

Steps:

1. `load`, with `demand_current`: current of the cabinet and its breaker. Fixed: `diversity = 0.9`
2. `cable`, with `cable_ampacity`: section of the supply cable. Fixed: `method = "B2"`
3. `drop`, with `voltage_drop`: loss of voltage along the cable. Fixed: `cos_phi = 0.85`
4. `pair`, with `breaker_selectivity`: which breaker opens in a fault
5. `box`, with `enclosure_cooling`: fan or closed cabinet

Rules for the shape:

- Hot parts at the top, electronics at the bottom.
- Leave a fifth of the rail free.
- Separate the power cables from the signal cables.

Not computed: protection against electric shock: disconnection_tn and residual current devices; emergency stop: safety_stop; EN 60204-1 as a whole: a qualified designer.

### `vfd_motor_drive`

Motor with a frequency converter. Drive, braking resistor, cable and harmonics for a motor.

Inputs:

- `P`: power of the motor, W (example: `7500`)
- `V`: network voltage, V (example: `400`)
- `J`: inertia on the shaft of the motor, kg m2 (example: `0.4`)
- `n`: speed, rpm (example: `1450`)
- `stop`: stopping time, s (example: `3`)
- `cycle`: time between two stops, s (example: `60`)
- `chopper`: largest current of the brake transistor, A (example: `20`)
- `length`: length of the motor cable, m (example: `30`)
- `ambient`: temperature in the cabinet, C (example: `45`)
- `others`: other current on the same line, A (example: `20`)

Steps:

1. `direct`, with `motor_starting`: for comparison: current of a direct start
2. `drive`, with `inverter_drive`: size of the drive and of the resistor
3. `cable`, with `cable_ampacity`: motor cable. Fixed: `method = "E"`
4. `harm`, with `harmonic_currents`: harmonics towards the network. Fixed: `load = "six_pulse_with_choke"`
5. `line`, with `math_eval`: distortion of the current of the whole line, %: the other loads dilute it. Formula: `100*d*a/(a+b)`, d = `harm.thd`, a = `drive.motor_current`, b = `others`

Rules for the shape:

- Shielded motor cable, earthed at both ends with a clamp.
- A line choke halves the harmonics.
- Below 20 Hz the fan of the motor does not cool it: a separate fan or less torque.

Not computed: electromagnetic compatibility; bearing currents of large motors.

### `servo_axis_sizing`

Servo axis with a screw. Motor, reduction, resolution and tuning of an axis with a ball screw.

Inputs:

- `mass`: moving mass, kg (example: `40`)
- `force`: working force, N (example: `300`)
- `lead`: lead of the screw, m (example: `0.01`)
- `J_screw`: inertia of screw and coupling, kg m2 (example: `8e-05`)
- `J_motor`: inertia of the motor, kg m2 (example: `4e-05`)
- `v`: speed, m/s (example: `0.4`)
- `a`: acceleration, m/s2 (example: `4`)
- `move`: time at constant speed, s (example: `0.5`)
- `rest`: rest, s (example: `0.6`)
- `rated`: rated torque of the motor, N m (example: `1.3`)
- `peak`: peak torque of the motor, N m (example: `3.8`)
- `nmax`: highest speed of the motor, rpm (example: `4500`)
- `counts`: counts of the encoder in a turn (example: `131072`)
- `tol`: error allowed, m (example: `2e-05`)
- `band`: bandwidth of the speed loop, Hz (example: `60`)

Steps:

1. `w`, with `math_eval`: speed of the motor, rad/s. Formula: `2*pi*v/l`, v = `v`, l = `lead`
2. `J`, with `math_eval`: inertia seen by the motor. Formula: `m*(l/(2*pi))^2+j`, m = `mass`, l = `lead`, j = `J_screw`
3. `t`, with `math_eval`: time to reach the speed. Formula: `v/a`, v = `v`, a = `a`
4. `T`, with `math_eval`: torque of the work. Formula: `f*l/(2*pi*0.9)`, f = `force`, l = `lead`
5. `top`, with `math_eval`: highest speed in rad/s. Formula: `n*pi/30`, n = `nmax`
6. `motor`, with `motor_selection`: root mean square and peak torque
7. `ratio`, with `math_eval`: inertia of the load over the motor: up to 5 easy, up to 10 with care. Formula: `a/b`, a = `J`, b = `J_motor`
8. `step`, with `math_eval`: travel of one count, m: a tenth of the tolerance or less. Formula: `l/n`, l = `lead`, n = `counts`
9. `Kv`, with `math_eval`: gain of the position loop, 1/s: a quarter of the speed loop. Formula: `2*pi*f/4`, f = `band`
10. `lag`, with `math_eval`: following error at full speed without feed-forward, m. Formula: `v/k`, v = `v`, k = `Kv`
11. `enough`, with `math_eval`: ten counts over the tolerance: below 1 the encoder is fine enough. Formula: `10*s/t`, s = `step`, t = `tol`

Rules for the shape:

- Tune the current loop, then speed, then position.
- Play in a coupling or a gearbox cannot be tuned away.

Not computed: stiffness and life of the screw: ball_screw_axis; resonances of the machine.

### `pid_loop_tuning`

PID from a step test. From a step test to the numbers of the controller, and the sampling time.

Inputs:

- `times`: times of the readings, s (example: `[0, 5, 10, 15, 20, 30, 40, 60, 80, 100, 150, 200]`)
- `values`: readings (example: `[20, 20, 20.4, 23, 26.2, 31.5, 35, 38.6, 39.5, 39.8, 40, 40]`)
- `step`: step of the output of the controller (example: `10`)
- `kind`: PI or PID (example: `"PI"`)

Steps:

1. `fit`, with `pid_tuning`: process and controller, SIMC rule
2. `slow`, with `math_eval`: lambda three times the dead time, at least the lag. Formula: `max(3*l,t)`, l = `fit.L`, t = `fit.T`
3. `soft`, with `pid_tuning`: a calmer choice, to start with
4. `sample`, with `math_eval`: longest sampling time, s. Formula: `min(t/20,l/5+t/50)`, t = `fit.T`, l = `fit.L`

Rules for the shape:

- Start with the calm values and go up.
- Limit the output and switch the anti-windup on.
- Valves that stick make every tuning swing: look at the mechanics first.

Not computed: interlocks and alarms; processes that integrate or answer the wrong way.

### `safety_function_machine`

Light curtain on a machine. Performance level of the stop, and the distance of the curtain.

Inputs:

- `sensor`: dangerous failures an hour of the curtain (example: `1.1e-08`)
- `sensor_level`: performance level of the curtain (example: `"e"`)
- `logic`: dangerous failures an hour of the safety PLC (example: `2e-09`)
- `logic_level`: performance level of the safety PLC (example: `"e"`)
- `b10d`: B10d of a contactor, switching cycles (example: `1300000`)
- `cycles`: stops an hour (example: `12`)
- `hours`: hours a day (example: `16`)
- `days`: days a year (example: `240`)
- `dc`: diagnostic coverage of the contactors (example: `0.99`)
- `category`: category of the contactors (example: `"4"`)
- `ccf`: points against common causes (example: `70`)
- `level`: required level (example: `"d"`)
- `t_curtain`: response of the curtain, s (example: `0.014`)
- `t_logic`: response of the logic and contactors, s (example: `0.045`)
- `t_stop`: stopping time of the machine, measured, s (example: `0.18`)
- `d`: resolution of the curtain, m (example: `0.014`)
- `have`: distance on the machine, m (example: `0.55`)

Steps:

1. `nop`, with `math_eval`: operations a year. Formula: `c*h*d`, c = `cycles`, h = `hours`, d = `days`
2. `mttf`, with `math_eval`: MTTFd of a contactor, years. Formula: `b/(0.1*n)`, b = `b10d`, n = `nop`
3. `output`, with `safety_function`: the two contactors
4. `chain`, with `safety_function`: the whole function
5. `change`, with `math_eval`: change the contactors after these years at the latest. Formula: `b/(10*n)`, b = `b10d`, n = `nop`
6. `away`, with `safety_distance`: distance of the curtain

Rules for the shape:

- Measure the stopping time with an instrument, hot and with the largest load.
- Nobody may stand between curtain and danger.
- Two contactors of a proven type, with mirror contacts read by the logic.

Not computed: proof of the category and of the points; reaching over and around the curtain; validation by qualified people.

### `pv_dc_side`

Direct-current side of a solar plant. Strings, fuses, cables and switch between panels and inverter.

Inputs:

- `Voc`: open-circuit voltage of a module, V (example: `49.5`)
- `Vmp`: voltage at the best point, V (example: `41.5`)
- `Isc`: short-circuit current, A (example: `13.9`)
- `Imp`: current at the best point, A (example: `13.0`)
- `P`: power of a module, W (example: `440`)
- `fuse`: largest fuse allowed by the module, A (example: `25`)
- `strings`: strings on one input (example: `3`)
- `Vmax`: highest voltage of the inverter, V (example: `1000`)
- `Vlow`: lowest voltage of the tracker, V (example: `200`)
- `Vhigh`: highest voltage of the tracker, V (example: `800`)
- `Iinv`: largest current of the input, A (example: `45`)
- `length`: length of the string cable, m (example: `40`)

Steps:

1. `string`, with `pv_string`: modules in series, hot and cold
2. `volts`, with `math_eval`: working voltage. Formula: `n*v`, n = `string.max_modules`, v = `Vmp`
3. `cold`, with `math_eval`: voltage of the longest string in the cold. Formula: `n*v`, n = `string.max_modules`, v = `string.Voc_worst`
4. `side`, with `pv_dc_side`: fuses, cable, switch

Rules for the shape:

- Plus and minus side by side: no loops that catch lightning.
- Connectors of the same make, crimped with their tool.
- A switch for direct current near the inverter.

Not computed: earthing and lightning protection; fire rules for roofs; work under voltage: a qualified installer.

### `sensor_front_end`

From the sensor to the number. Pt100 and shunt read by a converter: resolution and errors.

Inputs:

- `T`: temperature to measure, C (example: `150`)
- `exc`: current in the sensor, A (example: `0.001`)
- `wire`: resistance of each wire, ohm (example: `0.4`)
- `wires`: wires: 2, 3 or 4 (example: `2`)
- `gain`: gain of the amplifier (example: `12`)
- `Vref`: reference of the converter, V (example: `2.5`)
- `bits`: bits (example: `16`)
- `Imax`: current to measure with the shunt, A (example: `30`)
- `offset`: offset of the amplifier, V (example: `5e-05`)
- `u`: other uncertainty of the chain, C (example: `0.2`)

Steps:

1. `probe`, with `temperature_probe`: resistance, wire error, counts. Fixed: `sensor = "Pt100"`
2. `total`, with `math_eval`: standard uncertainty without the wires, C. Formula: `sqrt((a/sqrt(3))^2+(b/sqrt(12))^2+u^2)`, a = `probe.tolerance`, b = `probe.resolution`, u = `u`
3. `shunt`, with `current_shunt`: shunt, gain, error. Fixed: `V_max = 0.05`

Rules for the shape:

- Three or four wires for a Pt100 farther than a metre.
- A filter below half of the sampling rate.

Not computed: noise of the amplifier: amplifier_noise; filter: active_filter.

### `lithium_battery_pack`

Lithium battery for a robot. Cells, voltage under load, running time, shunt and regulator.

Inputs:

- `series`: cells in series (example: `7`)
- `parallel`: cells in parallel (example: `4`)
- `cell`: capacity of a cell, Ah (example: `3.0`)
- `R`: resistance of a cell, ohm (example: `0.025`)
- `P`: mean power, W (example: `90`)
- `Ipeak`: peak current, A (example: `30`)
- `T`: lowest temperature, C (example: `5`)
- `want`: running time wanted, s (example: `7200`)
- `logic`: current of the 5 V electronics, A (example: `0.4`)

Steps:

1. `pack`, with `battery_pack`: voltage, energy, sag at the peak. Fixed: `cell_voltage = 3.6`
2. `volts`, with `math_eval`: nominal voltage. Formula: `3.6*s`, s = `series`
3. `ohm`, with `math_eval`: resistance of the pack. Formula: `r*s/p`, r = `R`, s = `series`, p = `parallel`
4. `ah`, with `math_eval`: capacity, Ah. Formula: `c*p`, c = `cell`, p = `parallel`
5. `time`, with `battery_runtime`: running time, old and cold
6. `shunt`, with `current_shunt`: measure of the current. Fixed: `V_max = 0.05, V_adc = 3.3, offset = 0.0001`
7. `five`, with `linear_regulator`: why a linear regulator is a bad idea here. Fixed: `V_out = 5, R_junction = 3`

Rules for the shape:

- A management board with balancing, limits of voltage, current and temperature.
- A fuse at the first centimetre of the positive wire.
- Never charge below 0 C.

Not computed: welding of the cells and mechanical protection; transport rules UN 38.3; fire: charge in a safe place.

### `steel_frame_building`

Small steel building. Snow, wind, beam and column of a shed with steel frames.

Inputs:

- `span`: span of the beam, m (example: `6`)
- `step`: distance between the frames, m (example: `4`)
- `h`: height of the columns, m (example: `3.5`)
- `length`: length of the building, m (example: `16`)
- `g`: dead load of the roof, N/m2 (example: `500`)
- `snow`: snow on the ground, N/m2 (example: `1500`)
- `v`: reference wind speed, m/s (example: `25`)
- `terrain`: terrain, I to V (example: `"III"`)
- `beam`: profile of the beam (example: `"IPE 270"`)
- `column`: profile of the column (example: `"HEA 160"`)
- `fy`: yield strength, MPa (example: `235`)
- `held`: distance between the purlins that hold the beam, m (example: `1.5`)
- `deflection`: allowed span over deflection (example: `250`)

Steps:

1. `snow`, with `snow_wind_load`: snow on the roof. Fixed: `mode = "snow", roof_deg = 3`
2. `wind`, with `snow_wind_load`: peak pressure of the wind. Fixed: `mode = "wind"`
3. `zones`, with `wind_pressure`: wind on the walls. Fixed: `shape = "walls"`
4. `q`, with `math_eval`: design load along the beam, N/m. Formula: `(1.35*g+1.5*s)*a`, g = `g`, s = `snow.load`, a = `step`
5. `M`, with `math_eval`: moment in the middle, hinged ends. Formula: `q*l^2/8`, q = `q`, l = `span`
6. `V`, with `math_eval`: shear at the ends, and load on the column. Formula: `q*l/2`, q = `q`, l = `span`
7. `beam`, with `steel_member`: beam
8. `shape`, with `steel_profile`: its inertia
9. `sag`, with `math_eval`: deflection in use, m. Formula: `5*(g+s)*a*l^4/(384*210e9*i)`, g = `g`, s = `snow.load`, a = `step`, l = `span`, i = `shape.Iy`
10. `enough`, with `math_eval`: at least 1: stiff enough. Formula: `l/(f*n)`, l = `span`, f = `sag`, n = `deflection`
11. `Mw`, with `math_eval`: moment of the wind in the column, hinged ends. Formula: `1.5*w*a*h^2/8`, w = `zones.pressure_max`, a = `step`, h = `h`
12. `column`, with `steel_member`: column

Rules for the shape:

- Bracing in the roof and in two walls: without it the frame lies down.
- Purlins hold only the flange they touch: with wind from below the other flange is free.
- Protect the steel from rust and, where the law asks, from fire.

Not computed: joints: bolt_joint and weld_group; foundations: footing_pressure and facade_anchors; bracing forces, uplift, second-order effects.

### `seismic_house`

Earthquake on a masonry house. Forces on the floors, shear and compression of the walls, pressure on the ground.

Inputs:

- `ag`: ground acceleration in g, from the map (example: `0.12`)
- `soil`: ground type A to E (example: `"C"`)
- `q`: behaviour factor (example: `1.5`)
- `m1`: mass of the first floor, kg (example: `90000`)
- `m2`: mass of the roof, kg (example: `60000`)
- `h1`: height of the first floor, m (example: `3`)
- `h2`: height of the roof, m (example: `6`)
- `A`: area of the walls along the earthquake, m2 (example: `7.5`)
- `t`: thickness of the walls, m (example: `0.3`)
- `fb`: strength of the bricks, MPa (example: `12`)
- `fm`: strength of the mortar, MPa (example: `10`)
- `N`: load on a metre of wall, design, N (example: `110000`)
- `fv`: shear strength without load, MPa (example: `0.2`)
- `B`: width of the foundation, m (example: `0.7`)
- `qa`: pressure allowed on the ground, Pa (example: `150000`)

Steps:

1. `quake`, with `seismic_load`: force of the earthquake. Fixed: `structure = "walls"`
2. `part`, with `math_eval`: shear on a metre of wall, spread on the area. Formula: `v*t/a`, v = `quake.base_shear`, t = `t`, a = `A`
3. `wall`, with `masonry_wall`: wall: compression and shear
4. `service`, with `math_eval`: load without partial factors, about. Formula: `n/1.4`, n = `N`
5. `ground`, with `footing_pressure`: pressure under the foundation. Fixed: `L = 1`

Rules for the shape:

- Walls in both directions, tied at every floor by a ring beam.
- Openings one above the other, away from the corners.
- A light roof halves the force up there.

Not computed: twisting of a house with walls on one side only; walls bent out of their plane; existing houses: a qualified engineer on the place.

### `well_and_irrigation`

Well and drip irrigation. Water needed by a field, level in the well, line of drippers, pump and pressure tank.

Inputs:

- `tmin`: lowest temperature of the hottest month, C (example: `17`)
- `tmax`: highest temperature, C (example: `31`)
- `lat`: latitude, degrees (example: `45`)
- `day`: day of the year (example: `196`)
- `kc`: crop coefficient (example: `1.05`)
- `area`: area, m2 (example: `1500`)
- `hours`: hours of irrigation a day (example: `4`)
- `T`: transmissivity of the aquifer, m2/s (example: `0.0008`)
- `S`: storage coefficient (example: `0.0002`)
- `rw`: radius of the well, m (example: `0.1`)
- `static`: level of the water at rest, m below ground (example: `10`)
- `room`: water above the pump, m (example: `12`)
- `drip`: flow of a dripper, L/h (example: `2`)
- `gap`: distance between the drippers, m (example: `0.3`)
- `line`: length of a line, m (example: `50`)
- `d`: inner diameter of the line, m (example: `0.0136`)
- `pipe`: length of the main pipe, m (example: `80`)
- `dp`: inner diameter of the main pipe, m (example: `0.032`)
- `p`: pressure at the lines, Pa (example: `150000`)
- `eta`: efficiency of the pump and motor (example: `0.45`)

Steps:

1. `need`, with `irrigation_design`: water of a hot day without rain
2. `line`, with `irrigation_design`: one line of drippers
3. `lines`, with `math_eval`: lines open together. Formula: `ceil(q/l)`, q = `need.flow`, l = `line.line_flow`
4. `well`, with `well_drawdown`: level while it pumps
5. `pipe`, with `fluid_pipe`: loss in the main pipe. Fixed: `rho = 998, mu = 0.001, eps = 7e-06`
6. `head`, with `math_eval`: head of the pump, m. Formula: `z+(p+d)/9790`, z = `well.dynamic_level`, p = `p`, d = `pipe.dp_total`
7. `power`, with `math_eval`: electric power, W. Formula: `9790*q*h/n`, q = `need.flow`, h = `head`, n = `eta`
8. `tank`, with `pressure_tank`: tank against too many starts. Fixed: `p_on = [2, "bar"], p_off = [3.5, "bar"]`

Rules for the shape:

- Filter before the drippers, and a valve to flush the ends.
- Water early in the morning.
- A protection against dry running on the pump.

Not computed: permit for the well; quality of the water; rain already in the soil: give it in irrigation_design.

### `hot_water_house`

Hot water of a house. Store, expansion vessel, insulation of the pipe and cost with a heat pump.

Inputs:

- `people`: people (example: `4`)
- `litres`: litres a day each at 40 C (example: `50`)
- `P`: heating power, W (example: `2000`)
- `store`: temperature of the store, C (example: `55`)
- `cold`: cold water, C (example: `12`)
- `pipe`: length of the recirculation pipe, m (example: `20`)
- `d`: outer diameter of the pipe, mm (example: `22`)
- `s`: thickness of the insulation, mm (example: `20`)
- `source`: temperature of the outside air, C (example: `7`)
- `mains`: pressure of the cold water, in metres (example: `30`)
- `price`: price of electricity for a kWh (example: `0.28`)

Steps:

1. `tank`, with `dhw_storage`: volume of the store
2. `pipe`, with `pipe_insulation`: heat lost by the recirculation
3. `vessel`, with `expansion_vessel`: vessel for the store. Fixed: `max_temperature = 70, safety_valve = 600000`
4. `pump`, with `heat_pump`: efficiency and cost of the heat

Rules for the shape:

- Above 60 C once a week, against legionella.
- Mixing valve before the taps.
- Recirculation with a timer.

Not computed: solar heat: solar_collector; safety valve of the store.

### `floor_heating_house`

Heated floor of a room. Heat needed, loops, pump and heat pump.

Inputs:

- `walls`: [area, U] of walls, windows and roof (example: `[[30, 0.25], [6, 1.3], [25, 0.2]]`)
- `volume`: volume, m3 (example: `68`)
- `n`: air changes an hour (example: `0.5`)
- `in_`: room temperature, C (example: `20`)
- `out`: coldest outside temperature, C (example: `-5`)
- `area`: free floor area, m2 (example: `22`)
- `pitch`: distance between the pipes, m (example: `0.15`)
- `cover`: resistance of the covering, m2K/W (example: `0.05`)
- `extra`: pressure of manifold and valves, Pa (example: `15000`)
- `price`: price of electricity for a kWh (example: `0.28`)

Steps:

1. `load`, with `building_heat_load`: heat needed
2. `floor`, with `floor_heating`: water, loops, pressure
3. `pump`, with `math_eval`: electric power of the pump, W. Formula: `q*n*(d+x)/0.4`, q = `floor.flow_each_loop`, n = `floor.loops`, d = `floor.pressure_drop`, x = `extra`
4. `hp`, with `heat_pump`: heat pump on the coldest day

Rules for the shape:

- Insulation under the pipes and a strip along the walls.
- One loop for each room, never under a joint of the screed.
- Heat the new screed slowly, after its curing time.

Not computed: summer cooling: the dew point comes first; control of each room.

### `wood_stove_cabin`

Cabin with a wood stove. Heat needed, wood for the winter, flue and air.

Inputs:

- `walls`: [area, U] of walls, roof, windows (example: `[[45, 0.4], [35, 0.3], [4, 1.8]]`)
- `volume`: volume, m3 (example: `70`)
- `n`: air changes an hour (example: `0.6`)
- `in_`: inside temperature, C (example: `19`)
- `out`: coldest temperature, C (example: `-10`)
- `hdd`: degree days of the season (example: `2800`)
- `u`: moisture of the wood (example: `0.18`)
- `eff`: efficiency of the stove (example: `0.75`)
- `H`: height of the flue, m (example: `5`)
- `need`: draught wanted by the stove, Pa (example: `12`)
- `gas`: temperature of the gas, C (example: `220`)

Steps:

1. `load`, with `building_heat_load`: power and energy
2. `stove`, with `wood_stove`: wood, air, flue
3. `D`, with `math_eval`: flue diameter: not below 130 mm. Formula: `max(0.13,d)`, d = `stove.flue_diameter`
4. `draught`, with `chimney_draft`: draught of the flue. Fixed: `ambient = 10`

Rules for the shape:

- Air from outside straight to the stove.
- A carbon monoxide alarm.
- Insulated flue, swept every year, ending above the ridge.

Not computed: distance of the flue from beams and roof: read the plate of the flue; people that sleep inside: shelter_air.

### `greenhouse`

Greenhouse. Heating in winter, air in summer, fan and water.

Inputs:

- `floor`: floor area, m2 (example: `50`)
- `skin`: area of walls and roof, m2 (example: `110`)
- `volume`: volume, m3 (example: `130`)
- `cover`: cover: single_film, double_film, single_glass, double_glass, polycarbonate (example: `"polycarbonate"`)
- `in_`: night temperature inside, C (example: `8`)
- `out`: coldest night, C (example: `-5`)
- `dh`: degree hours of the winter (example: `14000`)
- `sun`: strongest sun, W/m2 (example: `850`)
- `dT`: rise allowed in summer, C (example: `5`)
- `shade`: share taken by the shade cloth (example: `0.4`)
- `et`: evapotranspiration, mm a day (example: `5`)
- `p`: pressure for the fan, Pa (example: `40`)

Steps:

1. `winter`, with `greenhouse_heat`: heating
2. `summer`, with `greenhouse_heat`: air in the sun
3. `fan`, with `math_eval`: power of the fans, W. Formula: `q*p/0.4`, q = `summer.ventilation`, p = `p`
4. `vents`, with `math_eval`: openings if there are no fans, m2: a fifth of the floor. Formula: `0.2*a`, a = `floor`
5. `water`, with `irrigation_design`: water a day. Fixed: `efficiency = 0.9`

Rules for the shape:

- Openings at the ridge and low on the sides.
- Anchors against the wind: it is light and large.
- A thermometer with an alarm.

Not computed: wind and snow on the frame: snow_wind_load and wind_pressure; lamps.

### `septic_drainage`

Rain water into the ground. Peak flow, pipe, tank or trench that lets the water soak in.

Inputs:

- `area`: roof and paved area, m2 (example: `220`)
- `c`: runoff coefficient (example: `0.9`)
- `a`: rain curve: mm in one hour (example: `45`)
- `n`: rain curve: exponent (example: `0.35`)
- `slope`: slope of the pipe (example: `0.01`)
- `k`: permeability of the ground, m/s (example: `4e-05`)
- `w`: width of the trench, m (example: `1`)
- `d`: depth of the trench, m (example: `1.5`)
- `out`: flow allowed to the ditch, m3/s (example: `0.001`)

Steps:

1. `rain`, with `rain_runoff`: shower of 10 minutes and pipe. Fixed: `duration = 600`
2. `trench`, with `stormwater_storage`: trench full of gravel
3. `tank`, with `stormwater_storage`: or a tank with a slow outlet

Rules for the shape:

- Leaves and sand stopped before the trench.
- Cloth around the gravel.
- Overflow towards a place where water does no harm.

Not computed: waste water of the house: other rules; permission of the owner of the ditch.

### `road_or_path_setting_out`

Country road: levels, curve, earthwork. Close a levelling, stake a curve and a hump, count the earth to move.

Inputs:

- `readings`: [back, fore] at every station, m (example: `[[1.52, 0.83], [1.61, 1.12], [1.4, 1.878]]`)
- `start`: height of the first point, m (example: `100`)
- `end`: known height of the last point, m (example: `100.7`)
- `way`: length levelled, m (example: `300`)
- `R`: radius of the curve, m (example: `40`)
- `angle`: change of direction, degrees (example: `35`)
- `v`: speed, km/h (example: `30`)
- `g1`: slope before the hump (example: `0.06`)
- `g2`: slope after (example: `-0.04`)
- `L`: length of the vertical curve, m (example: `50`)
- `sections`: [distance, cut m2, fill m2] (example: `[[0, 6, 0], [20, 4, 1], [40, 0, 5]]`)
- `truck`: volume of a truck, m3 (example: `10`)

Steps:

1. `levels`, with `levelling`: heights
2. `curve`, with `curve_setting_out`: stakes of the curve. Fixed: `stake = 5`
3. `hump`, with `curve_setting_out`: heights along the hump. Fixed: `kind = "vertical", stake = 10`
4. `earth`, with `earthwork`: cut and fill

Rules for the shape:

- Ditch on the uphill side and a cross slope of 3 %.
- Compact the fill in layers of 20 to 30 cm.
- Look for pipes and cables before digging.

Not computed: thickness of the road bed; permits.

### `rc_slab_house`

Concrete slab of a house. Moment, bars, cracks, deflection and punching of a slab.

Inputs:

- `L`: span, m (example: `4.5`)
- `h`: thickness, m (example: `0.2`)
- `c`: cover of the bars, m (example: `0.03`)
- `phi`: diameter of the bars, m (example: `0.012`)
- `step`: distance between the bars, m (example: `0.15`)
- `fck`: strength of the concrete, MPa (example: `25`)
- `fyk`: yield of the bars, MPa (example: `450`)
- `g`: finishes and partitions, N/m2 (example: `2500`)
- `q`: live load, N/m2 (example: `2000`)
- `psi2`: lasting share of the live load (example: `0.3`)

Steps:

1. `dead`, with `math_eval`: dead load, N/m2. Formula: `25000*h+g`, h = `h`, g = `g`
2. `d`, with `math_eval`: depth of the bars, m. Formula: `h-c-p/2`, h = `h`, c = `c`, p = `phi`
3. `As`, with `math_eval`: bars in a metre, m2. Formula: `pi*p^2/4/s`, p = `phi`, s = `step`
4. `Mu`, with `math_eval`: design moment for a metre, one span. Formula: `(1.35*g+1.5*q)*l^2/8`, g = `dead`, q = `q`, l = `L`
5. `Vu`, with `math_eval`: design shear. Formula: `(1.35*g+1.5*q)*l/2`, g = `dead`, q = `q`, l = `L`
6. `strength`, with `concrete_section`: strength. Fixed: `b = 1`
7. `Ms`, with `math_eval`: moment in use. Formula: `(g+p*q)*l^2/8`, g = `dead`, p = `psi2`, q = `q`, l = `L`
8. `use`, with `concrete_service`: cracks, deflection, anchorage. Fixed: `b = 1`

Rules for the shape:

- Cross bars: at least a fifth of the main ones.
- Top bars over the supports.
- Keep the bars at their height with spacers: a centimetre lower on top costs a tenth of the strength.

Not computed: slab on columns: punching_shear; openings, fire, earthquake; props and time before removing them.

### `experiment_plan`

Plan and read an experiment. Few runs that tell which factor matters, the best settings, and what the part is worth afterwards.

Inputs:

- `factors`: name of each factor with its lowest and highest value (example: `{"nozzle temperature": [200, 220], "speed": [40, 60], "layer": [0.1, 0.2]}`)
- `results`: result of every run, in the order of the plan (example: `[31, 35, 28, 33, 30, 36, 25, 31]`)
- `goal`: max or min (example: `"max"`)
- `confirm`: results of new parts at the best settings (example: `[35.2, 36.1, 35.6, 34.9, 36.0, 35.4, 35.8, 35.1]`)
- `limit`: lowest value accepted (example: `32`)

Steps:

1. `plan`, with `doe_design`: the runs, with a shuffled order to do them. Fixed: `seed = 1`
2. `effects`, with `doe_design`: which factor matters
3. `proof`, with `distribution_fit`: scatter of the new parts, strange values. Fixed: `kind = "normal"`
4. `able`, with `process_capability`: how many parts would fail

Rules for the shape:

- Change all the factors together as in the plan, never one at a time.
- Do the runs in the shuffled order: drift then becomes noise and not a false effect.
- Always confirm the best settings with new parts.

Not computed: more than two levels: kind box_behnken or central_composite; several results to balance: pareto_front.

### `db_server_sizing`

Server for a database. Disk, memory, reads, power and cooling of a small database server.

Inputs:

- `rows`: rows of the main table (example: `50000000.0`)
- `row`: bytes of a row (example: `200`)
- `indexes`: indexes (example: `3`)
- `q`: queries a second (example: `2000`)
- `each`: rows read by a query (example: `5`)
- `hit`: share found in memory (example: `0.95`)
- `years`: growth: times the size of today (example: `3`)
- `disks`: disks (example: `4`)
- `size`: size of a disk, TB (example: `2`)
- `iops`: reads a second of a disk (example: `200000`)
- `latency`: time of a read, us (example: `100`)
- `watt`: power of the server, W (example: `350`)
- `backup`: minutes on battery (example: `10`)

Steps:

1. `db`, with `io_rate`: size and reads of today
2. `later`, with `math_eval`: TB after the growth, with as much free. Formula: `s*g/1e12*2`, s = `db.total_size`, g = `years`
3. `raid`, with `raid_storage`: mirror and stripe. Fixed: `level = 10`
4. `busy`, with `math_eval`: share of the reads of the disks: below 0.5. Formula: `d/n`, d = `db.disk_reads_per_second`, n = `raid.iops`
5. `ram`, with `math_eval`: GB of memory: all the indexes and a tenth of the table. Formula: `i*g/1e9+0.1*t*g/1e9`, i = `db.memory_for_indexes`, t = `db.table_size`, g = `years`
6. `ups`, with `battery_runtime`: battery: compare energy_needed with a kWh. Fixed: `energy = [1, "kWh"], voltage = 48, chemistry = "lead"`

Rules for the shape:

- A copy on another machine, and a restore tried every month.
- Logs and data on mirrors.
- Heat of the room: the watts of the server, all the year.

Not computed: locks and slow queries; network: network_delay; cooling of the room: cooling_load.

### `light_aircraft_wing_tail`

Wing and tail of a light aircraft or large model. Speeds, load on the wing, spar, tail and centre of gravity.

Inputs:

- `m`: take-off mass, kg (example: `14`)
- `b`: span, m (example: `3.2`)
- `c0`: chord at the root, m (example: `0.38`)
- `c1`: chord at the tip, m (example: `0.28`)
- `Cd0`: drag without lift (example: `0.03`)
- `CL`: largest lift coefficient (example: `1.3`)
- `n`: load factor allowed (example: `5`)
- `gust`: gust, m/s (example: `10`)
- `v`: cruise speed, m/s (example: `22`)
- `h`: height between the caps of the spar, m (example: `0.034`)
- `A`: area of a cap, mm2 (example: `40`)
- `strong`: strength of the caps in compression, MPa (example: `400`)
- `St`: tail area, m2 (example: `0.16`)
- `bt`: span of the tail, m (example: `0.85`)
- `lt`: distance between wing and tail, m (example: `1.15`)
- `Sf`: fin area, m2 (example: `0.07`)
- `parts`: [name, mass kg, distance behind the leading edge m] (example: `[["motor", 1.3, -0.35], ["battery", 2.2, -0.08], ["payload", 3.0, 0.1], ["structure", 7.5, 0.24]]`)

Steps:

1. `area`, with `math_eval`: wing area, m2. Formula: `b*(r+t)/2`, b = `b`, r = `c0`, t = `c1`
2. `mac`, with `math_eval`: mean aerodynamic chord, m. Formula: `2/3*(r^2+r*t+t^2)/(r+t)`, r = `c0`, t = `c1`
3. `fly`, with `flight_performance`: speeds and power
4. `wing`, with `wing_spar_loads`: spar at the root
5. `tail`, with `aircraft_stability`: centre of gravity and margin

Rules for the shape:

- Weigh the finished aircraft and measure its balance: the sum of the parts is only a plan.
- Proof of the wing with sandbags up to the limit load before flying.
- First flight at the front limit of the balance.

Not computed: flutter, joints, buckling of the skin; certification and permits: with people on board a professional is compulsory; controls and servos.

### `motorcycle_chassis`

Motorcycle or kart. Gears, suspension, braking and cornering.

Inputs:

- `curve`: torque curve [[rpm, N m]] (example: `[[3000, 8], [6000, 10], [9000, 9], [10500, 6]]`)
- `gears`: number of gears (example: `5`)
- `first`: ratio of the first gear (example: `2.8`)
- `last`: ratio of the last gear (example: `0.95`)
- `primary`: primary ratio (example: `3.4`)
- `final`: final ratio (example: `3.0`)
- `r`: wheel radius, m (example: `0.3`)
- `m`: mass with rider, kg (example: `180`)
- `cda`: drag area, m2 (example: `0.5`)
- `grade`: slope to climb (example: `0.0`)
- `front`: share of the mass on the front (example: `0.48`)
- `unsprung`: unsprung mass in front, kg (example: `12`)
- `sag`: sag in front, m (example: `0.035`)
- `travel`: travel in front, m (example: `0.12`)
- `mr`: motion ratio in front: 1 for a fork (example: `1.0`)
- `forks`: springs of the fork (example: `2`)
- `h`: height of the centre of gravity, m (example: `0.6`)
- `L`: wheelbase, m (example: `1.35`)
- `mu`: grip (example: `0.9`)
- `v`: speed before braking, m/s (example: `25`)
- `R`: radius of a bend, m (example: `40`)

Steps:

1. `gears`, with `gear_ratios`: speed in each gear
2. `load`, with `math_eval`: sprung mass on the front, kg. Formula: `m*f-u`, m = `m`, f = `front`, u = `unsprung`
3. `brake`, with `vehicle_braking`: braking
4. `fork`, with `vehicle_suspension`: front suspension. Fixed: `wheels = 1`
5. `each`, with `math_eval`: stiffness of each spring, N/mm. Formula: `k/n/1000`, k = `fork.k_spring`, n = `forks`
6. `bend`, with `math_eval`: fastest speed in the bend, km/h. Formula: `sqrt(m*9.80665*r)*3.6`, m = `mu`, r = `R`
7. `lean`, with `math_eval`: lean angle at that speed, degrees. Formula: `atan(m)*180/pi`, m = `mu`

Rules for the shape:

- Set the sag with the rider in full gear.
- More damping in rebound than in compression.
- A stiffer spring before more damping if it hits the stop.

Not computed: strength of frame and fork: frame; trail and steering head angle; rules for the road.

### `motor_boat_engine_match`

Motor boat: hull, engine, propeller. Power for a speed, propeller that lets the engine reach its speed, fuel and range.

Inputs:

- `mass`: mass of the loaded boat, kg (example: `900`)
- `v`: speed wanted, m/s (example: `13`)
- `C`: Crouch constant of the hull (example: `160`)
- `curve`: power at full throttle [[rpm, W]] (example: `[[2000, 14000], [3500, 30000], [4500, 40000], [5500, 44000]]`)
- `Pp`: power absorbed by the propeller, W (example: `44000`)
- `np`: at this engine speed, rpm (example: `5300`)
- `rated`: rated engine speed, rpm (example: `5500`)
- `reduction`: reduction of the leg (example: `2.0`)
- `pitch`: pitch of the propeller, inches (example: `15`)
- `slip`: slip (example: `0.12`)
- `tank`: fuel tank, L (example: `70`)

Steps:

1. `need`, with `hull_resistance`: power at the shaft for this speed. Fixed: `mode = "planing"`
2. `match`, with `propeller_match`: engine and propeller
3. `top`, with `hull_resistance`: speed with all the power: compare with the speed of the pitch. Fixed: `mode = "planing"`
4. `hours`, with `math_eval`: hours at full throttle with a third left. Formula: `t/1000/q/3600*2/3`, t = `tank`, q = `match.fuel_volume_flow`
5. `range`, with `math_eval`: range at that speed, km. Formula: `h*v*3.6`, h = `hours`, v = `top.speed`

Rules for the shape:

- Try with the usual load: the engine must reach its rated speed.
- A third of the fuel to go, a third to come back, a third in reserve.

Not computed: stability: hull_stability; cavitation and height of the engine on the transom.

### `trailer_complete`

Small trailer. Balance, hook, axle, suspension and bearings.

Inputs:

- `m`: loaded mass, kg (example: `750`)
- `x`: centre of gravity from the hook, m (example: `2.85`)
- `axle`: axle from the hook, m (example: `3.0`)
- `car`: mass of the car, kg (example: `1500`)
- `hook`: largest mass on the hook, kg (example: `75`)
- `unsprung`: mass of axle and wheels, kg (example: `90`)
- `sag`: sag of the springs, m (example: `0.05`)
- `travel`: travel, m (example: `0.13`)
- `track`: distance between the wheels, m (example: `1.5`)
- `seat`: distance between the springs, m (example: `1.1`)
- `strength`: allowed stress in the axle, MPa (example: `120`)
- `Cd`: dynamic load of a bearing, N (example: `30000`)
- `r`: wheel radius, m (example: `0.29`)
- `v`: speed, km/h (example: `80`)

Steps:

1. `balance`, with `trailer_load`: hook and axle
2. `one`, with `math_eval`: sprung mass on each side, kg. Formula: `f/9.80665/2-u/2`, f = `balance.axle_load`, u = `unsprung`
3. `spring`, with `vehicle_suspension`: spring of each side. Fixed: `damping_ratio = 0.2`
4. `M`, with `math_eval`: moment in the axle with a bump of 2.5 g, N m. Formula: `2.5*f/2*(t-s)/2`, f = `balance.axle_load`, t = `track`, s = `seat`
5. `d`, with `math_eval`: diameter of a solid round axle, mm. Formula: `1000*(32*m/(pi*s*1e6))^(1/3)`, m = `M`, s = `strength`
6. `rpm`, with `math_eval`: speed of the wheel, rpm. Formula: `v/3.6/(2*pi*r)*60`, v = `v`, r = `r`
7. `F`, with `math_eval`: load of each of two bearings in a wheel, N. Formula: `1.3*f/4`, f = `balance.axle_load`
8. `life`, with `bearing_life`: life of the bearings. Fixed: `type = "roller"`

Rules for the shape:

- Hook load between 4 and 7 % of the mass.
- Lights, brakes and papers as the law asks.
- Tighten the wheels again after 50 km.

Not computed: frame of the trailer: frame; overrun brake; approval for the road.

### `gas_turbine_rotor`

Small gas turbine: cycle, blades, disc and compressor wheel. From the power wanted to the blades, the disc and the compressor wheel of a single-shaft turbine.

Inputs:

- `P`: electric power wanted, W (example: `30000`)
- `fuel`: hydrogen, methane, propane, diesel or ethanol (example: `"propane"`)
- `r`: pressure ratio of the compressor (example: `3.0`)
- `T`: temperature before the turbine, C (example: `900`)
- `n`: speed, rpm (example: `62000`)
- `Dm`: mean diameter of the blades, m (example: `0.125`)
- `hub`: hub of the compressor wheel, m (example: `0.02`)
- `t`: thickness of the disc, mm (example: `14`)
- `mb`: mass of one blade, g (example: `2.5`)
- `Sb`: strength of the blades at their temperature, MPa (example: `650`)
- `Rm`: strength of the disc at its temperature, MPa (example: `1150`)
- `Re`: yield of the disc at its temperature, MPa (example: `950`)

Steps:

1. `cycle`, with `microturbine`: air, fuel and power of turbine and compressor
2. `inlet`, with `math_eval`: pressure before the turbine, Pa, 6 % lost on the way. Formula: `101325*r*0.94`, r = `r`
3. `stage`, with `turbine_stage`: angles, number and height of the blades
4. `root`, with `math_eval`: diameter of the disc under the blades, m. Formula: `d-h`, d = `Dm`, h = `stage.height_rotor`
5. `disc`, with `disc_stress`: stress of the disc and burst speed. Fixed: `rho = 8200, delta_T = 150`
6. `wheel`, with `radial_impeller`: compressor wheel on the same shaft. Fixed: `machine = "compressor", efficiency = 0.7`

Rules for the shape:

- Loading below 2 and reaction at the hub above 0: otherwise change speed or diameter.
- Burst speed at least 1.5 times the working speed, and a steel guard around the rotor.
- The same speed must suit turbine and compressor: change n until both are good.

Not computed: creep of the blades: creep; critical speeds and bearings: critical_speed, journal_bearing; combustor and shape of the channels: a flow simulation; test of the rotor to overspeed, by experts.

### `centrifugal_pump_wheel`

Centrifugal pump from flow and head. Wheel, shaft power and suction of a pump to build or to print.

Inputs:

- `Q`: flow, m3/h (example: `20`)
- `H`: head, m (example: `20`)
- `n`: speed, rpm (example: `2900`)
- `b2`: angle of the blades at the outlet, deg (example: `25`)
- `z`: number of blades (example: `6`)
- `hub`: hub at the eye, mm (example: `0`)
- `pa`: pressure on the water, Pa (example: `101325`)
- `pv`: vapour pressure of the water, Pa (example: `2340`)
- `lift`: height of the pump above the water, m (example: `2`)
- `loss`: losses in the suction pipe, m (example: `0.8`)
- `tau`: allowed stress of the shaft in torsion, MPa (example: `30`)

Steps:

1. `wheel`, with `radial_impeller`: diameters, width and angles of the wheel
2. `suction`, with `math_eval`: suction head available, m. Formula: `(pa-pv)/(998*9.80665)-h-l`, pa = `pa`, pv = `pv`, h = `lift`, l = `loss`
3. `margin`, with `math_eval`: suction head left over, m: at least 0.5. Formula: `a-r`, a = `suction`, r = `wheel.npsh_required`
4. `shaft`, with `math_eval`: least diameter of the shaft, mm. Formula: `1000*(16*T/(pi*s*1000000))^(1/3)`, T = `wheel.torque`, s = `tau`
5. `disc`, with `disc_stress`: wheel printed in plastic: stress from the speed. Fixed: `thickness = [5, "mm"], rho = 1240, E = [1.7, "GPa"]`

Rules for the shape:

- A negative margin means cavitation: lower the pump, a wider pipe or a slower wheel.
- Leave 0.2 to 0.5 mm between wheel and casing: the water that goes back is the largest loss of small pumps.

Not computed: casing and its spiral; seals and bearings; the real curve: measured on the first pump.

### `shell_tube_cooler`

Shell-and-tube cooler. Number of tubes, shell and pressure drops to cool oil with water.

Inputs:

- `mo`: oil flow, kg/s (example: `2.5`)
- `To`: oil in, C (example: `80`)
- `mw`: water flow, kg/s (example: `2`)
- `Tw`: water in, C (example: `20`)
- `Tw2`: water out, C (example: `35`)
- `do`: tube outside, mm (example: `19`)
- `wall`: tube wall, mm (example: `1.65`)
- `L`: tube length, m (example: `2.4`)
- `np`: tube passes (example: `4`)
- `gap`: distance between the baffles, mm (example: `70`)
- `mu`: viscosity of the oil at the mean temperature, Pa s (example: `0.006`)
- `p`: pressure of the oil, bar (example: `6`)
- `S`: allowable stress of the shell, MPa (example: `138`)

Steps:

1. `size`, with `shell_tube_exchanger`: tubes, shell, exchange and pressure drops
2. `head`, with `vessel_head`: thickness of shell and heads
3. `pump`, with `math_eval`: power of the water pump for the tubes alone, W. Formula: `dp*m/996/0.6`, dp = `size.dp_tube`, m = `mw`

Rules for the shape:

- Too much pressure drop in the shell: wider baffles. Too little exchange: closer baffles.
- Dirty fluid in the tubes, which a brush can clean.
- The tubes that vibrate break: support them at every baffle.

Not computed: tube plate and expansion between tubes and shell; nozzles and their losses; corrosion and choice of the materials.

### `pressure_vessel_heads`

Pressure vessel with heads and a pipe connection. Shell, dished ends, reinforcement of an opening and safety valve of an air receiver.

Inputs:

- `p`: design pressure, bar (example: `11`)
- `D`: inside diameter, m (example: `0.5`)
- `L`: length of the cylinder, m (example: `1.2`)
- `S`: allowable stress of the code, MPa (example: `138`)
- `E`: efficiency of the welds (example: `0.85`)
- `c`: corrosion allowance, mm (example: `1`)
- `t`: thickness of the sheet, mm (example: `6`)
- `hole`: bore of the connection, mm (example: `80`)
- `tn`: thickness of the connection, mm (example: `5`)
- `air`: air of the compressor, kg/h (example: `60`)

Steps:

1. `head`, with `vessel_head`: thickness of heads and shell. Fixed: `type = "torispherical"`
2. `hole`, with `vessel_opening`: material around the opening. Fixed: `weld_leg = [4, "mm"]`
3. `volume`, with `math_eval`: volume, L. Formula: `1000*(pi*d^2/4*l+2*v)`, d = `D`, l = `L`, v = `head.volume`
4. `valve`, with `relief_valve`: safety valve. Fixed: `kind = "gas", T = [40, "C"], M = [28.97, "g/mol"]`
5. `energy`, with `math_eval`: energy set free if it bursts, kJ. Formula: `p*100000*v/1000/0.4*(1-(1/(p+1))^(0.4/1.4))/1000`, p = `p`, v = `volume`

Rules for the shape:

- Test with water at 1.43 times the pressure, never with air.
- A receiver rusts from inside: drain it, and measure its thickness with ultrasound.

Not computed: supports, lifting lugs, external pressure; fatigue when it fills many times a day; certification: directive 2014/68/EU, approved welders.

### `lifting_electromagnet`

Holding electromagnet. Poles, turns, wire, heat and switch-off of a magnet that holds a load.

Inputs:

- `F`: weight to hold, N (example: `150`)
- `k`: safety factor (example: `3`)
- `A`: area of one pole, cm2 (example: `6`)
- `g`: gap: paint, rust, roughness, mm (example: `0.15`)
- `Lc`: length of the core, m (example: `0.16`)
- `V`: voltage, V (example: `24`)
- `lw`: mean length of a turn, m (example: `0.12`)
- `Aw`: window for the wire, cm2 (example: `5`)
- `As`: surface that cools, cm2 (example: `150`)
- `duty`: share of the time it is on (example: `0.5`)

Steps:

1. `pull`, with `math_eval`: force to design for, N. Formula: `f*k`, f = `F`, k = `k`
2. `coil`, with `electromagnet`: turns, wire, current and heat
3. `henry`, with `math_eval`: inductance of the coil, H. Formula: `n^2*1.2566370614e-6*a/10000/(2*g/1000+l*1.2/1500)`, n = `coil.turns`, a = `A`, g = `g`, l = `Lc`
4. `off`, with `inductive_clamp`: voltage and energy when it switches off. Fixed: `V_clamp = 36, rate = 1`

Rules for the shape:

- Thin plates carry less flux: try the real load.
- Never people under a load held by a magnet; a battery holds it when the mains fail.

Not computed: magnetism that remains in the steel: a thin brass shim releases the load; alternating current: it hums and needs a laminated core.

### `mains_supply_safety`

Mains side of a power supply. Filter against disturbances, leakage current and insulation distances on the board.

Inputs:

- `f`: first disturbed frequency above 150 kHz, kHz (example: `180`)
- `cm`: common noise measured or assumed, dBuV (example: `100`)
- `dm`: differential noise, dBuV (example: `95`)
- `lim`: limit of the standard, dBuV (example: `65`)
- `Lc`: common mode choke, mH (example: `5`)
- `Ls`: its stray inductance, uH (example: `22.2`)
- `leak`: leakage allowed, mA (example: `0.75`)
- `V`: working voltage between mains and output, V (example: `250`)
- `cat`: overvoltage category: II for an appliance with a plug (example: `"II"`)
- `have`: creepage on the board, mm (example: `8`)
- `air`: clearance on the board, mm (example: `6`)

Steps:

1. `filter`, with `mains_filter`: capacitors X and Y, leakage, resistor
2. `distance`, with `insulation_distance`: distances between mains and the side that people touch. Fixed: `mains_voltage = 230, insulation = "reinforced"`

Rules for the shape:

- A fuse and a varistor before the filter.
- No copper, screw or label inside the insulation strip.
- Mains voltage kills: a finished, certified module is the safer choice.

Not computed: emissions: measured in a laboratory; dielectric strength test; transformer: flyback_converter.

### `speaker_cabinet`

Loudspeaker cabinet. Box, port, panels and crossover frequency from the data of the speaker.

Inputs:

- `fs`: resonance of the speaker, Hz (example: `38`)
- `Qts`: total Q of the speaker (example: `0.33`)
- `Vas`: equivalent volume, L (example: `45`)
- `port`: diameter of the port, mm (example: `75`)
- `Sd`: area of the cone, cm2 (example: `220`)
- `xm`: travel of the cone, mm (example: `5`)
- `extra`: volume of speaker, port and braces, L (example: `2.5`)
- `wall`: thickness of the panels, mm (example: `18`)

Steps:

1. `sealed`, with `speaker_box`: sealed box, for comparison. Fixed: `type = "sealed"`
2. `vented`, with `speaker_box`: vented box with the flattest bass. Fixed: `type = "vented"`
3. `side`, with `math_eval`: inside width, mm, with sides 1 : 1.25 : 1.6. Formula: `1000*((v*1000+e)/1000/(1.6*1.25))^(1/3)`, v = `vented.volume`, e = `extra`
4. `depth`, with `math_eval`: inside depth, mm. Formula: `1.25*w`, w = `side`
5. `height`, with `math_eval`: inside height, mm. Formula: `1.6*w`, w = `side`
6. `beam`, with `math_eval`: above this frequency the cone beams, Hz: crossover below it. Formula: `343.2/(pi*sqrt(4*s/10000/pi))`, s = `Sd`
7. `panel`, with `math_eval`: area of the panels, m2. Formula: `2*((w+2*t)*(h+2*t)+(d)*(h+2*t)+(w)*(d))/1000000`, w = `side`, d = `depth`, h = `height`, t = `wall`

Rules for the shape:

- Glue and seal every joint: a leak ruins the tuning.
- A brace between the largest panels.
- Cut the port longer and shorten it while you measure the impedance.

Not computed: crossover parts: rlc_filter; the room: room_modes.

### `rocket_engine_study`

Study of a small rocket engine. Nozzle, chamber, heat and flight on paper, from data of a combustion program.

Inputs:

- `F`: thrust, N (example: `1000`)
- `pc`: chamber pressure, bar (example: `20`)
- `Tc`: gas temperature, K (example: `2900`)
- `g`: gamma of the gas (example: `1.22`)
- `M`: molar mass of the gas, g/mol (example: `22`)
- `mr`: oxidizer over fuel, by mass (example: `2.2`)
- `Ls`: volume of the chamber over its throat, m (example: `1.1`)
- `t`: burn time, s (example: `10`)
- `dry`: mass without propellant, kg (example: `25`)
- `d`: diameter of the rocket, m (example: `0.16`)
- `S`: allowed stress of the hot chamber wall, MPa (example: `60`)

Steps:

1. `nozzle`, with `rocket_nozzle`: throat, exit, chamber and heat
2. `prop`, with `math_eval`: propellant, kg. Formula: `m*t`, m = `nozzle.mass_flow`, t = `t`
3. `wall`, with `math_eval`: least wall of the chamber, mm. Formula: `1000*p*0.1*d/(2*s)`, p = `pc`, d = `nozzle.chamber_diameter`, s = `S`
4. `fly`, with `rocket_flight`: speed and height. Fixed: `Cd = 0.5`

Rules for the shape:

- Study only: pressure and oxidizers kill. Launches and tests need permits, a range and experts.
- A throat with more than 5 MW/m2 melts bare steel in seconds: graphite, cooling or a very short burn.

Not computed: combustion: gamma, temperature and molar mass from a program; injector, ignition, instability; cooling channels; tanks, valves, recovery.

### `cycloidal_joint`

Joint of a robot with a cycloidal reducer. Disc, pins and contact of a cycloidal reducer, and a strain wave gear as the alternative.

Inputs:

- `T`: torque at the joint, N m (example: `30`)
- `n`: speed of the motor, rpm (example: `2000`)
- `z`: pins of the ring (example: `16`)
- `Dp`: circle of the pins, mm (example: `80`)
- `dp`: diameter of the pins, mm (example: `6`)
- `e`: eccentricity, mm (example: `1.5`)
- `b`: thickness of a disc, mm (example: `8`)
- `zo`: output pins (example: `6`)
- `Do`: circle of the output pins, mm (example: `42`)
- `do`: diameter of the output pins, mm (example: `6`)
- `play`: factor for the play: not all the pins push (example: `1.7`)
- `sH`: contact stress allowed, MPa (example: `1100`)
- `Tr`: rated torque of the strain wave gear in the catalogue, N m (example: `39`)
- `hours`: life wanted, h (example: `10000`)

Steps:

1. `load`, with `math_eval`: torque to design the contact for, N m. Formula: `t*k`, t = `T`, k = `play`
2. `cyclo`, with `cycloidal_drive`: ratio, forces, contact
3. `motor`, with `math_eval`: torque of the motor, N m. Formula: `t/r/0.85`, t = `T`, r = `cyclo.ratio`
4. `out`, with `math_eval`: speed of the joint, rpm. Formula: `n/r`, n = `n`, r = `cyclo.ratio`
5. `strain`, with `strain_wave_gear`: life of a strain wave gear with the same work

Rules for the shape:

- Two discs at 180 degrees, or it shakes.
- Hardened steel for pins and discs; printed discs only for small torques.

Not computed: play and its correction; bearing of the eccentric: bearing_life with eccentric_force; strain wave gears are made from ratio 30 up: below, two stages.

### `carburettor_setup`

Carburettor of a small engine. Venturi, main jet and air for full power, at home and in the mountains.

Inputs:

- `bore`: bore, mm (example: `52`)
- `stroke`: stroke, mm (example: `58`)
- `n`: speed at full power, rpm (example: `8000`)
- `strokes`: 2 or 4 strokes (example: `4`)
- `ve`: filling of the cylinder (example: `0.85`)
- `v`: air speed wanted in the venturi, m/s (example: `75`)
- `gain`: depression at the jet over that of the venturi: 1 if unknown (example: `2.5`)
- `pulse`: highest flow over the mean: 2 to 3 for one cylinder, 1 for many (example: `2.5`)
- `p`: air pressure in the mountains, Pa (example: `80000`)

Steps:

1. `size`, with `math_eval`: displacement, cm3. Formula: `pi*b^2/4*s/1000`, b = `bore`, s = `stroke`
2. `home`, with `carburettor_jets`: venturi and main jet at sea level
3. `high`, with `carburettor_jets`: main jet in the mountains, same venturi
4. `change`, with `math_eval`: smaller jet in the mountains, %. Formula: `100*(1-b/a)`, a = `home.jet_diameter`, b = `high.jet_diameter`

Rules for the shape:

- Start 10 % larger and go down: a lean mixture melts the piston.
- Change one thing at a time and write it down.

Not computed: needle, idle circuit and air corrector; emissions and approval.

### `disc_spring_stack`

Stack of disc springs that keeps a clamp tight. Springs, number in the stack and travel for a clamp that must not loosen.

Inputs:

- `F`: clamping force, N (example: `12000`)
- `De`: outside diameter, mm (example: `50`)
- `Di`: inside diameter, mm (example: `25.4`)
- `t`: thickness, mm (example: `3`)
- `h0`: height of the cone, mm (example: `1.1`)
- `lost`: travel that wear and settling take away, mm (example: `0.5`)

Steps:

1. `work`, with `math_eval`: working deflection of one spring, mm. Formula: `0.75*h`, h = `h0`
2. `one`, with `disc_spring`: force and stress of one spring at 75 % of its travel
3. `pairs`, with `math_eval`: springs in the same direction, to add their forces. Formula: `ceil(f/p)`, f = `F`, p = `one.force`
4. `series`, with `math_eval`: groups one against the other, so that the travel lost is at most 20 %. Formula: `max(2,ceil(lost/(0.2*h)))`, lost = `lost`, h = `work`
5. `number`, with `math_eval`: springs in all. Formula: `a*b`, a = `pairs`, b = `series`
6. `left`, with `math_eval`: travel left after the wear, %. Formula: `100*(1-lost/(n*s))`, lost = `lost`, n = `series`, s = `work`

Rules for the shape:

- A hardened washer under the stack and a pin inside to guide it.
- At most 3 springs in the same direction: friction grows.

Not computed: fatigue when the force changes often; relaxation above 100 C.

### `small_lathe_spindle`

Spindle of a small lathe. Cut, stiffness, bearings and speed of a spindle to build.

Inputs:

- `Dw`: largest diameter to turn, mm (example: `60`)
- `vc`: cutting speed, m/min (example: `120`)
- `ap`: depth of cut, mm (example: `1`)
- `f`: feed, mm/rev (example: `0.12`)
- `kc`: cutting pressure of the material, MPa (example: `2200`)
- `d`: spindle between the bearings, mm (example: `40`)
- `span`: distance between the bearings, mm (example: `130`)
- `a`: overhang of the nose, mm (example: `55`)
- `kf`: stiffness of the front bearing, N/um (example: `250`)
- `kr`: stiffness of the rear bearing, N/um (example: `150`)
- `CA`: dynamic capacity of the front bearing, N (example: `30000`)
- `CB`: dynamic capacity of the rear bearing, N (example: `25000`)
- `Y`: axial factor Y of the bearings (example: `1.6`)

Steps:

1. `speed`, with `math_eval`: speed, rpm. Formula: `1000*v/(pi*d)`, v = `vc`, d = `Dw`
2. `force`, with `math_eval`: cutting force, N. Formula: `k*a*f`, k = `kc`, a = `ap`, f = `f`
3. `power`, with `math_eval`: power at the tool, W. Formula: `F*v/60`, F = `force`, v = `vc`
4. `nose`, with `spindle_stiffness`: deflection at the nose and best distance between the bearings
5. `front`, with `math_eval`: load on the front bearing, N. Formula: `F*(1+a/s)`, F = `force`, a = `a`, s = `span`
6. `rear`, with `math_eval`: load on the rear bearing, N. Formula: `F*a/s`, F = `force`, a = `a`, s = `span`
7. `axial`, with `math_eval`: feed force, about half of the cutting force, N. Formula: `0.5*F`, F = `force`
8. `bearings`, with `bearing_pair`: life of the two bearings

Rules for the shape:

- The nose decides the finish: keep the overhang short.
- Warm up at half speed, then set the preload again.

Not computed: belt and motor: timing_belt, motor_selection; chatter: chatter_lobes; guard of the chuck.

### `industrial_network`

Network of a cell with more machines. Cycle time, cable and stop of machines on a serial bus.

Inputs:

- `baud`: speed of the bus, bit/s (example: `115200`)
- `nodes`: devices on the bus (example: `12`)
- `regs`: registers read from each device (example: `16`)
- `len`: length of the cable, m (example: `80`)
- `want`: cycle wanted, ms (example: `250`)
- `v`: speed of the part that moves, m/s (example: `0.5`)
- `plc`: cycle of the controller, ms (example: `10`)

Steps:

1. `bus`, with `field_bus`: cycle and limits of the bus
2. `ms`, with `math_eval`: cycle of the bus, ms. Formula: `1000*c`, c = `bus.cycle_time`
3. `spare`, with `math_eval`: time left over, %: at least 30. Formula: `100*(1-c/w)`, c = `ms`, w = `want`
4. `react`, with `math_eval`: worst reaction of the cell, ms. Formula: `2*c+2*p`, c = `ms`, p = `plc`
5. `travel`, with `math_eval`: what the part does before it reacts, mm. Formula: `v*t`, v = `v`, t = `react`

Rules for the shape:

- Emergency stop on its own wires or on a safety bus, never on this one.
- 120 ohm at the two ends only, shield to earth at one end.

Not computed: retries after errors; Ethernet: network_delay; safety: safety_stop.

### `mobile_yard_crane`

Small mobile crane or engine hoist. Does it tip, how much counterweight does it need, and does the boom hold?

Inputs:

- `load`: mass to lift with hook and slings, kg (example: `250`)
- `r`: distance of the hook from the column, m (example: `1.5`)
- `front`: front supports from the column, m (example: `1.0`)
- `back`: back supports from the column, m (example: `0.5`)
- `own`: mass of the crane without boom and counterweight, kg (example: `90`)
- `xo`: its centre from the column, positive towards the load, m (example: `0.1`)
- `mb`: mass of the boom, kg (example: `30`)
- `mc`: mass of the counterweight, kg (example: `100`)
- `xc`: distance of the counterweight behind the column, m (example: `0.4`)
- `h`: height of the tip of the boom, m (example: `2.2`)
- `slope`: slope of the ground towards the load, degrees: a yard is rarely flatter than 2 (example: `2`)
- `profile`: square or rectangular tube of the boom (example: `"RHS 100x100x5"`)
- `fy`: yield strength of the steel, Pa (example: `235000000.0`)
- `kick`: dynamic factor: 1.3 for a workshop hoist (example: `1.3`)
- `pad`: area of the smallest support on the ground, cm2 (example: `100`)

Steps:

1. `half`, with `math_eval`: centre of the boom, m. Formula: `r/2`, r = `r`
2. `behind`, with `math_eval`: position of the counterweight, m. Formula: `-x`, x = `xc`
3. `low`, with `math_eval`: height of the centre of the crane, m: about a third. Formula: `h/3`, h = `h`
4. `tip`, with `crane_tipping`: tipping load, rated load, largest distance, counterweight to add
5. `force`, with `math_eval`: force on the tip with its shock, N. Formula: `m*9.80665*k`, m = `load`, k = `kick`
6. `tube`, with `steel_profile`: section of the boom
7. `bend`, with `beam_calc`: moment at the column and movement of the tip. Fixed: `support = "cantilever", load = "point", E = 210000000000.0`
8. `stress`, with `math_eval`: share of the yield strength used at the column: 0.5 or less. Formula: `f*r/w/s`, f = `force`, r = `r`, w = `tube.Wel_y`, s = `fy`

Rules for the shape:

- Mark the rated load of every position of the hook on the boom.
- Move the crane only with the load low, near the column and on a flat floor.
- Every added counterweight is fastened: one that slides away tips the crane.

Not computed: cylinder of the boom: hydraulic_cylinders, cylinder_load; pins and lugs: pin_joint, lifting_lug; column in bending and its welds: weld_group; test with 1.25 times the load, and the rules on lifting machines.

### `audio_power_amplifier`

Audio power amplifier. Supply, heat sink and gain from the watts and the loudspeaker.

Inputs:

- `P`: power on the loudspeaker, W (example: `40`)
- `R`: impedance of the loudspeaker, ohm (example: `8`)
- `ch`: channels (example: `2`)
- `level`: input signal for full power, V rms (example: `1`)
- `drop`: voltage lost in the output transistors, V: 4 for an integrated amplifier (example: `4`)
- `Rj`: thermal resistance from chip to case, K/W (example: `1`)
- `Tj`: highest temperature of the chip, C (example: `125`)
- `T`: air around the heat sink, C (example: `40`)
- `w`: width of the heat sink, mm (example: `250`)
- `l`: height of the heat sink, mm (example: `150`)
- `fin`: length of the fins, mm (example: `40`)

Steps:

1. `amp`, with `audio_amplifier`: volts, heat, heat sink, gain. Fixed: `packages = 1`
2. `sink`, with `heatsink_design`: what this heat sink does
3. `spare`, with `math_eval`: heat sink needed over the real one: at least 1. Formula: `n/h`, n = `amp.heatsink_needed`, h = `sink.R_th`
4. `ac`, with `math_eval`: voltage of each winding of the transformer without load, V rms. Formula: `(v+1.5)/sqrt(2)`, v = `amp.rail_idle`
5. `va`, with `math_eval`: transformer, VA, for a sine at full power; for music half is usual. Formula: `p/0.6`, p = `amp.supply_power`
6. `caps`, with `rectifier_filter`: capacitor of each side. Fixed: `ripple = 3`
7. `bass`, with `math_eval`: uF in series with the loudspeaker only if the supply is single, for 10 Hz. Formula: `1/(2*pi*10*r)*1000000`, r = `R`

Rules for the shape:

- Look at the largest voltage without load, not at the nominal one: it destroys chips and capacitors.
- Fuse in every side of the supply, and a relay that disconnects the loudspeaker if the output has a direct voltage.

Not computed: stability and distortion: data sheet of the amplifier; safe area of the output transistors with a real loudspeaker; box: guided project speaker_cabinet; mains side: guided project mains_supply_safety.

### `printed_motion_printer`

3D printer with printed supports: round rods, ball screws, belts. Every part that moves and holds: linear bushings with their circlips, rods, printed housings checked with finite elements, belts for X and Y, ball screw for Z, motors, screws and tolerances.

Inputs:

- `plastic`: filament of the supports, id of print_material (example: `"bambu_petg_basic"`)
- `T`: air around the supports, C (example: `40`)
- `bush`: linear bushing (example: `"LM12UU"`)
- `span`: free length of a rod, mm (example: `420`)
- `apart`: distance between the two bushings of a rod, mm (example: `60`)
- `mx`: mass that the belts move, kg (example: `0.9`)
- `a`: acceleration in X and Y, m/s2 (example: `5`)
- `v`: speed in X and Y, m/s (example: `0.3`)
- `teeth`: teeth of the belt pulley, pitch 2 mm (example: `20`)
- `strand`: stiffness of the belt, N for a strain of 1, from its catalogue (example: `20000`)
- `motor`: motors (example: `"NEMA23"`)
- `hold`: holding torque of the motor, N m (example: `1.26`)
- `I`: current of the motor, A peak (example: `1.8`)
- `Rw`: resistance of a winding, ohm (example: `0.9`)
- `Lw`: inductance of a winding, mH (example: `2.5`)
- `U`: supply, V (example: `24`)
- `Jm`: inertia of the rotor, kg cm2 (example: `0.3`)
- `Lm`: length of the motor, mm (example: `56`)
- `mz`: mass that the Z screws lift, kg (example: `4`)
- `nz`: number of Z screws (example: `2`)
- `lead`: lead of the ball screw, mm (example: `5`)
- `ds`: root diameter of the screw, mm (example: `10`)
- `Ls`: free length of the screw, mm (example: `380`)
- `Cs`: dynamic rating of the screw, N (example: `3800`)
- `wall`: plastic around the bushing, mm (example: `6`)
- `foot`: thickness of the base of the support, mm (example: `8`)
- `hole_error`: how much printed holes come out small, mm: measure it (example: `0.2`)

Steps:

1. `bearing`, with `bearing_size`: size and ratings of the bushing
2. `plastic`, with `print_material`: strength in and across the layers
3. `push`, with `math_eval`: force of the acceleration with half more for friction, N. Formula: `m*a*1.5`, m = `mx`, a = `a`
4. `side`, with `math_eval`: load on the two rods, N. Formula: `sqrt((m*9.80665)^2+(m*a)^2)`, m = `mx`, a = `a`
5. `rod`, with `shaft_guide`: bending of the rods, tilt and life of the bushings. Fixed: `shafts = 2, bushings_per_shaft = 2`
6. `rod_fit`, with `math_eval`: rod: hardened and ground, tolerance h6, mm. Formula: `d*1000`, d = `bearing.d`
7. `h6`, with `iso_fit`: limits of the rod and of its seats. Fixed: `hole = "H7", shaft = "h6"`
8. `bore`, with `print_hole`: bore to draw for the bushing: it goes in by hand, never forced. Fixed: `fit = "snug", axis = "vertical"`
9. `quarter`, with `math_eval`: strength left for a load that stays, Pa. Formula: `s/4`, s = `plastic.strength`
10. `ring`, with `circlip`: circlip DIN 472 on both sides of the bushing and its groove in the plastic. Fixed: `edge = [3, "mm"], layers = "along_axis"`
11. `long`, with `math_eval`: length of the housing, m: bushing, two rings, two collars. Formula: `w+2*(s+0.0002)+2*(g+e)`, w = `bearing.width`, s = `ring.thickness`, g = `0.0005`, e = `ring.edge`
12. `wide`, with `math_eval`: outside of the housing, m. Formula: `d+2*w/1000`, d = `bearing.D`, w = `wall`
13. `base`, with `math_eval`: width of the base with the two ears for the screws, m. Formula: `w+0.03`, w = `wide`
14. `ear`, with `math_eval`: start of the housing on the base, m. Formula: `(b-w)/2`, b = `base`, w = `wide`
15. `mid`, with `math_eval`: axis of the rod across, m. Formula: `b/2`, b = `base`
16. `up`, with `math_eval`: axis of the rod above the base, m. Formula: `f/1000+w/2`, f = `foot`, w = `wide`
17. `box`, with `math_eval`: height of the support, m. Formula: `f/1000+w`, f = `foot`, w = `wide`
18. `deep`, with `math_eval`: thickness of the base, m. Formula: `f/1000`, f = `foot`
19. `load`, with `math_eval`: load of one rod on its support with safety 3 for shocks, N. Formula: `-f/2*3`, f = `side`
20. `right`, with `math_eval`: end of the housing on the base, m. Formula: `e+w`, e = `ear`, w = `wide`
21. `fem`, with `solid_fem`: finite elements of the printed support, printed with the rod upright. Fixed: `detail = "medium", safety = 1`
22. `screws`, with `screw_space`: holes, heads and room for the key on the ears. Fixed: `size = "M4", head = "socket", material = "plastic"`
23. `insert`, with `print_screw`: brass inserts that hold the support. Fixed: `size = "M4", method = "insert", load_type = "sustained"`
24. `grow`, with `print_size`: the plastic grows more than the metal it is screwed to: slots. Fixed: `T_min = 15`
25. `belt`, with `timing_belt`: belt of X and Y: teeth, tension, stretch. Fixed: `pitch = [2, "mm"]`
26. `pulley`, with `math_eval`: pitch diameter of the pulley, m. Formula: `z*0.002/pi`, z = `teeth`
27. `xy`, with `axis_drive`: torque of the X and Y motors against lost steps. Fixed: `type = "belt", force = 2`
28. `steps_xy`, with `steps_per_mm`: steps for a millimetre in X and Y. Fixed: `drive = "belt", belt_pitch = [2, "mm"]`
29. `each`, with `math_eval`: load of one Z screw, N. Formula: `m*9.80665/n`, m = `mz`, n = `nz`
30. `rpm`, with `math_eval`: speed of the screw at 10 mm/s, rpm. Formula: `0.01/(l/1000)*60`, l = `lead`
31. `screw`, with `linear_motion`: ball screw: torque, life, buckling, critical speed. Fixed: `kind = "screw", support = "fixed_free"`
32. `back`, with `math_eval`: torque with which the load turns a ball screw backwards when the power is off, N m. Formula: `f*l/1000/(2*pi)*0.9`, f = `each`, l = `lead`
33. `stay`, with `math_eval`: torque of a motor without current (about 4 % of the holding torque) over it: below 1.5 the axis falls, use a brake or a counterweight. Formula: `0.04*h/t`, h = `hold`, t = `back`
34. `zmass`, with `math_eval`: mass of one screw, kg. Formula: `m/n`, m = `mz`, n = `nz`
35. `z`, with `axis_drive`: torque of the Z motors. Fixed: `type = "screw", vertical = "yes", speed = 0.01, acceleration = 0.2`
36. `steps_z`, with `steps_per_mm`: steps for a millimetre in Z. Fixed: `drive = "leadscrew"`
37. `face`, with `motor_frame`: face of the motors: pilot, holes, shaft
38. `heat`, with `stepper_heat`: temperature of the motor
39. `mount`, with `math_eval`: softening of the plastic less the temperature of the motor, C: 20 or more, or an aluminium plate between them. Formula: `s-t`, s = `plastic.softening`, t = `heat.case_temperature`
40. `rods`, with `tolerance_stack`: distance between the two rods, mm: two printed supports and the plate that carries them. Fixed: `parts = [{"nominal": 100, "plus": 0.1, "minus": 0.1}, {"nominal": 100, "plus": 0.1, "minus": 0.1}, {"nominal": 200, "plus": 0.05, "minus": 0.05, "direction": -1}], lower = -0.2, upper = 0.2`

Rules for the shape:

- The mass of the parts from print_job and the whole machine (frame, bed, hot end, supply) are in the project printer_300_cube.
- Fix one support and let the other float across: two rods that are not parallel jam the bushings.
- Print the housing with the rod upright: round bore, and the load stays in the layers.
- Steel washers under circlips and screw heads; never heat the plastic above 20 C below its softening.
- Turn the current of the motors down until the case stays 20 C below the softening of the support.

Not computed: shape of the finished support: fillets and lightening change the stresses, run solid_fem again with them; noise and real friction of the bushings; contact between bushing and plastic.

### `printed_planetary_gearbox`

Printed planetary gearbox for a NEMA motor. From motor and ratio to teeth, strength at temperature, pins, bearings, shaft, key, seals, grease, heat, flange and the code of a modular series.

Inputs:

- `motor`: motor (example: `"NEMA23"`)
- `Tm`: torque of the motor at the working speed, N m (example: `0.7`)
- `n`: speed of the motor, rpm (example: `300`)
- `i`: ratio of the stage: 3 to 8 (example: `5`)
- `planets`: planets (example: `3`)
- `m`: module, mm (example: `1.5`)
- `b`: width of the teeth, mm (example: `30`)
- `plastic`: filament of the gears, id of print_material (example: `"bambu_pa6_cf"`)
- `hours`: hours of work (example: `500`)
- `grease`: dry, grease or oil (example: `"grease"`)
- `T`: air, C (example: `25`)
- `box`: outside surface of the gearbox, cm2 (example: `420`)
- `volume`: free volume inside, cm3 (example: `150`)
- `wall`: thickness of the walls, mm (example: `6`)
- `shaft`: output shaft, mm (example: `14`)
- `Sy`: allowable shear of the shaft, MPa (example: `60`)
- `L`: distance from the outer bearing to the load on the shaft, mm (example: `30`)
- `a`: distance between the two bearings of the output, mm (example: `30`)
- `Fr`: radial load on the output shaft, N (example: `150`)
- `out`: bearing of the output shaft (example: `"6002"`)
- `pin_b`: bearing of the planets (example: `"626"`)
- `face`: output flange (example: `"IEC 71"`)
- `size`: outside size of the gearbox, mm (example: `120`)
- `K`: service factor: 1 even, 1.5 shocks, 2 heavy shocks (example: `1.5`)

Steps:

1. `input`, with `motor_frame`: face, pilot and shaft of the motor
2. `plastic`, with `print_material`: strength, modulus and softening of the plastic
3. `teeth`, with `planetary_design`: teeth that assemble, torques, forces, efficiency. Fixed: `z_min = 17`
4. `ring`, with `internal_gear`: ring with internal teeth, without interference
5. `part`, with `math_eval`: torque that the sun gives to the worst planet, N m. Formula: `t*1.1/n`, t = `Tm`, n = `planets`
6. `rel`, with `math_eval`: speed of the sun seen from the carrier, rpm. Formula: `n-c`, n = `n`, c = `teeth.carrier_speed`
7. `turns`, with `math_eval`: contacts of a tooth of the sun in the life. Formula: `r*60*h*n`, r = `rel`, h = `hours`, n = `planets`
8. `sun`, with `plastic_gear`: teeth of sun and planets: root, temperature, life; planets bend both ways. Fixed: `reversing = "yes", safety = 1.3`
9. `play`, with `gear_tooth`: backlash and sizes to measure on the printed gears. Fixed: `thinning = [0.08, "mm"]`
10. `pin_size`, with `bearing_size`: bearing in each planet
11. `pin_life`, with `bearing_life`: life of the planet bearings. Fixed: `type = "ball"`
12. `pin_hole`, with `print_press_fit`: bearing pressed in the planet: it must not split it. Fixed: `interference = [0.05, "mm"]`
13. `code`, with `gearbox_interface`: code, faces, output shaft and its torque. Fixed: `type = "planetary", output_mount = "B14"`
14. `key`, with `key_joint`: key DIN 6885 of the output
15. `hub`, with `key_joint`: the same key in a printed hub: length needed, or a metal insert
16. `zero`, with `math_eval`: position of the load, m. Formula: `-l/1000`, l = `L`
17. `near`, with `math_eval`: position of the second bearing, m. Formula: `a/1000`, a = `a`
18. `reactions`, with `shaft_reactions`: loads on the two output bearings. Fixed: `support_a = 0`
19. `out_size`, with `bearing_size`: output bearing: bore as the shaft beside it
20. `out_life`, with `bearing_life`: life of the output bearing. Fixed: `type = "ball"`
21. `bend`, with `shaft_torsion_bending`: stress of the output shaft
22. `hold`, with `circlip`: circlip DIN 471 that keeps the bearing on the shaft
23. `hold_box`, with `circlip`: circlip DIN 472 that keeps the bearing in the printed box. Fixed: `layers = "along_axis"`
24. `seal`, with `lip_seal`: lip seal on the output
25. `cover`, with `math_eval`: diameter of the O-ring under the cover, mm. Formula: `d*1000+6`, d = `ring.df2`
26. `oring`, with `oring_select`: O-ring of the cover and its groove. Fixed: `kind = "face_internal", p = [0.5, "bar"]`
27. `power`, with `math_eval`: power of the motor, W. Formula: `t*n*pi/30`, t = `Tm`, n = `n`
28. `warm`, with `gearbox_heat`: temperature, grease and pressure in the closed box. Fixed: `T_max = 60, lubricant = "grease"`
29. `again`, with `math_eval`: softening of the plastic less the temperature inside, C: 20 or more. Formula: `s-t`, s = `plastic.softening`, t = `warm.T_inside`
30. `bolts`, with `screw_space`: screws of ring and cover. Fixed: `size = "M4", head = "socket", material = "plastic"`
31. `bolt_force`, with `math_eval`: force across each of 8 screws that hold the ring, N. Formula: `t/(8*(d/2+0.006))`, t = `teeth.T_ring`, d = `ring.df2`

Rules for the shape:

- For more ratio put a second stage behind: its motor is the carrier of the first, with the torque T_out and the speed of the carrier.
- Keep the same faces, shafts and keys for all the sizes of a series: the code names them.
- Steel for the sun when its teeth are the weak ones; steel pins and shaft always; the lip of the seal runs on ground steel.
- A vent with a small filter, at least 4 perimeters or an epoxy coat inside against the oil.
- Run the first one at 1.5 times the torque for some hours, open it and look at the teeth.

Not computed: noise; creep of the teeth when the load stays with the motor still; shape of carrier and box: solid_fem with their real shapes; rules for machines, and for gearboxes that hold a load above people.

### `plastic_gear_pair`

Pair of printed gears that holds a power. Module, teeth, width and plastic for a power, a speed, a ratio, a life and a temperature.

Inputs:

- `P`: power, W (example: `20`)
- `n`: speed of the pinion, rpm (example: `300`)
- `i`: ratio (example: `3`)
- `plastic`: filament, id of print_material (example: `"bambu_petg_basic"`)
- `hours`: hours of work (example: `300`)
- `grease`: dry, grease or oil (example: `"grease"`)
- `T`: air around the gears, C (example: `25`)
- `K`: shocks: 1 even, 1.25 light, 1.75 heavy (example: `1.25`)
- `b`: largest width, mm (example: `30`)
- `error`: how much a printed tooth comes out thick, mm: measure it (example: `0.1`)

Steps:

1. `plastic`, with `print_material`: strength and softening from the data sheet
2. `choice`, with `plastic_gear`: smallest pair that holds: module, teeth, width
3. `thin`, with `math_eval`: thickness to take off each tooth for 0.1 mm of play and the error, m. Formula: `(e+0.1)/2/1000`, e = `error`
4. `sizes`, with `gear_tooth`: sizes to draw and to measure, backlash
5. `steel`, with `gear_strength`: the same pair with the method for metals: stress of the flanks
6. `push`, with `math_eval`: force that pushes the two shafts apart, N. Formula: `f*tan(20*pi/180)`, f = `choice.tangential_force`
7. `output`, with `math_eval`: torque of the wheel, N m. Formula: `t*z2/z1*0.96`, t = `choice.T1`, z2 = `choice.z2`, z1 = `choice.z1`

Rules for the shape:

- Print the gears flat: the teeth bend in the layers.
- Two different plastics wear less than the same one twice; nylon against PETG or steel runs best.
- No fibre filament against a soft plastic without grease: it files the teeth.

Not computed: wear: give wear_rate to plastic_gear if you measured it; noise; hub and shaft: guided project printed_shaft_joint.

### `inline_gearmotor`

Helical in-line gearmotor. Motor and output on one line: two or three stages, the last two on the same centre distance.

Inputs:

- `motor`: motor (example: `"NEMA23"`)
- `Tm`: torque of the motor at the working speed, N m (example: `0.7`)
- `n`: speed of the motor, rpm (example: `300`)
- `i`: ratio (example: `12`)
- `plastic`: filament of the gears, id of print_material (example: `"bambu_pa6_cf"`)
- `hours`: hours of work (example: `300`)
- `T`: air, C (example: `25`)
- `shaft`: output shaft, mm (example: `20`)
- `brg`: bearing of the output shaft (example: `"6005"`)
- `D`: diameter of the sprocket or pulley on the output, mm (example: `80`)
- `x`: distance of its middle from the near bearing, mm (example: `25`)
- `span`: distance between the two output bearings, mm (example: `40`)
- `edge`: length of the joint around the case, mm (example: `420`)
- `screws`: screws around the case (example: `16`)

Steps:

1. `train`, with `gear_train`: every stage: module, teeth, width, centre distances, play. Fixed: `layout = "inline", teeth = "herringbone"`
2. `brg`, with `bearing_size`: output bearing
3. `load`, with `overhung_load`: radial load on the output shaft, life of its bearing, stress. Fixed: `element = "chain"`
4. `key`, with `key_joint`: key of the output
5. `seal`, with `lip_seal`: lip seal beside the bearing
6. `face`, with `motor_frame`: face of the motor
7. `gasket`, with `case_gasket`: printed TPU gasket between the two halves of the case: groove, force, distance of the screws. Fixed: `section = "round", height = [3, "mm"], hardness = 85, squeeze = 0.25, flange_width = [12, "mm"], flange_thickness = [8, "mm"]`
8. `bolts`, with `screw_space`: screws of the case and room for the key. Fixed: `size = "M4", head = "socket", material = "plastic"`
9. `power`, with `math_eval`: power of the motor, W. Formula: `t*n*pi/30`, t = `Tm`, n = `n`
10. `warm`, with `gearbox_heat`: temperature inside a box of 700 cm2. Fixed: `area = [700, "cm2"], wall = [6, "mm"], T_max = 60`

Rules for the shape:

- Herringbone teeth, printed in one piece or as two mirrored halves, remove the axial thrust that plastic cases hate.
- Split the case on the plane of the shafts: bearings, seals and gears drop in, the gasket runs in its groove inside the screws.

Not computed: bearings of the inner shafts: shaft_reactions with the forces that plastic_gear gives for each stage; shape of the case: solid_fem; noise.

### `parallel_shaft_gearmotor`

Parallel-shaft gearmotor with hollow shaft. Flat gearbox that hangs on the machine shaft with a torque arm.

Inputs:

- `motor`: motor (example: `"NEMA23"`)
- `Tm`: torque of the motor at the working speed, N m (example: `0.7`)
- `n`: speed of the motor, rpm (example: `300`)
- `i`: ratio (example: `20`)
- `plastic`: filament of the gears, id of print_material (example: `"bambu_pa6_cf"`)
- `hours`: hours of work (example: `300`)
- `T`: air, C (example: `25`)
- `shaft`: output shaft, mm (example: `20`)
- `brg`: bearing of the output shaft (example: `"6005"`)
- `D`: diameter of the sprocket or pulley on the output, mm (example: `80`)
- `x`: distance of its middle from the near bearing, mm (example: `25`)
- `span`: distance between the two output bearings, mm (example: `40`)
- `edge`: length of the joint around the case, mm (example: `420`)
- `screws`: screws around the case (example: `16`)

Steps:

1. `train`, with `gear_train`: every stage: module, teeth, width, centre distances, play. Fixed: `layout = "parallel", teeth = "spur"`
2. `brg`, with `bearing_size`: output bearing
3. `load`, with `overhung_load`: radial load on the output shaft, life of its bearing, stress. Fixed: `element = "chain"`
4. `key`, with `key_joint`: key of the output
5. `seal`, with `lip_seal`: lip seal beside the bearing
6. `face`, with `motor_frame`: face of the motor
7. `arm`, with `shaft_mounted`: torque arm, key and hollow shaft. Fixed: `arm = 0.12, D = [35, "mm"], length = [60, "mm"]`
8. `gasket`, with `case_gasket`: printed TPU gasket between the two halves of the case: groove, force, distance of the screws. Fixed: `section = "round", height = [3, "mm"], hardness = 85, squeeze = 0.25, flange_width = [12, "mm"], flange_thickness = [8, "mm"]`
9. `bolts`, with `screw_space`: screws of the case and room for the key. Fixed: `size = "M4", head = "socket", material = "plastic"`
10. `power`, with `math_eval`: power of the motor, W. Formula: `t*n*pi/30`, t = `Tm`, n = `n`
11. `warm`, with `gearbox_heat`: temperature inside a box of 700 cm2. Fixed: `area = [700, "cm2"], wall = [6, "mm"], T_max = 60`

Rules for the shape:

- The box is never bolted down: only the arm, with a rubber bush.
- Split the case on the plane of the shafts: bearings, seals and gears drop in, the gasket runs in its groove inside the screws.

Not computed: bearings of the inner shafts: shaft_reactions with the forces that plastic_gear gives for each stage; shape of the case: solid_fem; noise.

### `bevel_helical_gearmotor`

Right-angle gearmotor: bevel and cylindrical gears. Output at 90 degrees from the motor with a good efficiency.

Inputs:

- `motor`: motor (example: `"NEMA23"`)
- `Tm`: torque of the motor at the working speed, N m (example: `0.7`)
- `n`: speed of the motor, rpm (example: `300`)
- `i`: ratio (example: `12`)
- `plastic`: filament of the gears, id of print_material (example: `"bambu_pa6_cf"`)
- `hours`: hours of work (example: `300`)
- `T`: air, C (example: `25`)
- `shaft`: output shaft, mm (example: `20`)
- `brg`: bearing of the output shaft (example: `"6005"`)
- `D`: diameter of the sprocket or pulley on the output, mm (example: `80`)
- `x`: distance of its middle from the near bearing, mm (example: `25`)
- `span`: distance between the two output bearings, mm (example: `40`)
- `edge`: length of the joint around the case, mm (example: `420`)
- `screws`: screws around the case (example: `16`)

Steps:

1. `train`, with `gear_train`: every stage: module, teeth, width, centre distances, play. Fixed: `layout = "right_angle", teeth = "spur"`
2. `brg`, with `bearing_size`: output bearing
3. `load`, with `overhung_load`: radial load on the output shaft, life of its bearing, stress. Fixed: `element = "chain"`
4. `key`, with `key_joint`: key of the output
5. `seal`, with `lip_seal`: lip seal beside the bearing
6. `face`, with `motor_frame`: face of the motor
7. `gasket`, with `case_gasket`: printed TPU gasket between the two halves of the case: groove, force, distance of the screws. Fixed: `section = "round", height = [3, "mm"], hardness = 85, squeeze = 0.25, flange_width = [12, "mm"], flange_thickness = [8, "mm"]`
8. `bolts`, with `screw_space`: screws of the case and room for the key. Fixed: `size = "M4", head = "socket", material = "plastic"`
9. `power`, with `math_eval`: power of the motor, W. Formula: `t*n*pi/30`, t = `Tm`, n = `n`
10. `warm`, with `gearbox_heat`: temperature inside a box of 700 cm2. Fixed: `area = [700, "cm2"], wall = [6, "mm"], T_max = 60`

Rules for the shape:

- Bevel gears need shims: print two or three thicknesses and choose by the marks of grease on the teeth.
- Split the case on the plane of the shafts: bearings, seals and gears drop in, the gasket runs in its groove inside the screws.

Not computed: bearings of the inner shafts: shaft_reactions with the forces that plastic_gear gives for each stage; shape of the case: solid_fem; noise.

### `worm_gearmotor`

Worm gearmotor with a printed wheel. Right angle, large ratio, quiet, perhaps self-locking: does the plastic wheel hold and stay cool?

Inputs:

- `T2`: torque on the output, N m (example: `2`)
- `n`: speed of the worm, rpm (example: `300`)
- `m`: module, mm (example: `2.5`)
- `z1`: starts of the worm (example: `2`)
- `z2`: teeth of the wheel (example: `40`)
- `plastic`: filament of the wheel, id of print_material (example: `"bambu_pa6_cf"`)
- `grease`: dry, grease or oil (example: `"grease"`)
- `hours`: hours of work (example: `200`)
- `T`: air, C (example: `25`)
- `duty`: share of the time it works (example: `0.5`)
- `motor`: motor (example: `"NEMA23"`)
- `Tm`: torque of the motor at that speed, N m (example: `0.7`)
- `brg`: bearings of the worm (example: `"6001"`)
- `edge`: length of the joint around the case, mm (example: `420`)
- `screws`: screws around the case (example: `16`)

Steps:

1. `pair`, with `plastic_worm`: efficiency, self-locking, strength and temperature of the wheel
2. `spare`, with `math_eval`: torque of the motor over what the worm needs: 1.5 or more. Formula: `a/b`, a = `Tm`, b = `pair.T1`
3. `brg`, with `bearing_size`: bearing of the worm
4. `equal`, with `math_eval`: equivalent load: the whole axial force of the worm on one ball bearing, N. Formula: `0.56*r+1.5*a`, r = `pair.radial_force`, a = `pair.worm_axial_force`
5. `life`, with `bearing_life`: life of the worm bearing. Fixed: `type = "ball"`
6. `face`, with `motor_frame`: face of the motor
7. `gasket`, with `case_gasket`: printed TPU gasket between the two halves of the case: groove, force, distance of the screws. Fixed: `section = "round", height = [3, "mm"], hardness = 85, squeeze = 0.25, flange_width = [12, "mm"], flange_thickness = [8, "mm"]`
8. `bolts`, with `screw_space`: screws of the case and room for the key. Fixed: `size = "M4", head = "socket", material = "plastic"`
9. `warm`, with `gearbox_heat`: temperature of the case. Fixed: `area = [500, "cm2"], wall = [6, "mm"], T_max = 60`

Rules for the shape:

- Steel worm, polished; the wheel printed flat with many perimeters.
- Two or more starts for efficiency, one start to lock: never both.
- A load that can fall needs a brake also with a self-locking worm.

Not computed: shape of the globoid wheel: print it cylindrical and cut it with the worm itself as a tool; running in.

### `two_stage_planetary`

Two-stage planetary gearbox. Coaxial gearbox with a large ratio and torque: two planetary stages, the second wider.

Inputs:

- `motor`: motor (example: `"NEMA23"`)
- `Tm`: torque of the motor at the working speed, N m (example: `0.7`)
- `n`: speed of the motor, rpm (example: `300`)
- `i`: ratio of each stage (example: `5`)
- `m`: module, mm (example: `1.5`)
- `b1`: width of the first stage, mm (example: `20`)
- `b2`: width of the second stage, mm (example: `50`)
- `N1`: planets of the first stage (example: `3`)
- `N2`: planets of the second stage (example: `4`)
- `plastic`: filament of the gears, id of print_material (example: `"bambu_pa6_cf"`)
- `hours`: hours of work (example: `300`)
- `shaft`: output shaft, mm (example: `20`)
- `size`: outside size, mm (example: `125`)
- `edge`: length of the joint around the case, mm (example: `420`)
- `screws`: screws around the case (example: `16`)

Steps:

1. `first`, with `planetary_design`: first stage. Fixed: `z_min = 17, tolerance = 0.06`
2. `second`, with `planetary_design`: second stage, moved by the carrier of the first. Fixed: `z_min = 17, tolerance = 0.06`
3. `t1`, with `math_eval`: torque of the sun for one planet, first stage, N m. Formula: `t*1.1/k`, t = `Tm`, k = `N1`
4. `t2`, with `math_eval`: the same in the second stage, N m. Formula: `t*1.25/k`, t = `first.T_out`, k = `N2`
5. `w1`, with `math_eval`: speed of the first sun from its carrier, rpm. Formula: `a-b`, a = `n`, b = `first.carrier_speed`
6. `w2`, with `math_eval`: speed of the second sun from its carrier, rpm. Formula: `a-b`, a = `first.carrier_speed`, b = `second.carrier_speed`
7. `teeth1`, with `plastic_gear`: teeth of the first stage. Fixed: `reversing = "yes"`
8. `teeth2`, with `plastic_gear`: teeth of the second stage. Fixed: `reversing = "yes"`
9. `eta`, with `math_eval`: efficiency of the teeth. Formula: `a*b`, a = `first.efficiency`, b = `second.efficiency`
10. `code`, with `gearbox_interface`: code, faces, output shaft. Fixed: `type = "planetary"`
11. `key`, with `key_joint`: key of the output
12. `gasket`, with `case_gasket`: printed TPU gasket between the two halves of the case: groove, force, distance of the screws. Fixed: `section = "round", height = [3, "mm"], hardness = 85, squeeze = 0.25, flange_width = [12, "mm"], flange_thickness = [8, "mm"]`
13. `bolts`, with `screw_space`: screws of the case and room for the key. Fixed: `size = "M4", head = "socket", material = "plastic"`

Rules for the shape:

- Same ring and module in both stages: one long ring, two widths of planets.
- When the second stage is too weak: wider, four planets, or steel sun and planets.

Not computed: pins and bearings of the planets: as in printed_planetary_gearbox; third stage: repeat the second.

### `split_ring_gearbox`

Compound planetary gearbox with two rings. Ratio of 40 to 200 in one flat printed stage.

Inputs:

- `zs`: teeth of the sun (example: `12`)
- `zp`: teeth of the planets (example: `18`)
- `z1`: teeth of the fixed ring (example: `48`)
- `z2`: teeth of the output ring (example: `51`)
- `N`: planets (example: `3`)
- `m`: module, mm (example: `2`)
- `mu`: friction of the teeth: 0.08 with grease, 0.3 dry (example: `0.08`)
- `Tm`: torque of the motor, N m (example: `0.1`)
- `n`: speed of the motor, rpm (example: `300`)
- `b`: width of the teeth on each ring, mm (example: `30`)
- `plastic`: filament, id of print_material (example: `"bambu_pa6_cf"`)
- `hours`: hours of work (example: `200`)

Steps:

1. `set`, with `compound_planetary`: ratio, assembly, efficiency forwards and backwards
2. `fixed`, with `internal_gear`: fixed ring. Fixed: `ring_tip = 0.7`
3. `need`, with `math_eval`: difference that the shifts must make up, in modules of centre distance. Formula: `(z2-z1)/2`, z2 = `z2`, z1 = `z1`
4. `tp`, with `math_eval`: torque on a planet from the output ring, N m. Formula: `f*m/1000*z/2`, f = `set.tooth_force_out`, m = `m`, z = `zp`
5. `np`, with `math_eval`: slowest speed of the planet on its axis, rpm. Formula: `abs(w)*z2/zp+0.001`, w = `set.output_speed`, z2 = `z2`, zp = `zp`
6. `teeth`, with `plastic_gear`: teeth of the planets under the output torque: the weak point

Rules for the shape:

- Herringbone teeth keep the planets in place without a carrier: the whole set can be printed in place.
- The ratio promises more torque than the teeth can take: use the torque of the step teeth, not that of the ratio.

Not computed: profile shifts of the two rings; heat when it works for long.

### `friction_variator`

Mechanical speed variator with a friction wheel. Speed changed by hand while it turns, and a gearbox behind it.

Inputs:

- `T`: torque on the output of the variator, N m (example: `0.4`)
- `n`: speed of the disc, rpm (example: `600`)
- `rw`: radius of the wheel, mm (example: `25`)
- `r0`: least radius on the disc, mm (example: `15`)
- `r1`: largest radius on the disc, mm (example: `50`)
- `mu`: friction of the wheel on the disc: rubber on dry steel 0.5 (example: `0.5`)
- `b`: width of the wheel, mm (example: `8`)
- `i`: ratio of the gears behind (example: `3`)
- `plastic`: filament of the gears (example: `"bambu_petg_basic"`)
- `hours`: hours of work (example: `200`)
- `d`: wire of the spring, mm (example: `1.5`)
- `Ds`: mean diameter of the spring, mm (example: `14`)

Steps:

1. `pair`, with `friction_drive`: pressing force, range of speed
2. `motor`, with `math_eval`: power of the motor at the fastest point, W. Formula: `t*n*pi/30*1.15`, t = `pair.disc_torque_max`, n = `n`
3. `gears`, with `plastic_gear`: gears behind the variator
4. `spring`, with `spring_helical`: spring that presses the wheel. Fixed: `Na = 8, G = [81, "GPa"]`

Rules for the shape:

- Put the variator on the fast side, where the torque is small, and the gears after it.
- Keep grease away from the disc.

Not computed: wear of the rubber; belt variator with cones: belt_drive for every position.

### `split_case_sealing`

Split case: gasket, screws and heat of the motor. Two printed halves that close without leaks, and a motor that does not soften them.

Inputs:

- `edge`: length of the joint, mm (example: `420`)
- `w`: width of the gasket, mm (example: `2`)
- `h`: height of the gasket, mm (example: `3`)
- `A`: hardness of the printed TPU, Shore A (example: `85`)
- `c`: squeeze, share of the height (example: `0.25`)
- `screws`: screws (example: `16`)
- `t`: thickness of the flange, mm (example: `8`)
- `wf`: width of the flange, mm (example: `12`)
- `Ef`: modulus of the plastic of the case, Pa (example: `2000000000.0`)
- `p`: pressure inside, Pa (example: `5000`)
- `P`: heat of the motor, W (example: `5`)
- `Rm`: motor to the air, K/W: case temperature rise over the heat (example: `5.3`)
- `face`: face of the motor in contact, cm2 (example: `26`)
- `pad`: thickness of the layer between motor and case, mm (example: `5`)
- `k`: its conductivity across the layers, W/(m K): PETG 0.2, pad 3, aluminium 160 (example: `0.2`)
- `Rc`: case to the air, K/W (example: `3`)
- `soft`: softening of the plastic of the case, C (example: `69`)

Steps:

1. `gasket`, with `case_gasket`: printed rectangular gasket. Fixed: `section = "rectangular"`
2. `cord`, with `case_gasket`: the same with a round section: much less force. Fixed: `section = "round"`
3. `insert`, with `print_screw`: inserts that hold the screws. Fixed: `size = "M4", method = "insert", material = "PETG", load_type = "sustained"`
4. `space`, with `screw_space`: room for the heads. Fixed: `size = "M4", head = "socket", material = "plastic"`
5. `motor`, with `motor_mount_heat`: motor, mount and case
6. `bypass`, with `motor_mount_heat`: the same with an aluminium plate with fins in the air. Fixed: `layers = [[5, 160, "aluminium plate"]], R_case_air = 1.5`

Rules for the shape:

- Screws pull the faces until they touch; the groove decides the squeeze.
- Keep the motor outside the sealed room, its face on a metal plate with fins.

Not computed: chemical resistance of the TPU: most resist mineral oil and grease, few hot water.

### `slotted_profile_frame`

Bench or machine frame of slotted aluminium profiles. Choose the profile of the beams, check the posts, the brackets and the feet of a bolted frame.

Inputs:

- `maker`: maker of the profiles: Bosch Rexroth, item or Alusic (example: `"Bosch Rexroth"`)
- `L`: longest beam between two posts, mm (example: `1200`)
- `F`: load in the middle of that beam, N (example: `1000`)
- `f`: largest deflection, mm (example: `2`)
- `H`: height of the posts, mm (example: `900`)
- `W`: whole load on the frame, N (example: `3000`)
- `posts`: number of posts (example: `4`)
- `slot`: slot of the profiles (example: `10`)
- `br`: bracket, as wide as the profile (example: `"45x45"`)
- `foot`: levelling foot (example: `"M12 D44 L85"`)

Steps:

1. `beam`, with `slotted_profile`: lightest profile that holds and stays stiff
2. `post`, with `math_eval`: load of a post: one may not touch the floor, and twice for safety, N. Formula: `W/(n-1)*2`, W = `W`, n = `posts`
3. `euler`, with `math_eval`: buckling load of a post of the same profile, free at the top, weaker of its axes as the beam lies, N. Formula: `pi^2*70000000000*I/(2*H/1000)^2`, I = `beam.I_other`, H = `H`
4. `sure`, with `math_eval`: must be 1 or more. Formula: `a/b`, a = `euler`, b = `post`
5. `bracket`, with `part_size`: force and moment of the bracket. Fixed: `standard = "Slot bracket"`
6. `joint`, with `math_eval`: moment of one bracket over that of a stiff joint, F L/8: below 2, two brackets or consider the beam simply supported. Formula: `m/(F*L/1000/8)`, m = `bracket.moment_1`, F = `F`, L = `L`
7. `shear`, with `math_eval`: force of one bracket over half the load: 2 or more. Formula: `f/(F/2)`, f = `bracket.force`, F = `F`
8. `foot`, with `part_size`: foot. Fixed: `standard = "Levelling foot"`
9. `feet`, with `math_eval`: must be 1 or more. Formula: `f/p`, f = `foot.force`, p = `post`

Rules for the shape:

- Lay the tall side of the profile upright under the load.
- Posts go to the floor in one piece, beams sit between them or on top: weight on metal, not on the friction of a nut.
- A frame without diagonals or panels sways: brackets on both sides of each joint or a panel screwed in the slots.
- T-nuts slide under shocks: pin the joints that carry a side load.

Not computed: swaying and vibrations of the whole frame: frame and frame_vibration; brackets of other makers.

### `welded_tube_frame`

Welded frame of square tube. Choose the tube of the beams and the welds of a welded frame.

Inputs:

- `L`: longest beam, mm (example: `1500`)
- `F`: load in its middle, N (example: `5000`)
- `fy`: yield of the steel, MPa (example: `235`)
- `s`: safety (example: `2`)
- `f`: largest deflection, mm (example: `4`)
- `a`: throat of the welds, mm (example: `3`)

Steps:

1. `W`, with `math_eval`: section modulus, simply supported, m3. Formula: `F*L/1000/4*s/(fy*1000000)`, F = `F`, L = `L`, s = `s`, fy = `fy`
2. `I`, with `math_eval`: moment of inertia for the deflection, m4. Formula: `F*(L/1000)^3/(48*210000000000*f/1000)`, F = `F`, L = `L`, f = `f`
3. `tube`, with `steel_profile`: lightest square tube that is made. Fixed: `series = "SHS", forming = "cold"`
4. `line`, with `math_eval`: length of weld around the tube, corners left out, m. Formula: `4*(b-3*t)`, b = `tube.b`, t = `tube.t`
5. `weld`, with `weld_fillet`: weld around one end, whole load on one end. Fixed: `steel = "S235"`
6. `thin`, with `math_eval`: wall over throat: 1 or more. Formula: `t*1000/a`, t = `tube.t`, a = `a`

Rules for the shape:

- Close the ends of the tubes or drill a hole for the zinc bath.
- Weld opposite sides in turn: the frame pulls itself out of square.

Not computed: stiff corners: frame; fatigue of the welds.

### `printed_right_angle_series`

Series of printed right-angle gearboxes in one housing. A product line as in a catalogue: one printed housing for a NEMA motor, several ratios, single or double output shaft, every mounting position. Bought: motor, bearings, grease, a steel bar, pins.

Inputs:

- `motor`: motor (example: `"NEMA17"`)
- `Tm`: torque of the motor at the working speed, N m (example: `0.25`)
- `n`: speed of the motor, rpm (example: `300`)
- `space`: free width inside the housing for the largest wheel, mm (example: `80`)
- `i1`: first ratio (example: `1`)
- `i2`: second ratio (example: `2`)
- `i3`: third ratio (example: `3`)
- `i4`: fourth ratio (example: `4`)
- `gears`: filament of the gears, id of print_material (example: `"bambu_pa6_cf"`)
- `case`: filament of the housing (example: `"bambu_petg_basic"`)
- `tpu`: hardness of the TPU of seals and gaskets, Shore A (example: `85`)
- `hours`: hours of work (example: `500`)
- `ds`: shaft of the motor, mm (example: `5`)
- `hub`: outside of the hub of the pinion, mm (example: `14`)
- `pin1`: pin through the motor shaft, mm (example: `2`)
- `do`: output shaft, steel bar, mm (example: `12`)
- `bo`: its bore when it is a tube, mm: 0 for a bar (example: `0`)
- `brg`: output bearing (example: `"6001"`)
- `span`: distance of the two output bearings, mm (example: `60`)
- `x`: middle of the output end from the near bearing, mm (example: `20`)
- `pin2`: pin of the wheel on the output shaft, mm (example: `3`)
- `hub2`: hub of the wheel, mm (example: `24`)
- `edge`: length of the joint around the housing, mm (example: `380`)
- `screws`: screws around the housing (example: `12`)
- `pull`: largest radial force of the belt or chain on the output shaft, N (example: `100`)
- `push`: axial force on the output shaft, N (example: `40`)
- `move`: movement allowed to the bearing seats, mm (example: `0.3`)

Steps:

1. `series`, with `right_angle_series`: teeth, torque, power and radial load of every ratio
2. `face`, with `motor_frame`: face of the motor
3. `code`, with `gearbox_interface`: code of the slowest one, double shaft. Fixed: `type = "bevel", output_ends = "D", wheel_side = "A", position = "B3"`
4. `pinion`, with `cross_pin`: pin through the shaft of the motor and the pinion
5. `T2`, with `math_eval`: largest torque at the output that the motor can give, N m. Formula: `T*r*0.96`, T = `Tm`, r = `i4`
6. `wheel`, with `cross_pin`: pin through the output shaft and the wheel
7. `seal`, with `print_seal`: printed lip on the output shaft, at the speed of ratio 1
8. `gasket`, with `case_gasket`: printed cord between the halves of the housing. Fixed: `section = "round", height = [2.5, "mm"], squeeze = 0.25, flange_width = [10, "mm"], flange_thickness = [6, "mm"]`
9. `bolts`, with `print_thread`: printed screws that close the housing. Fixed: `size = "M8", print = "lying", load_type = "sustained", engagement = [16, "mm"]`
10. `oil`, with `oil_fill`: grease or oil, for the largest wheel of an 80 mm housing: change the sizes with space. Fixed: `wheels = [{"at": [[40, "mm"], [20, "mm"], [40, "mm"]], "axis": "y", "d": [78, "mm"], "b": [14, "mm"]}, {"at": [[40, "mm"], [40, "mm"], [20, "mm"]], "axis": "z", "d": [24, "mm"], "b": [14, "mm"]}]`
11. `power`, with `math_eval`: power of the motor, W. Formula: `t*n*pi/30`, t = `Tm`, n = `n`
12. `warm`, with `gearbox_heat`: temperature inside. Fixed: `efficiency = 0.94, area = [400, "cm2"], wall = [5, "mm"], T_max = 55`
13. `near`, with `math_eval`: force on the output bearing near the load, N. Formula: `F*(1+x/L)`, F = `pull`, x = `x`, L = `span`
14. `far`, with `math_eval`: force on the far bearing, N. Formula: `-F*x/L`, F = `pull`, x = `x`, L = `span`
15. `side`, with `math_eval`: largest force of the teeth on the smallest pinion, N. Formula: `T/(0.15*s/1000)`, T = `Tm`, s = `space`
16. `mid`, with `math_eval`: middle of the walls, mm. Formula: `s/2`, s = `space`
17. `housing`, with `housing_ribs`: lightest housing for these loads, with ribs where they help. Fixed: `base = "z-", wall_min = [4, "mm"]`

Rules for the shape:

- Same bearings and same housing for every ratio: only pinion, wheel and spacers change (pinion_spacer, wheel_spacer).
- Output shaft: a bar or a tube as it is bought, cut and with two cross holes; no turning. Shoulders are printed spacers that push on the inner rings.
- Gears between spacers, never against the wall of the housing; washers under every screw head and nut.
- Printed shims of 0.1 and 0.2 mm behind the wheel set the play of the bevel gears: 0.1 to 0.2 mm at the teeth.
- One or two output ends, wheel on side A or B: the same parts, mounted the other way. A printed plug closes the side that is not used.
- Mark the code, the ratio and the sense of rotation on the housing while printing.
- Ribs of the housing help against axial forces; against radial ones the wall itself counts. Seats of 28 and 22 mm are for bearings 6001 and a NEMA 17: change them with the parts.

Not computed: the joint between the halves of the housing: softer than the closed box of the calculation; two-stage ratios above 8: gear_train with layout right_angle; noise, and the test bench: prove 1.5 times Mn2.

### `injection_mold`

Injection mould. A whole mould for a plastic part: rules of the part, filling, runners and gates, air vents, press, cooling channels, plates, ejector pins, cost.

Inputs:

- `plastic`: plastic, as ABS, PP, PC, PA6 (example: `"ABS"`)
- `area`: projected area of a part, m2 (example: `0.0064`)
- `cavities`: cavities, 2 or 4 or 8 (example: `2`)
- `wall`: wall, m (example: `0.002`)
- `height`: height of the part, mm (example: `30`)
- `size`: main size of the part, mm (example: `100`)
- `width`: its width, mm (example: `64`)
- `mass`: mass of a part, kg (example: `0.025`)
- `melt`: melt temperature (example: `[230, "C"]`)
- `mold`: mould temperature, C (example: `50`)
- `eject`: ejection temperature, C (example: `90`)
- `shrink`: shrinkage from the sheet of the plastic (example: `0.005`)
- `K`: melt: K at this temperature, Pa s^n (example: `15000`)
- `n`: melt: exponent n (example: `0.3`)
- `rho`: density of the melt, kg/m3 (example: `950`)
- `fill`: filling time, s (example: `1.2`)
- `press`: largest pressure in the cavity, MPa (example: `40`)
- `l1`: runner from the sprue to the parting, mm (example: `60`)
- `core`: mean diameter of the core, mm (example: `80`)
- `E_hot`: modulus of the plastic when it is ejected, MPa (example: `1000`)
- `hot`: its strength then, MPa (example: `12`)
- `pins`: ejector pins for a part (example: `8`)
- `E`: modulus of the mould steel, GPa (example: `205`)
- `Re`: its yield strength, MPa (example: `900`)
- `k`: its conductivity, W/(m K) (example: `29`)
- `water`: water temperature, C (example: `15`)
- `d`: diameter of the water channels, mm (example: `8`)
- `price`: price of the plastic for a kg (example: `1.8`)
- `mould_cost`: cost of the mould (example: `15000`)
- `lot`: parts in all (example: `20000`)

Steps:

1. `part`, with `molded_part`: wall, ribs, bosses, draft
2. `press`, with `injection_molding`: clamp, cycle, heat, cavity. Fixed: `diffusivity = 9e-08, other_time = 8`
3. `volume`, with `math_eval`: melt for a part, m3. Formula: `m/r`, m = `mass`, r = `rho`
4. `path`, with `math_eval`: way of the melt from a gate in the middle, mm. Formula: `L/2+h`, L = `size`, h = `height`
5. `filling`, with `mold_filling`: pressure to fill, force to eject
6. `runners`, with `mold_runners`: runners in a star, gate. Fixed: `pressure = [20, "MPa"], gate = "edge"`
7. `edge`, with `math_eval`: edge of the cavity, mm. Formula: `2*(a+b)`, a = `size`, b = `width`
8. `vents`, with `mold_vents`: air vents
9. `faces`, with `math_eval`: faces cooled by one half of the mould for two sides, m2. Formula: `2*a`, a = `area`
10. `heat`, with `math_eval`: heat of a part, W. Formula: `P/n`, P = `press.cooling_power`, n = `cavities`
11. `water`, with `mold_cooling`: water channels for a cavity. Fixed: `circuits = 2`
12. `plates`, with `mold_plates`: walls of the cavity
13. `pins`, with `mold_ejectors`: ejector pins. Fixed: `pin_length = [120, "mm"]`
14. `shot`, with `math_eval`: melt for a shot, m3. Formula: `n*v+r`, n = `cavities`, v = `volume`, r = `runners.runner_volume`
15. `machine`, with `mold_press`: press: add the sheets of yours as presses. Fixed: `mold_width = [296, "mm"], mold_height = [346, "mm"], mold_thickness = [300, "mm"]`
16. `each`, with `math_eval`: seconds for a part. Formula: `t/n`, t = `press.cycle_time`, n = `cavities`
17. `tool`, with `math_eval`: mould for each part. Formula: `c/n`, c = `mould_cost`, n = `lot`
18. `cost`, with `part_cost`: cost. Fixed: `setup_time = [3, "h"], machine_rate = 40, scrap_rate = 0.02`

Rules for the shape:

- Equal way from the sprue to every cavity; the gate on the thickest wall, where its mark does not matter.
- Vents where the melt arrives last and where two fronts meet; a pin or an insert at the bottom of ribs and bosses.
- Water channels at 2 to 2.5 diameters from the cavity, 3 to 5 apart; the core cooled as much as the cavity.
- The cavity opens less than the depth of the vents, or the mould flashes.
- Steel-safe: leave steel where a size is in doubt, it is easy to take off and hard to put back.

Not computed: weld lines and warping: a filling simulation; slides and lifters for undercuts; support plate and pillars: mold_plates with span, when the plates are chosen; fatigue of the mould over many shots: crack_growth.

### `motorcycle_lean_lights`

Cornering lights switched by the lean of a motorcycle. A device that lights the lamp on the inside of a curve: sensors, program, 12 V supply, outputs, watertight printed box under the seat with two screws, sealed cables. Every part is bought, the box is printed.

Inputs:

- `lamp`: power of one lamp, W (example: `20`)
- `V`: voltage with the engine running (example: `14`)
- `wire`: length of the wire to the lamps, m (example: `2`)
- `section`: its section, mm2 (example: `0.75`)
- `on`: lean that switches on, degrees (example: `12`)
- `off`: lean that switches off, degrees (example: `8`)
- `v1`: slow speed, km/h (example: `50`)
- `v2`: fast speed, km/h (example: `90`)
- `tyre`: round of the rear tyre, half of its width, mm (example: `90`)
- `stand`: lean on the side stand, degrees (example: `13`)
- `board`: current of microcontroller, sensor and relay coils, A at 5 V (example: `0.25`)
- `sleep`: current with the motorcycle off, mA: 0 when fed from the ignition (example: `0.1`)
- `battery`: battery, Ah (example: `8`)
- `a`: free length in the box, mm (example: `90`)
- `b`: free width, mm (example: `60`)
- `c`: free height, mm (example: `30`)
- `plastic`: filament of the box (example: `"bambu_petg_basic"`)
- `depth`: depth of the water test, m (example: `1.5`)
- `hot`: hottest air under the seat, C (example: `50`)
- `cable`: diameter of a cable, mm (example: `2.4`)
- `bond`: shear strength of the sealing compound on that plastic, MPa: from its sheet (example: `0.5`)
- `lid`: screws of the lid (example: `6`)
- `mass`: mass of the finished box, kg (example: `0.25`)
- `shock`: acceleration of vibration and bumps, in g (example: `15`)

Steps:

1. `lean`, with `lean_sensing`: what the sensors see: the accelerometer alone is not enough. Fixed: `lean_deg = 25, gyro_bias_deg = 0.3`
2. `ride`, with `lean_switch`: the program on a simulated ride: long curves on both sides
3. `parked`, with `lean_switch`: on the side stand no light comes on
4. `lamp`, with `math_eval`: current of a lamp, A. Formula: `P/V`, P = `lamp`, V = `V`
5. `fuse`, with `power_budget`: fuse at the battery and wire
6. `drop`, with `voltage_drop`: voltage lost in the wire. Fixed: `system = "single_phase", material = "copper", cos_phi = 1`
7. `five`, with `switching_converter`: converter from 12 V to 5 V. Fixed: `type = "buck", V_out = 5, f = 500000, ripple_voltage = 0.03`
8. `coil`, with `inductive_clamp`: diode across the coil of a relay of 5 V. Fixed: `L = 0.2, R = 70, V = 5, V_clamp = 0.7, rate = 1`
9. `bus`, with `digital_line`: resistors between microcontroller and sensor. Fixed: `mode = "i2c_pullup", V = 3.3, bus_capacitance = 1e-10, rise_time = 3e-07`
10. `rest`, with `math_eval`: days parked until half of the battery is gone. Formula: `0.5*C*1000/(I+0.001)/24`, C = `battery`, I = `sleep`
11. `box`, with `sealed_box`: wall, temperature inside, pressures. Fixed: `power = 1.0`
12. `gasket`, with `case_gasket`: bought silicone cord under the lid. Fixed: `section = "round", height = [2.5, "mm"], hardness = 40, squeeze = 0.25, flange_width = [10, "mm"], flange_thickness = [6, "mm"]`
13. `inserts`, with `print_screw`: screws of the lid in brass inserts. Fixed: `size = "M4", method = "insert", load_type = "sustained"`
14. `cables`, with `cable_seal`: supply, ground, two lamps, ignition. Fixed: `pull = 15`
15. `shake`, with `math_eval`: force on one of the two fixing screws when it takes all of the bump, N. Formula: `m*9.81*a/2*2`, m = `mass`, a = `shock`
16. `fixing`, with `print_screw`: ears of the box under the two screws. Fixed: `size = "M5", method = "through", load_type = "cyclic", cycles = 1000000`

Rules for the shape:

- Sensor: a six-axis chip (accelerometer and gyroscope). The accelerometer alone reads zero in a curve. Fix it rigidly, and let the program learn which way it is mounted.
- Take the zero of the gyroscope at every stop, with the motorcycle still.
- Parts for vehicles: a converter that stands 40 V or more, a TVS diode at the input, a diode against reversed wires, a fuse near the battery. The 12 V of a motorcycle has peaks far above 14 V.
- Relay or transistor: a high-side switch for vehicles has no contacts that vibrate. With relays: coil driven by a transistor, never by the pin; contact rated for the cold current of the lamp.
- Outputs off at start, at reset and when the sensor does not answer; watchdog on. Never both lamps lost because of this device: the original lights stay untouched.
- Two ears outside the gasket for the two fixing screws, with washers and rubber pads; lid screws are others.
- Cables leave downwards with a drip loop, clamped before the seal; strip and tin each wire inside the compound.
- Before the road: approval marks of the lamps and rules of the country.

Not computed: the circuit diagram and the board: a program for circuits; the program of the microcontroller: lean_switch gives its formula; the 3D model of the box: a program that draws; tests of the 12 V peaks (ISO 7637-2, ISO 16750-2) and the approval for the road; the water test: a box is IP68 only after it has passed it.
