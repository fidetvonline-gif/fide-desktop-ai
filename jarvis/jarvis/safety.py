from __future__ import annotations
import json, re, time
from pathlib import Path

# Actions that always need spoken/typed confirmation first.
CONFIRM_ACTIONS = {"open_app", "type_text", "press_keys", "click", "screenshot"}
# Never executed, even if confirmed — no raw shell, no destructive ops from voice.
BLOCKED_PATTERNS = [
    r"\b(delete|remove|erase|format|wipe|uninstall)\b.*\b(file|folder|drive|disk|all)\b",
    r"\b(shutdown|restart|log ?off)\b.*\b(computer|pc|laptop|now)\b",
    r"\b(send|transfer|pay)\b.*(money|₦|naira|\$)",
    r"\b(password|otp|pin|api key|secret)\b",
    r"(rm\s+-rf|del\s+/[sq]|format\s+[a-z]:|powershell|cmd\.exe|shell command)",
]

class Safety:
    def __init__(self, cfg):
        self.cfg = cfg
        self.log_path = Path(cfg.log_path)
        self.kill_path = Path(cfg.kill_switch_path)

    def killed(self) -> bool:
        return self.kill_path.exists()

    def engage_kill_switch(self):
        self.kill_path.write_text("stopped\n", encoding="utf-8")
        self.log("kill_switch", {}, "engaged")

    def release_kill_switch(self):
        self.kill_path.unlink(missing_ok=True)
        self.log("kill_switch", {}, "released")

    def blocked_reason(self, text: str) -> str | None:
        low = text.lower()
        for pat in BLOCKED_PATTERNS:
            if re.search(pat, low):
                return "That request is blocked for safety. I won't run destructive, payment, credential, or raw-shell actions from voice."
        return None

    def needs_confirmation(self, action: str) -> bool:
        return bool(self.cfg.require_confirmation and action in CONFIRM_ACTIONS)

    def log(self, action: str, params: dict, result: str):
        entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "action": action,
                 "params": params, "result": result}
        try:
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except OSError:
            pass
