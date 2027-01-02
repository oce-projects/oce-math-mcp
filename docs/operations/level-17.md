# Level 17: CNC: tool life, finish, arcs, offsets, threads, 5 axes

[All the levels](README.md). Generated page.

## `cnc`

### `tool_life`

Tool life of Taylor, economic cutting speed.

In short: mode (life: C, n, Vc

Keys: params.mode: life (C, n, Vc m/min), speed (C, n, T min), economic (C, n, tool_change_time min, tool_cost, machine_rate per min)

```json
{"operation": "tool_life", "params": {"params": {"mode": "economic", "C": 400.0, "n": 0.3, "tool_change_time": 2.0, "tool_cost": 6.0, "machine_rate": 1.5}}}
```

### `surface_finish`

Surface roughness from feed and tool radius.

In short: mode (turning: f, r_nose

Keys: params.mode: turning (f feed per rev, r_nose), scallop (R ball radius, stepover or h), chip_thinning (D, ae, fz or h_target)

```json
{"operation": "surface_finish", "params": {"params": {"mode": "chip_thinning", "D": 10.0, "ae": 1.0, "h_target": 0.03}}}
```

### `gcode_arc`

G-code arc G2 G3, centre I J.

In short: start, end, direction G2 or G3, ij or R (negative over 180 deg), tolerance

Keys: params.start, params.end ([x, y]), params.direction (G2 clockwise, G3 counterclockwise), params.ij (centre relative to the start) or params.R (negative for the arc over 180 deg), params.tolerance (0.01)

```json
{"operation": "gcode_arc", "params": {"params": {"start": [10.0, 0.0], "end": [0.0, 10.0], "direction": "G3", "ij": [-10.0, 0.0]}}}
```

### `toolpath_offset`

Tool path offset by the cutter radius.

In short: points (closed polygon), offset, side outside or inside

Keys: params.points (closed polygon, 3 to 10,000 [x, y]), params.offset (tool radius), params.side (outside, inside)

```json
{"operation": "toolpath_offset", "params": {"params": {"points": [[0.0, 0.0], [40.0, 0.0], [40.0, 20.0], [0.0, 20.0]], "offset": 3.0, "side": "outside"}}}
```

### `thread_geometry`

Metric thread: pitch, core diameter, drill for tapping.

In short: size (M1 to M64) or d and P; tool_diameter, kind internal or external, feed_edge

Keys: params.size (M1 to M64, ISO 262 coarse pitch) or params.d, params.P; optional params.tool_diameter, params.kind (internal, external), params.feed_edge

```json
{"operation": "thread_geometry", "params": {"params": {"d": 20.0, "P": 1.5, "kind": "internal", "tool_diameter": 12.0, "feed_edge": 400.0}}}
```

### `five_axis`

Five axis machine angles from the tool direction.

In short: vector (tool axis), kinematics AC or BC, previous [tilt, C]. Cutting data (speeds, feeds, power) are in machine_tools.cnc_machining

Keys: params.vector (tool axis in the part frame), params.kinematics (AC: tilt about X; BC: tilt about Y), params.previous ([tilt, C], default [0, 0])

```json
{"operation": "five_axis", "params": {"params": {"vector": [0.3214, -0.5567, 0.766], "kinematics": "AC", "previous": [35.0, 25.0]}}}
```
