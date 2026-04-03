from __future__ import annotations


def compute_forward_objective(monitor_results: dict) -> dict:
    """Compute single-step forward objective from monitor metrics."""
    metrics = monitor_results.get("metrics", {})
    coupling_eff = float(metrics.get("coupling_efficiency_proxy"))
    leakage_penalty = float(metrics.get("leakage_penalty_proxy"))

    objective_value = coupling_eff - leakage_penalty
    return {
        "objective_name": "forward_only_coupling_minus_leakage",
        "objective_value": objective_value,
        "formula": "coupling_efficiency_proxy - leakage_penalty_proxy",
        "terms": {
            "coupling_efficiency_proxy": coupling_eff,
            "leakage_penalty_proxy": leakage_penalty,
        },
    }
