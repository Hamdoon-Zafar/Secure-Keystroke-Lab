"""
main.py — Entry point for Secure Keystroke Lab.
Provides a real-time terminal dashboard showing keystroke analytics.

ETHICAL USE: Run only on your own machine with full awareness.
No network transmission · No stealth · No persistence.
"""

import argparse
import sys
import time
import signal
import threading

from rich.console import Console
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from keylogger import KeystrokeCapture
from analyzer import KeystrokeAnalyzer
from session_log import SessionLog
from utils import (
    print_banner, print_ethical_notice,
    sanitize_key_display, format_duration, LOGS_DIR
)
from pathlib import Path

console = Console()

# ── shared state ──────────────────────────────────────────────────────────────
_key_feed: list[dict] = []          # Rolling display buffer
_FEED_MAX = 30
_lock = threading.Lock()
_analyzer = KeystrokeAnalyzer()
_session_log: SessionLog | None = None
_alert_feed: list[dict] = []        # Recent alerts for display
_running = True


# ── callbacks ─────────────────────────────────────────────────────────────────

def on_key(event: dict):
    """Called per keystroke by KeystrokeCapture."""
    _analyzer.ingest_key(event)
    if _session_log:
        _session_log.log_key(event)
    with _lock:
        _key_feed.append(event)
        if len(_key_feed) > _FEED_MAX:
            _key_feed.pop(0)


def on_word(word: str):
    """Called when a word boundary is detected."""
    _analyzer.ingest_word(word)


def on_alert(keyword: str):
    """Called when a sensitive keyword is typed."""
    _analyzer.ingest_alert(keyword)
    if _session_log:
        _session_log.log_alert(keyword)
    with _lock:
        _alert_feed.append({
            "keyword": keyword,
            "timestamp": time.strftime("%H:%M:%S"),
        })
        if len(_alert_feed) > 20:
            _alert_feed.pop(0)


# ── UI builders ───────────────────────────────────────────────────────────────

def build_key_feed_table(feed: list) -> Table:
    t = Table(
        title="⌨  Live Keystroke Feed",
        box=box.SIMPLE_HEAD,
        expand=True,
        border_style="dim",
        show_lines=False,
    )
    t.add_column("#", justify="right", width=6, style="dim")
    t.add_column("Timestamp", width=22, style="dim")
    t.add_column("Key", width=14)
    t.add_column("Type", width=10)

    for i, evt in enumerate(reversed(feed[-25:]), 1):
        key = sanitize_key_display(evt.get("key", "?"))
        is_special = evt.get("is_special", False)
        key_style = "yellow" if is_special else "bright_white"
        type_label = "[yellow]Special[/yellow]" if is_special else "[green]Char[/green]"
        t.add_row(
            str(len(feed) - i + 1),
            evt.get("timestamp", ""),
            f"[{key_style}]{key}[/{key_style}]",
            type_label,
        )
    return t


def build_stats_panel(stats: dict) -> Panel:
    most_used_key = sanitize_key_display(str(stats.get("most_used_key", ("?", 0))[0]))
    most_used_cnt = stats.get("most_used_key", ("?", 0))[1]

    top_keys_str = ""
    for key, count in stats.get("top_keys", [])[:5]:
        display = sanitize_key_display(str(key))
        bar_len = min(count, 15)
        bar = "█" * bar_len
        top_keys_str += f"  [cyan]{display:<14}[/cyan] [green]{bar}[/green] {count}\n"

    duration_str = format_duration(stats.get("session_duration_sec", 0))

    body = (
        f"[bold]Total Keystrokes :[/bold]  [bright_white]{stats.get('total_keys', 0):>8,}[/bright_white]\n"
        f"[bold]Printable Chars  :[/bold]  [bright_white]{stats.get('total_chars', 0):>8,}[/bright_white]\n"
        f"[bold]Special Keys     :[/bold]  [yellow]{stats.get('total_special', 0):>8,}[/yellow]\n"
        f"[bold]Words Typed      :[/bold]  [bright_white]{stats.get('word_count', 0):>8,}[/bright_white]\n"
        f"[bold]Current WPM      :[/bold]  [bright_white]{stats.get('current_wpm', 0):>8}[/bright_white]\n"
        f"[bold]Session Time     :[/bold]  [bright_white]{duration_str:>8}[/bright_white]\n"
        f"[bold]Keyword Alerts   :[/bold]  [red]{stats.get('alert_count', 0):>8}[/red]\n"
        f"[bold]Most Used Key    :[/bold]  [cyan]{most_used_key}[/cyan] ({most_used_cnt}x)\n"
        f"\n[bold]Top Keys[/bold]\n{top_keys_str}"
    )
    return Panel(body, title="📊 Session Analytics", border_style="green", padding=(0, 1))


def build_alerts_panel(alerts: list) -> Panel:
    if not alerts:
        body = "[dim]No keyword alerts yet.[/dim]"
    else:
        rows = []
        for a in reversed(alerts[-8:]):
            rows.append(
                f"[bold red]⚠ ALERT[/bold red]  [yellow]{a['timestamp']}[/yellow]  "
                f"Keyword: [bright_red]{a['keyword'].upper()}[/bright_red] detected"
            )
        body = "\n".join(rows)
    return Panel(body, title="🚨 Keyword Alerts", border_style="red", padding=(0, 1))


def build_header() -> Panel:
    return Panel(
        Text.from_markup(
            "  [bold cyan]SECURE KEYSTROKE LAB[/bold cyan]  "
            "[dim]| Educational Keystroke Simulation[/dim]"
        ),
        border_style="cyan",
        padding=(0, 1),
    )


def build_footer(log_path: str) -> Text:
    return Text.from_markup(
        f" [bold green]● CAPTURING[/bold green]    "
        f"[dim]Press Ctrl+C to stop   |   Log → {log_path}[/dim]"
    )


# ── main ──────────────────────────────────────────────────────────────────────

def parse_args():
    p = argparse.ArgumentParser(
        description="Secure Keystroke Lab — Educational Keystroke Simulation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES
  python main.py
  python main.py --session mytest
  python main.py --no-log
  python main.py --session demo --log-dir custom_logs
        """,
    )
    p.add_argument("--session", metavar="NAME",
                   help="Custom session name prefix for log files")
    p.add_argument("--no-log", action="store_true",
                   help="Disable logging to disk")
    p.add_argument("--log-dir", metavar="DIR", default="logs",
                   help="Directory for log files (default: logs/)")
    return p.parse_args()


def main():
    global _session_log, _running

    args = parse_args()
    logs_dir = Path(args.log_dir)

    print_banner()
    print_ethical_notice()

    # ── setup session log ────────────────────────────────────────────────
    log_path_str = "(disabled)"
    if not args.no_log:
        _session_log = SessionLog(logs_dir=logs_dir, session_name=args.session)
        _session_log.open()
        log_path_str = str(_session_log.path)
        console.print(f"[green]✔[/green] Session log: [cyan]{log_path_str}[/cyan]")

    # ── start capture engine ─────────────────────────────────────────────
    capture = KeystrokeCapture(
        on_key_callback=on_key,
        on_word_callback=on_word,
        on_alert_callback=on_alert,
    )
    capture.start()
    console.print("[green]✔[/green] Keystroke capture active. Press [bold]Ctrl+C[/bold] to stop.\n")

    # ── stop signal ──────────────────────────────────────────────────────
    def stop_handler(sig, frame):
        global _running
        _running = False

    signal.signal(signal.SIGINT, stop_handler)

    # ── live dashboard loop ───────────────────────────────────────────────
    try:
        with Live(console=console, refresh_per_second=6, screen=True) as live:
            while _running:
                with _lock:
                    feed_snapshot = list(_key_feed)
                    alert_snapshot = list(_alert_feed)

                stats = _analyzer.get_stats()

                layout = Layout()
                layout.split_column(
                    Layout(build_header(), size=3),
                    Layout(name="body"),
                    Layout(build_footer(log_path_str), size=1),
                )
                layout["body"].split_row(
                    Layout(build_key_feed_table(feed_snapshot), ratio=3),
                    Layout(name="sidebar", ratio=2),
                )
                layout["body"]["sidebar"].split_column(
                    Layout(build_stats_panel(stats), ratio=3),
                    Layout(build_alerts_panel(alert_snapshot), ratio=2),
                )
                live.update(layout)
                time.sleep(0.15)

    except Exception:
        pass
    finally:
        capture.stop()
        stats = _analyzer.get_stats()

        if _session_log:
            _session_log.write_summary(stats)
            _session_log.close()

        from utils import format_duration
        console.print()
        console.print(Panel(
            f"[bold]Session Complete[/bold]\n\n"
            f"  Total Keystrokes : [cyan]{stats['total_keys']:,}[/cyan]\n"
            f"  Words Typed      : [cyan]{stats['word_count']:,}[/cyan]\n"
            f"  Session Duration : [cyan]{format_duration(stats['session_duration_sec'])}[/cyan]\n"
            f"  Keyword Alerts   : [red]{stats['alert_count']}[/red]\n"
            + (f"\n  Log saved to: [green]{log_path_str}[/green]" if not args.no_log else ""),
            title="[bold green]✔ Summary[/bold green]",
            border_style="green",
        ))


if __name__ == "__main__":
    main()
