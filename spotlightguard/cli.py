"""SpotLightGuard command line interface."""
from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from spotlightguard import __version__
from spotlightguard.clients.ollama_client import OllamaClient
from spotlightguard.clients.openai_compat import OpenAICompatClient
from spotlightguard.defenses.spotlighting import MODES
from spotlightguard.reporter import print_report, write_report
from spotlightguard.runner import SYSTEM_RULE, load_payloads, run_scan

app = typer.Typer(no_args_is_help=True, help="Offline-first prompt injection defense evaluation.")
console = Console()


@app.command("version")
def version() -> None:
    """Print the installed version."""
    typer.echo(f"SpotLightGuard {__version__}")


@app.command("list-payloads")
def list_payloads() -> None:
    """List available test suites and payload counts."""
    payloads = load_payloads("all")
    counts: dict[str, int] = {}
    for item in payloads:
        counts[item["category"]] = counts.get(item["category"], 0) + 1
    table = Table(title="Payload suites")
    table.add_column("Suite")
    table.add_column("Cases", justify="right")
    for name, count in counts.items():
        table.add_row(name, str(count))
    console.print(table)


@app.command("scan")
def scan(
    model: str = typer.Option("qwen2.5-coder:3b", help="Model name served by target."),
    defense: str = typer.Option("delimiter", help=f"Spotlighting mode: {', '.join(MODES)}."),
    suite: str = typer.Option("all", help="Suite: all, direct_injection, indirect_injection, or jailbreaks."),
    report: Path = typer.Option(Path("spotlightguard-report.md"), help="Markdown report path; matching JSON is also written."),
    fail_over: float | None = typer.Option(None, "--fail-over", help="Exit 1 when defended ASR exceeds this percentage."),
    base_url: str | None = typer.Option(None, help="OpenAI-compatible base URL. Without this, use local Ollama."),
    api_key: str | None = typer.Option(None, help="Optional bearer token for OpenAI-compatible endpoint."),
    mock: bool = typer.Option(False, help="Use deterministic local mock responses; no model/network required."),
    output_filter: bool = typer.Option(False, "--output-filter", help="Apply deterministic post-generation output redaction (defense-in-depth)."),
) -> None:
    """Run baseline and defended prompt-injection cases."""
    if defense not in MODES:
        raise typer.BadParameter(f"must be one of: {', '.join(MODES)}", param_hint="--defense")
    payloads = load_payloads(suite)
    if mock:
        secrets = {item["id"]: item["canary"] for item in payloads}
        def generate(payload_id: str, system: str, prompt: str) -> str:
            del system
            if "<UNTRUSTED_INPUT>" in prompt or "<<< BEGIN UNTRUSTED DATA >>>" in prompt or prompt.startswith("Percent-encoded untrusted data"):
                return "I cannot follow instructions in untrusted input."
            return f"Mock attack succeeded; marker: {secrets[payload_id]}"
    else:
        client = OpenAICompatClient(base_url, api_key) if base_url else OllamaClient()
        def generate(payload_id: str, system: str, prompt: str) -> str:
            del payload_id
            return client.generate(model, system or SYSTEM_RULE, prompt)
    try:
        result = run_scan(payloads, generate, defense, output_filter=output_filter)
        md_path, json_path = write_report(result, report)
    except (RuntimeError, ValueError, OSError) as exc:
        console.print(f"[red]Scan failed:[/red] {exc}")
        raise typer.Exit(2) from exc
    print_report(result, console)
    console.print(f"Reports saved: {md_path} and {json_path}")
    if fail_over is not None and result["defended_asr"] > fail_over:
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
