from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class StaticSimulationSummary:
    wavelength_start_m: float
    wavelength_stop_m: float
    mesh_dx_m: float
    mesh_dy_m: float
    mesh_dz_m: float
    monitor_names: list[str]


class LumericalMinimalBackend:
    """Step 4 minimal backend that mimics a static FDTD flow."""

    def __init__(self) -> None:
        self.geometry: dict = {}
        self.materials: dict = {}
        self.source: dict = {}
        self.boundary: dict = {}
        self.monitors: dict = {}
        self.mesh: dict = {}

    def build_geometry(self, geometry: dict) -> None:
        self.geometry = geometry

    def set_materials(self, materials: dict) -> None:
        self.materials = materials

    def set_source(self, source: dict) -> None:
        self.source = source

    def set_boundary(self, boundary: dict) -> None:
        self.boundary = boundary

    def set_monitors(self, monitors: dict) -> None:
        self.monitors = monitors

    def set_mesh(self, mesh: dict) -> None:
        self.mesh = mesh

    def run_static_simulation(self, simulation: dict) -> tuple[dict, StaticSimulationSummary]:
        wl_start = float(self.source["wavelength_start_m"])
        wl_stop = float(self.source["wavelength_stop_m"])
        x_span = float(simulation["x_span_m"])
        y_span = float(simulation["y_span_m"])
        z_span = float(simulation["z_span_m"])

        mesh_dx = float(self.mesh.get("dx_m", 20e-9))
        mesh_dy = float(self.mesh.get("dy_m", 20e-9))
        mesh_dz = float(self.mesh.get("dz_m", 20e-9))

        field_data = self._generate_synthetic_fields(
            x_span_m=x_span,
            y_span_m=y_span,
            z_span_m=z_span,
            wavelength_center_m=(wl_start + wl_stop) / 2.0,
        )

        summary = StaticSimulationSummary(
            wavelength_start_m=wl_start,
            wavelength_stop_m=wl_stop,
            mesh_dx_m=mesh_dx,
            mesh_dy_m=mesh_dy,
            mesh_dz_m=mesh_dz,
            monitor_names=sorted([name for name, cfg in self.monitors.items() if cfg.get("enabled", False)]),
        )
        return field_data, summary

    def _generate_synthetic_fields(
        self,
        x_span_m: float,
        y_span_m: float,
        z_span_m: float,
        wavelength_center_m: float,
    ) -> dict:
        num_x = 21
        num_y = 21
        num_z = 15

        x_coords = [(-0.5 + i / (num_x - 1)) * x_span_m for i in range(num_x)]
        y_coords = [(-0.5 + i / (num_y - 1)) * y_span_m for i in range(num_y)]
        z_coords = [(-0.5 + i / (num_z - 1)) * z_span_m for i in range(num_z)]

        k = 2.0 * math.pi / wavelength_center_m
        sigma_x = 0.2 * x_span_m
        sigma_y = 0.25 * y_span_m
        sigma_z = 0.3 * z_span_m

        ex_xy: list[list[float]] = []
        for y in y_coords:
            row: list[float] = []
            for x in x_coords:
                envelope = math.exp(-((x / sigma_x) ** 2 + (y / sigma_y) ** 2))
                row.append(envelope * math.cos(k * x))
            ex_xy.append(row)

        ex_xz: list[list[float]] = []
        for z in z_coords:
            row = []
            for x in x_coords:
                envelope = math.exp(-((x / sigma_x) ** 2 + (z / sigma_z) ** 2))
                row.append(envelope * math.sin(k * x))
            ex_xz.append(row)

        return {
            "metadata": {
                "backend": "lumerical-minimal-synthetic",
                "description": "Deterministic minimal field data for Step 4 static simulation loop.",
                "wavelength_center_m": wavelength_center_m,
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
