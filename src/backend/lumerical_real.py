from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.backend.lumerical_minimal import LumericalMinimalBackend, StaticSimulationSummary


@dataclass
class RealSimulationResult:
    field_data: dict
    summary: StaticSimulationSummary
    fsp_path: str


def _load_lumapi(lumapi_path: str):
    spec = importlib.util.spec_from_file_location("lumapi", lumapi_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load lumapi from: {lumapi_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _to_1d_list(value: Any) -> list[float]:
    try:
        import numpy as np  # type: ignore

        arr = np.array(value)
        arr = np.squeeze(arr)
        if arr.ndim == 0:
            return [float(arr)]
        return [float(v) for v in arr.tolist()]
    except Exception:
        if isinstance(value, list):
            return [float(v) for v in value]
        return [float(value)]


def _to_2d_real_list(value: Any) -> list[list[float]]:
    try:
        import numpy as np  # type: ignore

        arr = np.array(value)
        arr = np.real(np.squeeze(arr))
        if arr.ndim == 1:
            return [[float(v) for v in arr.tolist()]]
        if arr.ndim != 2:
            raise ValueError(f"unexpected field rank: {arr.ndim}")
        return [[float(v) for v in row] for row in arr.tolist()]
    except Exception as exc:
        raise ValueError(f"failed to convert field array to 2D list: {exc}") from exc


def _build_layout(fdtd, config: dict) -> None:
    sim = config["simulation"]
    source = config["source"]
    monitors = config["monitors"]
    materials = config.get("materials", {})
    geometry = config.get("geometry", {})
    backend_cfg = config.get("backend", {})

    mesh = sim.get("mesh", {})
    boundary = sim["boundary"]

    # Exact mapping from AdjointPlugin6GratingCoupler notebook parameters.
    wl_center = 0.5 * (float(source["wavelength_start_m"]) + float(source["wavelength_stop_m"]))
    w_thick = float(geometry.get("w_thick_m", 0.22e-6))
    w_width = float(geometry.get("w_width_m", 0.5e-6))
    w_length = float(geometry.get("w_length_m", 1.0e-6))
    box_thick = float(geometry.get("box_thick_m", 1.6e-6))
    spot_size = float(geometry.get("spot_size_m", 2.5e-6))
    fiber_tilt_deg = float(geometry.get("fiber_tilt_deg", 10.0))
    src_offset = float(geometry.get("src_offset_m", 0.05e-6))
    gc_width = float(geometry.get("gc_width_m", 4.0e-6))
    gc_length = float(geometry.get("gc_length_m", 4.0e-6))
    dr_grid = float(geometry.get("dr_grid_size_m", 0.02e-6))
    border_buffer = float(geometry.get("border_buffer_m", 0.16e-6))
    pml_spacing = float(geometry.get("pml_spacing_m", 0.6 * wl_center))
    eff_inf = float(geometry.get("eff_inf_m", 100e-6))

    size_x = pml_spacing + w_length + gc_length + 2.0 * border_buffer
    size_y = gc_width + 2.0 * pml_spacing + 2.0 * border_buffer
    size_z = w_thick + box_thick + 2.0 * pml_spacing
    center_z = size_z / 2.0 - pml_spacing - w_thick / 2.0
    src_pos_z = w_thick / 2.0 + src_offset
    mon_pos_x = -size_x / 2.0 + 0.25 * wl_center
    mon_w = int(3.0 * w_width / dr_grid) * dr_grid
    mon_h = int(5.0 * w_thick / dr_grid) * dr_grid
    nx = int((gc_length + 2.0 * border_buffer) / dr_grid)
    ny = int((gc_width + 2.0 * border_buffer) / dr_grid / 2.0)
    dr_size_x = nx * dr_grid
    dr_size_y = 2.0 * ny * dr_grid
    dr_center_x = -size_x / 2.0 + w_length + dr_size_x / 2.0

    fdtd.newproject()
    fdtd.addfdtd()
    if sim.get("dimension") == "2D":
        fdtd.set("dimension", "2D")
    fdtd.set("x span", size_x)
    fdtd.set("y span", size_y)
    fdtd.set("z span", size_z)
    fdtd.set("z", center_z)
    fdtd.set("simulation time", float(backend_cfg.get("simulation_time_s", 1.2e-12)))
    fdtd.set("x min bc", boundary["x_min"])
    fdtd.set("x max bc", boundary["x_max"])
    fdtd.set("y min bc", boundary["y_min"])
    fdtd.set("y max bc", boundary["y_max"])
    fdtd.set("z min bc", boundary["z_min"])
    fdtd.set("z max bc", boundary["z_max"])
    fdtd.set("background material", materials.get("cladding", "SiO2 (Glass) - Palik"))

    fdtd.addmesh()
    fdtd.set("name", "mesh_override")
    fdtd.set("x span", dr_size_x + 2.0 * border_buffer)
    fdtd.set("y span", dr_size_y + 2.0 * border_buffer)
    fdtd.set("z span", w_thick)
    fdtd.set("x", dr_center_x)
    fdtd.set("z", center_z)
    fdtd.set("dx", float(mesh.get("dx_m", 20e-9)))
    fdtd.set("dy", float(mesh.get("dy_m", 20e-9)))
    fdtd.set("dz", float(mesh.get("dz_m", 20e-9)))

    def set_material_with_fallback(preferred: str, fallbacks: list[str]) -> str:
        for name in [preferred] + fallbacks:
            try:
                fdtd.set("material", name)
                return name
            except Exception:
                continue
        raise ValueError(f"no available material from candidates: {[preferred] + fallbacks}")

    # Si waveguide.
    fdtd.addrect()
    fdtd.set("name", "waveguide_si")
    x_min = -size_x / 2.0
    x_max = -size_x / 2.0 + w_length
    fdtd.set("x", 0.5 * (x_min + x_max))
    fdtd.set("x span", x_max - x_min)
    fdtd.set("y", 0.0)
    fdtd.set("y span", w_width)
    fdtd.set("z", center_z + 0.0)
    fdtd.set("z span", w_thick)
    si_name = set_material_with_fallback(
        materials.get("si", "Si (Silicon) - Palik"),
        ["Si (Silicon) - Palik"],
    )

    # SiO2 BOX layer.
    fdtd.addrect()
    fdtd.set("name", "sio2_box")
    z_min = -w_thick / 2.0 - box_thick
    z_max = -w_thick / 2.0
    fdtd.set("x", 0.0)
    fdtd.set("x span", size_x)
    fdtd.set("y", 0.0)
    fdtd.set("y span", size_y)
    fdtd.set("z", center_z + 0.5 * (z_min + z_max))
    fdtd.set("z span", z_max - z_min)
    set_material_with_fallback(
        materials.get("cladding", "SiO2 (Glass) - Palik"),
        ["SiO2 (Glass) - Palik"],
    )

    # Si substrate.
    fdtd.addrect()
    fdtd.set("name", "si_substrate")
    z_min = -eff_inf
    z_max = -w_thick / 2.0 - box_thick
    fdtd.set("x", 0.0)
    fdtd.set("x span", size_x)
    fdtd.set("y", 0.0)
    fdtd.set("y span", size_y)
    fdtd.set("z", center_z + 0.5 * (z_min + z_max))
    fdtd.set("z span", z_max - z_min)
    set_material_with_fallback(
        materials.get("si_substrate", materials.get("si", "Si (Silicon) - Palik")),
        ["Si (Silicon) - Palik"],
    )

    # Design region placeholder (for visualization of mapped location only).
    fdtd.addrect()
    fdtd.set("name", "design_region_placeholder")
    fdtd.set("x", dr_center_x)
    fdtd.set("x span", dr_size_x)
    fdtd.set("y", 0.0)
    fdtd.set("y span", dr_size_y)
    fdtd.set("z", center_z)
    fdtd.set("z span", w_thick)
    fdtd.set("material", si_name)

    # Gaussian beam source from above grating.
    fdtd.addgaussian()
    fdtd.set("name", "src_input")
    fdtd.set("injection axis", "z-axis")
    fdtd.set("direction", "backward")
    fdtd.set("x", dr_center_x)
    fdtd.set("y", 0.0)
    fdtd.set("z", center_z + src_pos_z)
    fdtd.set("x span", dr_size_x - 2.0 * border_buffer)
    fdtd.set("y span", dr_size_y - 2.0 * border_buffer)
    fdtd.set("wavelength start", float(source["wavelength_start_m"]))
    fdtd.set("wavelength stop", float(source["wavelength_stop_m"]))
    fdtd.set("angle theta", fiber_tilt_deg)
    try:
        fdtd.set("use scalar approximation", 1)
        fdtd.set("waist radius w0", spot_size / 2.0)
        fdtd.set("distance from waist", -src_offset)
    except Exception:
        pass

    if monitors.get("dft_xy", {}).get("enabled", False):
        fdtd.adddftmonitor()
        fdtd.set("name", "dft_xy")
        fdtd.set("monitor type", "2D Z-normal")
        fdtd.set("z", center_z)
        fdtd.set("x span", size_x)
        fdtd.set("y span", size_y)

    if monitors.get("dft_xz", {}).get("enabled", False):
        fdtd.adddftmonitor()
        fdtd.set("name", "dft_xz")
        fdtd.set("monitor type", "2D Y-normal")
        fdtd.set("y", 0.0)
        fdtd.set("x span", size_x)
        fdtd.set("z span", size_z)
        fdtd.set("z", center_z)

    if monitors.get("port_output", {}).get("enabled", False):
        fdtd.adddftmonitor()
        fdtd.set("name", "port_output")
        fdtd.set("monitor type", "2D X-normal")
        fdtd.set("x", mon_pos_x)
        fdtd.set("y", 0.0)
        fdtd.set("z", center_z)
        fdtd.set("y span", mon_w)
        fdtd.set("z span", mon_h)


def _synthetic_fallback_field(config: dict) -> dict:
    sim = config["simulation"]
    source = config["source"]
    minimal = LumericalMinimalBackend()
    minimal.set_source(source)
    return minimal._generate_synthetic_fields(
        x_span_m=float(sim["x_span_m"]),
        y_span_m=float(sim["y_span_m"]),
        z_span_m=float(sim["z_span_m"]),
        wavelength_center_m=(float(source["wavelength_start_m"]) + float(source["wavelength_stop_m"])) / 2.0,
    )


def run_real_lumerical_static(config: dict, run_dir: Path, run_id: str) -> RealSimulationResult:
    backend_cfg = config.get("backend", {})
    lumapi_path = backend_cfg.get(
        "lumapi_path",
        r"D:\Program Files\ANSYS Inc\v251\Lumerical\api\python\lumapi.py",
    )
    hide = bool(backend_cfg.get("hide", True))
    save_layout_only = bool(backend_cfg.get("save_layout_only", False))

    lumapi = _load_lumapi(lumapi_path)
    fdtd = lumapi.FDTD(hide=hide)
    fsp_path = str((run_dir / f"{run_id}.fsp").resolve())
    try:
        sim = config["simulation"]
        source = config["source"]
        monitors = config["monitors"]
        mesh = sim.get("mesh", {})

        _build_layout(fdtd=fdtd, config=config)
        fdtd.save(fsp_path)

        if save_layout_only:
            field_data = _synthetic_fallback_field(config)
        else:
            fdtd.run()
            fdtd.save(fsp_path)
            result_xy = fdtd.getresult("dft_xy", "E")
            result_xz = fdtd.getresult("dft_xz", "E")
            ex_xy = _to_2d_real_list(result_xy["Ex"])
            ex_xz = _to_2d_real_list(result_xz["Ex"])
            x_coords = _to_1d_list(result_xy["x"])
            y_coords = _to_1d_list(result_xy["y"])
            z_coords = _to_1d_list(result_xz["z"])
            field_data = {
                "metadata": {
                    "backend": "lumerical-fdtd-real",
                    "description": "Real field data extracted from Lumerical monitors.",
                    "fsp_file": fsp_path,
                },
                "coords": {
                    "x_m": x_coords,
                    "y_m": y_coords,
                    "z_m": z_coords,
                },
                "fields": {
                    "Ex_xy": ex_xy,
                    "Ex_xz": ex_xz,
                },
            }

        summary = StaticSimulationSummary(
            wavelength_start_m=float(source["wavelength_start_m"]),
            wavelength_stop_m=float(source["wavelength_stop_m"]),
            mesh_dx_m=float(mesh.get("dx_m", 20e-9)),
            mesh_dy_m=float(mesh.get("dy_m", 20e-9)),
            mesh_dz_m=float(mesh.get("dz_m", 20e-9)),
            monitor_names=sorted([name for name, cfg in monitors.items() if cfg.get("enabled", False)]),
        )
        if "metadata" not in field_data:
            field_data["metadata"] = {}
        field_data["metadata"]["fsp_file"] = fsp_path
        field_data["metadata"]["backend"] = "lumerical-fdtd-real-layout-only" if save_layout_only else "lumerical-fdtd-real"
        return RealSimulationResult(field_data=field_data, summary=summary, fsp_path=fsp_path)
    finally:
        fdtd.close()
