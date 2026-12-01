import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1]
FETCH = SKILL / "models" / "qwen3-tts" / "fetch.py"


class QwenFetchTests(unittest.TestCase):
    def test_remote_paths_follow_the_registered_directories(self):
        urls = runpy.run_path(str(FETCH))["_urls"]
        registry = {"modelDir": "layout/model", "alignerDir": "layout/align"}
        cases = [
            ("model", "modelscope", "layout/model/config.json", "config.json"),
            ("speech-tokenizer", "modelscope", "layout/model/speech_tokenizer/config.json",
             "speech_tokenizer/config.json"),
            ("aligner", "huggingface", "layout/align/model.bin", "model.bin"),
        ]
        for role, provider, local, remote in cases:
            with self.subTest(role=role):
                entry = {"role": role, "provider": provider, "repo": "org/model",
                         "revision": "release", "file": local}
                self.assertTrue(urls(entry, registry)[0].endswith(f"/resolve/release/{remote}"))
                with self.assertRaises(SystemExit):
                    urls({**entry, "file": "another/model.bin"}, registry)

    def test_cli_uses_current_fetch_and_preserves_existing_voice_registry(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "自定义数据"
            models = data / "models"
            local_registry = models / "qwen3-tts" / "registry.json"
            local_registry.parent.mkdir(parents=True)
            old_fetch = local_registry.with_name("fetch.py")
            old_fetch.write_text("raise SystemExit('stale fetch')\n", encoding="utf-8")
            registry = json.loads(FETCH.with_name("registry.json").read_bytes())
            config = next(e for e in registry["files"] if e["file"] == "qwen3-tts/model/config.json")
            payload = b'{"fixture":true}'
            registry["files"] = [{**config, "bytes": len(payload),
                                  "sha256": hashlib.sha256(payload).hexdigest()}]
            mirror = root / "mirror"
            upstream = mirror / config["repo"] / "resolve" / config["revision"] / "config.json"
            upstream.parent.mkdir(parents=True)
            upstream.write_bytes(payload)

            sample = b"synthetic fixture"
            voice_file = "qwen3-tts/voices/demo.wav"
            sample_file = models / "files" / voice_file
            sample_file.parent.mkdir(parents=True)
            sample_file.write_bytes(sample)
            registry["voices"] = [{"voice": "clone_demo", "refText": "测试", "language": "Chinese",
                                   "refAudio": voice_file, "bytes": len(sample),
                                   "sha256": hashlib.sha256(sample).hexdigest(),
                                   "authorization": {"userAuthorized": True, "statement": "测试授权"}}]
            before = json.dumps(registry, ensure_ascii=False).encode("utf-8")
            local_registry.write_bytes(before)
            env = {**os.environ, "MODELSCOPE_ENDPOINT": mirror.as_uri(),
                   "M2V_TTS_CACHE": str(root / "empty"), "TTS_HOME": str(root / "unused"),
                   "PYTHONDONTWRITEBYTECODE": "1"}
            cli = [sys.executable, str(SKILL / "scripts" / "tts.py"), "--data-root", str(data),
                   "models", "fetch", "--download", "--backend", "qwen3-tts", "--voice", "clone_demo"]
            result = subprocess.run(cli, env=env, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((models / "files" / config["file"]).read_bytes(), payload)
            self.assertEqual(local_registry.read_bytes(), before)
            self.assertEqual(sample_file.read_bytes(), sample)
            self.assertIn("stale fetch", old_fetch.read_text(encoding="utf-8"))
            self.assertFalse((root / "unused").exists())

            # Standalone installations still infer the model root from the script location.
            shutil.copyfile(FETCH, old_fetch)
            standalone = subprocess.run([sys.executable, str(old_fetch), "--check", "--voice", "clone_demo"],
                                        env=env, capture_output=True, encoding="utf-8")
            self.assertEqual(standalone.returncode, 0, standalone.stderr)


if __name__ == "__main__":
    unittest.main()
