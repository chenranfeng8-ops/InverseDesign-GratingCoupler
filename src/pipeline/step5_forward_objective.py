from __future__ import annotations

import json
from pathlib import Path

from src.config.validate_params import validate
from src.optimizer.monitor_reader import extract_monitor_results
from src.optimizer.objective_forward import compute_forward_objective
from src.pipeline.step4_static_sim import run_step4


def run_step5(config_path: Path, run_id: str, run_prerequisite_steps: bool = True) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step5 config validation failed:\n{message}")

    # Step 5 depends on Step 4 field data production.
    if run_prerequisite_steps:
        run_step4(config_path=config_path, run_id=run_id)

    run_dir = Path("artifacts") / "runs" / run_id
    field_path = run_dir / "field_data_minimal.json"
    if not field_path.exists():
        raise FileNotFoundError(f"step5 requires field data: {field_path}")

    field_data = json.loads(field_path.read_text(encoding="utf-8"))
    monitor_results = extract_monitor_results(field_data=field_data)
    objective_result = compute_forward_objective(monitor_results=monitor_results)

    monitor_path = run_dir / "monitor_results.json"
    monitor_path.write_text(
        json.dumps(monitor_results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    objective_path = run_dir / "objective_forward.json"
    objective_path.write_text(
        json.dumps(objective_result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"run_id": run_id, "files": {}}

    manifest["stage"] = "step5_forward_objective"
    manifest["files"]["monitor_results"] = str(monitor_path)
    manifest["files"]["objective_forward"] = str(objective_path)
    manifest["objective"] = objective_result
    manifest["monitor_source"] = monitor_results["monitor_source"]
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
            "step5_start",
            f"monitor_results_file={monitor_path}",
            f"objective_file={objective_path}",
            f"objective_formula={objective_result['formula']}",
            f"objective_value={objective_result['objective_value']}",
            "objective_data_source=monitor_results.metrics.{coupling_efficiency_proxy,leakage_penalty_proxy}",
            "step5_success",
        ]
    )
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("step5_success")
    print(f"objective_value={objective_result['objective_value']}")
