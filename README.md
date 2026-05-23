# ⌨ Secure Keystroke Lab
**Educational Keystroke Simulation | Python + pynput + Rich**

> ⚠️ For educational and ethical use only on your own machine in a controlled environment.

---

## 📁 Project Structure

```
secure_keystroke_lab/
├── main.py            # Entry point — CLI, Live dashboard, orchestration
├── keylogger.py       # Keystroke capture engine (pynput-based, threaded)
├── analyzer.py        # Session analytics: WPM, key frequency, alerts
├── session_log.py     # Per-session file writer (timestamped TXT logs)
├── utils.py           # Helpers: banner, formatting, path utilities
├── requirements.txt   # Python dependencies
├── README.md          # This file
└── logs/              # Auto-created: per-session log files
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.10+
- Works on Windows, Linux, macOS

### Step 1 — Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 Running the Tool

```bash
python main.py
```

No administrator privileges required (unlike the packet sniffer).

---

## 🎛 Command-Line Options

| Argument | Description | Example |
|---|---|---|
| `--session NAME` | Custom log prefix | `--session lab_demo` |
| `--no-log` | Disable disk logging | `--no-log` |
| `--log-dir DIR` | Custom log directory | `--log-dir my_logs` |

---

## 💡 Example Commands

```bash
# Run with default settings (logs to logs/)
python main.py

# Custom session name
python main.py --session cybersec_demo

# Disable disk logging (terminal only)
python main.py --no-log

# Save logs to a custom directory
python main.py --log-dir C:\Users\Lab\keystroke_logs
```

---

## 📺 Sample Terminal Output

```
╭────────────────────────────────────────────────────────────────────╮
│  SECURE KEYSTROKE LAB                                               │
│  Educational Keystroke Simulation for Cybersecurity Awareness       │
╰────────────────────────────────────────────────────────────────────╯

⌨ Live Keystroke Feed              📊 Session Analytics
─────────────────────────────────  ────────────────────────────────────
 #     Timestamp       Key  Type   Total Keystrokes:           142
 142   22:15:03.221    e    Char   Printable Chars:            118
 141   22:15:03.119    h    Char   Special Keys:                24
 140   22:15:02.998  [⌫]   Spcl   Words Typed:                 21
 139   22:15:02.771    l    Char   Current WPM:                 34
 138   22:15:02.652    l    Char   Most Used Key:  e (19x)

🚨 Keyword Alerts
⚠ ALERT  22:15:01  Keyword: PASSWORD detected
```

---

## 📖 How Keylogging Works

A keylogger hooks into the operating system's **keyboard event API**. The `pynput` library uses OS-level keyboard hooks (Win32 `SetWindowsHookEx` on Windows, X11 `XRecord` on Linux, Quartz `CGEvent` on macOS) to intercept key press and release events before they reach the application. Each event is timestamped and recorded. This tool makes the entire capture process visible, educational, and completely local.

---

## ⚠ Risks Associated with Keyloggers

1. **Credential theft** — malicious keyloggers capture passwords, PINs
2. **Financial fraud** — banking details captured via keylogging
3. **Privacy invasion** — private conversations logged
4. **Industrial espionage** — intellectual property theft
5. **Identity theft** — personal data aggregation

---

## 🛡 Defensive Measures Against Keyloggers

1. **Virtual keyboards** — on-screen keyboards bypass hardware hooks
2. **Two-factor authentication (2FA)** — mitigates stolen passwords
3. **Password managers with autofill** — avoids typing passwords
4. **Endpoint security software** — detects hook-based keyloggers
5. **OS integrity checks** — detect unauthorized hook installations
6. **Encrypted keyboards** — hardware-level keystroke encryption
7. **Behavior-based AV** — flags unusual process hook activity

---

## ⚖ Ethical Considerations

- Keylogging on any system without explicit consent is **illegal** in most jurisdictions
- Always disclose monitoring to users in workplace/lab settings
- Logs must be protected, encrypted at rest, and deleted when no longer needed
- This tool logs session data only to local disk with no remote transmission
- Educational use only — deploying against any third party is a criminal offence

---

## 🐛 Common Bugs & Fixes

| Problem | Cause | Fix |
|---|---|---|
| `ImportError: pynput` | Not installed | `pip install -r requirements.txt` |
| Keys not registering on Linux | Missing X11 display | Run in a native terminal (not SSH without X11) |
| Display glitches | Narrow terminal | Widen terminal to ≥120 chars |
| `pynput` permission error on macOS | Accessibility access | System Preferences → Security → Accessibility → allow Terminal |
| WPM always 0 | No words typed yet | Type some text; WPM requires at least one space/enter |

---

## 🔮 Future Improvements

1. Tkinter GUI overlay — floating translucent capture status window
2. Heatmap visualization — ASCII keyboard heatmap of key frequency
3. AES-encrypted logs — encrypted log files with password protection
4. Email digest — optional daily summary via SMTP (with consent)
5. Screenshot on keyword detection — educational demonstration
6. Cross-session analytics — compare multiple session log files
7. Plugin system — add custom keyword lists at runtime

---

## 🎓 Viva / Interview Q&A

**Q: What Python library is used for capturing keystrokes?**  
A: `pynput` — it provides cross-platform keyboard and mouse input monitoring using OS-level APIs.

**Q: What is a keyboard hook?**  
A: A callback registered with the OS that intercepts keyboard events at the system level before they are delivered to the target application.

**Q: Why is keystroke logging dangerous?**  
A: Because it captures all input including passwords, credit card numbers, and confidential messages, without the user's knowledge in malicious deployments.

**Q: How does this tool differ from malicious keyloggers?**  
A: No stealth — runs visibly. No persistence — does not survive reboot. No exfiltration — writes only to local disk. No privilege escalation.

**Q: What is 2FA and how does it defend against keyloggers?**  
A: Two-Factor Authentication requires a second proof of identity (OTP, hardware token) beyond the password. Even if a password is captured by a keylogger, the attacker cannot authenticate without the second factor.

**Q: How does the word boundary detection work?**  
A: Characters are accumulated into a buffer. When a word-boundary key (space, enter, tab) is pressed, the buffer is flushed as a completed word, which is then checked against the sensitive keyword list.
