"""Levels (decision D123): numbered groups of drawers, chosen with OCE_MATH_LEVELS.

An agent that writes web pages needs arithmetic, not beam deflection; every listed schema makes its
prompt longer, and local models with a small context feel it most. The drawers (30 since D125) are grouped into
numbered levels by subject. `OCE_MATH_LEVELS` takes a list (`1,9`), a range (`1-7`) or both
(`1,3-5,9`); `0`, an empty value or no variable lists every drawer. A drawer outside the chosen
levels is not listed but can still be called. The numbers never change once released: new levels
are added at the end.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

ENV = "OCE_MATH_LEVELS"


@dataclass(frozen=True)
class Level:
    number: int
    title: str
    tools: tuple[str, ...]


LEVELS: tuple[Level, ...] = (
    Level(1, "basic arithmetic and checking", ("math_eval", "math_verify", "projects")),
    Level(2, "dates and deadlines", ("date_calc",)),
    Level(3, "algebra: equations, systems, matrices, polynomials", ("math_algebra",)),
    Level(4, "calculus: derivatives, integrals, limits, series", ("math_calculus",)),
    Level(5, "vector calculus and optimization", ("math_vector",)),
    Level(6, "differential equations and transforms", ("math_ode_transforms",)),
    Level(7, "numerical methods and plots", ("math_numeric",)),
    Level(8, "number theory", ("number_primes", "number_modular", "number_integers")),
    Level(9, "3D geometry and CAD", ("geom3d_transforms", "geom3d_measure", "geom3d_sketch")),
    Level(
        10,
        "mechanics: structures, stress, dynamics, cams",
        ("eng_structures", "eng_stress", "eng_dynamics"),
    ),
    Level(11, "fluids and heat", ("eng_fluids", "eng_thermo", "eng_heat")),
    Level(12, "electrical engineering and optics", ("eng_electrical", "eng_optics_waves")),
    Level(13, "modern physics and chemistry", ("eng_modern_physics", "eng_chemistry")),
    Level(14, "theoretical physics", ("math_physics",)),
    Level(15, "code execution: Python and Lean", ("python_sandbox", "lean_check")),
    Level(16, "robotics: robot arms and wheeled robots", ("robotics",)),
    Level(17, "CNC: tool life, finish, arcs, offsets, threads, 5 axes", ("cnc",)),
    Level(
        18,
        "control systems, signals, PLC timing; sealed devices, motorcycle lean; flexures, couplings, actuators, bearing grease",
        ("control_signals", "outdoor_devices", "drive_parts"),
    ),
    Level(
        19,
        "statistics: tests, intervals, regression, ANOVA, Bayes; geometry, sections, fatigue tests, encoders, plastics",
        ("statistics", "shapes_tests"),
    ),
    Level(
        20,
        "optimization: networks, knapsack, QP, CPM; materials: data, choice, tests; drawing, tolerances, flat patterns",
        ("optimization", "material_choice", "drawing_tolerances"),
    ),
    Level(21, "finance: loans, bonds, options, cost of capital, appraisal", ("finance",)),
    Level(
        22,
        "vehicle and energy: road load, EV range, batteries, PV, wind, gear motors; conveyors, lifts, cranes, trains, fire",
        ("vehicle_energy", "conveying_lifting"),
    ),
    Level(
        23,
        "information and codes: entropy, Huffman, Hamming, CRC, checksums, capacity, link budget, BER",
        ("information_codes",),
    ),
    Level(
        24,
        "cryptography for study (not for real keys): RSA, DH, ElGamal, elliptic curves, classical ciphers, hashes",
        ("cryptography_study",),
    ),
    Level(
        25,
        "3D printing: design of printed parts (walls, fits, snaps, screws, strength), motion of printers, hot end and bed",
        ("printer_motion", "printed_parts"),
    ),
    Level(
        26,
        "electrical installations: cables, short circuit, protection, earthing; loads, power factor, motors, light, PV strings",
        ("electrical_installations", "electrical_loads"),
    ),
    Level(
        27,
        "acoustics and building physics: reverberation, insulation, noise, U-value, Glaser; furnaces, steam, cold rooms, drying",
        ("acoustics_building", "thermal_plants"),
    ),
    Level(
        28,
        "materials: composites, fracture, creep, strain life, diffusion, filaments; slotted profiles; printed gearbox series",
        ("materials", "printed_gearboxes"),
    ),
    Level(
        29,
        "reactor physics and radiation protection: criticality, kinetics, decay heat, shielding, dose, counting",
        ("nuclear_radiation",),
    ),
    Level(
        30,
        "language models at inference: memory, reading and writing speed, drafts, experts, conversations, queues",
        ("llm_inference",),
    ),
    Level(
        31,
        "computer hardware: memory, processors, caches, PCI Express and other links, disks, power, cost",
        ("computer_hardware",),
    ),
    Level(
        32,
        "number formats and quantization: fp8, bf16, scales and zero points, GGUF, NF4, noise, GPTQ, sparsity",
        ("quantization",),
    ),
    Level(
        33,
        "several cards together: speed-up laws, collectives, splits by tensor, layer and expert, pipelines",
        ("multi_gpu",),
    ),
    Level(
        34,
        "architecture of language models: parameters, operations, attention, RoPE, norms, experts, state spaces, images",
        ("model_architecture",),
    ),
    Level(
        35,
        "tokenizers and context: BPE, WordPiece, Unigram, UTF-8, token statistics, chunks, context and price",
        ("tokenizers",),
    ),
    Level(
        36,
        "sampling and quality: temperature, top-p, min-p, beams, perplexity, calibration, model comparison, BLEU, pass@k",
        ("sampling_quality",),
    ),
    Level(
        37,
        "training: optimizers, schedules, memory, time and cost, scaling laws, LoRA, distillation, DPO, PPO, GRPO, merging",
        ("model_training",),
    ),
    Level(
        38,
        "embeddings and search: similarity, BM25, rank fusion, recall and nDCG, vector indexes, product quantization, MaxSim",
        ("retrieval",),
    ),
    Level(
        39,
        "neural networks: activations, backpropagation, convolutions, LSTM, confusion and ROC, diffusion, VAE, audio",
        ("neural_networks",),
    ),
    Level(
        40,
        "uncertainty and tolerances: budget (GUM), Monte Carlo, conformity, Cpk, tolerance chains, fits; injection moulds",
        ("uncertainty_tolerances", "molds"),
    ),
    Level(
        41,
        "shared by many projects: operating point, duty cycle, heating, motor choice, costs; bolts, welds, pins, springs, slings",
        ("design_common", "eng_machine_design"),
    ),
    Level(
        42,
        "bearings, bushings, shafts, screws and guides; gears, belts, chains, ropes, brakes",
        ("bearings_drives", "gears_belts", "reducers"),
    ),
    Level(
        43,
        "constructions: columns and scaffolds, snow and wind, concrete, timber, stairs; soils, footings, retaining walls",
        ("constructions", "soil_foundations"),
    ),
    Level(
        44,
        "surveying and maps: distances, UTM, traverses, earthwork, altitude, tides; compressors, turbines, quality",
        ("surveying", "machines_processes"),
    ),
    Level(
        45,
        "power electronics and circuit boards: converters, MOSFET, tracks, impedance, circuits, noise, filters, antennas",
        ("power_boards", "electronic_parts"),
    ),
    Level(
        46,
        "piston engines: power, pressure, balance, valves; two-stroke ports, piston, rod, crankshaft, head, cooling",
        ("piston_engines", "engine_design", "engine_mixture"),
    ),
    Level(
        47,
        "boats, aircraft, drones, rockets: stability, propellers, hover; turbines, nozzles; brazing, erosion, fire, conveyors",
        ("boats_aircraft", "turbines_rockets", "processes_plants"),
    ),
    Level(
        48,
        "forming, casting, welding heat, hardness; milling machines, cutting tools, laser cutting",
        ("forming_molding", "machine_tools"),
    ),
    Level(
        49,
        "reliability and production: MTBF, redundancy, spares, lots, OEE, backups; gear units, belts and chains, design rules",
        ("reliability_production", "gear_units", "belts"),
    ),
    Level(
        50,
        "building services: heating, heat pumps, ducts, cooling, flues, water, sun, rain; shelter air, filters, disinfection",
        ("building_services", "water_sun", "shelter_water"),
    ),
    Level(
        51,
        "oil hydraulics: cylinders, cycle and accumulator, pump, tubes, hoses, tank, heating of the oil; pressure vessels",
        ("oil_hydraulics", "hydraulic_systems"),
    ),
    Level(
        52,
        "hydraulic parts: intensifiers, dampers, coolers, tube exchangers, ports, blind holes, threads, lugs; machine elements",
        ("hydraulic_parts", "machine_elements"),
    ),
    Level(
        53,
        "seals, flanges, standard parts: O-rings, SAE and PN flanges, motor faces, screws, bearings; bars, tubes, splines",
        ("seals_flanges", "standard_parts", "semifinished_parts"),
    ),
    Level(
        54,
        "limits of hydraulics: hammer, cavitation, cushions, valves; buckling, vibration; gears, belts, chains, toggles",
        ("hydraulic_limits", "strength_vibration", "gears_mechanisms"),
    ),
    Level(
        55,
        "energy for a house and hydrogen: costs, cogeneration, water, biogas; cell, tank, engine, fuel cell, microturbine",
        ("home_energy", "hydrogen"),
    ),
)

_BY_NUMBER = {lv.number: lv for lv in LEVELS}
_RANGE = f"1-{LEVELS[-1].number}"
_TOKEN = re.compile(r"^(\d+)(?:-(\d+))?$")


def _refuse(text: str, why: str) -> ValueError:
    return ValueError(
        f"{ENV}={text!r}: {why}. Use level numbers {_RANGE}, a list (1,9), a range (1-7) or both "
        "(1,3-5,9); 0 lists every level."
    )


def parse(text: str) -> tuple[int, ...] | None:
    """The chosen level numbers, sorted; None means every level (empty value or 0)."""
    if not text.strip():
        return None
    chosen: set[int] = set()
    for raw in text.split(","):
        token = raw.strip()
        if not token:
            raise _refuse(text, "empty item between commas")
        m = _TOKEN.match(token)
        if m is None:
            raise _refuse(text, f"{token!r} is not a level or a range")
        low = int(m.group(1))
        high = int(m.group(2)) if m.group(2) is not None else low
        if high < low:
            raise _refuse(text, f"range {low}-{high} goes backwards")
        if low == 0:
            return None
        for n in (low, high):
            if n not in _BY_NUMBER:
                raise _refuse(text, f"unknown level {n}")
        chosen.update(range(low, high + 1))
    return tuple(sorted(chosen))


def selected() -> tuple[int, ...] | None:
    """Levels from OCE_MATH_LEVELS; None means every level."""
    return parse(os.environ.get(ENV, ""))


def tool_names(chosen: tuple[int, ...] | None) -> set[str] | None:
    """Drawer names of the chosen levels; None means every drawer."""
    if chosen is None:
        return None
    return {name for n in chosen for name in _BY_NUMBER[n].tools}


def size(chosen: tuple[int, ...] | None) -> int:
    """Characters of the schemas of the chosen levels, as in the spec table (MCP format)."""
    from .drawers import drawer_schema

    names = tool_names(chosen)
    total = 0
    for lv in LEVELS:
        for name in lv.tools:
            if names is None or name in names:
                total += len(json.dumps(drawer_schema(name), ensure_ascii=False))
    return total


def markdown_table() -> str:
    """Table of the levels for the spec (between the LEVELS-START/END markers)."""
    rows = [
        "<!-- LEVELS-START -->",
        "| Level | Subject | Tools | Characters of the schemas |",
        "|---|---|---|---|",
        f"| 0 | every level | all {sum(len(lv.tools) for lv in LEVELS)} | {size(None)} |",
    ]
    for lv in LEVELS:
        tools = ", ".join(f"`{t}`" for t in lv.tools)
        rows.append(f"| {lv.number} | {lv.title} | {tools} | {size((lv.number,))} |")
    return "\n".join(rows) + "\n"
