[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-d9342b?logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/oscarcontatoengineering)
[![Donate via PayPal](https://img.shields.io/badge/Donate%20via%20PayPal-0070ba?logo=paypal&logoColor=white)](https://www.paypal.biz/OSCARCONTATO94)

# oce-math-mcp

## Badges

![Version](https://img.shields.io/badge/version-0.68.0-blue)
![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux-lightgrey)
![License](https://img.shields.io/badge/license-Apache--2.0-green)

A mathematics MCP (Model Context Protocol) server for any language model that can call tools, local
or hosted, through any MCP client. It lets the model work on calculations that it cannot do in its
head: exact arithmetic, symbolic algebra, calculus, number theory, numerical methods, answer checking,
the Italian calendar, 3D geometry for CAD/CNC, formal proofs in Lean 4 and 840 engineering, physics,
chemistry and AI-model operations (memory and speed, hardware, quantization, architecture, training, search).
The [plan](docs/HANDBOOK.md) lists every topic of the mechanical handbooks, done and to do.
It also holds 197 [guided projects](docs/PROJECTS.md), from a scaffold to a circuit board: it says what to ask, runs
every calculation in order and passes each result to the next one.

Any AI with MCP access can use it, local or in the cloud: assistants such as Claude Code, Claude Desktop,
OpenAI Codex and Gemini CLI, and local models run through an MCP client. A model without an MCP client
can use the same tools as function definitions (step 4).

**Status: version 0.68.0.** All 101 tools answer: the 10 computation tools, the 4 largest split into
drawers of at most 12 operations (decision D122), grouped into 55 numbered levels that a client can
list one by one (decision D123, table in "Levels" below). Levels 16-55 were added one subject at a
time (decisions D124-D220); level 10 has 2D and 3D frames (decision D126). The contract defines 971
operations and all 971 are implemented (for `eng_calc` a test compares the contract with the code).

## Quick start

With [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git installed, one command downloads the server and checks it:

```bash
uvx --from git+https://github.com/oce-projects/oce-math-mcp oce-math-mcp --self-check
```

The same command without `--self-check` is the server. In the configuration of an MCP client:

```json
{
  "mcpServers": {
    "oce-math": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/oce-projects/oce-math-mcp", "oce-math-mcp"],
      "env": {"OCE_MATH_TOOLSET": "auto"}
    }
  }
}
```

With `OCE_MATH_TOOLSET=auto` the model sees three tools and searches the operation it needs; without it, it sees all 101 tools. Then it can call:

```text
{"name": "find_calculation", "arguments": {"query": "area and inertia of a section"}}
{"name": "calculate", "arguments": {"operation": "section_properties", "params": {"shape": "rectangle", "b": 0.1, "h": 0.2}}}
-> A = 0.02, Ix = 6.66667e-05, in powers of the length unit of the inputs
```

### One script that installs, checks and prints the configuration

Linux and macOS, from a copy of the repo:

```bash
sh install.sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

| Option of `install.sh` | Option of `install.ps1` | Effect |
|---|---|---|
| `--ref v0.68.0` | `-Ref v0.68.0` | install that release instead of the latest code |
| `--claude-code` | `-ClaudeCode` | also register the server in Claude Code |
| `--all-tools` | `-AllTools` | list all the tools instead of the three of the automatic mode |
| `--source FOLDER` | `-Source FOLDER` | install from a local copy |
| `--uninstall` | `-Uninstall` | remove the command |

To update, run the script again. It needs Git and uv, and it registers nothing if the check fails.

### In a container

```bash
docker build -t oce-math-mcp .
```

```json
{
  "mcpServers": {
    "oce-math": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "--network", "none", "oce-math-mcp"]
    }
  }
}
```

The container has no network and no Lean 4. It starts in the automatic mode; for all the tools add `"-e", "OCE_MATH_TOOLSET=drawers"`
before the name of the image.

To keep a copy on the disk, for Lean 4 or for the settings of each client, follow [Installation](#installation).

## Contents

- [Quick start](#quick-start), [for AI agents](#for-ai-agents) and [why](#why)
- [Installation](#installation) in five steps, and [common problems](#common-problems)
- [Tools](#tools), [guided projects](#projects-from-a-formula-to-a-whole-design), [automatic mode](#automatic-mode-the-model-chooses-the-tools) and [levels](#levels-list-only-what-an-agent-needs)
- [Running](#running) and [options](#options)
- [Lean 4 and Mathlib](#lean-4-and-mathlib) (optional)
- [Security](#security), [development](#development) and [documents](#documents)

## For AI agents

| You are an AI that must | Read |
|---|---|
| use these tools to answer a user | [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) |
| install the server | [`llms-install.md`](llms-install.md) |
| change this repo | [`AGENTS.md`](AGENTS.md) |
| find any of these pages from a link | [`llms.txt`](llms.txt) |

Every operation, with its keys and an example that runs, is in [`docs/operations/`](docs/operations/README.md).

## Why

Language models get many complex calculations wrong. In the starting benchmark, Qwen3.6-35B-A3B (a
local model) gave the exact result in 1 problem out of 12. A model should not compute in its head: it
should call a deterministic, verifiable tool. The same server can also produce the true answers of a
training dataset that teaches a model to use the tools.

## Installation

Five steps. An AI agent that installs the server for you can follow
[`llms-install.md`](llms-install.md) instead: the same steps, with a check after each one.

### 1. Requirements

- [Git](https://git-scm.com/downloads).
- [uv](https://docs.astral.sh/uv/getting-started/installation/), the Python package manager. If
  Python 3.12 or newer is missing, uv downloads it.
- About 0.6 GB of disk for the Python environment (564 MB measured on Windows, development tools
  included). Lean 4 is optional and needs about 10 GB more (see [Lean 4 and Mathlib](#lean-4-and-mathlib)).

Install uv on Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Install uv on macOS or Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal afterwards, so that `uv` is on the `PATH`.

### 2. Download and install

```powershell
git clone https://github.com/oce-projects/oce-math-mcp.git
```

```powershell
cd oce-math-mcp
```

```powershell
uv sync --compile-bytecode
```

`--compile-bytecode` is needed once: without it every computing process recompiles SymPy and SciPy
when `PYTHONDONTWRITEBYTECODE` is set (start measured at 4.997 s against 2.853 s, decision D34).

If the repo is on a network drive, keep the Python environment on a local drive (decision D26):

```powershell
$env:UV_PROJECT_ENVIRONMENT = "$HOME\.venvs\oce-math-mcp"; uv sync --compile-bytecode
```

### 3. Check the installation

```powershell
uv run oce-math-mcp --self-check
```

The command starts the server as an MCP client does (stdio), lists the tools and runs two
calls with known answers. It prints a JSON report and exits with code 0 only if every check passes:

```json
{
  "ok": true,
  "server_version": "0.68.0",
  "python": "3.12.13",
  "tools": 101,
  "checks": [
    {
      "name": "initialize",
      "ok": true,
      "detail": "oce-math-mcp 0.68.0"
    },
    {
      "name": "tools/list",
      "ok": true,
      "detail": "101 tools"
    },
    {
      "name": "math_eval",
      "ok": true,
      "detail": "2**100 + 1/3 = 3802951800684688204490109616129/3"
    },
    {
      "name": "eng_optics_waves",
      "ok": true,
      "detail": "mirror f = 0.1 m, d_o = 0.3 m: d_i = 0.15 m (0.15 expected)"
    }
  ],
  "lean": "not installed (optional: --install-lean)",
  "seconds": 3.22
}
```

`lean` is information only: without Lean the other tools work and the check still passes.

### 4. Register the server in your MCP client

Use the absolute path of the folder you cloned in step 2.

Claude Code (one command, available in every project with `--scope user`):

```powershell
claude mcp add --scope user oce-math -- uv run --directory C:\path\to\oce-math-mcp oce-math-mcp
```

Claude Desktop and other clients that read an `mcpServers` JSON file. For Claude Desktop the file
is `%APPDATA%\Claude\claude_desktop_config.json` on Windows and
`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS:

```json
{
  "mcpServers": {
    "oce-math": {
      "command": "uv",
      "args": ["run", "--directory", "C:/path/to/oce-math-mcp", "oce-math-mcp"]
    }
  }
}
```

On Windows write the path with forward slashes, as above, or write every backslash twice: JSON reads
a single backslash as an escape. Restart the client after the change.

OpenAI Codex reads `~/.codex/config.toml` (`%USERPROFILE%\.codex\config.toml` on Windows):

```toml
[mcp_servers.oce-math]
command = "uv"
args = ["run", "--directory", "C:/path/to/oce-math-mcp", "oce-math-mcp"]
```

To list only some levels (see "Levels" below), give the variable to the server; in an
`mcpServers` JSON file:

```json
{
  "mcpServers": {
    "oce-math": {
      "command": "uv",
      "args": ["run", "--directory", "C:/path/to/oce-math-mcp", "oce-math-mcp"],
      "env": {"OCE_MATH_LEVELS": "1,9-10"}
    }
  }
}
```

Gemini CLI reads the same `mcpServers` entry as above from `~/.gemini/settings.json`
(`%USERPROFILE%\.gemini\settings.json` on Windows). The Codex and Gemini CLI entries follow the
documentation of those clients; the project has not tested them.

A local model without an MCP client (for example through an OpenAI-compatible API) can use the
same tools as function definitions:

```powershell
uv run oce-math-mcp --dump-schemas --format openai
```

### 5. Optional: Lean 4

Only `lean_check` needs it. See [Lean 4 and Mathlib](#lean-4-and-mathlib).

### Platform

Version 0.68.0 was tested on Ubuntu 22.04 (x86_64) with Python 3.12.13 (2027-01-02): `--self-check`
passes and the test suite gives 5,746 passed and 9 skipped (Lean and `pyarrow` not installed). Earlier
versions were also tested on Windows 10 with Python 3.12.13 and 3.13.13; this one was not. On Linux the memory
limit of the computing process is `RLIMIT_AS`: `/proc/<pid>/limits` of a worker shows 1,073,741,824
bytes for `memory_mb = 1024`, and a 12.8 GB array is refused. `install.sh` was run on Ubuntu 22.04 and
`install.ps1` in PowerShell on Linux, not on Windows; the container was built and answered without a network. Not tested: Lean on Linux, and macOS.

### Common problems

| Problem | Cause and fix |
|---|---|
| `uv` is not found | open a new terminal after installing uv |
| the client cannot start the server, but `--self-check` passes | desktop apps do not always see the terminal `PATH`: put the full path of `uv` in `command` (`where.exe uv` on Windows, `which uv` on macOS and Linux) |
| the first call takes a few seconds | the server starts its computing processes: 1.5 s for one process, measured in `docs/BENCHMARK.md` |
| the first `lean_check` takes about 20 s | the Lean REPL loads Mathlib once (16.16 s measured); the next checks take less than 0.1 s. `OCE_MATH_LEAN_REPL=warm` loads it when the server starts (see below) |
| `uv sync` is slow or fails on a network drive | use a local environment with `UV_PROJECT_ENVIRONMENT` (step 2) |

## Tools

The server lists **101 tools**: the 10 computation tools, with the 4 largest split into drawers by
subject (decision D122). No tool has more than 12 operations, and a drawer shows only the fields
that its operations use, so a model reads a short menu and does not invent names. An operation
asked of the wrong drawer gets the name of the right one. `OCE_MATH_TOOLSET=classic` lists the 10
computation tools instead; every name of both sets can always be called.

| Tool | What it does | Operations |
|---|---|---|
| `math_eval` | exact arithmetic (decimal, fraction, float), functions, statistics, Italian VAT and withholding tax, units, physical constants | expression |
| `math_algebra` | equations, systems, inequalities, simplify, factor, partial fractions, polynomials, complex numbers, matrices | 10 |
| `math_calculus` | derivatives, single and multiple integrals, limits, series, sums, function study | 8 |
| `math_vector` | gradient, divergence, curl, Laplacian, Jacobian, Hessian, line and surface integrals, Lagrange multipliers, optimisation | 10 |
| `math_ode_transforms` | ODEs, Laplace and inverse Laplace, Fourier and FFT, Riccati LQR, recurrences | 6 |
| `math_physics` | thermodynamic relations, wavefunctions, Lagrangian mechanics, central forces, Born scattering | 5 |
| `math_numeric` | arbitrary precision, numerical sums and integrals, optimisation, ODEs with events, function plots (SVG) | 11 |
| `math_verify` | checks an answer: equivalence, substitution, derivatives, inequalities, units | 7 |
| `number_primes` | primality, factorisation, divisors, totient, Mobius, primes | 10 |
| `number_modular` | modular power, inverse, square root and logarithm, primitive roots, Legendre and Jacobi, CRT | 9 |
| `number_integers` | gcd, lcm, Bezout, Diophantine equations, continued fractions, partitions, digits | 7 |
| `python_sandbox` | short Python programs in a restricted interpreter (counting, brute force, sequences) | program |
| `lean_check` | checks a proof in Lean 4 with Mathlib (60 s limit) | proof |
| `date_calc` | Italian calendar `Europe/Rome`: age, holidays, working days, time zones | 12 |
| `geom3d_transforms` | vectors, rotations, 4x4 transforms, quaternions, Denavit-Hartenberg, coordinates | 7 |
| `geom3d_measure` | distances, intersections, solid, section, mesh and point-cloud properties | 9 |
| `geom3d_sketch` | bolt circles, 2D profiles, fillets, triangles, curves, CAD pick points, patterns | 8 |
| `robotics` | robot arms (forward and inverse kinematics, Jacobian, Newton-Euler dynamics), trajectories, differential-drive wheeled robots | 6 |
| `cnc` | tool life, surface finish, arcs, tool offsets, threads, 5-axis kinematics | 6 |
| `eng_structures` | Hooke's law, beams, continuous beams, plates, trusses, 2D and 3D frames, cables, buckling, torsion, pressure vessels; natural frequencies of frames; rolled profiles by name (IPE, HEA, UPN, tubes, angles) | 12 |
| `eng_stress` | failure criteria, strain rosettes, stress concentration, thermal stress, fatigue, Hertz contact, fits, a material database with cited sources | 8 |
| `eng_machine_design` | bolted joints and their preload (VDI 2230), groups of bolts and of welds, fillet welds, pins, helical, disc, torsion and leaf springs, keys and splines, lifting slings, cranes that tip | 12 |
| `eng_dynamics` | kinematics, vibrations, control, rolling, friction, linkages, rotor balancing, reference frames, gravitation, position on an orbit; cams and followers; suspensions | 12 |
| `eng_fluids` | pipes, local losses, drag and lift, hydrostatics, pumps, open channels, flow meters, compressible flow, pneumatic cylinders, valves, water hammer, pipe networks | 12 |
| `eng_thermo` | ideal gases, cycles, calorimetry, water and steam (IAPWS-IF97), psychrometrics, kinetic theory, statistical mechanics, accumulators; safety valves | 9 |
| `eng_heat` | conduction, heatsinks, Nusselt correlations, e-NTU heat exchangers, fins, transients, radiation between surfaces, heating of a slab in time; tubes bent into a helix; design of heat sinks | 10 |
| `eng_electrical` | circuits, RLC filters, electronics, electric machines, Clarke/Park, electrostatics, magnetism, inductance, induction; constants of small motors | 12 |
| `eng_optics_waves` | optics and acoustics, geometric and wave optics, waves and modulation, electromagnetic radiation, photometry, cameras, stereo depth, colours; loudspeaker boxes | 11 |
| `eng_modern_physics` | CODATA 2022 constants, modern physics, special relativity, nuclide data (AME2020, NUBASE2020), decay, nuclear reactions and scattering | 7 |
| `eng_chemistry` | molar mass, stoichiometry, pH, solutions, kinetics, electrochemistry, electronegativity, titration, distillation, reactors, equilibrium | 11 |
| `control_signals` | control systems, signals and PLC timing, Kalman filter, sensor fusion, spectrum; PID tuning from a step test | 12 |
| `outdoor_devices` | electronic devices outdoors and on vehicles that lean: lean of a motorcycle and its sensors, switch on a simulated ride, watertight box, sealed cables | 4 |
| `statistics` | tests, intervals, regression, ANOVA, Bayes, Markov chains, interpolation; plans of experiments, fits of distributions | 12 |
| `optimization` | networks, transport, knapsack, quadratic programming, critical path, matrix games, cutting of bars and sheets; Pareto front, buy or rent | 12 |
| `finance` | loans, bonds, options, cost of capital, depreciation, investment appraisal, portfolio risk, scenarios, property, company value | 12 |
| `vehicle_energy` | road load, EV range, battery packs, solar PV, wind, gear motors, storage, charging, drive cycles, braking, cornering, brushless motors; gearbox ratios | 12 |
| `information_codes` | entropy, Huffman, Hamming, CRC, checksums, channel capacity, link budget, BER, RAID, subnets, network delay, logic | 12 |
| `cryptography_study` | RSA, Diffie-Hellman, ElGamal, elliptic curves, classical ciphers, hashes (for study, not for real keys) | 8 |
| `printer_motion` | firmware motion of 3D printers: steps/mm, trapezoids, junction deviation, input shaping, linear advance, delta, CoreXY; hot end, heated bed, push of the extruder, time and cost of a print | 12 |
| `printed_parts` | design of 3D-printed parts, for any CAD program: walls, holes and fits, screws, inserts, nuts, printed threads, snap hooks and round lids, strength along and across the layers, orientation, press fits, shrinkage and heat, overhangs, living hinges | 12 |
| `electrical_installations` | voltage drop, short circuit, overload, earthing, disconnection times, losses and economic section of cables; ampacity of cables, selectivity, transformers, dc side of solar panels; creepage and clearance, mains filters | 12 |
| `electrical_loads` | demand of a panel, power-factor correction, motor starting, lighting, lightning risk, strings of solar modules, power supply of a machine; cooling of cabinets, ignition and starter of an engine; drives and braking, harmonics, generating sets | 12 |
| `acoustics_building` | reverberation, sound insulation, noise, room modes, absorbers, U-value, Glaser, heat load; roofs, heated floors, greenhouses, duct networks | 12 |
| `materials` | composites and laminates, fracture mechanics, crack growth, creep, strain life, rainflow, diffusion; hydrogen in steels; finite elements of a solid part; data sheets of 116 printing filaments; slotted aluminium profiles chosen from the load | 12 |
| `nuclear_radiation` | reactor criticality and kinetics, decay heat, shielding, gamma dose, ICRP weighting, counting | 8 |
| `llm_inference` | language models at inference: memory, KV cache, reading and writing speed, drafts, experts, conversations, queues | 8 |
| `computer_hardware` | computer hardware: memory bandwidth, clocks, peak speed, caches, disks, PCI Express, NVLink and Ethernet, chip power, cost of computing, power supply | 12 |
| `quantization` | number formats and quantization: fp16, bf16, fp8, scales and zero points, GGUF sizes, NF4, ternary, noise, GPTQ, SmoothQuant, integer kernels, sparsity | 10 |
| `multi_gpu` | several cards or computers together: Amdahl and Gustafson, all-reduce and other collectives, tensor and pipeline splits, layers on unequal cards, experts, reading and writing apart | 8 |
| `model_architecture` | architecture of language models: parameters and operations layer by layer, KV cache of each kind of attention, RoPE and its scalings, ALiBi, normalizations, expert routing, state spaces, image patches | 10 |
| `tokenizers` | tokenizers and context: BPE, WordPiece and Unigram step by step, UTF-8 bytes, entropy of the tokens, Zipf and Heaps, chunks with overlap, context and price of a request | 10 |
| `sampling_quality` | choice of the next token and quality of the answers: temperature, top-k, top-p, min-p, penalties, beams, perplexity, calibration, paired comparison of two models, Elo, BLEU and ROUGE, pass@k, kappa | 10 |
| `model_training` | training of neural networks: SGD, Adam, AdamW and Lion step by step, learning rates, memory, time and cost, scaling laws, LoRA, distillation, DPO, GAE, PPO and GRPO, model merging, checkpoints | 12 |
| `retrieval` | embeddings and search (RAG): cosine and distances, BM25 and TF-IDF, rank fusion, recall, MRR and nDCG, size and cost of flat, IVF, HNSW and PQ indexes, MaxSim, contrastive loss | 10 |
| `neural_networks` | basic and generative neural networks: activations, backpropagation, initial weights, convolutions and receptive field, LSTM and GRU, confusion table and ROC, diffusion and flow steps, VAE, audio frames and mel bands | 12 |
| `uncertainty_tolerances` | measurement uncertainty and tolerances: budget of a formula (GUM), Monte Carlo, coverage factor, rounding, comparison of results, conformity to limits, Cp and Cpk, tolerance chains, hole and shaft fits, limits of ISO 286, position tolerance of holes | 12 |
| `projects` | guided projects of ten trades (list, guide, run) and chains of calculations where a result enters the next step | 4 |
| `design_common` | operating point of two curves, duty cycle and battery life, load combinations, heating of a machine, stiffness of a chain of parts, motor selection, cost of a part and of works; round shafts with ball bushings, kinematic mount of a head, grippers, heat of a stepper motor | 12 |
| `bearings_drives` | loads on the bearings of a shaft, shaft stress, critical speed, life of rolling bearings with constant or changing loads, plain bearings, wear of bushings, screws and linear guides; pairs of tapered bearings, oil film, couplings and split hubs, spindles | 12 |
| `gears_belts` | spur and bevel gears, tooth contact, belts, chains, ropes, brakes and clutches; teeth with profile shift and their measures, ISO 6336 strength, toothed belts | 9 |
| `reducers` | compact reducers: worm, planetary with teeth that assemble, internal gears, cycloidal with the profile of its disc, strain wave; printed or plastic gears sized for power, life and temperature | 7 |
| `constructions` | buckling resistance with imperfections, snow and wind, concrete and timber sections, stairs and ramps, facade anchors; steel members, wind on each zone, earthquake, cracks and deflection, timber joints and columns | 12 |
| `soil_foundations` | footings, bearing capacity, settlement, earth pressure, retaining walls, slopes; punching, masonry walls, piles | 9 |
| `surveying` | distances and courses on the Earth, UTM coordinates, traverses, earthwork, weighted areas, standard atmosphere, tides; wells, irrigation, storm water, levelling, curves | 12 |
| `power_boards` | switching converters, MOSFET losses, tracks and vias, controlled impedance, preferred values, any linear circuit, noise, active filters, digital lines, antennas, strain bridges; drivers of stepper motors: heat, shutdown, lost steps | 12 |
| `electronic_parts` | linear regulators, Pt100 and thermocouples, shunts, rectifiers, flyback converters, cores, clamps and fuses, batteries, industrial buses; electromagnets, audio power amplifiers | 12 |
| `piston_engines` | power and consumption of a piston engine, pressure degree by degree, crank torque and flywheel, balance, valves and cams; do the parts fit, torsional vibration, oil pump; turbochargers | 9 |
| `engine_mixture` | mixture and exhaust gas, carburettor venturi and jets, tuned pipes, knock | 4 |
| `boats_aircraft` | stability and resistance of a hull, propellers, anchoring, performance of an aircraft, hover of a drone; trailers, wing spars, stability of aircraft, engine and propeller | 10 |
| `turbines_rockets` | blades of a turbine stage, wheel of a pump or compressor, fast discs and their burst speed, rocket nozzle and flight | 5 |
| `forming_molding` | bending of sheet with flat length and springback, blanking, deep drawing, casting, heat of welding and preheat, hardness, glued joints, plating and anodizing, tempering | 9 |
| `molds` | injection moulds from the part to the press: wall, ribs and draft of the part, filling, balanced runners and gates, air vents, cooling channels, strength of walls and plates, ejector pins, choice of the press; typical data of 22 plastics | 9 |
| `machine_tools` | cutting speed, feed and power, force of milling, deflection of a tool, milled pockets and walls, stiffness of the gantry, rails, motors of the axes, laser cutting, chatter, clamping of the part, drilling and tapping, machining time | 12 |
| `reliability_production` | reliability of a part and of a system, availability, spare parts, replacement age, order quantity, takt and OEE, safety functions, backups, gauge study, corrected measures; safety distance | 12 |
| `building_services` | radiators and heated floors, heat pumps, expansion vessels, flues, air ducts, cooling load; insulation of pipes, refrigerants and refrigeration cycles, compressed air and vacuum, plate exchangers; wood stoves | 12 |
| `water_sun` | water demand, rain, tanks, sun on a tilted plane, solar collectors, hourly energy balance | 6 |
| `oil_hydraulics` | power units and hydraulic lines: flows of the cylinders, cycle with accumulator, pump, steel tubes and hoses for flow and pressure, tank levels, heating of the oil, pilot oil, terminals of the board, viscosity of the oil, calibrated holes | 12 |
| `hydraulic_systems` | load sensing, hydrostatic drives, drilled blocks, hydraulic motors, cylinders on proportional valves and their natural frequency; heads and openings of pressure vessels | 8 |
| `hydraulic_parts` | parts of hydraulic machines and their workshop: pressure intensifiers, accumulators against pressure shocks, oil coolers, ports and flanges, blind holes, stripping of threads, lifting lugs, thrust in bends, wound strips, a whole power unit from the flow of its pumps, hydraulic motors, hand pumps; shell-and-tube exchangers | 12 |
| `seals_flanges` | O-rings chosen by diameter, pressure and gap, with groove and compound; SAE, square and EN 1092-1 flanges with their screws; threaded sleeves, eye bolts, lip seals | 12 |
| `standard_parts` | sizes of ISO, IEC, DIN and NEMA: motor faces and shafts, screws, nuts, washers, holes and room for the spanner, ball and linear bearings, circlips also in printed plastic; gearboxes with standard faces, their heat and grease | 11 |
| `gear_units` | whole gear units, printed or in metal: trains in line, parallel or at a right angle, plastic worm wheels, split ring planetary sets, hollow shaft with torque arm, radial load, friction variator, ratchet, rack; practical design rules | 10 |
| `printed_gearboxes` | a product line of printed gearboxes: right-angle series in one housing with torque and radial load, printed shafts, pins through shaft and gear, printed seals, oil for every mounting position, names of products and parts; lightest housing and lightest wall with ribs, by finite elements | 9 |
| `belts` | timing belts (GT3, HTD, T, AT) and V belts (classic, narrow, cogged) chosen from the ratings of the makers, with pulleys, grooves, lengths and forces; service factor and inertia of a gear motor | 4 |
| `machine_elements` | universal joints, Geneva wheels, shock absorbers, gas and leaf springs, linear motors, hydrostatic pads, magnetic bearings, face seals, slewing rings, cones and compound angles | 11 |
| `conveying_lifting` | belt, screw, roller and pneumatic conveyors, lifts with counterweight, motors of cranes, trains on gradients, sprinklers and hydrants, fire load | 9 |
| `thermal_plants` | combustion from the analysis of a fuel, furnaces, steam pipes and condensate, cold rooms, cooling towers, absorption chillers, dust exhaust, condensation and boiling, drying, exergy | 11 |
| `strength_vibration` | hooks and curved beams, buckling of plates and cylinders, plastic hinges, fatigue of welds, tilting pads, expansion loops, sandwich panels, isolation of machines, chains of masses, rivets | 11 |
| `machines_processes` | compressors by stages, fans, water turbines, fluid couplings, piston pumps, grinding, forging, gear cutting, control charts, sampling plans, steam cycles | 11 |
| `material_choice` | data of metals, plastics, rubbers, fuels with their source; choice by index of merit; names of steels and alloys; chemical resistance, corrosion, wear, dry bearings; tensile and impact tests, transformation of steels | 11 |
| `drawing_tolerances` | general tolerances, limits of threads, form from measured points, virtual condition, choice of fits, sheet and scale, symbols, safety signs, flat patterns, views, roughness by process | 11 |
| `semifinished_parts` | weight and cutting of bars, tubes and sheets, involute splines, spring wire, blind rivets, stainless screws | 5 |
| `drive_parts` | flexures, keyless locking rings, bonded hubs, freewheels, choice of a coupling, ball transfer units, rotary actuators, positioning error, trolleys, grease and clearance of bearings | 11 |
| `gears_mechanisms` | involute function, accuracy, spiral bevel, hypoid and face gears, differentials, intermittent gears, ribbed belts, belts round several pulleys, lifting chains, toggles, the Earth, mixtures | 12 |
| `processes_plants` | brazing, water jet, spark erosion, torque converters, bucket conveyors, smoke and escape, central lubrication, edges of shells, heat in two dimensions, anodes, rolling | 12 |
| `shapes_tests` | geometric constructions, sections of solids, evaluation of fatigue tests, encoders, flat belts, silent chains, cutting of plastics, teeth of clocks | 8 |
| `hydraulic_limits` | pressure shock (water hammer) in oil and in water, oil closed and heated, cavitation of pumps and valves, multiplied pressure and runaway loads, cushions, regenerative circuit, proportional valves, oscillation, filters and cleanliness | 10 |
| `hydrogen` | electrolyser, drying, compression, tank, four-stroke engine on 100 % hydrogen, injector, generator set, fuel cell, leaks and ventilation, energy that comes back, microturbine with five fuels | 12 |
| `home_energy` | consumption and cost of a generator, energy that comes back in a closed loop, hydrogen from water or methane, cogeneration, cost of a kWh and payback, small water power, biogas, electricity from heat, months without enough energy, **photovoltaic simulator from latitude and longitude**, battery bank, direct-current cables | 12 |
| `engine_design` | two-stroke ports and time-area, crankcase, expansion chamber, piston, pin, rings, connecting rod, crankshaft, flywheel, head and studs, cooling; injectors | 12 |
| `shelter_water` | air, CO2 and heat of a closed shelter, over-pressure, activated carbon, filters and fan, fallout decay; rain water tank, disinfection, pressure tank; fan with its duct; hot water stores | 10 |

The 71 drawers from `eng_structures` to `shelter_water` are computed by `eng_calc`: inputs in SI units (or `[value, "unit"]`),
results with units and the formula used. The description of each of these drawers lists the
`params` keys of each of its operations. The drawers of `math_solve` (`math_algebra` to
`math_physics`), `number_theory` (`number_*`) and `geom3d_calc` (`geom3d_*`, `robotics`, `cnc`) give the same results
as their parent tool.

The full contract (names, JSON schemas, examples) is in `docs/spec/SPEC_OCE_MATH_MCP_V3.md` and in
`docs/spec/oce_math_mcp_tools.json` (the 10 tools); the drawers are in
`docs/spec/oce_math_mcp_drawers.json`. Every response has 9 fixed fields: `ok`, `tool`,
`operation`, `result`, `units`, `formula_used`, `formatted`, `warnings`, `error`.

### Projects: from a formula to a whole design

A design is a chain of calculations: which ones, in which order, and which result enters the next one. The tool
`projects` (level 1) holds 197 guided projects for ten trades; the list is in [docs/PROJECTS.md](docs/PROJECTS.md).

| Operation | `params` | What it does |
|---|---|---|
| `project_list` | `profession` or `search` (English words), or nothing | finds a project and its `id` |
| `project_guide` | `id` | the inputs to ask, the steps with their reason, formula and fixed values, and what is not computed |
| `project_run` | `id`, `values` | runs every step; `"use_examples": true` is only for a demonstration |
| `chain_run` | `steps` | runs a chain made by the model |

Example, a facade scaffold:

```json
{"operation": "project_run", "params": {"id": "facade_scaffold", "values": {
  "plank_load": 2000, "bay": 1.8, "lift": 2.0, "post_load": 12000, "wind_speed": 25,
  "terrain": "III", "height": 12, "facade": 150, "anchor": 12000
}}}
```

The answer has the result of every step (shortened here):

| Step | Result |
|---|---|
| `ledger` | largest moment 810 Nm, stress 168.856 MPa |
| `post` | buckling resistance 38.102 kN, used at 31.49 % (60.032 kN for a perfect member) |
| `wind` | wind pressure 1146.3 N/m2 |
| `anchors` | 22 anchors for 150 m2 |

The warnings say what was not computed: here eccentric couplers, bracing and the assembly plan. When a value is missing, the
answer is an error with the questions for the user: the server never guesses an input.

An input may carry its unit: `[196, "kN"]` and `"196 kN"` are 196000 for a question in N; a mass given for a force is refused, with
its weight in the message. Steps that use only typical values are named in the warnings.

Eight projects name, in the guide and in [docs/PROJECTS.md](docs/PROJECTS.md), the published example with which they are compared
(textbooks, a wood association, a belt maker, a research centre). The tests compare at least one step of 116 projects with
published pages.

A chain made by the model works in the same way: `"$pipe.h_friction"` puts a result of the step `pipe` into a later step.

```json
{"operation": "chain_run", "params": {"steps": [
  {"name": "pipe", "operation": "fluid_pipe", "params": {"D": 0.04, "L": 60, "Q": 0.001, "rho": 1000, "mu": 0.001}},
  {"name": "head", "tool": "math_eval", "params": {"expr": "z+h", "variables": {"z": 30, "h": "$pipe.h_friction"}}},
  {"name": "pump", "operation": "pump_system", "params": {"mode": "power", "Q": 0.001, "H": "$head.float", "rho": 1000, "eta": 0.55}}
]}}
```

A hydraulic power unit, from the cylinder to the pump, the pressure line and the movement of the level in the tank:

```json
{"operation": "chain_run", "params": {"steps": [
  {"name": "cylinder", "operation": "hydraulic_cylinders", "params": {"p": [160, "bar"], "cylinders": [
    {"name": "press", "bore": [100, "mm"], "rod": [70, "mm"], "stroke": [400, "mm"], "time_out": 4, "time_back": 3}]}},
  {"name": "pump", "operation": "hydraulic_pump", "params": {"Q": "$cylinder.largest_flow", "n": [1450, "rpm"], "p": [180, "bar"], "sizes": [28, 33.5, 40, 45]}},
  {"name": "line", "operation": "tube_select", "params": {"Q": "$pump.flow", "v_max": 5, "p": [180, "bar"], "nu": [46, "cSt"], "L": 6}},
  {"name": "tank", "operation": "oil_tank", "params": {"height": [700, "mm"], "width": [900, "mm"], "depth": [600, "mm"], "wall": [5, "mm"], "swing": "$cylinder.tank_swing", "pump_flow": "$pump.flow"}}
]}}
```

Seals, pressure shock and cavitation: three single calls of `eng_calc` (or of the drawers `seals_flanges` and `hydraulic_limits`).

```json
[
  {"operation": "oring_select", "params": {"kind": "piston", "D": [80, "mm"], "p": [250, "bar"], "moving": true}},
  {"operation": "line_shock", "params": {"fluid": "mineral_oil", "Q": [100, "L/min"], "D": [25, "mm"], "t_wall": [3, "mm"], "L": 10, "p": [200, "bar"], "closing_time": 0.01, "p_limit": [215, "bar"]}},
  {"operation": "pump_suction", "params": {"Q": [100, "L/min"], "D": [32, "mm"], "L": 2, "nu": [500, "cSt"], "lift": 0.5}}
]
```

| Call | Result |
|---|---|
| `oring_select` | AS568 ring 233 (72.62 x 3.53 mm), 90 Shore A with a back-up ring, groove 3.1 mm deep and 6.3 mm wide |
| `line_shock` | peak 240.5 bar when the valve closes in 10 ms; close in at least 39.4 ms to stay below 215 bar |
| `pump_suction` | 0.37 bar absolute at the inlet: the pump cavitates with cold oil; a bore of 43.8 mm is needed |

A result travels with its unit: a pressure cannot enter where a length is needed. A reference is only a path to a value, never an
expression. A chain can use operations of levels that are not listed. The projects help and check a design; they do not replace the
standards in force or a professional.

### Automatic mode: the model chooses the tools

The purpose of this server is that **the model never computes**: every number comes from a tool, and a local model can design
a whole machine together with its user, without a model in the cloud. For that it must reach hundreds of operations without
reading all their schemas. With `OCE_MATH_TOOLSET=auto` the server lists three tools (decision D175):

| Tool | What it does |
|---|---|
| `find_calculation` | the model says in a few words, in plain English, what it needs (it translates the words of its user); it gets the best operations with their keys and an example, and the guided projects for a whole machine |
| `calculate` | runs any of the 971 operations |
| `math_eval` | plain arithmetic |

```text
{"name": "find_calculation", "arguments": {"query": "connecting rod of an engine"}}
{"name": "calculate", "arguments": {"operation": "connecting_rod", "params": {"bore": [54, "mm"], "p": [60, "bar"], "stroke": [54.5, "mm"], "rod": [105, "mm"], "n": [9000, "rpm"], "reciprocating_mass": 0.18}}}
```

The schemas take 2,327 characters instead of 298,235, and an answer of the search about 2,500. On 40 questions never used to
tune it, the search gave the right operation among the first four 38 times (33 times in the first place). It has not been tested yet
with a model in the loop. The levels below do the same job by hand, when the subject is known before.

### Levels: list only what an agent needs

Every listed schema makes the prompt of the model longer. An agent that writes web pages needs basic
arithmetic, not beam deflection. The drawers are grouped into numbered **levels** (decision D123),
and `OCE_MATH_LEVELS` lists only the chosen ones:

| Level | Subject | Tools |
|---|---|---|
| 0 | every level (also when the variable is not set) | all 101 |
| 1 | basic arithmetic and checking | `math_eval`, `math_verify`, `projects` |
| 2 | dates and deadlines | `date_calc` |
| 3 | algebra: equations, systems, matrices, polynomials | `math_algebra` |
| 4 | calculus: derivatives, integrals, limits, series | `math_calculus` |
| 5 | vector calculus and optimization | `math_vector` |
| 6 | differential equations and transforms | `math_ode_transforms` |
| 7 | numerical methods and plots | `math_numeric` |
| 8 | number theory | `number_primes`, `number_modular`, `number_integers` |
| 9 | 3D geometry and CAD | `geom3d_transforms`, `geom3d_measure`, `geom3d_sketch` |
| 10 | mechanics: structures, stress, dynamics, cams | `eng_structures`, `eng_stress`, `eng_dynamics` |
| 11 | fluids and heat | `eng_fluids`, `eng_thermo`, `eng_heat` |
| 12 | electrical engineering and optics | `eng_electrical`, `eng_optics_waves` |
| 13 | modern physics and chemistry | `eng_modern_physics`, `eng_chemistry` |
| 14 | theoretical physics | `math_physics` |
| 15 | code execution: Python and Lean | `python_sandbox`, `lean_check` |
| 16 | robotics: robot arms and wheeled robots | `robotics` |
| 17 | CNC: tool life, finish, arcs, offsets, threads, 5 axes | `cnc` |
| 18 | control systems, signals, PLC timing; sealed devices, motorcycle lean; flexures, couplings, actuators, bearing grease | `control_signals`, `outdoor_devices`, `drive_parts` |
| 19 | statistics: tests, intervals, regression, ANOVA, Bayes; geometry, sections, fatigue tests, encoders, plastics | `statistics`, `shapes_tests` |
| 20 | optimization: networks, knapsack, QP, CPM; materials: data, choice, tests; drawing, tolerances, flat patterns | `optimization`, `material_choice`, `drawing_tolerances` |
| 21 | finance: loans, bonds, options, cost of capital, appraisal | `finance` |
| 22 | vehicle and energy: road load, EV range, batteries, PV, wind, gear motors; conveyors, lifts, cranes, trains, fire | `vehicle_energy`, `conveying_lifting` |
| 23 | information and codes: entropy, Huffman, Hamming, CRC, checksums, capacity, link budget, BER | `information_codes` |
| 24 | cryptography for study (not for real keys): RSA, DH, ElGamal, elliptic curves, classical ciphers, hashes | `cryptography_study` |
| 25 | 3D printing: design of printed parts (walls, fits, snaps, screws, strength), motion of printers, hot end and bed | `printer_motion`, `printed_parts` |
| 26 | electrical installations: cables, short circuit, protection, earthing; loads, power factor, motors, light, PV strings | `electrical_installations`, `electrical_loads` |
| 27 | acoustics and building physics: reverberation, insulation, noise, U-value, Glaser; furnaces, steam, cold rooms, drying | `acoustics_building`, `thermal_plants` |
| 28 | materials: composites, fracture, creep, strain life, diffusion, filaments; slotted profiles; printed gearbox series | `materials`, `printed_gearboxes` |
| 29 | reactor physics and radiation protection: criticality, kinetics, decay heat, shielding, dose, counting | `nuclear_radiation` |
| 30 | language models at inference: memory, reading and writing speed, drafts, experts, conversations, queues | `llm_inference` |
| 31 | computer hardware: memory, processors, caches, PCI Express and other links, disks, power, cost | `computer_hardware` |
| 32 | number formats and quantization: fp8, bf16, scales and zero points, GGUF, NF4, noise, GPTQ, sparsity | `quantization` |
| 33 | several cards together: speed-up laws, collectives, splits by tensor, layer and expert, pipelines | `multi_gpu` |
| 34 | architecture of language models: parameters, operations, attention, RoPE, norms, experts, state spaces, images | `model_architecture` |
| 35 | tokenizers and context: BPE, WordPiece, Unigram, UTF-8, token statistics, chunks, context and price | `tokenizers` |
| 36 | sampling and quality: temperature, top-p, min-p, beams, perplexity, calibration, model comparison, BLEU, pass@k | `sampling_quality` |
| 37 | training: optimizers, schedules, memory, time and cost, scaling laws, LoRA, distillation, DPO, PPO, GRPO, merging | `model_training` |
| 38 | embeddings and search: similarity, BM25, rank fusion, recall and nDCG, vector indexes, product quantization, MaxSim | `retrieval` |
| 39 | neural networks: activations, backpropagation, convolutions, LSTM, confusion and ROC, diffusion, VAE, audio | `neural_networks` |
| 40 | uncertainty and tolerances: budget (GUM), Monte Carlo, conformity, Cpk, tolerance chains, fits; injection moulds | `uncertainty_tolerances`, `molds` |
| 41 | shared by many projects: operating point, duty cycle, heating, motor choice, costs; bolts, welds, pins, springs, slings | `design_common`, `eng_machine_design` |
| 42 | bearings, bushings, shafts, screws and guides; gears, belts, chains, ropes, brakes | `bearings_drives`, `gears_belts`, `reducers` |
| 43 | constructions: columns and scaffolds, snow and wind, concrete, timber, stairs; soils, footings, retaining walls | `constructions`, `soil_foundations` |
| 44 | surveying and maps: distances, UTM, traverses, earthwork, altitude, tides; compressors, turbines, quality | `surveying`, `machines_processes` |
| 45 | power electronics and circuit boards: converters, MOSFET, tracks, impedance, circuits, noise, filters, antennas | `power_boards`, `electronic_parts` |
| 46 | piston engines: power, pressure, balance, valves; two-stroke ports, piston, rod, crankshaft, head, cooling | `piston_engines`, `engine_design`, `engine_mixture` |
| 47 | boats, aircraft, drones, rockets: stability, propellers, hover; turbines, nozzles; brazing, erosion, fire, conveyors | `boats_aircraft`, `turbines_rockets`, `processes_plants` |
| 48 | forming, casting, welding heat, hardness; milling machines, cutting tools, laser cutting | `forming_molding`, `machine_tools` |
| 49 | reliability and production: MTBF, redundancy, spares, lots, OEE, backups; gear units, belts and chains, design rules | `reliability_production`, `gear_units`, `belts` |
| 50 | building services: heating, heat pumps, ducts, cooling, flues, water, sun, rain; shelter air, filters, disinfection | `building_services`, `water_sun`, `shelter_water` |
| 51 | oil hydraulics: cylinders, cycle and accumulator, pump, tubes, hoses, tank, heating of the oil; pressure vessels | `oil_hydraulics`, `hydraulic_systems` |
| 52 | hydraulic parts: intensifiers, dampers, coolers, tube exchangers, ports, blind holes, threads, lugs; machine elements | `hydraulic_parts`, `machine_elements` |
| 53 | seals, flanges, standard parts: O-rings, SAE and PN flanges, motor faces, screws, bearings; bars, tubes, splines | `seals_flanges`, `standard_parts`, `semifinished_parts` |
| 54 | limits of hydraulics: hammer, cavitation, cushions, valves; buckling, vibration; gears, belts, chains, toggles | `hydraulic_limits`, `strength_vibration`, `gears_mechanisms` |
| 55 | energy for a house and hydrogen: costs, cogeneration, water, biogas; cell, tank, engine, fuel cell, microturbine | `home_energy`, `hydrogen` |

- A list: `OCE_MATH_LEVELS=1,9`. A range, both ends included: `1-7`. Both: `1,3-5,9`.
- A drawer outside the chosen levels is not listed, but it can still be called.
- A wrong value stops the server at start with a message that gives the valid levels.
- The numbers never change once released: new levels are added at the end.

Level 1 lists 3 tools in 3,890 characters of schema; all 101 drawers take 298,235. The size of every
level is in the spec (`docs/spec/SPEC_OCE_MATH_MCP_V3.md`, section "Levels").

Levels 1-17 stay below 64,434 characters (OpenAI functions, compact JSON): the size of the tools of
an earlier assistant of the maintainer that answered right 24 times out of 25. With the levels from
18 on, all the drawers together go beyond that size, so a client with a small local model should
list only the levels it needs (decision D132).

## Running

The MCP client starts the server by itself (step 4). To start it by hand, from the repo folder:

`stdio` transport (the one MCP clients use):

```powershell
uv run oce-math-mcp
```

Streamable HTTP on `http://127.0.0.1:8012/mcp`:

```powershell
uv run oce-math-mcp --http --port 8012
```

The HTTP transport has no authentication. Keep the default host `127.0.0.1`; do not use
`--host 0.0.0.0` on a network you do not control.

## Options

| Option | Effect |
|---|---|
| `--http`, `--host`, `--port` | streamable HTTP instead of stdio (defaults `127.0.0.1` and `8012`) |
| `--pool-size N` | computing processes (default: `OCE_MATH_POOL_SIZE`, otherwise CPU-1, at most 4) |
| `--no-pool` | compute in the server process, for tests only: the timeout cannot stop the computation |
| `--self-check` | start the server over stdio, run 4 checks and print a JSON report (exit code 0 only if all pass) |
| `--dump-schemas --format mcp\|openai` | print the schemas of the listed tools (the drawers, or the 10 tools with `OCE_MATH_TOOLSET=classic`) and exit |
| `--benchmark` | measure start, latency and restart of the computing processes (JSON result) |
| `--benchmark-md FILE` | with `--benchmark`: also write the Markdown table (for example `docs/BENCHMARK.md`) |
| `--tir-replay FILE...` | run the code of TIR files (`.jsonl` or `.parquet`) in `python_sandbox` and compare it with the recorded outputs (decision D13). Formats: tool calls, NuminaMath-TIR, OpenMathReasoning. Uses the process pool (real timeout) unless `--no-pool`; `.parquet` needs `uv run --with pyarrow` |
| `--sample N`, `--seed S` | with `--tir-replay`: replay N rows picked at random with seed S (default 0), a repeatable measurement |
| `--examples N` | with `--tir-replay`: examples saved for every error kind, with the row number (default 5) |
| `--install-lean` | install elan, Lean 4 and Mathlib inside the repo (decision D17) |
| `--sync-spec --note "..."` | copy the contract into the spec and into the optional mirrors |

| Environment variable | Effect |
|---|---|
| `OCE_MATH_POOL_SIZE` | number of computing processes |
| `OCE_MATH_TOOLSET` | `drawers` (default): list the 101 drawers; `classic`: list the 10 computation tools (decision D122); `auto`: list 3 tools and let the model search the others (decision D175) |
| `OCE_MATH_LEVELS` | levels of drawers to list: `1,9`, `1-7` or `1,3-5,9`; `0` or unset: every level (decision D123) |
| `OCE_MATH_ELAN_HOME` | elan folder (default `.lean-tools/elan` in the repo) |
| `OCE_MATH_LEAN_PROJECT` | Lean project with Mathlib (default `lean/` in the repo) |
| `OCE_MATH_LEAN_REPL` | `0`: no Lean REPL, every check runs `lake env lean`; `warm`: load Mathlib into the REPL when the server starts; unset: at the first check (decision D103) |
| `OCE_MATH_LEAN_REPL_DIR` | folder of the Lean REPL (default `repl` next to the elan folder) |
| `OCE_MATH_DATASET_DIR` | optional mirror folder of the spec for `--sync-spec` |
| `OCE_MATH_RAG_DOC` | optional knowledge-base copy of the spec for `--sync-spec` |

## Lean 4 and Mathlib

`lean_check` works only after the installation:

```powershell
uv run oce-math-mcp --install-lean
```

The command downloads elan, installs the toolchain pinned in `lean/lean-toolchain`, then downloads
Mathlib and its precompiled files (`lake exe cache get`). Last it clones the
[Lean REPL](https://github.com/leanprover-community/repl) (Apache-2.0) at the tag of the same Lean
version and builds it with `lake build repl` (27 s measured; `git` must be installed). Without Lean,
`lean_check` answers with a clear error and the other tools keep working. After the installation
`--self-check` reports `"lean": "installed"`. About 10 GB are needed: measured 3,287.2 MB for elan,
6,993.7 MB for Mathlib and 11 MB for the REPL. Measured times: table below.

If the repo is on a network drive, install Lean on a local drive (decision D37: on the network
drive the installation failed 2 times out of 2). Give the same variables to the server:

```powershell
$env:OCE_MATH_ELAN_HOME = "$HOME\.oce-math-mcp\elan"; $env:OCE_MATH_LEAN_PROJECT = "$HOME\.oce-math-mcp\lean"; uv run oce-math-mcp --install-lean
```

The server keeps one Lean REPL running with Mathlib loaded (decision D103). Every check starts from
the same Mathlib environment, so a definition made in one check is not visible in the next one.
Measured on 26/11/2026:

| Step | Time |
|---|---|
| `lake env lean` for every check (before D103) | 15.46 s for `#check Nat` |
| loading Mathlib into the REPL, once | 16.16 s |
| one check in the REPL | 0.004 to 0.034 s |

The REPL uses memory while the server runs: 3,130 MB in use after loading Mathlib, 3,374 MB after
1,000 checks. It is restarted every 1,000 checks, after a check that passes the 60 s limit
(decision D16), and after a crash. Code with its own `import` lines, or a REPL that cannot start,
is checked with `lake env lean` as before; `OCE_MATH_LEAN_REPL=0` always does that.

`lean_check` rejects code that can run programs or add axioms (`#eval`, `elab`, `macro`,
`run_cmd`, `axiom`, `native_decide` and others, decision D36). A proof is valid only if it uses
the standard axioms (`propext`, `Classical.choice`, `Quot.sound`).

## Security

- No `eval`, `exec`, `sympify` or `parse_expr` on model text: an allow-list AST parser builds the
  SymPy expressions (decisions D5 and D31). A test intercepts `eval` and `exec` during the
  computations and fails if model text reaches either of them.
- `python_sandbox` is an AST interpreter written here, not `exec`: modules and functions from an
  allow list, dangerous attributes blocked (D13, D28, D29). It accepts the usual constructs of TIR
  programs: `from sympy import *`, `global`, `sympy.S`, `nsimplify` (D38); `class` is refused.
- Limits: expressions up to 2,000 characters, exponents up to 10,000, a 10 s timeout per call.
  Computations run in separate processes: when the time runs out the process is killed and
  replaced (D32). Memory limit per process (Job Object on Windows, `RLIMIT_AS` on Linux).
- No exception leaves the server: every error has `code`, `message` and `example`.
- The streamable HTTP transport has no authentication: it listens on `127.0.0.1` by default. Do not
  bind it to `0.0.0.0` on a network you do not control.
- To report a vulnerability, see `SECURITY.md`.

## Development

How to propose a change, the test rules and how to open an issue: `CONTRIBUTING.md`. Tests run on a
local machine, not in GitHub Actions.

```powershell
uv run ruff check src tests
```

```powershell
uv run ruff format --check src tests
```

```powershell
uv run basedpyright
```

```powershell
uv run pytest -q
```

The suite includes real server runs over stdio and HTTP. The `lean_check` tests are skipped when
Lean is not installed. A test checks that the version badge above matches `VERSION`, and another
one scans the repo for personal data before publication.

## Documents

- `docs/AGENT_GUIDE.md`: how an AI uses the tools: search, units, errors, projects
- `docs/operations/`: every operation, one page for each level, with keys and an example that runs
- `docs/HANDBOOK.md`: plan of the mechanical handbooks, topics done and to do
- `AGENTS.md`: instructions for the AI agents that change this repo (`CLAUDE.md` points to it)
- `llms.txt`: index of the documents for a model that reads them from the web
- `NOTICE`: origin of the data inside the package
- `docs/PROJECTS.md`: the 197 guided projects, with inputs, steps and what is not computed
- `docs/spec/SPEC_OCE_MATH_MCP_V3.md`: contract of the 10 tools and table of the 101 drawers
- `docs/NAMING.md`: how to name products, parts, versions and files of a design, piece by piece
- `docs/DECISIONS.md`: decision log (the D numbers quoted in the code)
- `docs/BENCHMARK.md`: measured times
- `CHANGELOG.md`: version history
- `docs/RELEASING.md`: how a version is released (GitHub Release, About box, topics, tags)
- `llms-install.md`: installation guide for AI agents
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`: rules for contributors and for security reports

## Support

If this project is useful to you, you can support it with the buttons at the top of this page.

To hear about new versions: on the repository page choose **Watch, Custom, Releases** (GitHub
sends a notification for every release), or follow the feed
`https://github.com/oce-projects/oce-math-mcp/releases.atom`.

## Licence

Apache License 2.0, see `LICENSE` and `NOTICE`.

Third-party data inside the package (`src/oce_math_mcp/data/`), with source and attribution in
`NOTICE`: nuclide masses and decays from AME2020 and NUBASE2020 (CC BY 3.0 licence); abridged
atomic weights from IUPAC CIAAW; sizes of pipes, threads, hoses and ISO 286 tolerances. The CODATA physical constants come from SciPy (a dependency).
