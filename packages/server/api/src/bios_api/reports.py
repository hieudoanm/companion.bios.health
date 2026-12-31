"""Deterministic visual SVG and local PDF report artifacts."""

# ruff: noqa: E501

import hashlib
import importlib
import io
import json
import math
import os
import re
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from bios_api.exports import report_payload

VISUAL_REPORT_SCHEMA_VERSION = "bioscompanion.visual-report.v1"


def _finite(value: object) -> float | None:
    if isinstance(value, (int, float)) and math.isfinite(float(value)):
        return float(value)
    return None


def dose_response_chart_spec(payload: dict[str, Any]) -> dict[str, Any]:
    """Build the OpenPlotters-compatible heatmap specification for the report."""

    matrix = payload["dose_response"]
    rows = []
    for frequency, values in zip(
        matrix["frequencies_hz"], matrix["cardiac_response_bpm"], strict=True
    ):
        rows.append(
            {
                "label": f"{frequency:g}",
                "values": [value if isinstance(value, (int, float)) else 0.0 for value in values],
            }
        )
    return {
        "type": "heatmap",
        "width": 880,
        "height": 420,
        "title": "Observed cardiac response by stimulation dose",
        "theme": "dark",
        "heatmap": {
            "columns": [f"{current:g}" for current in matrix["currents_ma"]],
            "min_color": "#0f172a",
            "max_color": "#2dd4bf",
            "rows": rows,
        },
    }


def visual_report_spec(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build the schema-versioned visual-report specification."""

    report = report_payload() if payload is None else payload
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":"), default=str)
    fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return {
        "schema_version": VISUAL_REPORT_SCHEMA_VERSION,
        "source_report_schema": report["schema_version"],
        "source_fingerprint_sha256": fingerprint,
        "title": "BIOS Companion VNS dose-response report",
        "safety_boundary": report["safety_boundary"],
        "evidence_boundary": report["evidence_boundary"],
        "trial_source": report["trial_source"],
        "parameter_ranges": report["parameter_ranges"],
        "offline_optimizer": report["offline_optimizer"],
        "charts": {
            "dose_response_heatmap": dose_response_chart_spec(report),
        },
    }


def _hex_lerp(start: str, end: str, fraction: float) -> str:
    a = [int(start[index : index + 2], 16) for index in (1, 3, 5)]
    b = [int(end[index : index + 2], 16) for index in (1, 3, 5)]
    values = [round(a[index] + (b[index] - a[index]) * fraction) for index in range(3)]
    return "#" + "".join(f"{value:02x}" for value in values)


def _fallback_heatmap_svg(payload: dict[str, Any], *, width: int = 880, height: int = 420) -> str:
    matrix = payload["dose_response"]
    frequencies = matrix["frequencies_hz"]
    currents = matrix["currents_ma"]
    values = matrix["cardiac_response_bpm"]
    finite = [
        float(value)
        for row in values
        for value in row
        if isinstance(value, (int, float)) and math.isfinite(float(value))
    ]
    minimum = min(finite) if finite else 0.0
    maximum = max(finite) if finite else 1.0
    span = max(maximum - minimum, 1e-9)
    left = 88.0
    top = 62.0
    right = 28.0
    bottom = 62.0
    cell_w = (width - left - right) / max(len(currents), 1)
    cell_h = (height - top - bottom) / max(len(frequencies), 1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#020617"/>',
        '<text x="24" y="32" fill="#e2e8f0" font-size="18" font-family="ui-monospace, monospace">Observed cardiac response (bpm)</text>',
    ]
    for column, current in enumerate(currents):
        x = left + column * cell_w + cell_w / 2
        parts.append(
            f'<text x="{x:.2f}" y="{top - 12:.2f}" fill="#94a3b8" font-size="11" text-anchor="middle" font-family="ui-monospace, monospace">{current:g} mA</text>'
        )
    for row_index, frequency in enumerate(frequencies):
        y = top + row_index * cell_h
        parts.append(
            f'<text x="{left - 12:.2f}" y="{y + cell_h / 2 + 4:.2f}" fill="#94a3b8" font-size="11" text-anchor="end" font-family="ui-monospace, monospace">{frequency:g} Hz</text>'
        )
        for column, raw in enumerate(values[row_index]):
            x = left + column * cell_w
            finite_value = _finite(raw)
            if finite_value is None:
                fill = "#111827"
                stroke = "#334155"
            else:
                fraction = (finite_value - minimum) / span
                fill = _hex_lerp("#0f172a", "#2dd4bf", fraction)
                stroke = "#0f766e"
            parts.append(
                f'<rect x="{x + 1:.2f}" y="{y + 1:.2f}" width="{max(cell_w - 2, 1):.2f}" height="{max(cell_h - 2, 1):.2f}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>'
            )
            if finite_value is not None:
                parts.append(
                    f'<text x="{x + cell_w / 2:.2f}" y="{y + cell_h / 2 + 4:.2f}" fill="#e2e8f0" font-size="10" text-anchor="middle" font-family="ui-monospace, monospace">{finite_value:.1f}</text>'
                )
    parts.append(
        f'<text x="{width - right:.2f}" y="{height - 18:.2f}" fill="#64748b" font-size="10" text-anchor="end" font-family="ui-monospace, monospace">scale {minimum:.1f} to {maximum:.1f} bpm; darker cells are weaker/missing</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


def _openplotters_heatmap_svg(spec: dict[str, Any]) -> tuple[str, str] | None:
    renderer = os.environ.get("BIOS_REPORT_RENDERER", "").strip().lower()
    if renderer in {"builtin", "fallback", "deterministic"}:
        return None
    try:
        module = importlib.import_module("plotters")
        rendered = module.render(spec)
        svg = rendered.get("svg") if isinstance(rendered, dict) else None
        if isinstance(svg, str) and svg.startswith("<svg"):
            return svg, "open-plotters"
    except (ImportError, AttributeError, TypeError, ValueError):
        return None
    return None


def _nested_svg(svg: str, *, x: int, y: int, width: int, height: int) -> str:
    if not svg.startswith("<svg") or ">" not in svg:
        return svg
    opening, rest = svg.split(">", 1)
    opening = re.sub(r'\swidth="[^"]*"', "", opening)
    opening = re.sub(r'\sheight="[^"]*"', "", opening)
    opening = re.sub(r"\swidth='[^']*'", "", opening)
    opening = re.sub(r"\sheight='[^']*'", "", opening)
    insertion = f' x="{x}" y="{y}" width="{width}" height="{height}"'
    return f"{opening}{insertion}>{rest}"


def visual_report_svg() -> tuple[str, str]:
    """Render the deterministic self-contained SVG report and return (svg, renderer)."""

    payload = report_payload()
    spec = visual_report_spec(payload)
    chart_spec = spec["charts"]["dose_response_heatmap"]
    rendered = _openplotters_heatmap_svg(chart_spec)
    if rendered is None:
        chart_svg = _fallback_heatmap_svg(payload)
        renderer = "builtin-deterministic-svg"
    else:
        chart_svg, renderer = rendered
    nested_chart = _nested_svg(chart_svg, x=40, y=225, width=880, height=420)
    strongest = payload["strongest_demo_response"]
    optimizer = payload["offline_optimizer"]
    trial_source = payload["trial_source"]
    parameter_ranges = payload["parameter_ranges"]
    evidence = escape(str(payload["evidence_boundary"]))
    benchmark = payload["multiseed_benchmarks"]["strategies"]
    trial_count = payload["trial_count"]
    subject_count = payload["subject_count"]
    title = escape(str(spec["title"]))
    safety = escape(str(spec["safety_boundary"]))
    fingerprint = escape(str(spec["source_fingerprint_sha256"]))
    dataset_title = escape(str(payload["dataset"]["title"]))
    license_text = escape(str(payload["dataset"]["license"]))
    bars: list[str] = []
    bar_y = 720
    for index, strategy in enumerate(benchmark):
        regret = float(strategy["mean_final_regret_bpm"])
        success = float(strategy["success_rate"])
        width = max(8, round(430 * (1.0 - success)))
        color = ["#38bdf8", "#fbbf24", "#2dd4bf"][index % 3]
        label = escape(str(strategy["strategy"]))
        bars.append(
            f'<text x="70" y="{bar_y + index * 42}" fill="#cbd5e1" font-size="13" font-family="ui-monospace, monospace">{label}</text>'
            f'<rect x="300" y="{bar_y - 14 + index * 42}" width="{width}" height="18" rx="4" fill="{color}" opacity="0.85"/>'
            f'<text x="{310 + width}" y="{bar_y + index * 42}" fill="#94a3b8" font-size="12" font-family="ui-monospace, monospace">success {success:.0%}, regret {regret:.2f} bpm</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="960" height="900" viewBox="0 0 960 900" role="img" aria-label="BIOS Companion visual report">
<rect width="960" height="900" fill="#020617"/>
<rect x="24" y="24" width="912" height="828" rx="18" fill="#0f172a" stroke="#134e4a"/>
<text x="48" y="70" fill="#5eead4" font-size="13" font-family="ui-monospace, monospace" letter-spacing="2">BIOS COMPANION · RESEARCH REPORT</text>
<text x="48" y="106" fill="#f8fafc" font-size="28" font-family="ui-monospace, monospace">{title}</text>
<text x="48" y="136" fill="#94a3b8" font-size="13" font-family="ui-monospace, monospace">{dataset_title} · {license_text}</text>
<text x="48" y="164" fill="#fbbf24" font-size="12" font-family="ui-monospace, monospace">{safety}</text>
<text x="48" y="180" fill="#fbbf24" font-size="10" font-family="ui-monospace, monospace">{evidence}</text>
<text x="48" y="196" fill="#cbd5e1" font-size="13" font-family="ui-monospace, monospace">{trial_count} trials · {subject_count} subjects · source {escape(str(trial_source["kind"]))}</text>
<text x="48" y="212" fill="#94a3b8" font-size="11" font-family="ui-monospace, monospace">{parameter_ranges["frequency_hz"]["min"]:g}–{parameter_ranges["frequency_hz"]["max"]:g} Hz · {parameter_ranges["current_ma"]["min"]:g}–{parameter_ranges["current_ma"]["max"]:g} mA · strongest {strongest["delta_bpm"]:.1f} bpm at {strongest["frequency_hz"]:g} Hz/{strongest["current_ma"]:g} mA</text>
{nested_chart}
<text x="48" y="690" fill="#5eead4" font-size="13" font-family="ui-monospace, monospace" letter-spacing="1.5">MULTI-SEED OFFLINE SEARCH ROBUSTNESS</text>
{"".join(bars)}
<text x="48" y="824" fill="#94a3b8" font-size="11" font-family="ui-monospace, monospace">offline GP optimizer seed {optimizer["seed"]}: best {optimizer["best_response_bpm"]:.1f} bpm at {optimizer["best_frequency_hz"]:g} Hz/{optimizer["best_current_ma"]:g} mA after {optimizer["evaluations_to_best"]} evaluations</text>
<text x="48" y="842" fill="#64748b" font-size="10" font-family="ui-monospace, monospace">schema {VISUAL_REPORT_SCHEMA_VERSION} · renderer {escape(renderer)} · source sha256 {fingerprint[:20]}</text>
</svg>"""
    return svg, renderer


def visual_report_pdf() -> bytes:
    """Generate a compact local PDF report with provenance and dose-response graphics."""

    payload = report_payload()
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter, invariant=True)
    width, height = letter
    pdf.setTitle("BIOS Companion VNS dose-response report")
    pdf.setFillColor(HexColor("#0f172a"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)
    pdf.setFillColor(HexColor("#5eead4"))
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(48, height - 52, "BIOS COMPANION · RESEARCH REPORT")
    pdf.setFillColor(HexColor("#f8fafc"))
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(48, height - 82, "VNS dose-response report")
    pdf.setFillColor(HexColor("#cbd5e1"))
    pdf.setFont("Helvetica", 9)
    pdf.drawString(48, height - 102, str(payload["dataset"]["title"]))
    pdf.setFillColor(HexColor("#fbbf24"))
    pdf.drawString(48, height - 120, str(payload["safety_boundary"]))
    pdf.setFont("Helvetica", 8)
    pdf.drawString(48, height - 134, str(payload["evidence_boundary"]))
    pdf.setFont("Helvetica", 9)
    strongest = payload["strongest_demo_response"]
    pdf.setFillColor(HexColor("#e2e8f0"))
    pdf.drawString(
        48,
        height - 148,
        (
            f"{payload['trial_count']} trials · {payload['subject_count']} subjects · "
            f"source {payload['trial_source']['kind']}"
        ),
    )
    ranges = payload["parameter_ranges"]
    pdf.drawString(
        48,
        height - 164,
        (
            f"{ranges['frequency_hz']['min']:g}-{ranges['frequency_hz']['max']:g} Hz · "
            f"{ranges['current_ma']['min']:g}-{ranges['current_ma']['max']:g} mA · strongest "
            f"{strongest['delta_bpm']:.1f} bpm at {strongest['frequency_hz']:g} Hz/"
            f"{strongest['current_ma']:g} mA"
        ),
    )

    matrix = payload["dose_response"]
    frequencies = matrix["frequencies_hz"]
    currents = matrix["currents_ma"]
    values = matrix["cardiac_response_bpm"]
    finite = [float(value) for row in values for value in row if _finite(value) is not None]
    minimum = min(finite) if finite else 0.0
    maximum = max(finite) if finite else 1.0
    span = max(maximum - minimum, 1e-9)
    x0 = 82.0
    y0 = height - 430.0
    cell_w = 430.0 / max(len(currents), 1)
    cell_h = 220.0 / max(len(frequencies), 1)
    pdf.setFont("Helvetica", 8)
    for row_index, frequency in enumerate(frequencies):
        pdf.setFillColor(HexColor("#94a3b8"))
        pdf.drawRightString(x0 - 8, y0 + row_index * cell_h + cell_h * 0.35, f"{frequency:g} Hz")
        for column, raw in enumerate(values[row_index]):
            value = _finite(raw)
            fraction = 0.0 if value is None else (value - minimum) / span
            color = Color(0.06 + 0.1 * fraction, 0.12 + 0.72 * fraction, 0.18 + 0.62 * fraction)
            pdf.setFillColor(color)
            pdf.rect(
                x0 + column * cell_w,
                y0 + row_index * cell_h,
                cell_w - 1,
                cell_h - 1,
                fill=1,
                stroke=0,
            )
    for column, current in enumerate(currents):
        pdf.setFillColor(HexColor("#94a3b8"))
        pdf.drawCentredString(
            x0 + column * cell_w + cell_w / 2,
            y0 + len(frequencies) * cell_h + 10,
            f"{current:g} mA",
        )
    optimizer = payload["offline_optimizer"]
    pdf.setFillColor(HexColor("#94a3b8"))
    pdf.drawString(
        48,
        206,
        (
            f"Offline GP optimizer seed {optimizer['seed']}: best "
            f"{optimizer['best_response_bpm']:.1f} bpm at "
            f"{optimizer['best_frequency_hz']:g} Hz/{optimizer['best_current_ma']:g} mA "
            f"after {optimizer['evaluations_to_best']} evaluations"
        ),
    )
    pdf.setFillColor(HexColor("#5eead4"))
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(48, 190, "MULTI-SEED OFFLINE SEARCH ROBUSTNESS")
    pdf.setFont("Helvetica", 9)
    for index, strategy in enumerate(payload["multiseed_benchmarks"]["strategies"]):
        y = 164 - index * 18
        pdf.setFillColor(HexColor("#cbd5e1"))
        pdf.drawString(48, y, str(strategy["strategy"]))
        pdf.drawString(
            220,
            y,
            f"success {float(strategy['success_rate']):.0%}, mean regret {float(strategy['mean_final_regret_bpm']):.2f} bpm",
        )
    pdf.setFillColor(HexColor("#64748b"))
    pdf.setFont("Helvetica", 7)
    pdf.drawString(
        48,
        48,
        "Research-only offline report. Observed measurements are distinct from model interpolation; no hardware control or clinical dosing guidance.",
    )
    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
