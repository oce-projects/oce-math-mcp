# Every operation

Every calculation of the server, one page for each level. Written by `tools/docs/operations_pages.py`: do not
edit by hand. Each example is the argument of the tool `calculate` (`OCE_MATH_TOOLSET=auto`), and a test runs them all.
With the drawers call the tool of the title with the same `operation`; for the drawers of `eng_calc` the inputs stay in
`params`, for the other tools they go beside `operation`.

| Level | Subject | Operations |
|---|---|---|
| 1 | [basic arithmetic and checking](level-01.md) | 12 |
| 2 | [dates and deadlines](level-02.md) | 12 |
| 3 | [algebra: equations, systems, matrices, polynomials](level-03.md) | 10 |
| 4 | [calculus: derivatives, integrals, limits, series](level-04.md) | 8 |
| 5 | [vector calculus and optimization](level-05.md) | 10 |
| 6 | [differential equations and transforms](level-06.md) | 6 |
| 7 | [numerical methods and plots](level-07.md) | 11 |
| 8 | [number theory](level-08.md) | 26 |
| 9 | [3D geometry and CAD](level-09.md) | 24 |
| 10 | [mechanics: structures, stress, dynamics, cams](level-10.md) | 32 |
| 11 | [fluids and heat](level-11.md) | 31 |
| 12 | [electrical engineering and optics](level-12.md) | 23 |
| 13 | [modern physics and chemistry](level-13.md) | 18 |
| 14 | [theoretical physics](level-14.md) | 5 |
| 15 | [code execution: Python and Lean](level-15.md) | 2 |
| 16 | [robotics: robot arms and wheeled robots](level-16.md) | 6 |
| 17 | [CNC: tool life, finish, arcs, offsets, threads, 5 axes](level-17.md) | 6 |
| 18 | [control systems, signals, PLC timing; sealed devices, motorcycle lean; flexures, couplings, actuators, bearing grease](level-18.md) | 27 |
| 19 | [statistics: tests, intervals, regression, ANOVA, Bayes; geometry, sections, fatigue tests, encoders, plastics](level-19.md) | 20 |
| 20 | [optimization: networks, knapsack, QP, CPM; materials: data, choice, tests; drawing, tolerances, flat patterns](level-20.md) | 34 |
| 21 | [finance: loans, bonds, options, cost of capital, appraisal](level-21.md) | 12 |
| 22 | [vehicle and energy: road load, EV range, batteries, PV, wind, gear motors; conveyors, lifts, cranes, trains, fire](level-22.md) | 21 |
| 23 | [information and codes: entropy, Huffman, Hamming, CRC, checksums, capacity, link budget, BER](level-23.md) | 12 |
| 24 | [cryptography for study (not for real keys): RSA, DH, ElGamal, elliptic curves, classical ciphers, hashes](level-24.md) | 8 |
| 25 | [3D printing: design of printed parts (walls, fits, snaps, screws, strength), motion of printers, hot end and bed](level-25.md) | 24 |
| 26 | [electrical installations: cables, short circuit, protection, earthing; loads, power factor, motors, light, PV strings](level-26.md) | 24 |
| 27 | [acoustics and building physics: reverberation, insulation, noise, U-value, Glaser; furnaces, steam, cold rooms, drying](level-27.md) | 23 |
| 28 | [materials: composites, fracture, creep, strain life, diffusion, filaments; slotted profiles; printed gearbox series](level-28.md) | 21 |
| 29 | [reactor physics and radiation protection: criticality, kinetics, decay heat, shielding, dose, counting](level-29.md) | 8 |
| 30 | [language models at inference: memory, reading and writing speed, drafts, experts, conversations, queues](level-30.md) | 8 |
| 31 | [computer hardware: memory, processors, caches, PCI Express and other links, disks, power, cost](level-31.md) | 12 |
| 32 | [number formats and quantization: fp8, bf16, scales and zero points, GGUF, NF4, noise, GPTQ, sparsity](level-32.md) | 10 |
| 33 | [several cards together: speed-up laws, collectives, splits by tensor, layer and expert, pipelines](level-33.md) | 8 |
| 34 | [architecture of language models: parameters, operations, attention, RoPE, norms, experts, state spaces, images](level-34.md) | 10 |
| 35 | [tokenizers and context: BPE, WordPiece, Unigram, UTF-8, token statistics, chunks, context and price](level-35.md) | 10 |
| 36 | [sampling and quality: temperature, top-p, min-p, beams, perplexity, calibration, model comparison, BLEU, pass@k](level-36.md) | 10 |
| 37 | [training: optimizers, schedules, memory, time and cost, scaling laws, LoRA, distillation, DPO, PPO, GRPO, merging](level-37.md) | 12 |
| 38 | [embeddings and search: similarity, BM25, rank fusion, recall and nDCG, vector indexes, product quantization, MaxSim](level-38.md) | 10 |
| 39 | [neural networks: activations, backpropagation, convolutions, LSTM, confusion and ROC, diffusion, VAE, audio](level-39.md) | 12 |
| 40 | [uncertainty and tolerances: budget (GUM), Monte Carlo, conformity, Cpk, tolerance chains, fits; injection moulds](level-40.md) | 21 |
| 41 | [shared by many projects: operating point, duty cycle, heating, motor choice, costs; bolts, welds, pins, springs, slings](level-41.md) | 24 |
| 42 | [bearings, bushings, shafts, screws and guides; gears, belts, chains, ropes, brakes](level-42.md) | 28 |
| 43 | [constructions: columns and scaffolds, snow and wind, concrete, timber, stairs; soils, footings, retaining walls](level-43.md) | 21 |
| 44 | [surveying and maps: distances, UTM, traverses, earthwork, altitude, tides; compressors, turbines, quality](level-44.md) | 23 |
| 45 | [power electronics and circuit boards: converters, MOSFET, tracks, impedance, circuits, noise, filters, antennas](level-45.md) | 24 |
| 46 | [piston engines: power, pressure, balance, valves; two-stroke ports, piston, rod, crankshaft, head, cooling](level-46.md) | 25 |
| 47 | [boats, aircraft, drones, rockets: stability, propellers, hover; turbines, nozzles; brazing, erosion, fire, conveyors](level-47.md) | 27 |
| 48 | [forming, casting, welding heat, hardness; milling machines, cutting tools, laser cutting](level-48.md) | 21 |
| 49 | [reliability and production: MTBF, redundancy, spares, lots, OEE, backups; gear units, belts and chains, design rules](level-49.md) | 26 |
| 50 | [building services: heating, heat pumps, ducts, cooling, flues, water, sun, rain; shelter air, filters, disinfection](level-50.md) | 28 |
| 51 | [oil hydraulics: cylinders, cycle and accumulator, pump, tubes, hoses, tank, heating of the oil; pressure vessels](level-51.md) | 20 |
| 52 | [hydraulic parts: intensifiers, dampers, coolers, tube exchangers, ports, blind holes, threads, lugs; machine elements](level-52.md) | 23 |
| 53 | [seals, flanges, standard parts: O-rings, SAE and PN flanges, motor faces, screws, bearings; bars, tubes, splines](level-53.md) | 28 |
| 54 | [limits of hydraulics: hammer, cavitation, cushions, valves; buckling, vibration; gears, belts, chains, toggles](level-54.md) | 33 |
| 55 | [energy for a house and hydrogen: costs, cogeneration, water, biogas; cell, tank, engine, fuel cell, microturbine](level-55.md) | 24 |
