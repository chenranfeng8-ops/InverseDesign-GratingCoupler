from __future__ import annotations

import json
from pathlib import Path

from src.config.validate_params import validate
from src.pipeline.step7_minimal_optimizer import run_step7
from src.postprocess.plot_step8 import (
    plot_field_distribution,
    plot_objective_history,
    plot_structure_density,
)


def run_step8(config_path: Path, run_id: str, run_prerequisite_steps: bool = True) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step8 config validation failed:\n{message}")

    # Step 8 depends on Step 7 artifacts.
    if run_prerequisite_steps:
        run_step7(config_path=config_path, run_id=run_id)

    run_dir = Path("artifacts") / "runs" / run_id
    field_data_path = run_dir / "field_data_minimal.json"
    history_path = run_dir / "optimization_history.json"
    final_snapshot_path = run_dir / "final_parameter_snapshot.json"

    missing = [p for p in (field_data_path, history_path, final_snapshot_path) if not p.exists()]
    if missing:
        raise FileNotFoundError(f"step8 missing required inputs: {missing}")

    figures_dir = Path("artifacts") / "figures"
    structure_fig = figures_dir / f"{run_id}__structure_density.png"
    field_fig = figures_dir / f"{run_id}__field_distribution.png"
    history_fig = figures_dir / f"{run_id}__objective_history.png"

    plot_structure_density(final_snapshot_path=final_snapshot_path, output_path=structure_fig)
    plot_field_distribution(field_data_path=field_data_path, output_path=field_fig)
    plot_objective_history(history_path=history_path, output_path=history_fig)

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"run_id": run_id, "files": {}}
    manifest["stage"] = "step8_plot_results"
    manifest["files"]["figure_structure_density"] = str(structure_fig)
    manifest["files"]["figure_field_distribution"] = str(field_fig)
    manifest["files"]["figure_objective_history"] = str(history_fig)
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
            "step8_start",
            f"figure_structure_density={structure_fig}",
            f"figure_field_distribution={field_fig}",
            f"figure_objective_history={history_fig}",
            "step8_success",
        ]
    )
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("step8_success")
    print(f"figure_structure_density={structure_fig}")
    print(f"figure_field_distribution={field_fig}")
    print(f"figure_objective_history={history_fig}")
