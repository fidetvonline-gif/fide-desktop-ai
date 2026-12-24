from __future__ import annotations
"""Optional 'hey jarvis' wake word via openWakeWord.
Note: openWakeWord code is Apache-2.0 but pretrained models are CC BY-NC-SA —
fine for personal use, not for a commercial product. Push-to-talk / web UI
works without it."""

def run_wake_loop(on_wake, cfg):
    try:
        import numpy as np
        import sounddevice as sd
        from openwakeword.model import Model
    except Exception as e:
        raise RuntimeError(
            "Wake word needs optional packages: pip install openwakeword sounddevice "
            f"(import failed: {e}). Use push-to-talk or the web UI instead.") from e
    model = Model(wakeword_models=[cfg.wake_model])
    print(f"[Jarvis] Wake word armed: '{cfg.wake_model}'. Ctrl+C to stop.")
    with sd.InputStream(samplerate=16000, channels=1, dtype="int16") as stream:
        while True:
            audio, _ = stream.read(1280)
            scores = model.predict(np.frombuffer(audio, dtype=np.int16))
            if max(scores.values(), default=0) > 0.5:
                model.reset()
                on_wake()
