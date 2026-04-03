from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

from src.optimizer.manufacturing_constraints import apply_manufacturing_constraints


@dataclass
class OptimizationConfig:
    max_steps: int
    learning_rate: float
    grad_epsilon: float
    min_delta: float


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def _evaluate(field: list[float], base_objective: float, constraints_cfg: dict) -> dict:
    result = apply_manufacturing_constraints(field=field, constraints=constraints_cfg)
    penalty = float(result["penalty_value"])
    objective = base_objective - penalty
    return {
        "objective": objective,
        "penalty": penalty,
        "constraints_result": result,
    }


def _finite_difference_gradient(
    field: list[float],
    base_objective: float,
    constraints_cfg: dict,
    epsilon: float,
) -> list[float]:
    grad: list[float] = []
    for idx in range(len(field)):
        plus = field[:]
        minus = field[:]
        plus[idx] = _clamp01(plus[idx] + epsilon)
        minus[idx] = _clamp01(minus[idx] - epsilon)
        obj_plus = _evaluate(plus, base_objective, constraints_cfg)["objective"]
        obj_minus = _evaluate(minus, base_objective, constraints_cfg)["objective"]
        grad.append((obj_plus - obj_minus) / (2.0 * epsilon))
    return grad


def optimize_with_finite_difference(
    init_field: list[float],
    base_objective: float,
    constraints_cfg: dict,
    optimization_cfg: OptimizationConfig,
) -> dict:
    field = init_field[:]
    history: list[dict] = []
    stop_reason = "max_steps_reached"

    prev_obj = _evaluate(field, base_objective, constraints_cfg)["objective"]
    for step in range(1, optimization_cfg.max_steps + 1):
        grad = _finite_difference_gradient(
            field=field,
            base_objective=base_objective,
            constraints_cfg=constraints_cfg,
            epsilon=optimization_cfg.grad_epsilon,
        )
        grad_norm = sqrt(sum(g * g for g in grad))

        for i, g in enumerate(grad):
            field[i] = _clamp01(field[i] + optimization_cfg.learning_rate * g)

        eval_result = _evaluate(field, base_objective, constraints_cfg)
        objective = float(eval_result["objective"])
        penalty = float(eval_result["penalty"])
        delta = objective - prev_obj

        history.append(
            {
                "step": step,
                "objective_value": objective,
                "penalty_value": penalty,
                "objective_delta": delta,
                "grad_norm": grad_norm,
            }
        )

        if abs(delta) < optimization_cfg.min_delta:
            stop_reason = "delta_below_threshold"
            break
        prev_obj = objective

    final_eval = _evaluate(field, base_objective, constraints_cfg)
    return {
        "optimized_field": field,
        "history": history,
        "final_objective_value": float(final_eval["objective"]),
        "final_penalty_value": float(final_eval["penalty"]),
        "final_constraints_result": final_eval["constraints_result"],
        "stop_reason": stop_reason,
    }
