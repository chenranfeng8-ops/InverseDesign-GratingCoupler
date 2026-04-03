from __future__ import annotations

import importlib.util
import json
import math
import struct
from datetime import datetime
from pathlib import Path
from typing import Any


def _reshape_field(values: list[float]) -> list[list[float]]:
    if not values:
        raise ValueError("empty optimized field")
    side = int(math.isqrt(len(values)))
    if side * side == len(values):
        return [values[i * side : (i + 1) * side] for i in range(side)]
    return [values]


def _load_lumapi(lumapi_path: str):
    spec = importlib.util.spec_from_file_location("lumapi", lumapi_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load lumapi from: {lumapi_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _iter_rectangles(
    field_2d: list[list[float]],
    pixel_x: float,
    pixel_y: float,
    threshold: float,
    min_feature: float,
):
    ny = len(field_2d)
    nx = len(field_2d[0])
    x0 = -0.5 * nx * pixel_x + 0.5 * pixel_x
    y0 = -0.5 * ny * pixel_y + 0.5 * pixel_y
    width = max(pixel_x, min_feature)
    height = max(pixel_y, min_feature)
    for iy in range(ny):
        for ix in range(nx):
            if field_2d[iy][ix] >= threshold:
                x = x0 + ix * pixel_x
                y = y0 + iy * pixel_y
                yield x - width / 2.0, x + width / 2.0, y - height / 2.0, y + height / 2.0


def _export_with_lumerical_native(
    output_gds: Path,
    field_2d: list[list[float]],
    pixel_x: float,
    pixel_y: float,
    layer_si: int,
    layer_sin: int,
    threshold: float,
    min_feature: float,
    lumapi_path: str,
    cell_name: str,
) -> dict[str, Any]:
    lumapi = _load_lumapi(lumapi_path)
    fdtd = lumapi.FDTD(hide=True)
    try:
        handle = fdtd.gdsopen(str(output_gds), 1e-6, 1e-9)
        fdtd.gdsbegincell(handle, cell_name)
        si_count = 0
        sin_count = 0
        for x1, x2, y1, y2 in _iter_rectangles(field_2d, pixel_x, pixel_y, threshold, min_feature):
            fdtd.gdsaddrect(handle, layer_si, x1, x2, y1, y2)
            si_count += 1
        inv_field = [[1.0 - v for v in row] for row in field_2d]
        for x1, x2, y1, y2 in _iter_rectangles(inv_field, pixel_x, pixel_y, threshold, min_feature):
            fdtd.gdsaddrect(handle, layer_sin, x1, x2, y1, y2)
            sin_count += 1
        fdtd.gdsendcell(handle)
        fdtd.gdsclose(handle)
        return {
            "export_backend": "lumerical_native_gds_commands",
            "layer_si": layer_si,
            "layer_sin": layer_sin,
            "num_rectangles_si": si_count,
            "num_rectangles_sin": sin_count,
            "cell_name": cell_name,
        }
    finally:
        fdtd.close()


def _export_with_gdstk_fallback(
    output_gds: Path,
    field_2d: list[list[float]],
    pixel_x: float,
    pixel_y: float,
    layer_si: int,
    layer_sin: int,
    threshold: float,
    min_feature: float,
    cell_name: str,
) -> dict[str, Any]:
    import gdstk  # type: ignore

    lib = gdstk.Library(unit=1e-6, precision=1e-9)
    cell = lib.new_cell(cell_name)
    si_count = 0
    sin_count = 0
    for x1, x2, y1, y2 in _iter_rectangles(field_2d, pixel_x, pixel_y, threshold, min_feature):
        rect = gdstk.rectangle((x1, y1), (x2, y2), layer=layer_si)
        cell.add(rect)
        si_count += 1
    inv_field = [[1.0 - v for v in row] for row in field_2d]
    for x1, x2, y1, y2 in _iter_rectangles(inv_field, pixel_x, pixel_y, threshold, min_feature):
        rect = gdstk.rectangle((x1, y1), (x2, y2), layer=layer_sin)
        cell.add(rect)
        sin_count += 1
    lib.write_gds(str(output_gds))
    return {
        "export_backend": "gdstk_fallback",
        "layer_si": layer_si,
        "layer_sin": layer_sin,
        "num_rectangles_si": si_count,
        "num_rectangles_sin": sin_count,
        "cell_name": cell_name,
    }


def _gds_record(record_type: int, data_type: int, payload: bytes = b"") -> bytes:
    length = 4 + len(payload)
    return struct.pack(">HBB", length, record_type, data_type) + payload


def _gds_string(value: str) -> bytes:
    payload = value.encode("ascii", errors="ignore")
    if len(payload) % 2 == 1:
        payload += b"\x00"
    return payload


def _gds_real8_ibm(value: float) -> bytes:
    if value == 0.0:
        return b"\x00" * 8
    sign = 0x80 if value < 0 else 0x00
    v = abs(value)
    exponent = 64
    while v < 0.0625:
        v *= 16.0
        exponent -= 1
    while v >= 1.0:
        v /= 16.0
        exponent += 1
    mantissa = int(v * (1 << 56))
    if mantissa >= (1 << 56):
        mantissa = (1 << 56) - 1
    return bytes([sign | (exponent & 0x7F)]) + mantissa.to_bytes(7, byteorder="big", signed=False)


def _export_with_minimal_python_gds(
    output_gds: Path,
    field_2d: list[list[float]],
    pixel_x: float,
    pixel_y: float,
    layer_si: int,
    layer_sin: int,
    threshold: float,
    min_feature: float,
    cell_name: str,
) -> dict[str, Any]:
    db_unit_m = 1e-9
    user_unit_m = 1e-6
    db_unit_in_user = db_unit_m / user_unit_m

    now = datetime.utcnow()
    time_payload = struct.pack(
        ">12h",
        now.year,
        now.month,
        now.day,
        now.hour,
        now.minute,
        now.second,
        now.year,
        now.month,
        now.day,
        now.hour,
        now.minute,
        now.second,
    )

    buffer = bytearray()
    buffer += _gds_record(0x00, 0x02, struct.pack(">h", 600))  # HEADER
    buffer += _gds_record(0x01, 0x02, time_payload)  # BGNLIB
    buffer += _gds_record(0x02, 0x06, _gds_string("INVERSE_DESIGN"))  # LIBNAME
    buffer += _gds_record(0x03, 0x05, _gds_real8_ibm(db_unit_in_user) + _gds_real8_ibm(db_unit_m))  # UNITS
    buffer += _gds_record(0x05, 0x02, time_payload)  # BGNSTR
    buffer += _gds_record(0x06, 0x06, _gds_string(cell_name))  # STRNAME

    si_count = 0
    sin_count = 0

    def add_rect(layer: int, x1: float, x2: float, y1: float, y2: float) -> None:
        coords = [
            (x1, y1),
            (x2, y1),
            (x2, y2),
            (x1, y2),
            (x1, y1),
        ]
        xy_payload = b"".join(
            struct.pack(">ii", int(round(x / db_unit_m)), int(round(y / db_unit_m))) for x, y in coords
        )
        buffer.extend(_gds_record(0x08, 0x00))  # BOUNDARY
        buffer.extend(_gds_record(0x0D, 0x02, struct.pack(">h", layer)))  # LAYER
        buffer.extend(_gds_record(0x0E, 0x02, struct.pack(">h", 0)))  # DATATYPE
        buffer.extend(_gds_record(0x10, 0x03, xy_payload))  # XY
        buffer.extend(_gds_record(0x11, 0x00))  # ENDEL

    for x1, x2, y1, y2 in _iter_rectangles(field_2d, pixel_x, pixel_y, threshold, min_feature):
        add_rect(layer_si, x1, x2, y1, y2)
        si_count += 1

    inv_field = [[1.0 - v for v in row] for row in field_2d]
    for x1, x2, y1, y2 in _iter_rectangles(inv_field, pixel_x, pixel_y, threshold, min_feature):
        add_rect(layer_sin, x1, x2, y1, y2)
        sin_count += 1

    buffer += _gds_record(0x07, 0x00)  # ENDSTR
    buffer += _gds_record(0x04, 0x00)  # ENDLIB
    output_gds.write_bytes(bytes(buffer))

    return {
        "export_backend": "minimal_python_gds_writer",
        "layer_si": layer_si,
        "layer_sin": layer_sin,
        "num_rectangles_si": si_count,
        "num_rectangles_sin": sin_count,
        "cell_name": cell_name,
    }


def export_gds(
    final_snapshot_path: Path,
    config: dict,
    output_gds: Path,
) -> dict[str, Any]:
    snapshot = json.loads(final_snapshot_path.read_text(encoding="utf-8"))
    field_raw = snapshot.get("optimized_parameter_field")
    if not isinstance(field_raw, list) or not field_raw:
        raise ValueError("final snapshot missing optimized_parameter_field")
    field = [float(v) for v in field_raw]
    field_2d = _reshape_field(field)

    gds_cfg = config.get("gds", {})
    layer_si = int(gds_cfg.get("layer_si", 1))
    layer_sin = int(gds_cfg.get("layer_sin", 2))
    threshold = float(gds_cfg.get("threshold", 0.5))
    min_feature = float(gds_cfg.get("min_feature_m", 20e-9))
    cell_name = str(gds_cfg.get("cell_name", "GC_TOP"))
    prefer_native = bool(gds_cfg.get("prefer_lumerical_native", True))

    design = config.get("design", {})
    pixel_x = float(design.get("si_pixel_size_m", 20e-9))
    pixel_y = float(design.get("sin_pixel_size_m", pixel_x))

    output_gds.parent.mkdir(parents=True, exist_ok=True)
    native_error: Exception | None = None
    if prefer_native:
        backend = config.get("backend", {})
        lumapi_path = backend.get(
            "lumapi_path",
            r"D:\Program Files\ANSYS Inc\v251\Lumerical\api\python\lumapi.py",
        )
        try:
            return _export_with_lumerical_native(
                output_gds=output_gds,
                field_2d=field_2d,
                pixel_x=pixel_x,
                pixel_y=pixel_y,
                layer_si=layer_si,
                layer_sin=layer_sin,
                threshold=threshold,
                min_feature=min_feature,
                lumapi_path=lumapi_path,
                cell_name=cell_name,
            )
        except Exception as exc:
            native_error = exc

    try:
        return _export_with_gdstk_fallback(
            output_gds=output_gds,
            field_2d=field_2d,
            pixel_x=pixel_x,
            pixel_y=pixel_y,
            layer_si=layer_si,
            layer_sin=layer_sin,
            threshold=threshold,
            min_feature=min_feature,
            cell_name=cell_name,
        )
    except Exception as fallback_error:
        if native_error is not None:
            return _export_with_minimal_python_gds(
                output_gds=output_gds,
                field_2d=field_2d,
                pixel_x=pixel_x,
                pixel_y=pixel_y,
                layer_si=layer_si,
                layer_sin=layer_sin,
                threshold=threshold,
                min_feature=min_feature,
                cell_name=cell_name,
            )
        raise fallback_error
