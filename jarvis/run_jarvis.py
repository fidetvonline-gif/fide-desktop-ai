#!/usr/bin/env python3
"""Jarvis v1 entry point.
  python run_jarvis.py            # glowing core web UI on http://127.0.0.1:8765
  python run_jarvis.py --cli      # text chat in terminal
  python run_jarvis.py --talk     # push-to-talk voice loop (optional packages)
  python run_jarvis.py --wake     # 'hey jarvis' wake word (optional packages)
"""
import argparse, sys
from jarvis.config import Config
from jarvis.core import Jarvis
from jarvis.server import serve
from jarvis.speech import Speech

def main():
    ap = argparse.ArgumentParser(description="Jarvis v1 — local, no API keys")
    ap.add_argument("--cli", action="store_true")
    ap.add_argument("--talk", action="store_true")
    ap.add_argument("--wake", action="store_true")
    ap.add_argument("--config", default=None)
    args = ap.parse_args()
    cfg = Config.load(args.config)
    jarvis, speech = Jarvis(cfg), Speech(cfg)
    print(f"[Jarvis] Brain: {'Ollama ' + cfg.model if jarvis.brain.available() else 'mock (Ollama not reachable)'}")

    if args.cli:
        print("Jarvis CLI — type 'help', 'stop' = kill switch, Ctrl+C to exit.")
        while True:
            try:
                text = input("Fidelis: ")
            except (EOFError, KeyboardInterrupt):
                break
            print("Jarvis:", jarvis.handle(text)["reply"])
    elif args.talk:
        while True:
            input("Press Enter, then speak…")
            try:
                text = speech.listen_once()
            except RuntimeError as e:
                print(e); return 1
            print("Fidelis:", text)
            reply = jarvis.handle(text)["reply"]
            print("Jarvis:", reply); speech.speak(reply)
    elif args.wake:
        from jarvis.wake import run_wake_loop
        def on_wake():
            speech.speak("Yes, Fidelis?")
            try:
                text = speech.listen_once()
            except RuntimeError as e:
                print(e); return
            reply = jarvis.handle(text)["reply"]
            print("Jarvis:", reply); speech.speak(reply)
        try:
            run_wake_loop(on_wake, cfg)
        except RuntimeError as e:
            print(e); return 1
    else:
        serve(jarvis)
    return 0

if __name__ == "__main__":
    sys.exit(main())
