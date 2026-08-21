# 🤖 Sarthi 2.0 — Personal AI Assistant for Windows

A fully local, offline AI assistant that listens to your voice or text commands and controls your laptop. No API key needed. Powered by Ollama.

---

## ⚡ Quick Setup

### 1. Install Ollama & models

Download Ollama from **https://ollama.com** and install it.

Then open a terminal and pull the models:

```bash
ollama pull llama3   # text brain (~4.7 GB)
ollama pull llava    # screen vision (~4.7 GB)
```

> Ollama auto-starts with Windows — you'll see it in the system tray.
> Do NOT run `ollama serve` manually — it's already running.

---

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

**If PyAudio fails:**
```bash
pip install pyaudio
# or for older Python:
pip install PyAudio-0.2.14 --only-binary=:all:
```

---

### 3. Install Tesseract (for OCR)

Download from: **https://github.com/UB-Mannheim/tesseract/wiki**

Install it (default path is fine). Then open `sarthi.py` and uncomment this line near the top:

```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

---

### 4. Run Sarthi

```bash
python sarthi.py
```

---

## 🗣️ Commands

### 📸 Screen
| Command | What happens |
|---|---|
| `take a screenshot` | Saves PNG to Desktop/Sarthi_Screenshots/ |
| `what's on screen` | llava vision model describes your screen |
| `describe screen` | Same as above |
| `look at screen` | Same as above |
| `extract text from screen` | OCR — reads all visible text, copies to clipboard |
| `visible text` | Same as above |

### 📋 Copy / Paste
| Command | What happens |
|---|---|
| `copy` | Ctrl+C — copies selected text |
| `copy all` | Ctrl+A then Ctrl+C — copies everything |
| `paste` | Ctrl+V at cursor position |

### ⌨️ Typing
| Command | What happens |
|---|---|
| `type hello world` | Literally types `hello world` at cursor |
| `type "your text here"` | Types the quoted text |
| `type the answer to 2+2` | Asks Ollama → types the answer (`4`) |
| `type the result of capital of India` | Asks Ollama → types `New Delhi` |
| `press enter` | Hits Enter key |
| `press tab` | Hits Tab key |
| `press escape` | Hits Escape key |
| `press backspace` | Hits Backspace key |
| `press delete` | Hits Delete key |
| `press f5` | Hits F5 (or any F-key) |

### ⚡ Shortcuts
| Command | What happens |
|---|---|
| `press copy` | Ctrl+C |
| `press paste` | Ctrl+V |
| `press cut` | Ctrl+X |
| `press undo` | Ctrl+Z |
| `press redo` | Ctrl+Y |
| `press save` | Ctrl+S |
| `press find` | Ctrl+F |
| `press select all` | Ctrl+A |
| `press new tab` | Ctrl+T |
| `press close tab` | Ctrl+W |
| `press new window` | Ctrl+N |
| `press switch window` | Alt+Tab |
| `press close window` | Alt+F4 |
| `press minimize` | Win+Down |
| `press maximize` | Win+Up |
| `press desktop` | Win+D |
| `press task manager` | Ctrl+Shift+Esc |
| `press lock` | Win+L |

### 🖱️ Mouse
| Command | What happens |
|---|---|
| `click at 500 300` | Left-clicks at coordinates (500, 300) |
| `right click at 500 300` | Right-clicks at (500, 300) |
| `double click at 800 400` | Double-clicks at (800, 400) |
| `scroll down` | Scrolls down 5 ticks |
| `scroll down 10` | Scrolls down 10 ticks |
| `scroll up` | Scrolls up 5 ticks |

### 🖥️ Apps & System
| Command | What happens |
|---|---|
| `open notepad` | Opens Notepad |
| `open chrome` | Opens Chrome |
| `open vscode` | Opens VS Code |
| `open calculator` | Opens Calculator |
| `open explorer` | Opens File Explorer |
| `open paint` | Opens MS Paint |
| `open word` | Opens Microsoft Word |
| `open excel` | Opens Microsoft Excel |
| `open cmd` | Opens Command Prompt |
| `system info` | Shows CPU, RAM, Disk usage |
| `resolution` | Shows screen size in pixels |

### 🎤 Voice & Meta
| Command | What happens |
|---|---|
| `voice` | Switches to voice input mode |
| `text` | Switches back to text input mode |
| `help` | Shows command guide in terminal |
| `exit` | Quits Sarthi |

---

## 📁 Project Structure

```
SARTHI-2.O/
├── sarthi.py          ← main file
├── requirements.txt   ← Python dependencies
└── README.md          ← this file
```

Screenshots saved to: `C:\Users\<you>\Desktop\Sarthi_Screenshots\`

---

## ⚙️ Config (top of sarthi.py)

```python
OLLAMA_MODEL = "llama3"    # text model
VISION_MODEL = "llava"     # vision model
```

**Swap text model based on your RAM:**
| RAM | Recommended model |
|---|---|
| 8 GB+ | `llama3` (default) |
| 6 GB | `llama3.2` |
| 4 GB | `qwen3:1.7b` or `gemma3:1b` |

---

## 🔧 Troubleshooting

| Problem | Fix |
|---|---|
| `PyAudio` install fails | `pip install pyaudio` (works directly on Python 3.10–3.13) |
| Voice not working | Windows Settings → Privacy → Microphone → allow access |
| `ollama serve` error (port in use) | Ollama is already running — just run `python sarthi.py` |
| OCR gives error | Install Tesseract + uncomment the path line in `sarthi.py` |
| Screen vision not working | Run: `ollama pull llava` |
| llava slow on first use | Normal — model loads in ~10-30s, faster after that |
| TTS not speaking | Run: `pip install pyttsx3` |
| Mouse stops at top-left corner | That's the safety FAILSAFE — move mouse away and retry |
| `type` command answers instead of typing | Use exact phrasing: `type hello` not `type what is hello` |

---

## 💡 Tips

- **Safety:** Move mouse to the **top-left corner** at any time to instantly stop Sarthi from typing or clicking.
- **Voice mode:** Say `voice` to switch, then speak commands naturally. Say `text` to switch back.
- **Type literally vs answer:** `type hello world` → types text. `type the answer to X` → calculates then types.
- **Screen vision** takes 10-30s — Sarthi will say `Sending screen to llava...` so you know it's working.
- **OCR is instant** and works offline — use it instead of vision when you just need to extract text.
