from __future__ import annotations

import json
from pathlib import Path

from src.config.validate_params import validate
from src.optimizer.manufacturing_constraints import apply_manufacturing_constraints, build_parameter_field
from src.pipeline.step5_forward_objective import run_step5


def run_step6(config_path: Path, run_id: str, run_prerequisite_steps: bool = True) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step6 config validation failed:\n{message}")

    # Step 6 depends on Step 5 forward objective output.
    if run_prerequisite_steps:
        run_step5(config_path=config_path, run_id=run_id)

    run_dir = Path("artifacts") / "runs" / run_id
    objective_path = run_dir / "objective_forward.json"
    if not objective_path.exists():
        raise FileNotFoundError(f"step6 requires objective file: {objective_path}")

    objective_forward = json.loads(objective_path.read_text(encoding="utf-8"))
    base_objective = float(objective_forward["objective_value"])

    parameter_field = build_parameter_field(config=config)
    constraints_cfg = config.get("constraints", {})
    constraints_result = apply_manufacturing_constraints(
        field=parameter_field,
        constraints=constraints_cfg,
    )

    penalty_value = float(constraints_result["penalty_value"])
    constrained_objective = base_objective - penalty_value
    constraints_output = {
        "base_objective_value": base_objective,
        "penalty_value": penalty_value,
        "constrained_objective_value": constrained_objective,
        "constraints": constraints_result,
    }

    constraints_path = run_dir / "constraints_result.json"
    constraints_path.write_text(
        json.dumps(constraints_output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"run_id": run_id, "files": {}}
    manifest["stage"] = "step6_manufacturing_constraints"
    manifest["files"]["constraints_result"] = str(constraints_path)
    manifest["constrained_objective_value"] = constrained_objective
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
            "step6_start",
            f"constraints_result_file={constraints_path}",
            f"constraints_active={','.join(constraints_result['active_constraints'])}",
            f"base_objective_value={base_objective}",
            f"manufacturing_penalty_value={penalty_value}",
            f"constrained_objective_value={constrained_objective}",
            "step6_success",
        ]
    )
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("step6_success")
    print(f"constrained_objective_value={constrained_objective}")
