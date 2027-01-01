"""eng_calc: engineering formulas (spec V3 section 12, D39).

The formula lives in the server: the model picks the operation and passes the data; the server
applies the formula, returns SI results with `units` and the formula used in `formula_used`.

The operations live in modules per area (eng_struct: area A; eng_mech: area B; eng_thermo: area C;
eng_elec: area D; eng_hydro: area E; eng_gas: area F; eng_tables: operations with tables, D44;
eng_solid: strength without tables, D46; eng_sci: constants, D47; eng_chem: chemistry, D48;
eng_nuc: nuclear physics, eng_modern: modern physics and relativity, D49; eng_steam: water and steam
IAPWS-IF97, D50; eng_psychro: psychrometrics, D51; eng_conv: Nusselt correlations, D52;
eng_hx: e-NTU heat exchangers, fins, transient, D53; eng_rad: radiation between surfaces, D54;
eng_em: electrostatics and capacitance, D55;
eng_mag: magnetism, inductance and induction, D56;
eng_linkage: mechanisms and epicyclic gear trains, D57;
eng_cable: catenary and plain bearings, D58;
eng_truss: trusses, D59;
eng_frame: 2D and 3D rigid-jointed frames, D126;
eng_control: control systems, signals and PLC timing, D127;
eng_inference: statistical inference, D128;
eng_optim: optimization and operations research, D129;
eng_finance: finance and valuation, D130;
eng_energy: vehicles, batteries and renewable energy, D131;
eng_info: information theory, codes and radio links, D132;
eng_crypto: cryptography for study, D133;
eng_printer: motion of 3D printers and CNC firmware, D134;
eng_install: low-voltage electrical installations, D135;
eng_building: room and building acoustics, building physics, D136;
eng_materials: composites, fracture, crack growth, creep, strain life, rainflow, diffusion, D137;
eng_radiation: reactor physics and radiation protection, D138;
eng_torsion: torsion of non-circular sections, D60;
eng_optics: geometric and wave optics, D64;
eng_electronics: practical electronics, D65;
eng_friction: friction in simple machines, D66;
eng_machines: electric machines, D67;
eng_plates: thin plates, D68;
eng_beams: continuous beams, D69;
eng_losses: local losses, Borda-Carnot, D70;
eng_holes: stress concentration at holes, D71;
eng_balance: unbalance and rotor balancing, D72;
eng_rolling: rolling without slipping, D73;
eng_kinetic: kinetic theory of gases, D87;
eng_grav: Newtonian gravitation, D88;
eng_stat: statistical mechanics, D98;
eng_waves: general wave functions and modulation, D100;
eng_frames: reference frames and Euler's equations of a rigid body, D102;
eng_scatter: nuclear scattering, Breit-Wigner, Rutherford and Mott, D105;
eng_photonics: electromagnetic radiation and astronomical photometry, D106;
eng_magnetics: magnetic dipoles and magnetic circuits, D107;
eng_qchem: electronegativity, Pauling and Mulliken, D110); this module loads them and
exposes `handle` and `OPS`.
"""

from __future__ import annotations

from . import (
    eng_arch,
    eng_balance,
    eng_beams,
    eng_boards,
    eng_building,
    eng_cable,
    eng_cases,
    eng_chem,
    eng_coil,
    eng_constructions,
    eng_control,
    eng_conv,
    eng_crypto,
    eng_data,
    eng_design,
    eng_drives,
    eng_elec,
    eng_electronics,
    eng_em,
    eng_energy,
    eng_engine_checks,
    eng_engine_design,
    eng_engines,
    eng_experiments,
    eng_fasteners,
    eng_fem,
    eng_filaments,
    eng_finance,
    eng_forming,
    eng_frame,
    eng_frame_modes,
    eng_frames,
    eng_friction,
    eng_gas,
    eng_gear_units,
    eng_gearbox,
    eng_grav,
    eng_hardware,
    eng_heads,
    eng_heat_safety,
    eng_hoist_audio,
    eng_holes,
    eng_home_energy,
    eng_house,
    eng_hx,
    eng_hydraulic_limits,
    eng_hydraulic_parts,
    eng_hydraulics,
    eng_hydro,
    eng_hydrogen,
    eng_inference,
    eng_info,
    eng_install,
    eng_joints,
    eng_kinetic,
    eng_linkage,
    eng_llm,
    eng_losses,
    eng_machines,
    eng_mag,
    eng_magnetics,
    eng_materials,
    eng_mech,
    eng_modern,
    eng_neural,
    eng_nuc,
    eng_offgrid,
    eng_optics,
    eng_optim,
    eng_parallel,
    eng_photonics,
    eng_plants,
    eng_plates,
    eng_printed,
    eng_printer,
    eng_profiles,
    eng_project,
    eng_psychro,
    eng_qchem,
    eng_quant,
    eng_rad,
    eng_radiation,
    eng_refrigerant,
    eng_reliability,
    eng_retrieval,
    eng_right_angle,
    eng_rolling,
    eng_router,
    eng_rules,
    eng_sampling,
    eng_scatter,
    eng_sci,
    eng_seals_flanges,
    eng_series,
    eng_services,
    eng_slotted,
    eng_small_parts,
    eng_solid,
    eng_standard_parts,
    eng_stat,
    eng_steam,
    eng_struct,
    eng_structures,
    eng_sun,
    eng_survey,
    eng_systems,
    eng_tables,
    eng_teeth,
    eng_thermo,
    eng_tokens,
    eng_torsion,
    eng_training,
    eng_truss,
    eng_turbo,
    eng_uncertainty,
    eng_vehicles,
    eng_vessel_parts,
    eng_vessels,
    eng_waves,
    eng_wiring,
    eng_workshop,
)
from .eng_base import OPS, handle

__all__ = [
    "OPS",
    "eng_arch",
    "eng_balance",
    "eng_beams",
    "eng_boards",
    "eng_building",
    "eng_cable",
    "eng_cases",
    "eng_chem",
    "eng_coil",
    "eng_constructions",
    "eng_control",
    "eng_conv",
    "eng_crypto",
    "eng_data",
    "eng_design",
    "eng_drives",
    "eng_elec",
    "eng_electronics",
    "eng_em",
    "eng_energy",
    "eng_engine_checks",
    "eng_engine_design",
    "eng_engines",
    "eng_experiments",
    "eng_fasteners",
    "eng_fem",
    "eng_filaments",
    "eng_finance",
    "eng_forming",
    "eng_frame",
    "eng_frame_modes",
    "eng_frames",
    "eng_friction",
    "eng_gas",
    "eng_gear_units",
    "eng_gearbox",
    "eng_grav",
    "eng_hardware",
    "eng_heads",
    "eng_heat_safety",
    "eng_hoist_audio",
    "eng_holes",
    "eng_home_energy",
    "eng_house",
    "eng_hx",
    "eng_hydraulic_limits",
    "eng_hydraulic_parts",
    "eng_hydraulics",
    "eng_hydro",
    "eng_hydrogen",
    "eng_inference",
    "eng_info",
    "eng_install",
    "eng_joints",
    "eng_kinetic",
    "eng_linkage",
    "eng_llm",
    "eng_losses",
    "eng_machines",
    "eng_mag",
    "eng_magnetics",
    "eng_materials",
    "eng_mech",
    "eng_modern",
    "eng_neural",
    "eng_nuc",
    "eng_offgrid",
    "eng_optics",
    "eng_optim",
    "eng_parallel",
    "eng_photonics",
    "eng_plants",
    "eng_plates",
    "eng_printed",
    "eng_printer",
    "eng_profiles",
    "eng_project",
    "eng_psychro",
    "eng_qchem",
    "eng_quant",
    "eng_rad",
    "eng_radiation",
    "eng_refrigerant",
    "eng_reliability",
    "eng_retrieval",
    "eng_right_angle",
    "eng_rolling",
    "eng_router",
    "eng_rules",
    "eng_sampling",
    "eng_scatter",
    "eng_sci",
    "eng_seals_flanges",
    "eng_series",
    "eng_services",
    "eng_slotted",
    "eng_small_parts",
    "eng_solid",
    "eng_standard_parts",
    "eng_stat",
    "eng_steam",
    "eng_struct",
    "eng_structures",
    "eng_sun",
    "eng_survey",
    "eng_systems",
    "eng_tables",
    "eng_teeth",
    "eng_thermo",
    "eng_tokens",
    "eng_torsion",
    "eng_training",
    "eng_truss",
    "eng_turbo",
    "eng_uncertainty",
    "eng_vehicles",
    "eng_vessel_parts",
    "eng_vessels",
    "eng_waves",
    "eng_wiring",
    "eng_workshop",
    "handle",
]
