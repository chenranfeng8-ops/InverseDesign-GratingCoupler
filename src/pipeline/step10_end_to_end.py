from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

from src.config.validate_params import validate
from src.pipeline.step4_static_sim import run_step4
from src.pipeline.step5_forward_objective import run_step5
from src.pipeline.step6_constraints_forward import run_step6
from src.pipeline.step7_minimal_optimizer import run_step7
from src.pipeline.step8_plot_results import run_step8
from src.pipeline.step9_export_gds import run_step9


def _append_log(log_file: Path, lines: list[str]) -> None:
    existing: list[str] = []
    if log_file.exists():
        existing = [line for line in log_file.read_text(encoding="utf-8").splitlines() if line]
    existing.extend(lines)
    log_file.write_text("\n".join(existing) + "\n", encoding="utf-8")


def run_step10(config_path: Path, run_id: str) -> None:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    validation_errors = validate(config)
    if validation_errors:
        message = "\n".join(validation_errors)
        raise ValueError(f"step10 config validation failed:\n{message}")

    run_dir = Path("artifacts") / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    log_file = Path("artifacts") / "logs" / f"{run_id}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    stage_runners: list[tuple[str, Callable[[], None]]] = [
        ("step4", lambda: run_step4(config_path=config_path, run_id=run_id)),
        (
            "step5",
            lambda: run_step5(
                config_path=config_path,
                run_id=run_id,
                run_prerequisite_steps=False,
            ),
        ),
        (
            "step6",
            lambda: run_step6(
                config_path=config_path,
                run_id=run_id,
                run_prerequisite_steps=False,
            ),
        ),
        (
            "step7",
            lambda: run_step7(
                config_path=config_path,
                run_id=run_id,
                run_prerequisite_steps=False,
            ),
        ),
        (
            "step8",
            lambda: run_step8(
                config_path=config_path,
                run_id=run_id,
                run_prerequisite_steps=False,
            ),
        ),
        (
            "step9",
            lambda: run_step9(
                config_path=config_path,
                run_id=run_id,
                run_prerequisite_steps=False,
            ),
        ),
    ]

    stage_records: list[dict[str, Any]] = []
    failed_stage: str | None = None
    failure_message: str | None = None

    _append_log(log_file, ["step10_start"])

    for stage_name, runner in stage_runners:
        _append_log(log_file, [f"step10_stage_start={stage_name}"])
        try:
            runner()
            stage_records.append({"stage": stage_name, "status": "success"})
            _append_log(log_file, [f"step10_stage_success={stage_name}"])
        except Exception as exc:
            failed_stage = stage_name
            failure_message = str(exc)
            stage_records.append(
                {
                    "stage": stage_name,
                    "status": "failed",
                    "error": failure_message,
                }
            )
            _append_log(
                log_file,
                [
                    f"step10_stage_failed={stage_name}",
                    f"step10_stage_error={failure_message}",
                    "step10_failed",
                ],
            )
            break

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        manifest = {"run_id": run_id, "files": {}}

    files_index = manifest.get("files", {})
    files_index["log"] = str(log_file)

    metadata = {
        "run_id": run_id,
        "stage": "step10_end_to_end_pipeline",
        "status": "failed" if failed_stage else "success",
        "failed_stage": failed_stage,
        "failure_message": failure_message,
        "stages": stage_records,
        "artifact_files": files_index,
    }

    metadata_path = run_dir / "step10_metadata.json"
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    manifest["stage"] = "step10_end_to_end_pipeline"
    manifest["files"] = files_index
    manifest["files"]["step10_metadata"] = str(metadata_path)
    manifest["pipeline"] = {
        "status": metadata["status"],
        "failed_stage": failed_stage,
        "stages": stage_records,
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    if failed_stage:
        raise RuntimeError(f"step10 failed at {failed_stage}: {failure_message}")

    _append_log(log_file, [f"step10_metadata_file={metadata_path}", "step10_success"])

    print("step10_success")
    print(f"step10_metadata_file={metadata_path}")
