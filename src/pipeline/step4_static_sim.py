from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from src.backend.lumerical_minimal import LumericalMinimalBackend
from src.backend.lumerical_real import run_real_lumerical_static
from src.config.validate_params import validate


def run_step4(config_path: Path, run_id: str) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step4 config validation failed:\n{message}")

    run_dir = Path("artifacts") / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    (run_dir / "config.snapshot.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    sim = config["simulation"]
    backend_cfg = config.get("backend", {})
    use_real_lumerical = bool(backend_cfg.get("use_real_lumerical", False))
    fsp_file: str | None = None

    if use_real_lumerical:
        real_result = run_real_lumerical_static(config=config, run_dir=run_dir, run_id=run_id)
        field_data, summary, fsp_file = real_result.field_data, real_result.summary, real_result.fsp_path
    else:
        backend = LumericalMinimalBackend()
        backend.build_geometry(config.get("geometry", {}))
        backend.set_materials(config.get("materials", {}))
        backend.set_source(config["source"])
        backend.set_boundary(sim["boundary"])
        backend.set_monitors(config["monitors"])
        backend.set_mesh(sim.get("mesh", {}))
        field_data, summary = backend.run_static_simulation(simulation=sim)

    field_path = run_dir / "field_data_minimal.json"
    field_path.write_text(json.dumps(field_data), encoding="utf-8")

    manifest = {
        "run_id": run_id,
        "stage": "step4_static_simulation",
        "files": {
            "config_snapshot": str(run_dir / "config.snapshot.json"),
            "field_data": str(field_path),
            "log": f"artifacts/logs/{run_id}.log",
        },
        "summary": asdict(summary),
    }
    if fsp_file:
        manifest["files"]["fsp"] = fsp_file
    (run_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    log_file = Path("artifacts") / "logs" / f"{run_id}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_lines = [
        "step4_start",
        f"backend={'real_lumerical' if use_real_lumerical else 'minimal_synthetic'}",
        "geometry_built",
        "materials_set",
        "source_set",
        "boundary_set",
        "monitors_set",
        "simulation_ran",
        f"wavelength_start_m={summary.wavelength_start_m}",
        f"wavelength_stop_m={summary.wavelength_stop_m}",
        f"mesh_dx_m={summary.mesh_dx_m}",
        f"mesh_dy_m={summary.mesh_dy_m}",
        f"mesh_dz_m={summary.mesh_dz_m}",
        f"monitors={','.join(summary.monitor_names)}",
        f"field_data_file={field_path}",
        "step4_success",
    ]
    if fsp_file:
        log_lines.insert(-1, f"fsp_file={fsp_file}")
    existing_lines: list[str] = []
    if log_file.exists():
        existing_lines = [line for line in log_file.read_text(encoding="utf-8").splitlines() if line]
    existing_lines.extend(log_lines)
    log_file.write_text("\n".join(existing_lines) + "\n", encoding="utf-8")

    print("step4_success")
    print(f"field_data_file={field_path}")
    if fsp_file:
        print(f"fsp_file={fsp_file}")
