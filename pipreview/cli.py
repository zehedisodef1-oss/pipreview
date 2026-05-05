"""CLI commands for pipreview."""

from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.tree import Tree
from rich.columns import Columns
from rich.bar import Bar

from .api import (
    get_package_info,
    get_package_versions,
    get_package_deps,
    search_alternatives,
)

console = Console()


def cmd_check(name: str) -> None:
    """Check a single package's info."""
    with console.status(f"[bold cyan]Fetching info for '{name}'..."):
        info = get_package_info(name)

    table = Table(title=f"📦 {info['name']}", show_header=False, border_style="cyan")
    table.add_column("Field", style="bold cyan", width=16)
    table.add_column("Value")

    table.add_row("Version", f"[bold green]{info['version']}[/bold green]")
    table.add_row("Summary", info["summary"])
    table.add_row("License", info["license"])
    table.add_row("Author", info["author"])
    table.add_row("Python", info["requires_python"] or "Not specified")

    if info["stars"] is not None:
        table.add_row("GitHub Stars", f"⭐ {info['stars']:,}")
    if info["forks"] is not None:
        table.add_row("Forks", f"🔱 {info['forks']:,}")
    if info["open_issues"] is not None:
        table.add_row("Open Issues", f"📋 {info['open_issues']:,}")

    if info["downloads"]:
        dw = info["downloads"].get("last_week", "N/A")
        dm = info["downloads"].get("last_month", "N/A")
        table.add_row("Downloads/week", f"📥 {dw}")
        table.add_row("Downloads/month", f"📥 {dm}")

    table.add_row("Last Update", info["last_upload"])

    if info["github_url"]:
        table.add_row("GitHub", f"[link]{info['github_url']}[/link]")

    console.print(table)
    console.print()

    # Health score
    _print_health(info["health"])


def cmd_compare(names: list[str]) -> None:
    """Compare multiple packages side by side."""
    infos = []
    for name in names:
        with console.status(f"Fetching '{name}'..."):
            infos.append(get_package_info(name))

    headers = ["Metric"] + [i["name"] for i in infos]
    table = Table(title="📊 Package Comparison", show_lines=True)
    for h in headers:
        table.add_column(h, justify="center")

    rows_data = [
        ("Version", [i["version"] for i in infos]),
        ("License", [i["license"] for i in infos]),
        ("Python", [i["requires_python"] or "?" for i in infos]),
        ("Stars", [str(i["stars"]) if i["stars"] is not None else "N/A" for i in infos]),
        ("Open Issues", [str(i["open_issues"]) if i["open_issues"] is not None else "N/A" for i in infos]),
        ("Last Update", [i["last_upload"] for i in infos]),
        ("Deps Count", [str(len(i["dependencies"])) for i in infos]),
        ("Health Score", [f"{i['health']['total']}/100" for i in infos]),
    ]

    for label, values in rows_data:
        table.add_row(label, *values)

    console.print(table)

    # Health bars
    console.print("\n[bold]Health Scores:[/bold]")
    for info in infos:
        score = info["health"]["total"]
        color = "green" if score >= 70 else "yellow" if score >= 40 else "red"
        bar_filled = int(score / 5)
        bar_str = "█" * bar_filled + "░" * (20 - bar_filled)
        console.print(f"  {info['name']:<20} [{color}]{bar_str}[/] {score}/100")


def cmd_deps(name: str) -> None:
    """Show dependency tree."""
    with console.status(f"Fetching dependencies for '{name}'..."):
        deps = get_package_deps(name)

    tree = Tree(f"📦 [bold cyan]{name}[/bold cyan]")

    if not deps:
        tree.add("[dim]No dependencies[/dim]")
    else:
        # Build a simple tree - get sub-deps for first level
        for dep in deps:
            branch = tree.add(f"[green]{dep}[/green]")
            try:
                sub_deps = get_package_deps(dep)
                for sd in sub_deps[:5]:  # Limit to 5
                    branch.add(f"[dim]{sd}[/dim]")
                if len(sub_deps) > 5:
                    branch.add(f"[dim]... and {len(sub_deps) - 5} more[/dim]")
            except Exception:
                branch.add("[dim]?</dim>")

    console.print(tree)
    console.print(f"\nTotal direct dependencies: [bold]{len(deps)}[/bold]")


def cmd_alternatives(name: str) -> None:
    """Find alternative packages."""
    with console.status(f"Finding alternatives for '{name}'..."):
        alts = search_alternatives(name)
        info = get_package_info(name)

    console.print(Panel(f"Alternatives to [bold cyan]{name}[/bold cyan]: {info['summary']}", title="🔍 Alternatives"))

    if not alts:
        console.print("[yellow]No alternatives found via API. Check PyPI search manually.[/yellow]")
        return

    table = Table(show_header=True)
    table.add_column("Package", style="bold cyan")
    table.add_column("Stars", justify="right")
    table.add_column("Latest Version")

    for alt in alts:
        table.add_row(
            alt["name"],
            str(alt.get("stars", "N/A")),
            str(alt.get("latest", "N/A")),
        )

    console.print(table)


def cmd_health(name: str) -> None:
    """Show detailed health score."""
    with console.status(f"Calculating health for '{name}'..."):
        info = get_package_info(name)

    health = info["health"]

    console.print(Panel(
        f"[bold]{name}[/bold] — Overall Health Score",
        title="🏥 Health Report",
    ))

    categories = [
        ("Maintenance", health["maintenance"], 40),
        ("Popularity", health["popularity"], 35),
        ("Security", health["security"], 25),
    ]

    for cat, score, max_score in categories:
        pct = score / max_score
        color = "green" if pct >= 0.7 else "yellow" if pct >= 0.4 else "red"
        bar_filled = int(pct * 20)
        bar_str = "█" * bar_filled + "░" * (20 - bar_filled)
        console.print(f"  {cat:<15} [{color}]{bar_str}[/] [bold]{score}/{max_score}[/bold]")

    total_color = "green" if health["total"] >= 70 else "yellow" if health["total"] >= 40 else "red"
    console.print(f"\n  {'TOTAL':<15} [{total_color}]{'█' * int(health['total'] / 5)}{'░' * (20 - int(health['total'] / 5))}[/] [bold]{health['total']}/100[/bold]")

    # Verdict
    if health["total"] >= 80:
        verdict = "[bold green]✅ Excellent — Production ready[/bold green]"
    elif health["total"] >= 60:
        verdict = "[bold yellow]⚠️  Good — Mostly reliable[/bold yellow]"
    elif health["total"] >= 40:
        verdict = "[bold yellow]⚡ Fair — Use with caution[/bold yellow]"
    else:
        verdict = "[bold red]❌ Risky — Evaluate carefully[/bold red]"

    console.print(f"\n  Verdict: {verdict}")


def cmd_versions(name: str) -> None:
    """List all versions of a package."""
    with console.status(f"Fetching versions for '{name}'..."):
        versions = get_package_versions(name)

    console.print(Panel(f"[bold]{name}[/bold] — {len(versions)} versions found", title="📋 Versions"))

    # Show in columns
    if versions:
        cols = []
        per_col = max(1, len(versions) // 4)
        for i in range(0, len(versions), per_col):
            chunk = versions[i:i + per_col]
            text = Text("\n".join(chunk))
            cols.append(text)

        console.print(Columns(cols, padding=(0, 3)))

        # Highlight latest
        console.print(f"\n[bold green]Latest: {versions[-1]}[/bold green]")
        console.print(f"[dim]Total: {len(versions)} releases[/dim]")
    else:
        console.print("[yellow]No versions found.[/yellow]")


def _print_health(health: dict[str, int]) -> None:
    """Print a compact health summary."""
    score = health["total"]
    color = "green" if score >= 70 else "yellow" if score >= 40 else "red"

    bar_filled = int(score / 5)
    bar_str = "█" * bar_filled + "░" * (20 - bar_filled)

    console.print(f"Health Score: [{color}]{bar_str}[/] [bold]{score}/100[/bold]")
