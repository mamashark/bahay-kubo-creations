"""Frame-level regression tests using synthetic sources."""

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from compile_reel import FFMPEG, frame_boundaries, probe
from conform_reel import retime_plan

SOURCE_CUTS = [0, 32, 56, 97, 154, 193, 225, 269, 294]


class ConformTest(unittest.TestCase):
    def test_integer_frame_selection_keeps_endpoints_and_handles_one_frame(self):
        plan = retime_plan([0, 4, 5, 9], [0, 3, 6, 7], Fraction(24), 24, Fraction("0.15"))
        self.assertEqual([shot["selected_source_frames"] for shot in plan], [[0, 2, 3], [4, 4, 4], [5]])
        self.assertEqual([shot["repeated_frames"] for shot in plan], [0, 2, 0])
        self.assertEqual([shot["dropped_frames"] for shot in plan], [1, 0, 3])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg and FFprobe required")
    def test_detect_correct_and_conform_at_the_suki_cut_grid(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            source = home / "original.mp4"
            output = home / "master.mp4"
            plan_path = home / "plan.json"
            toggles = "+".join(f"gte(N,{frame})" for frame in SOURCE_CUTS[1:-1])
            luma = f"if(mod({toggles},2),185,24)+mod(N,31)"
            subprocess.run(
                [*FFMPEG, "-f", "lavfi", "-i", f"nullsrc=s=36x64:r=24,geq=lum='{luma}':cb=128:cr=128",
                 "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", "12.25",
                 "-c:v", "libx264", "-qp", "0", "-c:a", "aac", str(source)], check=True,
            )
            original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            cli = [sys.executable, "-B", str(SCRIPTS / "conform_reel.py"), str(source)]
            output_args = ["--output", str(output)]
            cuts = ["--source-cuts", *map(str, SOURCE_CUTS)]
            plan = subprocess.run([*cli, *cuts, "--report", str(plan_path)], check=True, capture_output=True, text=True)
            data = json.loads(plan.stdout)
            self.assertEqual(data, json.loads(plan_path.read_text()))
            self.assertEqual(data["operator_source_boundaries"], SOURCE_CUTS)
            self.assertTrue(set(SOURCE_CUTS) <= set(data["detected_source_boundaries"]))
            self.assertEqual(data["target_boundaries"], frame_boundaries(24))
            self.assertEqual([shot["shot_id"] for shot in data["shots"] if shot["substantial_speed_change"]],
                             ["04", "05", "08"])
            self.assertEqual(data["source"]["stream_types"], ["video", "audio"])

            for args, message in (
                (output_args, "explicit operator-reviewed"),
                ([*output_args, *cuts[:-1], "295"], "exclusive decoded frame count"),
                ([*output_args, *cuts], "substantial speed changes in shots 04, 05, 08"),
            ):
                with self.subTest(message=message):
                    failure = subprocess.run([*cli, *args], capture_output=True, text=True)
                    self.assertNotEqual(failure.returncode, 0)
                    self.assertIn(message, failure.stderr)
                    self.assertFalse(output.exists())

            result = subprocess.run([*cli, *output_args, *cuts, "--threshold", "0.60", "--approve-speed-changes"],
                                    check=True, capture_output=True, text=True)
            report = json.loads(result.stdout)
            self.assertEqual(report, json.loads(output.with_suffix(".conform.local.json").read_text()))
            self.assertEqual(report["output"]["verified_boundaries"], frame_boundaries(24))
            self.assertTrue(report["output"]["frame_mapping_verified"])
            self.assertEqual(report["output"]["scene_check"]["missing_expected_cuts"], [])
            self.assertEqual(report["output"]["scene_check"]["extra_detected_cuts"], [])
            streams = probe(output)
            self.assertEqual(len(streams), 1)
            self.assertEqual(streams[0]["codec_type"], "video")
            self.assertEqual((streams[0]["width"], streams[0]["height"]), (36, 64))
            self.assertEqual(int(streams[0]["nb_read_frames"]), 288)
            self.assertEqual(Fraction(streams[0]["avg_frame_rate"]), 24)
            self.assertEqual(streams[0]["duration_ts"] * Fraction(streams[0]["time_base"]), 12)
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), original_hash)
            duplicate = subprocess.run([*cli, *output_args, *cuts, "--approve-speed-changes"],
                                       capture_output=True, text=True)
            self.assertNotEqual(duplicate.returncode, 0)
            self.assertIn("new output and report paths", duplicate.stderr)

            target_30 = home / "master-30.mp4"
            run_30 = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "conform_reel.py"), str(output),
                 "--source-cuts", *map(str, frame_boundaries(24)), "--fps", "30",
                 "--output", str(target_30)],
                check=True, capture_output=True, text=True,
            )
            result_30 = json.loads(run_30.stdout)["output"]
            self.assertEqual(result_30["decoded_frames"], 360)
            self.assertEqual(result_30["verified_boundaries"], frame_boundaries(30))
            self.assertEqual(result_30["duration_seconds"], 12)


if __name__ == "__main__":
    unittest.main()
