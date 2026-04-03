from __future__ import annotations

from typing import Final

MAPPING_RULES: Final[list[dict[str, str]]] = [
    {
        "group": "simulation_region",
        "tidy3d": "size_sim_x/y/z",
        "lumerical": 'addfdtd + set("x span/y span/z span")',
        "unit": "meter",
        "validation": "> 0",
    },
    {
        "group": "simulation_dimension",
        "tidy3d": "2D/3D",
        "lumerical": 'addfdtd + set("dimension")',
        "unit": "enum",
        "validation": "2D or 3D",
    },
    {
        "group": "source_definition",
        "tidy3d": "injection_axis",
        "lumerical": 'addmode + set("injection axis")',
        "unit": "enum",
        "validation": "x/y/z",
    },
    {
        "group": "field_monitor",
        "tidy3d": "XY/XZ field sampling",
        "lumerical": 'adddftmonitor + set("monitor type")',
        "unit": "enum",
        "validation": "valid monitor type",
    },
    {
        "group": "port_coupling",
        "tidy3d": "mode efficiency proxy",
        "lumerical": "addport (FDTD)",
        "unit": "index",
        "validation": "mode index >= 1",
    },
    {
        "group": "boundary_conditions",
        "tidy3d": "PML/Symmetry/Periodic",
        "lumerical": "FDTD solver boundary options",
        "unit": "enum",
        "validation": "allowed boundary values only",
    },
    {
        "group": "pml_profile",
        "tidy3d": "PML layers/profile",
        "lumerical": "PML profile + pml_layers",
        "unit": "integer + enum",
        "validation": "pml_layers >= 8",
    },
]


def required_mapping_groups() -> set[str]:
    return {rule["group"] for rule in MAPPING_RULES}
