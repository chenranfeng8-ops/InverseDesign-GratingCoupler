from __future__ import annotations

from statistics import mean


def _mean_square(values: list[float]) -> float:
    if not values:
        raise ValueError("empty values in monitor slice")
    return sum(v * v for v in values) / len(values)


def extract_monitor_results(field_data: dict) -> dict:
    """Extract coupling-related monitor metrics from field data."""
    fields = field_data.get("fields", {})
    ex_xy = fields.get("Ex_xy")
    ex_xz = fields.get("Ex_xz")
    if not isinstance(ex_xy, list) or not ex_xy:
        raise ValueError("field_data.fields.Ex_xy missing or invalid")
    if not isinstance(ex_xz, list) or not ex_xz:
        raise ValueError("field_data.fields.Ex_xz missing or invalid")

    # Use center slices as deterministic monitor proxies.
    xy_center_row = ex_xy[len(ex_xy) // 2]
    xz_center_row = ex_xz[len(ex_xz) // 2]

    if not isinstance(xy_center_row, list) or not isinstance(xz_center_row, list):
        raise ValueError("monitor slice is invalid")

    input_power = _mean_square(xy_center_row)
    output_power = _mean_square(xz_center_row)
    coupling_efficiency = 0.0 if input_power == 0.0 else output_power / input_power

    leakage_row_means = [mean([abs(v) for v in row]) for row in ex_xy]
    leakage_penalty = mean(leakage_row_means) * 0.05

    return {
        "monitor_source": {
            "file_field_data": "field_data_minimal.json",
            "used_monitors": ["dft_xy", "dft_xz", "port_output"],
            "dft_xy_proxy": "Ex_xy center row mean-square as input power",
            "port_output_proxy": "Ex_xz center row mean-square as output power",
        },
        "metrics": {
            "input_power_proxy": input_power,
            "output_power_proxy": output_power,
            "coupling_efficiency_proxy": coupling_efficiency,
            "leakage_penalty_proxy": leakage_penalty,
        },
    }
