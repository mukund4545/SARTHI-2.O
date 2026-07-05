# 🤖 Jarvis — Personal AI Assistant for Windows

A personal AI assistant that takes voice/text commands, controls your laptop,
takes screenshots, and sends them via WhatsApp.

---

## ⚡ Quick Setup (5 minutes)

### 1. Install Python dependencies

Open a terminal in this folder and run:

```bash
pip install -r requirements.txt
```

> **PyAudio on Windows** sometimes needs a special install:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```

---

### 2. Set your Anthropic API key

```bash
# In Command Prompt:
set ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx

# Or permanently via System Properties → Environment Variables
```

Get your key at: https://console.anthropic.com/

---

### 3. Add your contacts

Open `assistant.py` and edit the `CONTACTS` dictionary near the top:

```python
CONTACTS = {
    "person x": "+91XXXXXXXXXX",   # ← replace with real WhatsApp number
    "mom":       "+91XXXXXXXXXX",
    "john":      "+912XXXXXXXXX",
}
```

Use international format: `+91` for India, `+1` for USA, etc.

---

### 4. Run it!

```bash
python assistant.py
```

---

## 🗣️ Example Commands

| What you say / type                                    | What happens                          |
|--------------------------------------------------------|---------------------------------------|
| `take a screenshot`                                    | Saves PNG to Desktop/AI_Screenshots/  |
| `take screenshot and send to person x on whatsapp`    | Screenshot → WhatsApp to Person X     |
| `send whatsapp message to mom saying I'll be late`    | Sends WhatsApp text to mom            |
| `open chrome`                                          | Opens Chrome browser                  |
| `open notepad`                                         | Opens Notepad                         |
| `system info`                                          | Shows CPU, RAM, disk usage            |
| `voice`                                                | Switches to voice input mode          |
| `text`                                                 | Switches back to text input           |
| `help`                                                 | Shows the command guide               |
| `exit`                                                 | Quits the assistant                   |

---

## 📁 Project Structure

```
assistant/
├── assistant.py       ← main file (edit CONTACTS here)
├── requirements.txt   ← Python dependencies
└── README.md          ← this file
```

Screenshots are saved to: `C:\Users\<you>\Desktop\AI_Screenshots\`

---

## ⚠️ WhatsApp Notes

- `pywhatkit` opens **WhatsApp Web** in your browser to send messages
- Your browser must be logged into WhatsApp Web at `web.whatsapp.com`
- Messages are scheduled ~2 minutes ahead to give the browser time to load
- Keep your laptop awake and Chrome/Firefox running when sending

---

## 🔧 Troubleshooting

| Problem                        | Fix                                                  |
|-------------------------------|------------------------------------------------------|
| `PyAudio` install fails        | Use `pipwin install pyaudio`                         |
| Voice not working              | Check microphone permissions in Windows Settings     |
| WhatsApp send fails            | Make sure you're logged into web.whatsapp.com        |
| `ANTHROPIC_API_KEY` not set   | Set the env variable (see Step 2 above)              |
| App won't open                 | Use the exact .exe name, e.g. `open code` for VSCode |
