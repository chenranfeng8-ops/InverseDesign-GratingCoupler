from __future__ import annotations

import json
from pathlib import Path

from src.config.validate_params import validate
from src.pipeline.step8_plot_results import run_step8
from src.postprocess.gds_export_step9 import export_gds


def build_gds_output_path(run_id: str) -> Path:
    return Path("artifacts") / "gds" / f"{run_id}.gds"


def run_step9(config_path: Path, run_id: str, run_prerequisite_steps: bool = True) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step9 config validation failed:\n{message}")

    # Step 9 depends on Step 8 outputs.
    if run_prerequisite_steps:
        run_step8(config_path=config_path, run_id=run_id)

    run_dir = Path("artifacts") / "runs" / run_id
    final_snapshot = run_dir / "final_parameter_snapshot.json"
    if not final_snapshot.exists():
        raise FileNotFoundError(f"step9 requires final snapshot: {final_snapshot}")

    gds_file = build_gds_output_path(run_id=run_id)
    gds_info = export_gds(
        final_snapshot_path=final_snapshot,
        config=config,
        output_gds=gds_file,
    )

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"run_id": run_id, "files": {}}
    manifest["stage"] = "step9_export_gds"
    manifest["files"]["gds"] = str(gds_file)
    manifest["gds_export"] = gds_info
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    log_file = Path("artifacts") / "logs" / f"{run_id}.log"
    lines: list[str] = []
    if log_file.exists():
        lines = [line for line in log_file.read_text(encoding="utf-8").splitlines() if line]
    lines.extend(
        [
            "step9_start",
            f"gds_file={gds_file}",
            f"gds_backend={gds_info['export_backend']}",
            f"gds_layer_si={gds_info['layer_si']}",
            f"gds_layer_sin={gds_info['layer_sin']}",
            f"gds_num_rectangles_si={gds_info['num_rectangles_si']}",
            f"gds_num_rectangles_sin={gds_info['num_rectangles_sin']}",
            f"gds_cell_name={gds_info['cell_name']}",
            "step9_success",
        ]
    )
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("step9_success")
    print(f"gds_file={gds_file}")
    print(f"gds_backend={gds_info['export_backend']}")
