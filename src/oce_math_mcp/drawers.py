"""Drawers (D122): the tools that a model sees, at most 12 operations each.

The 10 computation tools of the contract (`tools.json`) stay as they are. The 4 largest ones
(`eng_calc` 530 operations, `math_solve` 39, `number_theory` 26, `geom3d_calc` 36) are split into
drawers by subject: a drawer holds some operations of its parent tool and only the fields that
these operations use. The other 6 tools are drawers of their own, unchanged. A model sees 101 tools
(28 in D122, plus one drawer for each level added since D124)
instead of 10, but no tool has more than 12 operations: the
rule comes from an earlier assistant of the maintainer, where 167 flat tools made the local model
invent tool names and 14 drawers took the right choice from 52% to 100%.

`OCE_MATH_TOOLSET` chooses what tools/list shows: `drawers` (default), `classic` (the 10 tools) or `auto`
(three tools: the model searches the others, `auto.py`).
Every name of both sets can always be called. An operation asked of the wrong drawer gets the name
of the drawer that has it.

The schemas of the drawers are generated (`build_all`) and saved by `--sync-spec` in
`drawers.json` (package) and `docs/spec/oce_math_mcp_drawers.json`, byte for byte.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from functools import cache
from importlib import resources
from typing import Any

from . import schemas
from .errors import ToolError

ENV = "OCE_MATH_TOOLSET"
TOOLSETS = ("drawers", "classic", "auto")
MAX_OPS = 12


@dataclass(frozen=True)
class Drawer:
    """A tool that a model sees. Empty `ops`: the whole parent tool, schema unchanged."""

    name: str
    parent: str
    description: str = ""
    ops: tuple[str, ...] = ()
    fields: tuple[str, ...] = ()


_ENG_INPUTS = (
    " Put the inputs in params: a number is in the SI unit of the quantity; otherwise "
    '[value, "unit"]. Small numbers as decimals: 0.000018. Results are in SI units, with the formula used.'
)

DRAWERS: tuple[Drawer, ...] = (
    Drawer("math_eval", "math_eval"),
    Drawer(
        "math_algebra",
        "math_solve",
        "Symbolic algebra with SymPy: equations, systems of equations, inequalities, simplify, "
        "factor, expand, partial fractions, polynomials, complex numbers, linear algebra with "
        "matrices. Results are self-verified.",
        (
            "solve",
            "solve_system",
            "inequality",
            "simplify",
            "factor",
            "expand",
            "partial_fractions",
            "polynomial",
            "complex_ops",
            "matrix",
        ),
        fields=("expr", "variables", "matrix_a", "matrix_b", "matrix_op", "poly_op", "domain"),
    ),
    Drawer(
        "math_calculus",
        "math_solve",
        "Symbolic calculus with SymPy: derivatives and partial derivatives, integrals (single "
        "and multiple), limits, series, sums, function study. Results are self-verified.",
        (
            "diff",
            "partial_diff",
            "integrate",
            "multi_integrate",
            "limit",
            "series",
            "summation",
            "function_study",
        ),
        fields=("expr", "variables", "order", "bounds", "coords", "at"),
    ),
    Drawer(
        "math_vector",
        "math_solve",
        "Vector calculus and optimization with SymPy: gradient, divergence, curl, Laplacian, "
        "Jacobian, Hessian, line and surface integrals, Lagrange multipliers (inequalities with "
        "KKT), numerical optimization. Results are self-verified.",
        (
            "gradient",
            "divergence",
            "curl",
            "laplacian",
            "jacobian",
            "hessian",
            "line_integral",
            "surface_integral",
            "lagrange_optimize",
            "optimize_num",
        ),
        fields=(
            "expr",
            "vector_field",
            "constraints",
            "variables",
            "bounds",
            "numeric_samples",
            "at",
        ),
    ),
    Drawer(
        "math_ode_transforms",
        "math_solve",
        "Differential equations and transforms with SymPy and SciPy: ODE, Laplace and inverse "
        "Laplace transforms, Fourier and FFT, Riccati LQR, recurrences. Results are "
        "self-verified.",
        ("ode", "laplace", "inv_laplace", "fourier_fft", "riccati_lqr", "recurrence"),
        fields=(
            "expr",
            "variables",
            "order",
            "bounds",
            "ics",
            "matrix_a",
            "matrix_b",
            "matrix_q",
            "matrix_r",
            "time",
            "numeric_samples",
        ),
    ),
    Drawer(
        "math_physics",
        "math_solve",
        "Symbolic physics with SymPy: thermodynamic potentials and Maxwell relations from U, H, "
        "A, G, S, Omega or an equation of state, with the Joule-Thomson coefficient and, with N, "
        "the chemical potential; quantum wavefunctions (probability density and current, "
        "probability of a region, momentum space, Schroedinger check); Lagrangian mechanics "
        "(Euler-Lagrange equations, generalized momenta, Hamiltonian and Hamilton's equations, "
        "action along a path); central-force orbits with the Binet equation (force law from an "
        "orbit, orbit from a force law); the first Born approximation of scattering by a central "
        "potential V(r) (amplitude and cross section in q or theta, a Coulomb tail regularized; "
        "numbers for any V(r), Woods-Saxon too, with at). Results are self-verified.",
        ("thermo_relations", "wavefunction", "lagrangian", "central_force", "born_scattering"),
        fields=(
            "expr",
            "variables",
            "bounds",
            "ics",
            "potential",
            "potential_energy",
            "momentum_space",
            "masses",
            "kinetic_energy",
            "path",
            "orbit",
            "force",
            "at",
            "domain",
        ),
    ),
    Drawer("math_numeric", "math_numeric"),
    Drawer("math_verify", "math_verify"),
    Drawer(
        "number_primes",
        "number_theory",
        "Primes and factorization with exact big integers: primality, factorization, divisors, "
        "Euler totient, Mobius function, next, previous and n-th prime, prime counting pi(n), "
        "primes in a range.",
        (
            "is_prime",
            "factorint",
            "divisors",
            "totient",
            "mobius",
            "next_prime",
            "prev_prime",
            "nth_prime",
            "prime_pi",
            "primerange",
        ),
        fields=("n", "m", "limit"),
    ),
    Drawer(
        "number_modular",
        "number_theory",
        "Modular arithmetic with exact big integers: modular power, inverse, square root and "
        "discrete logarithm, primitive roots, multiplicative order, Legendre and Jacobi symbols, "
        "Chinese remainder theorem (CRT).",
        (
            "mod_pow",
            "mod_inv",
            "sqrt_mod",
            "discrete_log",
            "primitive_root",
            "multiplicative_order",
            "legendre",
            "jacobi",
            "crt",
        ),
        fields=("n", "m", "k", "values", "moduli"),
    ),
    Drawer(
        "number_integers",
        "number_theory",
        "Integer arithmetic with exact big integers: gcd, lcm, extended gcd (Bezout "
        "coefficients), Diophantine equations, continued fractions, integer partitions, digits.",
        ("gcd", "lcm", "gcd_ext", "diophantine", "continued_fraction", "partitions", "digits"),
        fields=("n", "m", "k", "values", "expr", "variables", "limit"),
    ),
    Drawer("python_sandbox", "python_sandbox"),
    Drawer("lean_check", "lean_check"),
    Drawer("date_calc", "date_calc"),
    Drawer(
        "geom3d_transforms",
        "geom3d_calc",
        "3D vectors and transforms for CAD, CNC and robotics: vector operations, angle between "
        "vectors, rotations (Euler, axis-angle), 4x4 homogeneous transforms, quaternions, "
        "Denavit-Hartenberg forward kinematics, cylindrical and spherical coordinates. Fields: "
        "vec_ops and angle_between: v1, v2; rotate_point: v1 with axis and angles_deg [angle], or "
        "angles_deg [a, b, c] and params.sequence, params.center; transform_4x4: angles_deg, "
        "translation or params.matrices, params.invert, v1; quat_euler: quat or angles_deg; "
        "dh_kinematics: dh_table; coord_convert: v1, coord_from, coord_to.",
        (
            "vec_ops",
            "angle_between",
            "rotate_point",
            "transform_4x4",
            "quat_euler",
            "dh_kinematics",
            "coord_convert",
        ),
        fields=(
            "v1",
            "v2",
            "angles_deg",
            "axis",
            "translation",
            "quat",
            "dh_table",
            "coord_from",
            "coord_to",
        ),
    ),
    Drawer(
        "geom3d_measure",
        "geom3d_calc",
        "3D measurement for CAD and CNC: distances point-plane and point-line, line-plane intersection, "
        "intersections of lines, planes, spheres and cylinders, solid and cross-section properties, point clouds "
        "(bounding box, centroid, convex hull), mesh and composite part checks (volume, centroid, bounding box). "
        "Fields: point_plane_distance: v1, plane_point, plane_normal; line_plane_intersect: v1, v2 (direction), "
        "plane_point, plane_normal; the others use params: point_line_distance: v1 and params.line_point, "
        "line_dir; intersect: a, b as {type: line with point, dir; plane with point, normal; sphere with center, "
        "radius; cylinder with point, axis, radius}; solid_properties: shape cylinder or cone (radius, height), "
        "tube (D, d, height), box (size), sphere (radius), flange (D, d, thickness, n_holes, hole_d, pcd), "
        "frustum (radius, top_radius, height), torus (ring_radius, radius), ellipsoid (a, b, c), hollow_box (a, "
        "b, c, thickness), half_cylinder, prism (points, height), density, length_unit m, cm or mm; "
        "section_properties: shape rectangle (b, h), circle (D), hollow_circle (D, d), rect_tube (b, h, t), "
        "i_beam, t_section (flange on top) or c_section (b, h, tf, tw); any other flat outline: polygon_2d of "
        "geom3d_sketch; mesh_properties: vertices, faces; composite_properties: parts [{shape, sizes, position, "
        "op add or subtract}], density: inertia; point_cloud: points.",
        (
            "point_plane_distance",
            "line_plane_intersect",
            "point_line_distance",
            "intersect",
            "solid_properties",
            "section_properties",
            "mesh_properties",
            "composite_properties",
            "point_cloud",
        ),
        fields=("v1", "v2", "plane_point", "plane_normal", "params"),
    ),
    Drawer(
        "geom3d_sketch",
        "geom3d_calc",
        "Geometry for 3D drawing: bolt holes on a pitch circle, 2D sketch profiles, circles "
        "through 3 points, fillets, triangle solving, curves as point lists (helix, involute, "
        "spline, parametric), CAD pick points on faces and edges, patterns. Keys of params: "
        "pcd_holes: n, pcd_diameter, start_angle_deg, center, clockwise; polygon_2d (area, centroid, "
        "Ix, Iy of any outline): points; circle_3pts: points; arc_fillet: line1, line2, radius; "
        "triangle_solve: three of a, b, c, A, B, C (degrees); curve_points: curve helix (radius, "
        "pitch, turns), involute (base_radius, max_angle_deg), spline (points), parametric (x, y, z, "
        "t_range), arc (radius, start_angle_deg, end_angle_deg), circle, ellipse (a, b), n; "
        "feature_points: shape box (size) or cylinder (radius, height), origin, rotation_deg; "
        "pattern: kind linear, grid or circular, count, spacing, axis, radius, angle_deg, origin.",
        (
            "pcd_holes",
            "polygon_2d",
            "circle_3pts",
            "arc_fillet",
            "triangle_solve",
            "curve_points",
            "feature_points",
            "pattern",
        ),
        fields=("axis", "params"),
    ),
    Drawer(
        "robotics",
        "geom3d_calc",
        "Robot arms and wheeled robots (D124). Put the inputs in params. Arms: robot = {convention: "
        "classic (default) or modified DH, links: [{a, alpha_deg, d, theta_deg, joint: revolute or "
        "prismatic, limits, mass, com, inertia}], tool: [x, y, z], gravity}; joint values q, qd, qdd "
        "in degrees (revolute) or metres (prismatic); theta_deg is a constant offset added to q, leave "
        "it out when q holds the joint angles. robot_fk: robot, q. robot_jacobian: robot, q, "
        "qd, wrench. robot_ik: robot, target ([x, y, z] or 4x4), q0, method (auto, closed_form, "
        "numeric), lambda, max_iter. robot_dynamics: robot with mass, com, inertia; q, qd, qdd. "
        "trajectory: profile (cubic, quintic, trapezoid, cartesian_line), q0, q1, t_f, v0, v1, a0, "
        "a1, v_max, a_max, T0, T1, n_points. mobile_robot: model differential, wheel_radius, track, "
        "mode (forward: omega_left, omega_right; inverse: v, omega; odometry: pose, steps). Results "
        "in SI units.",
        (
            "robot_fk",
            "robot_jacobian",
            "robot_ik",
            "robot_dynamics",
            "trajectory",
            "mobile_robot",
        ),
        fields=("params",),
    ),
    Drawer(
        "control_signals",
        "eng_calc",
        "Control systems, signals and PLC timing (D127). Put the inputs in params; polynomials in s are lists of "
        "coefficients from the highest power. tf_analysis: num, den, K, feedback none or unity (poles, zeros, "
        "step figures, error constants). frequency_response: num, den, w (rad/s) or f (Hz). routh_hurwitz: "
        "coefficients. root_locus: num, den, K (list). state_space: num and den, or A, B, C, D; poles, "
        "observer_poles. discretize: num, den, Ts, method zoh, tustin, tustin_prewarp (w_prewarp), forward_euler,"
        " backward_euler. filter_design: family butterworth or chebyshev1, band lowpass or highpass, order and "
        "f_cut, or f_pass, f_stop, rp_dB, rs_dB; fs (Hz) for a digital filter. plc_timing: mode response "
        "(scan_time, input_filter, output_delay), analog_scaling (raw or value, raw_min, raw_max, eng_min, "
        "eng_max) or pid (scan_time, Kp, Ti, Td). Results in SI units. kalman_filter: F, H, Q, R, x0, P0, "
        "measurements (null when missing), B, u. sensor_fusion: mode weighted (values, deviations) or "
        "complementary (rates, references, dt, tau). spectrum: samples, fs, window hann, rectangular or flattop, "
        "peaks. pid_tuning: K, T, L or times, values, step (test), method simc, imc, cohen_coon or "
        "ziegler_nichols, lambda, controller: PID and margins.",
        (
            "tf_analysis",
            "frequency_response",
            "routh_hurwitz",
            "root_locus",
            "state_space",
            "discretize",
            "filter_design",
            "plc_timing",
            "kalman_filter",
            "sensor_fusion",
            "spectrum",
            "pid_tuning",
        ),
        fields=("params",),
    ),
    Drawer(
        "outdoor_devices",
        "eng_calc",
        "Electronic devices outdoors and on vehicles that lean. lean_sensing: speed, radius or lean_deg, "
        "tire_radius, cog_height, gyro_bias_deg: lean of a motorcycle and what accelerometer and gyroscope read. "
        "lean_switch: ride [{time, speed, lean_deg}] (right +, left -), on_deg, off_deg, method (gyro_ratio, "
        "complementary, accelerometer), delay, tau: simulated ride, lights on and off, delay. sealed_box: inside "
        "[x, y, z], material, depth, power, T_ambient, T_cold, screws, vent, parts_volume, groove_width: watertight "
        "box, wall, flange, "
        "temperature inside, pressure, water sucked by a leak. cable_seal: cables [diameters], bond, pull, "
        "pressure, gap: hole filled with silicone or resin, length, volume.",
        (
            "lean_sensing",
            "lean_switch",
            "sealed_box",
            "cable_seal",
        ),
        fields=("params",),
    ),
    Drawer(
        "cnc",
        "geom3d_calc",
        "CNC machining geometry and tooling (D125). Put the inputs in params; lengths in the unit "
        "of the program (mm), angles in degrees. tool_life: mode (life: C, n, Vc; speed: C, n, T; "
        "economic: C, n, tool_change_time in min, tool_cost, machine_rate per minute). surface_finish: mode (turning: "
        "f, r_nose; scallop: R and stepover or h; chip_thinning: D, ae, fz or h_target). gcode_arc: "
        "start, end, direction G2 or G3, ij or R (negative over 180 deg), tolerance. "
        "toolpath_offset: points (closed polygon), offset, side outside or inside. "
        "thread_geometry: size (M1 to M64) or d and P; tool_diameter, kind internal or external, "
        "feed_edge. five_axis: vector (tool axis), kinematics AC or BC, previous [tilt, C]. Cutting "
        "data (speeds, feeds, power) are in machine_tools.cnc_machining.",
        (
            "tool_life",
            "surface_finish",
            "gcode_arc",
            "toolpath_offset",
            "thread_geometry",
            "five_axis",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_structures",
        "eng_calc",
        "Structures: Hooke's law, beams, continuous beams (three moments), thin circular and rectangular plates, "
        "pin-jointed 2D and 3D trusses (member forces, reactions, displacements), 2D and 3D rigid-jointed frames "
        "(frame: axial force, shear, moment and torsion of every member, settlements, dT with alpha; "
        "frame_vibration: natural frequencies), "
        "catenary cables (from span, length, sag or tension), Euler buckling, torsion of non-circular sections, "
        "pressure vessels. steel_profile: profile (IPE 200, UPE 100, SHS 60x4, L 50x5, FL 50x5, RD 20, T 50x6, U "
        "40x40x3 and C 60x30x10x2 bent) or series with W_needed: A, I, W, mass, class.",
        (
            "hooke_elastic",
            "beam_calc",
            "continuous_beam",
            "plate_bending",
            "truss",
            "frame",
            "frame_vibration",
            "cable_catenary",
            "euler_buckling",
            "torsion_section",
            "pressure_vessel",
            "steel_profile",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_stress",
        "eng_calc",
        "Stress, strain and materials: Von Mises and Tresca criteria, strain transformation and strain-gauge "
        "rosettes, stress concentration at holes (Kirsch, Inglis), thermal stresses, fatigue, Hertz contact, "
        "interference (press and shrink) fits, properties of common materials (steels, aluminium, titanium, "
        "copper, concrete, wood, PLA, ABS).",
        (
            "stress_criterion",
            "strain_analysis",
            "stress_concentration",
            "thermal_stress",
            "fatigue_life",
            "contact_hertz",
            "interference_fit",
            "material_lookup",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_machine_design",
        "eng_calc",
        "Machine elements. bolt_joint: size, grade, mu_thread, mu_head or K, P, Fv, Ft: preload, torque, tension,"
        " shear, slip. weld_fillet: a or z, L, F, steel, fu: stress of a fillet weld. spring_helical: d, D, Na, "
        "G, F, L0, ends: rate, stress, solid length; F_min, F_max, R_m (fatigue), F_initial (tension spring), "
        "rho, excitation. key_joint: kind key (d, T; b and h from DIN 6885 when missing, l) or spline (teeth, "
        "contact_height): size, pressure, shear, length. Shafts and bearings are in bearings_drives; gears, belts"
        " and chains in gears_belts; cutting in machine_tools. bolted_joint: size, grade, clamp_length, load_max,"
        " load_min, clamp_force or shear_force with mu_slip, tightening_factor, embedding: preload, torque, "
        "fatigue (VDI 2230). bolt_group: bolts [[x, y], ...], Fx, Fy, Fz, point x, y, z, Mx, My, Mz: force on "
        "every bolt. weld_group: welds [[x1, y1, x2, y2], ...], a, load as bolt_group, steel: worst stress, "
        "throat needed. pin_joint: F, t_middle, t_outer, gap, d, fy_pin, fu_pin, fy_plate, planes: shear, "
        "bearing, bending of a pin. disc_spring: D_o, D_i, t, h0, deflection or F, parallel, series: force, "
        "stiffness, stress. torsion_spring: kind helical (d, D, N, torque or angle_deg, arms) or leaf (L, b, t, "
        "leaves, F): rate, stress. sling_load: mass, legs, angle_deg from the vertical or leg_length with spread,"
        " hitch, wll: force in a sling. crane_tipping: parts [[mass, x], ...], load, radius, front and back "
        "supports, counterweight_x, tip_height, slope_deg, wind_force: tipping load, rated load, reactions.",
        (
            "bolt_joint",
            "weld_fillet",
            "spring_helical",
            "key_joint",
            "bolted_joint",
            "bolt_group",
            "weld_group",
            "pin_joint",
            "disc_spring",
            "torsion_spring",
            "sling_load",
            "crane_tipping",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_dynamics",
        "eng_calc",
        "Dynamics, mechanisms and control: kinematics and dynamics (projectile, acceleration, energy, rotation, "
        "Steiner), 1-DOF vibrations, control systems (second order, gain and phase margins, PID tuning), rolling "
        "without slipping, friction in simple machines (inclined plane, leadscrew, rolling resistance), linkages "
        "(Grashof, four-bar, slider-crank, quick return), rotor balancing (one and two planes, ISO grades), "
        "reference frames (rotating frames, Coriolis, Euler's equations of a rigid body), Newtonian gravitation "
        "(two bodies, shells, effective gravity, Gauss's law, gravitomagnetism, gravitational waves). "
        "orbit_position: a body on its orbit (Kepler). cam_profile: lift, rise_deg, dwell_deg, return_deg, law "
        "(cycloidal, poly_345, valve), n, base_radius, follower roller or flat, roller_radius, mass, stiffness, "
        "preload: acceleration, pressure angle, smallest radius, contact. vehicle_suspension: sprung_mass on a "
        "wheel, sag, frequency or k_spring, motion_ratio, travel, damping_ratio, tyre_stiffness, deceleration "
        "with mass, cg_height, wheelbase.",
        (
            "kinematics_dynamics",
            "vibration_1dof",
            "control_system",
            "rolling",
            "friction",
            "linkage",
            "rotor_balance",
            "reference_frames",
            "gravitation",
            "orbit_position",
            "cam_profile",
            "vehicle_suspension",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_fluids",
        "eng_calc",
        "Fluids: pipe flow (Reynolds number, friction factor, pressure drop), local losses at "
        "sudden changes of section (Borda-Carnot), drag and lift, hydrostatics, pumps and "
        "hydraulic cylinders, open channels (Manning), flow meters and weirs, compressible flow "
        "(isentropic with the Mach angle, normal shock, choked)."
        " pneumatic_cylinder: force, air and time of a cylinder; p is a gauge pressure. valve_flow: liquid "
        "from two of Kv, Q, dp; gas from Kv or Q with p1 and p2 absolute. water_hammer: pressure wave of a "
        "closing valve. pipe_network: sources {node: head}, nodes {node: demand}, pipes [[from, to, length, "
        "diameter], ...]: heads and flows, closed loops too.",
        (
            "fluid_pipe",
            "local_loss",
            "aero_hydro_force",
            "hydrostatics",
            "pump_system",
            "open_channel",
            "flow_meter",
            "compressible_flow",
            "pneumatic_cylinder",
            "valve_flow",
            "water_hammer",
            "pipe_network",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_thermo",
        "eng_calc",
        "Thermodynamics: ideal gas states and processes, thermodynamic cycles (Carnot, Otto, Diesel, Brayton), "
        "calorimetry, water and steam with IAPWS-IF97 (state from two of p, T, x, h, s, v; saturation; Rankine "
        "cycle with reheat), psychrometrics of moist air (state, mixing, coils with condensate, evaporative "
        "cooling), kinetic theory of gases (molecular speeds, mean free path, effusion, Fick's first law), "
        "statistical mechanics (entropy, partition functions, Fermi energy, occupations). gas_accumulator: volume"
        " between two gauge pressures p1 and p2. refrigeration_cycle: fluid, T_evaporation, T_condensation, "
        "superheat, subcooling (or h1, h2s, h3), cooling_power, isentropic_efficiency, n: COP, compressor, "
        "exchangers. refrigerant_properties: fluid (R134a, R290, R600a, R32, R410A, R1234yf, R1234ze(E), R744, "
        "R717), T or p, x, superheat or subcooling: pressure, enthalpy, density. relief_valve: kind gas, steam or"
        " liquid, mass_flow or heat with latent, p_set, T, M, gamma, rho, bore: area and orifice of a safety "
        "valve.",
        (
            "ideal_gas",
            "thermo_cycle",
            "calorimetry",
            "water_steam",
            "psychrometrics",
            "kinetic_theory",
            "statistical_mechanics",
            "gas_accumulator",
            "relief_valve",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_heat",
        "eng_calc",
        "Heat transfer: conduction through walls and cylinders, convection, radiation and LMTD, heatsinks, "
        "convection coefficients from Nusselt correlations (plate, cylinder, sphere, pipe, natural convection), "
        "heat exchangers with the effectiveness-NTU method (parallel, counter, crossflow, phase change; rating "
        "and sizing), straight fins, lumped-capacitance transient (Biot number), radiation exchange between gray "
        "surfaces (view factors, enclosures, shields). transient_slab: temperatures through a wall in time (C). "
        "helical_coil: tube bent into a helix. heatsink_design: power, width, length, fin_height, fins, T_air, "
        "T_limit, R_junction; speed or flow with a fan: finned heat sink. enclosure_cooling: power, height, "
        "width, depth, place, T_out, T_in: closed box, fan or cooling unit.",
        (
            "heat_transfer",
            "heatsink_thermal",
            "convection_correlation",
            "heat_exchanger_ntu",
            "fin_heat_transfer",
            "lumped_transient",
            "radiation_exchange",
            "transient_slab",
            "helical_coil",
            "heatsink_design",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_electrical",
        "eng_calc",
        "Electrical engineering and electromagnetism: AC/DC circuits (Ohm, resistors and conductances, coupled "
        "inductors), RLC filters, practical electronics (LED resistor, op-amp circuits, Wheatstone bridge, 555 "
        "timer, thermistors), electric machines (transformer, DC, induction and synchronous motors), Clarke/Park "
        "transforms, electrostatics (Coulomb's law, fields and potentials of charges, capacitance of plates, "
        "cylinders, wires and spheres, capacitor combinations, electric dipole), magnetism (fields of wires, "
        "loops, solenoids and toroids, forces on wires, Lorentz force and cyclotron motion), inductance "
        "(solenoids, toroids, coaxial cables, wires, loops, Wheeler coils), electromagnetic induction (Faraday "
        "flux change, rotating coil, moving rod), magnetic dipoles (field, vector potential, moment of a loop, "
        "torque, energy, Larmor precession), magnetic circuits (magnetomotive force, reluctance, Hopkinson's "
        "law). motor_constants: Kv (rpm/V) or Kt, R, V, I0, I or n, turns and new_turns: brushless motor, "
        "efficiency, rewinding.",
        (
            "circuit_ac_dc",
            "rlc_filter",
            "electronics",
            "electric_machine",
            "foc_clarke_park",
            "electrostatics",
            "magnetism",
            "inductance",
            "electromagnetic_induction",
            "magnetic_dipole",
            "magnetic_circuit",
            "motor_constants",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_optics_waves",
        "eng_calc",
        "Optics, acoustics and waves: Snell's law, thin lens, decibels and sound levels, inverse square law; "
        "geometric optics (thick lenses, mirrors, refracting surfaces, lens pairs); wave optics (Malus, Brewster,"
        " Fresnel, slits, gratings, thin films, Rayleigh); waves (AM, FM and PM modulation, damped waves, "
        "superposition, standing waves, beats, phase and group velocity, KdV soliton); electromagnetic radiation "
        "(Poynting vector, plane-wave fields, intensity, radiation pressure); astronomical photometry (luminosity"
        " distance, magnitudes, distance modulus, colour indices, bolometric correction). camera_view: field, "
        "lens, pixel on the object, depth of field, exposure. camera_project: points [[X, Y, Z], ...] to pixels "
        "and back, with distortion. stereo_depth: distance from two cameras. color_convert: from hex, rgb, lab or"
        " xyz to the others; compare: another colour, CIEDE2000 and contrast. speaker_box: type sealed or vented,"
        " f_s, Q_ts, V_as, volume, tuning, port_diameter: box, port, -3 dB.",
        (
            "optics_acoustics",
            "geometric_optics",
            "wave_optics",
            "waves",
            "em_radiation",
            "photometry",
            "camera_view",
            "camera_project",
            "stereo_depth",
            "color_convert",
            "speaker_box",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_modern_physics",
        "eng_calc",
        "CODATA physical constants, modern and nuclear physics: photon, photoelectric effect, "
        "Compton, relativistic de Broglie wavelength, hydrogen-like atoms, blackbody, "
        "uncertainty principle, Cherenkov radiation; special relativity (gamma, energy and "
        "momentum, time dilation, length contraction, velocity addition, Doppler, Lorentz "
        "transformation, mass-energy); nuclide data AME2020/NUBASE2020 (masses, binding energy, "
        "half-lives, decay modes, nuclear radius, semi-empirical mass formula); radioactive "
        "decay law, activity, parent-daughter chains; reaction and decay Q-values with "
        "thresholds; nuclear scattering (Breit-Wigner, Rutherford, Mott).",
        (
            "physical_constant",
            "modern_physics",
            "special_relativity",
            "nuclide_data",
            "radioactive_decay",
            "nuclear_reaction",
            "nuclear_scattering",
        ),
        fields=("params",),
    ),
    Drawer(
        "eng_chemistry",
        "eng_calc",
        "Chemistry: molar mass from a formula, balancing and stoichiometry, pH of strong and "
        "weak acids and bases and buffers, dilution and molarity, ionic strength, Arrhenius and "
        "integrated rate laws, Nernst equation, Faraday electrolysis, Gibbs energy and K, "
        "electronegativity (Pauling and Mulliken)."
        ' titration: pH curve and equivalence; V_analyte with its unit [25, "mL"], pKa a value or a list (pKb '
        "for a base). distillation_stages: ideal stages of a column (McCabe-Thiele). chemical_reactor: time "
        "or volume for a conversion. chemical_equilibrium: coefficients {species: number, negative for "
        "reagents}, start, K.",
        (
            "molar_mass",
            "reaction_stoich",
            "acid_base",
            "solution_prep",
            "reaction_kinetics",
            "electrochemistry",
            "electronegativity",
            "titration",
            "distillation_stages",
            "chemical_reactor",
            "chemical_equilibrium",
        ),
        fields=("params",),
    ),
    Drawer(
        "statistics",
        "eng_calc",
        "Statistical inference (D128). Put the inputs in params; data are lists of numbers. hypothesis_test: kind"
        " z_mean, t_one_sample, t_two_sample, t_paired, proportion, two_proportions, variance, two_variances, "
        "mann_whitney or wilcoxon; data x, y or summaries mean, sd, n (mean1, sd1, n1, ...); mu0, sigma, delta0, "
        "p0, sigma0, equal_var, alternative two-sided, less or greater, alpha. confidence_interval: kind mean, "
        "proportion (method wilson, wald, clopper_pearson), variance, mean_difference; confidence. regression: x "
        "(list or rows of predictors), y, x0, intercept, confidence. anova: groups, tukey, alpha. chi_square: "
        "table (independence, yates) or observed with expected or probabilities. sample_size: kind mean, "
        "proportion (margin, population), two_means (sigma, delta), two_proportions (p1, p2); power, alpha, "
        "alternative. bayes_conjugate: kind beta_binomial, normal_known_variance, gamma_poisson, diagnostic_test "
        "(sensitivity, specificity, prevalence). correlation: x, y, method pearson, spearman or kendall. "
        "markov_chain: P (rows add up to 1), states, start, steps, target: long run, distribution, mean time. "
        "interpolate: x, y, at, method pchip, linear, cubic_spline, akima or polynomial, derivative. doe_design: "
        "factors {name: [low, high]}, kind full, fractional (runs or generators), levels, box_behnken, "
        "central_composite; results of the runs: effects, best settings. distribution_fit: data, kind best, "
        "normal, lognormal, weibull, gamma, exponential or gumbel, return_period, limit: fit, normality, outlier.",
        (
            "hypothesis_test",
            "confidence_interval",
            "regression",
            "anova",
            "chi_square",
            "sample_size",
            "bayes_conjugate",
            "correlation",
            "markov_chain",
            "interpolate",
            "doe_design",
            "distribution_fit",
        ),
        fields=("params",),
    ),
    Drawer(
        "shapes_tests",
        "eng_calc",
        'Constructions, sections, tests, encoders, belts (D216). Params SI or [value, "unit"]. construct_points: '
        "kind polygon (sides, d_out, d_in or side), oval (a, b), ellipse (a, b), tangents (centre, r, point or "
        "centre2, r2), golden (a), spiral (r, pitch, turns), divide (point, point2, parts): points. "
        "plane_section: solid cone (d, h, d_top), cylinder or sphere, cut_height on the axis, cut_deg: curve, "
        'axes, true shape. fatigue_test: points [[stress, cycles], ...] with N, or staircase [[stress, "fail" or '
        '"run"], ...] with step; survival, confidence: stress allowed. encoder: pulses or bits or resolution, '
        "lead or wheel_d, gear_ratio, n_max, f_max, sample_time: step, frequency. flat_belt: P, n1, d1, d2, C, "
        "mu, pull_per_width or width, crossed: width, length, tensions. silent_chain: P, n1, z1, z2, pitch, C, "
        "pull_per_width: wheels, links, width. plastic_cutting: material (POM, PA, PE, PC, PEEK, PTFE...), "
        "process turning, milling, drilling, d, length: speed, feed, angles. cycloidal_teeth: m, z_wheel, "
        "z_pinion, rolling_share, pinion_thickness: sizes and points of the faces.",
        (
            "construct_points",
            "plane_section",
            "fatigue_test",
            "encoder",
            "flat_belt",
            "silent_chain",
            "plastic_cutting",
            "cycloidal_teeth",
        ),
        fields=("params",),
    ),
    Drawer(
        "optimization",
        "eng_calc",
        "Optimization and operations research (D129). Put the inputs in params. transportation: supply, demand, "
        "cost (rows x columns), maximize. assignment: cost matrix, maximize. Graphs: edges [[from, to, weight or "
        "capacity]], nodes are numbers or names. shortest_path: edges, source, target, directed (default true; "
        "negative weights by Bellman-Ford). max_flow: edges, source, sink (min cut too). min_spanning_tree: "
        "edges, maximize. knapsack: values, weights (integers), capacity, kind zero_one, bounded (counts) or "
        "unbounded. quadratic_program: Q, c, A_eq, b_eq, A_ub, b_ub (convex, KKT multipliers). critical_path: "
        "activities [{name, duration or optimistic, most_likely, pessimistic, after}]. General LP and MILP: "
        "math_numeric linprog. game_matrix: payoff of the row player, payoff_column when the game is not "
        "zero-sum, rows, columns: equilibria and mixed strategies. cutting_stock: pieces [[length, number], ...] "
        "with stock a length, or [[width, height, number], ...] with stock [width, height], kerf, price: bars or "
        "sheets needed, cutting patterns. pareto_front: options {name: [values]}, goals [min, max], weights: "
        "options that no other beats. buy_or_rent: price, residual, upkeep, rent, years, rate, inflation: cheaper"
        " choice.",
        (
            "transportation",
            "assignment",
            "shortest_path",
            "max_flow",
            "min_spanning_tree",
            "knapsack",
            "quadratic_program",
            "critical_path",
            "game_matrix",
            "cutting_stock",
            "pareto_front",
            "buy_or_rent",
        ),
        fields=("params",),
    ),
    Drawer(
        "finance",
        "eng_calc",
        "Finance and valuation (D130). Put the inputs in params; money in any currency, rates as "
        "decimals per year (0.05 = 5 %). loan_schedule: principal, rate, years, periods_per_year "
        "(12), method french, italian or bullet, fees (APR). bond: face, coupon_rate, years, "
        "frequency (2), yield_rate or price (duration, convexity). cost_of_capital: rf, beta or "
        "beta_unlevered, market_return or market_premium, equity, debt, cost_of_debt, tax_rate. "
        "black_scholes: spot, strike, time (years), rate, dividend_yield, kind call or put, "
        "volatility or price (implied volatility). depreciation: cost, salvage, life, method "
        "straight_line, declining_balance (factor) or sum_of_years. break_even: fixed_costs, "
        "price, variable_cost, target_profit, expected_units. investment_appraisal: cash_flows "
        "from period 0, rate, reinvestment_rate. rates_annuities: mode convert, real_rate, "
        "annuity or perpetuity. One-line pmt, npv, irr: math_eval."
        " portfolio_risk: weights or optimise least_risk or best_ratio, returns, volatilities, correlations or"
        " history, value, confidence, days: risk, value at risk. scenario_simulation: start, mean_return, "
        "volatility, years, contribution or withdrawal, target, inflation, seed: range of results. "
        "property_return: price, purchase_costs, works, yearly_rent, vacancy, yearly_costs, tax_rate, loan, "
        "loan_rate, loan_years, years, growth, income; comparables [[price, m2, factor], ...]. company_value:"
        " cash_flows, wacc, terminal_growth or exit_multiple with last_ebitda, net_debt, shares; or receipts,"
        " payments, cash_start.",
        (
            "loan_schedule",
            "bond",
            "cost_of_capital",
            "black_scholes",
            "depreciation",
            "break_even",
            "investment_appraisal",
            "rates_annuities",
            "portfolio_risk",
            "scenario_simulation",
            "property_return",
            "company_value",
        ),
        fields=("params",),
    ),
    Drawer(
        "vehicle_energy",
        "eng_calc",
        'Vehicles, batteries and renewable energy (D131). Put the inputs in params, SI or [value, "unit"]. '
        "road_load: mass, cd, frontal_area, crr, grade (rise/run), speed, acceleration, rotational_mass_factor, "
        "or power (top speed). ev_range: battery_energy, usable_fraction, mass, cd, frontal_area, speed, "
        "drivetrain_efficiency, auxiliary_power, or consumption (J/m). battery_pack: cell_voltage, cell_capacity "
        "(Ah), series, parallel, cell_mass, cell_resistance, c_rate or current, peukert. solar_pv: mode "
        "sun_position (latitude, day_of_year, solar_time), module (p_stc, gamma, noct, irradiance, ambient), "
        "daily_energy. wind_turbine: diameter, wind_speed, cp (<= 16/27), rpm, weibull_k and weibull_c, altitude."
        " gear_motor: stall_torque, no_load_speed, ratio, efficiency, load_torque, or motor_inertia and "
        "load_inertia. energy_storage: kind flywheel, pumped_hydro, capacitor, compressed_air. charging: energy, "
        "power, efficiency, soc_start, soc_end, price per kWh. drive_cycle: speeds (m/s) every step s, mass, cd, "
        "frontal_area, crr, efficiency, regeneration, auxiliary_power, battery_energy: consumption and range. "
        "vehicle_braking: speed, mu, wheelbase, cg_height, front_share, brake_front_share, mass, disc_mass, "
        "reaction_time, grade. vehicle_cornering: radius, mu, speed, track, cg_height, bank_deg, wheelbase, "
        "stiffness_front, stiffness_rear, mass. gear_ratios: torque_curve [[rpm, N m]], ratios (or gears, first, "
        "last), final, primary, wheel_radius, mass, cd_area, grade, clutch: speed in each gear, change points.",
        (
            "road_load",
            "ev_range",
            "battery_pack",
            "solar_pv",
            "wind_turbine",
            "gear_motor",
            "energy_storage",
            "charging",
            "drive_cycle",
            "vehicle_braking",
            "vehicle_cornering",
            "gear_ratios",
        ),
        fields=("params",),
    ),
    Drawer(
        "information_codes",
        "eng_calc",
        "Information theory, codes and radio links (D132). Put the inputs in params. entropy: probabilities (or "
        "counts), q (KL divergence), joint (mutual information), or text. huffman: probabilities with symbols, or"
        ' text. hamming_code: data (bits "1011") to encode, or received with data_bits to decode; extended for '
        "SECDED. crc: preset (crc-8, crc-16/modbus, crc-16/ibm-3740, crc-32, crc-32c ...) or width, poly, init, "
        "refin, refout, xorout; data as text or hex. checksum: method luhn, isbn13, isbn10 (number as a string), "
        "internet, adler32, fletcher16, xor8, sum8 (text or hex). channel_capacity: kind awgn (bandwidth, snr_db,"
        " bit_rate), bsc, erasure. link_budget: frequency, distance, tx_power_dbm, gains in dBi, losses_db, "
        "bandwidth, noise_figure_db, sensitivity_dbm or required_snr_db; indoors walls [[number, dB]], floors, "
        "indoor_n. modulation_ber: modulation bpsk, qpsk, psk, qam, fsk_coherent, fsk_noncoherent, order, ebn0_db"
        " or target_ber. raid_storage: level 0, 1, 5, 6, 10, 50, 60, z1, z2, z3, disks, disk_size, disk_iops, "
        'read_share, afr, rebuild_rate: space, speed, risk. ip_subnet: network "192.0.2.0/24", split, hosts [100,'
        " 50, 10], address. network_delay: bandwidth, distance or rtt, size, window, loss: delay, throughput, "
        'transfer time. boolean_logic: expression "A AND (B OR NOT C)", or variables with minterms and dont_care;'
        " equals: truth table, simplest form, equivalence.",
        (
            "entropy",
            "huffman",
            "hamming_code",
            "crc",
            "checksum",
            "channel_capacity",
            "link_budget",
            "modulation_ber",
            "raid_storage",
            "ip_subnet",
            "network_delay",
            "boolean_logic",
        ),
        fields=("params",),
    ),
    Drawer(
        "cryptography_study",
        "eng_calc",
        "Cryptography for study, NOT for real keys (D133): textbook algorithms without padding or "
        "secure randomness. Put the inputs in params; big integers as digit strings. "
        "rsa_textbook: p, q (primes), e (65537), message, ciphertext or signature. "
        "diffie_hellman: p, g, a, b. elgamal: p, g, x, then k with message (encrypt) or "
        "hash_value (sign), c1 and c2 (decrypt), hash_value with r and s (verify). "
        "elliptic_curve: p, a, b, point [x, y], point2, scalar, count_points (p <= 200003). "
        "classical_cipher: cipher caesar, rot13, atbash, affine (a, b), vigenere (key), "
        "rail_fence (rails); text, decrypt. cryptanalysis: text, key_length, max_key_length. "
        "hash_digest: algorithm (sha256 ...), text or hex, hmac_key. key_strength: key_bits or "
        "charset_size and length, guesses_per_second, hash_bits, messages.",
        (
            "rsa_textbook",
            "diffie_hellman",
            "elgamal",
            "elliptic_curve",
            "classical_cipher",
            "cryptanalysis",
            "hash_digest",
            "key_strength",
        ),
        fields=("params",),
    ),
    Drawer(
        "printer_motion",
        "eng_calc",
        "Motion of 3D printers and CNC firmware, formulas of Marlin 2.1 (D134). Put the inputs in params; mm, "
        "mm/s and mm/s^2 as in the firmware. steps_per_mm: drive belt (belt_pitch, pulley_teeth), leadscrew "
        "(lead), extruder (drive_diameter, gear_ratio), calibrate (current_steps, requested, measured); "
        "motor_steps 200, microsteps 16. trapezoid_move: distance, feedrate, acceleration, v_start, v_end. "
        "junction_speed: angle_deg or direction_in and direction_out, acceleration, junction_deviation or jerk. "
        "input_shaper: shaper zv, zvd, mzv, ei; frequency (ringing), damping, test_frequency. linear_advance: k, "
        "print_speed, line_width, layer_height, filament_diameter, acceleration, e_steps_per_mm, e_jerk. "
        "delta_kinematics: radius, diagonal_rod, position or carriages. corexy: x, y or a, b; feed_x, feed_y, "
        "steps_per_mm. extrusion_flow: print_speed, line_width, layer_height, filament_diameter, max_flow, "
        "steps_per_mm, e_steps_per_mm, max_step_rate, length. SI units or [value, unit] from here. hotend_power: "
        "material, flow or print_speed with line_width and layer_height, melt_length: heater and largest flow. "
        "heated_bed: width, length, T_bed, mass, power or time, voltage, thickness with supports_span (growth, "
        "sag). extruder_push: flow, nozzle_d, K, n, motor_torque, ratio, gear_d: pressure in the nozzle, push of "
        "the extruder, largest flow. print_job: volume, area, height, layer_height, line_width, walls, infill, "
        "speed, acceleration, max_flow, price: time, mass, filament, cost.",
        (
            "steps_per_mm",
            "trapezoid_move",
            "junction_speed",
            "input_shaper",
            "linear_advance",
            "delta_kinematics",
            "corexy",
            "extrusion_flow",
            "hotend_power",
            "heated_bed",
            "extruder_push",
            "print_job",
        ),
        fields=("params",),
    ),
    Drawer(
        "printed_parts",
        "eng_calc",
        "Design of parts for filament 3D printing, for any CAD program (D179). Put the inputs in params, lengths as "
        '[value, "mm"]; material PLA, PETG, ABS, ASA, PC or custom (E, strength, strength_z). print_wall: nozzle, layer_height, '
        "thickness, use: perimeters and wall. print_hole: d, fit press, snug, sliding, free, print_in_place, hole_error "
        "(measured), axis: hole to draw. print_screw: size, method self_tapping, insert, nut, through, force: hole, boss, "
        "pull-out, torque. print_thread: size, print: printed screw. snap_arm: length, thickness, undercut (one may be "
        "missing), width, arms, use: snap hook, strain and forces. snap_ring: d, wall, undercut: round lid. print_strength: "
        "force, arm, b, h or d, wall, infill, layers along or across, load_type short, sustained, cyclic, temperature: stress, "
        "largest force. print_orientation: sigma_x to tau_xz: which side up. print_press_fit: d, D_o, L, interference: shaft in "
        "a printed hub. print_size: size, shrinkage or drawn and measured, T_min, T_max: scale, slots. print_overhang: "
        "angle_deg, bridge: supports. living_hinge: thickness, length, angle_deg.",
        (
            "print_wall",
            "print_hole",
            "print_screw",
            "print_thread",
            "snap_arm",
            "snap_ring",
            "print_strength",
            "print_orientation",
            "print_press_fit",
            "print_size",
            "print_overhang",
            "living_hinge",
        ),
        fields=("params",),
    ),
    Drawer(
        "electrical_installations",
        "eng_calc",
        "Cables and protection of low-voltage installations, IEC 60364 and IEC 60909 (D135). Put the inputs in "
        'params, SI or [value, "unit"]; sections in mm^2. voltage_drop: system three_phase or single_phase, '
        "voltage, current, length, section, material, cos_phi, limit_percent (smallest section). short_circuit: "
        "voltage, network_power, transformer_power, transformer_uk (%), transformer_losses, length, section, "
        "pe_section, fault_time, insulation. overload_protection: design_current, rated_current, tabulated_iz "
        "(from the ampacity table, not included), ambient, insulation, grouping_factor. earth_electrode: "
        "electrode rod, hemisphere or plate, resistivity (ohm m), length, diameter, count, spacing, rcd_current. "
        "disconnection_tn: voltage, rated_current, curve B, C or D, length, section, pe_section, "
        "source_impedance. cable_losses: current, length, section, temperature, hours, price. cable_ampacity: "
        "section (mm2) or current with breaker, method A1 to E, insulation pvc or xlpe, conductors 2 or 3, "
        "ambient, circuits: current a copper cable carries, smallest section. breaker_selectivity: upstream and "
        "downstream {In, curve or Im, delay, I2t, Icu, Is}, fault_current: which breaker opens. "
        "transformer_sizing: S or load, V1, V2, uk, P_cu, P_0, cos_phi: losses, voltage drop, inrush, short "
        "circuit of a real transformer. pv_dc_side: Isc, strings, fuse_max, V_oc_cold, length, I_mp, V_mp: string"
        " fuses, cable, switch of solar panels. insulation_distance: voltage, mains_voltage, "
        "overvoltage_category, pollution, material_group, insulation basic or reinforced: creepage, clearance, "
        "tracks. mains_filter: frequency, noise_cm, noise_dm, limit, margin, L_cm, L_dm: Cx, Cy, leakage, "
        "discharge resistor.",
        (
            "voltage_drop",
            "short_circuit",
            "overload_protection",
            "earth_electrode",
            "disconnection_tn",
            "cable_losses",
            "cable_ampacity",
            "breaker_selectivity",
            "transformer_sizing",
            "pv_dc_side",
            "mains_filter",
            "insulation_distance",
        ),
        fields=("params",),
    ),
    Drawer(
        "electrical_loads",
        "eng_calc",
        "Loads, light and generation of an electrical installation (D135, D182). Put the inputs in params, SI or "
        '[value, "unit"]. demand_current: loads [{name, power, number, cos_phi, use, efficiency}], voltage, '
        "phases, diversity: current and breaker. power_factor_correction: power, cos_phi, target_cos_phi, "
        "voltage, frequency, connection delta, star or single_phase, short_circuit_power. motor_starting: power, "
        "voltage, current_ratio, method direct, star_delta, autotransformer or soft_starter, source_impedance, "
        "inertia. lighting_lumen: illuminance, room_length, room_width, mounting_height, lumens_per_luminaire, "
        "utilisation_factor, maintenance_factor. lightning_risk: length, width, height, ground_flash_density, "
        "location_factor, tolerable_frequency. pv_string: Voc, Vmp, Isc, beta_voc, tolerance (of the data sheet, "
        "0.03), T_min, T_max, V_max, V_mppt_min, V_mppt_max, V_start, I_max, mppt_count, mppt_power, "
        "module_power: modules in series and in parallel. power_budget: loads [{name, power or current, voltage, "
        "duty, peak, length}], voltage, margin: power supply, fuses and wires of a machine. engine_starting: kind"
        " ignition (L, R, voltage, dwell or I_max, gap, p, T, n) or starter (displacement, n, R_battery): coil, "
        "spark, cranking current. enclosure_cooling: power, height, width, depth, place, T_out, T_in: closed box,"
        " fan or cooling unit. inverter_drive: power, voltage, altitude, ambient, inertia, n1, stop_time, "
        "cycle_time, I_chopper, cable_length: drive size, braking resistor. harmonic_currents: current, spectrum "
        "{order: percent} or load, S_short_circuit, Q_capacitor: distortion, neutral, cable and transformer "
        "derating. genset_sizing: loads (VA), motor_power, motor_method, altitude, ambient, dip_limit, S: "
        "generator for loads and a starting motor.",
        (
            "demand_current",
            "power_factor_correction",
            "motor_starting",
            "lighting_lumen",
            "lightning_risk",
            "pv_string",
            "power_budget",
            "engine_starting",
            "enclosure_cooling",
            "inverter_drive",
            "harmonic_currents",
            "genset_sizing",
        ),
        fields=("params",),
    ),
    Drawer(
        "acoustics_building",
        "eng_calc",
        "Room and building acoustics and building physics (D136). Put the inputs in params, SI or [value, "
        '"unit"]; levels in dB, temperatures in C. reverberation_time: volume, surfaces [[area, alpha], ...], '
        "air_absorption, sound_power_level with distance and directivity. sound_insulation: surface_mass with "
        "frequency (mass law) or mass_2 and cavity (double wall), thickness, youngs_modulus, density "
        "(coincidence), elements [[area, R dB], ...] with partition_area, receiving_volume, receiving_t. "
        "noise_levels: mode a_weighting (band_levels, bands), leq (segments [[dB, hours], ...]), free_field "
        "(sound_power_level, distance, source point, point_on_ground or line), barrier (path_difference, "
        "frequency). room_modes: length, width, height, max_frequency, reverberation. resonant_absorber: kind "
        "helmholtz (neck_radius, neck_length, cavity_volume), panel (panel_mass, air_gap) or perforated. u_value:"
        " layers [[thickness m, lambda], ...], heat_flow, inside, outside, area. glaser_condensation: layers "
        "[[thickness, lambda, mu], ...] inside to outside, inside, outside, inside_rh, outside_rh. "
        "building_heat_load: elements [[area, U]], bridges [[length, psi]], air_changes, volume, inside, outside,"
        " degree_days; ground {area, perimeter, R}, recovery. roof_geometry: kind gable, hip or shed, length, "
        "width, pitch_deg, overhang, per_m2, gauge, rain, downpipes. floor_heating: area, heat, pitch, d, cover, "
        "R_cover, dT: water temperature, loops, flow, pressure drop. greenhouse_heat: floor, cover_area, volume, "
        "cover, inside, outside, solar, dT_max: heating and ventilation. duct_network: sections [{id, after, D, "
        "L, K, Q, dp}], outlet: fan, dampers, throw.",
        (
            "reverberation_time",
            "sound_insulation",
            "noise_levels",
            "room_modes",
            "resonant_absorber",
            "u_value",
            "glaser_condensation",
            "building_heat_load",
            "roof_geometry",
            "floor_heating",
            "greenhouse_heat",
            "duct_network",
        ),
        fields=("params",),
    ),
    Drawer(
        "materials",
        "eng_calc",
        'Materials (D137). Put the inputs in params, SI or [value, "unit"]; stress intensities in Pa m^0.5 and '
        "temperatures in K as plain numbers. composite_ply: fibre_modulus, matrix_modulus, fibre_poisson, "
        "matrix_poisson, fibre_fraction or weight_fraction with densities; sigma_1, sigma_2, tau_12 with "
        "strength_xt, strength_xc, strength_yt, strength_yc, strength_s for Tsai-Hill and Tsai-Wu. laminate_clt: "
        "e1, e2, g12, nu12, plies [[angle deg, thickness m], ...] bottom to top, forces [Nx, Ny, Nxy], moments "
        "[Mx, My, Mxy], strengths. fracture_mechanics: stress, crack_length, geometry infinite, center_finite, "
        "edge_finite, edge_semi_infinite or penny, width, geometry_factor, fracture_toughness, yield_strength, "
        "youngs_modulus. crack_growth: paris_c, paris_m (dK in MPa m^0.5), stress_range, initial_crack, "
        "final_crack or fracture_toughness with max_stress, geometry. creep: mode larson_miller (two of "
        "temperature, rupture_time in h, lmp) or norton (coefficient, exponent, activation_energy, stress, "
        "temperature). strain_life: youngs_modulus, fatigue_strength_coefficient and exponent, "
        "fatigue_ductility_coefficient and exponent, strain_amplitude, mean_stress, correction none, morrow or "
        "swt, cyclic_k, cyclic_n, stress_concentration with nominal_amplitude (Neuber). rainflow_count: series, "
        "sn_exponent, sn_reference [S, N]. solid_diffusion: diffusivity or d0 with activation_energy and "
        "temperature, surface_concentration, initial_concentration, time, depth, target_concentration. "
        "hydrogen_service: p, T, thickness (300-series steel), Rm, HRC, cycles: permeation of hydrogen, choice of"
        " the steel. solid_fem: shapes (box, cylinder, cut), fixed, loads, E, E_z, strength, strength_z, detail: "
        "stress, layers, movement, safety. print_material: id of a filament, or family, maker, fibre, "
        "temperature, strength_min, conductive, no_enclosure, sort: data sheets of 116 filaments. "
        "slotted_profile: profile (45x45L) or maker, slot, with length, F, q, support, axis, deflection_max, "
        "pull: the lightest that holds; I, W, mass, deflection, slot force.",
        (
            "composite_ply",
            "laminate_clt",
            "fracture_mechanics",
            "crack_growth",
            "creep",
            "strain_life",
            "rainflow_count",
            "solid_diffusion",
            "hydrogen_service",
            "solid_fem",
            "print_material",
            "slotted_profile",
        ),
        fields=("params",),
    ),
    Drawer(
        "nuclear_radiation",
        "eng_calc",
        "Reactor physics and radiation protection (D138). Put the inputs in params, SI or [value, "
        '"unit"] (energies [1.25, "MeV"], activities [1, "GBq"]). reactor_criticality: eta, '
        "thermal_utilisation, resonance_escape, fast_fission or k_infinity, diffusion_length, "
        "fermi_age, geometry sphere, cylinder, slab or cube, size, height, beta. "
        "reactor_kinetics: groups [[beta_i, lambda_i], ...], generation_time, reactivity or "
        "reactivity_dollars, times. decay_heat: power, operating_time, cooling_time. "
        "photon_shielding: layers [[mu 1/m, thickness m], ...], buildup none, linear or taylor "
        "with taylor [A, a1, a2], transmission (target), intensity. gamma_dose: source point, "
        "line (length, offset) or disk (radius), activity, yield, distance, energy with mu_en_rho "
        "or gamma_constant, shield_transmission, exposure_time, half_life. dose_weighting: "
        'absorbed [[radiation, Gy], ["neutron", Gy, MeV]], organ_doses {tissue: Sv}, intake with '
        "dose_coefficient. neutron_moderation: mass_number, initial_energy, final_energy, "
        "density, molar_mass, sigma_s, sigma_a, sigma_f (barn), flux. counting_statistics: "
        "gross_counts, gross_time, background_counts, background_time, efficiency, measured_rate, "
        "dead_time, model. Decay, activity and nuclide data stay in nuclear_physics.",
        (
            "reactor_criticality",
            "reactor_kinetics",
            "decay_heat",
            "photon_shielding",
            "gamma_dose",
            "dose_weighting",
            "neutron_moderation",
            "counting_statistics",
        ),
        fields=("params",),
    ),
    Drawer(
        "llm_inference",
        "eng_calc",
        "Memory and speed of language models at inference (D143). Put the inputs in params; sizes, rates and "
        'computing speeds with their unit: [24, "GiB"], [346, "GB/s"], [11.8, "TFLOPS"] (GB is 1e9 bytes, GiB is '
        "2^30). llm_memory: weight_bytes, or parameters (35e9) with bits_per_weight; kv_layers, kv_heads "
        "(key/value heads), head_dim, kv_bits (16), context, sequences, state_bytes (a sequence), overhead and "
        "available (a card), cards. llm_decode_speed (upper bound): bytes_read for a step (weights used), kv_read"
        " (a sequence), bandwidth and compute of one card, flops_per_token, sequences, cards, split tensor (cards"
        " together) or layer (in turn), efficiency, fixed_time, measured_speed. llm_prefill_time: prompt, cached,"
        " chunk, flops_per_token, compute, bytes_read, bandwidth, efficiency, fixed_time. llm_request_time: "
        "prompt, cached, output, read_speed, write_speed (tokens/s), wait. llm_conversation: turns, first_prompt,"
        " added and output a turn, read_speed, write_speed, context_limit. speculative_decoding: drafts a round, "
        "acceptance or accepted with rounds, cost_ratio, operations_ratio, base_speed, max_drafts. "
        "moe_expert_reads: experts, used, layers, tokens, expert_bytes, bandwidth, cards. llm_serving_queue: "
        "arrival_rate (1/s), service_time, slots, wait_limit, cv (scatter of the service time), room (requests "
        "that fit: the others are refused).",
        (
            "llm_memory",
            "llm_decode_speed",
            "llm_prefill_time",
            "llm_request_time",
            "llm_conversation",
            "speculative_decoding",
            "moe_expert_reads",
            "llm_serving_queue",
        ),
        fields=("params",),
    ),
    Drawer(
        "computer_hardware",
        "eng_calc",
        "Speeds of memory, processors, links and disks, power and cost of a computer (D144). Put the inputs in "
        'params, with units: [2400, "MT/s"], [8, "GT/s"], [100, "MHz"], [80, "ns"], [36, "GB"], [12, "GB/s"]. '
        "memory_bandwidth (DDR, GDDR, HBM, front-side bus): transfer_rate, or clock with transfers_per_clock (2);"
        " bus_width in bits of one channel (64), channels, efficiency, cas_latency (cycles), burst_length, size, "
        "measured. clock_multiplier: base_clock (BCLK), multiplier or clock, offset, new_base_clock. compute_peak"
        " (CPU or GPU, roofline): cores, sockets, clock, operations_per_cycle or vector_bits with data_bits, "
        "vector_units, operations_per_lane (2: fused multiply-add); bandwidth, intensity (operations/B), "
        "measured. cache_access_time: hit_cycles and miss_rates (lists, a value a level), clock, memory_latency. "
        "io_rate (disk or memory): block_size, latency, in_flight (queue depth), bandwidth_limit, target, size; "
        "database: rows, row_size, key_size, indexes, queries, cache_hit. pcie_link: generation 1-7, lanes, "
        "payload_bytes (256), overhead_bytes (24), efficiency, latency, size, measured. serial_link (NVLink, "
        "SATA, Ethernet): lane_rate, lanes, links, line_code none, 8b/10b, 64b/66b, 128b/130b or 242b/256b, "
        "payload_bytes, overhead_bytes, efficiency, latency, size. data_path (disk to card): size, bandwidths "
        "(list, in order), chunk, latency. mixed_memory_speed (part on the card, part in RAM): sizes, bandwidths "
        "(lists), together no or yes. chip_power_scaling: power, static_power, clock, new_clock, voltage, "
        "new_voltage, clock_bound (0-1). compute_cost: power, idle_power, speed (units/s, as tokens/s), "
        "utilisation (0-1), pue, energy_price (a kWh), hardware_price, life_years, amount (1e6), compare_price. "
        "power_supply_load: loads (list, W), rating, supply_efficiency, peak_factor, mains_voltage, power_factor,"
        " air_rise (K).",
        (
            "memory_bandwidth",
            "clock_multiplier",
            "compute_peak",
            "cache_access_time",
            "io_rate",
            "pcie_link",
            "serial_link",
            "data_path",
            "mixed_memory_speed",
            "chip_power_scaling",
            "compute_cost",
            "power_supply_load",
        ),
        fields=("params",),
    ),
    Drawer(
        "quantization",
        "eng_calc",
        "Number formats and quantization of neural networks (D145). Put the inputs in params. float_format: format fp64, "
        "fp32, fp16, bf16, fp8_e5m2, fp8_e4m3, fp6_e3m2, fp6_e2m3 or fp4_e2m1, or exponent_bits and mantissa_bits with "
        "special (ieee, one_nan, none); value: its nearest number, error and bits. quantize_values: values (list), bits, "
        "mode symmetric (GGUF Q8_0), zero_point (uint8), min_max (Q4_1) or signed_max (Q4_0), group_size, scale_format "
        "exact or fp16. codebook_quantize: values, code nf4, fp4_e2m1, ternary or levels (with levels, a list), scale, "
        "group_size. quantized_size: parameters (a number or a list), types (GGUF, as Q4_K, or a list), or bits with "
        "group_size, scale_bits, zero_bits, super_group, super_bits (double quantization); reference_bits (16), "
        "target_size. quantization_noise: bits or levels, distribution gaussian, laplace, uniform or sine, std, clip (the "
        "best one if missing). requantize_multiplier: input_scale, weight_scale, output_scale, accumulators, zero_point, "
        "low, high. dot_product_width (overflow of integer kernels): terms, bits_a, bits_b, kind_a and kind_b signed, "
        "symmetric or unsigned, accumulator_bits. gptq_row: weights, inputs (samples, a list of rows), bits, scale, "
        "damping (0.01). smoothquant_scales: activation_max, weight_max (a value a channel), alpha (0.5). "
        "sparse_storage (pruning): rows, columns, sparsity (0-1), value_bits, pointer_bits.",
        (
            "float_format",
            "quantize_values",
            "codebook_quantize",
            "quantized_size",
            "quantization_noise",
            "requantize_multiplier",
            "dot_product_width",
            "gptq_row",
            "smoothquant_scales",
            "sparse_storage",
        ),
        fields=("params",),
    ),
    Drawer(
        "multi_gpu",
        "eng_calc",
        'Several cards or computers working together (D146). Put the inputs in params, with units: [36, "GB"], [12, '
        '"GB/s"], [5, "us"]; bandwidths of one direction. parallel_speedup: cards, serial_fraction (0-1) or '
        "measured_speedup (gives the serial part), law amdahl or gustafson, overhead (part of the time of one card). "
        "collective_time: collective all_reduce, all_gather, reduce_scatter, broadcast or all_to_all, size (the whole"
        " result), cards, bandwidth, latency, reduce_rate, algorithm best, ring, recursive_doubling, "
        "halving_doubling, tree, scatter_ring or pairwise. tensor_parallel: step_time on one card, layers, exchanges "
        "a layer (2), exchange_bytes, cards, bandwidth, latency, serial_fraction, overlap (0-1). pipeline_parallel: "
        "stage_times (list), batches, transfer_time. split_layers (best run of layers for each card): layer_sizes, "
        "memories, speeds, layer_times (lists). proportional_split (one tensor over unequal cards): size, speeds "
        "(list of data rates), memories. expert_balance (mixture of experts, whole experts on cards): experts, used, "
        "cards, expert_bytes, layers, bandwidth. split_serving (cards that read, cards that write): arrival_rate "
        "(1/s), prompt, output, read_speed and write_speed (tokens/s of a card), utilisation (0.8), "
        "kv_bytes_per_token, bandwidth.",
        (
            "parallel_speedup",
            "collective_time",
            "tensor_parallel",
            "pipeline_parallel",
            "split_layers",
            "proportional_split",
            "expert_balance",
            "split_serving",
        ),
        fields=("params",),
    ),
    Drawer(
        "model_architecture",
        "eng_calc",
        "Architecture of language models (D147). Put the inputs in params. transformer_parameters and "
        "transformer_operations take the numbers of a config file: hidden, layers, heads, kv_heads, head_dim, ffn, "
        "vocabulary, ffn_type gated (SwiGLU) or plain, norm rms or layer, bias, qk_norm and tied (yes or no), "
        "positions (learned), experts, experts_used, expert_ffn, shared_experts, dense_layers, attention standard or "
        "latent (with kv_rank, rope_dim, query_rank); operations also context (all the tokens) and tokens (computed "
        "now). kv_cache_elements: layers, heads, kv_heads, head_dim, or kv_rank and rope_dim; context, window, "
        "window_layers, bits. rope_frequencies: dim, base (10000), scaling none, linear, ntk, yarn or llama3, factor,"
        " original_context, beta_fast, beta_slow, low_factor, high_factor, position. attention_scores: queries, keys,"
        " values (rows), causal yes or no, window, slope, scale. alibi_slopes: heads, distance. normalize_vector: "
        "values, kind rms, layer, group or l2, epsilon, gain, shift, groups. moe_routing: logits (a row a token), "
        "used (2), normalize, capacity_factor. ssm_scan (Mamba, diagonal): a, b, c (lists), d, step, inputs, state, "
        "discretization zoh or euler_b. image_patches: height, width, patch, merge, channels, hidden, frames, "
        "frame_patch, class_tokens, max_tokens.",
        (
            "transformer_parameters",
            "transformer_operations",
            "kv_cache_elements",
            "rope_frequencies",
            "attention_scores",
            "alibi_slopes",
            "normalize_vector",
            "moe_routing",
            "ssm_scan",
            "image_patches",
        ),
        fields=("params",),
    ),
    Drawer(
        "tokenizers",
        "eng_calc",
        "Tokenizers and context of language models (D148). Put the inputs in params. bpe_train: words with their "
        'counts {"hug": 10, "pug": 5}, or text; merges (how many, 10), unit character or byte, end_of_word (as </w>),'
        ' min_count. bpe_encode: text, merges (list of pairs in order: ["u g", "h ug"]), unit, end_of_word. '
        "wordpiece_train: words or text, merges, prefix (##). wordpiece_encode: text, vocabulary (list), prefix, "
        'unknown ([UNK]). unigram_encode (best cut by Viterbi): text, counts {"h": 15, "ug": 20} or '
        "log_probabilities. utf8_bytes: text, or hex. token_statistics (entropy): tokens (list) or counts, "
        "characters. vocabulary_growth: Zipf with vocabulary, exponent (1), top (coverage of the first ones), rank, "
        "total; Heaps with k and beta, or sizes and different (lists) to fit them. chunk_plan: tokens, chunk, "
        "overlap, minimum (new tokens of the last chunk), bytes_per_chunk. token_budget: tokens, or characters with "
        "characters_per_token, or words with tokens_per_word; context, system, output, input_price and output_price "
        "(a million tokens), cached, cached_price, requests.",
        (
            "bpe_train",
            "bpe_encode",
            "wordpiece_train",
            "wordpiece_encode",
            "unigram_encode",
            "utf8_bytes",
            "token_statistics",
            "vocabulary_growth",
            "chunk_plan",
            "token_budget",
        ),
        fields=("params",),
    ),
    Drawer(
        "sampling_quality",
        "eng_calc",
        "How a language model chooses the next token, and how good the answers are (D149). Put the inputs in params. "
        "sampling_distribution: logits or probabilities (list), tokens (names), temperature, top_k, top_p, min_p, "
        "typical_p, order temperature_first or temperature_last (llama.cpp), previous (times each token appeared) "
        "with repetition_penalty, presence_penalty, frequency_penalty. perplexity: log_probabilities, probabilities "
        "or loss, base e, 2 or 10, tokens, characters. distribution_distance (KL, Jensen-Shannon): p and q, or "
        "p_logits and q_logits. beam_search: start, transitions (a row a token), length, beams (2), length_penalty, "
        "end. calibration: confidences, correct (1 or 0), bins (10). compare_models (are two scores really different;"
        " McNemar): a and b (1 or 0 for the same questions), or both, only_a, only_b, neither; confidence (0.95). "
        "arena_rating (Elo): rating_a, rating_b, score, k_factor, or wins (table), names, mean_rating. text_overlap "
        "(BLEU, ROUGE, edit distance): candidate, references, unit word or character, case keep or ignore, max_n (4)."
        " pass_at_k: samples, correct, k, or probability. judge_agreement (kappa): table, or a and b (labels), "
        "weights none, linear or quadratic.",
        (
            "sampling_distribution",
            "perplexity",
            "distribution_distance",
            "beam_search",
            "calibration",
            "compare_models",
            "arena_rating",
            "text_overlap",
            "pass_at_k",
            "judge_agreement",
        ),
        fields=("params",),
    ),
    Drawer(
        "model_training",
        "eng_calc",
        "Training of neural networks (D150). Put the inputs in params. optimizer_step: parameters (list), gradients "
        "(a list, or a list of steps), optimizer sgd, adam, adamw or lion, learning_rate, momentum, nesterov, beta1, "
        "beta2, epsilon, weight_decay, max_norm (clipping). learning_rate_schedule: kind cosine, linear, constant, "
        "step, exponential, inverse_sqrt or polynomial, peak, minimum, warmup, total, every, factor, power, steps "
        "(list). training_run: examples, tokens_per_example, batch, accumulation, cards, epochs, parameters or "
        'operations_per_token, compute ([50, "TFLOPS"]), efficiency, card_power, energy_price, card_price_per_hour, '
        "reference_batch, reference_rate, scaling linear or sqrt. training_memory: parameters, trainable, "
        "weight_bits, gradient_bits, master_bits, state_bits, states, layers, hidden, heads, sequence, batch, "
        "activation_bits, checkpointing none, selective or full, cards, zero_stage (0-3), available. scaling_law "
        "(Chinchilla): two of parameters, tokens, operations, or operations alone; e, a, b, alpha, beta. lora_size: "
        "shapes [[inputs, outputs], ...], copies, rank, alpha, rank_scaling, parameters, bits. distillation_loss: "
        "teacher_logits, student_logits, temperature, label, soft_weight. preference_loss (DPO): chosen, rejected, "
        "reference_chosen, reference_rejected (log-probabilities), beta, label_smoothing. advantages: rewards, values"
        " (GAE) or none (GRPO), gamma, lam, kind gae or group, final_value. ppo_loss: new, old, advantages, clip, "
        "normalize. model_merge: models (rows), weights, method average, slerp (t) or task (base). "
        "checkpoint_interval: save_time, failure_time (of a machine), machines, restart_time, interval, work_time.",
        (
            "optimizer_step",
            "learning_rate_schedule",
            "training_run",
            "training_memory",
            "scaling_law",
            "lora_size",
            "distillation_loss",
            "preference_loss",
            "advantages",
            "ppo_loss",
            "model_merge",
            "checkpoint_interval",
        ),
        fields=("params",),
    ),
    Drawer(
        "retrieval",
        "eng_calc",
        "Embeddings and search in documents, for retrieval-augmented generation (D151). Put the inputs in params. "
        "vector_similarity: query, vectors (rows), metric cosine, dot or euclidean, dimensions (use only the first "
        "ones, Matryoshka), top (10), names. mmr_select (relevant but different): query, vectors, count (5), balance "
        "(0.5), names. bm25_scores: query and documents (texts), method bm25 or tf_idf, k1 (1.2), b (0.75), names, "
        'top. rank_fusion: rankings (lists of items, RRF) with k (60), or scores [{"item": score}, ...]; weights. '
        'retrieval_metrics: rankings (one list, or one a query), relevant (right items, or {"item": grade}), k (10), '
        "gain exponential or linear. index_size: vectors, dimensions, kind flat, half, int8, binary, ivf, hnsw, pq or"
        " ivf_pq, links (32), parts, code_bits (8), lists, id_bytes, text_bytes. search_cost: vectors, dimensions, "
        "bytes_per_value (4), bandwidth, queries, lists with probes (IVF), or links with search_width (HNSW). "
        "product_quantization: vectors, codebooks (for each part its centres), query. maxsim_score (ColBERT): query, "
        "document (rows, one a token), normalize yes or no. contrastive_loss (InfoNCE): queries and documents (rows),"
        " or similarities, temperature (0.05), symmetric yes or no.",
        (
            "vector_similarity",
            "mmr_select",
            "bm25_scores",
            "rank_fusion",
            "retrieval_metrics",
            "index_size",
            "search_cost",
            "product_quantization",
            "maxsim_score",
            "contrastive_loss",
        ),
        fields=("params",),
    ),
    Drawer(
        "neural_networks",
        "eng_calc",
        "Basic and generative neural networks (D152). Put the inputs in params. activation_value: x (a number or a "
        "list), function linear, relu, leaky_relu, elu, gelu, gelu_tanh, silu, sigmoid, tanh, softplus or mish, "
        'slope. network_pass (forward and backpropagation): input, layers [{"weights": rows, "bias": list, '
        '"activation": "relu"}, ...], target, loss squared, cross_entropy or binary (outputs are logits), '
        "learning_rate. weight_init: inputs, outputs, kernel, groups, method he, xavier or lecun, function, slope, "
        'layers. convolution_stack: size (1 to 3 sides), channels, layers [{"kernel": 3, "stride": 2, "padding": 1, '
        '"dilation": 1, "groups": 1, "channels": 64, "bias": "yes", "kind": "conv"}, ...] (kind conv, pool or '
        "transposed, with output_padding). convolve_2d: image, kernel (rows), or pool max or mean with pool_size; "
        "stride, padding, dilation. recurrent_cell: kind lstm, gru or rnn, inputs (rows), input_weights, "
        "hidden_weights, bias, hidden, cell; or for the parameters input_size, hidden_size, layers, both_ways. "
        "classification_scores: table (rows true, columns predicted), or truth and predicted; beta. roc_curve: "
        "scores, labels (1 or 0), threshold. diffusion_schedule: kind linear, scaled_linear, cosine or flow, steps, "
        "beta_start, beta_end, at (steps), shift. diffusion_step: sample, prediction, predicts noise, clean or "
        "velocity, alpha_bar, alpha_bar_next, eta (0 DDIM, 1 DDPM), noise, unconditional with guidance; or method "
        "flow with sigma, sigma_next. vae_loss: mean, log_variance, input, output, reconstruction squared or binary, "
        'beta, noise. audio_frames: duration, sample_rate ([16, "kHz"]), window and hop (samples or [25, "ms"]), '
        "fft_size, centered, mel_bands, low, high, mel_scale htk or slaney, reduction, bits.",
        (
            "activation_value",
            "network_pass",
            "weight_init",
            "convolution_stack",
            "convolve_2d",
            "recurrent_cell",
            "classification_scores",
            "roc_curve",
            "diffusion_schedule",
            "diffusion_step",
            "vae_loss",
            "audio_frames",
        ),
        fields=("params",),
    ),
    Drawer(
        "uncertainty_tolerances",
        "eng_calc",
        "Measurement uncertainty and tolerances (D153). Put the inputs in params; all the lengths of a call in "
        "the same unit. standard_uncertainty: readings (list), half_width with distribution rectangular, "
        "triangular or u_shaped, resolution, expanded with k (from a certificate), confidence (0.95). "
        "coverage_factor: dof with u, or components [[u, dof], ...] (null: infinite), confidence. "
        'uncertainty_budget: expression ("V/I*cos(phi)"), inputs {"V": [value, u], "I": {"value": 5, '
        '"half_width": 0.1, "distribution": "rectangular", "dof": 9}}, correlations [["V", "I", -0.36]], '
        "confidence, second_order yes or no. uncertainty_monte_carlo: the same, with trials (20000) and seed. "
        "round_uncertainty: value, u, digits (2), rounding nearest or up. compare_results: values, uncertainties "
        "(standard), k (2), reference, reference_uncertainty. conformity: value, u, lower, upper, k, risk (0.05)."
        " process_capability: data, or mean and sigma; lower, upper, target; or chart xbar_r, i_mr, p, cusum, "
        'ewma with data (control chart). tolerance_stack: parts [{"nominal": 50, "plus": 0.1, "minus": 0.05, '
        '"direction": 1, "count": 1}, {"nominal": 20, "tolerance": 0.1, "direction": -1}], lower, upper, '
        "sigma_level (3). fit_limits: nominal, hole_upper, hole_lower, shaft_upper, shaft_lower (deviations, from"
        " the ISO 286 table), sigma_level. iso_fit: size in mm, hole (H7), shaft (g6): limits of ISO 286 and "
        "clearance. position_tolerance: hole_min, pin_max, fastener floating or fixed, tolerance, modifier "
        "maximum_material, hole_actual, dx, dy: position tolerance of holes.",
        (
            "standard_uncertainty",
            "coverage_factor",
            "uncertainty_budget",
            "uncertainty_monte_carlo",
            "round_uncertainty",
            "compare_results",
            "conformity",
            "process_capability",
            "tolerance_stack",
            "fit_limits",
            "iso_fit",
            "position_tolerance",
        ),
        fields=("params",),
    ),
    Drawer(
        "projects",
        "eng_calc",
        "Guided design projects and chains of calculations. For a design (an engine, a footing, a pump, a "
        "circuit) start here: project_list, then project_guide to know what to ask, then project_run. "
        "project_list: the projects, by profession or by English words in search. project_guide: id: the "
        "inputs to ask the user, the steps and why, what is not computed. project_run: id and values {input: "
        'value}: runs every step; use_examples yes only for a demonstration. chain_run: steps [{"name": '
        '"pipe", "operation": "fluid_pipe", "params": {...}}, {"name": "pump", "operation": "pump_system", '
        '"params": {"mode": "power", "H": "$pipe.h_friction", ...}}]; "$name.field" is a result of an earlier'
        " step; tool for a step outside eng_calc, such as math_eval with expr and variables.",
        (
            "project_list",
            "project_guide",
            "project_run",
            "chain_run",
        ),
        fields=("params",),
    ),
    Drawer(
        "design_common",
        "eng_calc",
        "Calculations shared by the projects of many trades (D155). operating_point: where curve_1 and "
        "curve_2 meet (pump and pipes, motor and load): points [[x, y], ...] or coefficients [a0, a1, a2]; "
        "x_min, x_max. duty_cycle: segments [[value, time], ...]: mean, rms, equivalent of order exponent "
        "(3), peak; capacity (Ah with currents in A) gives the hours, life_target the capacity needed. "
        "load_combinations: permanent and variable [{value, psi0, psi1, psi2}]: ultimate, characteristic, "
        "frequent, quasi-permanent; gamma_g 1.35, gamma_q 1.5. part_cost: cost and price of a part: "
        "cycle_time, setup_time, lot, machine_rate and operator_rate per hour, material_mass, material_price,"
        " scrap_rate, margin. thermal_rise: heating of a motor or an oil bath: power lost, resistance (K/W), "
        "capacity (J/K), time, ambient (C), on_time and off_time, limit (C). stiffness_chain: stiffnesses "
        "{name: N/m} in series, springs_parallel; force, mass: which part gives way. motor_selection: "
        "segments [{time, speed_start, speed_end (rad/s), torque}] at the load, load_inertia, motor_inertia, "
        "ratio, efficiency; rated_torque, peak_torque, max_speed to check. cost_estimate: items "
        "[[description, quantity, unit price], ...], contingency, overhead and vat as shares. For machines with "
        "exchangeable heads (D180): shaft_guide: force, span, d, bushing_spacing, C, ends: bending, tilt and life of round "
        "shafts with ball bushings. kinematic_coupling: ball_d, radius, force, arm, pull, preload: head mounted on three balls "
        "and grooves. gripper_force: mass, acceleration, friction, jaws, or kind vacuum with cups. stepper_heat: current (peak), "
        "resistance, size NEMA17 or NEMA23 with length, or R_th: temperature.",
        (
            "operating_point",
            "duty_cycle",
            "load_combinations",
            "part_cost",
            "thermal_rise",
            "stiffness_chain",
            "motor_selection",
            "cost_estimate",
            "shaft_guide",
            "kinematic_coupling",
            "gripper_force",
            "stepper_heat",
        ),
        fields=("params",),
    ),
    Drawer(
        "bearings_drives",
        "eng_calc",
        "Bearings, bushings, shafts and guides (D156, D182). shaft_reactions: support_a, support_b, forces [{x, "
        "y, z, moment_y, moment_z}]: load on each bearing and largest bending moment. shaft_torsion_bending: T or"
        " P with n, M, d (d_i) or sigma_allow, criterion: stress of a shaft or its diameter. critical_speed: d, "
        "L, masses [[kg, position]], n: whirling speed of a shaft on two bearings. bearing_life: C, P or Fr with "
        "Fa, type ball or roller, n, L10h_req; C0 and f0 (deep groove); reliability; C_u, e_C, viscosity, d_m "
        "(oil and dirt, ISO 281): life of a rolling bearing. bearing_spectrum: segments [[load, speed, share of "
        "the time], ...], type ball or roller, C, C0, life_required: equivalent load, life, static safety. "
        "journal_bearing: mu, r, c, l, W, N or rpm: Sommerfeld number, friction torque, loss. bushing_wear: F, d,"
        " L, n or swing_deg with cycles_per_second; wear_rate in mm3/(N m), wear_allowed: life in hours; p_limit,"
        " v_limit, pv_limit (MPa m/s). linear_motion: kind screw (F, lead, C, n, root_diameter, free_length, "
        "support; nut_stiffness, support_stiffness, preload, temperature_rise) or guide (C, F, type, speed): life"
        " in km, torque, buckling, critical speed, stiffness. shaft_coupling: kind elastic (torque, "
        "service_factor, stiffness, J_motor, J_load) or clamp (d, screws, size, grade): size, natural frequency, "
        "torque of a split hub. bearing_pair: Fr_A, Fr_B, Fa, Y_A, Y_B, C_A, C_B, n, type: thrust that tapered or"
        " angular bearings give each other, life. oil_film: kind line or point, F, length, R_x, speed, viscosity,"
        " roughness_1: oil film between rolling surfaces. spindle_stiffness: d, span, overhang, k_front, k_rear, "
        "force: stiffness at the nose, best span.",
        (
            "shaft_reactions",
            "shaft_torsion_bending",
            "critical_speed",
            "bearing_life",
            "bearing_spectrum",
            "journal_bearing",
            "bushing_wear",
            "linear_motion",
            "shaft_coupling",
            "bearing_pair",
            "oil_film",
            "spindle_stiffness",
        ),
        fields=("params",),
    ),
    Drawer(
        "gears_belts",
        "eng_calc",
        "Gears, belts, chains, ropes and brakes (D182). gear_spur: m, z1, z2, b, T1 or P with n1, alpha_deg, "
        "beta_deg, Y: size, forces, bending stress of the teeth. gear_contact: m, z1, z2, b, T1, sigma_allow: "
        "contact stress of the teeth (pitting). bevel_gear: m, z1, z2, shaft_angle_deg, b, T1: cone angles and "
        "forces. belt_drive: D, d, C, n, P, mu, groove_deg, m_l: length, wrap, tensions of flat and V belts. "
        "rope_drum: load, parts (falls of rope), rope_diameter, drum_diameter, breaking_load, speed, rope_length "
        "with drum_length. brake_clutch: kind disc (r_o, r_i, faces, theory), band (wrap_deg, r) or block (r); "
        "mu, F or torque_needed; inertia and omega: stop time and heat. gear_tooth: m, z1, z2, x1, x2, beta_deg, "
        "a, thinning, pin_d: profile shift, span over teeth, over pins, backlash. gear_strength: m, z1, z2, x1, "
        "x2, b, T1 or P with n1, K_A, K_V, K_beta, sigma_F_lim, sigma_H_lim: ISO 6336 safety of root and flank. "
        "timing_belt: pitch, z1, z2, center or belt_teeth, force or torque, strand_stiffness, mass_per_length: "
        "toothed belt length, tension, stretch.",
        (
            "gear_spur",
            "gear_contact",
            "bevel_gear",
            "belt_drive",
            "rope_drum",
            "brake_clutch",
            "gear_tooth",
            "gear_strength",
            "timing_belt",
        ),
        fields=("params",),
    ),
    Drawer(
        "reducers",
        "eng_calc",
        "Compact reducers. worm_gear: m, z1, z2, d1, mu, T1 or P with n1: ratio, efficiency, self-locking, "
        "forces, heat. cycloidal_drive: pins, pin_circle, pin_diameter, eccentricity, width, torque, output_pins,"
        " output_circle, points: ratio, forces, lobe. strain_wave_gear: ratio or teeth, cycle [[torque, output "
        "rpm, s]], pause, rated_torque, limits: mean torque, life. planetary_gear: N_s, N_r, two of omega_s, "
        "omega_r, omega_c: speeds of the train; differential. internal_gear: m, z1, z2, x1, x2, ring_tip: ring "
        "and pinion, interferences. planetary_design: ratio or z_sun with z_planet, m, planets, ring_max, T_in, "
        "n: teeth that assemble, forces, torque, efficiency. plastic_gear: P or T1, n1, ratio, teeth spur, "
        "helical, herringbone or bevel, material1, lubrication, hours, print_axis.",
        (
            "worm_gear",
            "cycloidal_drive",
            "strain_wave_gear",
            "planetary_gear",
            "internal_gear",
            "planetary_design",
            "plastic_gear",
        ),
        fields=("params",),
    ),
    Drawer(
        "constructions",
        "eng_calc",
        "Constructions above the ground (D157), a calculation aid and not a code check. column_resistance: A, I, "
        "L, end or K, fy, curve a0, a, b, c or d, gamma_M1, N: resistance of a real column or scaffold post. "
        "snow_wind_load: mode snow (q_ground, roof_deg) or wind (v_ref, terrain I to V, z, cp, area). "
        "concrete_section: b, h, d, f_ck, f_yk, A_s, A_s2, M, V: bending resistance, steel needed, shear without "
        "stirrups. timber_beam: b, h, L, q or F, f_mk, f_vk, k_mod, E, q_service, k_def: bending, shear, "
        "deflection. stairs_ramp: height with rise and going (stairs) or run, max_slope (ramp). facade_anchors: "
        "wind_pressure, anchor_capacity, spacing_x and spacing_y, area: anchors of a scaffold or a facade. "
        "steel_member: profile (IPE, HE), fy, L, L_LT, N, M_y, M_z, V, psi or C1, z_g: class, lateral buckling, "
        "bending with compression. wind_pressure: q_p, shape walls, flat_roof, monopitch, duopitch, signboard or "
        "scaffold, h, b, d, pitch_deg: wind on each zone, anchors of a scaffold. seismic_load: a_g (in g), soil A"
        " to E, q, masses, heights, structure; code ec8 or ntc (F0, Tc_star): base shear, floor forces. "
        "concrete_service: b, h, d, A_s, M in use, f_ck, bar_d, cover, L, f_yk, creep: cracks, deflection, "
        "anchorage of the bars. timber_connection: fastener bolt, dowel, screw or nail, d, t1, t2, plate, shear, "
        "angle1_deg, in_row, a1, k_mod, F: load of a joint in wood. timber_checks: b, h, k_mod with L_ef (side "
        "buckling), N, L_y, L_z (column), R, support (bearing), notch_h, notch_x.",
        (
            "column_resistance",
            "snow_wind_load",
            "concrete_section",
            "timber_beam",
            "stairs_ramp",
            "facade_anchors",
            "steel_member",
            "wind_pressure",
            "seismic_load",
            "concrete_service",
            "timber_connection",
            "timber_checks",
        ),
        fields=("params",),
    ),
    Drawer(
        "soil_foundations",
        "eng_calc",
        "Soil, foundations and retaining walls (D157, D182), a calculation aid and not a code check. "
        "footing_pressure: B, L, N, M_B, M_L: pressure under a footing, lift, effective area. bearing_capacity: "
        "B, L, depth, gamma (N/m3), phi_deg with c or c_u, H and N, gamma_R: limit pressure of the soil (EN "
        "1997-1 annex D). soil_settlement: q, B with E_s, or L with layers [[thickness, oedometric modulus], "
        "...]. earth_pressure: H, gamma (N/m3), phi_deg, delta_deg, backfill_deg, wall_deg, c, q, water_depth "
        "with gamma_sat, state active, at_rest or passive. retaining_wall: weights [[N/m, distance from the toe],"
        " ...], thrust, thrust_arm, B, mu: overturning, sliding, pressure. slope_stability: slope_deg, phi_deg, "
        "c, gamma, z, water_ratio: long uniform slope. punching_shear: V, c1, c2, d, rho, f_ck, position inside, "
        "edge or corner, soil_pressure (footing): punching. masonry_wall: f_b, f_m or f_k, t, h, L, N, V, rho_n: "
        "brick or block wall. pile_capacity: d, layers [{h, gamma, c_u or phi_deg}], water_depth, safety, rows, "
        "columns, spacing: pile.",
        (
            "footing_pressure",
            "bearing_capacity",
            "soil_settlement",
            "earth_pressure",
            "retaining_wall",
            "slope_stability",
            "punching_shear",
            "masonry_wall",
            "pile_capacity",
        ),
        fields=("params",),
    ),
    Drawer(
        "surveying",
        "eng_calc",
        "Surveying and maps (D158). Points are [latitude, longitude] in decimal degrees, north and east positive."
        " geodesic: from, to or waypoints; speed: shortest distance, course, constant-course distance. "
        "map_projection: point to UTM, or zone, easting, northing, hemisphere back. traverse: legs [[length, "
        "azimuth from north], ...], start, end, angle_unit deg or gon: misclosure, adjusted points, area. "
        "earthwork: sections [[distance, cut area, fill area], ...] or grid of heights with cell_x, cell_y, "
        "level; swell, truck_volume. weighted_area: rooms [[name, area, weight], ...], price_per_area: commercial"
        " area of a property. standard_atmosphere: altitude or pressure, sea_level_pressure, temperature: "
        "pressure, density, height. tide_height: mean_level, constituents [[amplitude, period, phase deg], ...], "
        "time, hours, chart_depth with depth_needed. well_drawdown: Q, T or test_times with test_drawdowns, S, "
        "r_well, time or R, static_level, available: level of a pumped well. irrigation_design: T_min, T_max, "
        "latitude_deg, day, Kc, rain, area; drip line: emitter_flow, spacing, line_length, line_d. "
        "stormwater_storage: area, runoff, idf_a, idf_n, outflow or permeability, width, depth: tank, trench or "
        "soakaway. levelling: readings [back, fore], start, end, length: heights and closing error. "
        "curve_setting_out: kind circle (R, angle_deg, stake, speed, transition) or vertical (g1, g2, L).",
        (
            "geodesic",
            "map_projection",
            "traverse",
            "earthwork",
            "weighted_area",
            "standard_atmosphere",
            "tide_height",
            "well_drawdown",
            "irrigation_design",
            "stormwater_storage",
            "levelling",
            "curve_setting_out",
        ),
        fields=("params",),
    ),
    Drawer(
        "power_boards",
        "eng_calc",
        "Power electronics and circuit boards (D159). switching_converter: type buck, boost, buck_boost; V_in, "
        "V_out, I_out, f, ripple_ratio or L, ripple_voltage or C, esr: duty, inductor, capacitor, peaks. "
        "mosfet_losses: V, I, R_ds_on, duty, f, t_rise, t_fall, Q_g, V_gate, R_th, ambient: losses and junction "
        "temperature. pcb_track: I, dT, layer outer or inner, thickness, width, length, via_drill: width, "
        "heating, drop, vias. track_impedance: type microstrip or stripline, height, eps_r, width or Z0, "
        "rise_time. preferred_value: value or ratio, series E6 to E96, R5 to R40. circuit_solve: elements "
        '[{type R, C, L, V, I, opamp or vcvs, nodes, value, name}], ground "0", f: voltages and currents of any '
        "linear circuit. amplifier_noise: R_source, R_feedback, R_ground, e_n (nV/sqrt(Hz)), i_n (pA/sqrt(Hz)), "
        "bandwidth, signal. active_filter: f_cut, Q, C or C_1 and C_2: Sallen-Key low-pass. digital_line: mode "
        "i2c_pullup (V, bus_capacitance, rise_time), crystal (load_capacitance, stray_capacitance), uart (clock, "
        "baud). antenna: f, velocity_factor, R and X of the antenna, Z0, power with distance: lengths, SWR, "
        "field. strain_bridge: V_ex, gauge_factor and strain with bridge, or rated_output (mV/V); bits, V_ref, "
        "gain, capacity: counts of the converter. stepper_driver: driver A4988, DRV8825, TMC2209 or other (R_on),"
        " current (peak), voltage, R_th, T_room; holding_torque, load_torque, microsteps, T_motor: chip "
        "temperature, overtemperature shutdown and lost steps, safe current, lag.",
        (
            "switching_converter",
            "mosfet_losses",
            "pcb_track",
            "track_impedance",
            "preferred_value",
            "circuit_solve",
            "amplifier_noise",
            "active_filter",
            "digital_line",
            "antenna",
            "strain_bridge",
            "stepper_driver",
        ),
        fields=("params",),
    ),
    Drawer(
        "electronic_parts",
        "eng_calc",
        "Sensors, small power supplies, protection and buses (D186). Put the inputs in params, SI or [value, "
        "unit]. sampling: fs, f, bits, full_scale, bandwidth, f_pass, attenuation_dB. linear_regulator: V_in, "
        "V_out, I, R_th or R_junction, ambient, dropout: heat, chip temperature. temperature_probe: sensor Pt100,"
        " Pt1000, K, J, T, N, E, R, S or B; R, emf_mV or T; T_cold, wires, wire_resistance, excitation, gain, "
        "V_ref: temperature and errors. current_shunt: I_max, V_max or R, V_adc, bits, offset, tolerance, "
        "I_check: shunt, heat, gain, error. rectifier_filter: V_ac, I, C or ripple, f, life_rated: bridge "
        "rectifier with capacitor, peaks, life. flyback_converter: V_in_min, V_in_max, V_out, I_out, f: turns, "
        "inductance, voltages of an isolated converter. magnetic_core: L, I_peak, I_rms, A_e, A_w, l_e, B_max, f,"
        " steinmetz: turns, gap, losses. inductive_clamp: kind coil (L, R, V, V_clamp, rate) or fuse (I_load, C, "
        "V, R_inrush): diode or clamp of a relay, fuse against inrush. battery_runtime: capacity or energy, "
        "voltage, load, chemistry, temperature, ageing, resistance, time_needed: running time. field_bus: bus "
        "modbus_rtu, rs485 or can, baud, length, nodes, registers, messages: length, cycle time, load. "
        "electromagnet: force or turns and current, pole_area of one pole, gap, core_length, voltage, "
        "turn_length, window_area: wire, turns, heat. audio_amplifier: power or rail, load, supply split, single "
        "or bridge, channels, dropout, input_level, R_jc, T_j: supply voltage, heat, heat sink, gain.",
        (
            "sampling",
            "linear_regulator",
            "temperature_probe",
            "current_shunt",
            "rectifier_filter",
            "flyback_converter",
            "magnetic_core",
            "inductive_clamp",
            "battery_runtime",
            "field_bus",
            "electromagnet",
            "audio_amplifier",
        ),
        fields=("params",),
    ),
    Drawer(
        "piston_engines",
        "eng_calc",
        "Piston engines (D160), 2 and 4 strokes. engine_power: bore, stroke, cylinders, strokes, n and one of "
        "bmep, power, torque or volumetric_efficiency with afr and brake_efficiency: power, torque, consumption. "
        "cylinder_pressure: bore, stroke, rod, compression_ratio, n, ignition_deg (-20), duration_deg (50), afr, "
        "heat_loss: pressure curve, peak, indicated mean pressure. crank_torque: bore, stroke, rod, n, curve "
        "[[deg, Pa], ...] of cylinder_pressure, reciprocating_mass, cylinders, speed_fluctuation: torque, rod "
        "force, flywheel. engine_balance: stroke, rod, n, reciprocating_mass, crank_angles [0, 180, ...], "
        "cylinder_spacing, balance_share: shaking forces and couples. valve_train: lift, duration_deg or "
        "open_btdc and close_abdc, n, valve_diameter, moving_mass, spring_rate, bore, stroke: passage, "
        "acceleration, valve float. engine_layout: rod, compression_height, deck_height, skirt_below_pin, "
        "counterweight_radius, chamber_volume, valve lifts and timing: do the parts fit. torsional_vibration: "
        "inertias, stiffness or d and L, n_max: critical speeds. engine_oil: power, n, bearings: oil pump. "
        "turbocharger: power, displacement, n, ve, lambda, T_in, eta_compressor, intercooler, T_exhaust: boost, "
        "air flow, turbine.",
        (
            "engine_power",
            "cylinder_pressure",
            "crank_torque",
            "engine_balance",
            "valve_train",
            "engine_layout",
            "torsional_vibration",
            "engine_oil",
            "turbocharger",
        ),
        fields=("params",),
    ),
    Drawer(
        "engine_mixture",
        "eng_calc",
        "Mixture, pipes and knock of engines. fuel_mixture: atoms C, H, O of the fuel, lambda or dry_o2, exhaust_temperature "
        "with lhv: air needed, exhaust gas, flue loss. carburettor_jets: displacement, n, strokes, venturi, afr, "
        "signal_gain, T_air, p_air: main jet, air speed. pipe_tuning: kind exhaust, intake_wave or "
        "intake_helmholtz; n or length: tuned length or speed. knock_margin: curve, octane, n.",
        (
            "fuel_mixture",
            "carburettor_jets",
            "pipe_tuning",
            "knock_margin",
        ),
        fields=("params",),
    ),
    Drawer(
        "boats_aircraft",
        "eng_calc",
        "Boats, aircraft, drones and rockets (D161). hull_stability: mass, waterplane_inertia or length and beam,"
        " draft or KB, KG, heel_deg, moved_mass with moved_distance: GM and righting moment. hull_resistance: "
        "mode displacement (speed, waterline_length, wetted_area, residuary_coefficient) or planing (mass, power "
        "or speed, crouch_c). propeller: mode disc (thrust or power, D, v, rho), coefficients (K_T, K_Q, n, D) or"
        " pitch (n, slip, v or pitch). anchor_chain: depth, weight_per_length (N/m in water), horizontal_force or"
        " wind_speed with wind_area, anchor_mass with holding_power: chain to let out. flight_performance: mass, "
        "S, span, Cd0, oswald, CL_max, speed, power, bank_deg, battery_energy or fuel_mass: glide, stall, power, "
        "climb, range. multirotor_hover: mass, payload, rotors, D, figure_of_merit, battery_energy, max_thrust of"
        " a rotor: hover power and time. trailer_load: mass, cg_x and axles (distances from the hook), tow_mass, "
        "grade, D_value, hook_mass_max: hook, axles, pull. wing_spar_loads: mass, span, root_chord, tip_chord, "
        "n_max, gust, speed, CL_max, spar_height, cap_area, strength: shear, moment, spar. aircraft_stability: "
        "wing_area, chord, span, tail_area, tail_span, tail_arm, parts [[name, mass, x]] or cg: neutral point, "
        "static margin. propeller_match: power_curve [[rpm, W]], propeller_power at propeller_rpm (or D, K_Q), "
        "reduction, rated_rpm, pitch, slip: engine speed, pitch, fuel.",
        (
            "hull_stability",
            "hull_resistance",
            "propeller",
            "anchor_chain",
            "flight_performance",
            "multirotor_hover",
            "trailer_load",
            "wing_spar_loads",
            "aircraft_stability",
            "propeller_match",
        ),
        fields=("params",),
    ),
    Drawer(
        "turbines_rockets",
        "eng_calc",
        "Turbines, pump wheels, fast discs and rockets, first design. rocket_flight: dry_mass, propellant_mass, "
        "thrust with burn_time or isp, Cd, diameter: speed and height; or stages [[m0, m1, isp], ...]. "
        "turbine_stage: power, mass_flow, n, mean_diameter, T0 and p0 of the gas, flow_coefficient, reaction, "
        "strength: angles, blades, pull at the root. radial_impeller: machine pump (flow, head) or compressor "
        "(mass_flow, pressure_ratio), n, blade_angle, blades: diameters, width, angles, power. disc_stress: n, D,"
        " thickness, bore D_i, rho, blade_mass, blades, delta_T of the rim, yield, ultimate: stress, growth, "
        "burst speed. rocket_nozzle: thrust, chamber_pressure, chamber_temperature, gamma, molar_mass, "
        "ambient_pressure, expansion_ratio, L_star: throat, exit, chamber, heat.",
        (
            "rocket_flight",
            "turbine_stage",
            "radial_impeller",
            "disc_stress",
            "rocket_nozzle",
        ),
        fields=("params",),
    ),
    Drawer(
        "processes_plants",
        "eng_calc",
        'Joints, processes and plants (D215). Params SI or [value, "unit"]. brazing: t, width or d, '
        "braze_strength, sheet_strength or F, gap: overlap, filler. water_jet: p, orifice_d, t, abrasive, "
        "nozzle_d, material: speed, water, power. spark_erosion: kind sinker (current, T_melt, volume) or wire "
        "(wire_d, t, area_speed, length): time, kerf. torque_converter: curve [[speed ratio, torque ratio, K], "
        "...], engine [[n, T], ...], output_speed: stall, torque, heat. bucket_conveyor: kind bucket (height, "
        "bucket_volume, bucket_pitch) or drag (width, depth, length), rho, speed: capacity, power. smoke_layer: "
        "Q, clear_height, height, area, extraction: smoke, vents, filling time. escape_time: people, exits, "
        "distance, time_available: time. lubrication_system: points [{kind, ...}], interval, reservoir, line_d: "
        "oil. shell_edge: r, t, p, head (fixed, hemisphere, flat_plate, tank_bottom), yield: bending at the edge "
        'of a shell. heat_plate: width, height, k, left, right, bottom, top ({"T"}, {"h", "T"}, {"q"}), q_volume,'
        " hole, points: temperatures. cathodic_protection: area, current_density, life, anode, anode_mass: "
        "anodes. rolling_force: width, h1, h2, R, flow_stress, mu, n: force, torque, power.",
        (
            "brazing",
            "water_jet",
            "spark_erosion",
            "torque_converter",
            "bucket_conveyor",
            "smoke_layer",
            "escape_time",
            "lubrication_system",
            "shell_edge",
            "heat_plate",
            "cathodic_protection",
            "rolling_force",
        ),
        fields=("params",),
    ),
    Drawer(
        "forming_molding",
        "eng_calc",
        "Sheet metal, casting, welding and heat treatment (D162). sheet_bend: t, angle_deg (how much the sheet "
        "turns), r, K, flanges [outer lengths], Rm with length (force), Re (springback): flat length, force, "
        "overbend. sheet_blanking: perimeter or shapes [[perimeter, number], ...], t, Rm: force, clearance. "
        "deep_drawing: d, h, t, first_ratio, next_ratio, Rm: blank, number of draws, force. casting: volume, "
        "surface, chvorinov (s/m2), shrinkage, head and gate_time: modulus, riser, solidification, gates. "
        "welding_heat: U, I, speed, efficiency, composition {C, Mn, Cr, Mo, V, Ni, Cu} in %, thickness, preheat, "
        "HD (hydrogen of the filler): heat input, carbon equivalent, t8/5, preheat needed. hardness_convert: one "
        "of HV, HB, HRC, Rm; or carbon (%): other scales, strength, hardness after quenching. adhesive_joint: "
        "force, width, overlap, t1, t2, E1, E2, G, bond, strength: glued lap joint. coating_thickness: metal or "
        "kind anodizing, current_density (A/m2), time or thickness, area, d: electroplating. temper_equivalent: "
        "T, time, T_new or time_new, curve [[T, hardness], ...], hardness: tempering of steel.",
        (
            "sheet_bend",
            "sheet_blanking",
            "deep_drawing",
            "casting",
            "welding_heat",
            "hardness_convert",
            "adhesive_joint",
            "coating_thickness",
            "temper_equivalent",
        ),
        fields=("params",),
    ),
    Drawer(
        "molds",
        "eng_calc",
        "Injection moulds from the part to the press; typical data of 22 plastics. injection_molding: "
        "projected_area, cavities, cavity_pressure; wall, melt_temperature, mold_temperature, eject_temperature, "
        "diffusivity; shrinkage with part_size: clamp, cooling, cycle, cavity size. mold_filling: volume, time, "
        "wall, flow_length, flow_width, K, n, runner_d; core_d, core_length, E_hot, shrinkage: injection "
        "pressure, ejection force. molded_part: plastic, wall, rib, height, size, screw_d, texture_depth, "
        "draft_deg: wall range, ribs, bosses, sink, draft, shrinkage. mold_vents: volume, time, perimeter, "
        "plastic or depth; pins: air vents, number, depth, spacing. mold_runners: cavities, volume, time, K, n, "
        "levels [{branches, length}], pressure, gate, wall, shear_max; or paths [{length, volume}], d_ref: "
        "balanced runners, gate. mold_cooling: power, area, channel_d, pitch, depth, k_mold, T_water, circuits: "
        "water channels, flow, temperature of the cavity and its spread. mold_plates: pressure, length, width, "
        "depth, E, yield, plastic or deflection_max; span, pillars; clamp_force, contact_area: side walls, "
        "support plate. mold_ejectors: force, pins, pin_length, E, yield, strength_hot, wall, cavity_pressure, "
        "height: diameter, marks, buckling, stroke. mold_press: clamp_force, shot_volume, mold_width, "
        "mold_height, mold_thickness, part_height, presses [{name, clamp, shot_volume, tie_bars, opening}]: press"
        " that fits.",
        (
            "injection_molding",
            "mold_filling",
            "molded_part",
            "mold_vents",
            "mold_runners",
            "mold_cooling",
            "mold_plates",
            "mold_ejectors",
            "mold_press",
        ),
        fields=("params",),
    ),
    Drawer(
        "machine_tools",
        "eng_calc",
        'Milling machines, cutting tools and lasers (D182), SI units or [value, "unit"]. cnc_machining: D, Vc or '
        "n, fz, z, ap, ae, kc, f: speed, feed and power of milling, turning and drilling. milling_force: "
        "material, tool_d, teeth, n, feed, depth, width: force, power. tool_deflection: d, overhang, F or kc with"
        " mc, ap, fz, holder_stiffness, tolerance: how much a cutter bends. milled_part: tool_d or corner_radius,"
        " pocket_depth, force, wall_t, wall_h: corner radii, bending of end mill and wall. gantry_stiffness: "
        "force, span, E, I, J, offset of the tool, ends: deflection of the beam. rail_load: force_x, force_y, "
        "force_z, point, rail_spacing, carriage_spacing, C, C0: load of four carriages, life. laser_spot: power, "
        "wavelength, beam_d with focal_length or spot_d, speed, absorption, thickness: spot, depth, fastest cut, "
        "danger to the eye. machining_time: cuts [{kind turn, face, mill or drill, length, width, D, speed "
        "(m/min) or n, f or fz, teeth, stock, depth}], batch, setup, machine_rate: time and cost of a part. "
        "workholding_force: kind vise, clamps or chuck, force, lift, torque with radius, mu, safety, height with "
        "arm, jaw_mass with n: clamping force. drilling_tapping: kind drill (d, f, n, kc11, mc, depth, pilot_d, "
        "peck) or tap (size, kc11, engagement): thrust, torque, time, hole. chatter_lobes: process milling or "
        "turning, frequency, stiffness, damping, kt, kr, teeth, d, width, n, depth: stable depth at every speed. "
        "axis_drive: type screw or belt, mass, force, speed, acceleration, lead or pulley_d, holding_torque, "
        "motor_current, inductance, supply_voltage, motor_inertia: torque of the stepper, lost steps, resonance.",
        (
            "cnc_machining",
            "milling_force",
            "tool_deflection",
            "milled_part",
            "gantry_stiffness",
            "rail_load",
            "laser_spot",
            "machining_time",
            "workholding_force",
            "drilling_tapping",
            "chatter_lobes",
            "axis_drive",
        ),
        fields=("params",),
    ),
    Drawer(
        "material_choice",
        "eng_calc",
        'Choice and tests of materials (D210). Params SI or [value, "unit"], temperatures in C. material_data: '
        "name (S355J2, 1.4301, 42CrMo4, 6082, POM, NBR, Copper) or group, with size, condition, T (steels for "
        "pressure): strength, E, density, expansion, conductivity, service temperature, source. material_select: "
        "goal (light_strong_beam, light_stiff_panel, spring, flexure, heat_sink, ...), groups, size, yield_min, "
        "E_min, density_max, T_service, magnetic, prices: the best of the table. material_name: name: what the "
        "name of a steel, cast iron, aluminium or copper alloy says. chemical_resistance: medium, material, T: "
        "which rubbers and plastics resist. corrosion_rate: mass_loss with area, time, density; or "
        "current_density with M, electrons, cathode_ratio; or rate; thickness, life: loss in a year, allowance. "
        "wear_rate: F, K with hardness or k or volume (test), distance or speed with time, area, depth_max: "
        "volume, depth, distance allowed. tensile_test: d or b, t, L0, forces [[extension, force], ...] or "
        "F_yield, F_max; or curve [[strain, stress], ...]; L_end, d_end: Rm, Rp0.2, E, elongation, reduction, "
        "hardening. impact_transition: points [[T, J], ...], energy, T_service: transition temperature of Charpy "
        "tests. steel_phases: composition, cooling_rate (K/s), T_austenite, hold: Ac1, Ac3, Ms, pearlite, "
        "critical cooling rate, hardness. sliding_material: F with area or p, speed, T, material, depth_max: "
        "which dry sliding materials hold, wear in a km. galvanic_pair: metals: which one corrodes when they "
        "touch in the wet.",
        (
            "material_data",
            "material_select",
            "material_name",
            "chemical_resistance",
            "corrosion_rate",
            "wear_rate",
            "tensile_test",
            "impact_transition",
            "steel_phases",
            "sliding_material",
            "galvanic_pair",
        ),
        fields=("params",),
    ),
    Drawer(
        "drawing_tolerances",
        "eng_calc",
        'Technical drawing and tolerances (D211). Params SI or [value, "unit"]. general_tolerance: kind (linear, '
        "radius, angle, flatness, perpendicularity, symmetry, runout, rubber_fixed, rubber_closure, "
        "die_cast_aluminium, casting, weld_linear, weld_flat), class (m, K, M3, CT9, B, F), size. thread_limits: "
        "size M10 or M10x1, class 6g or 6H, measured_mid: limits of the diameters, GO and NO GO. form_error: kind"
        " (straightness, flatness, roundness, cylindricity, parallelism, perpendicularity, runout, total_runout),"
        " points, unit, datum_points or datum_axis, tolerance: smallest zone. virtual_condition: hole_min, "
        "hole_max, hole_tolerance, pin_min, pin_max, pin_tolerance, hole_actual, modifier: gauge size, bonus, "
        "whether pairs always go together. fit_choice: use (running, sliding, location, transition, press, "
        "bearing_inner, bearing_outer) or search, size, clearance_min, clearance_max: usual fits. drawing_sheet: "
        'length, width, height of the part, views 1 to 3, scale "1:2", sheet, smallest: sheet, scale, widths of '
        "lines, height of text. drawing_symbols: group (lines, dimensions, geometric, surface, welds, parts, "
        "hydraulic, electric, piping) or search. safety_sign: kind (prohibition, warning, mandatory, "
        "safe_condition, fire), distance, area: shape, colours, size. sheet_development: shape (cut_cylinder: D, "
        "h, angle_deg; cone: D, d, h; elbow: D, R, angle_deg, pieces; square_to_round: a, b, d, h; tee: D, d, h, "
        "angle_deg, offset), t, count: flat pattern. projection_views: points [[x, y, z], ...], view (isometric, "
        "dimetric, cavalier, cabinet, front, top, left...), full_scale: points on paper, true lengths. "
        "roughness_process: Ra, or grade N7, or process: who makes it, grade, microinches.",
        (
            "general_tolerance",
            "thread_limits",
            "form_error",
            "virtual_condition",
            "fit_choice",
            "drawing_sheet",
            "drawing_symbols",
            "safety_sign",
            "sheet_development",
            "projection_views",
            "roughness_process",
        ),
        fields=("params",),
    ),
    Drawer(
        "reliability_production",
        "eng_calc",
        "Reliability, maintenance and production (D163). component_reliability: mtbf or shape and scale "
        '(Weibull), time, target; or a test: hours, failures, confidence. system_reliability: block {"series": '
        '[0.99, {"parallel": [0.9, 0.9]}, {"k": 2, "of": [...]}]}, common_cause. availability: mtbf, mttr, '
        "logistic_delay, preventive_hours, target: downtime a year, copies needed. spare_parts: mtbf or "
        "failure_rate, units, period, service_level: spares to keep. replacement_age: shape, scale, cost_planned,"
        " cost_failure: when to change a part before it breaks. inventory_lot: demand a year, order_cost, "
        "unit_cost, holding_rate, lead_time, demand_deviation, service_level: lot and reorder point. line_cycle: "
        "available_time, demand, task_times: takt and stations; planned_time, downtime, ideal_cycle, pieces, "
        "good_pieces: OEE. safety_function: category B, 1, 2, 3 or 4, mttf_d (years, each channel), dc, "
        "ccf_score; or pfh_parts with pl_parts for the chain; required a to e: performance level (PL) and if it "
        "is reached. backup_plan: data, daily_change, keep_fulls, daily_kept, compression, rate, window, copies: "
        "space and time. gauge_rr: data [operator][part][reading], tolerance: repeatability and reproducibility "
        "of a gauge. length_measurement: length, T_part, T_scale (to 20 C); thread_d, P (three wires); sine_bar, "
        "angle_deg: corrected measures. safety_distance: device light_curtain, beams, mat, two_hand or guard, "
        "t_device, t_logic, t_machine, resolution, distance: ISO 13855.",
        (
            "component_reliability",
            "system_reliability",
            "availability",
            "spare_parts",
            "replacement_age",
            "inventory_lot",
            "line_cycle",
            "safety_function",
            "backup_plan",
            "gauge_rr",
            "length_measurement",
            "safety_distance",
        ),
        fields=("params",),
    ),
    Drawer(
        "building_services",
        "eng_calc",
        "Heating, cooling and air of a building (D164). Temperatures in C. heat_emitter: power, supply, return, "
        "room, rated_dT, element_power, floor_area: radiators or heated floor. heat_pump: source, sink, "
        "carnot_share or cop, heat; bins [[outside, kWh, water], ...]; electricity_price, fuel_price: COP, "
        "seasonal, cost. expansion_vessel: water_volume, fill_temperature, max_temperature, static_height, "
        "safety_valve (gauge). chimney_draft: height, gas_temperature, ambient, diameter with mass_flow, needed. "
        "air_duct: Q or heat with dT, D or friction (Pa/m) or speed, a and b, L, K: size, speed, pressure, fan. "
        "cooling_load: surfaces [[A, U], ...], windows [[A, g, W/m2], ...], people, equipment, air_flow, outside,"
        " inside: summer heat to remove. compressed_air: p, users [[free air a cycle m3, cycles a minute]], "
        "pipe_length: compressor, tank, pipe; kind vacuum: volume, pump_flow, vacuum: time. plate_exchanger: "
        "power, T_hot_in, T_hot_out, T_cold_in, T_cold_out, plates, plate_width, plate_height, chevron: water to "
        "water. pipe_insulation: shape pipe or flat, d, thickness or loss_max, T_surface or humidity, T_fluid, "
        "T_air, k, wind, water: insulation, condensation, freezing. refrigerant_properties: fluid (R134a, R290, "
        "R600a, R32, R410A, R1234yf, R1234ze(E), R744, R717), T or p, x, superheat or subcooling: pressure, "
        "enthalpy, density. refrigeration_cycle: fluid, T_evaporation, T_condensation, superheat, subcooling (or "
        "h1, h2s, h3), cooling_power, isentropic_efficiency, n: COP, compressor, exchangers. wood_stove: power, "
        "moisture, heat_need, efficiency: wood, air, flue.",
        (
            "heat_emitter",
            "heat_pump",
            "expansion_vessel",
            "chimney_draft",
            "air_duct",
            "cooling_load",
            "compressed_air",
            "plate_exchanger",
            "pipe_insulation",
            "refrigerant_properties",
            "refrigeration_cycle",
            "wood_stove",
        ),
        fields=("params",),
    ),
    Drawer(
        "water_sun",
        "eng_calc",
        "Water, sun and hourly balances of a building (D164, D182). Temperatures in C. simultaneous_demand: flows"
        " [[tap flow, number], ...] with a, b, c; or powers [[W, number, share], ...]. rain_runoff: surfaces "
        "[[m2, coefficient], ...], intensity (mm/h) or idf_a, idf_n, duration; pipe_slope; yearly_rain (mm): "
        "flow, pipe, water to collect. tank_balance: inflow and outflow in every step, capacity, start: size of a"
        " tank, overflow, shortage. solar_tilted: latitude, day_of_year, tilt_deg, azimuth_deg (0 = towards the "
        "equator, west positive), global_horizontal (Wh/m2 a day), obstacle_height, panel_length: sun on a panel,"
        " shadows, rows. solar_collector: area, irradiance, eta0, a1, a2, fluid, ambient, energy_day, "
        "tank_volume: efficiency and heat. energy_balance: production and consumption (kWh in every hour), "
        "battery (kWh), power_limit, efficiency, buy_price, sell_price: self-sufficiency, grid, saving.",
        (
            "simultaneous_demand",
            "rain_runoff",
            "tank_balance",
            "solar_tilted",
            "solar_collector",
            "energy_balance",
        ),
        fields=("params",),
    ),
    Drawer(
        "oil_hydraulics",
        "eng_calc",
        "Oil hydraulics (power units, presses, machine tools). hydraulic_cylinders: cylinders [{name, bore, "
        "rod, rod_2, stroke, count, time_out or speed_out, time_back or speed_back, pipe_cap, pipe_rod}], p: "
        "flows in and out, forces, oil volumes, movement of the tank level. hydraulic_cycle: movements "
        "[{name, flow, time, start or after, delay}], cycle_time, pump_flow: mean and peak flow, volume an "
        "accumulator must give. tube_pressure: D outer, t wall, p: pressure a steel tube can hold, static and"
        " pulsating (DIN 2413) and ASME B31.3. tube_select: Q, v_max, p, nu, L, series metric, sch10, sch40, "
        "sch80, sch160 or xxs, or stock [[outer mm, wall mm]]: smallest tubes for flow and pressure, with the"
        " loss. hose_select: Q, v_max, p, types 1SN, 2SN, 4SP, 4SH, R13: smallest hose of each type, bend "
        "radius, loss. hydraulic_pump: Q, n, p, sizes [cm3], curves {name: [[bar, L/min]]}: displacement, "
        "pump of a catalogue, power and torque. oil_heating: volume, surface or tank [h, w, d] with level, "
        "insulation, ambient, start, end (C), heater_power, relief_pressure, relief_flow, time wanted, "
        "element_diameter, element_length: time to heat the oil of a tank, power needed, number of "
        "heaters. oil_tank: height, width, depth, wall, free_top, free_side, levels [[name, mm]], nominal, "
        "swing (volume of the rods), pump_flow: volume at every level and movement of the level. pilot_flow: "
        "volume, time, valves: pilot oil while the spools shift. terminal_strip: devices [[name, quantity, "
        "wires, shields, earths]], pitch, spare: terminals and length of rail of the board."
        " oil_viscosity: grade 32, 46, 68 or 100, or points [[C, cSt], [C, cSt]], temperatures, nu_min, "
        "nu_max: viscosity of an oil and the temperatures where it can work. orifice_flow: two of Q, d, dp, "
        "with Cd, holes: nozzles and calibrated holes.",
        (
            "hydraulic_cylinders",
            "hydraulic_cycle",
            "tube_pressure",
            "tube_select",
            "hose_select",
            "hydraulic_pump",
            "oil_heating",
            "oil_tank",
            "pilot_flow",
            "terminal_strip",
            "oil_viscosity",
            "orifice_flow",
        ),
        fields=("params",),
    ),
    Drawer(
        "hydraulic_systems",
        "eng_calc",
        "Whole hydraulic systems (D185). Volumes and flows with their unit. hydraulic_motor: V displacement, Q or"
        " n, p: speed, torque and power of a hydraulic motor. valve_cylinder: Q_nominal at dp_nominal of one "
        "edge, p_supply, D, d, F, way, opening, ratio: speed with a proportional or servo valve. "
        "cylinder_frequency: D, d, stroke, m, V_piston_side, V_rod_side, air, v: oil spring, natural frequency, "
        "shortest ramp. load_sensing: users [{name, Q, p}], margin, p_max, efficiency: pump pressure, heat, "
        "saving against a fixed pump. hydrostatic_drive: V_pump, V_motor, n_pump, p, p_charge, gear, wheel_r: "
        "speed, torque, charge pump, heat of a closed loop. manifold_block: size, Re, channels [{name, line, "
        "from, to, d, p, Q}]: walls between drilled channels, speeds. vessel_head: type torispherical, "
        "ellipsoidal, hemispherical or flat, p, D inside, S allowable, joint, corrosion: thickness, depth, "
        "volume. vessel_opening: p, S, D, thickness, opening, neck_thickness, pad_width, pad_thickness: "
        "reinforcement around a hole.",
        (
            "hydraulic_motor",
            "valve_cylinder",
            "cylinder_frequency",
            "load_sensing",
            "hydrostatic_drive",
            "manifold_block",
            "vessel_head",
            "vessel_opening",
        ),
        fields=("params",),
    ),
    Drawer(
        "hydraulic_parts",
        "eng_calc",
        "Parts of hydraulic machines and workshop checks. pressure_intensifier: D piston, d plunger, stroke, "
        "p_out, volume to press, air share, time: ratio, stroke needed to compress oil and air, flows. "
        "accumulator_damper: Q, D bore, L of the pipe, p1 working, p2 allowed (gauge), source open or closed: "
        "accumulator that stops the shock of a closing valve. oil_cooler: power or pump_power with heat_share, "
        "oil_flow, oil_in, water_flow, water_in (C), U: heat, temperatures, UA and surface. port_select: Q, "
        "v_max, kinds G, SAE, square250, square400: smallest threaded port or flange. blind_hole: size (M10, "
        "M10x1 or G 1/2), length of thread, thickness: drill, depth of the hole and of the point, metal left. "
        "thread_shear: size, length of thread, Rm_screw, Rm_hole, F: stripping of the thread against the strength"
        " of the screw, length needed. lifting_lug: F on one lug, t, width, hole, edge (centre to rim), pin, Rm, "
        "safety, height, angle_in, angle_out, weld throat: weakest section and allowed load. bend_thrust: p, D "
        "bore, angle_deg, Q: force of the pressure on a bend or on a hose joint. wound_roll: core, thickness and "
        "one of turns, outer, length: strip, hose or tape wound in a spiral. power_unit: pumps [{name, flow, p, "
        "kind variable or fixed}], swing, tank, ambient, start, end, time, element_diameter, element_length: a "
        "whole power unit from the flow sucked by the pumps: oil and tank (5-6 times the flow of a minute), "
        "pipes, heat, cooler, heaters. hand_pump: volume to move, displacement of a stroke, strokes_per_minute, "
        "p: strokes and time. shell_tube_exchanger: tube and shell {flow, T_in, T_out, rho, mu, k, cp, fouling}, "
        "d_o, wall, length, passes, tubes: size, U, pressure drop.",
        (
            "pressure_intensifier",
            "accumulator_damper",
            "oil_cooler",
            "port_select",
            "blind_hole",
            "thread_shear",
            "lifting_lug",
            "bend_thrust",
            "wound_roll",
            "power_unit",
            "hand_pump",
            "shell_tube_exchanger",
        ),
        fields=("params",),
    ),
    Drawer(
        "seals_flanges",
        "eng_calc",
        "O-rings, flanges and rings of machines, from tables of the standards. oring_size: dash (AS568 number) or"
        " d1 inner diameter with d2 section, series as568 or metric, count: size of an O-ring, or the nearest "
        "ones. oring_select: kind piston, rod, face_internal or face_external, D (bore, rod, or groove of a face "
        "seal), p, moving, gap or hole and shaft zones, series, d2, both_sides: O-ring, hardness for the "
        "pressure, back-up rings and groove. oring_gap: p, gap (bore minus piston), moving, silicone: extrusion, "
        "that is the pressure held by 70 and 90 Shore and by a back-up ring. oring_groove: dash or d1 and d2, "
        "kind, D, depth, width, moving, swell: check of a groove already drawn (squeeze, fill, stretch). "
        "oring_material: fluid, t_min, t_max, moving: NBR, HNBR, FKM, EPDM, VMQ, PTFE. sae_flange: size or Q with"
        " v_max, p, series 3000 or 6000: four-bolt flange of ISO 6162, holes, screws, O-ring, opening force. "
        "square_flange: size or Q with v_max, p: square flange of ISO 6164, 250 and 400 bar. pn_flange: DN with "
        "PN, p, or a measured D or bolt_circle: pipe flange of EN 1092-1, PN 6 to 100. flange_bolts: p, D_seal, "
        "bolt, n, class: force that opens a flange or a cover, preload and torque. threaded_sleeve: size, class "
        "3000 or 6000: sleeve to weld, ASME B16.11. eye_bolt: mass, n, angle_deg from the vertical: eye bolt of "
        "DIN 580. lip_seal: d of the shaft, n, material NBR or FKM, count: size ISO 6194, speed, friction.",
        (
            "oring_size",
            "oring_select",
            "oring_gap",
            "oring_groove",
            "oring_material",
            "sae_flange",
            "square_flange",
            "pn_flange",
            "flange_bolts",
            "threaded_sleeve",
            "eye_bolt",
            "lip_seal",
        ),
        fields=("params",),
    ),
    Drawer(
        "standard_parts",
        "eng_calc",
        "Standard parts to design around (D196): sizes of ISO, IEC, DIN and NEMA. Put the inputs in params, SI or"
        " [value, unit]. circlip: shaft or bore, heavy, Re (30 to 70 MPa for a printed plastic), edge, layers, F:"
        " ring and groove of DIN 471 and 472, load of the groove. motor_frame: frame NEMA23 or IEC80 to IEC315M, "
        "mount B5, B14, B3, poles, torque: shaft, key, face, feet. screw_space: size M2 to M36, head hex, socket,"
        " countersunk, button or low_head, tool, material: head, nut, washer, holes, counterbore, room for the "
        "spanner. bearing_size: designation (6204, NU210, 22210, HK2020), or d with D_max, C_needed and type "
        "(ball, linear, cylindrical_roller, spherical_roller, self_aligning_ball, needle, drawn_cup, "
        "crossed_roller, toroidal_roller, thin_ball, miniature_ball). gearbox_heat: P_in, efficiency, area, wall,"
        " k_wall, T_max, inner_volume, lubricant: temperature, oil or grease, pressure. part_size: standard and "
        "size, or search (torx, flange, self-locking, set): 200 standards of screws, nuts, washers, pins, plugs, "
        "springs, hydraulic and electric parts. thread_size: size (M10 or M10x1), grade, force: coarse and fine "
        "pitches, drill, stress area, strength. set_screw_hold: size, shaft, count, torque, seat, T_needed: "
        "torque held by set screws. case_gasket: section round or rectangular, width, height, hardness, squeeze, "
        "length, screws, flange_width, lip: groove, least flange, force, screw "
        "spacing. motor_mount_heat: P, R_motor_air, area, layers [[mm, W/(m "
        "K), name]], R_case_air: temperatures. seat_pressure: size, head, washer normal, large or none, count, F "
        "or torque, material or p_allow: pressure under the head.",
        (
            "circlip",
            "motor_frame",
            "screw_space",
            "bearing_size",
            "gearbox_heat",
            "part_size",
            "thread_size",
            "set_screw_hold",
            "case_gasket",
            "motor_mount_heat",
            "seat_pressure",
        ),
        fields=("params",),
    ),
    Drawer(
        "semifinished_parts",
        "eng_calc",
        'Semi-finished products and parts by standard (D212). Params SI or [value, "unit"]. stock_weight: shape '
        "(round, hexagon, flat, tube, square_tube, angle, sheet, disc, ring...), its sizes, length, count, "
        "material or density, bar_length, kerf, price: weight, bars to buy. involute_spline: reference_d, module,"
        " teeth, T, length, p_allowed, pin: sizes of shaft and hub, size over pins, pressure. spring_wire: grade "
        "SL, SM, SH, d, stress, load static or dynamic: strength of the wire, stress allowed. blind_rivet: d, "
        "sheets [t, ...], F_shear, F_pull, shear_each, pull_each (sheet of the maker), safety, grip_max: number, "
        "hole, grip, pitch. stainless_screw: size, class 50, 70 or 80, mu, use, F: torque and preload of A2 and "
        "A4 screws.",
        (
            "stock_weight",
            "involute_spline",
            "spring_wire",
            "blind_rivet",
            "stainless_screw",
        ),
        fields=("params",),
    ),
    Drawer(
        "gear_units",
        "eng_calc",
        "Whole gear units of every family, metal or printed (D197). Put the inputs in params, SI or [value, "
        "unit]. gearbox_interface: size, ratios, motor, motor_torque, output_shaft, output_frame, T_rated, "
        "service_factor: code, faces, key, checks. gear_train: T1 or P, n1, ratio, layout parallel, inline or "
        "right_angle, material1, hours: every stage, torque, play. plastic_worm: m, z1, z2, T2, n1, wheel, "
        "lubrication, hours: efficiency, self-locking, stress, heat. compound_planetary: z_sun, z_planet, "
        "z_ring_fixed, z_ring_out, z_planet_out, planets, T_in: ratio, assembly, efficiency both ways. "
        "shaft_mounted: T, arm, d, D, length, mount key or shrink_disc: torque arm, key or clamp, hollow shaft. "
        "overhung_load: T, D, element gear, chain, v_belt, x, span, C, n: radial load, bearings, life. "
        "friction_drive: T_out, r_out, r_min, r_max, mu, width: pressing force, range of ratios, sliding. "
        "ratchet_pawl: T, D, teeth, b, material: stress of the teeth. rack_pinion: F or mass, m, z, v, b, "
        "material1: torque, strength. design_rules: topics (gears, screws, bearings, housing, printing...) or "
        "search: practical rules of a design.",
        (
            "gearbox_interface",
            "gear_train",
            "plastic_worm",
            "compound_planetary",
            "shaft_mounted",
            "overhung_load",
            "friction_drive",
            "ratchet_pawl",
            "rack_pinion",
            "design_rules",
        ),
        fields=("params",),
    ),
    Drawer(
        "belts",
        "eng_calc",
        "Belts chosen from the ratings of the makers (D201). Put the inputs in params, SI or [value, unit].  "
        "gearbox_selection: T_load, ratio, J_load, J_motor, hours_per_day, starts_per_hour: service factor. "
        "timing_belt_select: profile (GT3 2M, HTD 5M, T5, AT10...), P or T1, n1, z1, z2 or ratio, center, width, "
        "service: width, belt teeth, centre distance, safety. v_belt_select: profile (Z A B C SPZ SPA SPB SPC "
        "XPZ...), P, n1, d1, d2 or ratio, center, service: number of belts, length, grooves, force on the shafts."
        " chain_drive: pitch, z1, z2, n1, P, center, breaking_load: links, speed, pull, safety.",
        (
            "gearbox_selection",
            "timing_belt_select",
            "v_belt_select",
            "chain_drive",
        ),
        fields=("params",),
    ),
    Drawer(
        "machine_elements",
        "eng_calc",
        "Machine elements of the handbooks. universal_joint: angle_deg, n, T, J; angle2_deg and yokes for two "
        "joints: ripple of speed, torque, bending moment. geneva_wheel: slots, centre, n, J, T_load, pin_d: "
        "sizes, time of turn and rest, acceleration, force on the pin. shock_absorber: mass, v (or drop; or J, "
        "omega, radius), force, stroke or deceleration_max, per_hour: energy, force, effective mass. gas_spring: "
        "mass, cog, lid_point, frame_point [x, y] from the hinge, open_deg, handle, springs, force: gas spring of"
        " a lid, force of the hand. leaf_spring: F or deflection, length, b, t, leaves, full_leaves, type, "
        "strength: deflection, stiffness, stress. linear_motor: mass, stroke, v, a, dwell, force, incline_deg, "
        "k_force, R, R_th: thrust, rms, current, heat. hydrostatic_pad: load, R, r, supply, mu, gap, n: recess "
        "pressure, oil flow, stiffness, power. magnetic_bearing: turns, pole_area, gap, current or bias, load, "
        "mass: force, N/A, negative stiffness, saturation. face_seal: d_out, d_in, d_balance, pressure, n, "
        "spring_pressure, pv_max, flow: balance, face pressure, pv, heat. slewing_ring: F_axial, F_radial, M, d, "
        "balls, contact_deg, C0, bolts, bolt_circle: worst ball, static safety, bolts, torque. cone_taper: two of"
        " D, d, length with taper (1:20, 7/24) or angle_deg; F; sine_bar; or tilt1_deg, tilt2_deg: cone, sine "
        "bar, compound angle.",
        (
            "universal_joint",
            "geneva_wheel",
            "shock_absorber",
            "gas_spring",
            "leaf_spring",
            "linear_motor",
            "hydrostatic_pad",
            "magnetic_bearing",
            "face_seal",
            "slewing_ring",
            "cone_taper",
        ),
        fields=("params",),
    ),
    Drawer(
        "drive_parts",
        "eng_calc",
        'Bought parts of a machine (D213). Params SI or [value, "unit"]. flexure: kind leaf, cross_pivot, notch '
        "(r), parallel_guide (travel or force), E, b, t, length, angle_deg or moment, stress_allowed: stiffness, "
        "stress. locking_assembly: d, D, length, p_shaft or screws, screw_force, cone_deg; T, F_axial, hub_yield,"
        " hub_D: torque held, hub needed. bonded_hub: d, length, shear, gap, gap_factor, T_factor, moving, "
        "safety, T: torque held by a retaining compound. freewheel: T, rollers, roller_d, roller_length, ring_d, "
        "wedge_deg, mu, p_allowed: pressure, locking. coupling_choice: T or P with n, driver, driven, "
        "starts_per_hour, T_ambient, misalignment, backlash, torsion_soft: size and kind. ball_transfer: mass, "
        "length, width of the load, load_each, table_length, table_width, surface: pitch, load, number. "
        "rotary_actuator: kind rack (D, pinion_d) or vane (vane_d, shaft_d, vane_width), p, angle_deg, time, J, "
        "T, energy_allowed: torque, air, energy at the stop. positioning_error: travel, pitch_error (on 300 mm), "
        "backlash, encoder_step, abbe_offsets with angles_urad, dT, force with stiffness, allowed: error budget. "
        "trolley_drive: mass, speed, driven_share or pressed_force, mu, slope_percent, acceleration, wheel_d: "
        "pull, grip, power. bearing_grease: kind, d, D, B, n, T, vertical, dirty: interval, quantity. "
        "bearing_clearance: d, D, class C3 (kind ball or cylindrical_roller) or clearance_min, clearance_max; "
        "shaft_over_max, housing_over_max, dT: clearance at work.",
        (
            "flexure",
            "locking_assembly",
            "bonded_hub",
            "freewheel",
            "coupling_choice",
            "ball_transfer",
            "rotary_actuator",
            "positioning_error",
            "trolley_drive",
            "bearing_grease",
            "bearing_clearance",
        ),
        fields=("params",),
    ),
    Drawer(
        "thermal_plants",
        "eng_calc",
        "Thermal plants: combustion, furnaces, steam, cold, drying. fuel_analysis: C, H, O, N, S, moisture, ash "
        "(shares by mass), LHV, excess_air or O2_dry, T_gas: air, smoke, CO2, efficiency of a boiler. "
        "furnace_balance: charge_flow, cp, T_out, T_inside, walls [{area, layers [[thickness, k]]}], openings, "
        "fuel_efficiency: fuel power, wall faces. steam_line: flow, pressure (absolute), T, v or D, length, "
        "fittings, loss, pipe_mass: pipe, pressure drop, condensate, traps. flash_steam: flow, pressure, "
        "pressure_after (absolute), T: flash steam, condensate line, separator. cold_room: size, U, T_inside, "
        "T_outside, goods, T_goods, people, lights, fans, hours: refrigerating power of a cold store. "
        "cooling_tower: flow, T_hot, T_cold, T_wet, air_ratio, cycles: Merkel number, air, evaporation, make-up "
        "water. absorption_cooling: cooling, T_heat, T_cold, T_sink, COP: heat needed and rejected, ideal limit. "
        "dust_exhaust: distance, opening, capture_velocity or flow; duct_velocity, length, cyclone_d, "
        "particle_density: hood, duct, cyclone, fan. phase_change: mode plate, tube or boiling; T_sat, T_wall or "
        "heat_flux, length or d: coefficient, heat flux, condensate, critical flux. drying: area, T_air, RH, v, "
        "water; or dry_mass, moisture_start, moisture_critical, moisture_end: evaporation, drying time. exergy: "
        "stream heat, water or gas; T_heat and power, or pressure, T, flow; T_0: work that can be taken.",
        (
            "fuel_analysis",
            "furnace_balance",
            "steam_line",
            "flash_steam",
            "cold_room",
            "cooling_tower",
            "absorption_cooling",
            "dust_exhaust",
            "phase_change",
            "drying",
            "exergy",
        ),
        fields=("params",),
    ),
    Drawer(
        "strength_vibration",
        "eng_calc",
        "Strength and vibration beyond the simple beam. curved_beam: shape, r_inner, h, b (or d; web, flange_h; "
        "b_outer), M or F with arm, strength: stress inside and outside the curve. plate_buckling: a, b, t, E, "
        "edges, stress, shear, bending, yield: critical stresses, safety, effective width. cylinder_buckling: D, "
        "t, length, E, F, M, p_external, T: loads at which a thin cylinder buckles. plastic_beam: shape, sizes, "
        "yield; length, support, load, F or q, a: plastic moment and collapse load. weld_fatigue: FAT, "
        "stress_range with cycles or spectrum [[range, cycles]], thickness: damage, life, range allowed. "
        "tilting_pad: load, pads, length, width, speed, mu, pivot: oil film, friction, oil flow, warming. "
        "pipe_flexibility: D, t, E, alpha, dT, length, shape L, Z or U, leg: expansion, leg needed, force on the "
        "anchors. sandwich_panel: span, width, face_t, core_t, E_face, E_core, G_core, F or q, load, support: "
        "deflection, faces, core, wrinkling. machine_isolation: mass, n, isolation or stiffness, mounts, damping,"
        " unbalance: rubber mounts, force passed, swing. mass_chain: masses, springs, dampers, forces, frequency:"
        " natural frequencies and forced vibration of several masses. riveted_joint: F, d, rows, per_row, pitch, "
        "edge, t, rivet_shear, plate_strength, shear_planes: strength, weakest part, efficiency.",
        (
            "curved_beam",
            "plate_buckling",
            "cylinder_buckling",
            "plastic_beam",
            "weld_fatigue",
            "tilting_pad",
            "pipe_flexibility",
            "sandwich_panel",
            "machine_isolation",
            "mass_chain",
            "riveted_joint",
        ),
        fields=("params",),
    ),
    Drawer(
        "gears_mechanisms",
        "eng_calc",
        'Gears and mechanisms (D214). Params SI or [value, "unit"]. involute_function: angle_deg, or inv, or '
        "base_d with at_d; tooth_thickness at thickness_d. gear_accuracy: m, z, b, grade or v: tolerances of "
        "pitch, profile, helix, run-out. spiral_bevel: z1, z2, T, d_mean, spiral_deg, pinion_hand, "
        "gear_spiral_deg (hypoid): forces. face_gear: m, z1, z2, pressure_deg: inner and outer radius of the "
        "teeth. gear_differential: T, ratio, n, lock or bias, track, radius, grip_left, grip_right, wheel_r: "
        "wheels. intermittent_gear: teeth_full, teeth_cut or stops, z2, sectors, n1, J: step, stop, shock. "
        "ribbed_belt: profile PH to PM, P, n1, d1, d2, C, rib_force: ribs, length, load on shafts. belt_path: "
        'pulleys [[x, y, d, "outside"], ...] counterclockwise, length_wanted, move, direction_deg: length, wraps,'
        " tensioner. link_chain: d, grade 80 or 100, load, legs, angle_deg, pockets, T: working load, pocket "
        "wheel. toggle_linkage: a, b, angle_deg, F or F_out, mu, pin_d, area; or ratio with a (pantograph): gain,"
        " stroke. earth_data: latitude_deg, altitude: g, radii, length of a degree, mass, rotation. mixing: "
        "contents, wanted, amount, prices; or amounts: parts of a mixture.",
        (
            "involute_function",
            "gear_accuracy",
            "spiral_bevel",
            "face_gear",
            "gear_differential",
            "intermittent_gear",
            "ribbed_belt",
            "belt_path",
            "link_chain",
            "toggle_linkage",
            "earth_data",
            "mixing",
        ),
        fields=("params",),
    ),
    Drawer(
        "machines_processes",
        "eng_calc",
        "Machines, processes and quality of production. compressor_stages: flow, p1, p2, T1, T_max, stages, "
        "clearance, speed: stages, power, temperatures, cylinder. fan_laws: flow, pressure, n, D; n2, D2, "
        "density2: type of fan, power, new point, noise. water_turbine: head, flow, n, jets, suction_head: "
        "Pelton, Francis or Kaplan, wheel, jets, cavitation, runaway. fluid_coupling: power, n1, slip, D, J, "
        "start_load: size, slip, heat, start. piston_pump: cylinders, bore, stroke, n, pressure, suction_length, "
        "suction_d: flow, ripple, air vessel, suction. grinding: type, wheel_d, wheel_b, wheel_n, work_d, "
        "work_length, work_v, depth, stock: power, force, heat, time. forging: type upset, strip or die; d, h, "
        "h_end, flow_stress, friction, ram_mass: force, work, blows. gear_cutting: process hobbing, shaping or "
        "broaching; m, z, b, hob_d, v, feed; pitch, rise, teeth_cut, length: time, force. control_chart: data, "
        "type xbar_r, individuals, p or c, sizes, low, high: limits, signals, Cpk. acceptance_sampling: AQL, "
        "LTPD, alpha, beta, lot; or n and c: sampling plan, chance to accept. steam_cycle: p_boiler, T_boiler, "
        "p_condenser, p_reheat, p_bleed, power, gas_power: efficiency, steam, fuel, combined cycle.",
        (
            "compressor_stages",
            "fan_laws",
            "water_turbine",
            "fluid_coupling",
            "piston_pump",
            "grinding",
            "forging",
            "gear_cutting",
            "control_chart",
            "acceptance_sampling",
            "steam_cycle",
        ),
        fields=("params",),
    ),
    Drawer(
        "conveying_lifting",
        "eng_calc",
        "Machines that move goods and people; water and load of a fire. belt_conveyor: flow, v, length, lift, "
        "density, width, trough_deg, belt_strength: section, filling, pull, power. screw_conveyor: density, D, "
        "pitch, n, filling, length, lift, resistance: flow, power, torque, largest speed. roller_conveyor: "
        "item_mass, item_length, roller_pitch, roller_d, slope_deg; v, length, spacing: rollers, slope by "
        "gravity, motor. pneumatic_conveying: flow, D, length, lift, bends, particle_d, particle_density, "
        "air_velocity: air speed, pressure, blower. lift_hoist: car_mass, load, v, balance, wrap_deg, "
        "groove_friction, ropes, rope_force, sheave_d: counterweight, traction, motor. crane_drives: load, "
        "v_hoist, falls, drum_d; crane_mass, v_travel, wheels, driven, wheel_d, rail_width: motors, drum, wheels "
        "on the rail. train_run: mass, v, gradient (per mille), curve_radius, A, B, C, driven_mass: resistance, "
        "pull, power, adhesion. fire_water: density (mm/min), area, head_area, K; hydrants; height, pipe_length, "
        "pipe_d, duration: sprinklers, pump, tank. fire_load: materials [{mass, LHV, burning}], area, risk, "
        "protection, openings, height: fire load, wood equivalent, power.",
        (
            "belt_conveyor",
            "screw_conveyor",
            "roller_conveyor",
            "pneumatic_conveying",
            "lift_hoist",
            "crane_drives",
            "train_run",
            "fire_water",
            "fire_load",
        ),
        fields=("params",),
    ),
    Drawer(
        "printed_gearboxes",
        "eng_calc",
        "Printed gearboxes as a product line (D200). Put the inputs in params, SI or [value, unit].  "
        "gearbox_series: a and b (centre distances and widths of 1 or 2 stages), ratios, n1, motor_torque, "
        "material1, teeth, hours: teeth and torque of every ratio in one housing. right_angle_series: space, "
        "ratios, n1, motor_torque, material1, shaft1, shaft2, bearing2, span2, overhang2: bevel teeth, torque, "
        "radial load of each ratio. print_shaft: d, section round, D, hex, square, T, M or F with arm, n, "
        "joint_length, print_axis, material: safety. cross_pin: T, shaft_d, shaft_bore, pin_d, hub_d, hub "
        "(filament): pin through shaft and gear, weakest part. print_seal: kind lip or labyrinth, d, n, "
        "interference, lip_thickness; gap, length, oil_head: friction, leak. oil_fill: box, wheels [{at, axis, d,"
        " b}], openings {name: {at, d}}, positions B3 to V6: level, volume. design_name: product (R80) and parts "
        "[{group, name, material, ratio, variant, quantity}], version: codes and file names; or code: its "
        "meaning. ribbed_wall: a, b, F with patch or q, edges, material, deflection_max, load_type, rib_share "
        "(0.5 if moulded), fill, shell: lightest wall, with or without ribs. housing_ribs: inside [x, y, z], "
        "base, seats [{wall (x-, y+ ...), at, d, force}], material, deflection_max; print_axis, fill, shell: "
        "lightest gearbox housing, wall and ribs by the bearing loads, printed without supports.",
        (
            "gearbox_series",
            "right_angle_series",
            "print_shaft",
            "cross_pin",
            "print_seal",
            "oil_fill",
            "design_name",
            "ribbed_wall",
            "housing_ribs",
        ),
        fields=("params",),
    ),
    Drawer(
        "hydraulic_limits",
        "eng_calc",
        "Limit situations of hydraulic systems, with oil or water. line_shock: fluid (mineral_oil, water, "
        "water_glycol, oil_water_emulsion, synthetic), Q or v, D, t_wall, L, p, closing_time, p_limit, air: water"
        " hammer of oil or water, peak, closing time needed, broken column. closed_oil: V, p0 with p1 (oil needed"
        " to press it, energy, flow in time) or dT (pressure of closed oil that is heated), air. pump_suction: Q,"
        " D, L, nu, fittings, lift of the pump above the level, filter_dp, p_tank, altitude, temperature, p_min "
        "absolute: cavitation of the pump, air released, bore and largest lift. valve_cavitation: p1, p2, fluid, "
        "temperature, sigma: cavitation of a valve or hole, back-pressure or steps needed. cylinder_limits: D, d,"
        " p, pull, v, Q, p_limit: pressure multiplied on the closed rod side, empty space behind a load that runs"
        " away. cylinder_cushion: m, v, length, area or D and d, p_drive, angle_deg, p_limit: braking at the end "
        "of the stroke. cylinder_load: m, angle_deg, friction, v with time or distance, F_extra, p: force to "
        "push, lift and accelerate, bore. regenerative_circuit: D, d, Q, p, F: rod side joined to the piston "
        "side. oil_cleanliness: counts or code (ISO 4406), components with p, beta: class of the oil, target, "
        "filter. filter_select: Q, place suction, return or pressure, area_ratio, nu, dp_housing, dp_element, "
        "care, surroundings: size of a filter and loss allowed.",
        (
            "line_shock",
            "closed_oil",
            "pump_suction",
            "valve_cavitation",
            "cylinder_limits",
            "cylinder_cushion",
            "cylinder_load",
            "regenerative_circuit",
            "oil_cleanliness",
            "filter_select",
        ),
        fields=("params",),
    ),
    Drawer(
        "hydrogen",
        "eng_calc",
        "Hydrogen from water to the sockets of a house. Pressures are absolute. electrolyzer: type pem or "
        "alkaline, cells, I or mass with time, V_cell, area, auxiliary (kWh/kg): hydrogen, power, water, "
        "heat. hydrogen_drying: p, temperature, dew_point, rate: water to remove. hydrogen_compression: p1, "
        "p2, stages, rate: work, outlet temperature. hydrogen_storage: mass or volume, p, p_min, consumption:"
        " tank, energy, duration. hydrogen_gas: p, temperature, mass or volume: density, energy. "
        "hydrogen_engine: four strokes, 100 % hydrogen; power, or bore and stroke; n, lambda (air ratio, "
        "about 2.2), injection port or direct, brake_efficiency: displacement, bore, consumption; its afr, "
        "lhv and mixture_gas_constant (gas_constant) go to cylinder_pressure. hydrogen_injector: "
        "fuel_per_cycle, n, p, window_deg: hole. generator_set: power, power_factor, V, f, poles, phases, "
        "starting_power: speed, current, power of the engine. fuel_cell: cells, I or power: hydrogen, heat. "
        "hydrogen_leak: d with p, or rate; volume of the room, air_flow: ventilation, time to the 4 % that "
        "burns. hydrogen_chain: energy_out or energy_in: how much comes back, compared with a battery. microturbine: "
        "power, or impeller_diameter of a turbocharger, fuel hydrogen, methane, propane, diesel or ethanol, "
        "pressure_ratio, turbine_inlet, compressor_efficiency, "
        "turbine_efficiency, recuperator (0 without), heat_loss, time: efficiency, "
        "consumption with every fuel, hot water, wheel, rpm.",
        (
            "electrolyzer",
            "hydrogen_drying",
            "hydrogen_compression",
            "hydrogen_storage",
            "hydrogen_gas",
            "hydrogen_engine",
            "hydrogen_injector",
            "generator_set",
            "fuel_cell",
            "hydrogen_leak",
            "hydrogen_chain",
            "microturbine",
        ),
        fields=("params",),
    ),
    Drawer(
        "home_energy",
        "eng_calc",
        "Energy for a house: what each way costs and gives. Prices are asked to the user, in any currency for"
        " each kWh or kg. fuel_generator: power, fuel (propane, methane, hydrogen, diesel, kerosene, petrol, "
        "ethanol, wood_pellet) and one of efficiency, consumption, volume_consumption; stock, time, "
        "fuel_price: efficiency, kg for each kWh, duration. energy_loop: stages [[name, efficiency], ...], "
        "energy: how much comes back when a generator feeds the machine that makes its own fuel (always less "
        "than it started with). hydrogen_source: source water, methane, methane_steam, ammonia or "
        "hydrogen_sulfide, mass, generator_efficiency: least energy to free hydrogen, compared. cogeneration:"
        " power, electric_efficiency, heat_efficiency, hours, gas_price, electricity_price, used_heat, cost: "
        "saving, payback. energy_cost: options [{name, cost, energy, used_share, sell_price, upkeep, "
        "fuel_cost, life, incentive, yearly_loss}], electricity_price, rate: cost of a kWh, payback, best. "
        "micro_hydro: Q, H, efficiency: power of a stream. biogas: feed [[name, kg a day, volatile share, m3 "
        "of methane for each kg], ...]: gas, electricity, digester. heat_to_power: type thermoelectric, "
        "stirling, orc or steam, heat, hot, cold: power from a stove or waste heat. year_balance: sources "
        "{name: 12 kWh}, consumption, electricity_price: months without enough energy. pv_simulation: "
        "latitude, longitude, power, tilt_deg, azimuth_deg, consumption (kWh a year), profile (24 hours), battery (kWh): "
        "photovoltaic production of any place on the Earth, month by month, best tilt, share of the consumption, "
        "panels needed. battery_bank: count, "
        "energy_each, voltage, V_min, I_recommended, I_max, load_power, charge_current, daily_use: current, batteries needed, "
        "hours, days, short circuit. dc_line: power with the lowest voltage, or current; length, limit_percent, ampacity, "
        "parallel: section of a direct-current cable, drop, fuse.",
        (
            "fuel_generator",
            "energy_loop",
            "hydrogen_source",
            "cogeneration",
            "energy_cost",
            "micro_hydro",
            "biogas",
            "heat_to_power",
            "year_balance",
            "pv_simulation",
            "battery_bank",
            "dc_line",
        ),
        fields=("params",),
    ),
    Drawer(
        "engine_design",
        "eng_calc",
        "Parts of a two-stroke or four-stroke piston engine, to design one from bore and stroke. "
        "two_stroke_ports: bore, stroke, rod, n and for exhaust, transfer and intake the opening (exhaust_deg, "
        "transfer_deg, intake_deg) or the height, and the width; intake_type, chamber_volume: heights of the "
        "ports from the crank angles, time-area against the usual values, width needed, blowdown, trapped "
        "compression. crankcase_pump: volume or ratio, n, transfer_area: primary compression, reeds. "
        "expansion_chamber: exhaust_deg, n, inlet_diameter or port_area: every length and diameter of the tuned "
        "exhaust. piston_design: bore, p, material, heat: crown, skirt, play when cold. piston_pin: p with bore, "
        "or force; d: size, stress. piston_rings: bore: section, end gap. connecting_rod: p with bore, stroke, "
        "rod, n, reciprocating_mass: I-section, buckling, fatigue, bolts. crankshaft: p with bore, stroke, rod, "
        "span, p_torque at angle_deg: pin, webs, journals, stresses. flywheel_size: inertia, or energy_swing with"
        " fluctuation; n, D: width, mass, burst speed. cylinder_head: bore, p, studs: thickness, studs. "
        "engine_cooling: power, efficiency, type water or air: coolant, radiator, fins. Power and pressure come "
        "from the drawer piston_engines. fuel_injector: power, bsfc (g/kWh), injectors, n, duty, dp, flow_rated: "
        "injector size, pulse, fuel pump.",
        (
            "two_stroke_ports",
            "crankcase_pump",
            "expansion_chamber",
            "piston_design",
            "piston_pin",
            "piston_rings",
            "connecting_rod",
            "crankshaft",
            "flywheel_size",
            "cylinder_head",
            "engine_cooling",
            "fuel_injector",
        ),
        fields=("params",),
    ),
    Drawer(
        "shelter_water",
        "eng_calc",
        "Air of a closed shelter and rain water. shelter_air: people, volume, air_per_person (m3/h) or air_flow, "
        "co2_limit (0.01 for 1 %), equipment (W of servers), outside, inside_limit, wall_loss: CO2 reached, time "
        "without air, heat, temperature. overpressure_valve: flow with dp, or area of the leaks: openings that "
        "keep the over-pressure. carbon_filter: flow, area, depth or residence_time; concentration, capacity, "
        "rate_constant: activated carbon, contact time, life. filter_train: flow, stages [[name, Pa, at this "
        "flow, exponent], ...], overpressure, duct_loss: pressure and power of the fan. fallout_decay: rate at "
        "time, at, stay_from, stay_to, shelter_factor: rule of seven and ten. rain_tank: roof_area, monthly_rain "
        "(12 values in mm), rainy_days, tank, daily_use, dry_days: water collected, share covered, roof needed. "
        "water_disinfection: volume with residual, demand, product_share: chlorine; or flow with uv_nominal_flow:"
        " ultraviolet. pressure_tank: flow, p_on, p_off, starts_per_hour: tank of a water pump. fan_duct: curve "
        "[[m3/s, Pa], ...] or p_max and Q_max, fans, outlet_area, loss_coefficient, target_speed: working point "
        "of a fan with its duct, air speed. dhw_storage: people or draws, power, T_store, T_cold: hot water "
        "store.",
        (
            "shelter_air",
            "overpressure_valve",
            "carbon_filter",
            "filter_train",
            "fallout_decay",
            "rain_tank",
            "water_disinfection",
            "pressure_tank",
            "fan_duct",
            "dhw_storage",
        ),
        fields=("params",),
    ),
)

_BY_NAME = {d.name: d for d in DRAWERS}


def toolset() -> str:
    """The set of tools that tools/list shows, from OCE_MATH_TOOLSET (default `drawers`)."""
    value = os.environ.get(ENV, "").strip() or "drawers"
    if value not in TOOLSETS:
        raise ValueError(f"{ENV}={value!r}: use one of {', '.join(TOOLSETS)}")
    return value


def _eng_keys(ops: tuple[str, ...]) -> str:
    from .options import key_text
    from .tools import eng_calc  # noqa: F401  (fills OPS)
    from .tools.eng_base import OPS

    parts = [f"{op}: {key_text(op, sorted(OPS[op][1]))}" for op in ops]
    return (
        " Keys of params by operation, with the values allowed for a text: "
        + "; ".join(parts)
        + "."
    )


def build(d: Drawer) -> dict[str, Any]:
    """Schema of a drawer, from the schema of its parent tool."""
    parent = schemas.get_tool(d.parent)
    if not d.ops:
        return json.loads(json.dumps(parent))
    props: dict[str, Any] = parent["parameters"]["properties"]
    keep = ["operation", *d.fields]
    if "show_steps" in props:
        keep.append("show_steps")
    out_props: dict[str, Any] = {}
    for key in props:
        if key not in keep:
            continue
        spec = json.loads(json.dumps(props[key]))
        if key == "operation":
            spec["enum"] = list(d.ops)
        out_props[key] = spec
    description = d.description
    if d.parent == "eng_calc":
        out_props["params"]["description"] = (
            'Inputs of the operation: a number in the SI unit, or [value, "unit"]. The keys of '
            "every operation are in the tool description."
        )
        description += _ENG_INPUTS + _eng_keys(d.ops)
    required = [r for r in parent["parameters"].get("required", []) if r in out_props]
    params: dict[str, Any] = {"type": "object", "properties": out_props}
    if required:
        params["required"] = required
    return {"name": d.name, "description": description, "parameters": params}


def build_all() -> list[dict[str, Any]]:
    return [build(d) for d in DRAWERS]


def dumps(tools: list[dict[str, Any]]) -> str:
    """Text of drawers.json: the same bytes every time for the same tools."""
    return json.dumps(tools, ensure_ascii=False, indent=2) + "\n"


@cache
def _drawer_tools() -> tuple[dict[str, Any], ...]:
    text = resources.files("oce_math_mcp").joinpath("drawers.json").read_text(encoding="utf-8")
    return tuple(json.loads(text))


def drawer_schema(name: str) -> dict[str, Any] | None:
    for t in _drawer_tools():
        if t["name"] == name:
            return t
    return None


_FROM_ENV = (-1,)


def listed_tools(
    which: str | None = None, chosen: tuple[int, ...] | None = _FROM_ENV
) -> list[dict[str, Any]]:
    """The tools of tools/list: the drawers of the chosen levels (D123), or the 10 classic tools.

    `chosen` is a tuple of level numbers, None for every level, or omitted to read OCE_MATH_LEVELS.
    """
    from . import levels

    which = which or toolset()
    if chosen == _FROM_ENV:
        chosen = levels.selected()
    if which == "classic":
        if chosen is not None:
            raise ValueError(
                f"{levels.ENV} lists drawers: it does not work with {ENV}=classic "
                f"(use {levels.ENV}=0 or unset it)"
            )
        return schemas.load_tools()
    if which == "auto":  # D175: three tools, the model searches the rest
        from . import auto

        tools = [*auto.TOOLS, schemas.get_tool("math_eval")]
        return [json.loads(json.dumps(t)) for t in tools]
    names = levels.tool_names(chosen)
    return [
        json.loads(json.dumps(t)) for t in _drawer_tools() if names is None or t["name"] in names
    ]


def listed_names(which: str | None = None) -> list[str]:
    return [t["name"] for t in listed_tools(which)]


def dump(fmt: str = "mcp", which: str | None = None) -> str:
    """Schemas of the listed tools for --dump-schemas: MCP or OpenAI function format."""
    tools = listed_tools(which)
    if fmt == "openai":
        tools = [{"type": "function", "function": t} for t in tools]
    elif fmt != "mcp":
        raise ValueError("unknown format: use 'mcp' or 'openai'")
    return json.dumps(tools, ensure_ascii=False, indent=2)


def markdown_table() -> str:
    """Table of the drawers for the spec (between the DRAWERS-START/END markers)."""
    tools = build_all()
    rows = [
        "<!-- DRAWERS-START -->",
        "| Tool | Computed by | Operations | Characters of the schema |",
        "|---|---|---|---|",
    ]
    for d, t in zip(DRAWERS, tools, strict=True):
        ops = ", ".join(f"`{op}`" for op in d.ops) if d.ops else "all"
        size = len(json.dumps(t, ensure_ascii=False))
        rows.append(f"| `{d.name}` | `{d.parent}` | {ops} | {size} |")
    total = len(json.dumps(tools, ensure_ascii=False))
    rows.append(f"| **{len(tools)} tools** | | | **{total}** |")
    return "\n".join(rows) + "\n"


def parent_of(name: str) -> str:
    """Computation tool of a name: a drawer or one of the 10 tools. Unknown name: ToolError."""
    d = _BY_NAME.get(name)
    if d is not None:
        return d.parent
    if name in schemas.tool_names():
        return name
    raise ToolError(
        "INVALID_ARGUMENT",
        f"Unknown tool '{name}'. Available tools: {', '.join(listed_names())}.",
        schemas.EXAMPLES["math_eval"],
    )


def homes(operation: str) -> list[str]:
    """The drawers (or whole tools) that have an operation, in the order of DRAWERS."""
    out: list[str] = []
    for d in DRAWERS:
        ops = d.ops or tuple(
            schemas.get_tool(d.parent)["parameters"]["properties"]
            .get("operation", {})
            .get("enum", ())
        )
        if operation in ops:
            out.append(d.name)
    return out


def example(name: str) -> str:
    """A call of the drawer: the example of the parent when its operation is in the drawer."""
    d = _BY_NAME.get(name)
    base = schemas.EXAMPLES.get(name if d is None else d.parent, schemas.EXAMPLES["math_eval"])
    if d is None or not d.ops or json.loads(base).get("operation") in d.ops:
        return base
    call: dict[str, Any] = {"operation": d.ops[0]}
    if d.parent == "eng_calc":
        call["params"] = {}
    return json.dumps(call)


def check(name: str, args: Any) -> None:
    """Checks a call of a split drawer against its own schema (operation, fields, types).

    An operation of another drawer gets the name of that drawer: the model learns where to go,
    instead of a bare refusal (the closure messages of the earlier assistant's drawers).
    """
    d = _BY_NAME.get(name)
    if d is None or not d.ops:
        return
    schema = drawer_schema(name) or build(d)
    ex = example(name)
    if isinstance(args, dict):
        op = args.get("operation")
        if isinstance(op, str) and op not in d.ops:
            where = [h for h in homes(op) if h != name]
            if where:
                tools = " or ".join(f"'{w}'" for w in where)
                raise ToolError(
                    "INVALID_ARGUMENT",
                    f"Operation '{op}' is not in tool '{name}': call tool {tools} with "
                    f"operation '{op}'. Operations of '{name}': {', '.join(d.ops)}.",
                    ex,
                )
    schemas.validate_schema(schema, args, ex)
