import argparse
import json
from pathlib import Path

from src.pipeline.step4_static_sim import run_step4
from src.pipeline.step5_forward_objective import run_step5
from src.pipeline.step6_constraints_forward import run_step6
from src.pipeline.step7_minimal_optimizer import run_step7
from src.pipeline.step8_plot_results import run_step8
from src.pipeline.step9_export_gds import run_step9
from src.pipeline.step10_end_to_end import run_step10


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline entry for staged implementation")
    parser.add_argument("--config", required=True, help="Path to config json file")
    parser.add_argument("--run-id", required=True, help="Run identifier")
    parser.add_argument(
        "--stage",
        default="step2",
        choices=("step2", "step4", "step5", "step6", "step7", "step8", "step9", "step10"),
        help="Execution stage selector",
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")

    if args.stage == "step4":
        run_step4(config_path=config_path, run_id=args.run_id)
        return
    if args.stage == "step5":
        run_step5(config_path=config_path, run_id=args.run_id)
        return
    if args.stage == "step6":
        run_step6(config_path=config_path, run_id=args.run_id)
        return
    if args.stage == "step7":
        run_step7(config_path=config_path, run_id=args.run_id)
        return
    if args.stage == "step8":
        run_step8(config_path=config_path, run_id=args.run_id)
        return
    if args.stage == "step9":
        run_step9(config_path=config_path, run_id=args.run_id)
        return
    if args.stage == "step10":
        run_step10(config_path=config_path, run_id=args.run_id)
        return

    _ = json.loads(config_path.read_text(encoding="utf-8"))

    run_dir = Path("artifacts") / "runs" / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    log_file = Path("artifacts") / "logs" / f"{args.run_id}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text("startup_success\nparams_loaded\n", encoding="utf-8")

    print("startup_success")
    print("params_loaded")


if __name__ == "__main__":
    main()
