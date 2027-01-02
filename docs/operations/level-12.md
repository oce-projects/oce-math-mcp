# Level 12: electrical engineering and optics

[All the levels](README.md). Generated page.

## `eng_electrical`

### `circuit_ac_dc`

Electric circuit: voltage, current, resistance, power, impedance, power factor.

Keys: A_section, C, I, L, M, P, R, R1, R2, V, Vin, circuit, conductances, connection (series|parallel), cos_phi, elements ([{type: R|L|C, value}]), f, kind, material (copper), mode (ohm|resistors|inductors|divider|ac_single|ac_three|cable_drop|impedance|transient), phases (single|three), phi_deg, rho, t, values

```json
{"operation": "circuit_ac_dc", "params": {"mode": "transient", "circuit": "RLC", "R": 63.25, "L": [10, "mH"], "C": [10, "uF"], "V": 5.0, "t": [1, "ms"]}}
```

### `rlc_filter`

Filter with resistor, capacitor and coil: cut-off frequency, resonance.

Keys: C, L, R, f, type (rc_lowpass|rc_highpass|rl_lowpass|rl_highpass|rlc_bandpass)

```json
{"operation": "rlc_filter", "params": {"type": "rlc_bandpass", "R": 1000.0, "f": 1234.5, "L": 0.1, "C": 1e-07}}
```

### `electronics`

LED resistor, operational amplifier, 555 timer, thermistor, Wheatstone bridge.

Keys: A, B, C, GBW, I, R, R0, R1, R2, R_1, R_2, R_3, R_G, R_f, R_g, R_in, R_x, T, T0, V_1, V_2, V_G, V_f, V_in, V_s, V_switch, a, b, c, circuit (astable|monostable), config (inverting|non_inverting|summing|difference|integrator|differentiator), f, inputs, mode (led_resistor|wheatstone|opamp|timer_555|thermistor), model (beta|steinhart_hart|fit), n, points

```json
{"operation": "electronics", "params": {"mode": "thermistor", "model": "steinhart_hart", "a": 0.001129, "b": 0.0002341, "c": 8.767e-08, "R": 100000.0}}
```

### `electric_machine`

Electric motor and transformer: torque, speed, slip, turns ratio, synchronous speed.

Keys: A, B_peak, E, E_rms, I_p, N, N_p, N_s, R_m, R_r, R_s, T_load, V, V_m, V_p, X_m, X_r, X_s, Z_s, calc (ratio|emf), delta_deg, f, k, mode (transformer|dc_motor|induction_motor|synchronous_machine), n_rpm, poles, s

```json
{"operation": "electric_machine", "params": {"mode": "synchronous_machine", "V": 400.0, "E": 450.0, "X_s": 2.5, "delta_deg": 30.0, "f": 50.0, "poles": 4}}
```

### `foc_clarke_park`

Clarke and Park transforms, vector control of a brushless motor.

Keys: d, ia, ib, ic, mode (forward|inverse), q, scaling (amplitude|power), theta_deg, zero

```json
{"operation": "foc_clarke_park", "params": {"mode": "forward", "ia": 5.734, "ib": 0.6101, "ic": -6.344, "theta_deg": 35.0}}
```

### `electrostatics`

Electric charge, Coulomb force, electric field, capacitor.

Keys: A, E, L, Q, R, R_inner, R_outer, V, a, center, charges, connection (series|parallel), d, eps_r, geometry (parallel_plate|coaxial|eccentric_cylinders|parallel_wires|wire_wall|concentric_spheres|sphere|disc), mode (coulomb|point_charges|capacitor|combination|dipole), p, point, q, q1, q2, r, values

```json
{"operation": "electrostatics", "params": {"mode": "capacitor", "geometry": "eccentric_cylinders", "R_inner": 0.001, "R_outer": 0.002, "d": 0.0009999, "L": 1.0}}
```

### `magnetism`

Magnetic field of a wire, coil or solenoid, force on a conductor.

Keys: B, E, I, I1, I2, L, N, R, R_wire, angle_deg, d, m, mode (wire|loop|solenoid|toroid|force_wires|force_on_wire|lorentz), mu_r, q, r, v, x, z

```json
{"operation": "magnetism", "params": {"mode": "force_on_wire", "I": 4.0, "L": 3.0, "B": 0.0001, "angle_deg": 90.0}}
```

### `inductance`

Inductance of a coil, mutual inductance, energy.

Keys: A, D, I, L, N, Y, a, b, geometry (solenoid|toroid|coaxial|straight_wire|circular_loop|rectangle|parallel_wires|wheeler), h, hf, l1, l2, mu_r, r, r_inner, r_outer, s

```json
{"operation": "inductance", "params": {"geometry": "toroid", "N": 300, "h": 0.01, "r_inner": 0.02, "r_outer": 0.03, "mu_r": 1.0, "I": 2.0}}
```

### `electromagnetic_induction`

Voltage induced in a coil, generator, Faraday law.

Keys: A, B, B1, B2, L, N, dPhi, dt, mode (flux_change|rotating_coil|motional), omega, rpm, v

```json
{"operation": "electromagnetic_induction", "params": {"mode": "flux_change", "N": 50, "A": 0.01, "B1": 0.2, "B2": 0.8, "dt": 0.1}}
```

### `magnetic_dipole`

Magnetic moment, torque of a magnet in a field.

Keys: A, B, I, N, gamma, m, mode (field|moment|torque|larmor), normal, particle (electron|proton|neutron|shielded_proton|shielded_helion), vertices, x, x0

```json
{"operation": "magnetic_dipole", "params": {"mode": "larmor", "B": 1.5, "particle": "proton"}}
```

### `magnetic_circuit`

Magnetic circuit with core and air gap, reluctance, electromagnet.

Keys: F, I, N, Phi, R, segments

```json
{"operation": "magnetic_circuit", "params": {"N": 500, "I": 2, "segments": [[0.3, 0.0004, 2000], [0.001, 0.0004, 1]]}}
```

### `motor_constants`

Brushless motor constants Kv Kt, rewinding, efficiency.

In short: Kv (rpm/V) or Kt, R, V, I0, I or n, turns and new_turns: brushless motor, efficiency, rewinding

Keys: I, I0, I_max, Kt, Kv, R, V, n, new_Kv, new_turns, turns

```json
{"operation": "motor_constants", "params": {"Kv": 900, "R": 0.1, "V": 14.8, "I0": 0.6, "I": 10, "turns": 12, "new_turns": 14}}
```

## `eng_optics_waves`

### `optics_acoustics`

Sound level in decibel, Doppler, refraction, thin lens.

Keys: L, L1, Q_dir, SPL_dB, T, W, c, dB, d_i, d_o, ends, f, kind (power|amplitude), levels, mode (snell|thin_lens|db|spl|sum_levels|inverse_square|wave|doppler|string|pipe|intensity), mu, n, n1, n2, p, r, r1, r2, ratio, rho, theta1_deg, v, v_observer, v_source

```json
{"operation": "optics_acoustics", "params": {"mode": "doppler", "f": 440.0, "c": 343.0, "v_source": 30.0, "v_observer": 10.0}}
```

### `geometric_optics`

Lens, mirror, prism, magnification, focal length.

Keys: C1, C2, R, R1, R2, d, d_i, d_o, f, f1, f2, mode (lensmaker|mirror|refracting_surface|two_lenses), n, n1, n2, n_medium

```json
{"operation": "geometric_optics", "params": {"mode": "lensmaker", "n": 1.5, "R1": 0.1, "R2": 0.1, "d": 0.0, "n_medium": 1.33}}
```

### `wave_optics`

Interference, diffraction, grating, polarization.

Keys: D, I0, L, N, a, d, incident (polarized|unpolarized), lines_per_mm, m, mode (malus|brewster|fresnel|double_slit|single_slit|grating|thin_film|rayleigh), n1, n2, n_film, theta_deg, theta_i_deg, wavelength

```json
{"operation": "wave_optics", "params": {"mode": "double_slit", "wavelength": [632.8, "nm"], "d": [0.25, "mm"], "L": [1.2, "m"]}}
```

### `waves`

Waves on a string, standing waves, beats, resonance of a tube.

In short: Snell's law, thin lens, decibels and sound levels, inverse square law; geometric optics (thick lenses, mirrors, refracting surfaces, lens pairs); wave optics (Malus, Brewster, Fresnel, slits, gratings, thin films, Rayleigh); waves (AM, FM and PM modulation, damped waves, superposition, standing waves, beats, phase and group velocity, KdV soliton); electromagnetic radiation (Poynting vector, plane-wave fields, intensity, radiation pressure); astronomical photometry (luminosity distance, magnitudes, distance modulus, colour indices, bolometric correction)

Keys: A, A0, A_carrier, A_mod, L, alpha, b, delta_f, delta_phi, f, f_m, k, k1, k2, kind (AM|FM|PM), mode (modulation|damped|superposition|standing|beats|phase_shift|soliton), omega, omega1, omega2, phi, point, t, v, wavelength, waves, x

```json
{"operation": "waves", "params": {"mode": "beats", "omega1": 2764.6, "omega2": 2789.7, "k1": 8.06, "k2": 8.13}}
```

### `em_radiation`

Electromagnetic waves, intensity, antenna radiation, Poynting.

Keys: A, B, B0, E, E0, E_rms, H, I, P, R, U, mode (poynting|plane_wave|radiation_pressure), normal, t, theta_deg

```json
{"operation": "em_radiation", "params": {"mode": "plane_wave", "I": 1000}}
```

### `photometry`

Light: lumen, lux, candela, lighting of a surface.

Keys: B, BC, D_L, F, F0, L, M, U, V, m, m_bol, mode (luminosity_distance|apparent_magnitude|distance_modulus|color_index|bolometric_correction)

```json
{"operation": "photometry", "params": {"mode": "distance_modulus", "m": 5, "M": 0}}
```

### `camera_view`

Field of view of a camera, focal length, sensor, pixel size on the object.

In short: field, lens, pixel on the object, depth of field, exposure

Keys: blur_pixels, distance, f_number, field_width, focal_length, pixel_size, pixels, pixels_per_detail, sensor_width, smallest_detail, speed

```json
{"operation": "camera_view", "params": {"sensor_width": 0.0071, "pixels": 2448, "distance": 0.5, "field_width": 0.15, "f_number": 8, "smallest_detail": 0.0002, "speed": 0.3}}
```

### `camera_project`

Project a point in space on the image of a camera.

In short: points [[X, Y, Z], ...] to pixels and back, with distortion

Keys: cx, cy, depth, fx, fy, k1, k2, pixels, points, rotation, translation

```json
{"operation": "camera_project", "params": {"fx": 1200, "cx": 640, "cy": 360, "k1": -0.1, "points": [[0.1, 0.05, 1]]}}
```

### `stereo_depth`

Depth from a stereo pair of cameras.

In short: distance from two cameras

Keys: baseline, depth, disparity, disparity_error, focal_pixels

```json
{"operation": "stereo_depth", "params": {"focal_pixels": 1200, "baseline": 0.12, "disparity": 48}}
```

### `color_convert`

Colour conversion RGB, Lab, colour difference.

In short: from hex, rgb, lab or xyz to the others

Keys: compare, hex, lab, rgb, xyz

```json
{"operation": "color_convert", "params": {"hex": "#1E90FF", "compare": {"rgb": [255, 255, 255]}}}
```

### `speaker_box`

Loudspeaker enclosure: sealed or bass reflex box volume, port length, tuning.

In short: type sealed or vented, f_s, Q_ts, V_as, volume, tuning, port_diameter: box, port, -3 dB

Keys: Q_l, Q_tc, Q_ts, S_d, V_as, f_s, port_diameter, ports, tuning, type (sealed|vented), volume, x_max

```json
{"operation": "speaker_box", "params": {"f_s": 35, "Q_ts": 0.38, "V_as": [35, "L"]}}
```
