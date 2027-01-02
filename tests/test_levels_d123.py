"""Levels (D123): OCE_MATH_LEVELS lists only the drawers of the chosen levels.

An agent that builds web pages needs basic arithmetic, not beam deflection: listing every drawer to
it only makes its prompt longer. The drawers are grouped into numbered levels; a client gives the
levels it needs as a list (`1,9`), a range (`1-7`) or both (`1,3-5,9`). `0`, or no variable, lists
every drawer. Numbers never change once released: new levels are added at the end.
"""

from __future__ import annotations

import json

import anyio
import pytest

from oce_math_mcp import drawers, levels
from oce_math_mcp.cli import main
from oce_math_mcp.drawers import DRAWERS
from oce_math_mcp.levels import ENV, LEVELS
from oce_math_mcp.server import build_server
from tests.conftest import ROOT, call

SPEC_MD = (ROOT / "docs" / "spec" / "SPEC_OCE_MATH_MCP_V3.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")

# Frozen on 2026-12-21 (decision D123): a client that writes `1,9-10` must always get the same tools.
FROZEN = {
    1: ("math_eval", "math_verify", "projects"),
    2: ("date_calc",),
    3: ("math_algebra",),
    4: ("math_calculus",),
    5: ("math_vector",),
    6: ("math_ode_transforms",),
    7: ("math_numeric",),
    8: ("number_primes", "number_modular", "number_integers"),
    9: ("geom3d_transforms", "geom3d_measure", "geom3d_sketch"),
    10: ("eng_structures", "eng_stress", "eng_dynamics"),
    11: ("eng_fluids", "eng_thermo", "eng_heat"),
    12: ("eng_electrical", "eng_optics_waves"),
    13: ("eng_modern_physics", "eng_chemistry"),
    14: ("math_physics",),
    15: ("python_sandbox", "lean_check"),
    16: ("robotics",),
    17: ("cnc",),
    18: ("control_signals", "outdoor_devices", "drive_parts"),
    19: ("statistics", "shapes_tests"),
    20: ("optimization", "material_choice", "drawing_tolerances"),
    21: ("finance",),
    22: ("vehicle_energy", "conveying_lifting"),
    23: ("information_codes",),
    24: ("cryptography_study",),
    25: ("printer_motion", "printed_parts"),
    26: ("electrical_installations", "electrical_loads"),
    27: ("acoustics_building", "thermal_plants"),
    28: ("materials", "printed_gearboxes"),
    29: ("nuclear_radiation",),
    30: ("llm_inference",),
    31: ("computer_hardware",),
    32: ("quantization",),
    33: ("multi_gpu",),
    34: ("model_architecture",),
    35: ("tokenizers",),
    36: ("sampling_quality",),
    37: ("model_training",),
    38: ("retrieval",),
    39: ("neural_networks",),
    40: ("uncertainty_tolerances", "molds"),
    41: ("design_common", "eng_machine_design"),
    42: ("bearings_drives", "gears_belts", "reducers"),
    43: ("constructions", "soil_foundations"),
    44: ("surveying", "machines_processes"),
    45: ("power_boards", "electronic_parts"),
    46: ("piston_engines", "engine_design", "engine_mixture"),
    47: ("boats_aircraft", "turbines_rockets", "processes_plants"),
    48: ("forming_molding", "machine_tools"),
    49: ("reliability_production", "gear_units", "belts"),
    50: ("building_services", "water_sun", "shelter_water"),
    51: ("oil_hydraulics", "hydraulic_systems"),
    52: ("hydraulic_parts", "machine_elements"),
    53: ("seals_flanges", "standard_parts", "semifinished_parts"),
    54: ("hydraulic_limits", "strength_vibration", "gears_mechanisms"),
    55: ("home_energy", "hydrogen"),
}


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV, raising=False)
    monkeypatch.delenv(drawers.ENV, raising=False)


def _names(spec: str) -> list[str]:
    return [t["name"] for t in drawers.listed_tools("drawers", levels.parse(spec))]


def test_levels_are_frozen() -> None:
    assert {lv.number: lv.tools for lv in LEVELS} == FROZEN


def test_every_drawer_is_in_exactly_one_level() -> None:
    got = sorted(n for lv in LEVELS for n in lv.tools)
    assert got == sorted(d.name for d in DRAWERS)


def test_level_numbers_start_at_1_without_gaps() -> None:
    assert [lv.number for lv in LEVELS] == list(range(1, len(LEVELS) + 1))
    assert all(lv.title for lv in LEVELS)


@pytest.mark.parametrize(
    ("spec", "want"),
    [
        ("1", (1,)),
        ("1,9", (1, 9)),
        ("1-3", (1, 2, 3)),
        ("1,3-5,9", (1, 3, 4, 5, 9)),
        (" 9 , 1 ", (1, 9)),
        ("2,2,1-2", (1, 2)),
        ("15-15", (15,)),
    ],
)
def test_parse_lists_and_ranges(spec: str, want: tuple[int, ...]) -> None:
    assert levels.parse(spec) == want


@pytest.mark.parametrize("spec", ["", "   ", "0", " 0 ", "1,0", "0-3"])
def test_zero_or_empty_means_every_level(spec: str) -> None:
    assert levels.parse(spec) is None


@pytest.mark.parametrize(
    ("spec", "message"),
    [
        ("56", "unknown level 56"),
        ("1,99", "unknown level 99"),
        ("5-3", "range 5-3"),
        ("1,,3", "empty"),
        ("a", "'a'"),
        ("1-", "'1-'"),
        ("-1", "'-1'"),
        ("1.5", "'1.5'"),
        ("2-99", "unknown level 99"),
    ],
)
def test_wrong_levels_are_refused_with_the_valid_ones(spec: str, message: str) -> None:
    with pytest.raises(ValueError, match="OCE_MATH_LEVELS") as err:
        levels.parse(spec)
    assert message in str(err.value)
    assert "1-55" in str(err.value)


def test_listed_drawers_keep_the_order_of_the_drawers() -> None:
    assert _names("1") == ["math_eval", "math_verify", "projects"]
    assert _names("9,1") == [
        "math_eval",
        "math_verify",
        "geom3d_transforms",
        "geom3d_measure",
        "geom3d_sketch",
        "projects",
    ]
    assert _names("0") == [d.name for d in DRAWERS]


def test_environment_variable_chooses_the_listed_drawers(monkeypatch: pytest.MonkeyPatch) -> None:
    assert drawers.listed_names() == [d.name for d in DRAWERS]
    monkeypatch.setenv(ENV, "1,10")
    assert drawers.listed_names() == [
        "math_eval",
        "math_verify",
        "eng_structures",
        "eng_stress",
        "eng_dynamics",
        "projects",
    ]
    monkeypatch.setenv(ENV, "0")
    assert drawers.listed_names() == [d.name for d in DRAWERS]


def test_levels_need_the_drawers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(drawers.ENV, "classic")
    monkeypatch.setenv(ENV, "1")
    with pytest.raises(ValueError, match="OCE_MATH_TOOLSET=classic"):
        drawers.listed_tools()
    monkeypatch.setenv(ENV, "0")
    assert drawers.listed_names() == drawers.listed_names("classic")


def test_server_lists_only_the_chosen_levels(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV, "1")
    tools = anyio.run(build_server(pool=None).list_tools)
    assert [t.name for t in tools] == ["math_eval", "math_verify", "projects"]


def test_a_hidden_drawer_can_still_be_called(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV, "1")
    resp = call("number_primes", operation="factorint", n=360)
    assert resp["ok"] is True
    assert resp["result"]["factors"] == {"2": 3, "3": 2, "5": 1}


def test_wrong_levels_stop_the_server_at_start(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(ENV, "1,99")
    assert main(["--no-pool"]) == 2
    err = capsys.readouterr().err
    assert "unknown level 99" in err


def test_dump_schemas_prints_only_the_chosen_levels(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(ENV, "2")
    assert main(["--dump-schemas", "--format", "openai"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert [t["function"]["name"] for t in out] == ["date_calc"]


def test_dump_schemas_refuses_wrong_levels(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(drawers.ENV, "classic")
    monkeypatch.setenv(ENV, "1")
    assert main(["--dump-schemas"]) == 2
    assert "OCE_MATH_TOOLSET=classic" in capsys.readouterr().err


def test_level_1_is_small() -> None:
    # The point of the levels: an agent that only needs arithmetic reads a short menu.
    # Measured on 2026-12-21: 2,323 characters in the spec table (MCP format).
    assert levels.size(levels.parse("1")) < 4_000  # 2,323 before the projects (D154)
    assert levels.size(None) == sum(levels.size((lv.number,)) for lv in LEVELS)


def test_spec_has_the_generated_level_table() -> None:
    assert levels.markdown_table() in SPEC_MD


def test_readme_documents_the_levels() -> None:
    assert "OCE_MATH_LEVELS" in README
    for lv in LEVELS:
        assert f"| {lv.number} |" in README, lv.number


def test_self_check_passes_with_levels(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The check calls a drawer of level 12 even when only level 1 is listed: hidden drawers answer.
    monkeypatch.setenv(ENV, "1")
    code = main(["--self-check"])
    rep = json.loads(capsys.readouterr().out)
    assert code == 0, rep
    assert rep["tools"] == 3
    assert [c["name"] for c in rep["checks"]] == [
        "initialize",
        "tools/list",
        "math_eval",
        "eng_optics_waves",
    ]


def test_self_check_with_the_classic_tools_calls_eng_calc(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(drawers.ENV, "classic")
    code = main(["--self-check"])
    rep = json.loads(capsys.readouterr().out)
    assert code == 0, rep
    assert rep["tools"] == 10
    assert rep["checks"][-1]["name"] == "eng_calc"
