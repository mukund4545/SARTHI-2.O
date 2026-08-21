import os
import re
import json
import time
import base64
import datetime
import subprocess
import platform
import requests
import pyautogui
import pyperclip
import speech_recognition as sr
from PIL import Image
import pytesseract
import psutil
import io
import threading
import pyttsx3

# ── Config ────────────────────────────────────────────────────────────────────
SCREENSHOTS_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "Sarthi_Screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

OLLAMA_CHAT_URL   = "http://localhost:11434/api/chat"
OLLAMA_MODEL      = "llama3"        # for text commands
VISION_MODEL      = "llava"         # for screen understanding (ollama pull llava)

pyautogui.FAILSAFE  = True          # move mouse to top-left corner to abort
pyautogui.PAUSE     = 0.3           # small delay between actions

recognizer = sr.Recognizer()

# ── Text-to-Speech engine ─────────────────────────────────────────────────
# Single engine + queue to avoid "run loop already started" error
import queue as _queue
_tts_queue = _queue.Queue()

def _tts_worker():
    """Background thread that owns the pyttsx3 engine exclusively."""
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)
    engine.setProperty("volume", 1.0)
    while True:
        text = _tts_queue.get()          # blocks until there's something to say
        if text is None:                 # None = shutdown signal
            break
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
        finally:
            _tts_queue.task_done()

_tts_thread = threading.Thread(target=_tts_worker, daemon=True)
_tts_thread.start()

def speak(text: str):
    """Queue text to be spoken — never blocks, never crashes on overlap."""
    clean = re.sub(r'[^\x00-\x7F]+', '', text)   # strip emoji / non-ascii
    clean = clean.strip()
    if clean:
        _tts_queue.put(clean)


# ── Tesseract path (Windows default) ─────────────────────────────────────────
# If OCR fails, set this to your Tesseract install path:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ══════════════════════════════════════════════════════════════════════════════
#  SCREEN VISION
# ══════════════════════════════════════════════════════════════════════════════

def take_screenshot(filename: str | None = None, save: bool = True) -> tuple[str, Image.Image]:
    """Take a screenshot. Returns (filepath, PIL Image)."""
    img = pyautogui.screenshot()
    if save:
        if not filename:
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{ts}.png"
        filepath = os.path.join(SCREENSHOTS_DIR, filename)
        img.save(filepath)
    else:
        filepath = ""
    return filepath, img


def ocr_screen() -> str:
    """Extract all visible text from the screen using OCR (Tesseract)."""
    _, img = take_screenshot(save=False)
    try:
        text = pytesseract.image_to_string(img)
        return text.strip() if text.strip() else "(no readable text found on screen)"
    except Exception as e:
        return f"❌ OCR failed: {e}\n   Make sure Tesseract is installed: https://github.com/UB-Mannheim/tesseract/wiki"


def read_screen_with_vision(question: str = "Describe what you see on the screen.") -> str:
    """Send a screenshot to llava using /api/generate (correct endpoint for vision)."""
    _, img = take_screenshot(save=False)

    # Downscale to 1280px wide max — faster for llava without losing readability
    max_w = 1280
    if img.width > max_w:
        ratio = max_w / img.width
        img = img.resize((max_w, int(img.height * ratio)), Image.LANCZOS)

    # Convert to base64 JPEG (smaller than PNG, llava handles it fine)
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=85)
    b64 = base64.b64encode(buf.getvalue()).decode()

    # llava needs images at TOP LEVEL of payload, using /api/generate not /api/chat
    payload = {
        "model": VISION_MODEL,
        "prompt": question,
        "images": [b64],
        "stream": False,
    }

    try:
        print("👁️  Sending screen to llava... (may take 10-30s)")
        r = requests.post("http://localhost:11434/api/generate", json=payload, timeout=120)
        r.raise_for_status()
        return r.json().get("response", "(no response from llava)")
    except requests.exceptions.ConnectionError:
        return f"❌ Ollama not running, or '{VISION_MODEL}' not pulled.\n   Run: ollama pull {VISION_MODEL}"
    except requests.exceptions.Timeout:
        return "❌ llava timed out — try again."
    except Exception as e:
        return f"❌ Vision error: {e}"


# ══════════════════════════════════════════════════════════════════════════════
#  CLIPBOARD / COPY-PASTE
# ══════════════════════════════════════════════════════════════════════════════

def copy_selected_text() -> str:
    """Simulate Ctrl+C and return whatever is in the clipboard."""
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.4)
    text = pyperclip.paste()
    return text if text else "(clipboard is empty)"


def paste_text(text: str | None = None) -> str:
    """Paste given text (or current clipboard) at cursor position."""
    if text:
        pyperclip.copy(text)
        time.sleep(0.2)
    pyautogui.hotkey("ctrl", "v")
    return f"✅ Pasted: {(text or '(clipboard content)')[:60]}"


def copy_all_text_on_screen() -> str:
    """Select all + copy, return clipboard text."""
    pyautogui.hotkey("ctrl", "a")
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.4)
    text = pyperclip.paste()
    return text if text else "(nothing to copy)"


def set_clipboard(text: str) -> str:
    """Put text into clipboard."""
    pyperclip.copy(text)
    return f"✅ Copied to clipboard: {text[:80]}"


# ══════════════════════════════════════════════════════════════════════════════
#  KEYBOARD & TYPING
# ══════════════════════════════════════════════════════════════════════════════

# Known shortcut aliases
SHORTCUTS = {
    "copy":          ["ctrl", "c"],
    "paste":         ["ctrl", "v"],
    "cut":           ["ctrl", "x"],
    "undo":          ["ctrl", "z"],
    "redo":          ["ctrl", "y"],
    "select all":    ["ctrl", "a"],
    "save":          ["ctrl", "s"],
    "save as":       ["ctrl", "shift", "s"],
    "new tab":       ["ctrl", "t"],
    "close tab":     ["ctrl", "w"],
    "find":          ["ctrl", "f"],
    "new window":    ["ctrl", "n"],
    "switch window": ["alt", "tab"],
    "close window":  ["alt", "f4"],
    "minimize":      ["win", "down"],
    "maximize":      ["win", "up"],
    "desktop":       ["win", "d"],
    "task manager":  ["ctrl", "shift", "esc"],
    "screenshot":    ["win", "shift", "s"],
    "lock":          ["win", "l"],
}


def type_text(text: str, interval: float = 0.04) -> str:
    """Type text at current cursor position with natural speed."""
    time.sleep(0.3)
    pyautogui.typewrite(text, interval=interval)
    return f"✅ Typed: {text[:80]}"


def press_key(key: str) -> str:
    """Press a single key (enter, tab, escape, backspace, delete, etc.)."""
    pyautogui.press(key)
    return f"✅ Pressed: {key}"


def press_shortcut(keys: list[str]) -> str:
    """Press a keyboard shortcut combo."""
    pyautogui.hotkey(*keys)
    return f"✅ Shortcut: {' + '.join(keys)}"


def press_enter() -> str:
    return press_key("enter")


# ══════════════════════════════════════════════════════════════════════════════
#  MOUSE CONTROL
# ══════════════════════════════════════════════════════════════════════════════

def click_position(x: int, y: int, button: str = "left", clicks: int = 1) -> str:
    """Click at screen coordinates."""
    pyautogui.click(x, y, button=button, clicks=clicks)
    return f"✅ {'Double-c' if clicks==2 else 'C'}licked at ({x}, {y})"


def scroll_down(amount: int = 5) -> str:
    pyautogui.scroll(-amount)
    return f"✅ Scrolled down {amount} ticks"


def scroll_up(amount: int = 5) -> str:
    pyautogui.scroll(amount)
    return f"✅ Scrolled up {amount} ticks"


def move_mouse(x: int, y: int) -> str:
    pyautogui.moveTo(x, y, duration=0.3)
    return f"✅ Mouse moved to ({x}, {y})"


def get_screen_size() -> str:
    w, h = pyautogui.size()
    return f"Screen resolution: {w} x {h} px"


# ══════════════════════════════════════════════════════════════════════════════
#  SYSTEM ACTIONS
# ══════════════════════════════════════════════════════════════════════════════

APPS = {
    "notepad":    "notepad.exe",
    "calculator": "calc.exe",
    "paint":      "mspaint.exe",
    "chrome":     "chrome.exe",
    "firefox":    "firefox.exe",
    "explorer":   "explorer.exe",
    "cmd":        "cmd.exe",
    "spotify":    "spotify.exe",
    "vscode":     "code",
    "word":       "winword.exe",
    "excel":      "excel.exe",
    "powerpoint": "powerpnt.exe",
    "task manager": "taskmgr.exe",
}


def open_application(app_name: str) -> str:
    exe = APPS.get(app_name.lower(), app_name)
    try:
        subprocess.Popen(exe, shell=True)
        time.sleep(1)
        return f"✅ Opened {app_name}"
    except Exception as e:
        return f"❌ Could not open {app_name}: {e}"


def get_system_info() -> str:
    cpu  = psutil.cpu_percent(interval=1)
    ram  = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return (
        f"OS: {platform.system()} {platform.release()}\n"
        f"CPU usage : {cpu}%\n"
        f"RAM       : {ram.used // (1024**2)} MB / {ram.total // (1024**2)} MB\n"
        f"Disk      : {disk.used // (1024**3)} GB / {disk.total // (1024**3)} GB"
    )


# ══════════════════════════════════════════════════════════════════════════════
#  COMMAND PARSER
# ══════════════════════════════════════════════════════════════════════════════

def _extract_quoted(text: str) -> str | None:
    """Pull text between quotes."""
    m = re.search(r'["\'](.+?)["\']', text)
    return m.group(1) if m else None


def _extract_coords(text: str) -> tuple[int, int] | None:
    """Extract (x, y) from text like 'click at 500 300' or '(500, 300)'."""
    m = re.search(r'\(?(\d{2,4})[,\s]+(\d{2,4})\)?', text)
    return (int(m.group(1)), int(m.group(2))) if m else None


def parse_and_execute(command: str) -> str | None:
    """
    Try to handle the command locally with a direct action.
    Returns result string, or None to fall through to Ollama.
    """
    cmd = command.lower().strip()

    # ── Screenshot ────────────────────────────────────────────────────
    if "screenshot" in cmd and "send" not in cmd:
        path, _ = take_screenshot()
        return f"📸 Screenshot saved:\n{path}"

    # ── Read / see screen (vision) ────────────────────────────────────
    if any(k in cmd for k in ["what's on screen", "what is on screen",
                               "read screen", "see screen", "look at screen",
                               "describe screen", "what do you see"]):
        print("👁️  Analyzing screen with vision model...")
        return read_screen_with_vision(command)

    # ── OCR: extract text from screen ────────────────────────────────
    if any(k in cmd for k in ["extract text", "ocr", "copy text from screen",
                               "what text", "visible text", "text on screen"]):
        print("🔍 Running OCR on screen...")
        text = ocr_screen()
        pyperclip.copy(text)   # also put it in clipboard
        return f"📋 Text extracted (also copied to clipboard):\n\n{text[:1000]}"

    # ── Copy selected ─────────────────────────────────────────────────
    if cmd in ("copy", "copy selected", "copy it", "copy that"):
        text = copy_selected_text()
        return f"📋 Copied: {text[:200]}"

    # ── Copy all ──────────────────────────────────────────────────────
    if "copy all" in cmd or "select all and copy" in cmd:
        text = copy_all_text_on_screen()
        return f"📋 Copied all: {text[:200]}"

    # ── Paste ─────────────────────────────────────────────────────────
    if cmd in ("paste", "paste it", "paste that"):
        return paste_text()

    # ── Type text ─────────────────────────────────────────────────────
    # IMPORTANT: matched BEFORE Ollama fallback so "type what is 2+2"
    # literally types the text rather than sending it to the LLM.
    if cmd.startswith("type ") or cmd.startswith("write "):
        # Strip the verb, preserve original casing
        raw = re.sub(r'^(type|write)\s+', '', command, flags=re.IGNORECASE).strip()
        # If user quoted it, use the quoted portion
        quoted = _extract_quoted(raw)
        text_to_type = quoted if quoted else raw
        if text_to_type:
            return type_text(text_to_type)

    # ── Type the ANSWER to something (asks Ollama then types result) ───
    if re.match(r'^type (the )?(answer|result) (to|of) .+', cmd):
        question = re.sub(r'^type (the )?(answer|result) (to|of) ', '', cmd).strip()
        print(f"🤔 Getting answer to: {question}")
        answer = ask_ollama_silent(question)
        speak(f"Typing: {answer}")
        return type_text(answer)

    # ── Press Enter ───────────────────────────────────────────────────
    if cmd in ("press enter", "hit enter", "enter"):
        return press_enter()

    # ── Press key ─────────────────────────────────────────────────────
    if cmd.startswith("press "):
        key = cmd.replace("press ", "").strip()
        if key in ("enter", "tab", "escape", "esc", "backspace",
                   "delete", "space", "up", "down", "left", "right",
                   "home", "end", "pageup", "pagedown", "f1", "f2",
                   "f3", "f4", "f5", "f11", "f12"):
            return press_key(key.replace("esc", "escape"))

    # ── Named shortcuts ───────────────────────────────────────────────
    for name, keys in SHORTCUTS.items():
        if name in cmd and ("shortcut" in cmd or "press" in cmd or cmd == name):
            return press_shortcut(keys)

    # ── Shortcut by key combo e.g. "ctrl c" / "ctrl+alt+del" ─────────
    combo_match = re.search(r'\b(ctrl|alt|shift|win)\b.*?\b([a-z])\b', cmd)
    if combo_match and "+" in cmd or re.search(r'(ctrl|alt)\s+\w', cmd):
        keys = re.findall(r'\b(ctrl|alt|shift|win|[a-z0-9])\b', cmd)
        if keys:
            return press_shortcut(keys)

    # ── Click at coords ───────────────────────────────────────────────
    if "click" in cmd:
        coords = _extract_coords(cmd)
        if coords:
            btn = "right" if "right" in cmd else "left"
            clicks = 2 if "double" in cmd else 1
            return click_position(*coords, button=btn, clicks=clicks)

    # ── Scroll ────────────────────────────────────────────────────────
    if "scroll down" in cmd:
        amt = int(re.search(r'\d+', cmd).group()) if re.search(r'\d+', cmd) else 5
        return scroll_down(amt)
    if "scroll up" in cmd:
        amt = int(re.search(r'\d+', cmd).group()) if re.search(r'\d+', cmd) else 5
        return scroll_up(amt)

    # ── Open app ──────────────────────────────────────────────────────
    if "open" in cmd:
        for app in APPS:
            if app in cmd:
                return open_application(app)
        return "❓ Which app? (notepad, chrome, vscode, excel, etc.)"

    # ── System info ───────────────────────────────────────────────────
    if any(k in cmd for k in ["system info", "cpu", "ram", "memory", "disk"]):
        return get_system_info()

    # ── Screen size ───────────────────────────────────────────────────
    if "screen size" in cmd or "resolution" in cmd:
        return get_screen_size()

    return None  # fall through to Ollama


# ══════════════════════════════════════════════════════════════════════════════
#  VOICE INPUT
# ══════════════════════════════════════════════════════════════════════════════

def listen_for_command(timeout: int = 5) -> str | None:
    with sr.Microphone() as source:
        print("\n🎤 Listening... (speak now)")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=12)
            text = recognizer.recognize_google(audio)
            print(f"   You said: {text}")
            return text
        except sr.WaitTimeoutError:
            print("   (no speech detected)")
        except sr.UnknownValueError:
            print("   (couldn't understand audio)")
        except sr.RequestError as e:
            print(f"   (speech API error: {e})")
        return None


# ══════════════════════════════════════════════════════════════════════════════
#  OLLAMA LLM BRAIN
# ══════════════════════════════════════════════════════════════════════════════

conversation_history = []

SYSTEM_PROMPT = """You are Sarthi, a smart personal AI assistant running on the user's Windows laptop.
You can control the laptop — take screenshots, type text, click, copy/paste, run shortcuts, 
open apps, read the screen, and check system info.

When the user asks you to do something on the screen, respond with a clear action plan.
If the user's request is conversational, answer helpfully and concisely.
Always be friendly, brief, and to the point."""


def ask_ollama_silent(user_message: str) -> str:
    """Ask Ollama and return reply without printing — used when we need to type the answer."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": "Answer in ONE short sentence or a single value. No explanation."},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
    }
    try:
        r = requests.post(OLLAMA_CHAT_URL, json=payload, timeout=30)
        return r.json()["message"]["content"].strip()
    except Exception:
        return "sorry, could not get answer"


def ask_ollama(user_message: str) -> str:
    conversation_history.append({"role": "user", "content": user_message})
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history,
        "stream": True,
    }
    try:
        response = requests.post(OLLAMA_CHAT_URL, json=payload, stream=True, timeout=60)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        msg = (f"❌ Ollama is not running.\n"
               f"   Start it:  ollama serve\n"
               f"   Pull model: ollama pull {OLLAMA_MODEL}")
        print(f"\n🤖 Sarthi: {msg}\n")
        return msg
    except requests.exceptions.Timeout:
        msg = "❌ Ollama timed out. Model may still be loading — try again."
        print(f"\n🤖 Sarthi: {msg}\n")
        return msg

    print("\n🤖 Sarthi: ", end="", flush=True)
    full_reply = []
    for line in response.iter_lines():
        if not line:
            continue
        chunk = json.loads(line)
        token = chunk.get("message", {}).get("content", "")
        print(token, end="", flush=True)
        full_reply.append(token)
        if chunk.get("done"):
            break
    print("\n")

    reply = "".join(full_reply)
    conversation_history.append({"role": "assistant", "content": reply})
    return reply


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN LOOP
# ══════════════════════════════════════════════════════════════════════════════

def process_command(command: str):
    if not command.strip():
        return
    print(f"\n⚡ {command}")
    result = parse_and_execute(command)
    if result is not None:
        print(f"\n🤖 Sarthi: {result}\n")
        speak(result)
    else:
        reply = ask_ollama(command)
        speak(reply)


def print_help():
    print("""
┌──────────────────────────────────────────────────────────────┐
│               🤖 Sarthi — Command Reference                  │
├──────────────────────────────────────────────────────────────┤
│  SCREEN                                                      │
│   take a screenshot                                          │
│   what's on screen  /  describe screen                       │
│   extract text from screen  /  visible text  (OCR)          │
│                                                              │
│  COPY / PASTE                                                │
│   copy  /  copy all  /  paste                                │
│   copy text from screen                                      │
│                                                              │
│  TYPING                                                      │
│   type hello world                                           │
│   type "your text here"                                      │
│   press enter  /  press tab  /  press escape                 │
│                                                              │
│  SHORTCUTS                                                   │
│   press copy  /  press save  /  press undo                   │
│   ctrl+c  /  alt+tab  /  win+d                               │
│                                                              │
│  MOUSE                                                       │
│   click at 500 300                                           │
│   double click at 800 400                                    │
│   scroll down  /  scroll up                                  │
│                                                              │
│  APPS & SYSTEM                                               │
│   open chrome / notepad / vscode / excel ...                 │
│   system info  /  cpu  /  ram                                │
│                                                              │
│  META                                                        │
│   voice  →  voice input mode                                 │
│   text   →  text input mode                                  │
│   help   →  this guide                                       │
│   exit   →  quit                                             │
└──────────────────────────────────────────────────────────────┘
""")


def main():
    print("\n" + "="*60)
    print("   🤖  Sarthi — Your Personal AI Assistant (Windows)")
    print("="*60)
    print("   Type 'help' for commands | 'voice' for voice mode\n")
    print("   ⚠️  Move mouse to top-left corner at any time to abort.\n")

    mode = "text"

    while True:
        try:
            if mode == "text":
                command = input("You: ").strip()
            else:
                command = listen_for_command() or ""

            low = command.lower()
            if low in ("exit", "quit", "bye"):
                print("\n👋 Sarthi signing off. Take care!\n")
                break
            elif low == "voice":
                mode = "voice"
                print("🎤 Voice mode ON. Say a command (say 'text' to switch back).")
                continue
            elif low == "text":
                mode = "text"
                print("⌨️  Text mode ON.")
                continue
            elif low == "help":
                print_help()
                continue

            process_command(command)

        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!\n")
            break


if __name__ == "__main__":
    main()