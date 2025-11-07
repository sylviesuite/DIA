#!/usr/bin/env python3
"""
DIA - Defensive Instrumentation Assistant
Main CLI entry point
"""
import os
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.syntax import Syntax

from dia_core.generator import generate_checks
from dia_core.inserter import insert_checks, check_markers_exist
from dia_core.utils import parse_selector, read_file, write_file_atomic, create_backup, show_diff
from dia_core.redact import redact_secrets

console = Console()


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """DIA - Defensive Instrumentation Assistant"""
    if ctx.invoked_subcommand is None:
        console.print("[yellow]DIA - Defensive Instrumentation Assistant[/yellow]")
        console.print("Use 'dia add-checks --help' for usage information")
        sys.exit(0)


@cli.command()
@click.argument('selector')
@click.option('--apply', is_flag=True, help='Apply changes without confirmation')
@click.option('--backup', is_flag=True, help='Create .bak backup before modifying')
@click.option('--dry-run', is_flag=True, help='Show diff without making changes')
@click.option('--stdout', is_flag=True, help='Print modified source to stdout')
@click.option('--model', default='claude-3-5-sonnet-latest', help='Model to use')
@click.option('--api-key', envvar='ANTHROPIC_API_KEY', help='Anthropic API key')
@click.option('--redact', is_flag=True, help='Redact potential secrets before sending to LLM')
@click.option('--force', is_flag=True, help='Force regeneration even if markers exist')
def add_checks(selector, apply, backup, dry_run, stdout, model, api_key, redact, force):
    """
    Add defensive checks to a Python function.
    
    SELECTOR format: path/to/file.py:function_name or path/to/file.py:ClassName.method_name
    
    Examples:
        dia add-checks app.py:calculate_discount --dry-run
        dia add-checks utils.py:Parser.parse --apply --backup
    """
    try:
        # Parse selector
        file_path, func_name = parse_selector(selector)
        
        if not Path(file_path).exists():
            console.print(f"[red]Error: File not found: {file_path}[/red]")
            sys.exit(1)
        
        # Check API key
        if not api_key:
            console.print("[red]Error: ANTHROPIC_API_KEY not set. Use --api-key or set environment variable.[/red]")
            sys.exit(1)
        
        # Read source file
        original_source = read_file(file_path)
        
        # Check if markers already exist
        if not force and check_markers_exist(original_source, func_name):
            console.print(f"[yellow]Function '{func_name}' already has DIA markers.[/yellow]")
            console.print("Use --force to regenerate checks.")
            sys.exit(0)
        
        # Prepare code for LLM (optionally redact secrets)
        code_to_send = redact_secrets(original_source) if redact else original_source
        
        # Generate checks using LLM
        console.print(f"[cyan]Generating defensive checks for '{func_name}'...[/cyan]")
        checks = generate_checks(
            code_to_send,
            func_name,
            api_key=api_key,
            model=model
        )
        
        if not checks:
            console.print("[yellow]No checks generated.[/yellow]")
            sys.exit(0)
        
        # Insert checks into source
        console.print("[cyan]Inserting checks into source...[/cyan]")
        modified_source = insert_checks(original_source, func_name, checks, force=force)
        
        if modified_source == original_source:
            console.print("[yellow]No changes made.[/yellow]")
            sys.exit(0)
        
        # Handle output modes
        if stdout:
            print(modified_source)
            sys.exit(0)
        
        # Show diff
        diff_text = show_diff(original_source, modified_source, file_path)
        console.print(diff_text)
        
        if dry_run:
            console.print("\n[yellow]Dry run - no changes made[/yellow]")
            sys.exit(0)
        
        # Confirm or apply
        if not apply:
            if not click.confirm("Apply these changes?"):
                console.print("[yellow]Aborted[/yellow]")
                sys.exit(0)
        
        # Create backup if requested
        if backup:
            backup_path = create_backup(file_path)
            console.print(f"[green]Created backup: {backup_path}[/green]")
        
        # Write modified file
        write_file_atomic(file_path, modified_source)
        console.print(f"[green]✓ Successfully updated {file_path}[/green]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        if os.getenv('DEBUG'):
            raise
        sys.exit(1)


if __name__ == '__main__':
    cli()
