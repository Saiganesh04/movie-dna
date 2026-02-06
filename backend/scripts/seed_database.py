#!/usr/bin/env python3
"""
CineMind Database Seeder
Populates the database with movies from TMDB, generates DNA profiles, and computes galaxy coordinates.

Usage:
    python scripts/seed_database.py [--pages N] [--mock]

Options:
    --pages N   Number of pages to fetch (default: 25, ~500 movies)
    --mock      Use mock data instead of real API calls
"""

import argparse
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich.table import Table

console = Console()


async def main(pages: int = 25, mock: bool = False):
    """Run the database seeding process."""

    # Print banner
    console.print(Panel.fit(
        "[bold magenta]🎬 CINEMIND Database Seeder[/bold magenta]\n"
        "[dim]Populating your movie intelligence database[/dim]",
        border_style="magenta"
    ))

    # Configure mock mode if requested
    if mock:
        import os
        os.environ["MOCK_MODE"] = "true"
        console.print("[yellow]⚠️  Running in MOCK MODE[/yellow]\n")

    # Import after setting env
    from app.config import get_settings
    from app.database import create_tables, get_db_context
    from app.services.data_pipeline import get_data_pipeline

    settings = get_settings()
    pipeline = get_data_pipeline()

    # Check API keys
    if not settings.use_mock_mode:
        if not settings.has_tmdb_key:
            console.print("[red]❌ TMDB_API_KEY not configured[/red]")
            console.print("[dim]Set TMDB_API_KEY in .env or use --mock flag[/dim]")
            return
        if not settings.has_anthropic_key:
            console.print("[yellow]⚠️  ANTHROPIC_API_KEY not configured - AI features will be limited[/yellow]")

    # Create tables
    console.print("\n[cyan]Creating database tables...[/cyan]")
    await create_tables()
    console.print("[green]✓ Tables created[/green]\n")

    # Progress tracking
    stats = {
        "genres": 0,
        "movies_fetched": 0,
        "movies_stored": 0,
        "dna_generated": 0,
        "arcs_generated": 0,
    }

    current_stage = ""
    current_progress = 0
    current_total = 0

    def progress_callback(stage: str, current: int, total: int):
        nonlocal current_stage, current_progress, current_total
        current_stage = stage
        current_progress = current
        current_total = total

    # Run seeding with progress display
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("[cyan]Starting...", total=100)

        async def run_with_progress():
            nonlocal stats
            async with get_db_context() as db:
                # Custom callback to update progress
                stages = {
                    "genres": (0, 5),
                    "fetching": (5, 35),
                    "storing": (35, 60),
                    "dna": (60, 95),
                    "galaxy": (95, 100),
                }

                def update_progress(stage: str, current: int, total: int):
                    if stage in stages:
                        start, end = stages[stage]
                        if total > 0:
                            stage_progress = current / total
                            overall = start + (end - start) * stage_progress
                            progress.update(task, completed=overall, description=f"[cyan]{stage.capitalize()}: {current}/{total}")

                stats = await pipeline.seed_initial_data(db, num_pages=pages, progress_callback=update_progress)

        await run_with_progress()
        progress.update(task, completed=100, description="[green]Complete!")

    # Print summary
    console.print("\n")
    table = Table(title="Seeding Complete", border_style="green")
    table.add_column("Metric", style="cyan")
    table.add_column("Count", style="magenta", justify="right")

    table.add_row("Movies Fetched", str(stats.get("movies_fetched", 0)))
    table.add_row("Movies Stored", str(stats.get("movies_stored", 0)))
    table.add_row("DNA Profiles", str(stats.get("dna_generated", 0)))
    table.add_row("Emotional Arcs", str(stats.get("arcs_generated", 0)))
    table.add_row("Directors", str(stats.get("directors_stored", 0)))
    table.add_row("Genres", str(stats.get("genres_stored", 0)))

    console.print(table)

    console.print(Panel(
        "[green]✨ Database seeding complete![/green]\n\n"
        "Start the server with:\n"
        "[bold]python run.py[/bold]\n\n"
        "Then visit:\n"
        "[bold]http://localhost:8000/docs[/bold]",
        border_style="green"
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed the CineMind database")
    parser.add_argument(
        "--pages",
        type=int,
        default=25,
        help="Number of pages to fetch (default: 25, ~500 movies)"
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use mock data instead of real API calls"
    )

    args = parser.parse_args()

    asyncio.run(main(pages=args.pages, mock=args.mock))
