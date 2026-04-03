from __future__ import annotations

import json
from pathlib import Path

from src.config.validate_params import validate
from src.optimizer.minimal_optimizer import OptimizationConfig, optimize_with_finite_difference
from src.pipeline.step6_constraints_forward import run_step6


def _load_optimization_config(config: dict) -> OptimizationConfig:
    opt = config.get("optimization", {})
    return OptimizationConfig(
        max_steps=int(opt.get("max_steps", 8)),
        learning_rate=float(opt.get("learning_rate", 0.3)),
        grad_epsilon=float(opt.get("grad_epsilon", 1e-3)),
        min_delta=float(opt.get("min_delta", 1e-6)),
    )


def run_step7(config_path: Path, run_id: str, run_prerequisite_steps: bool = True) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step7 config validation failed:\n{message}")

    # Step 7 depends on Step 6 result chain.
    if run_prerequisite_steps:
        run_step6(config_path=config_path, run_id=run_id)

    run_dir = Path("artifacts") / "runs" / run_id
    constraints_path = run_dir / "constraints_result.json"
    if not constraints_path.exists():
        raise FileNotFoundError(f"step7 requires constraints_result file: {constraints_path}")

    constraints_output = json.loads(constraints_path.read_text(encoding="utf-8"))
    base_objective = float(constraints_output["base_objective_value"])
    init_field = constraints_output["constraints"]["output_parameter_field"]
    constraints_cfg = config.get("constraints", {})
    optimization_cfg = _load_optimization_config(config)

    optimize_result = optimize_with_finite_difference(
        init_field=init_field,
        base_objective=base_objective,
        constraints_cfg=constraints_cfg,
        optimization_cfg=optimization_cfg,
    )

    history_path = run_dir / "optimization_history.json"
    history_path.write_text(
        json.dumps(optimize_result["history"], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    final_snapshot = {
        "stop_reason": optimize_result["stop_reason"],
        "final_objective_value": optimize_result["final_objective_value"],
        "final_penalty_value": optimize_result["final_penalty_value"],
        "optimized_parameter_field": optimize_result["optimized_field"],
        "optimization_config": {
            "max_steps": optimization_cfg.max_steps,
            "learning_rate": optimization_cfg.learning_rate,
            "grad_epsilon": optimization_cfg.grad_epsilon,
            "min_delta": optimization_cfg.min_delta,
        },
    }
    final_snapshot_path = run_dir / "final_parameter_snapshot.json"
    final_snapshot_path.write_text(
        json.dumps(final_snapshot, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"run_id": run_id, "files": {}}
    manifest["stage"] = "step7_minimal_optimizer"
    manifest["files"]["optimization_history"] = str(history_path)
    manifest["files"]["final_parameter_snapshot"] = str(final_snapshot_path)
    manifest["optimizer"] = {
        "final_objective_value": optimize_result["final_objective_value"],
        "final_penalty_value": optimize_result["final_penalty_value"],
        "stop_reason": optimize_result["stop_reason"],
    }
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
            "step7_start",
            f"optimizer_max_steps={optimization_cfg.max_steps}",
            f"optimizer_learning_rate={optimization_cfg.learning_rate}",
            f"optimizer_grad_epsilon={optimization_cfg.grad_epsilon}",
            f"optimizer_min_delta={optimization_cfg.min_delta}",
        ]
    )
    for row in optimize_result["history"]:
        lines.append(
            "optimizer_step="
            f"{row['step']},objective={row['objective_value']},penalty={row['penalty_value']},"
            f"delta={row['objective_delta']},grad_norm={row['grad_norm']}"
        )
    lines.extend(
        [
            f"optimizer_stop_reason={optimize_result['stop_reason']}",
            f"optimizer_final_objective={optimize_result['final_objective_value']}",
            f"optimizer_final_penalty={optimize_result['final_penalty_value']}",
            f"final_parameter_snapshot_file={final_snapshot_path}",
            "step7_success",
        ]
    )
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("step7_success")
    print(f"optimizer_final_objective={optimize_result['final_objective_value']}")
