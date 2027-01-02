# Level 19: statistics: tests, intervals, regression, ANOVA, Bayes; geometry, sections, fatigue tests, encoders, plastics

[All the levels](README.md). Generated page.

## `statistics`

### `hypothesis_test`

Hypothesis test, t test, z test, p value.

In short: kind z_mean, t_one_sample, t_two_sample, t_paired, proportion, two_proportions, variance, two_variances, mann_whitney or wilcoxon; data x, y or summaries mean, sd, n (mean1, sd1, n1, ...); mu0, sigma, delta0, p0, sigma0, equal_var, alternative two-sided, less or greater, alpha

Keys: alpha, alternative (two-sided|less|greater), delta0, equal_var, kind (z_mean|t_one_sample|t_two_sample|t_paired|proportion|two_proportions|variance|two_variances|mann_whitney|wilcoxon), mean, mean1, mean2, mu0, n, n1, n2, p0, sd, sd1, sd2, sigma, sigma0, successes, successes1, successes2, x, y

```json
{"operation": "hypothesis_test", "params": {"kind": "t_one_sample", "mean": 10.07, "sd": 1.683, "n": 25, "mu0": 9}}
```

### `confidence_interval`

Confidence interval of a mean or a proportion.

In short: kind mean, proportion (method wilson, wald, clopper_pearson), variance, mean_difference; confidence

Keys: confidence, equal_var, kind (mean|proportion|variance|mean_difference), mean, mean1, mean2, method (wilson|wald|clopper_pearson), n, n1, n2, sd, sd1, sd2, sigma, successes, x, y

```json
{"operation": "confidence_interval", "params": {"kind": "proportion", "successes": 7, "n": 40, "method": "clopper_pearson"}}
```

### `regression`

Linear regression, best line, polynomial fit, R squared.

In short: x (list or rows of predictors), y, x0, intercept, confidence

Keys: confidence, intercept, x, x0, y

```json
{"operation": "regression", "params": {"x": [1, 2, 3, 4, 5, 6, 7], "y": [2.3, 4.1, 6.2, 7.8, 10.4, 11.9, 14.2], "intercept": false}}
```

### `anova`

Analysis of variance between groups.

In short: groups, tukey, alpha

Keys: alpha, groups, tukey

```json
{"operation": "anova", "params": {"groups": [[2.268, 6.342, 3.597, 5.429, 5.451, 4.763], [5.839, 5.818, 5.727, 5.746, 5.474, 6.102, 6.299, 5.995], [5.402, 4.273, 5.279, 5.903, 6.662, 3.83, 5.849]], "tukey": true}}
```

### `chi_square`

Chi-square test of independence or fit.

In short: table (independence, yates) or observed with expected or probabilities

Keys: alpha, expected, observed, probabilities, table, yates

```json
{"operation": "chi_square", "params": {"observed": [18, 22, 30, 30], "probabilities": [0.25, 0.25, 0.25, 0.25]}}
```

### `sample_size`

Sample size for a survey or a test, power.

In short: kind mean, proportion (margin, population), two_means (sigma, delta), two_proportions (p1, p2); power, alpha, alternative

Keys: alpha, alternative (two-sided|one-sided), confidence, delta, kind (mean|proportion|two_means|two_proportions), margin, p, p1, p2, population, power, sigma

```json
{"operation": "sample_size", "params": {"kind": "two_proportions", "p1": 0.85, "p2": 0.76, "power": 0.8, "alpha": 0.05}}
```

### `bayes_conjugate`

Bayes, posterior probability, diagnostic test.

In short: kind beta_binomial, normal_known_variance, gamma_poisson, diagnostic_test (sensitivity, specificity, prevalence)

Keys: a, b, counts, credible, exposure, kind (beta_binomial|normal_known_variance|gamma_poisson|diagnostic_test), mean, mu0, n, prevalence, sensitivity, sigma, specificity, successes, tau0, total, x

```json
{"operation": "bayes_conjugate", "params": {"kind": "diagnostic_test", "sensitivity": 0.99, "specificity": 0.95, "prevalence": 0.01}}
```

### `correlation`

Correlation coefficient of Pearson and Spearman.

In short: x, y, method pearson, spearman or kendall

Keys: alternative (two-sided|less|greater), confidence, method (pearson|spearman|kendall), x, y

```json
{"operation": "correlation", "params": {"x": [9.26, 11.988, 10.832, 8.764, 11.344, 7.1, 11.187, 8.876, 11.263, 10.878, 8.466, 11.057, 10.684, 8.708, 14.002, 11.604, 7.636, 8.024, 10.634, 10.624], "y": [10.664, 6.54, 8.703, 5.77, 10.319, 13.038, 7.342, 12.166, 7.652, 10.709, 9.652, 7.563, 9.553, 7.524, 12.081, 11.339, 14.8, 6.81, 14.478, 10.964]}}
```

### `markov_chain`

Markov chain, steady state, transition probabilities.

In short: P (rows add up to 1), states, start, steps, target: long run, distribution, mean time

Keys: P, start, states, steps, target

```json
{"operation": "markov_chain", "params": {"P": [[0.95, 0.04, 0.01], [0.3, 0.6, 0.1], [0.5, 0, 0.5]], "states": ["ok", "worn", "broken"], "start": "ok", "steps": 10, "target": "broken"}}
```

### `interpolate`

Interpolate between the values of a table, spline.

In short: x, y, at, method pchip, linear, cubic_spline, akima or polynomial, derivative

Keys: at, derivative (yes|no), method (linear|pchip|cubic_spline|akima|polynomial), x, y

```json
{"operation": "interpolate", "params": {"x": [0, 1, 2, 4], "y": [0, 1, 4, 16], "at": [1.5, 3], "method": "cubic_spline", "derivative": "yes"}}
```

### `doe_design`

Design of experiments: factorial plan, fractional, response surface, effects of factors, optimum.

In short: factors {name: [low, high]}, kind full, fractional (runs or generators), levels, box_behnken, central_composite; results of the runs: effects, best settings

Keys: alpha, centre, factors, generators, goal (max|min), kind (full|fractional|levels|box_behnken|central_composite), results, runs, seed

```json
{"operation": "doe_design", "params": {"factors": {"temperature": [200, 220], "speed": [40, 60], "layer": [0.1, 0.2]}, "results": [31, 35, 28, 33, 30, 36, 25, 31]}}
```

### `distribution_fit`

Fit a distribution to data, normality test, outlier, return period, Weibull.

In short: data, kind best, normal, lognormal, weibull, gamma, exponential or gumbel, return_period, limit: fit, normality, outlier

Keys: data, kind, limit, probability, return_period

```json
{"operation": "distribution_fit", "params": {"data": [40, 52, 47, 61, 38, 55, 49, 70, 44, 58, 51, 46], "return_period": 50}}
```

## `shapes_tests`

### `construct_points`

Geometric construction: regular polygon, oval with four arcs, ellipse, tangent lines to circles, golden section, spiral.

In short: kind polygon (sides, d_out, d_in or side), oval (a, b), ellipse (a, b), tangents (centre, r, point or centre2, r2), golden (a), spiral (r, pitch, turns), divide (point, point2, parts): points

Keys: a, b, centre, centre2, count, d_in, d_out, kind (polygon|oval|ellipse|tangents|golden|spiral|divide), parts, pitch, point, point2, r, r2, side, sides, turned_deg, turns

```json
{"operation": "construct_points", "params": {"kind": "polygon", "sides": 6, "d_in": [30, "mm"]}}
```

### `plane_section`

Section of a cone, cylinder or sphere by a plane, conic section, true shape.

In short: solid cone (d, h, d_top), cylinder or sphere, cut_height on the axis, cut_deg: curve, axes, true shape

Keys: count, cut_deg, cut_height, d, d_top, h, solid (cone|cylinder|sphere)

```json
{"operation": "plane_section", "params": {"solid": "cone", "d": [100, "mm"], "h": [150, "mm"], "cut_height": [60, "mm"], "cut_deg": 30}}
```

### `fatigue_test`

Evaluation of fatigue tests, S-N regression, staircase method, survival.

In short: points [[stress, cycles], ...] with N, or staircase [[stress, "fail" or "run"], ...] with step; survival, confidence: stress allowed

Keys: N, confidence, points, staircase, step, survival

```json
{"operation": "fatigue_test", "params": {"points": [[[400, "MPa"], 45000], [[400, "MPa"], 61000], [[350, "MPa"], 130000], [[350, "MPa"], 98000], [[300, "MPa"], 310000], [[300, "MPa"], 420000]], "N": 300000.0}}
```

### `encoder`

Choice of an encoder: pulses per revolution, resolution, frequency.

In short: pulses or bits or resolution, lead or wheel_d, gear_ratio, n_max, f_max, sample_time: step, frequency

Keys: bits, channels (1|2), f_max, gear_ratio, lead, n_max, pulses, resolution, sample_time, wheel_d

```json
{"operation": "encoder", "params": {"resolution": [5, "um"], "lead": [10, "mm"], "n_max": [3000, "rpm"], "f_max": [200, "kHz"]}}
```

### `flat_belt`

Flat belt drive, width, crossed belt.

In short: P, n1, d1, d2, C, mu, pull_per_width or width, crossed: width, length, tensions

Keys: C, E_belt, P, crossed (yes|no), d1, d2, mass_per_area, mu, n1, pull_per_width, service, thickness, width

```json
{"operation": "flat_belt", "params": {"P": [5, "kW"], "n1": [1450, "rpm"], "d1": [160, "mm"], "d2": [400, "mm"], "C": 1.2, "pull_per_width": [10, "N/mm"]}}
```

### `silent_chain`

Silent chain, inverted tooth chain.

In short: P, n1, z1, z2, pitch, C, pull_per_width: wheels, links, width

Keys: C, P, n1, pitch, pull_per_width, service, width, z1, z2

```json
{"operation": "silent_chain", "params": {"P": [30, "kW"], "n1": [3000, "rpm"], "z1": 23, "z2": 46, "pitch": [12.7, "mm"], "C": 0.4, "pull_per_width": [60, "N/mm"]}}
```

### `plastic_cutting`

Machining of plastics: cutting speed, feed, rake angle for POM, PA, PE, PC, PEEK.

In short: material (POM, PA, PE, PC, PEEK, PTFE...), process turning, milling, drilling, d, length: speed, feed, angles

Keys: d, length, material, n_max, process (turning|milling|drilling)

```json
{"operation": "plastic_cutting", "params": {"material": "POM", "process": "turning", "d": [40, "mm"], "length": [100, "mm"]}}
```

### `cycloidal_teeth`

Cycloidal teeth of clocks and old cast gears, epicycloid.

In short: m, z_wheel, z_pinion, rolling_share, pinion_thickness: sizes and points of the faces

Keys: count, m, pinion_thickness, rolling_share, z_pinion, z_wheel

```json
{"operation": "cycloidal_teeth", "params": {"m": [1, "mm"], "z_wheel": 60, "z_pinion": 10}}
```
