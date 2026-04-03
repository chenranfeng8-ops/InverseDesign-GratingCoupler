from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt


def _reshape_to_square(field_1d: list[float]) -> list[list[float]]:
    if not field_1d:
        raise ValueError("empty parameter field")
    side = int(len(field_1d) ** 0.5)
    if side * side != len(field_1d):
        side = 1
    if side == 1:
        return [field_1d]
    return [field_1d[i * side : (i + 1) * side] for i in range(side)]


def plot_structure_density(
    final_snapshot_path: Path,
    output_path: Path,
) -> None:
    data = json.loads(final_snapshot_path.read_text(encoding="utf-8"))
    field = data.get("optimized_parameter_field")
    if not isinstance(field, list) or not field:
        raise ValueError("final snapshot missing optimized_parameter_field")

    density_si = _reshape_to_square([float(v) for v in field])
    density_sin = _reshape_to_square([1.0 - float(v) for v in field])

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    im0 = axes[0].imshow(density_si, cmap="gray", origin="lower", vmin=0.0, vmax=1.0)
    axes[0].set_title("Si density")
    axes[0].set_xlabel("pixel x")
    axes[0].set_ylabel("pixel y")
    fig.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)

    im1 = axes[1].imshow(density_sin, cmap="gray", origin="lower", vmin=0.0, vmax=1.0)
    axes[1].set_title("SiN density")
    axes[1].set_xlabel("pixel x")
    axes[1].set_ylabel("pixel y")
    fig.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def plot_field_distribution(field_data_path: Path, output_path: Path) -> None:
    data = json.loads(field_data_path.read_text(encoding="utf-8"))
    fields = data.get("fields", {})
    ex_xy = fields.get("Ex_xy")
    ex_xz = fields.get("Ex_xz")
    if not isinstance(ex_xy, list) or not ex_xy:
        raise ValueError("field data missing Ex_xy")
    if not isinstance(ex_xz, list) or not ex_xz:
        raise ValueError("field data missing Ex_xz")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    im0 = axes[0].imshow(ex_xy, cmap="RdBu_r", origin="lower")
    axes[0].set_title("Field XY (Ex)")
    axes[0].set_xlabel("x index")
    axes[0].set_ylabel("y index")
    fig.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)

    im1 = axes[1].imshow(ex_xz, cmap="RdBu_r", origin="lower")
    axes[1].set_title("Field XZ (Ex)")
    axes[1].set_xlabel("x index")
    axes[1].set_ylabel("z index")
    fig.colorbar(im1, ax=axes[1], fraction=0.046, pad=0.04)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def plot_objective_history(history_path: Path, output_path: Path) -> None:
    history = json.loads(history_path.read_text(encoding="utf-8"))
    if not isinstance(history, list) or not history:
        raise ValueError("optimization history is empty")

    steps = [int(row["step"]) for row in history]
    objective = [float(row["objective_value"]) for row in history]
    penalty = [float(row["penalty_value"]) for row in history]

    fig, ax = plt.subplots(1, 1, figsize=(8, 4), constrained_layout=True)
    ax.plot(steps, objective, marker="o", label="objective")
    ax.plot(steps, penalty, marker="s", label="penalty")
    ax.set_title("Objective History")
    ax.set_xlabel("step")
    ax.set_ylabel("value")
    ax.grid(True, alpha=0.3)
    ax.legend()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
