"""Run with Python 3, PyYAML and a POSIX shell. No model downloads required."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml


class LocalAISetup(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        config = yaml.safe_load((root / "compose.local-ai.yaml").read_text())
        services = config["services"]
        setup = services["prepare-models"]
        self.assertEqual(services["backend"]["environment"]["GAMESCOPE_RAG_PROVIDER"], "ollama")
        self.assertEqual(services["ollama"]["environment"]["OLLAMA_NO_CLOUD"], "1")
        self.assertEqual(setup["environment"]["OLLAMA_HOST"], "http://ollama:11434")
        self.command = setup["entrypoint"] + [setup["command"][0].replace("$$", "$")]
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.env = dict(os.environ, PATH=str(self.work) + os.pathsep + os.environ["PATH"],
                        OLLAMA_CHAT_MODEL="chat", OLLAMA_EMBED_MODEL="embed", FAIL="")
        for name, body in {
            "sleep": "exit 0",
            "ollama": '''case "$1" in
  list) [ "$FAIL" != "unavailable" ] ;;
  show) test -e "$2" ;;
  pull) echo "$2" >> pulls; [ "$FAIL" != "$2" ] && touch "$2" ;;
  *) exit 2 ;;
esac'''
        }.items():
            script = self.work / name
            script.write_text("#!/bin/sh\n" + body + "\n")
            script.chmod(0o700)

    def launch(self, fail=""):
        return subprocess.run(self.command, cwd=self.work, env=dict(self.env, FAIL=fail),
                              capture_output=True, text=True, timeout=10)

    def test_first_start_and_reuse(self):
        for _ in range(2):
            self.assertEqual(self.launch().returncode, 0)
        self.assertEqual((self.work / "pulls").read_text().splitlines(), ["embed", "chat"])

    def test_retry_only_missing_model(self):
        self.assertNotEqual(self.launch("chat").returncode, 0)
        self.assertEqual(self.launch().returncode, 0)
        self.assertEqual((self.work / "pulls").read_text().splitlines(), ["embed", "chat", "chat"])

    def test_unavailable_server(self):
        result = self.launch("unavailable")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("did not become ready", result.stderr)
        self.assertFalse((self.work / "pulls").exists())


if __name__ == "__main__":
    unittest.main()
