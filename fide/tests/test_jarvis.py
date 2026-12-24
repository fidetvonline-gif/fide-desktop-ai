import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jarvis.config import Config
from jarvis.commands import parse
from jarvis.core import Fide

def tmp_cfg():
    cfg = Config()
    d = tempfile.mkdtemp()
    cfg.log_path = f"{d}/actions.log"
    cfg.kill_switch_path = f"{d}/.fide-stop"
    cfg.memory_path = f"{d}/memory.json"
    cfg.ollama_url = "http://127.0.0.1:9"  # unreachable -> mock brain
    return cfg

class TestParser(unittest.TestCase):
    def setUp(self): self.cfg = tmp_cfg()
    def test_time(self): self.assertEqual(parse("hey fide, what time is it", self.cfg).action, "time")
    def test_open_site(self):
        c = parse("open fidetv", self.cfg)
        self.assertEqual((c.action, c.params["url"]), ("open_site", "https://fidetv.online"))
    def test_open_domain(self): self.assertEqual(parse("open example.com", self.cfg).params["url"], "https://example.com")
    def test_open_app(self): self.assertEqual(parse("launch notepad", self.cfg).action, "open_app")
    def test_unknown_target(self): self.assertEqual(parse("open my secret vault", self.cfg).action, "unknown_target")
    def test_chat_fallback(self): self.assertEqual(parse("tell me a joke", self.cfg).action, "chat")

class TestSafetyAndCore(unittest.TestCase):
    def setUp(self): self.j = Fide(tmp_cfg())
    def test_confirmation_flow(self):
        r = self.j.handle("open notepad")
        self.assertEqual(r["state"], "confirming")
        r = self.j.handle("yes")
        self.assertIn("notepad", r["reply"].lower())
    def test_cancel(self):
        self.j.handle("open notepad")
        self.assertIn("Cancelled", self.j.handle("no")["reply"])
    def test_blocked_delete(self):
        self.assertIn("blocked", self.j.handle("delete all files on the drive")["reply"])
    def test_blocked_payment(self):
        self.assertIn("blocked", self.j.handle("transfer money 5000 naira")["reply"])
    def test_kill_switch(self):
        self.j.handle("stop")
        self.assertIn("Kill switch", self.j.handle("open fidetv")["reply"])
        self.j.handle("resume")
        self.assertFalse(self.j.safety.killed())
    def test_identity(self):
        r = self.j.handle("who created you?")
        self.assertIn("Fidelis Emmanuel Sibe", r["reply"])
        self.assertIn("FideTV Media Studio", r["reply"])
    def test_mock_brain_no_keys(self):
        r = self.j.handle("tell me something")
        self.assertEqual(r["brain"], "mock")
        self.assertIn("Ollama", r["reply"])
    def test_memory_remember_recall_persists(self):
        self.j.handle("remember that my favourite colour is green")
        self.assertIn("green", self.j.handle("what do you remember")["reply"])
        from jarvis.memory import Memory
        self.assertIn("green", Memory(self.j.cfg.memory_path).recall())
    def test_help_and_system(self):
        self.assertIn("open sites", self.j.handle("help")["reply"])
        self.assertTrue(self.j.handle("system info")["reply"])

if __name__ == "__main__":
    unittest.main()
