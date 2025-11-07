"""
Utilities module - Helper functions for file operations and diff display
"""
import os
import tempfile
from pathlib import Path
from typing import Tuple
import difflib
from rich.syntax import Syntax
from rich.console import Console


def parse_selector(selector: str) -> Tuple[str, str]:
    """
    Parse a selector string into file path and function name.
    
    Args:
        selector: String like "path/to/file.py:function_name" or "file.py:Class.method"
        
    Returns:
        (file_path, function_name) tuple
        
    Raises:
        ValueError: If selector format is invalid
    """
    if ':' not in selector:
        raise ValueError(
            f"Invalid selector format: {selector}\n"
            "Expected format: path/to/file.py:function_name"
        )
    
    file_path, func_name = selector.rsplit(':', 1)
    
    if not file_path.endswith('.py'):
        raise ValueError(f"File must be a Python file (.py): {file_path}")
    
    if not func_name:
        raise ValueError("Function name cannot be empty")
    
    return file_path, func_name


def read_file(file_path: str) -> str:
    """Read file contents as string"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def write_file_atomic(file_path: str, content: str) -> None:
    """
    Write file atomically using temp file + rename.
    
    Args:
        file_path: Target file path
        content: Content to write
    """
    file_path = Path(file_path)
    
    # Create temp file in same directory
    fd, temp_path = tempfile.mkstemp(
        dir=file_path.parent,
        prefix=f'.{file_path.name}.',
        suffix='.tmp'
    )
    
    try:
        # Write to temp file
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Atomic rename
        os.replace(temp_path, file_path)
    except Exception:
        # Clean up temp file on error
        try:
            os.unlink(temp_path)
        except Exception:
            pass
        raise


def create_backup(file_path: str) -> str:
    """
    Create a backup of the file.
    
    Args:
        file_path: File to backup
        
    Returns:
        Path to backup file
    """
    backup_path = f"{file_path}.bak"
    content = read_file(file_path)
    
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return backup_path


def show_diff(original: str, modified: str, filename: str = "file.py") -> str:
    """
    Generate a unified diff display.
    
    Args:
        original: Original source code
        modified: Modified source code
        filename: Filename for diff header
        
    Returns:
        Formatted diff string
    """
    original_lines = original.splitlines(keepends=True)
    modified_lines = modified.splitlines(keepends=True)
    
    diff = difflib.unified_diff(
        original_lines,
        modified_lines,
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
        lineterm=''
    )
    
    diff_text = ''.join(diff)
    
    # Use Rich to syntax highlight the diff
    console = Console()
    syntax = Syntax(diff_text, "diff", theme="monokai", line_numbers=False)
    
    # Capture the rendered output
    from io import StringIO
    buffer = StringIO()
    temp_console = Console(file=buffer, force_terminal=True)
    temp_console.print(syntax)
    
    return buffer.getvalue()
