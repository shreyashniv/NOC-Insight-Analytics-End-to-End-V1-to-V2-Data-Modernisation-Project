"""Build a portable analytical dashboard from a governed V2 curated extract.

The output is deliberately dependency-free: one HTML file with inline CSS, SVG,
and JavaScript plus two machine-readable evidence files. It is a locally
generated static-file reference with explicit rebuild only, not a Power BI
artefact and not a claim of production real-time monitoring.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Mapping

from .metrics import calculate_metrics


DASHBOARD_VERSION = "3.1.0"
PAGE_TITLES = (
    "Executive Overview",
    "Volume & Backlog",
    "Priority & Severity",
    "Region & Site",
    "Product & Root Cause",
    "SLA & Lifecycle",
    "Risk & Critical",
    "Data Quality & V1-to-V2 Comparison",
)

PAGE_BRIEFS = {
    PAGE_TITLES[0]: (
        "Portfolio health, service exposure, and the governed signals that deserve executive attention.",
        "Where is operational pressure concentrated?",
    ),
    PAGE_TITLES[1]: (
        "Observed ticket demand, current lifecycle mix, and the backlog carried by this static extract.",
        "Is demand converting into resolved work?",
    ),
    PAGE_TITLES[2]: (
        "Priority mix and the governed 0-100 incident-severity bands used by the V2 model.",
        "How much of the portfolio needs faster attention?",
    ),
    PAGE_TITLES[3]: (
        "Complete regional and site coverage without suppressing any of the 16 governed site groups.",
        "Where is workload distributed?",
    ),
    PAGE_TITLES[4]: (
        "Product exposure, classified causes, and downtime carried by the curated ticket population.",
        "Which services and causes dominate the workload?",
    ),
    PAGE_TITLES[5]: (
        "SLA eligibility, attainment, and resolution-duration distribution for terminal tickets.",
        "How reliably is work completed within target?",
    ),
    PAGE_TITLES[6]: (
        "Transparent escalation flags derived from the documented V2 critical, risk, and impact rules.",
        "Which governed signals indicate material exposure?",
    ),
    PAGE_TITLES[7]: (
        "Bound evidence for data quality, V1-to-V2 parity, source identity, and explicit limitations.",
        "Can this analytical result be trusted and reproduced?",
    ),
}


def _truth(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _number(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _load_mapping_with_sha256(
    value: Mapping[str, Any] | str | Path | None,
) -> tuple[dict[str, Any], str]:
    if value is None:
        return {}, "not-supplied"
    if isinstance(value, Mapping):
        loaded = dict(value)
        payload = json.dumps(
            loaded,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    else:
        payload = Path(value).read_bytes()
        loaded = json.loads(payload.decode("utf-8-sig"))
    if not isinstance(loaded, dict):
        raise ValueError(f"Expected a JSON object in {value}")
    return loaded, hashlib.sha256(payload).hexdigest()


def _load_mapping(value: Mapping[str, Any] | str | Path | None) -> dict[str, Any]:
    return _load_mapping_with_sha256(value)[0]


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"Curated CSV has no header: {path}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"Curated CSV has no data rows: {path}")
    return rows


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _slug(title: str) -> str:
    return "-".join(part for part in "".join(ch.lower() if ch.isalnum() else " " for ch in title).split())


def _group(rows: list[dict[str, Any]], field: str) -> dict[str, int]:
    missing_label = "Not supplied" if field == "root_cause" else "Unknown"
    counts = Counter(str(row.get(field, "") or missing_label) for row in rows)
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def _weekday_group(rows: list[dict[str, Any]]) -> dict[str, int]:
    """Return the complete governed weekday cohort in calendar order."""

    weekdays = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    counts = Counter(str(row.get("day_of_week", "") or "Unknown") for row in rows)
    ordered = {day: counts.pop(day, 0) for day in weekdays}
    ordered.update(sorted(counts.items()))
    return ordered


def _severity_bands(rows: list[dict[str, Any]]) -> dict[str, int]:
    bands = Counter()
    for row in rows:
        value = _number(row.get("incident_severity"))
        label = "Critical (80-100)" if value >= 80 else "High (65-79)" if value >= 65 else "Medium (35-64)" if value >= 35 else "Low (0-34)"
        bands[label] += 1
    order = ("Critical (80-100)", "High (65-79)", "Medium (35-64)", "Low (0-34)")
    return {label: bands[label] for label in order}


def _resolution_bands(rows: list[dict[str, Any]]) -> dict[str, int]:
    bands = Counter()
    for row in rows:
        hours = _number(row.get("resolution_hours"))
        label = "Open / unresolved" if not row.get("resolved_at_utc") else "Under 4h" if hours < 4 else "4 to <12h" if hours < 12 else "12 to <24h" if hours < 24 else "24h+"
        bands[label] += 1
    order = ("Under 4h", "4 to <12h", "12 to <24h", "24h+", "Open / unresolved")
    return {label: bands[label] for label in order}


def _risk_breakdown(rows: list[dict[str, Any]]) -> dict[str, int]:
    return {
        "Critical": sum(_truth(row.get("critical_flag")) for row in rows),
        "Risk": sum(_truth(row.get("risk_flag")) for row in rows),
        "High impact": sum(_truth(row.get("high_impact_flag")) for row in rows),
        "Security incident": sum(_truth(row.get("security_incident_flag")) for row in rows),
        "Data loss": sum(_truth(row.get("data_loss_flag")) for row in rows),
    }


def _manifest_identity(run_manifest: dict[str, Any], rows: list[dict[str, Any]], source_hash: str) -> dict[str, Any]:
    source = run_manifest.get("source") if isinstance(run_manifest.get("source"), dict) else {}
    row_run_ids = sorted({str(row.get("v2_run_id", "")).strip() for row in rows if str(row.get("v2_run_id", "")).strip()})
    return {
        "run_id": str(run_manifest.get("v2_run_id") or run_manifest.get("run_id") or (row_run_ids[0] if len(row_run_ids) == 1 else "not-supplied")),
        "run_status": str(run_manifest.get("overall_status") or run_manifest.get("status") or "not-supplied"),
        "source_sha256": str(source.get("sha256") or run_manifest.get("source_sha256") or "not-supplied"),
        "curated_input_sha256": source_hash,
        "source_row_count": int(source.get("row_count") or run_manifest.get("source_row_count") or len(rows)),
    }


def _dq_summary(run_manifest: dict[str, Any]) -> dict[str, Any]:
    candidate = run_manifest.get("data_quality") or run_manifest.get("dq_summary") or {}
    if not isinstance(candidate, dict):
        candidate = {}
    counts = candidate.get("status_counts") if isinstance(candidate.get("status_counts"), dict) else {}
    return {
        "status": str(candidate.get("overall_status") or candidate.get("status") or run_manifest.get("overall_status") or "not-supplied"),
        "passed": int(candidate.get("passed") or candidate.get("passed_rules") or counts.get("PASS") or 0),
        "failed": int(candidate.get("failed") or candidate.get("failed_rules") or counts.get("FAIL") or 0),
        "not_evaluated": int(candidate.get("not_evaluated") or candidate.get("not_evaluated_rules") or counts.get("NOT_APPLICABLE") or counts.get("NOT_EVALUATED") or 0),
    }


def _comparison_summary(value: dict[str, Any]) -> dict[str, Any]:
    checks = value.get("checks") or value.get("results") or []
    if not isinstance(checks, list):
        checks = []
    statuses = Counter(str(item.get("status", "UNKNOWN")) for item in checks if isinstance(item, dict))
    result_counts = value.get("result_counts") if isinstance(value.get("result_counts"), dict) else {}
    if result_counts and not checks:
        statuses.update({str(key): int(count) for key, count in result_counts.items()})
    return {
        "comparison_run_id": str(value.get("comparison_id") or value.get("comparison_run_id") or value.get("run_id") or "not-supplied"),
        "overall_status": str(value.get("overall_status") or value.get("status") or "not-supplied"),
        "checks_total": len(checks) if checks else sum(statuses.values()),
        "checks_passed": statuses.get("PASS", 0),
        "checks_failed": statuses.get("FAIL", 0),
        "checks_not_applicable": statuses.get("NOT_APPLICABLE", 0),
        "checks_not_evaluated": statuses.get("NOT_EVALUATED", 0),
        "checks": checks,
    }


def _format_value(value: Any, kind: str = "number") -> str:
    if kind == "percent":
        return f"{float(value) * 100:.1f}%"
    if kind == "hours":
        return f"{float(value):,.1f} h"
    if kind == "decimal":
        return f"{float(value):,.1f}"
    return f"{int(value):,}"


def _safe_tone(value: str) -> str:
    return value if value in {"cyan", "violet", "green", "amber", "red", "blue"} else "cyan"


def _kpi_cards(items: list[tuple[Any, ...]]) -> str:
    """Render compact scorecards; optional tuple values are tone and 0-1 context ratio."""

    cards = []
    for item in items:
        label, value, kind, note = item[:4]
        tone = _safe_tone(str(item[4])) if len(item) > 4 else "cyan"
        ratio = item[5] if len(item) > 5 else None
        ring = ""
        rail = '<span class="metric-rail metric-rail--idle" aria-hidden="true"><span></span></span>'
        if ratio is not None:
            score = max(0.0, min(1.0, float(ratio)))
            percentage = score * 100
            ring = (
                f'<span class="metric-ring" style="--score:{percentage:.1f}%" '
                f'role="img" aria-label="{html.escape(str(label))} context: {percentage:.1f} percent">'
                f'<span>{percentage:.0f}%</span></span>'
            )
            rail = (
                f'<span class="metric-rail" aria-hidden="true"><span style="width:{percentage:.1f}%"></span></span>'
            )
        cards.append(
            f'<article class="kpi kpi--{tone}">'
            f'<div class="kpi-top"><span class="kpi-label">{html.escape(str(label))}</span>{ring}</div>'
            f'<strong>{html.escape(_format_value(value, kind))}</strong>'
            f'<small>{html.escape(str(note))}</small>{rail}</article>'
        )
    return '<div class="kpi-grid" aria-label="Key performance indicators">' + "".join(cards) + "</div>"


def _panel_header(kicker: str, title: str, context: str) -> str:
    return (
        '<div class="visual-head">'
        f'<div><span class="chart-kicker">{html.escape(kicker)}</span><figcaption>{html.escape(title)}</figcaption></div>'
        f'<span class="chart-context">{html.escape(context)}</span></div>'
    )


def _accessible_values(title: str, items: list[tuple[str, int]]) -> str:
    """Add an exact-value table for non-visual and screen-reader review."""

    total = sum(value for _, value in items)
    rows = "".join(
        f'<tr><th scope="row">{html.escape(label)}</th><td>{value:,}</td>'
        f'<td>{(_share(value, total) * 100):.1f}%</td></tr>'
        for label, value in items
    )
    return (
        '<table class="sr-only chart-data">'
        f'<caption>{html.escape(title)} exact values</caption>'
        '<thead><tr><th scope="col">Category</th><th scope="col">Count</th>'
        f'<th scope="col">Share of {total:,}</th></tr></thead><tbody>{rows}</tbody></table>'
    )


def _donut_chart(visual_id: str, title: str, values: dict[str, int]) -> str:
    """Render a proportional composition ring with a complete exact-value legend."""

    items = list(values.items())
    total = sum(value for _, value in items)
    height = max(248, 68 + len(items) * 38)
    centre_x, centre_y, radius = 166, height / 2, 82
    offset = 0.0
    arcs = [
        f'<circle cx="{centre_x}" cy="{centre_y:.1f}" r="{radius}" pathLength="100" '
        'class="donut-track"/>'
    ]
    legend = []
    for index, (label, value) in enumerate(items):
        share = _share(value, total) * 100
        arcs.append(
            f'<circle cx="{centre_x}" cy="{centre_y:.1f}" r="{radius}" pathLength="100" '
            f'class="donut-segment series-{index % 8}" stroke-dasharray="{share:.4f} {100 - share:.4f}" '
            f'stroke-dashoffset="{-offset:.4f}"><title>{html.escape(label)}: {value:,} ({share:.1f}%)</title></circle>'
        )
        y = 54 + index * 38
        legend.append(
            f'<g class="legend-row"><circle cx="346" cy="{y}" r="5" class="series-fill-{index % 8}"/>'
            f'<text x="360" y="{y + 4}" class="legend-label">{html.escape(label)}</text>'
            f'<text x="690" y="{y + 4}" text-anchor="end" class="legend-value">{value:,}</text>'
            f'<text x="738" y="{y + 4}" text-anchor="end" class="legend-share">{share:.1f}%</text></g>'
        )
        offset += share
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    context = f"{len(items)} groups · {total:,} observations"
    return (
        f'<figure class="visual chart-panel donut-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Portfolio composition", title, context)
        + f'<svg class="donut-chart" viewBox="0 0 760 {height}" role="img" '
        f'aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title>'
        f'<desc id="{visual_id}-desc">Proportional ring. {html.escape(description)}</desc>'
        + f'<g transform="rotate(-90 {centre_x} {centre_y:.1f})">{"".join(arcs)}</g>'
        + f'<text x="{centre_x}" y="{centre_y - 2:.1f}" text-anchor="middle" class="donut-total">{total:,}</text>'
        + f'<text x="{centre_x}" y="{centre_y + 19:.1f}" text-anchor="middle" class="donut-caption">TICKETS</text>'
        + "".join(legend)
        + "</svg>"
        + _accessible_values(title, items)
        + "</figure>"
    )


def _lollipop_chart(visual_id: str, title: str, values: dict[str, int], *, limit: int = 12) -> str:
    """Render category magnitude as restrained baseline-and-dot marks, not filled bars."""

    items = list(values.items())[:limit]
    maximum = max((value for _, value in items), default=1) or 1
    total = sum(value for _, value in items)
    width, left, right, top = 760, 205, 108, 22
    row_height = 28 if len(items) > 12 else 34
    height = max(170, top + len(items) * row_height + 15)
    plot_width = width - left - right
    marks = []
    for index, (label, value) in enumerate(items):
        y = top + index * row_height + row_height / 2
        x = left + _share(value, maximum) * plot_width
        share = _share(value, total) * 100
        radius = 5 + (_share(value, maximum) ** 0.5) * 5
        marks.append(
            f'<g class="lollipop-row"><text x="{left - 14}" y="{y + 4:.1f}" text-anchor="end" '
            f'class="svg-label">{html.escape(label)}</text>'
            f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_width}" y2="{y:.1f}" class="lollipop-track"/>'
            f'<line x1="{left}" y1="{y:.1f}" x2="{x:.2f}" y2="{y:.1f}" class="lollipop-stem series-stroke-{index % 8}"/>'
            f'<circle cx="{x:.2f}" cy="{y:.1f}" r="{radius:.1f}" class="lollipop-dot series-fill-{index % 8}">'
            f'<title>{html.escape(label)}: {value:,} ({share:.1f}%)</title></circle>'
            f'<text x="{width - right + 15}" y="{y + 4:.1f}" class="svg-value">{value:,}</text>'
            f'<text x="{width - 8}" y="{y + 4:.1f}" text-anchor="end" class="svg-share">{share:.1f}%</text></g>'
        )
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    return (
        f'<figure class="visual chart-panel lollipop-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Magnitude profile", title, f"Dot position encodes count · {total:,} observations")
        + f'<svg class="lollipop-chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title>'
        f'<desc id="{visual_id}-desc">Baseline and dot distribution. {html.escape(description)}</desc>'
        + "".join(marks) + "</svg>"
        + _accessible_values(title, items)
        + "</figure>"
    )


def _pareto_chart(visual_id: str, title: str, values: dict[str, int], *, limit: int = 12) -> str:
    """Render category counts with an exact cumulative-share Pareto overlay."""

    items = list(values.items())[:limit]
    maximum = max((value for _, value in items), default=1) or 1
    total = sum(value for _, value in items)
    width, height, left, right, top, bottom = 760, 330, 52, 52, 34, 86
    plot_width, plot_height = width - left - right, height - top - bottom
    slot = plot_width / max(len(items), 1)
    bar_width = min(38, slot * 0.54)
    bars, points = [], []
    cumulative = 0
    for index, (label, value) in enumerate(items):
        x = left + slot * (index + 0.5)
        bar_height = _share(value, maximum) * plot_height
        cumulative += value
        cumulative_share = _share(cumulative, total) * 100
        y_line = top + plot_height * (1 - cumulative_share / 100)
        points.append((x, y_line, cumulative_share))
        short_label = label if len(label) <= 17 else label[:15] + "…"
        bars.append(
            f'<rect x="{x - bar_width / 2:.2f}" y="{top + plot_height - bar_height:.2f}" '
            f'width="{bar_width:.2f}" height="{bar_height:.2f}" rx="{bar_width / 2:.1f}" '
            f'class="pareto-bar series-{index % 8}"><title>{html.escape(label)}: {value:,}</title></rect>'
            f'<text x="{x:.2f}" y="{top + plot_height + 19}" text-anchor="end" transform="rotate(-34 {x:.2f} {top + plot_height + 19})" '
            f'class="axis-label"><title>{html.escape(label)}</title>{html.escape(short_label)}</text>'
            f'<text x="{x:.2f}" y="{max(top + plot_height - bar_height - 8, 14):.2f}" text-anchor="middle" class="trend-value">{value:,}</text>'
        )
    line_points = " ".join(f"{x:.2f},{y:.2f}" for x, y, _ in points)
    line_marks = "".join(
        f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" class="pareto-point"><title>Cumulative share: {share:.1f}%</title></circle>'
        for x, y, share in points
    )
    grid = "".join(
        f'<line x1="{left}" y1="{top + plot_height * (1 - pct / 100):.2f}" x2="{width - right}" '
        f'y2="{top + plot_height * (1 - pct / 100):.2f}" class="grid-line"/>'
        f'<text x="{width - right + 9}" y="{top + plot_height * (1 - pct / 100) + 4:.2f}" class="axis-label">{pct}%</text>'
        for pct in (0, 25, 50, 75, 100)
    )
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    return (
        f'<figure class="visual chart-panel pareto-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Pareto composition", title, "Columns = count · line = cumulative share")
        + f'<svg class="pareto-chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title>'
        f'<desc id="{visual_id}-desc">Pareto count and cumulative-share chart. {html.escape(description)}</desc>'
        + grid + "".join(bars)
        + (f'<polyline points="{line_points}" class="pareto-line"/>{line_marks}' if points else "")
        + "</svg>" + _accessible_values(title, items) + "</figure>"
    )


def _matrix_chart(
    visual_id: str,
    title: str,
    values: dict[str, int],
    *,
    columns: int = 4,
    kicker: str = "Coverage heat matrix",
    context: str | None = None,
) -> str:
    """Render a complete category heat matrix; intensity encodes relative count."""

    items = list(values.items())
    maximum = max((value for _, value in items), default=1) or 1
    total = sum(value for _, value in items)
    columns = max(2, min(columns, 4))
    cell_width, cell_height, gap = 180, 70, 8
    rows = max(1, (len(items) + columns - 1) // columns)
    width = columns * cell_width + (columns - 1) * gap
    height = rows * cell_height + (rows - 1) * gap + 8
    cells = []
    for index, (label, value) in enumerate(items):
        column, row = index % columns, index // columns
        x, y = column * (cell_width + gap), row * (cell_height + gap) + 4
        intensity = 0.18 + 0.72 * _share(value, maximum)
        share = _share(value, total) * 100
        short_label = label if len(label) <= 19 else label[:17] + "…"
        cells.append(
            f'<g class="matrix-cell" role="img" aria-label="{html.escape(label)}: {value:,}, {share:.1f} percent">'
            f'<rect x="{x}" y="{y}" width="{cell_width}" height="{cell_height}" rx="12" '
            f'class="matrix-tile" opacity="{intensity:.3f}"><title>{html.escape(label)}: {value:,} ({share:.1f}%)</title></rect>'
            f'<text x="{x + 14}" y="{y + 24}" class="matrix-label"><title>{html.escape(label)}</title>{html.escape(short_label)}</text>'
            f'<text x="{x + 14}" y="{y + 52}" class="matrix-value">{value:,}</text>'
            f'<text x="{x + cell_width - 13}" y="{y + 52}" text-anchor="end" class="matrix-share">{share:.1f}%</text></g>'
        )
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    return (
        f'<figure class="visual chart-panel matrix-panel" id="{html.escape(visual_id)}">'
        + _panel_header(kicker, title, context or f"All {len(items)} groups · intensity encodes count")
        + f'<svg class="matrix-chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title>'
        f'<desc id="{visual_id}-desc">Complete heat matrix. {html.escape(description)}</desc>'
        + "".join(cells) + "</svg>" + _accessible_values(title, items) + "</figure>"
    )


def _bubble_chart(visual_id: str, title: str, values: dict[str, int]) -> str:
    """Render a non-axis bubble context; bubble area represents exact ticket count."""

    items = list(values.items())
    maximum = max((value for _, value in items), default=1) or 1
    total = sum(value for _, value in items)
    width, height = 760, 300
    spacing = width / max(len(items), 1)
    bubbles = []
    for index, (label, value) in enumerate(items):
        radius = 24 + 42 * (_share(value, maximum) ** 0.5)
        x = spacing * (index + 0.5)
        y = 122 + (16 if index % 2 else -8)
        share = _share(value, total) * 100
        short_label = label if len(label) <= 18 else label[:16] + "…"
        bubbles.append(
            f'<g class="bubble-node" role="img" aria-label="{html.escape(label)}: {value:,}, {share:.1f} percent">'
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" class="bubble series-{index % 8}">'
            f'<title>{html.escape(label)}: {value:,} ({share:.1f}%)</title></circle>'
            f'<circle cx="{x - radius * .2:.2f}" cy="{y - radius * .25:.2f}" r="{radius * .55:.2f}" class="bubble-glint"/>'
            f'<text x="{x:.2f}" y="{y + 5:.2f}" text-anchor="middle" class="bubble-value">{value:,}</text>'
            f'<text x="{x:.2f}" y="{238 + (index % 2) * 18}" text-anchor="middle" class="bubble-label">'
            f'<title>{html.escape(label)}</title>{html.escape(short_label)}</text>'
            f'<text x="{x:.2f}" y="{254 + (index % 2) * 18}" text-anchor="middle" class="bubble-share">{share:.1f}% of indicators</text></g>'
        )
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    return (
        f'<figure class="visual chart-panel bubble-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Governed signal constellation", title, "Bubble area encodes count · position is decorative")
        + f'<svg class="bubble-chart" viewBox="0 0 {width} {height}" role="img" '
        f'aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title>'
        f'<desc id="{visual_id}-desc">Non-axis bubble view; position carries no meaning. {html.escape(description)}</desc>'
        + "".join(bubbles) + "</svg>" + _accessible_values(title, items) + "</figure>"
    )


def _scatter_annotation_layout(
    points: list[dict[str, Any]],
    *,
    label_x: float,
    min_y: float,
    max_y: float,
    spacing: float = 25.0,
) -> dict[str, tuple[float, float]]:
    """Allocate stable, collision-safe label baselines in a dedicated rail."""

    if not points:
        return {}
    ordered = sorted(points, key=lambda point: (float(point["y"]), str(point["ticket_id"])))
    if len(ordered) > 1:
        spacing = min(spacing, (max_y - min_y) / (len(ordered) - 1))
    positions: dict[str, tuple[float, float]] = {}
    previous = min_y - spacing
    for index, point in enumerate(ordered):
        latest = max_y - (len(ordered) - index - 1) * spacing
        baseline = min(max(float(point["y"]), previous + spacing, min_y), latest)
        positions[str(point["ticket_id"])] = (label_x, baseline)
        previous = baseline
    return positions


def _ticket_scatter_chart(
    visual_id: str,
    title: str,
    rows: list[dict[str, Any]],
    *,
    risk_thresholds: bool = False,
) -> str:
    """Render observed row-level impact context without implying causality."""

    width, height, left, right, top, bottom = 920, 390, 72, 150, 42, 63
    plot_width, plot_height = width - left - right, height - top - bottom
    plot_right = left + plot_width
    max_error = max([_number(row.get("error_rate_pct")) for row in rows] + ([5.5] if risk_thresholds else [1.0]))
    max_customers = max([_number(row.get("customers_affected")) for row in rows] + ([5500.0] if risk_thresholds else [1.0]))
    max_downtime = max([_number(row.get("downtime_minutes")) for row in rows] + [1.0])
    x_max = max_error * 1.12
    y_max = max_customers * 1.12
    priority_series = {"P1": 5, "P2": 4, "P3": 1, "P4": 3}
    plotted: list[dict[str, Any]] = []
    for row in rows:
        ticket_id = str(row.get("ticket_id", "Not supplied") or "Not supplied")
        error_rate = _number(row.get("error_rate_pct"))
        customers = _number(row.get("customers_affected"))
        downtime = _number(row.get("downtime_minutes"))
        severity = _number(row.get("incident_severity"))
        priority = str(row.get("priority", "Unknown") or "Unknown")
        risk = _truth(row.get("risk_flag"))
        plotted.append({
            "ticket_id": ticket_id,
            "error_rate": error_rate,
            "customers": customers,
            "downtime": downtime,
            "severity": severity,
            "priority": priority,
            "risk": risk,
            "x": left + _share(error_rate, x_max) * plot_width,
            "y": top + plot_height - _share(customers, y_max) * plot_height,
            "radius": 4.5 + 10 * (_share(downtime, max_downtime) ** 0.5),
        })
    annotated = sorted(plotted, key=lambda point: (-float(point["severity"]), str(point["ticket_id"])))[:3]
    annotation_layout = _scatter_annotation_layout(
        annotated,
        label_x=plot_right + 24,
        min_y=top + 17,
        max_y=top + plot_height - 10,
    )
    x_ticks, y_ticks = [], []
    for index in range(5):
        x = left + plot_width * index / 4
        y = top + plot_height - plot_height * index / 4
        x_value = x_max * index / 4
        y_value = y_max * index / 4
        x_ticks.append(
            f'<line x1="{x:.2f}" y1="{top}" x2="{x:.2f}" y2="{top + plot_height}" class="grid-line"/>'
            f'<text x="{x:.2f}" y="{top + plot_height + 24}" text-anchor="middle" class="axis-label">{x_value:.1f}%</text>'
        )
        y_ticks.append(
            f'<line x1="{left}" y1="{y:.2f}" x2="{plot_right}" y2="{y:.2f}" class="grid-line"/>'
            f'<text x="{left - 10}" y="{y + 4:.2f}" text-anchor="end" class="axis-label">{y_value:,.0f}</text>'
        )
    nodes, annotations, exact_rows = [], [], []
    for point in plotted:
        ticket_id = str(point["ticket_id"])
        series = 5 if risk_thresholds and point["risk"] else (
            6 if risk_thresholds else priority_series.get(str(point["priority"]), 6)
        )
        nodes.append(
            f'<g class="scatter-node"><circle cx="{point["x"]:.2f}" cy="{point["y"]:.2f}" r="{point["radius"]:.2f}" '
            f'class="scatter-bubble series-{series}"><title>{html.escape(ticket_id)} · error rate {point["error_rate"]:.1f}% · '
            f'customers affected {point["customers"]:,.0f} · downtime {point["downtime"]:,.1f} min · priority {html.escape(str(point["priority"]))} · '
            f'severity {point["severity"]:.1f}{" · risk flagged" if point["risk"] else ""}</title></circle></g>'
        )
        if ticket_id in annotation_layout:
            label_x, label_y = annotation_layout[ticket_id]
            leader_start_x = min(float(point["x"]) + float(point["radius"]) + 2, plot_right)
            leader_end_y = label_y - 5
            annotations.append(
                f'<g class="scatter-annotation" data-ticket-id="{html.escape(ticket_id)}" '
                f'data-bubble-x="{point["x"]:.2f}" data-bubble-y="{point["y"]:.2f}" '
                f'data-label-x="{label_x:.2f}" data-label-y="{label_y:.2f}">'
                f'<polyline points="{leader_start_x:.2f},{point["y"]:.2f} {plot_right + 9:.2f},{leader_end_y:.2f} {label_x - 7:.2f},{leader_end_y:.2f}" class="scatter-leader"/>'
                f'<rect x="{label_x - 5:.2f}" y="{label_y - 15:.2f}" width="112" height="20" rx="5" class="scatter-label-bg"/>'
                f'<text x="{label_x:.2f}" y="{label_y:.2f}" class="scatter-label">{html.escape(ticket_id)}</text></g>'
            )
        exact_rows.append(
            f'<tr><th scope="row">{html.escape(ticket_id)}</th><td>{point["error_rate"]:.1f}%</td><td>{point["customers"]:,.0f}</td>'
            f'<td>{point["downtime"]:,.1f} min</td><td>{html.escape(str(point["priority"]))}</td><td>{point["severity"]:.1f}</td>'
            f'<td>{"Yes" if point["risk"] else "No"}</td></tr>'
        )
    references = ""
    if risk_thresholds:
        x_ref = left + _share(5.0, x_max) * plot_width
        y_ref = top + plot_height - _share(5000.0, y_max) * plot_height
        references = (
            f'<line x1="{x_ref:.2f}" y1="{top}" x2="{x_ref:.2f}" y2="{top + plot_height}" class="threshold-line"/>'
            f'<text x="{x_ref + 6:.2f}" y="{top + 14}" class="threshold-label">5% error-rate reference</text>'
            f'<line x1="{left}" y1="{y_ref:.2f}" x2="{plot_right}" y2="{y_ref:.2f}" class="threshold-line"/>'
            f'<text x="{left + 8}" y="{y_ref - 7:.2f}" class="threshold-label">5,000-customer reference</text>'
        )
    description = (
        "Observed association only. Each bubble is one ticket; x is error rate, y is customers affected, "
        "bubble area represents downtime. The three highest-severity tickets use collision-spaced callouts "
        "in a dedicated right annotation rail. "
        + ("Red denotes the governed risk flag; other documented flags can also trigger risk." if risk_thresholds
           else "Colour represents priority.")
    )
    kicker = "Threshold context" if risk_thresholds else "Row-level impact context"
    context = "Reference lines are rule inputs · other flags can trigger" if risk_thresholds else "Observed association only · no causal inference"
    return (
        f'<figure class="visual chart-panel hero-visual scatter-panel" id="{html.escape(visual_id)}">'
        + _panel_header(kicker, title, context)
        + f'<svg class="ticket-scatter" viewBox="0 0 {width} {height}" role="img" data-annotation-spacing="25" data-plot-right="{plot_right:.2f}" '
        f'aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title><desc id="{visual_id}-desc">{html.escape(description)}</desc>'
        + "".join(x_ticks) + "".join(y_ticks) + references + "".join(nodes) + "".join(annotations)
        + f'<text x="{left + plot_width / 2:.2f}" y="{height - 10}" text-anchor="middle" class="axis-title">Error rate (%)</text>'
        + f'<text x="16" y="{top + plot_height / 2:.2f}" text-anchor="middle" transform="rotate(-90 16 {top + plot_height / 2:.2f})" class="axis-title">Customers affected</text>'
        + "</svg>"
        + '<table class="sr-only chart-data"><caption>' + html.escape(title) + ' exact ticket values</caption>'
        + '<thead><tr><th scope="col">Ticket</th><th scope="col">Error rate</th><th scope="col">Customers affected</th>'
        + '<th scope="col">Downtime</th><th scope="col">Priority</th><th scope="col">Severity</th><th scope="col">Risk</th></tr></thead><tbody>'
        + "".join(exact_rows) + "</tbody></table></figure>"
    )


def _priority_status_matrix(visual_id: str, rows: list[dict[str, Any]]) -> str:
    priorities = ("P1", "P2", "P3", "P4")
    observed_statuses = _group(rows, "status")
    statuses = list(observed_statuses)
    counts = Counter(
        (str(row.get("priority", "") or "Unknown"), str(row.get("status", "") or "Unknown"))
        for row in rows
    )
    maximum = max(counts.values(), default=1) or 1
    header = "".join(f'<th scope="col">{html.escape(status)}</th>' for status in statuses)
    body = []
    for priority in priorities:
        cells = []
        for status in statuses:
            value = counts[(priority, status)]
            alpha = 0.10 + 0.68 * _share(value, maximum)
            cells.append(
                f'<td style="background:rgba(112,201,223,{alpha:.3f})"><strong>{value:,}</strong>'
                f'<span>{html.escape(priority)} · {html.escape(status)}</span></td>'
            )
        body.append(f'<tr><th scope="row">{priority}</th>{"".join(cells)}</tr>')
    return (
        f'<figure class="visual chart-panel cross-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Operational mix matrix", "Priority × lifecycle status", "Cell intensity encodes ticket count")
        + '<table class="cross-matrix"><thead><tr><th scope="col">Priority</th>' + header
        + '</tr></thead><tbody>' + "".join(body) + '</tbody></table></figure>'
    )


def _sla_double_ring(visual_id: str, metrics: dict[str, Any]) -> str:
    total = int(metrics["total_tickets"])
    eligible = int(metrics["sla_eligible_count"])
    not_eligible = max(total - eligible, 0)
    met = int(metrics["sla_met_count"])
    missed = max(eligible - met, 0)
    outer_eligible = _share(eligible, total) * 100
    inner_met = _share(met, eligible) * 100
    compliance = f"{_share(met, eligible) * 100:.1f}%" if eligible else "—"
    return (
        f'<figure class="visual chart-panel hero-visual" id="{html.escape(visual_id)}">'
        + _panel_header("Eligibility and outcome", "SLA governed double ring", "Outer = eligibility · inner = eligible outcomes")
        + f'<svg class="sla-rings" viewBox="0 0 760 300" role="img" aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">SLA eligibility and attainment</title>'
        f'<desc id="{visual_id}-desc">Of {total} tickets, {eligible} are SLA eligible and {not_eligible} are not eligible. '
        f'Of eligible tickets, {met} met target and {missed} missed target.</desc>'
        '<g transform="rotate(-90 190 146)"><circle cx="190" cy="146" r="91" pathLength="100" class="ring-track ring-track-outer"/>'
        f'<circle cx="190" cy="146" r="91" pathLength="100" class="ring-segment series-stroke-0" stroke-dasharray="{outer_eligible:.4f} {100 - outer_eligible:.4f}"/>'
        '<circle cx="190" cy="146" r="61" pathLength="100" class="ring-track ring-track-inner"/>'
        f'<circle cx="190" cy="146" r="61" pathLength="100" class="ring-segment series-stroke-3" stroke-dasharray="{inner_met:.4f} {100 - inner_met:.4f}"/></g>'
        f'<text x="190" y="141" text-anchor="middle" class="ring-value">{compliance}</text><text x="190" y="162" text-anchor="middle" class="ring-label">COMPLIANCE</text>'
        f'<g class="ring-legend"><circle cx="390" cy="82" r="6" class="series-fill-0"/><text x="407" y="86">Eligible</text><text x="680" y="86" text-anchor="end">{eligible:,}</text>'
        f'<circle cx="390" cy="119" r="6" class="series-fill-6"/><text x="407" y="123">Not eligible</text><text x="680" y="123" text-anchor="end">{not_eligible:,}</text>'
        f'<circle cx="390" cy="173" r="6" class="series-fill-3"/><text x="407" y="177">Met target</text><text x="680" y="177" text-anchor="end">{met:,}</text>'
        f'<circle cx="390" cy="210" r="6" class="series-fill-5"/><text x="407" y="214">Missed target</text><text x="680" y="214" text-anchor="end">{missed:,}</text></g></svg>'
        + '<table class="sr-only chart-data"><caption>SLA double-ring exact values</caption><tbody>'
        f'<tr><th scope="row">Total tickets</th><td>{total}</td></tr><tr><th scope="row">Eligible</th><td>{eligible}</td></tr>'
        f'<tr><th scope="row">Not eligible</th><td>{not_eligible}</td></tr><tr><th scope="row">Met</th><td>{met}</td></tr>'
        f'<tr><th scope="row">Missed</th><td>{missed}</td></tr></tbody></table></figure>'
    )


def _sla_ratio_strip(visual_id: str, rows: list[dict[str, Any]]) -> str:
    eligible = []
    for row in rows:
        target = _number(row.get("sla_target_minutes"))
        resolution = _number(row.get("resolution_minutes"))
        supplied_outcome = str(row.get("sla_met_flag", "")).strip() != ""
        if target > 0 and supplied_outcome:
            eligible.append((row, resolution / target))
    maximum = max([ratio for _, ratio in eligible] + [1.25]) * 1.08
    width, height, left, right, top, bottom = 900, 280, 62, 36, 54, 53
    plot_width = width - left - right
    target_x = left + _share(1.0, maximum) * plot_width
    ticks = []
    for index in range(5):
        ratio = maximum * index / 4
        x = left + plot_width * index / 4
        ticks.append(
            f'<line x1="{x:.2f}" y1="{top}" x2="{x:.2f}" y2="{height - bottom}" class="grid-line"/>'
            f'<text x="{x:.2f}" y="{height - 24}" text-anchor="middle" class="axis-label">{ratio:.2f}×</text>'
        )
    dots, exact = [], []
    lanes = 5
    lane_height = (height - top - bottom) / lanes
    for index, (row, ratio) in enumerate(eligible):
        x = left + _share(ratio, maximum) * plot_width
        y = top + lane_height * (index % lanes + 0.5)
        met = _truth(row.get("sla_met_flag"))
        ticket = str(row.get("ticket_id", "Not supplied") or "Not supplied")
        resolution = _number(row.get("resolution_minutes"))
        target = _number(row.get("sla_target_minutes"))
        series = 3 if met else 5
        dots.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" class="ratio-dot series-{series}"><title>{html.escape(ticket)} · '
            f'{ratio:.3f}× target · resolution {resolution:,.0f} min · target {target:,.0f} min · {"met" if met else "missed"}</title></circle>'
        )
        exact.append(
            f'<tr><th scope="row">{html.escape(ticket)}</th><td>{resolution:,.0f}</td><td>{target:,.0f}</td>'
            f'<td>{ratio:.3f}×</td><td>{"Met" if met else "Missed"}</td></tr>'
        )
    return (
        f'<figure class="visual chart-panel hero-visual" id="{html.escape(visual_id)}">'
        + _panel_header("Per-ticket target profile", "Resolution ÷ SLA target ratio", "Each dot is one eligible ticket · vertical lane is decorative")
        + f'<svg class="ratio-strip" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">Per-ticket SLA target ratio</title><desc id="{visual_id}-desc">Each dot is one eligible ticket. '
        'The horizontal position is resolution minutes divided by target minutes. The vertical lane only separates overlapping dots. '
        'The reference line at one indicates the SLA target.</desc>'
        + "".join(ticks)
        + f'<rect x="{left}" y="{top}" width="{max(target_x - left, 0):.2f}" height="{height - top - bottom}" class="ratio-safe-zone"/>'
        + f'<line x1="{target_x:.2f}" y1="{top - 8}" x2="{target_x:.2f}" y2="{height - bottom + 8}" class="target-line"/>'
        + f'<text x="{target_x + 7:.2f}" y="{top - 14}" class="threshold-label">Target = 1.0×</text>'
        + "".join(dots) + f'<text x="{left + plot_width / 2:.2f}" y="{height - 7}" text-anchor="middle" class="axis-title">Resolution minutes ÷ SLA target minutes</text></svg>'
        + '<table class="sr-only chart-data"><caption>Per-ticket SLA ratio exact values</caption><thead><tr><th scope="col">Ticket</th>'
        + '<th scope="col">Resolution minutes</th><th scope="col">Target minutes</th><th scope="col">Ratio</th><th scope="col">Outcome</th></tr></thead><tbody>'
        + "".join(exact) + "</tbody></table></figure>"
    )


def _comparison_proof_panel(
    visual_id: str,
    title: str,
    comparison: dict[str, Any],
    rows: list[tuple[str, Any]],
) -> str:
    segments = [
        ("Passed", int(comparison["checks_passed"]), "green", 3),
        ("Failed", int(comparison["checks_failed"]), "red", 5),
        ("Not applicable", int(comparison["checks_not_applicable"]), "amber", 4),
        ("Not evaluated", int(comparison["checks_not_evaluated"]), "violet", 2),
    ]
    total = int(comparison["checks_total"])
    parts, legend = [], []
    for label, value, _, series in segments:
        width = _share(value, total) * 100
        if value:
            parts.append(
                f'<span class="comparison-segment series-fill-{series}" style="width:{width:.4f}%" '
                f'aria-label="{html.escape(label)}: {value:,}, {width:.1f} percent"></span>'
            )
        legend.append(
            f'<li><i class="series-fill-{series}" aria-hidden="true"></i><span>{html.escape(label)}</span><strong>{value:,}</strong></li>'
        )
    body = "".join(
        f'<tr><th scope="row">{html.escape(str(label))}</th><td>{_status_value(value)}</td></tr>'
        for label, value in rows
    )
    description = ", ".join(f"{label}: {value}" for label, value, _, _ in segments)
    return (
        f'<article class="visual comparison-proof" id="{html.escape(visual_id)}">'
        + _panel_header("Parity control", title, f"{total:,} governed checks")
        + f'<div class="comparison-bar" role="img" aria-label="Comparison outcomes. {html.escape(description)}">'
        + "".join(parts) + '</div><ul class="comparison-legend">' + "".join(legend) + "</ul>"
        + f'<table class="proof-table"><tbody>{body}</tbody></table></article>'
    )


def _proof_panel(
    visual_id: str,
    title: str,
    segments: list[tuple[str, int, str]],
    rows: list[tuple[str, Any]],
    *,
    kicker: str,
    centre_value: str,
    centre_label: str,
) -> str:
    """Render restrained proof composition and the exact governed evidence table together."""

    total = sum(value for _, value, _ in segments)
    offset = 0.0
    arcs = ['<circle cx="76" cy="76" r="48" pathLength="100" class="proof-track"/>']
    legend = []
    tone_class = {"green": 3, "red": 5, "amber": 4, "cyan": 0, "violet": 2, "blue": 1}
    for index, (label, value, tone) in enumerate(segments):
        share = _share(value, total) * 100
        series = tone_class.get(_safe_tone(tone), index % 8)
        if value:
            arcs.append(
                f'<circle cx="76" cy="76" r="48" pathLength="100" class="proof-segment series-stroke-{series}" '
                f'stroke-dasharray="{share:.4f} {100 - share:.4f}" stroke-dashoffset="{-offset:.4f}">'
                f'<title>{html.escape(label)}: {value:,} ({share:.1f}%)</title></circle>'
            )
        legend.append(
            f'<li><i class="series-fill-{series}" aria-hidden="true"></i><span>{html.escape(label)}</span>'
            f'<strong>{value:,}</strong></li>'
        )
        offset += share
    body = "".join(
        f'<tr><th scope="row">{html.escape(str(label))}</th><td>{_status_value(value)}</td></tr>'
        for label, value in rows
    )
    proof_description = ", ".join(f"{label}: {value}" for label, value, _ in segments)
    return (
        f'<article class="visual proof-panel" id="{html.escape(visual_id)}">'
        + _panel_header(kicker, title, f"{total:,} governed outcomes")
        + '<div class="proof-layout"><div class="proof-graphic">'
        + f'<svg viewBox="0 0 152 152" role="img" aria-labelledby="{visual_id}-proof-title {visual_id}-proof-desc">'
        f'<title id="{visual_id}-proof-title">{html.escape(title)} graphical proof</title>'
        f'<desc id="{visual_id}-proof-desc">Exact composition: {html.escape(proof_description)}</desc>'
        + f'<g transform="rotate(-90 76 76)">{"".join(arcs)}</g>'
        + f'<text x="76" y="72" text-anchor="middle" class="proof-value">{html.escape(centre_value)}</text>'
        + f'<text x="76" y="91" text-anchor="middle" class="proof-label">{html.escape(centre_label)}</text></svg>'
        + '<ul class="proof-legend">' + "".join(legend) + "</ul></div>"
        + f'<table class="proof-table"><tbody>{body}</tbody></table></div></article>'
    )


def _bar_chart(visual_id: str, title: str, values: dict[str, int], *, limit: int = 12) -> str:
    items = list(values.items())[:limit]
    maximum = max((value for _, value in items), default=1) or 1
    total = sum(value for _, value in items)
    compact = len(items) > 12
    width, left, right, top = 760, 190, 110, 18
    row_height = 23 if compact else 31
    bar_height = 13 if compact else 17
    height = max(142, top + len(items) * row_height + 12)
    plot_width = width - left - right
    labels = []
    for index, (label, value) in enumerate(items):
        y = top + index * row_height
        bar_width = (value / maximum) * plot_width
        share = (value / total * 100) if total else 0.0
        labels.append(
            f'<g class="bar-row"><text x="{left - 12}" y="{y + bar_height - 2}" text-anchor="end" class="svg-label">{html.escape(label)}</text>'
            f'<rect x="{left}" y="{y}" width="{plot_width}" height="{bar_height}" rx="{bar_height / 2:.1f}" class="bar-track"/>'
            f'<rect x="{left}" y="{y}" width="{bar_width:.2f}" height="{bar_height}" rx="{bar_height / 2:.1f}" class="bar bar-{index % 4}"><title>{html.escape(label)}: {value:,} ({share:.1f}%)</title></rect>'
            f'<text x="{width - right + 12}" y="{y + bar_height - 2}" class="svg-value">{value:,}</text>'
            f'<text x="{width - 8}" y="{y + bar_height - 2}" text-anchor="end" class="svg-share">{share:.1f}%</text></g>'
        )
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    context = f"{len(items)} groups · {total:,} observations"
    return (
        f'<figure class="visual chart-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Governed distribution", title, context)
        + f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title><desc id="{visual_id}-desc">{html.escape(description)}</desc>'
        + "".join(labels) + "</svg></figure>"
    )


def _trend_chart(visual_id: str, title: str, values: dict[str, int]) -> str:
    """Render an observed monthly series; no interpolation or future values are introduced."""

    items = list(values.items())
    width, height, left, right, top, bottom = 760, 280, 54, 30, 36, 48
    plot_width, plot_height = width - left - right, height - top - bottom
    maximum = max((value for _, value in items), default=1) or 1
    denominator = max(len(items) - 1, 1)
    points = [
        (left + index * plot_width / denominator, top + plot_height - (value / maximum * plot_height), label, value)
        for index, (label, value) in enumerate(items)
    ]
    if len(points) == 1:
        points[0] = (left + plot_width / 2, points[0][1], points[0][2], points[0][3])
    line_points = " ".join(f"{x:.2f},{y:.2f}" for x, y, _, _ in points)
    area_points = f"{points[0][0]:.2f},{top + plot_height:.2f} {line_points} {points[-1][0]:.2f},{top + plot_height:.2f}" if points else ""
    grid = []
    for index in range(5):
        y = top + index * plot_height / 4
        value = maximum * (4 - index) / 4
        grid.append(
            f'<line x1="{left}" y1="{y:.2f}" x2="{width - right}" y2="{y:.2f}" class="grid-line"/>'
            f'<text x="{left - 10}" y="{y + 4:.2f}" text-anchor="end" class="axis-label">{value:.0f}</text>'
        )
    marks = []
    for x, y, label, value in points:
        marks.append(
            f'<line x1="{x:.2f}" y1="{top}" x2="{x:.2f}" y2="{top + plot_height}" class="grid-line grid-line--vertical"/>'
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" class="trend-point"><title>{html.escape(label)}: {value:,}</title></circle>'
            f'<text x="{x:.2f}" y="{top + plot_height + 25}" text-anchor="middle" class="axis-label">{html.escape(label)}</text>'
            f'<text x="{x:.2f}" y="{max(y - 12, 15):.2f}" text-anchor="middle" class="trend-value">{value:,}</text>'
        )
    peak_label, peak_value = max(items, key=lambda item: item[1]) if items else ("n/a", 0)
    description = ", ".join(f"{label}: {value}" for label, value in items) or "No values available"
    context = (
        f"Single observed month · {peak_value:,} tickets"
        if len(items) == 1 else f"Peak {peak_label} · {peak_value:,} tickets"
    )
    limitation = (
        f'<text x="{left + plot_width / 2:.2f}" y="{top + plot_height - 12:.2f}" text-anchor="middle" class="trend-note">'
        "One observed period · directional trend is not inferred</text>"
        if len(items) == 1 else ""
    )
    return (
        f'<figure class="visual chart-panel trend-panel" id="{html.escape(visual_id)}">'
        + _panel_header("Observed monthly series", title, context)
        + f'<svg class="area-chart" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{visual_id}-title {visual_id}-desc">'
        f'<title id="{visual_id}-title">{html.escape(title)}</title><desc id="{visual_id}-desc">{html.escape(description)}</desc>'
        + "".join(grid)
        + (f'<polygon points="{area_points}" class="trend-area"/><polyline points="{line_points}" class="trend-line"/>' if points else "")
        + "".join(marks) + limitation + "</svg></figure>"
    )


def _status_value(value: Any) -> str:
    raw = str(value)
    normalised = raw.strip().upper().replace(" ", "_").replace("-", "_")
    status_class = {
        "PASS": "pass", "FAIL": "fail", "NOT_SUPPLIED": "neutral",
        "NOT_APPLICABLE": "neutral", "NOT_EVALUATED": "neutral",
    }.get(normalised)
    if status_class is None:
        return html.escape(raw)
    return f'<span class="value-chip value-chip--{status_class}">{html.escape(raw)}</span>'


def _evidence_table(title: str, rows: list[tuple[str, Any]], *, kicker: str = "Evidence register") -> str:
    body = "".join(
        f'<tr><th scope="row">{html.escape(str(label))}</th><td>{_status_value(value)}</td></tr>'
        for label, value in rows
    )
    return (
        '<div class="visual table-wrap">'
        + _panel_header(kicker, title, f"{len(rows)} governed attributes")
        + f'<table><tbody>{body}</tbody></table></div>'
    )


def _insight_strip(items: list[tuple[str, str, str, str]]) -> str:
    cards = []
    for label, value, note, tone in items:
        cards.append(
            f'<article class="signal signal--{_safe_tone(tone)}"><span>{html.escape(label)}</span>'
            f'<strong>{html.escape(value)}</strong><small>{html.escape(note)}</small></article>'
        )
    return '<div class="decision-strip" aria-label="Decision context">' + "".join(cards) + "</div>"


def _leader(values: dict[str, int]) -> tuple[str, int]:
    return next(iter(values.items()), ("No observed value", 0))


def _share(value: int | float, total: int | float) -> float:
    return float(value) / float(total) if total else 0.0


def _visual(visual_id: str, title: str, visual_type: str, source_fields: list[str]) -> dict[str, Any]:
    return {"visual_id": visual_id, "title": title, "type": visual_type, "source_fields": source_fields}


def _page(title: str, visuals: list[dict[str, Any]]) -> dict[str, Any]:
    summary, decision_focus = PAGE_BRIEFS[title]
    return {
        "page_id": _slug(title), "title": title, "summary": summary,
        "decision_focus": decision_focus, "visuals": visuals,
    }


def _write_atomic(path: Path, content: str) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8", newline="\n")
    os.replace(temporary, path)


def _render_html(
    *, pages: list[dict[str, Any]], page_bodies: dict[str, str], identity: dict[str, Any],
    generated_at: str, comparison: dict[str, Any], row_count: int,
) -> str:
    tabs = []
    panels = []
    for index, page in enumerate(pages):
        page_id = page["page_id"]
        selected = "true" if index == 0 else "false"
        tab_index = "0" if index == 0 else "-1"
        hidden = "" if index == 0 else " hidden"
        tabs.append(
            f'<button role="tab" id="tab-{page_id}" aria-controls="panel-{page_id}" aria-selected="{selected}" tabindex="{tab_index}">'
            f'<span class="tab-index" aria-hidden="true">{index + 1:02d}</span><span class="tab-label">{html.escape(page["title"])}</span></button>'
        )
        panels.append(
            f'<section role="tabpanel" id="panel-{page_id}" aria-labelledby="tab-{page_id}"{hidden}>'
            f'<header class="page-heading"><div><p class="eyebrow">Analytical screen {index + 1:02d} / {len(pages):02d}</p>'
            f'<h2>{html.escape(page["title"])}</h2><p class="page-summary">{html.escape(page["summary"])}</p></div>'
            f'<aside class="decision-focus"><span>Decision focus</span><strong>{html.escape(page["decision_focus"])}</strong></aside></header>'
            f'{page_bodies[page_id]}</section>'
        )
    comparison_label = comparison["overall_status"]
    run_status_class = "good" if identity["run_status"].strip().upper() == "PASS" else "caution"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NOC Insight | Governed V2 Analytical Dashboard</title>
<style>
:root{{--canvas:#07101b;--surface:#0c1725;--surface-2:#111e2f;--surface-3:#17263a;--line:#26384f;--line-soft:#1a2a3e;--ink:#edf5fb;--muted:#9aabba;--muted-2:#708498;--cyan:#70c9df;--blue:#7d9fe8;--violet:#a994e7;--green:#68cbb0;--amber:#dfb06b;--red:#e8798c;--slate:#8aa6bc;--mint:#91d5c4;--shadow:0 18px 42px #02071199}}
*{{box-sizing:border-box}} html{{background:var(--canvas);scrollbar-color:#314766 var(--canvas)}} body{{margin:0;min-width:320px;background:radial-gradient(circle at 84% -10%,#17346b66 0,transparent 36%),radial-gradient(circle at -5% 34%,#063e5060 0,transparent 28%),var(--canvas);color:var(--ink);font:14px/1.45 Inter,Segoe UI,Arial,sans-serif;font-variant-numeric:tabular-nums}} a{{color:inherit}}
.skip{{position:absolute;left:-9999px;top:8px;background:#fff;color:#08111e;padding:10px 14px;border-radius:7px;z-index:20}} .skip:focus{{left:12px}}
.masthead{{border-bottom:1px solid #26394f;background:linear-gradient(110deg,#0a1624f2,#102033f2 58%,#18263cf2);box-shadow:0 14px 34px #02071166}}
.masthead-inner{{max-width:1760px;margin:auto;padding:12px clamp(18px,2.8vw,44px);display:flex;align-items:center;gap:15px}}
.brand-mark{{width:43px;height:43px;flex:none;display:grid;place-items:center;border:1px solid #70c9df70;border-radius:13px;background:linear-gradient(145deg,#173850,#1b2943);box-shadow:inset 0 1px #ffffff1c;position:relative;overflow:hidden}}
.brand-mark::before{{content:"";position:absolute;width:68px;height:1px;background:#35d5ff;transform:rotate(-38deg);box-shadow:0 8px #aa78ff,0 -8px #5585ff;opacity:.55}} .brand-mark b{{font-size:13px;letter-spacing:.09em;z-index:1;text-shadow:0 2px 10px #000}}
.brand-copy{{min-width:0}} .brand-copy .eyebrow{{margin:0 0 2px}} .brand-copy h1{{font-size:clamp(21px,2.3vw,31px);letter-spacing:-.025em;line-height:1.08;margin:0}} .brand-copy p{{color:var(--muted);margin:4px 0 0;font-size:12px}}
.header-mode{{margin-left:auto;display:grid;grid-template-columns:auto auto;column-gap:10px;align-items:center;padding:9px 12px;border:1px solid #29405f;border-radius:11px;background:#0c1728}}
.header-mode .mode-label{{grid-column:1/-1;color:#b5c5d8;font-size:11px;text-transform:uppercase;letter-spacing:.08em}} .mode-dot{{display:inline-block;width:7px;height:7px;margin-right:6px;border-radius:50%;background:var(--cyan);box-shadow:0 0 10px var(--cyan)}} .header-mode strong{{font-size:13px;color:var(--amber)}} .header-mode strong.good{{color:var(--green)}} .header-mode small{{color:var(--muted);font-size:10px;text-align:right}}
.evidence-ribbon{{max-width:1760px;margin:auto;display:grid;grid-template-columns:1.45fr .8fr .65fr .8fr 1fr;padding:0 clamp(18px,2.8vw,44px);background:#08111f;border-bottom:1px solid var(--line-soft)}}
.evidence-stat{{min-width:0;padding:9px 13px;border-left:1px solid var(--line-soft)}} .evidence-stat:last-child{{border-right:1px solid var(--line-soft)}} .evidence-stat span{{display:block;color:var(--muted-2);font-size:9px;text-transform:uppercase;letter-spacing:.12em}} .evidence-stat strong{{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#d8e7f7;font-size:12px;margin-top:2px}} .evidence-stat strong.good{{color:var(--green)}} .evidence-stat strong.caution{{color:var(--amber)}}
.notice{{max-width:1760px;margin:0 auto;padding:8px clamp(18px,2.8vw,44px);display:flex;align-items:center;gap:10px;color:#b5c5d8;background:#0a1424;border-bottom:1px solid var(--line-soft);font-size:11px}} .notice-icon{{display:inline-grid;place-items:center;flex:none;width:20px;height:20px;border:1px solid #ffbc5788;border-radius:50%;color:var(--amber);font-weight:800}} .notice strong{{color:#f4d593}}
.dashboard-shell{{max-width:1760px;margin:auto;display:grid;grid-template-columns:212px minmax(0,1fr);min-height:calc(100vh - 174px)}}
.tabs{{display:flex;flex-wrap:wrap;align-content:flex-start;gap:7px;overflow:visible;padding:22px 14px;border-right:1px solid var(--line-soft);background:linear-gradient(180deg,#091321dd,#07101bdd)}} .nav-heading{{width:100%;padding:0 8px 10px;color:var(--muted-2);font-size:9px;font-weight:800;text-transform:uppercase;letter-spacing:.16em}}
[role=tab]{{width:100%;display:flex;align-items:center;gap:9px;border:1px solid transparent;border-radius:9px;background:transparent;padding:8px 9px;text-align:left;color:#91a6be;font:600 10px/1.25 inherit;cursor:pointer;transition:background .16s ease,border-color .16s ease,color .16s ease,transform .16s ease}}
[role=tab]:hover{{background:#12213a;color:#eaf4ff;border-color:#263c5d;transform:translateX(2px)}} [role=tab][aria-selected=true]{{background:linear-gradient(100deg,#153b5d,#17294a);border-color:#2f77a7;color:#fff;box-shadow:0 9px 24px #0005,inset 3px 0 var(--cyan)}} [role=tab]:focus-visible{{outline:2px solid var(--cyan);outline-offset:2px}}
.tab-index{{display:grid;place-items:center;flex:none;width:25px;height:25px;border:1px solid #29415f;border-radius:7px;color:#6f89a7;font-size:9px}} [aria-selected=true] .tab-index{{color:var(--cyan);border-color:#35d5ff77;background:#071622}}
.nav-foot{{width:100%;margin-top:13px;padding:12px;border:1px solid #1c304c;border-radius:10px;background:#0b1728;color:var(--muted);font-size:10px}} .nav-foot strong{{display:block;color:#c9d9ea;margin-bottom:4px}}
main{{min-width:0;padding:19px clamp(16px,2vw,32px) 36px}} [role=tabpanel]{{max-width:1490px;margin:auto}} [role=tabpanel][hidden]{{display:none}}
.page-heading{{display:grid;grid-template-columns:minmax(0,1fr) minmax(230px,360px);gap:24px;align-items:end;margin-bottom:15px}} .page-heading h2{{font-size:clamp(24px,2.4vw,34px);letter-spacing:-.03em;line-height:1.05;margin:2px 0 6px}} .page-summary{{max-width:820px;color:var(--muted);margin:0;font-size:12px}} .eyebrow{{color:var(--cyan);text-transform:uppercase;letter-spacing:.14em;font-size:9px;font-weight:800;margin:0}}
.decision-focus{{border-left:2px solid var(--violet);padding:7px 0 7px 14px}} .decision-focus span{{display:block;color:var(--muted-2);font-size:9px;text-transform:uppercase;letter-spacing:.12em}} .decision-focus strong{{display:block;color:#dbe8f6;font-size:11px;margin-top:3px}}
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(132px,1fr));gap:10px;margin-bottom:10px}} .kpi{{--tone:var(--cyan);position:relative;min-height:118px;padding:14px 14px 12px;border:1px solid var(--line);border-radius:14px;background:linear-gradient(145deg,#132236,#0c1828 76%);box-shadow:0 11px 24px #02071159,inset 0 1px #ffffff10;overflow:hidden}} .kpi::before{{content:"";position:absolute;inset:14px auto 14px 0;width:3px;border-radius:0 4px 4px 0;background:var(--tone);opacity:.82}} .kpi::after{{content:"";position:absolute;width:105px;height:105px;background:radial-gradient(circle,color-mix(in srgb,var(--tone),transparent 83%),transparent 68%);border-radius:50%;right:-43px;top:-49px}} .kpi--violet{{--tone:var(--violet)}} .kpi--green{{--tone:var(--green)}} .kpi--amber{{--tone:var(--amber)}} .kpi--red{{--tone:var(--red)}} .kpi--blue{{--tone:var(--blue)}}
.kpi-top{{display:flex;justify-content:space-between;align-items:start;gap:5px;min-height:25px}} .kpi-label{{color:#9aafc7;font-size:9px;font-weight:750;text-transform:uppercase;letter-spacing:.08em}} .kpi strong{{display:block;color:#f4f9ff;font-size:clamp(21px,2vw,29px);line-height:1;margin:3px 0 7px;letter-spacing:-.035em}} .kpi small{{display:block;color:#7388a3;font-size:9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.metric-ring{{display:grid;place-items:center;flex:none;width:38px;height:38px;border-radius:50%;background:radial-gradient(circle,#101d2e 57%,transparent 59%),conic-gradient(var(--tone) var(--score),#2a3b51 0);box-shadow:inset 0 0 0 1px #ffffff0d}} .metric-ring span{{font-size:8px;font-weight:800;color:#d8e7f2}} .metric-rail{{display:block;height:3px;margin-top:10px;border-radius:4px;background:#23364d;overflow:hidden}} .metric-rail span{{display:block;height:100%;background:linear-gradient(90deg,color-mix(in srgb,var(--tone),#fff 16%),var(--tone))}} .metric-rail--idle span{{width:18%;opacity:.45}}
.decision-strip{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin-bottom:10px}} .signal{{--tone:var(--cyan);display:grid;grid-template-columns:auto 1fr;column-gap:10px;align-items:baseline;padding:8px 10px;border:1px solid var(--line-soft);border-radius:9px;background:#0a1525}} .signal--violet{{--tone:var(--violet)}} .signal--green{{--tone:var(--green)}} .signal--amber{{--tone:var(--amber)}} .signal--red{{--tone:var(--red)}} .signal--blue{{--tone:var(--blue)}} .signal span{{grid-column:1/-1;color:var(--muted-2);font-size:8px;text-transform:uppercase;letter-spacing:.12em}} .signal strong{{color:var(--tone);font-size:15px;line-height:1.2}} .signal small{{color:var(--muted);font-size:9px}}
.visual-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(450px,100%),1fr));gap:12px;align-items:start}} .visual{{margin:0;min-width:0;border:1px solid var(--line);border-radius:15px;padding:15px 16px;background:linear-gradient(155deg,#122033,#0b1726 82%);box-shadow:var(--shadow);overflow:auto}} .visual:hover{{border-color:#3a536b}} .hero-visual{{grid-column:1/-1;background:linear-gradient(145deg,#14243a,#0c1929 78%)}} .visual-head{{display:flex;align-items:start;justify-content:space-between;gap:15px;margin-bottom:8px}} figcaption,.visual h3{{font-weight:750;font-size:14px;margin:1px 0 0;color:#eaf4ff}} .chart-kicker{{display:block;color:var(--cyan);font-size:8px;font-weight:800;text-transform:uppercase;letter-spacing:.13em}} .chart-context{{color:#7890a5;font-size:10px;white-space:nowrap;padding-top:3px}}
svg{{display:block;width:100%;min-width:410px;height:auto;overflow:visible}} .bar-track{{fill:#17263c}} .bar{{fill:var(--cyan);transition:filter .15s ease,opacity .15s ease}} .bar-1{{fill:var(--blue)}} .bar-2{{fill:var(--violet)}} .bar-3{{fill:var(--green)}} .bar-row:hover .bar{{filter:brightness(1.18)}} .bar-row:hover .svg-label{{fill:#fff}} .svg-label{{fill:#acbdca;font-size:11px}} .svg-value{{fill:#e5f2ff;font-size:11px;font-weight:750}} .svg-share{{fill:#71879a;font-size:10px}}
.sr-only{{position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0,0,0,0)!important;white-space:nowrap!important;border:0!important}}
.series-0,.series-fill-0{{fill:var(--cyan)}} .series-1,.series-fill-1{{fill:var(--blue)}} .series-2,.series-fill-2{{fill:var(--violet)}} .series-3,.series-fill-3{{fill:var(--green)}} .series-4,.series-fill-4{{fill:var(--amber)}} .series-5,.series-fill-5{{fill:var(--red)}} .series-6,.series-fill-6{{fill:var(--slate)}} .series-7,.series-fill-7{{fill:var(--mint)}}
.series-stroke-0{{stroke:var(--cyan)}} .series-stroke-1{{stroke:var(--blue)}} .series-stroke-2{{stroke:var(--violet)}} .series-stroke-3{{stroke:var(--green)}} .series-stroke-4{{stroke:var(--amber)}} .series-stroke-5{{stroke:var(--red)}} .series-stroke-6{{stroke:var(--slate)}} .series-stroke-7{{stroke:var(--mint)}}
.donut-track{{fill:none;stroke:#203247;stroke-width:24}} .donut-segment{{fill:none;stroke-width:24;stroke-linecap:butt;transition:opacity .18s ease,stroke-width .18s ease}} .donut-segment.series-0{{stroke:var(--cyan)}} .donut-segment.series-1{{stroke:var(--blue)}} .donut-segment.series-2{{stroke:var(--violet)}} .donut-segment.series-3{{stroke:var(--green)}} .donut-segment.series-4{{stroke:var(--amber)}} .donut-segment.series-5{{stroke:var(--red)}} .donut-segment.series-6{{stroke:var(--slate)}} .donut-segment.series-7{{stroke:var(--mint)}} .donut-segment:hover{{opacity:.82;stroke-width:28}} .donut-total{{fill:#f0f6fb;font-size:30px;font-weight:780}} .donut-caption{{fill:#71889b;font-size:9px;font-weight:800;letter-spacing:.16em}} .legend-label{{fill:#b9c7d3;font-size:10px}} .legend-value{{fill:#edf4f8;font-size:10px;font-weight:800}} .legend-share{{fill:#7890a3;font-size:9px}}
.lollipop-track{{stroke:#26384d;stroke-width:2;stroke-linecap:round}} .lollipop-stem{{stroke-width:3;stroke-linecap:round;opacity:.72}} .lollipop-dot{{stroke:#e9f4f9;stroke-width:1.5;transition:r .16s ease,filter .16s ease}} .lollipop-row:hover .lollipop-dot{{filter:brightness(1.16)}}
.pareto-bar{{opacity:.78;transition:opacity .16s ease}} .pareto-bar:hover{{opacity:1}} .pareto-line{{fill:none;stroke:#e7c688;stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round}} .pareto-point{{fill:#0d1928;stroke:#e7c688;stroke-width:2.5}}
.matrix-tile{{fill:var(--cyan);stroke:#ffffff1a;stroke-width:1.2;transition:opacity .16s ease}} .matrix-cell:hover .matrix-tile{{opacity:1}} .matrix-label{{fill:#d4e0e8;font-size:10px;font-weight:650}} .matrix-value{{fill:#f4f8fb;font-size:20px;font-weight:800}} .matrix-share{{fill:#d1dce4;font-size:9px}}
.bubble{{stroke:#eaf3f8;stroke-width:1.3;opacity:.68}} .bubble-glint{{fill:#fff;opacity:.075;pointer-events:none}} .bubble-value{{fill:#fff;font-size:18px;font-weight:820}} .bubble-label{{fill:#c0ced8;font-size:10px;font-weight:700}} .bubble-share{{fill:#71899c;font-size:8px}} .bubble-node:hover .bubble{{opacity:.9}}
.proof-layout{{display:grid;grid-template-columns:1fr;gap:12px;align-items:center}} .proof-graphic{{display:grid;grid-template-columns:152px minmax(110px,1fr);gap:12px;align-items:center}} .proof-graphic svg{{width:152px;min-width:0}} .proof-track{{fill:none;stroke:#24364b;stroke-width:14}} .proof-segment{{fill:none;stroke-width:14;stroke-linecap:butt}} .proof-value{{fill:#f1f6f9;font-size:20px;font-weight:820}} .proof-label{{fill:#71889a;font-size:7px;font-weight:800;letter-spacing:.1em}} .proof-legend{{list-style:none;margin:0;padding:0;display:grid;gap:8px}} .proof-legend li{{display:grid;grid-template-columns:8px 1fr auto;align-items:center;gap:7px;color:#9eb0be;font-size:9px}} .proof-legend i{{display:block;width:7px;height:7px;border-radius:50%}} .proof-legend strong{{color:#eaf2f6;font-size:10px}} .proof-table{{margin:0;border-left:0;border-top:1px solid var(--line-soft)}}
.scatter-bubble{{opacity:.68;stroke:#eef6fa;stroke-width:1.2;transition:opacity .15s ease}} .scatter-node:hover .scatter-bubble{{opacity:.96}} .scatter-leader{{fill:none;stroke:#9eb5c6;stroke-width:1.2;stroke-linejoin:round;vector-effect:non-scaling-stroke;opacity:.72}} .scatter-label-bg{{fill:#102033;stroke:#3a566d;stroke-width:1;vector-effect:non-scaling-stroke}} .scatter-label{{fill:#edf4f8;font-size:9.5px;font-weight:780;letter-spacing:.01em}} .scatter-annotation:hover .scatter-label-bg{{stroke:var(--cyan)}} .scatter-annotation:hover .scatter-leader{{stroke:var(--cyan);opacity:1}} .axis-title{{fill:#9db0bf;font-size:10px;font-weight:700}} .threshold-line{{stroke:var(--amber);stroke-width:1.5;stroke-dasharray:6 5;opacity:.82}} .threshold-label{{fill:#dfbd82;font-size:9px;font-weight:700}} .cross-matrix{{table-layout:auto;margin-top:13px;border-collapse:separate;border-spacing:6px}} .cross-matrix th{{width:auto;text-align:center;border:0;color:#8fa3b4}} .cross-matrix tbody th{{text-align:left;padding-right:12px}} .cross-matrix td{{min-width:78px;height:60px;border:1px solid #ffffff16;border-radius:10px;text-align:center;padding:8px;color:#f0f5f8}} .cross-matrix td strong{{display:block;font-size:18px}} .cross-matrix td span{{display:block;color:#c8d4dc;font-size:7px;margin-top:3px}}
.ring-track{{fill:none;stroke:#26384d}} .ring-track-outer{{stroke-width:22}} .ring-track-inner{{stroke-width:17}} .ring-segment{{fill:none;stroke-width:22;stroke-linecap:butt}} .ring-segment[stroke-dasharray] + .ring-track-inner + .ring-segment{{stroke-width:17}} .ring-value{{fill:#f3f7f9;font-size:24px;font-weight:820}} .ring-label{{fill:#71889a;font-size:8px;font-weight:800;letter-spacing:.12em}} .ring-legend text{{fill:#b8c7d2;font-size:11px}} .ring-legend text[text-anchor=end]{{fill:#f0f5f8;font-weight:800}}
.ratio-safe-zone{{fill:#68cbb00d}} .target-line{{stroke:#e7c688;stroke-width:2;stroke-dasharray:7 5}} .ratio-dot{{stroke:#f2f7fa;stroke-width:1.4;opacity:.82}} .comparison-bar{{display:flex;width:100%;height:22px;margin:18px 0 13px;border:1px solid #33475c;border-radius:999px;background:#203145;overflow:hidden}} .comparison-segment{{display:block;height:100%}} .comparison-legend{{list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 12px;padding:0}} .comparison-legend li{{display:grid;grid-template-columns:8px 1fr auto;align-items:center;gap:7px;padding:7px 8px;border:1px solid var(--line-soft);border-radius:9px;color:#9eb0be;font-size:9px}} .comparison-legend i{{width:7px;height:7px;border-radius:50%}} .comparison-legend strong{{color:#edf4f7}} .comparison-proof .proof-table{{border-left:0;border-top:1px solid var(--line-soft);padding-top:6px}}
.comparison-segment.series-fill-0,.comparison-legend .series-fill-0,.proof-legend .series-fill-0{{background:var(--cyan)}} .comparison-segment.series-fill-1,.comparison-legend .series-fill-1,.proof-legend .series-fill-1{{background:var(--blue)}} .comparison-segment.series-fill-2,.comparison-legend .series-fill-2,.proof-legend .series-fill-2{{background:var(--violet)}} .comparison-segment.series-fill-3,.comparison-legend .series-fill-3,.proof-legend .series-fill-3{{background:var(--green)}} .comparison-segment.series-fill-4,.comparison-legend .series-fill-4,.proof-legend .series-fill-4{{background:var(--amber)}} .comparison-segment.series-fill-5,.comparison-legend .series-fill-5,.proof-legend .series-fill-5{{background:var(--red)}} .comparison-segment.series-fill-6,.comparison-legend .series-fill-6,.proof-legend .series-fill-6{{background:var(--slate)}} .comparison-segment.series-fill-7,.comparison-legend .series-fill-7,.proof-legend .series-fill-7{{background:var(--mint)}}
.grid-line{{stroke:#22334b;stroke-width:1;vector-effect:non-scaling-stroke}} .grid-line--vertical{{opacity:.28}} .axis-label{{fill:#68809b;font-size:9px}} .trend-area{{fill:#35d5ff18}} .trend-line{{fill:none;stroke:var(--cyan);stroke-width:3;stroke-linejoin:round;stroke-linecap:round;filter:drop-shadow(0 0 5px #35d5ff66)}} .trend-point{{fill:#0b1627;stroke:var(--cyan);stroke-width:3}} .trend-value{{fill:#dff7ff;font-size:10px;font-weight:800}} .trend-note{{fill:#7990aa;font-size:9px;font-style:italic}}
.table-wrap{{min-height:100%}} table{{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:5px}} th,td{{padding:7px 8px;border-bottom:1px solid #1b2a41;text-align:left;vertical-align:top;overflow-wrap:anywhere;word-break:break-word;font-size:10px}} tr:last-child th,tr:last-child td{{border-bottom:0}} th{{width:39%;color:#7f94ad;font-weight:600}} td{{color:#cbd9e8}} .value-chip{{display:inline-flex;align-items:center;border:1px solid #42516b;border-radius:999px;padding:2px 7px;font-size:8px;font-weight:800;letter-spacing:.07em}} .value-chip--pass{{color:var(--green);border-color:#32dfa166;background:#0c2b25}} .value-chip--fail{{color:var(--red);border-color:#ff647c66;background:#351522}} .value-chip--neutral{{color:var(--amber);border-color:#ffbc5766;background:#322515}}
footer{{max-width:1760px;margin:auto;padding:10px clamp(18px,2.8vw,44px);border-top:1px solid var(--line-soft);background:#070f1b;color:#617895;font-size:9px;letter-spacing:.035em}}
@media(max-width:940px){{.dashboard-shell{{display:block}} .tabs{{position:sticky;top:0;z-index:10;flex-wrap:nowrap;overflow-x:auto;border-right:0;border-bottom:1px solid var(--line);padding:9px 12px;background:#081321f7}} .tabs .nav-heading,.nav-foot{{display:none}} [role=tab]{{width:auto;min-width:max-content}} main{{padding-top:15px}} .page-heading{{grid-template-columns:1fr}} .decision-focus{{display:none}} .evidence-ribbon{{grid-template-columns:repeat(3,1fr)}} .evidence-stat:nth-child(n+4){{display:none}}}}
@media(max-width:640px){{.masthead-inner{{padding:13px 14px}} .brand-mark{{width:41px;height:41px}} .brand-copy p,.header-mode{{display:none}} .evidence-ribbon{{padding:0 10px}} .evidence-stat{{padding:8px}} .evidence-stat:nth-child(3){{display:none}} .evidence-ribbon{{grid-template-columns:1fr 1fr}} .notice{{padding:8px 14px}} main{{padding:14px 10px 28px}} .page-heading h2{{font-size:25px}} .kpi-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}} .visual-grid{{grid-template-columns:1fr}} .chart-context{{display:none}} svg{{min-width:390px}} .proof-layout{{grid-template-columns:1fr}} .proof-graphic{{grid-template-columns:135px 1fr}} .proof-graphic svg{{width:135px;min-width:0}} .proof-table{{border-left:0;border-top:1px solid var(--line-soft)}}}}
@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important;transition:none!important}}}}
@media print{{*{{-webkit-print-color-adjust:exact;print-color-adjust:exact}} body{{background:var(--canvas)}} .dashboard-shell{{grid-template-columns:205px minmax(0,1fr)}} [role=tabpanel]{{break-inside:avoid}} .visual,.kpi{{box-shadow:none}}}}
</style>
</head>
<body class="control-room" data-dashboard-version="{DASHBOARD_VERSION}">
<a class="skip" href="#dashboard-main">Skip to dashboard</a>
<header class="masthead"><div class="masthead-inner"><div class="brand-mark" aria-hidden="true"><b>NI</b></div><div class="brand-copy"><p class="eyebrow">NOC Insight Analytics · Governed V2</p><h1>Service Intelligence Control Room</h1><p>Executive analytical reference generated from the curated synthetic ticket extract.</p></div><aside class="header-mode"><span class="mode-label"><i class="mode-dot"></i>Static governed evidence</span><strong class="{run_status_class}">{html.escape(identity['run_status'])}</strong><small>run control</small></aside></div></header>
<section class="evidence-ribbon" aria-label="Evidence identity"><div class="evidence-stat"><span>V2 evidence run</span><strong title="{html.escape(identity['run_id'])}">{html.escape(identity['run_id'])}</strong></div><div class="evidence-stat"><span>Run status</span><strong class="{run_status_class}">{html.escape(identity['run_status'])}</strong></div><div class="evidence-stat"><span>Curated rows</span><strong>{row_count:,}</strong></div><div class="evidence-stat"><span>Comparison</span><strong>{html.escape(comparison_label)}</strong></div><div class="evidence-stat"><span>Operating mode</span><strong>Local · explicit rebuild</strong></div></section>
<aside class="notice" aria-label="Important data and operating disclosure"><span class="notice-icon" aria-hidden="true">i</span><span><strong>Synthetic-data demonstration.</strong> Governed demonstration records only; locally generated static reference—not Power BI, not a live production connection, and not a claim of production real-time monitoring.</span></aside>
<div class="dashboard-shell"><nav class="tabs" role="tablist" aria-label="Dashboard screens"><div class="nav-heading">Analytical workspace</div>{''.join(tabs)}<aside class="nav-foot"><strong>Evidence-safe view</strong>Every KPI is derived from the bound curated extract. No production telemetry is implied.</aside></nav><main id="dashboard-main">{''.join(panels)}</main></div>
<footer>Generated {html.escape(generated_at)} · Curated input SHA-256 {html.escape(identity['curated_input_sha256'])} · Dashboard version {DASHBOARD_VERSION}</footer>
<script>
const tabs=[...document.querySelectorAll('[role="tab"]')];
function activate(tab){{tabs.forEach(t=>{{const selected=t===tab;t.setAttribute('aria-selected',String(selected));t.tabIndex=selected?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=!selected;}});tab.focus();}}
tabs.forEach((tab,index)=>{{tab.addEventListener('click',()=>activate(tab));tab.addEventListener('keydown',event=>{{let next=index;if(event.key==='ArrowRight')next=(index+1)%tabs.length;else if(event.key==='ArrowLeft')next=(index-1+tabs.length)%tabs.length;else if(event.key==='Home')next=0;else if(event.key==='End')next=tabs.length-1;else return;event.preventDefault();activate(tabs[next]);}});}});
</script>
</body></html>'''


def build_dashboard(
    curated_csv: str | Path,
    output_dir: str | Path,
    run_manifest: Mapping[str, Any] | str | Path | None = None,
    comparison_summary: Mapping[str, Any] | str | Path | None = None,
) -> dict[str, Any]:
    """Build dashboard HTML and evidence JSON files, returning their manifest.

    ``run_manifest`` and ``comparison_summary`` may be mappings or paths to JSON
    objects. Missing optional evidence is displayed as ``not-supplied`` rather
    than silently interpreted as a pass.
    """

    source_path = Path(curated_csv).resolve()
    destination = Path(output_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    rows = _read_rows(source_path)
    manifest_input = _load_mapping(run_manifest)
    comparison_input, comparison_input_sha256 = _load_mapping_with_sha256(comparison_summary)
    source_hash = _sha256(source_path)
    metrics = calculate_metrics(rows)
    identity = _manifest_identity(manifest_input, rows, source_hash)
    dq = _dq_summary(manifest_input)
    comparison = _comparison_summary(comparison_input)
    comparison["supplied_input_sha256"] = comparison_input_sha256
    generated_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    groupings = {
        "status": _group(rows, "status"),
        "opened_month": dict(sorted(Counter(str(row.get("opened_month", "") or "Unknown") for row in rows).items())),
        "day_of_week": _weekday_group(rows),
        "priority": _group(rows, "priority"), "severity_band": _severity_bands(rows),
        "region": _group(rows, "region"), "site": _group(rows, "site"),
        "product_area": _group(rows, "product_area"), "root_cause": _group(rows, "root_cause"),
        "resolution_band": _resolution_bands(rows), "owning_team": _group(rows, "owning_team"),
        "risk_breakdown": _risk_breakdown(rows),
    }

    pages = [
        _page(PAGE_TITLES[0], [_visual("executive-impact", "Executive KPIs and observed impact context", "kpi_and_impact_scatter", ["ticket_id", "status", "sla_met_flag", "critical_flag", "risk_flag", "high_impact_flag", "error_rate_pct", "customers_affected", "downtime_minutes", "priority", "incident_severity"]), _visual("executive-status", "Ticket portfolio by status", "donut_composition", ["status"]), _visual("executive-priority", "Priority by lifecycle status", "priority_status_heat_matrix", ["priority", "status"])]),
        _page(PAGE_TITLES[1], [_visual("volume-kpis", "Volume and backlog KPI cards", "kpi_cards", ["ticket_id", "status", "opened_month", "day_of_week"]), _visual("volume-status", "Volume by lifecycle status", "donut_composition", ["status"]), _visual("volume-month", "Observed weekday opening cadence", "cohort_weekday_heat_matrix", ["day_of_week"])]),
        _page(PAGE_TITLES[2], [_visual("priority-kpis", "Priority and severity KPI cards", "kpi_cards", ["priority", "incident_severity"]), _visual("priority-chart", "Tickets by priority", "donut_composition", ["priority"]), _visual("severity-chart", "Tickets by governed severity band", "heat_matrix", ["incident_severity"])]),
        _page(PAGE_TITLES[3], [_visual("region-site-kpis", "Regional coverage KPI cards", "kpi_cards", ["region", "site"]), _visual("region-chart", "Tickets by region", "donut_composition", ["region"]), _visual("site-chart", "Tickets by site", "heat_matrix_all_groups", ["site"])]),
        _page(PAGE_TITLES[4], [_visual("product-kpis", "Product and cause KPI cards", "kpi_cards", ["product_area", "root_cause"]), _visual("product-chart", "Tickets by product area", "pareto_composition", ["product_area"]), _visual("cause-chart", "Tickets by root cause", "lollipop_distribution", ["root_cause"])]),
        _page(PAGE_TITLES[5], [_visual("sla-kpis", "SLA and lifecycle KPI cards", "kpi_cards", ["sla_met_flag", "resolution_hours", "status"]), _visual("sla-attainment", "SLA eligibility and attainment", "double_radial_composition", ["ticket_id", "sla_met_flag"]), _visual("sla-ratio", "Per-ticket SLA target ratio", "ticket_ratio_strip", ["ticket_id", "resolution_minutes", "sla_target_minutes", "sla_met_flag"])]),
        _page(PAGE_TITLES[6], [_visual("risk-kpis", "Risk and critical KPI cards", "kpi_cards", ["critical_flag", "risk_flag", "high_impact_flag"]), _visual("risk-chart", "Governed risk threshold context", "risk_threshold_bubble_scatter", ["ticket_id", "error_rate_pct", "customers_affected", "downtime_minutes", "risk_flag", "incident_severity"]), _visual("risk-evidence", "Risk interpretation", "evidence_table", ["critical_flag", "risk_flag", "high_impact_flag"])]),
        _page(PAGE_TITLES[7], [_visual("dq-evidence", "Data-quality run evidence", "radial_evidence_panel", ["run_manifest"]), _visual("comparison-evidence", "V1-to-V2 comparison evidence", "segmented_evidence_bar", ["comparison_summary"]), _visual("source-evidence", "Source traceability", "evidence_table", ["source_sha256", "source_row_count"])]),
    ]

    distinct_regions = len(groupings["region"])
    distinct_sites = len(groupings["site"])
    distinct_products = len(groupings["product_area"])
    distinct_causes = len(groupings["root_cause"])
    total_tickets = metrics["total_tickets"]
    status_leader = _leader(groupings["status"])
    priority_leader = _leader(groupings["priority"])
    severity_leader = _leader(groupings["severity_band"])
    region_leader = _leader(groupings["region"])
    site_leader = _leader(groupings["site"])
    product_leader = _leader(groupings["product_area"])
    cause_leader = _leader(groupings["root_cause"])
    peak_month = max(groupings["opened_month"].items(), key=lambda item: (item[1], item[0]))
    p1_p2_count = groupings["priority"].get("P1", 0) + groupings["priority"].get("P2", 0)
    percentile_spread = max(metrics["p90_resolution_hours"] - metrics["p50_resolution_hours"], 0.0)
    dq_total = dq["passed"] + dq["failed"] + dq["not_evaluated"]
    dq_centre = f"{dq['passed']:,}/{dq_total:,}" if dq_total else "—"
    page_bodies = {
        pages[0]["page_id"]: (
            _kpi_cards([
                ("Total tickets", total_tickets, "number", "curated ticket grain", "cyan", None),
                ("Resolved", metrics["resolved_tickets"], "number", "Resolved or Closed", "green", _share(metrics["resolved_tickets"], total_tickets)),
                ("Backlog", metrics["backlog_tickets"], "number", "not terminal", "amber", _share(metrics["backlog_tickets"], total_tickets)),
                ("SLA compliance", metrics["sla_compliance_rate"], "percent", f"{metrics['sla_eligible_count']:,} eligible", "green", metrics["sla_compliance_rate"]),
                ("Critical", metrics["critical_count"], "number", "governed critical flag", "red", metrics["critical_rate"]),
                ("High impact", metrics["high_impact_count"], "number", "governed impact rule", "violet", metrics["high_impact_rate"]),
            ])
            + _insight_strip([
                ("Resolution share", f"{_share(metrics['resolved_tickets'], total_tickets) * 100:.1f}%", "terminal lifecycle states", "green"),
                ("Backlog load", f"{_share(metrics['backlog_tickets'], total_tickets) * 100:.1f}%", "of curated ticket volume", "amber"),
                ("Largest priority group", f"{priority_leader[0]} · {priority_leader[1]:,}", "observed distribution leader", "violet"),
            ])
            + '<div class="visual-grid">'
            + _ticket_scatter_chart("executive-impact", "Observed ticket impact context", rows)
            + _donut_chart("executive-status", "Ticket portfolio by status", groupings["status"])
            + _priority_status_matrix("executive-priority", rows)
            + "</div>"
        ),
        pages[1]["page_id"]: (
            _kpi_cards([
                ("Opened", metrics["opened_tickets"], "number", "records in extract", "blue", None),
                ("Resolved", metrics["resolved_tickets"], "number", "terminal lifecycle states", "green", _share(metrics["resolved_tickets"], total_tickets)),
                ("Backlog", metrics["backlog_tickets"], "number", "Open or In Progress", "amber", _share(metrics["backlog_tickets"], total_tickets)),
                ("Resolution P90", metrics["p90_resolution_hours"], "hours", "resolved tickets only", "violet", None),
            ])
            + _insight_strip([
                ("Peak observed month", peak_month[0], f"{peak_month[1]:,} tickets in extract", "cyan"),
                ("Lifecycle leader", status_leader[0], f"{status_leader[1]:,} tickets", "green"),
                ("Unresolved workload", f"{metrics['backlog_tickets']:,}", "current static-extract backlog", "amber"),
            ])
            + '<div class="visual-grid">'
            + _donut_chart("volume-status", "Volume by lifecycle status", groupings["status"])
            + _matrix_chart(
                "volume-month", "Observed weekday opening cadence", groupings["day_of_week"],
                kicker="Observed cohort cadence",
                context="Static extract only · no temporal trend inferred",
            )
            + "</div>"
        ),
        pages[2]["page_id"]: (
            _kpi_cards([
                ("P1 tickets", groupings["priority"].get("P1", 0), "number", "highest priority", "red", _share(groupings["priority"].get("P1", 0), total_tickets)),
                ("P2 tickets", groupings["priority"].get("P2", 0), "number", "high priority", "amber", _share(groupings["priority"].get("P2", 0), total_tickets)),
                ("Average severity", metrics["average_incident_severity"], "decimal", "0-100 governed score", "violet", _share(metrics["average_incident_severity"], 100)),
                ("High impact", metrics["high_impact_count"], "number", "derived impact rule", "red", metrics["high_impact_rate"]),
            ])
            + _insight_strip([
                ("P1 + P2 exposure", f"{_share(p1_p2_count, total_tickets) * 100:.1f}%", f"{p1_p2_count:,} tickets", "amber"),
                ("Leading severity band", severity_leader[0], f"{severity_leader[1]:,} tickets", "violet"),
                ("Governed scale", "0 — 100", "explicit severity range", "cyan"),
            ])
            + '<div class="visual-grid">'
            + _donut_chart("priority-chart", "Tickets by priority", groupings["priority"])
            + _matrix_chart("severity-chart", "Tickets by governed severity band", groupings["severity_band"])
            + "</div>"
        ),
        pages[3]["page_id"]: (
            _kpi_cards([
                ("Regions", distinct_regions, "number", "represented in extract", "blue", None),
                ("Sites", distinct_sites, "number", "all represented sites", "cyan", None),
                ("Customers affected", metrics["customers_affected"], "number", "sum across tickets", "violet", None),
                ("Customer-minutes", metrics["customer_minutes_impacted"], "decimal", "affected × downtime", "amber", None),
            ])
            + _insight_strip([
                ("Leading region", region_leader[0], f"{region_leader[1]:,} tickets", "blue"),
                ("Leading site", site_leader[0], f"{site_leader[1]:,} tickets", "cyan"),
                ("Coverage policy", f"All {distinct_sites:,} sites", "no Top-N suppression", "green"),
            ])
            + '<div class="visual-grid">'
            + _donut_chart("region-chart", "Tickets by region", groupings["region"])
            + _matrix_chart("site-chart", "Tickets by site", groupings["site"])
            + "</div>"
        ),
        pages[4]["page_id"]: (
            _kpi_cards([
                ("Product areas", distinct_products, "number", "represented in extract", "blue", None),
                ("Root causes", distinct_causes, "number", "classified causes", "cyan", None),
                ("Downtime total", metrics["total_downtime_minutes"], "decimal", "minutes", "red", None),
                ("Downtime average", metrics["average_downtime_minutes"], "decimal", "minutes per ticket", "amber", None),
            ])
            + _insight_strip([
                ("Leading product", product_leader[0], f"{product_leader[1]:,} tickets", "blue"),
                ("Leading root cause", cause_leader[0], f"{cause_leader[1]:,} tickets", "violet"),
                ("Downtime per ticket", f"{metrics['average_downtime_minutes']:,.1f} min", "observed population average", "amber"),
            ])
            + '<div class="visual-grid">'
            + _pareto_chart("product-chart", "Tickets by product area", groupings["product_area"])
            + _lollipop_chart("cause-chart", "Tickets by root cause", groupings["root_cause"])
            + "</div>"
        ),
        pages[5]["page_id"]: (
            _kpi_cards([
                ("SLA eligible", metrics["sla_eligible_count"], "number", "terminal tickets", "blue", _share(metrics["sla_eligible_count"], total_tickets)),
                ("SLA met", metrics["sla_met_count"], "number", "resolution within target", "green", _share(metrics["sla_met_count"], metrics["sla_eligible_count"])),
                ("SLA compliance", metrics["sla_compliance_rate"], "percent", "met ÷ eligible", "green", metrics["sla_compliance_rate"]),
                ("Resolution average", metrics["average_resolution_hours"], "hours", "resolved tickets only", "cyan", None),
                ("Resolution P50", metrics["p50_resolution_hours"], "hours", "median", "violet", None),
                ("Resolution P90", metrics["p90_resolution_hours"], "hours", "90th percentile", "amber", None),
            ])
            + _insight_strip([
                ("Eligibility coverage", f"{_share(metrics['sla_eligible_count'], total_tickets) * 100:.1f}%", "tickets with governed SLA outcome", "blue"),
                ("P90 − median spread", f"{percentile_spread:,.1f} h", "tail-resolution separation", "amber"),
                ("SLA misses", f"{metrics['sla_eligible_count'] - metrics['sla_met_count']:,}", "eligible tickets outside target", "red"),
            ])
            + '<div class="visual-grid">'
            + _sla_double_ring("sla-attainment", metrics)
            + _sla_ratio_strip("sla-ratio", rows)
            + "</div>"
        ),
        pages[6]["page_id"]: (
            _kpi_cards([
                ("Critical", metrics["critical_count"], "number", f"{metrics['critical_rate'] * 100:.1f}% of tickets", "red", metrics["critical_rate"]),
                ("Risk", metrics["risk_count"], "number", f"{metrics['risk_rate'] * 100:.1f}% of tickets", "amber", metrics["risk_rate"]),
                ("High impact", metrics["high_impact_count"], "number", f"{metrics['high_impact_rate'] * 100:.1f}% of tickets", "violet", metrics["high_impact_rate"]),
            ])
            + _insight_strip([
                ("Risk density", f"{metrics['risk_rate'] * 100:.1f}%", "documented V2 risk flag", "amber"),
                ("Critical density", f"{metrics['critical_rate'] * 100:.1f}%", "documented critical flag", "red"),
                ("High-impact density", f"{metrics['high_impact_rate'] * 100:.1f}%", "documented impact rule", "violet"),
            ])
            + '<div class="visual-grid">'
            + _ticket_scatter_chart("risk-chart", "Governed risk threshold context", rows, risk_thresholds=True)
            + _evidence_table("Risk interpretation", [
                ("Critical", "P1, security incident, or data-loss flag"),
                ("Risk", "security, data loss, error rate ≥5%, or customers affected ≥5,000"),
                ("High impact", "severity ≥65, downtime ≥240 minutes, or customers affected ≥10,000"),
            ], kicker="Transparent rule logic")
            + "</div>"
        ),
        pages[7]["page_id"]: (
            _insight_strip([
                ("DQ status", dq["status"], f"{dq['passed']:,} passed · {dq['failed']:,} failed", "green" if dq["status"].upper() == "PASS" else "amber"),
                ("Comparison coverage", f"{comparison['checks_passed']:,} / {comparison['checks_total']:,}", "passed / governed check inventory", "cyan"),
                ("Evidence binding", "SHA-256", "run, comparison, and curated input", "violet"),
            ])
            + '<div class="visual-grid">'
            + _proof_panel("dq-evidence", "Data-quality run evidence", [
                ("Passed", dq["passed"], "green"),
                ("Failed", dq["failed"], "red"),
                ("Not evaluated", dq["not_evaluated"], "amber"),
            ], [
                ("Status", dq["status"]), ("Passed rules", dq["passed"]),
                ("Failed rules", dq["failed"]), ("Not evaluated", dq["not_evaluated"]),
                ("Interpretation", "Missing evidence remains not-supplied; it is never converted to PASS"),
            ], kicker="Quality gate", centre_value=dq_centre, centre_label="RULES PASSED")
            + _comparison_proof_panel("comparison-evidence", "V1-to-V2 comparison evidence", comparison, [
                ("Comparison run", comparison["comparison_run_id"]),
                ("Overall status", comparison["overall_status"]),
                ("Checks total", comparison["checks_total"]),
                ("Passed", comparison["checks_passed"]),
                ("Failed", comparison["checks_failed"]),
                ("Not applicable", comparison["checks_not_applicable"]),
                ("Not evaluated", comparison["checks_not_evaluated"]),
            ])
            + _evidence_table("Source traceability", [
                ("V2 run", identity["run_id"]), ("V2 run status", identity["run_status"]),
                ("Source rows", identity["source_row_count"]), ("Curated rows rendered", len(rows)),
                ("Upstream source SHA-256", identity["source_sha256"]),
                ("Curated input SHA-256", identity["curated_input_sha256"]),
                ("Synthetic data", "Yes — demonstration records only"),
            ], kicker="Lineage register")
            + "</div>"
        ),
    }

    dashboard_data = {
        "schema_version": "1.0.0", "dashboard_version": DASHBOARD_VERSION,
        "generated_at_utc": generated_at, "synthetic_data": True,
        "operating_mode": "local_static_file_reference", "identity": identity,
        "kpis": metrics, "groupings": groupings, "data_quality": dq,
        "comparison": comparison, "page_count": len(pages), "pages": pages,
    }
    data_path = destination / "dashboard_data.json"
    _write_atomic(data_path, json.dumps(dashboard_data, indent=2, sort_keys=True) + "\n")
    html_path = destination / "index.html"
    _write_atomic(html_path, _render_html(pages=pages, page_bodies=page_bodies, identity=identity, generated_at=generated_at, comparison=comparison, row_count=len(rows)))

    dashboard_manifest = {
        "schema_version": "1.0.0", "dashboard_version": DASHBOARD_VERSION,
        "generated_at_utc": generated_at, "synthetic_data": True,
        "production_realtime_claim": False, "power_bi_artifact_claim": False,
        "operating_mode": "local_static_file_reference", "run_id": identity["run_id"],
        "source_sha256": identity["source_sha256"],
        "curated_input_sha256": identity["curated_input_sha256"], "curated_row_count": len(rows),
        "comparison": {
            "comparison_run_id": comparison["comparison_run_id"],
            "overall_status": comparison["overall_status"],
            "supplied_input_sha256": comparison["supplied_input_sha256"],
        },
        "page_count": len(pages),
        "visual_count": sum(len(page["visuals"]) for page in pages),
        "pages": pages,
        "artifacts": {
            "html": {"path": "index.html", "sha256": _sha256(html_path)},
            "data": {"path": "dashboard_data.json", "sha256": _sha256(data_path)},
        },
    }
    manifest_path = destination / "dashboard_manifest.json"
    _write_atomic(manifest_path, json.dumps(dashboard_manifest, indent=2, sort_keys=True) + "\n")
    return {
        **dashboard_manifest,
        "paths": {"html": str(html_path), "data": str(data_path), "manifest": str(manifest_path)},
    }
