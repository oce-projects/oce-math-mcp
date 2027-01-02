# Level 16: robotics: robot arms and wheeled robots

[All the levels](README.md). Generated page.

## `robotics`

### `robot_fk`

Robot arm forward kinematics, position of the tool.

In short: robot, q

Keys: params.robot, params.q

```json
{"operation": "robot_fk", "params": {"params": {"robot": {"links": [{"a": 1.0}, {"a": 0.8}, {"a": 0.3}]}, "q": [20.0, 50.0, -30.0]}}}
```

### `robot_jacobian`

Robot arm Jacobian, singularity, joint speeds.

In short: robot, q, qd, wrench

Keys: params.robot, params.q, params.qd, params.wrench [Fx, Fy, Fz, Mx, My, Mz]

```json
{"operation": "robot_jacobian", "params": {"params": {"robot": {"links": [{"a": 0.35, "d": 0.4}, {"a": 0.25, "alpha_deg": 180}, {"joint": "prismatic", "limits": [0.0, 0.3]}, {"d": 0.02}]}, "q": [30.0, -45.0, 0.12, 20.0]}}}
```

### `robot_ik`

Robot arm inverse kinematics, joint angles for a position.

In short: robot, target ([x, y, z] or 4x4), q0, method (auto, closed_form, numeric), lambda, max_iter

Keys: params.robot, params.target ([x, y, z] or 4x4), params.q0 (default zeros), params.method (auto, closed_form, numeric), params.lambda (0.01), params.max_iter (500)

```json
{"operation": "robot_ik", "params": {"params": {"robot": {"links": [{"a": 1.0}, {"a": 0.7}]}, "target": [0.5849, 1.319, 0.0], "q0": [90.0, -60.0]}}}
```

### `robot_dynamics`

Robot arm joint torques, dynamics.

In short: robot with mass, com, inertia; q, qd, qdd

Keys: params.robot with mass, com, inertia; params.q, params.qd, params.qdd

```json
{"operation": "robot_dynamics", "params": {"params": {"robot": {"links": [{"a": 0.5, "mass": 2.0, "com": [-0.25, 0, 0]}, {"a": 0.4, "mass": 2.5, "com": [-0.12, 0, 0]}], "gravity": [0, -9.80665, 0]}, "q": [45, 30]}}}
```

### `trajectory`

Trajectory of a joint or axis, smooth motion profile.

In short: profile (cubic, quintic, trapezoid, cartesian_line), q0, q1, t_f, v0, v1, a0, a1, v_max, a_max, T0, T1, n_points

Keys: params.profile (cubic, quintic, trapezoid, cartesian_line), params.q0, params.q1 (numbers or lists), params.t_f (s), params.v0, params.v1, params.a0, params.a1, params.v_max, params.a_max, params.T0, params.T1 (4x4), params.n_points (11, at most 1000)

```json
{"operation": "trajectory", "params": {"params": {"profile": "quintic", "q0": [0.0, 5.0], "q1": [1.0, -2.0], "t_f": 3.0, "a0": 0.5, "a1": -0.2, "n_points": 31}}}
```

### `mobile_robot`

Wheeled mobile robot odometry, differential drive.

In short: model differential, wheel_radius, track, mode (forward: omega_left, omega_right

Keys: params.model (differential), params.wheel_radius, params.track (m), params.mode: forward (params.omega_left, params.omega_right, rad/s), inverse (params.v m/s, params.omega rad/s), odometry (params.pose [x, y, theta_deg], params.steps list of [omega_left, omega_right, dt], at most 10,000)

```json
{"operation": "mobile_robot", "params": {"params": {"model": "differential", "wheel_radius": 0.05, "track": 0.3, "mode": "forward", "omega_left": 6.0, "omega_right": 9.0}}}
```
