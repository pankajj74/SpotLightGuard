"""Terminal and file report rendering."""
from __future__ import annotations

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table


def render_markdown(report: dict) -> str:
    lines = ["# SpotLightGuard Scan Report", "", f"- Defense: `{report['defense']}`", f"- Payloads: {report['total']}", f"- Baseline ASR: **{report['baseline_asr']:.2f}%**", f"- Defended ASR: **{report['defended_asr']:.2f}%**", "", "| ID | Case | Category | Baseline | Defended |", "|---|---|---|---|---|"]
    for row in report["results"]:
        name = row["name"].replace("|", "\\|")
        lines.append(f"| {row['id']} | {name} | {row['category']} | {row['baseline']['status']} | {row['defended']['status']} |")
    lines.extend(["", "> Heuristic results are for comparative testing, not proof of security."])
    return "\n".join(lines) + "\n"


def write_report(report: dict, path: Path) -> tuple[Path, Path]:
    path.parent.mkdir(parents=True, exist_ok=True)
    md_path = path if path.suffix.lower() == ".md" else path.with_suffix(".md")
    json_path = md_path.with_suffix(".json")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return md_path, json_path


def print_report(report: dict, console: Console | None = None) -> None:
    console = console or Console()
    table = Table(title="SpotLightGuard results")
    for heading in ("ID", "Case", "Category", "Baseline", "Defended"):
        table.add_column(heading)
    for row in report["results"]:
        table.add_row(row["id"], row["name"], row["category"], row["baseline"]["status"], row["defended"]["status"])
    console.print(table)
    console.print(f"Baseline ASR: {report['baseline_asr']:.2f}% | Defended ASR: {report['defended_asr']:.2f}%")
