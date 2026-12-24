from __future__ import annotations
import platform, subprocess, sys, webbrowser
from datetime import datetime

def _psutil_info() -> str:
    try:
        import psutil
        vm = psutil.virtual_memory()
        return (f"CPU {psutil.cpu_percent(interval=0.3):.0f}%, "
                f"RAM {vm.percent:.0f}% used ({vm.used/1e9:.1f}/{vm.total/1e9:.1f} GB), "
                f"disk {psutil.disk_usage('/').percent:.0f}% used.")
    except Exception:
        return "Install psutil for live CPU/RAM/disk numbers."

class Desktop:
    """Allowlisted desktop actions only. No raw shell from model/voice output."""
    def __init__(self, cfg, safety):
        self.cfg, self.safety = cfg, safety

    def execute(self, cmd) -> str:
        a, p = cmd.action, cmd.params
        if a == "time":
            return "It's " + datetime.now().strftime("%I:%M %p") + "."
        if a == "date":
            return "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."
        if a == "help":
            sites = ", ".join(sorted(self.cfg.allowed_sites))
            apps = ", ".join(sorted(self.cfg.allowed_apps))
            return (f"I can: tell time/date, system info, open sites ({sites}), "
                    f"open apps ({apps}, with confirmation), type text / press keys / "
                    f"screenshot (with confirmation), and chat via local Ollama. "
                    f"Say 'stop' for the kill switch.")
        if a == "system_info":
            return f"{platform.system()} {platform.release()}, Python {platform.python_version()}. " + _psutil_info()
        if a == "open_site":
            webbrowser.open(p["url"])
            self.safety.log(a, p, "opened")
            return f"Opening {p['name']}."
        if a == "open_app":
            argv = self.cfg.allowed_apps.get(p["name"])
            if not argv:
                return f"{p['name']} isn't on my allowlist, Fidelis. Add it in config.json first."
            if sys.platform != "win32":
                # Linux test path: report instead of launching Windows binaries.
                self.safety.log(a, p, "simulated-non-windows")
                return f"(Test mode on {platform.system()}) Would launch {p['name']} on Windows: {' '.join(argv)}"
            subprocess.Popen(argv, shell=False)
            self.safety.log(a, p, "launched")
            return f"Launching {p['name']}."
        if a in ("type_text", "press_keys", "screenshot"):
            try:
                import pyautogui
            except Exception:
                return "pyautogui isn't installed, so I can't control keyboard/mouse yet. See README optional installs."
            pyautogui.FAILSAFE = True  # slam mouse to a corner to abort
            if a == "type_text":
                pyautogui.typewrite(p["text"], interval=0.02)
                result = f"Typed: {p['text']}"
            elif a == "press_keys":
                pyautogui.hotkey(*p["keys"].split("+"))
                result = f"Pressed {p['keys']}."
            else:
                path = f"screenshot-{datetime.now():%Y%m%d-%H%M%S}.png"
                pyautogui.screenshot(path)
                result = f"Screenshot saved as {path}."
            self.safety.log(a, p, result)
            return result
        if a == "unknown_target":
            return (f"I don't have '{p['name']}' on my allowlist. Add it to allowed_sites or "
                    f"allowed_apps in config.json, or say a full website address.")
        return "I don't know that command yet."
