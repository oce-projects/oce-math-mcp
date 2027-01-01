# How to name what you design

One scheme for the product, its parts and its files. The operation `design_name` writes and reads these names; `gearbox_interface` gives the
code of a gearbox with its faces and shafts.

## 1. The product

`R80-1-i3-N17-S12K-DA-B3`

| Piece | Meaning | Other values |
|---|---|---|
| `R80` | family and size | P planetary, C helical, W worm, X cycloidal, R right angle (bevel), B belt drive, F frame, M machine, A axis; the size is the one length that never changes in the series, in mm: inside width of the housing, diameter, centre distance |
| `1` | stages | 1 to 4 |
| `i3` | ratio, turns of the motor for one of the output | `i4.941`: the true ratio, not the round one |
| `N17` | face of the motor | `N23`, `I80B14` (IEC 80, flange B14) |
| `S12K` | output shaft 12 mm, with key | `D` instead of `K`: with a flat |
| `DA` | two ends of the output shaft, wheel on side A | `S` one end, `D` two ends; `B` the wheel on the other side: the output turns the other way |
| `B3` | mounting position | B3, B6, B7, B8, V5, V6 |

Rules:

1. From what changes least to what changes most: a list in alphabetical order is then a list by family and size.
2. Only what the buyer chooses goes in the code. Number of teeth, filament, bearings: in the data sheet.
3. Capital letters, digits and hyphens. No spaces, accents, dates or names of people.
4. A code never changes its meaning. New choice, new piece at the end.

## 2. The parts

`R80-30-PINION-I3-PA6CF-v1.0`

| Piece | Meaning |
|---|---|
| `R80` | the product, without its choices: most parts serve all of them |
| `30` | group and number, see below; the same part keeps its number for every ratio and material |
| `PINION` | one English word |
| `I3` | only when the part changes with the ratio; a dot is written P: `I4P941` |
| `PA6CF` | material, when it is printed in more than one |
| `v1.0` | version |

| Group | Parts |
|---|---|
| 10 | housing, covers, feet |
| 20 | input: motor flange, input shaft |
| 30 | gears |
| 40 | output: shafts, spacers, wheels on the shaft |
| 50 | bearings and other bought parts |
| 60 | seals and gaskets |
| 70 | screws, pins, clips |
| 80 | jigs to make or to assemble: drilling jig of the motor shaft |
| 90 | drawings, test sheets, instructions |

Rules:

1. A part that is the same for all the ratios carries no ratio. If it does, somebody will print it again.
2. Left and right parts are two parts: variant `L` and `R`. Symmetrical is better: one file.
3. A bought part keeps the name of its standard: `6001`, `ISO 4762 M4x16`.

## 3. The versions

- First number: the new part does not fit in place of the old one.
- Second number: it does; only stronger, lighter, easier to print.
- A version that has been printed is never written over.
- Code and version are embossed on the part, 0.4 mm deep, on a face that can be seen when it is mounted.

## 4. The files

The name of the file is the code of the part: `R80-30-PINION-I3-PA6CF-v1.0.step`, `.3mf`, `.stl`. For a plate of several parts:
`R80-PLATE-01-v1.0.3mf`, and the list of its parts beside it. One folder for each product, one below for each version that is released.

## 5. An example from start to end

A line of right-angle gearboxes for a NEMA 17, one housing of 80 mm inside, ratios 1, 2, 3 and 4 (guided project
`printed_right_angle_series`):

| Name | What it is |
|---|---|
| `R80-1-i3-N17-S12K-DA-B3` | the gearbox that is ordered |
| `R80-10-CASE-PETG-v1.0` | half of the housing, the same for all |
| `R80-20-FLANGE-N17-PETG-v1.0` | flange of the motor: variant N17, another one for N23 |
| `R80-30-PINION-I3-PA6CF-v1.0`, `R80-31-WHEEL-I3-PA6CF-v1.0` | gears of ratio 3 |
| `R80-40-SPACER-I3-PETG-v1.0` | spacer that puts the wheel of ratio 3 in its place |
| `R80-41-SHAFT-D-v1.0` | steel bar of 12 mm, double end, with its two cross holes |
| `R80-60-LIP-TPU-v1.0`, `R80-61-GASKET-TPU-v1.0` | printed seal and gasket |
| `R80-70-SCREW-M8X25-PA6CF-v1.0` | printed screw |
| `R80-80-DRILLJIG-N17-v1.0` | jig to drill the motor shaft for its pin |
| `R80-90-TEST-I3-v1.0` | test sheet: torque held, temperature, play, hours |

Write on the test sheet the code, the version, the filament with its batch, and the numbers that were measured: the rated torque of the data
sheet is the one that was proved, not the one that was computed.
