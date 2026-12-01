import hashlib
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tts_skill import cli, setup_data


class DoctorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.models = self.root / "models"
        setup_data.ensure(self.root)
        self.enterContext(patch.multiple(cli, DATA_ROOT=self.root, MODELS=self.models,
                                         KOKORO=self.models / "kokoro", QWEN=self.models))
        self.version = self.enterContext(patch("importlib.metadata.version", return_value="1"))
        self.probe = self.enterContext(patch.object(cli, "_check_backend_imports"))

    def doctor(self, *flags):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = cli.main(["--data-root", str(self.root), "doctor", *flags])
        return status, output.getvalue()

    def install_small_assets(self, backend, *, voices=()):
        """Use the shipped manifest layout and tiny generated files in the temporary root."""
        registry_path = self.models / backend / "registry.json"
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        files_root = self.models / backend / "files" if backend == "kokoro" else self.models / "files"
        for entry in registry["files"]:
            if entry["role"] == "voice" and entry["voice"] not in voices:
                continue
            data = entry["file"].encode()
            path = files_root / entry["file"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            entry.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        registry_path.write_text(json.dumps(registry), encoding="utf-8")

    def test_plain_doctor_is_informational_even_when_models_and_packages_are_missing(self):
        self.version.side_effect = PackageNotFoundError
        status, output = self.doctor()
        self.assertEqual(status, 0)
        self.assertIn("missing", output)
        self.assertIn("Kokoro", output)
        self.assertIn("Qwen3-TTS", output)
        self.probe.assert_not_called()

    def test_edge_checks_only_selected_backend_and_no_models(self):
        with patch.object(cli, "_run_fetch") as fetch:
            self.assertEqual(self.doctor("--backend", "edge-tts", "--strict")[0], 0)
        fetch.assert_not_called()
        self.probe.assert_called_once_with("edge-tts")
        self.assertEqual([c.args[0] for c in self.version.call_args_list],
                         ["edge-tts", "imageio-ffmpeg"])

    def test_missing_distribution_or_broken_runtime_causes_failure(self):
        def version(name):
            if name == "imageio-ffmpeg":
                raise PackageNotFoundError(name)
            return "1"

        self.version.side_effect = version
        self.assertEqual(self.doctor("--backend", "edge-tts", "--strict")[0], 1)
        self.version.side_effect = None
        self.probe.side_effect = OSError("unusable ffmpeg")
        status, output = self.doctor("--backend", "edge-tts", "--strict")
        self.assertEqual(status, 1)
        self.assertIn("unusable ffmpeg", output)

    def test_valid_kokoro_voice_needed_and_other_broken_voices_do_not_block_it(self):
        self.install_small_assets("kokoro", voices=("zf_001", "zf_002"))
        directory = self.models / "kokoro" / "files" / "voices"
        (directory / "zf_001.pt").write_bytes(b"wrong")
        flags = ("--strict", "--backend", "kokoro")
        status, output = self.doctor(*flags)
        self.assertEqual(status, 0, output)
        self.assertIn("zf_002", output)
        voice = directory / "zf_002.pt"
        voice.write_bytes(b"X" * voice.stat().st_size)
        self.assertEqual(self.doctor(*flags)[0], 1)
        (directory / "zf_001.pt").unlink()
        voice.unlink()
        (directory / "unregistered.pt").write_bytes(b"any")
        self.assertEqual(self.doctor(*flags)[0], 1)

    def test_strict_all_accepts_ready_models_and_empty_qwen_voice_registry(self):
        self.install_small_assets("kokoro", voices=("zf_002",))
        self.install_small_assets("qwen3-tts")
        status, output = self.doctor("--strict")
        self.assertEqual(status, 0, output)
        self.assertIn("Qwen3-TTS 克隆音色：0", output)
        self.assertEqual([c.args[0] for c in self.probe.call_args_list], list(cli.DOCTOR_PACKAGES))
        (self.models / "files" / "qwen3-tts" / "model" / "model.safetensors").unlink()
        self.assertEqual(self.doctor("--strict", "--backend", "qwen3-tts")[0], 1)
        self.assertEqual(self.doctor("--strict")[0], 1)

    def test_qwen_incomplete_model_registry_does_not_pass_by_skipping_files(self):
        self.install_small_assets("qwen3-tts")
        path = self.models / "qwen3-tts" / "registry.json"
        registry = json.loads(path.read_text(encoding="utf-8"))
        registry["files"] = [entry for entry in registry["files"] if entry["role"] != "aligner"]
        path.write_text(json.dumps(registry), encoding="utf-8")
        status, output = self.doctor("--strict", "--backend", "qwen3-tts")
        self.assertEqual(status, 1)
        self.assertIn("aligner", output)
