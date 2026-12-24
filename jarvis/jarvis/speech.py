from __future__ import annotations
import shutil, subprocess, sys
"""Optional voice layers. Everything degrades gracefully to text — no API keys.
STT: faster-whisper (optional). TTS: Piper (optional) -> Kokoro (optional)
     -> pyttsx3 (optional, uses Windows SAPI) -> print."""

class Speech:
    def __init__(self, cfg):
        self.cfg = cfg
        self._whisper = None

    # ---- Text to speech ----
    def speak(self, text: str) -> str:
        if self.cfg.piper_voice and shutil.which("piper"):
            try:
                subprocess.run(["piper", "--model", self.cfg.piper_voice,
                                "--output_file", "_jarvis_tts.wav"],
                               input=text.encode(), check=True, timeout=60)
                self._play("_jarvis_tts.wav")
                return "piper"
            except Exception:
                pass
        try:  # Kokoro-82M, Apache-2.0, optional
            from kokoro import KPipeline  # type: ignore
            import soundfile as sf  # type: ignore
            pipe = KPipeline(lang_code="a")
            for _, _, audio in pipe(text, voice="af_heart"):
                sf.write("_jarvis_tts.wav", audio, 24000)
                break
            self._play("_jarvis_tts.wav")
            return "kokoro"
        except Exception:
            pass
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(text); engine.runAndWait()
            return "pyttsx3"
        except Exception:
            print(f"[Jarvis] {text}")
            return "text"

    @staticmethod
    def _play(path: str):
        if sys.platform == "win32":
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME)
        elif shutil.which("aplay"):
            subprocess.run(["aplay", path], check=False)
        elif shutil.which("afplay"):
            subprocess.run(["afplay", path], check=False)

    # ---- Speech to text ----
    def listen_once(self, seconds: float = 6.0) -> str:
        """Push-to-talk recording -> faster-whisper. Raises with a clear
        message if the optional packages/mic are unavailable."""
        try:
            import sounddevice as sd
            from faster_whisper import WhisperModel
        except Exception as e:
            raise RuntimeError(
                "Voice input needs optional packages: pip install faster-whisper sounddevice "
                f"(import failed: {e}). Text chat and the web UI mic still work.") from e
        if self._whisper is None:
            self._whisper = WhisperModel(self.cfg.whisper_model, device="cpu", compute_type="int8")
        sr = 16000
        print(f"[Jarvis] Listening {seconds:.0f}s…")
        audio = sd.rec(int(seconds * sr), samplerate=sr, channels=1, dtype="float32")
        sd.wait()
        segments, _ = self._whisper.transcribe(audio.flatten(), language="en")
        return " ".join(s.text for s in segments).strip()
