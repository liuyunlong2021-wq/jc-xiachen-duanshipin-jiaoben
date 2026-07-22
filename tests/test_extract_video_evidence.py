from pathlib import Path
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "extract_video_evidence.py"


def load_module():
    spec = importlib.util.spec_from_file_location("extract_video_evidence", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ExtractVideoEvidenceTest(unittest.TestCase):
    def test_import_has_no_execution_side_effect(self):
        with patch("subprocess.run") as run:
            load_module()
        run.assert_not_called()

    def test_builds_targeted_clip_and_frame_commands(self):
        module = load_module()
        commands = module.build_commands(
            Path("source.mov"),
            Path("evidence"),
            clip_start="00:01:10",
            clip_end="00:01:25",
            frame_times=("00:01:12",),
        )

        self.assertEqual(2, len(commands))
        self.assertIn("00:01:10", commands[0])
        self.assertIn("00:01:25", commands[0])
        self.assertIn("00:01:12", commands[1])
        self.assertTrue(str(commands[0][-1]).endswith("clip.mov"))
        self.assertTrue(str(commands[1][-1]).endswith("frame_001.jpg"))

        webm_commands = module.build_commands(
            Path("source.webm"),
            Path("evidence"),
            clip_start="00:00:01",
            clip_end="00:00:02",
        )
        self.assertTrue(str(webm_commands[0][-1]).endswith("clip.webm"))

        unknown_commands = module.build_commands(
            Path("source.bin"),
            Path("evidence"),
            clip_start="00:00:01",
            clip_end="00:00:02",
        )
        self.assertTrue(str(unknown_commands[0][-1]).endswith("clip.mkv"))

    def test_probe_media_parses_ffprobe_json(self):
        module = load_module()
        completed = subprocess.CompletedProcess(
            args=[], returncode=0, stdout=json.dumps({"format": {"duration": "12.5"}})
        )
        with patch("subprocess.run", return_value=completed) as run:
            metadata = module.probe_media(Path("source.mov"))

        self.assertEqual("12.5", metadata["format"]["duration"])
        self.assertIn("ffprobe", run.call_args.args[0][0])

    def test_cli_requires_input_and_output_and_supports_dry_run(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.mov"
            source.touch()
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    "--output-dir",
                    str(Path(directory) / "out"),
                    "--frame-at",
                    "00:00:03",
                    "--dry-run",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["dry_run"])
        self.assertEqual(1, len(payload["commands"]))

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg is not installed")
    def test_real_webm_clip_keeps_compatible_container(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.webm"
            generated = subprocess.run(
                [
                    shutil.which("ffmpeg"),
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=black:s=64x64:d=1",
                    "-c:v",
                    "libvpx",
                    "-an",
                    str(source),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            if generated.returncode:
                self.skipTest(f"libvpx fixture unavailable: {generated.stderr}")

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    "--output-dir",
                    str(root / "out"),
                    "--clip-start",
                    "00:00:00",
                    "--clip-end",
                    "00:00:00.5",
                ],
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertGreater((root / "out" / "clip.webm").stat().st_size, 0)

            extensionless = root / "source-no-extension"
            shutil.copyfile(source, extensionless)
            second = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(extensionless),
                    "--output-dir",
                    str(root / "out-extensionless"),
                    "--clip-start",
                    "00:00:00",
                    "--clip-end",
                    "00:00:00.5",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(0, second.returncode, second.stderr)
            self.assertGreater(
                (root / "out-extensionless" / "clip.mkv").stat().st_size, 0
            )


if __name__ == "__main__":
    unittest.main()
