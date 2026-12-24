from __future__ import annotations
import re
from dataclasses import dataclass

@dataclass
class Command:
    action: str            # time|date|open_site|open_app|system_info|help|stop|resume|type_text|press_keys|screenshot|chat
    params: dict
    raw: str

def parse(text: str, cfg) -> Command:
    t = " ".join(text.strip().lower().split()).strip(".!?")
    t = re.sub(r"^(hey fide|fide|hey jarvis|jarvis)[, ]+", "", t)
    if t in ("stop", "kill switch", "emergency stop", "stop fide", "stop jarvis"):
        return Command("stop", {}, text)
    if t in ("resume", "start again", "release kill switch"):
        return Command("resume", {}, text)
    if t in ("help", "what can you do", "commands"):
        return Command("help", {}, text)
    if re.search(r"\b(who are you|who created you|who made you|your creator|your name)\b", t):
        return Command("identity", {}, text)
    m = re.match(r"remember(?: that)? (.+)$", t)
    if m:
        return Command("remember", {"fact": m.group(1)}, text)
    if t in ("what do you remember", "recall", "show memory", "your memory"):
        return Command("recall", {}, text)
    m = re.match(r"forget(?: that)? ?(.*)$", t)
    if m:
        return Command("forget", {"text": m.group(1).strip()}, text)
    if re.search(r"\b(what.*time|time is it|current time)\b", t):
        return Command("time", {}, text)
    if re.search(r"\b(what.*date|date today|today's date|what day)\b", t):
        return Command("date", {}, text)
    if re.search(r"\b(system info|system status|computer status|ram|memory usage|cpu)\b", t):
        return Command("system_info", {}, text)
    if re.search(r"\b(screenshot|screen shot|capture screen)\b", t):
        return Command("screenshot", {}, text)
    m = re.match(r"type (.+)$", t)
    if m:
        return Command("type_text", {"text": m.group(1)}, text)
    m = re.match(r"press (.+)$", t)
    if m:
        return Command("press_keys", {"keys": m.group(1).replace(" ", "+")}, text)
    m = re.match(r"(?:open|launch|go to|visit) (.+)$", t)
    if m:
        target = m.group(1).strip()
        if target in cfg.allowed_sites:
            return Command("open_site", {"name": target, "url": cfg.allowed_sites[target]}, text)
        if target in cfg.allowed_apps:
            return Command("open_app", {"name": target}, text)
        if re.match(r"^(https?://)?[\w-]+(\.[\w-]+)+(/\S*)?$", target):
            url = target if target.startswith("http") else "https://" + target
            return Command("open_site", {"name": target, "url": url}, text)
        return Command("unknown_target", {"name": target}, text)
    return Command("chat", {"text": text}, text)
