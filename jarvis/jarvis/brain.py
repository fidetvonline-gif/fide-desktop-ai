from __future__ import annotations
import json, urllib.request, urllib.error

SYSTEM = ("You are Jarvis, Fidelis Emmanuel Sibe's local AI assistant in Akwa Ibom, Nigeria. "
          "Be brief, direct, warm, practical. You run fully offline on his computer with no API keys. "
          "Never claim you performed a desktop action unless the system confirms it. "
          "For dangerous actions, ask for confirmation.")

class Brain:
    """Ollama Qwen2.5 client with a deterministic mock fallback (no API keys)."""
    def __init__(self, cfg):
        self.cfg = cfg
        self.history: list[dict] = []

    def available(self) -> bool:
        try:
            with urllib.request.urlopen(self.cfg.ollama_url + "/api/tags", timeout=2) as r:
                return r.status == 200
        except Exception:
            return False

    def chat(self, text: str) -> str:
        if not self.available():
            return self._mock(text)
        for model in (self.cfg.model, self.cfg.fallback_model):
            try:
                return self._ollama(text, model)
            except Exception:
                continue
        return self._mock(text)

    def _ollama(self, text: str, model: str) -> str:
        msgs = [{"role": "system", "content": SYSTEM}] + self.history[-10:] + \
               [{"role": "user", "content": text}]
        body = json.dumps({"model": model, "messages": msgs, "stream": False}).encode()
        req = urllib.request.Request(self.cfg.ollama_url + "/api/chat", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            reply = json.loads(r.read())["message"]["content"].strip()
        self.history += [{"role": "user", "content": text},
                         {"role": "assistant", "content": reply}]
        return reply

    def _mock(self, text: str) -> str:
        return ("I'm running in offline mock mode, Fidelis — Ollama isn't reachable yet. "
                "Install Ollama, run `ollama pull qwen2.5:7b` (or qwen2.5:3b on 8GB RAM), "
                "then restart me and I'll think with the local model. "
                "Deterministic commands still work: try 'open fidetv', 'what time is it', "
                "'system info', or 'help'.")
