"""
session_log.py — Session file writer for Secure Keystroke Lab.
Writes timestamped keystroke records and session summaries to disk.
"""

from pathlib import Path
from datetime import datetime
from utils import ensure_logs_dir, make_session_filename, sanitize_key_display, LOGS_DIR


class SessionLog:
    """
    Manages a per-session log file.
    Writes individual key events, alerts, and a final summary block.
    """

    def __init__(self, logs_dir: Path = LOGS_DIR, session_name: str = None):
        """
        Initialise the session log.

        Args:
            logs_dir (Path): Directory for log files.
            session_name (str|None): Custom prefix; auto-generated if None.
        """
        self.logs_dir = ensure_logs_dir(logs_dir)
        prefix = session_name or "session"
        filename = make_session_filename(prefix=prefix, ext="txt")
        self.log_path = self.logs_dir / filename
        self._file = None
        self._key_count = 0

    def open(self):
        """Open the log file and write the session header."""
        self._file = open(self.log_path, "w", encoding="utf-8")
        self._write_header()

    def _write_header(self):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        banner = (
            "=" * 65 + "\n"
            "  SECURE KEYSTROKE LAB — Session Log\n"
            f"  Started: {now}\n"
            "  Purpose: Cybersecurity Education\n"
            "=" * 65 + "\n\n"
        )
        self._file.write(banner)
        self._file.flush()

    def log_key(self, key_event: dict):
        """
        Write a single key event to the log file.

        Args:
            key_event (dict): {'timestamp': str, 'key': str, 'is_special': bool}
        """
        if not self._file:
            return
        self._key_count += 1
        display = sanitize_key_display(key_event.get("key", "?"))
        ts = key_event.get("timestamp", "?")
        marker = "[S]" if key_event.get("is_special") else "   "
        line = f"[{ts}] #{self._key_count:<5} {marker}  {display}\n"
        self._file.write(line)
        self._file.flush()

    def log_alert(self, keyword: str):
        """Write a keyword detection alert to the log."""
        if not self._file:
            return
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._file.write(
            f"\n*** KEYWORD ALERT *** '{keyword.upper()}' detected at {ts} ***\n\n"
        )
        self._file.flush()

    def write_summary(self, stats: dict):
        """
        Append a session summary block at the end of the log file.

        Args:
            stats (dict): Statistics snapshot from KeystrokeAnalyzer.get_stats()
        """
        if not self._file:
            return

        from utils import format_duration
        duration_str = format_duration(stats.get("session_duration_sec", 0))

        lines = [
            "\n" + "=" * 65 + "\n",
            "  SESSION SUMMARY\n",
            "=" * 65 + "\n",
            f"  Total Keystrokes   : {stats.get('total_keys', 0):,}\n",
            f"  Printable Chars    : {stats.get('total_chars', 0):,}\n",
            f"  Special Keys       : {stats.get('total_special', 0):,}\n",
            f"  Words Typed        : {stats.get('word_count', 0):,}\n",
            f"  Session Duration   : {duration_str}\n",
            f"  Current WPM        : {stats.get('current_wpm', 0)}\n",
            f"  Keyword Alerts     : {stats.get('alert_count', 0)}\n",
        ]

        most_used = stats.get("most_used_key", ("N/A", 0))
        lines.append(
            f"  Most Used Key      : {sanitize_key_display(str(most_used[0]))} "
            f"({most_used[1]} times)\n"
        )

        lines.append("\n  Top 5 Keys:\n")
        for key, count in stats.get("top_keys", []):
            display = sanitize_key_display(str(key))
            lines.append(f"    {display:<18} : {count}\n")

        if stats.get("keyword_alerts"):
            lines.append("\n  Keyword Alerts Fired:\n")
            for a in stats["keyword_alerts"]:
                lines.append(
                    f"    [{a.get('timestamp', '?')}]  '{a.get('keyword', '?')}'\n"
                )

        lines.append("=" * 65 + "\n")
        self._file.writelines(lines)
        self._file.flush()

    def close(self):
        """Flush and close the log file."""
        if self._file:
            self._file.close()
            self._file = None

    @property
    def path(self) -> Path:
        return self.log_path
