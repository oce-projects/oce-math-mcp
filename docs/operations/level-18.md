# Level 18: control systems, signals, PLC timing; sealed devices, motorcycle lean; flexures, couplings, actuators, bearing grease

[All the levels](README.md). Generated page.

## `control_signals`

### `tf_analysis`

Transfer function: poles, zeros, step response, stability.

In short: num, den, K, feedback none or unity (poles, zeros, step figures, error constants)

Keys: K, den, feedback (none|unity), num

```json
{"operation": "tf_analysis", "params": {"num": [10], "den": [1, 3, 2, 0], "feedback": "unity", "K": 0.5}}
```

### `frequency_response`

Bode diagram, gain and phase margin.

In short: num, den, w (rad/s) or f (Hz)

Keys: den, f, num, w

```json
{"operation": "frequency_response", "params": {"num": [4.0], "den": [1, 0.8, 4.0], "w": [0.1, 1.0, 2.0, 5.0, 50.0]}}
```

### `routh_hurwitz`

Stability with Routh-Hurwitz.

In short: coefficients

Keys: coefficients

```json
{"operation": "routh_hurwitz", "params": {"coefficients": [3, -1, -4, -4, -1, 1, -7, -4]}}
```

### `root_locus`

Root locus of a loop.

In short: num, den, K (list)

Keys: K, den, num

```json
{"operation": "root_locus", "params": {"num": [1], "den": [1, 3, 2, 0], "K": [6]}}
```

### `state_space`

State space model, controllability, observability, pole placement.

In short: num and den, or A, B, C, D; poles, observer_poles

Keys: A, B, C, D, den, num, observer_poles, poles

```json
{"operation": "state_space", "params": {"num": [2, 3], "den": [1, 6, 11, 6], "poles": [[-2, 2], [-2, -2], -5], "observer_poles": [-10, -11, -12]}}
```

### `discretize`

Discretize a continuous controller, sample time.

In short: num, den, Ts, method zoh, tustin, tustin_prewarp (w_prewarp), forward_euler, backward_euler

Keys: Ts, den, method (zoh|tustin|tustin_prewarp|forward_euler|backward_euler), num, w_prewarp

```json
{"operation": "discretize", "params": {"num": [4], "den": [1, 0.8, 4], "Ts": 0.2, "method": "tustin_prewarp", "w_prewarp": 2.0}}
```

### `filter_design`

Digital filter design, Butterworth, FIR, IIR.

In short: family butterworth or chebyshev1, band lowpass or highpass, order and f_cut, or f_pass, f_stop, rp_dB, rs_dB; fs (Hz) for a digital filter

Keys: band (lowpass|highpass), f_cut, f_pass, f_stop, family (butterworth|chebyshev1), fs, order, rp_dB, rs_dB

```json
{"operation": "filter_design", "params": {"family": "chebyshev1", "band": "highpass", "order": 5, "f_cut": 300.0, "fs": 4000.0, "rp_dB": 0.5}}
```

### `plc_timing`

PLC scan time, timers, encoder counts.

In short: mode response (scan_time, input_filter, output_delay), analog_scaling (raw or value, raw_min, raw_max, eng_min, eng_max) or pid (scan_time, Kp, Ti, Td). Results in SI units

Keys: Kp, Td, Ti, eng_max, eng_min, input_filter, mode (response|analog_scaling|pid), output_delay, raw, raw_max, raw_min, scan_time, value

```json
{"operation": "plc_timing", "params": {"mode": "analog_scaling", "value": 16.0, "raw_min": 0, "raw_max": 27648, "eng_min": 4, "eng_max": 20}}
```

### `kalman_filter`

Kalman filter, estimate from noisy measures.

In short: F, H, Q, R, x0, P0, measurements (null when missing), B, u

Keys: B, F, H, P0, Q, R, measurements, u, x0

```json
{"operation": "kalman_filter", "params": {"F": [[1, 1], [0, 1]], "H": [[1, 0]], "Q": [[0.01, 0], [0, 0.01]], "R": [[1]], "x0": [0, 0], "P0": [[10, 0], [0, 10]], "measurements": [1.1, 1.9, 3.2, null, 5.1]}}
```

### `sensor_fusion`

Fusion of accelerometer and gyroscope, attitude, complementary filter.

In short: mode weighted (values, deviations) or complementary (rates, references, dt, tau)

Keys: deviations, dt, mode (weighted|complementary), rates, references, start, tau, values

```json
{"operation": "sensor_fusion", "params": {"values": [20.1, 20.6], "deviations": [0.2, 0.5]}}
```

### `spectrum`

Frequency spectrum of a signal, peaks, harmonics.

In short: samples, fs, window hann, rectangular or flattop, peaks

Keys: fs, peaks, samples, window (hann|rectangular|flattop)

```json
{"operation": "spectrum", "params": {"samples": [0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1, 0, 1, 0, -1], "fs": 100}}
```

### `pid_tuning`

PID tuning from a step response, lambda tuning, SIMC, Cohen-Coon, anti-windup.

In short: K, T, L or times, values, step (test), method simc, imc, cohen_coon or ziegler_nichols, lambda, controller: PID and margins

Keys: K, L, T, controller (PI|PID), lambda, method (simc|imc|cohen_coon|ziegler_nichols), step, times, values, y0

```json
{"operation": "pid_tuning", "params": {"K": 2, "T": 50, "L": 8}}
```

## `outdoor_devices`

### `lean_sensing`

Lean angle of a motorcycle in a curve, what an accelerometer and a gyroscope (IMU) measure when it leans.

In short: speed, radius or lean_deg, tire_radius, cog_height, gyro_bias_deg: lean of a motorcycle and what accelerometer and gyroscope read

Keys: cog_height, gyro_bias_deg, lean_deg, radius, speed, tire_radius

```json
{"operation": "lean_sensing", "params": {"speed": [60, "km/h"], "radius": 50, "tire_radius": [90, "mm"], "gyro_bias_deg": 0.3}}
```

### `lean_switch`

Lights or relays switched by the lean of a motorcycle: cornering lights, threshold, hysteresis, filter, simulated ride.

In short: ride [{time, speed, lean_deg}] (right +, left -), on_deg, off_deg, method (gyro_ratio, complementary, accelerometer), delay, tau: simulated ride, lights on and off, delay

Keys: delay, gyro_bias_deg, gyro_noise_deg, late_max, method (gyro_ratio|complementary|accelerometer), off_deg, on_deg, ride, roll_rate_deg, tau, turn_min_deg, vibration

```json
{"operation": "lean_switch", "params": {"ride": [{"time": 5, "speed": [50, "km/h"]}, {"time": 12, "speed": [50, "km/h"], "lean_deg": 25}, {"time": 4, "speed": [50, "km/h"]}, {"time": 8, "speed": [90, "km/h"], "lean_deg": -30}, {"time": 4, "speed": [90, "km/h"]}, {"time": 10, "speed": 0, "lean_deg": -13}], "on_deg": 12, "off_deg": 8}}
```

### `sealed_box`

Waterproof box IP67 IP68 for electronics: wall thickness for water pressure, temperature inside, breather membrane, force on the lid.

In short: inside [x, y, z], material, depth, power, T_ambient, T_cold, screws, vent, parts_volume, groove_width: watertight box, wall, flange, temperature inside, pressure, water sucked by a leak

Keys: E, T_ambient, T_cold, T_max, T_seal, deflection_max, depth, groove_width, h, inside, k_wall, line_width, lip, material, parts_volume, power, screws, strength, strength_z, vent, wall

```json
{"operation": "sealed_box", "params": {"inside": [[90, "mm"], [60, "mm"], [30, "mm"]], "material": "bambu_petg_basic", "depth": 1.5, "power": 0.8, "T_ambient": 50, "screws": 6}}
```

### `cable_seal`

Watertight passage of cables potted with silicone or epoxy: hole, length, quantity of compound, pull.

In short: cables [diameters], bond, pull, pressure, gap: hole filled with silicone or resin, length, volume

Keys: bond, cables, density, gap, hole, length, pressure, pull, safety

```json
{"operation": "cable_seal", "params": {"cables": [[2.4, "mm"], [2.4, "mm"], [2.4, "mm"], [2.4, "mm"], [2.4, "mm"]], "bond": [0.5, "MPa"], "pull": 15}}
```

## `drive_parts`

### `flexure`

Flexure hinge, flexible pivot, elastic hinge, leaf spring guide.

In short: kind leaf, cross_pivot, notch (r), parallel_guide (travel or force), E, b, t, length, angle_deg or moment, stress_allowed: stiffness, stress

Keys: E, angle_deg, b, force, kind (leaf|cross_pivot|notch|parallel_guide), length, moment, r, stress_allowed, strips, t, travel

```json
{"operation": "flexure", "params": {"kind": "parallel_guide", "E": [200, "GPa"], "b": [20, "mm"], "t": [0.5, "mm"], "length": [50, "mm"], "travel": [1, "mm"], "stress_allowed": [400, "MPa"]}}
```

### `locking_assembly`

Keyless locking ring, taper cone ring, clamping bush, expansion bushing.

In short: d, D, length, p_shaft or screws, screw_force, cone_deg; T, F_axial, hub_yield, hub_D: torque held, hub needed

Keys: D, F_axial, T, cone_deg, cones, d, hub_D, hub_factor, hub_yield, length, mu, mu_cone, p_shaft, screw_force, screws

```json
{"operation": "locking_assembly", "params": {"d": [40, "mm"], "D": [65, "mm"], "length": [25, "mm"], "p_shaft": [180, "MPa"], "T": [600, "Nm"], "hub_yield": [355, "MPa"]}}
```

### `bonded_hub`

Retaining compound, threadlocker, bonded hub or bearing on a shaft.

In short: d, length, shear, gap, gap_factor, T_factor, moving, safety, T: torque held by a retaining compound

Keys: F_axial, T, T_factor, d, gap, gap_factor, length, moving (yes|no), safety, shear

```json
{"operation": "bonded_hub", "params": {"d": [25, "mm"], "length": [25, "mm"], "shear": [20, "MPa"], "T": [80, "Nm"]}}
```

### `freewheel`

Roller freewheel, one way clutch, sprag, backstop.

In short: T, rollers, roller_d, roller_length, ring_d, wedge_deg, mu, p_allowed: pressure, locking

Keys: E, T, mu, p_allowed, ring_d, roller_d, roller_length, rollers, wedge_deg

```json
{"operation": "freewheel", "params": {"T": [50, "Nm"], "rollers": 8, "roller_d": [6, "mm"], "roller_length": [15, "mm"], "ring_d": [60, "mm"], "p_allowed": [3500, "MPa"]}}
```

### `coupling_choice`

Choice of a shaft coupling, service factor, jaw, bellows, gear, disc coupling.

In short: T or P with n, driver, driven, starts_per_hour, T_ambient, misalignment, backlash, torsion_soft: size and kind

Keys: P, T, T_ambient, backlash, driven (uniform|light_shocks|moderate_shocks|heavy_shocks), driver (electric|hydraulic|engine_multi|engine_single), electric_insulation, misalignment (none|small|large|parallel|angle), n, overload, shaft_d, starts_per_hour, torsion_soft

```json
{"operation": "coupling_choice", "params": {"P": [5.5, "kW"], "n": [1450, "rpm"], "driven": "moderate_shocks", "misalignment": "small", "backlash": "yes"}}
```

### `ball_transfer`

Ball transfer unit table, pitch and number of balls.

In short: mass, length, width of the load, load_each, table_length, table_width, surface: pitch, load, number

Keys: length, load_each, mass, pitch, speed, surface (hard_steel|steel|wood|cardboard), table_length, table_width, width

```json
{"operation": "ball_transfer", "params": {"mass": 300, "length": 0.8, "width": 0.5, "load_each": 1500, "table_length": 2, "table_width": 1}}
```

### `rotary_actuator`

Pneumatic rotary actuator, rack or vane, torque and energy at the end.

In short: kind rack (D, pinion_d) or vane (vane_d, shaft_d, vane_width), p, angle_deg, time, J, T, energy_allowed: torque, air, energy at the stop

Keys: D, J, T, angle_deg, efficiency, energy_allowed, kind (rack|vane), p, pinion_d, racks, shaft_d, time, vane_d, vane_width, vanes

```json
{"operation": "rotary_actuator", "params": {"kind": "rack", "p": [6, "bar"], "D": [50, "mm"], "pinion_d": [40, "mm"], "angle_deg": 90, "time": 0.5, "J": 0.05, "T": [5, "Nm"], "energy_allowed": 2}}
```

### `positioning_error`

Accuracy of a positioning table or linear module, error budget, Abbe error.

In short: travel, pitch_error (on 300 mm), backlash, encoder_step, abbe_offsets with angles_urad, dT, force with stiffness, allowed: error budget

Keys: abbe_offsets, allowed, angles_urad, backlash, dT, encoder_step, expansion, force, pitch_error, squareness_urad, stiffness, travel, travel_y

```json
{"operation": "positioning_error", "params": {"travel": 0.5, "pitch_error": [23, "um"], "abbe_offsets": [[100, "mm"]], "angles_urad": [50], "dT": 2, "allowed": [0.06, "mm"]}}
```

### `trolley_drive`

Monorail trolley, friction wheel drive on a rail, slip, slope.

In short: mass, speed, driven_share or pressed_force, mu, slope_percent, acceleration, wheel_d: pull, grip, power

Keys: acceleration, driven_share, efficiency, mass, mu, pressed_force, rolling, safety, slope_percent, speed, wheel_d

```json
{"operation": "trolley_drive", "params": {"mass": 800, "speed": 0.5, "slope_percent": 2, "acceleration": 0.2, "driven_share": 0.6, "wheel_d": [150, "mm"]}}
```

### `bearing_grease`

Grease for a bearing: how often, how much, relubrication interval.

In short: kind, d, D, B, n, T, vertical, dirty: interval, quantity

Keys: B, D, T, d, dirty, kind (ball|cylindrical_roller|needle|spherical_roller|tapered_roller), n, shocks, vertical

```json
{"operation": "bearing_grease", "params": {"kind": "ball", "d": [50, "mm"], "D": [90, "mm"], "B": [20, "mm"], "n": [1500, "rpm"]}}
```

### `bearing_clearance`

Internal clearance of a bearing C3 after the fit and the heat.

In short: d, D, class C3 (kind ball or cylindrical_roller) or clearance_min, clearance_max; shaft_over_max, housing_over_max, dT: clearance at work

Keys: D, class, clearance_max, clearance_min, d, dT, expansion, hollow_d, housing_over_max, housing_over_min, kind (ball|cylindrical_roller), shaft_over_max, shaft_over_min, wanted_min

```json
{"operation": "bearing_clearance", "params": {"d": [50, "mm"], "D": [90, "mm"], "class": "C3", "shaft_over_min": [2, "um"], "shaft_over_max": [12, "um"], "dT": 5}}
```
