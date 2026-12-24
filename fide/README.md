# Fide v1 — Fidelis's local AI assistant

**Fide** is a local AI desktop assistant created by **Fidelis Emmanuel Sibe** of **FideTV Media Studio**. Ask it "who created you?" and it will tell you.

Talk to it, it talks back, glowing core, controls your desktop — **fully offline,
open source, zero API keys**. Built from `../jarvis-research.md`.

| Layer | Tech | License |
|---|---|---|
| Brain | Ollama + Qwen2.5-7B (3B fallback) | MIT / Apache-2.0 |
| Ears | faster-whisper `base.en` int8 (optional) | MIT |
| Voice | Piper → Kokoro-82M → pyttsx3/Windows SAPI → browser voice | GPL-3.0 fork / Apache-2.0 |
| Wake word | openWakeWord "hey jarvis" (optional, personal use) | Apache-2.0 code, CC BY-NC-SA models |
| Hands | allowlisted apps/sites + pyautogui/pywinauto, confirmation-gated | BSD-3 |
| Face | glowing core web UI (Python stdlib server) | — |

## Run on Windows (Fidelis)
1. Install **Python 3.11/3.12** (python.org, tick *Add to PATH*) and **Ollama**
   (ollama.com/download).
2. Unzip, double-click **`install_windows.bat`** (creates venv, installs packages,
   pulls `qwen2.5:7b`; on 8GB RAM edit it to `qwen2.5:3b`).
3. Double-click **`run_fide.bat`** → browser opens http://127.0.0.1:8765
4. Type or press **🎙 Talk**. Try: `open fidetv` · `what time is it` ·
   `system info` · `open notepad` (asks confirmation) · `help` · `stop` (kill switch).
5. Voice loop in terminal: `python run_fide.py --talk`
   Wake word: `python run_fide.py --wake` · Text only: `--cli`

No Ollama yet? Fide still runs in **mock mode** — deterministic commands work,
chat tells you how to install the brain. Copy `config.example.json` to
`config.json` to change model/port/allowlist.

## Safety (non-negotiable)
- **Allowlist only** for apps/sites (`config.json`); unknown targets are refused.
- **Confirmation** before opening apps, typing, pressing keys, screenshots — say yes/no.
- **Kill switch**: say/type `stop` (or POST `/api/kill`); `resume` releases it.
  pyautogui failsafe: slam mouse to a screen corner to abort.
- **Blocked always**: deleting/formatting, shutdown, payments, passwords/OTPs,
  raw shell/PowerShell — even if confirmed.
- **Action log**: every desktop action appended to `fide-actions.log`.
- Server binds `127.0.0.1` only — not exposed to your network/internet.

## Piper voice (optional, nicer than SAPI)
`pip install piper-tts`, download a voice (e.g. `en_GB-alan-medium.onnx` + `.json`)
from the Piper voices repo, set `"piper_voice": "path/to/voice.onnx"` in `config.json`.
Check the Piper fork license (MIT → GPL-3.0) before any commercial use.

## Tests
`python -m unittest discover -s tests -v` — parser, confirmation flow,
blocked actions, kill switch, mock brain.

## Roadmap
pywinauto app control · FideTV commands (site health, Pages) ·
sentence-streamed TTS · PyInstaller single-file Windows build.

## Memory (local, on your laptop)
Fide's memory lives in **`memory.json`** in the app folder on your computer — not in
the cloud and not on GitHub (it is git-ignored). It is loaded every run.
- `remember that my favourite colour is green` — saves a fact
- `what do you remember` — recalls saved facts
- `forget green` / `forget everything` — deletes facts
Saved facts are also given to the local model as context when it answers.
