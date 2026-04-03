from __future__ import annotations

import argparse
import json
from pathlib import Path

DIMENSION_VALUES = {"2D", "3D"}
BOUNDARY_VALUES = {"PML", "Symmetric", "Anti-Symmetric", "Periodic", "Metal"}
PML_PROFILE_VALUES = {"standard", "stabilized", "steep angle"}
INJECTION_AXIS_VALUES = {"x", "y", "z"}
MONITOR_TYPE_VALUES = {"2D Z-normal", "2D Y-normal", "2D X-normal", "3D"}


def _require_positive(path: str, value: float, errors: list[str]) -> None:
    if not isinstance(value, (int, float)) or value <= 0:
        errors.append(f"{path} must be > 0")


def validate(config: dict) -> list[str]:
    errors: list[str] = []

    sim = config.get("simulation", {})
    dim = sim.get("dimension")
    if dim not in DIMENSION_VALUES:
        errors.append("simulation.dimension must be one of: 2D, 3D")

    _require_positive("simulation.x_span_m", sim.get("x_span_m"), errors)
    _require_positive("simulation.y_span_m", sim.get("y_span_m"), errors)
    _require_positive("simulation.z_span_m", sim.get("z_span_m"), errors)

    boundary = sim.get("boundary", {})
    for key in ("x_min", "x_max", "y_min", "y_max", "z_min", "z_max"):
        if boundary.get(key) not in BOUNDARY_VALUES:
            errors.append(f"simulation.boundary.{key} has invalid value")

    pml_layers = boundary.get("pml_layers")
    if not isinstance(pml_layers, int) or pml_layers < 8:
        errors.append("simulation.boundary.pml_layers must be integer >= 8")

    if boundary.get("pml_profile") not in PML_PROFILE_VALUES:
        errors.append("simulation.boundary.pml_profile has invalid value")

    source = config.get("source", {})
    if source.get("injection_axis") not in INJECTION_AXIS_VALUES:
        errors.append("source.injection_axis must be one of: x, y, z")

    wl_start = source.get("wavelength_start_m")
    wl_stop = source.get("wavelength_stop_m")
    _require_positive("source.wavelength_start_m", wl_start, errors)
    _require_positive("source.wavelength_stop_m", wl_stop, errors)
    if isinstance(wl_start, (int, float)) and isinstance(wl_stop, (int, float)) and wl_start >= wl_stop:
        errors.append("source.wavelength_start_m must be < source.wavelength_stop_m")

    monitors = config.get("monitors", {})
    for name in ("dft_xy", "dft_xz"):
        m = monitors.get(name, {})
        if m.get("monitor_type") not in MONITOR_TYPE_VALUES:
            errors.append(f"monitors.{name}.monitor_type has invalid value")

    port = monitors.get("port_output", {})
    mode_index = port.get("mode_index")
    if not isinstance(mode_index, int) or mode_index < 1:
        errors.append("monitors.port_output.mode_index must be integer >= 1")

    design = config.get("design", {})
    for key in (
        "si_pixel_size_m",
        "sin_pixel_size_m",
        "radius_si_m",
        "radius_sin_m",
        "beta_si",
        "beta_sin",
        "beta_penalty",
    ):
        _require_positive(f"design.{key}", design.get(key), errors)

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Step 3 Lumerical parameter config")
    parser.add_argument("--config", required=True, help="Path to config JSON")
    args = parser.parse_args()

    path = Path(args.config)
    if not path.exists():
        raise FileNotFoundError(f"config file not found: {path}")

    config = json.loads(path.read_text(encoding="utf-8-sig"))
    errors = validate(config)

    if errors:
        print("VALIDATION_FAILED")
        for err in errors:
            print(f"- {err}")
        raise SystemExit(1)

    print("VALIDATION_OK")


if __name__ == "__main__":
    main()
