from __future__ import annotations

import math
from statistics import mean


def build_parameter_field(config: dict, length: int = 41) -> list[float]:
    """Build a deterministic 1D parameter field for constraint processing."""
    design = config.get("design", {})
    beta_si = float(design.get("beta_si", 5.0))
    beta_sin = float(design.get("beta_sin", 5.0))

    amplitude = 0.25 + 0.02 * (beta_si + beta_sin) / 10.0
    baseline = 0.5
    field: list[float] = []
    for idx in range(length):
        x = idx / (length - 1)
        value = baseline + amplitude * math.sin(2.0 * math.pi * x) + 0.08 * math.cos(6.0 * math.pi * x)
        field.append(max(0.0, min(1.0, value)))
    return field


def _apply_filter(field: list[float], radius: int) -> list[float]:
    if radius <= 0:
        return field[:]
    filtered: list[float] = []
    for idx in range(len(field)):
        left = max(0, idx - radius)
        right = min(len(field), idx + radius + 1)
        filtered.append(mean(field[left:right]))
    return filtered


def _apply_projection(field: list[float], beta: float, eta: float) -> list[float]:
    denom = math.tanh(beta * eta) + math.tanh(beta * (1.0 - eta))
    if denom == 0:
        return field[:]
    projected: list[float] = []
    for value in field:
        num = math.tanh(beta * eta) + math.tanh(beta * (value - eta))
        projected.append(max(0.0, min(1.0, num / denom)))
    return projected


def _compute_penalty(field: list[float], weight: float) -> float:
    if len(field) < 2:
        return 0.0
    gradient_sum = sum(abs(field[i + 1] - field[i]) for i in range(len(field) - 1))
    normalized = gradient_sum / (len(field) - 1)
    return max(0.0, weight * normalized)


def apply_manufacturing_constraints(field: list[float], constraints: dict) -> dict:
    """Apply filter/projection/penalty with independent switches."""
    filter_cfg = constraints.get("filter", {})
    projection_cfg = constraints.get("projection", {})
    penalty_cfg = constraints.get("penalty", {})

    raw_field = field[:]
    constrained = field[:]
    active_constraints: list[str] = []

    if bool(filter_cfg.get("enabled", False)):
        constrained = _apply_filter(constrained, int(filter_cfg.get("radius", 1)))
        active_constraints.append("filter")

    if bool(projection_cfg.get("enabled", False)):
        constrained = _apply_projection(
            constrained,
            beta=float(projection_cfg.get("beta", 8.0)),
            eta=float(projection_cfg.get("eta", 0.5)),
        )
        active_constraints.append("projection")

    penalty_value = 0.0
    if bool(penalty_cfg.get("enabled", False)):
        penalty_value = _compute_penalty(
            constrained,
            weight=float(penalty_cfg.get("weight", 0.0)),
        )
        active_constraints.append("penalty")

    return {
        "input_parameter_field": raw_field,
        "output_parameter_field": constrained,
        "penalty_value": penalty_value,
        "active_constraints": active_constraints,
    }
