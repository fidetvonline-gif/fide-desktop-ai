from __future__ import annotations
import json
from pathlib import Path

IDENTITY = {
    "name": "Fide",
    "creator": "Fidelis Emmanuel Sibe",
    "studio": "FideTV Media Studio",
    "description": "I am Fide, a local AI desktop assistant created by Fidelis Emmanuel Sibe of FideTV Media Studio.",
}

class Memory:
    """Persistent local memory stored as memory.json beside the app (user's laptop)."""
    def __init__(self, path="memory.json"):
        self.path = Path(path)
        self.data = {"identity": dict(IDENTITY), "facts": []}
        self.load()
    def load(self):
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
                    self.data["identity"] = {**IDENTITY, **loaded.get("identity", {})}
                    if not isinstance(self.data.get("facts"), list):
                        self.data["facts"] = []
            except Exception:
                pass
        return self.data
    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
    def remember(self, fact: str) -> str:
        fact = fact.strip()
        if fact and fact not in self.data["facts"]:
            self.data["facts"].append(fact)
            self.save()
        return f"Saved to my local memory, Fidelis: {fact}"
    def recall(self) -> str:
        facts = self.data.get("facts", [])
        if not facts:
            return "I don't have any saved facts yet, Fidelis. Say 'remember that ...' and I'll store it locally."
        return "Here's what I remember:\n" + "\n".join(f"- {f}" for f in facts)
    def forget(self, text: str = "") -> str:
        if not text or text in ("everything", "all"):
            self.data["facts"] = []
        else:
            self.data["facts"] = [f for f in self.data["facts"] if text.lower() not in f.lower()]
        self.save()
        return "Forgotten, Fidelis."
    def context(self) -> str:
        facts = "; ".join(self.data.get("facts", [])[-20:])
        return IDENTITY["description"] + (f" Saved local memories: {facts}." if facts else "")
