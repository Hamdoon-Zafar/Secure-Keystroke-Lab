"""
utils.py — Utility helpers for Secure Keystroke Lab.
Path management, session naming, formatting helpers, and banner printing.
"""

from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# Default logs directory
LOGS_DIR = Path("logs")

console = Console()


def ensure_logs_dir(logs_dir: Path = LOGS_DIR) -> Path:
    """
    Create the logs directory if it does not exist.

    Args:
        logs_dir (Path): Target directory path.

    Returns:
        Path: The resolved directory path.
    """
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir


def make_session_filename(prefix: str = "session", ext: str = "txt") -> str:
    """
    Generate a timestamped filename for a new session log.

    Args:
        prefix (str): Filename prefix.
        ext (str): File extension without dot.

    Returns:
        str: Filename like 'session_20240101_143052.txt'
    """
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{ext}"


def format_duration(seconds: float) -> str:
    """
    Format a duration in seconds as a human-readable string.

    Examples:
        3725.4 → '1h 02m 05s'
        92.0   → '1m 32s'
        45.0   → '45s'
    """
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}h {m:02d}m {s:02d}s"
    elif m > 0:
        return f"{m}m {s:02d}s"
    return f"{s}s"


def sanitize_key_display(key_name: str) -> str:
    """
    Convert raw key names to clean display names.

    Args:
        key_name (str): Raw key name from pynput.

    Returns:
        str: Readable display name.
    """
    replacements = {
        "space": "[SPACE]",
        "enter": "[ENTER]",
        "backspace": "[⌫]",
        "tab": "[TAB]",
        "shift": "[SHIFT]",
        "ctrl_l": "[CTRL]",
        "ctrl_r": "[CTRL]",
        "alt_l": "[ALT]",
        "alt_r": "[ALT]",
        "cmd": "[WIN]",
        "caps_lock": "[CAPS]",
        "esc": "[ESC]",
        "delete": "[DEL]",
        "up": "[↑]",
        "down": "[↓]",
        "left": "[←]",
        "right": "[→]",
    }
    return replacements.get(key_name.lower(), key_name)


def print_banner():
    """Print the application startup banner to the terminal."""
    console.print(Panel(
        Text.from_markup(
            "[bold cyan]SECURE KEYSTROKE LAB[/bold cyan]\n"
            "[dim]Educational Keystroke Simulation for Cybersecurity Awareness[/dim]\n\n"
            "[yellow]⚠  FOR EDUCATIONAL USE IN A LOCAL CONTROLLED ENVIRONMENT ONLY[/yellow]\n"
            "[dim]No network access · No stealth mode · No persistence · Fully visible[/dim]"
        ),
        border_style="cyan",
        padding=(1, 4),
    ))


def print_ethical_notice():
    """Print an ethical use reminder."""
    console.print(Panel(
        "[bold red]ETHICAL USE NOTICE[/bold red]\n\n"
        "[white]Keystroke logging on any system without explicit consent is illegal\n"
        "and unethical. This tool is ONLY for:\n\n"
        "  • Your own machine, in a controlled lab setting\n"
        "  • Cybersecurity coursework and demonstrations\n"
        "  • Understanding defensive measures against keyloggers\n\n"
        "[dim]By running this tool, you confirm you have full authorisation.[/dim]",
        border_style="red",
        padding=(0, 2),
    ))
    console.print()
