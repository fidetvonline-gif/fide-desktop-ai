from __future__ import annotations
import json, os
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class Config:
    ollama_url: str = "http://127.0.0.1:11434"
    model: str = "qwen2.5:7b"
    fallback_model: str = "qwen2.5:3b"
    host: str = "127.0.0.1"
    port: int = 8765
    whisper_model: str = "base.en"
    piper_voice: str = ""          # path to .onnx voice, optional
    wake_model: str = "hey_jarvis"
    require_confirmation: bool = True
    memory_path: str = "memory.json"
    log_path: str = "fide-actions.log"
    kill_switch_path: str = ".fide-stop"
    allowed_sites: dict = field(default_factory=lambda: {
        "fidetv": "https://fidetv.online", "fide tv": "https://fidetv.online",
        "youtube": "https://youtube.com", "google": "https://google.com",
        "github": "https://github.com", "facebook": "https://facebook.com",
        "selar": "https://selar.com/m/fidetvmediastudio",
        "portfolio": "https://fidelissibe.fidetv.online",
    })
    allowed_apps: dict = field(default_factory=lambda: {
        "notepad": ["notepad.exe"], "calculator": ["calc.exe"], "calc": ["calc.exe"],
        "chrome": ["chrome.exe"], "edge": ["msedge.exe"], "explorer": ["explorer.exe"],
        "file explorer": ["explorer.exe"], "vs code": ["code.cmd"], "vscode": ["code.cmd"],
        "terminal": ["wt.exe"], "paint": ["mspaint.exe"],
    })

    @classmethod
    def load(cls, path: str | None = None) -> "Config":
        cfg = cls()
        p = Path(path or os.environ.get("FIDE_CONFIG", "config.json"))
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            for k, v in data.items():
                if hasattr(cfg, k):
                    setattr(cfg, k, v)
        cfg.model = os.environ.get("FIDE_MODEL", cfg.model)
        cfg.ollama_url = os.environ.get("OLLAMA_URL", cfg.ollama_url)
        return cfg
