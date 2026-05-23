"""
analyzer.py — Keystroke analytics engine for Secure Keystroke Lab.
Tracks session statistics: key counts, top keys, typing speed, alerts.
"""

from collections import defaultdict, Counter
import threading
import time


class KeystrokeAnalyzer:
    """
    Stateful analytics engine that ingests key events and computes
    session-level statistics including typing speed and key frequency.
    """

    def __init__(self):
        self._lock = threading.Lock()

        # --- Core counters ---
        self.total_keys = 0
        self.total_chars = 0         # Printable characters only
        self.total_special = 0       # Special key presses (enter, ctrl, etc.)
        self.key_frequency: Counter = Counter()
        self.word_count = 0
        self.keyword_alerts: list[dict] = []

        # Typing speed tracking (rolling window for WPM)
        self._word_timestamps: list[float] = []
        self._WPM_WINDOW = 60.0      # Seconds for WPM calculation

        # Session timing
        self._first_key_time: float | None = None
        self._last_key_time: float | None = None

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def ingest_key(self, key_event: dict):
        """
        Ingest a single key event produced by KeystrokeCapture.

        Args:
            key_event (dict): {'timestamp': str, 'key': str, 'is_special': bool}
        """
        now = time.time()
        with self._lock:
            self.total_keys += 1
            key = key_event.get("key", "?")
            is_special = key_event.get("is_special", False)

            if is_special:
                self.total_special += 1
            else:
                self.total_chars += 1

            self.key_frequency[key] += 1

            if self._first_key_time is None:
                self._first_key_time = now
            self._last_key_time = now

    def ingest_word(self, word: str):
        """
        Ingest a completed word for WPM tracking.

        Args:
            word (str): Completed word string.
        """
        now = time.time()
        with self._lock:
            self.word_count += 1
            self._word_timestamps.append(now)
            # Prune timestamps outside the WPM window
            cutoff = now - self._WPM_WINDOW
            self._word_timestamps = [t for t in self._word_timestamps if t >= cutoff]

    def ingest_alert(self, keyword: str):
        """
        Record a keyword alert detection.

        Args:
            keyword (str): The sensitive keyword that was detected.
        """
        import datetime
        with self._lock:
            self.keyword_alerts.append({
                "keyword": keyword,
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })

    def get_stats(self) -> dict:
        """
        Return a snapshot of all current session statistics.

        Returns:
            dict: Analytics snapshot (thread-safe copy).
        """
        with self._lock:
            # Words Per Minute (rolling 60-second window)
            wpm = len(self._word_timestamps)  # words in last 60s ≈ WPM

            # Session duration
            duration = 0.0
            if self._first_key_time and self._last_key_time:
                duration = self._last_key_time - self._first_key_time

            # Top 5 most pressed keys
            top_keys = self.key_frequency.most_common(5)

            # Most used single key
            most_used = top_keys[0] if top_keys else ("N/A", 0)

            return {
                "total_keys": self.total_keys,
                "total_chars": self.total_chars,
                "total_special": self.total_special,
                "word_count": self.word_count,
                "top_keys": top_keys,
                "most_used_key": most_used,
                "current_wpm": wpm,
                "session_duration_sec": round(duration, 1),
                "alert_count": len(self.keyword_alerts),
                "keyword_alerts": list(self.keyword_alerts),
            }

    def reset(self):
        """Reset all counters for a new session."""
        with self._lock:
            self.total_keys = 0
            self.total_chars = 0
            self.total_special = 0
            self.key_frequency.clear()
            self.word_count = 0
            self.keyword_alerts.clear()
            self._word_timestamps.clear()
            self._first_key_time = None
            self._last_key_time = None
