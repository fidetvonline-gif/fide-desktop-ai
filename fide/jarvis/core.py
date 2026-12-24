from __future__ import annotations
from .brain import Brain
from .commands import parse
from .desktop import Desktop
from .safety import Safety
from .memory import Memory, IDENTITY

class Jarvis:
    def __init__(self, cfg):
        self.cfg = cfg
        self.safety = Safety(cfg)
        self.memory = Memory(getattr(cfg, "memory_path", "memory.json"))
        self.brain = Brain(cfg, self.memory)
        self.desktop = Desktop(cfg, self.safety)
        self.pending = None  # Command awaiting confirmation

    def handle(self, text: str, confirmed: bool = False) -> dict:
        text = (text or "").strip()
        if not text:
            return {"reply": "I didn't catch that, Fidelis.", "state": "idle"}
        # Confirmation replies for a pending desktop action.
        if self.pending is not None and text.lower().strip(".!") in ("yes", "confirm", "do it", "go ahead"):
            cmd, self.pending = self.pending, None
            return {"reply": self.desktop.execute(cmd), "state": "speaking"}
        if self.pending is not None and text.lower().strip(".!") in ("no", "cancel", "don't"):
            self.pending = None
            return {"reply": "Cancelled. Nothing was done.", "state": "idle"}

        cmd = parse(text, self.cfg)
        if cmd.action == "identity":
            return {"reply": IDENTITY["description"] + " I run locally on your computer, and my memory stays in memory.json on your laptop.", "state": "speaking"}
        if cmd.action == "remember":
            return {"reply": self.memory.remember(cmd.params["fact"]), "state": "speaking"}
        if cmd.action == "recall":
            return {"reply": self.memory.recall(), "state": "speaking"}
        if cmd.action == "forget":
            return {"reply": self.memory.forget(cmd.params.get("text", "")), "state": "speaking"}
        if cmd.action == "stop":
            self.safety.engage_kill_switch()
            self.pending = None
            return {"reply": "Kill switch engaged. Desktop actions are stopped until you say 'resume'.",
                    "state": "idle"}
        if cmd.action == "resume":
            self.safety.release_kill_switch()
            return {"reply": "Resumed, Fidelis.", "state": "idle"}

        blocked = self.safety.blocked_reason(text)
        if blocked:
            self.safety.log("blocked", {"text": text}, blocked)
            return {"reply": blocked, "state": "idle"}

        if cmd.action == "chat":
            return {"reply": self.brain.chat(text), "state": "speaking",
                    "brain": "ollama" if self.brain.available() else "mock"}

        if self.safety.killed() and cmd.action not in ("time", "date", "help", "system_info"):
            return {"reply": "Kill switch is on, so I won't do desktop actions. Say 'resume' first.",
                    "state": "idle"}

        if self.safety.needs_confirmation(cmd.action) and not confirmed:
            self.pending = cmd
            return {"reply": f"Confirm: {cmd.action.replace('_', ' ')} {cmd.params}? Say yes or no.",
                    "state": "confirming", "pending": cmd.action}
        return {"reply": self.desktop.execute(cmd), "state": "speaking"}

    def status(self) -> dict:
        return {"name": "Fide", "creator": IDENTITY["creator"], "memory_path": str(self.memory.path), "memories": len(self.memory.data.get("facts", [])), "model": self.cfg.model, "ollama": self.brain.available(),
                "killed": self.safety.killed(),
                "pending": self.pending.action if self.pending else None}

Fide = Jarvis  # rebranded name; Jarvis kept for compatibility
