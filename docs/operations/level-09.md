# Level 9: 3D geometry and CAD

[All the levels](README.md). Generated page.

## `geom3d_transforms`

### `vec_ops`

Vectors in space: dot, cross product, norm, angle, distance.

Keys: v1, v2 optional

```json
{"operation": "vec_ops", "params": {"v1": [1, 2, 3], "v2": [3, 2, 1]}}
```

### `angle_between`

Angle between two vectors or lines in space.

In short: v1, v2

Keys: v1, v2

```json
{"operation": "angle_between", "params": {"v1": [1, 0, 0], "v2": [1, 1, 0]}}
```

### `rotate_point`

Rotate a point about an axis.

In short: v1 with axis and angles_deg [angle], or angles_deg [a, b, c] and params.sequence, params.center

Keys: v1 point; axis + angles_deg[0] (Rodrigues) or angles_deg [a, b, c] with params.sequence (default "XYZ", fixed axes in the written order); params.center

```json
{"operation": "rotate_point", "params": {"v1": [1, 0, 0], "angles_deg": [90, 0, 0], "params": {"sequence": "ZYX"}}}
```

### `transform_4x4`

Rotation and translation matrix, homogeneous transformation, inverse.

In short: angles_deg, translation or params.matrices, params.invert, v1

Keys: angles_deg, translation, or params.matrices to compose; params.invert; v1 point to transform

```json
{"operation": "transform_4x4", "params": {"angles_deg": [0, 0, 90], "translation": [1, 2, 3], "v1": [1, 0, 0]}}
```

### `quat_euler`

Quaternion and Euler angles, orientation, rotation conversion.

In short: quat or angles_deg

Keys: quat or angles_deg (sequence params.sequence)

```json
{"operation": "quat_euler", "params": {"quat": [0.9515, 0.03813, 0.1893, 0.2393]}}
```

### `dh_kinematics`

Denavit-Hartenberg forward kinematics.

In short: dh_table

Keys: dh_table rows [a, alpha_deg, d, theta_deg] (classic DH: Rz(theta) Tz(d) Tx(a) Rx(alpha))

```json
{"operation": "dh_kinematics", "params": {"dh_table": [[0.0, 90, 0.5, 10.0], [0.4, 0.0, 0.0, 35.0], [0.05, 90, 0.0, -20.0], [0.0, -90, 0.4, 40.0], [0.0, 90, 0.0, 30.0], [0.0, 0.0, 0.1, -15.0]]}}
```

### `coord_convert`

Cylindrical, spherical and Cartesian coordinates.

In short: v1, coord_from, coord_to

Keys: v1, coord_from, coord_to

```json
{"operation": "coord_convert", "params": {"v1": [1.732, 54.74, 45.0], "coord_from": "spherical", "coord_to": "cartesian"}}
```

## `geom3d_measure`

### `point_plane_distance`

Distance of a point from a plane.

In short: v1, plane_point, plane_normal

Keys: v1, plane_point, plane_normal

```json
{"operation": "point_plane_distance", "params": {"v1": [0, 0, 5], "plane_point": [0, 0, 0], "plane_normal": [0, 0, 2]}}
```

### `line_plane_intersect`

Intersection of a line and a plane.

In short: v1, v2 (direction), plane_point, plane_normal; the others use params: point_line_distance: v1 and params.line_point, line_dir

Keys: v1 point of the line, v2 direction, plane_point, plane_normal

```json
{"operation": "line_plane_intersect", "params": {"v1": [0, 0, 5], "v2": [0, 0, -1], "plane_point": [0, 0, 1], "plane_normal": [0, 0, 1]}}
```

### `point_line_distance`

Distance of a point from a line.

In short: v1 and params.line_point, line_dir

Keys: v1 point, params.line_point, params.line_dir

```json
{"operation": "point_line_distance", "params": {"v1": [0, 3, 0], "params": {"line_point": [0, 0, 0], "line_dir": [1, 0, 0]}}}
```

### `intersect`

Intersection of lines, circles, planes, spheres.

In short: a, b as {type: line with point, dir; plane with point, normal; sphere with center, radius; cylinder with point, axis, radius}

Keys: a, b: objects {"type": "line"/"plane"/"sphere"/"cylinder", ...}

```json
{"operation": "intersect", "params": {"params": {"a": {"type": "sphere", "center": [0, 0, 0], "radius": 2}, "b": {"type": "sphere", "center": [2, 0, 0], "radius": 2}}}}
```

### `solid_properties`

Volume, surface, mass and inertia of a solid: box, cylinder, cone, sphere, tube.

In short: shape cylinder or cone (radius, height), tube (D, d, height), box (size), sphere (radius), flange (D, d, thickness, n_holes, hole_d, pcd), frustum (radius, top_radius, height), torus (ring_radius, radius), ellipsoid (a, b, c), hollow_box (a, b, c, thickness), half_cylinder, prism (points, height), density, length_unit m, cm or mm

Keys: params.shape: cylinder or cone (radius, height), tube (D, d, height), box (size [a, b, c]), sphere (radius), flange (D, d, thickness, n_holes, hole_d, pcd); params.density (kg/m³, optional)

```json
{"operation": "solid_properties", "params": {"shape": "tube", "D": 0.05, "d": 0.04, "height": 1, "density": 7850}}
```

### `section_properties`

Area and second moment of area of a section: rectangle, tube, I profile, section modulus.

In short: shape rectangle (b, h), circle (D), hollow_circle (D, d), rect_tube (b, h, t), i_beam, t_section (flange on top) or c_section (b, h, tf, tw); any other flat outline: polygon_2d of geom3d_sketch

Keys: params.shape (rectangle, circle, hollow_circle, rect_tube, i_beam, t_section, c_section), dimensions

```json
{"operation": "section_properties", "params": {"shape": "i_beam", "b": 100, "h": 200, "tf": 8.5, "tw": 5.6}}
```

### `mesh_properties`

Volume, mass and centre of gravity of an STL mesh.

In short: vertices, faces

Keys: vertices, faces (triangles, indices from 0)

```json
{"operation": "mesh_properties", "params": {"params": {"vertices": [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], "faces": [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]}}}
```

### `composite_properties`

Centre of gravity and inertia of several bodies together.

In short: parts [{shape, sizes, position, op add or subtract}], density: inertia

Keys: parts: list of {"shape", dimensions, "position", "op": "add"/"subtract"}, density optional

```json
{"operation": "composite_properties", "params": {"params": {"parts": [{"shape": "sphere", "radius": 1, "position": [3, 3, 0]}, {"shape": "sphere", "radius": 1, "position": [-3, -3, 0]}]}}}
```

### `point_cloud`

Best plane, circle, sphere or cylinder through measured points, alignment.

In short: points

Keys: 3D points

```json
{"operation": "point_cloud", "params": {"params": {"points": [[0, 0, 0], [0, 0, 1], [0, 1, 0], [0, 1, 1], [1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]]}}}
```

## `geom3d_sketch`

### `pcd_holes`

Positions of holes on a bolt circle, coordinates for drilling.

In short: n, pcd_diameter, start_angle_deg, center, clockwise; polygon_2d (area, centroid, Ix, Iy of any outline): points

Keys: params.n, params.pcd_diameter, params.start_angle_deg (0), params.center ([0, 0]), params.clockwise (false)

```json
{"operation": "pcd_holes", "params": {"params": {"n": 6, "pcd_diameter": 60, "center": [0, 0]}}}
```

### `polygon_2d`

Polygon: area, perimeter, centroid, second moment of area of a section drawn by points.

Keys: points [[x, y], ...]

```json
{"operation": "polygon_2d", "params": {"params": {"points": [[0, 0], [2, 0], [2, 1], [1, 1], [1, 2], [0, 2]]}}}
```

### `circle_3pts`

Circle through three points, radius and centre.

In short: points

Keys: points (3 points, 2D or 3D)

```json
{"operation": "circle_3pts", "params": {"params": {"points": [[1, 0], [0, 1], [-1, 0]]}}}
```

### `arc_fillet`

Fillet radius between two lines, tangent points.

In short: line1, line2, radius

Keys: line1 [[x, y], [x, y]], line2, radius

```json
{"operation": "arc_fillet", "params": {"params": {"line1": [[0, 0], [10, 0]], "line2": [[0, 0], [0, 10]], "radius": 5}}}
```

### `triangle_solve`

Solve a triangle: sides and angles.

In short: three of a, b, c, A, B, C (degrees)

Keys: three values among a, b, c (sides) and A, B, C (angles in degrees)

```json
{"operation": "triangle_solve", "params": {"params": {"a": 3, "b": 4, "c": 5}}}
```

### `curve_points`

Points of a curve for CAD: involute gear, helix, spiral, spline.

In short: curve helix (radius, pitch, turns), involute (base_radius, max_angle_deg), spline (points), parametric (x, y, z, t_range), arc (radius, start_angle_deg, end_angle_deg), circle, ellipse (a, b), n

Keys: curve (helix, involute, spline, parametric, arc, circle, ellipse), curve parameters, n points

```json
{"operation": "curve_points", "params": {"params": {"curve": "parametric", "x": "t", "y": "t**2", "z": "0", "t_range": [0, 1]}}}
```

### `feature_points`

Corner and edge points of a CAD feature.

In short: shape box (size) or cylinder (radius, height), origin, rotation_deg

Keys: shape (box, cylinder), dimensions, origin, rotation_deg

```json
{"operation": "feature_points", "params": {"params": {"shape": "box", "size": [10, 20, 30]}}}
```

### `pattern`

Linear, circular or grid pattern of positions.

In short: kind linear, grid or circular, count, spacing, axis, radius, angle_deg, origin

Keys: kind (linear, grid, circular), count, spacing or angle_deg, axis, origin

```json
{"operation": "pattern", "params": {"params": {"kind": "linear", "count": 3, "spacing": 5, "axis": [0, 1, 0]}}}
```
