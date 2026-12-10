"""Synthetic local fixtures. Their reviews and provider records are fictional."""

from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from compile_reel import FFMPEG, frame_boundaries, probe
import studio
from studio_manifest import (
    PRESETS, SHOT_IDS, digest, fingerprint, load_project, png_size, read_json,
    request_scope, storyboard_scope, validate_request, validate_sources,
)

PASS = {"status": "pass", "by": "Synthetic tester", "date": "2026-01-01", "note": "Fixture only"}
MEDIA = shutil.which("ffmpeg") and shutil.which("ffprobe")


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def png(path, value, width, height):
    def chunk(name, content):
        return struct.pack(">I", len(content)) + name + content + struct.pack(">I", zlib.crc32(name + content))

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    pixels = zlib.compress((b"\x00" + bytes([value]) * width) * height)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", pixels) + chunk(b"IEND", b""))


class StudioTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / "example"
        studio.new_project(self.project, "A story", "city")
        self.data, self.shots, self.refs = load_project(self.project)

    def cli(self, *args, error=None):
        out = StringIO()
        with patch.object(studio, "ROOT", self.root), patch.object(sys, "argv", ["studio.py", *args]), redirect_stdout(out), redirect_stderr(out):
            if error:
                with self.assertRaises(SystemExit) as failure:
                    studio.main()
                self.assertEqual(failure.exception.code, 1)
                self.assertIn(error, out.getvalue())
            else:
                studio.main()
        return out.getvalue()

    def approve_sources(self):
        self.data.update(audience="Test audience", platform="Test screen", brief_review=PASS,
                         budget={"unit": "credits", "ceiling": "10"})
        for lock in [*self.data["locks"].values(), self.data["storyboard"]]:
            lock.update(sha256=digest(self.project / lock["path"]), review=PASS)
        shared = self.root / "shared.txt"
        shared.write_text("Shared source fixture", encoding="utf-8")
        self.refs["source"] = dict(id="source", role="source", path="../shared.txt", sha256=digest(shared),
                                   provenance="Test source", rights="Synthetic fixture", review=PASS)
        for key, shot in self.shots.items():
            shot.update(scene="Scene", lighting="Daylight", local_detail="Fixture", camera="Hold",
                        main_action="Step", background_actions=["Walk", "Turn"], ambient_motion="Fabric stirs",
                        reference_ids=["source"])
        self.refresh_story()
        for index, shot in enumerate(self.shots.values(), 1):
            still = shot["still"]
            crop = shot["render_input"]
            png(self.project / still["path"], index, 1024, 1536)
            png(self.project / crop["path"], index, 864, 1536)
            still.update(sha256=digest(self.project / still["path"]), visual_review=PASS,
                         character_review=PASS, environment_review=PASS)
            still["scope"] = fingerprint({"still": still["sha256"], "storyboard": self.data["storyboard"]["scope"]})
            crop.update(sha256=digest(self.project / crop["path"]), review=PASS)
            crop["scope"] = fingerprint({"source": still["scope"], "crop": crop["crop"], "sha256": crop["sha256"]})
        self.save()

    def refresh_story(self):
        self.data["storyboard"]["scope"] = storyboard_scope(self.data, self.shots, self.refs)

    def save(self):
        write(self.project / "project.json", self.data)
        write(self.project / "reference-manifest.json", {"schema_version": 2, "references": list(self.refs.values())})

    def request(self, route="multi_reference"):
        with redirect_stdout(StringIO()):
            studio.write_prompts(self.project, self.shots, False)
        request = read_json(studio.TEMPLATES / "render-request.json")
        request.update(attempt_id="test-01", status="ready", qualification="qualification.local.json",
                       binding_review=PASS.copy(), spend_review=PASS.copy(), cost=dict(unit="credits", quote="5", approved_limit="6"))
        request["configuration"].update(provider="Fictional provider", model="fixture", mode="fixture", resolution="2K",
                                        route=route, tagged_prompt=route == "multi_reference",
                                        attachment_method="request tray", style_sha256=self.data["locks"]["style"]["sha256"])
        request["capabilities"].update(documentation="Test docs", pricing_evidence="Synthetic quote",
                                       verified_on=PASS["date"], minimum_seconds=1, maximum_seconds=12,
                                       reference_limit=8, resolutions=["2K"], aspect_ratios=["9:16"],
                                       silent=True, actual_start_frame=True, prompt_limit=7000)
        if route == "start_frame":
            request["references"] = request["references"][:1]
            request["duration_seconds"] = 2
            request["prompt"]["path"] = "workflow-v2/motion-prompts/01.txt"
        request["prompt"]["sha256"] = digest(self.project / request["prompt"]["path"])
        for row in request["references"]:
            shot = self.shots[row["shot_id"]]
            row.update(shot["render_input"], attached_to_request=True, thumbnail_verified=True,
                       all_required_mentions_verified=True, actual_reference_label=f"chip {shot['id']}")
            for field in ("crop", "review", "scope"):
                del row[field]
        request["approval_scope"] = request_scope(request)
        evidence = self.project / "qa-report.md"
        write(self.project / request["qualification"], dict(configuration=request["configuration"],
              result="pass", evidence={"path": evidence.name, "sha256": digest(evidence)}, review=PASS))
        return request

    def sources(self):
        validate_sources(self.project, self.data, self.shots, self.refs, self.root)

    def gate(self, request):
        validate_request(self.project, self.data, self.shots, request, self.root)

    def test_scaffold_all_presets_and_draft_status(self):
        for preset in PRESETS:
            self.cli("new", preset, "--preset", preset, "--title", preset)
            data, shots, _ = load_project(self.root / preset)
            self.assertEqual(list(shots), SHOT_IDS)
            self.assertEqual(data["preset"], preset)
        self.cli("status", "example", error="Brief needs audience")
        self.cli("new", "example", "--preset", "city", "--title", "Overwrite", error="File exists")

    def test_duplicate_ids_mapping_and_bad_timeline(self):
        shot = self.shots["02"]
        shot["id"] = "01"
        self.save()
        with self.assertRaisesRegex(ValueError, "Duplicate ID"):
            load_project(self.project)
        shot.update(id="02", start_cs=135)
        self.save()
        with self.assertRaisesRegex(ValueError, "Timeline"):
            load_project(self.project)
        shot.update(start_cs=134, reference_ids=["absent"])
        self.save()
        with self.assertRaisesRegex(ValueError, "Invalid reference mapping"):
            load_project(self.project)

    def test_missing_duplicate_content_and_changed_hash(self):
        self.approve_sources()
        self.sources()
        row = self.shots["08"]["still"]
        path = self.project / row["path"]
        path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing asset"):
            self.sources()
        png(path, 9, 1024, 1536)
        with self.assertRaisesRegex(ValueError, "changed SHA-256"):
            self.sources()
        row["sha256"] = self.shots["07"]["still"]["sha256"]
        with self.assertRaisesRegex(ValueError, "Duplicate content"):
            self.sources()

    def test_dimensions_crop_and_continuity_reviews(self):
        self.approve_sources()
        shot = self.shots["01"]
        crop = shot["render_input"]
        saved = deepcopy(shot)
        for row, field, reason in [
            (crop, "review", "crop safety"),
            (shot["still"], "character_review", "character_review"),
            (shot["still"], "environment_review", "environment_review"),
        ]:
            row[field] = dict(PASS, status="pending")
            with self.assertRaisesRegex(ValueError, reason):
                self.sources()
            row[field] = PASS
        path = self.project / crop["path"]
        png(path, 10, 800, 1400)
        crop["sha256"] = digest(path)
        with self.assertRaisesRegex(ValueError, "incorrect dimensions"):
            self.sources()
        shot.update(saved)
        still = shot["still"]
        path = self.project / still["path"]
        png(path, 3, 864, 1536)
        still["sha256"] = digest(path)
        with self.assertRaisesRegex(ValueError, "1024x1536"):
            self.sources()

    def test_changed_story_scope_and_external_reference(self):
        self.approve_sources()
        self.shots["01"]["camera"] = "Pan"
        with self.assertRaisesRegex(ValueError, "Storyboard approval scope changed"):
            self.sources()
        self.refs["source"]["path"] = "../../outside"
        self.refresh_story()
        with self.assertRaisesRegex(ValueError, "Path leaves"):
            self.sources()

    def test_multi_binding_cost_and_qualification(self):
        self.approve_sources()
        request = self.request()
        self.gate(request)
        modifications = [
            (lambda r: r["references"][0].update(uploaded_to_library=True, attached_to_request=False), "missing verified request attachment"),
            (lambda r: r["references"][1].update(path=r["references"][0]["path"]), "wrong render input"),
            (lambda r: r["references"][1].update(actual_reference_label="chip 01"), "Duplicate actual reference labels"),
            (lambda r: r["references"][2].update(all_required_mentions_verified=False), "unverified prompt mentions"),
            (lambda r: r["spend_review"].update(status="pending"), "request-specific cost"),
            (lambda r: r["cost"].update(approved_limit=None), "Unknown approved cost"),
            (lambda r: r["configuration"].update(model="other model"), "needs a new pilot"),
            (lambda r: r.update(attempt_id="changed"), "changed since cost approval"),
        ]
        for change, reason in modifications:
            with self.subTest(reason=reason):
                candidate = deepcopy(request)
                change(candidate)
                with self.assertRaisesRegex(ValueError, reason):
                    self.gate(candidate)
        path = self.project / request["qualification"]
        qualification = read_json(path)
        qualification["result"] = "fail"
        write(path, qualification)
        with self.assertRaisesRegex(ValueError, "passing route qualification"):
            self.gate(request)
        request.update(purpose="pilot", qualification=None)
        request["approval_scope"] = request_scope(request)
        self.gate(request)

    def test_start_frame_requires_actual_support(self):
        self.approve_sources()
        request = self.request("start_frame")
        self.gate(request)
        wrong = deepcopy(request)
        wrong["prompt"]["path"] = "workflow-v2/motion-prompts/02.txt"
        wrong["prompt"]["sha256"] = digest(self.project / wrong["prompt"]["path"])
        with self.assertRaisesRegex(ValueError, "does not map to shot"):
            self.gate(wrong)
        request["capabilities"]["actual_start_frame"] = False
        with self.assertRaisesRegex(ValueError, "actual start-frame"):
            self.gate(request)

    def test_request_cli_cost_reservations_and_results(self):
        self.approve_sources()
        request = self.request()
        write(self.project / "request.local.json", request)
        self.cli("validate", "example", "--request", "request.local.json")
        self.cli("register", "example", "request.local.json")
        self.assertIn("Reserved or unknown 6", self.cli("costs", "example"))
        second = dict(request, attempt_id="test-02")
        second["approval_scope"] = request_scope(second)
        write(self.project / "request.local.json", second)
        self.cli("validate", "example", "--request", "request.local.json", error="Cumulative charges")
        write(self.project / "result.local.json", dict(schema_version=2, attempt_id="test-01",
              actual_cost=None, outcome="rejected", output={"path": None}, review=PASS))
        self.cli("result", "example", "result.local.json", "test-01")
        self.assertIn("Actual 0 | Reserved or unknown 6", self.cli("costs", "example"))
        write(self.project / "settlement.local.json", dict(schema_version=2, attempt_id="test-01",
              unit="credits", actual_cost="2", review=PASS))
        self.cli("settle", "example", "settlement.local.json", "test-01")
        self.assertIn("Actual 2 | Reserved or unknown 0", self.cli("costs", "example"))
        self.assertTrue((self.project / "renders/test-01/prompt.txt").is_file())
        self.cli("register", "example", "request.local.json")
        self.cli("result", "example", "result.local.json", "test-01", error="File exists")

    @unittest.skipUnless(MEDIA, "FFmpeg and FFprobe required")
    def test_crop_and_prompt_cli(self):
        self.approve_sources()
        crop = self.project / self.shots["01"]["render_input"]["path"]
        crop.unlink()
        self.cli("crop", "example", "01")
        self.assertEqual(png_size(crop), (864, 1536))
        self.cli("crop", "example", "01", error="Crop already exists")
        shot = self.shots["01"]
        row = shot["render_input"]
        row["sha256"] = digest(crop)
        row["scope"] = fingerprint({"source": shot["still"]["scope"], "crop": row["crop"], "sha256": row["sha256"]})
        self.save()
        self.cli("prompts", "example", "--untagged")
        self.assertNotIn("@Image", (self.project / "workflow-v2/video-prompt.txt").read_text())
        self.cli("prompts", "example", error="prompt already exists")

    def test_grid(self):
        self.assertEqual(frame_boundaries(24), [0, 32, 55, 91, 138, 171, 204, 248, 288])
        self.assertEqual(frame_boundaries(30), [0, 40, 69, 114, 172, 213, 255, 310, 360])

    @unittest.skipUnless(MEDIA, "FFmpeg and FFprobe required")
    def test_assembly_pixels_on_both_sides_of_each_cut_and_short_clip(self):
        self.approve_sources()
        size = "36x64"
        for fps in (24, 30):
            grid = frame_boundaries(fps)
            self.data["format"].update(fps=fps, assembly_size=size)
            for i, shot in enumerate(self.shots.values()):
                row = shot["selected_clip"]
                path = self.project / row["path"]
                self.make_clip(path, fps, grid[i + 1] - grid[i], 20 + i * 28)
                row.update(sha256=digest(path), review=PASS)
                row["scope"] = fingerprint({"clip": row["sha256"], "render_input": shot["render_input"]["scope"],
                                            "format": self.data["format"]})
            self.save()
            output = f"exports/v2/{fps}.mp4"
            self.cli("compile", "example", "--output", output, "--size", size)
            target = self.project / output
            self.assertEqual(len(probe(target)), 1)
            raw = subprocess.check_output([*FFMPEG, "-i", str(target), "-pix_fmt", "gray", "-f", "rawvideo", "-"])
            frames = raw[::36 * 64]
            self.assertEqual(len(frames), grid[-1])
            for i, (start, end) in enumerate(zip(grid, grid[1:])):
                self.assertTrue(all(abs(frame - (20 + i * 28)) <= 2 for frame in frames[start:end]))
            review = self.root / f"review-{fps}"
            script = studio.ROOT / "scripts/review_frames.py"
            subprocess.run([sys.executable, "-B", str(script), str(target), str(review), "--fps", str(fps)], check=True, capture_output=True)
            self.assertEqual(len(list(review.glob("*.png"))), 24)
            self.assertTrue((review / f"shot-08-last-f{grid[-1] - 1:04}.png").is_file())
        shot = self.shots["08"]
        row = shot["selected_clip"]
        path = self.project / row["path"]
        self.make_clip(path, fps, grid[-1] - grid[-2] - 1, 200)
        row["sha256"] = digest(path)
        row["scope"] = fingerprint({"clip": row["sha256"], "render_input": shot["render_input"]["scope"],
                                    "format": self.data["format"]})
        self.save()
        self.cli("compile", "example", "--output", "exports/v2/short.mp4", "--size", size,
                 error="Shot 08")
        self.assertFalse((self.project / "exports/v2/short.mp4").exists())
        review_failure = subprocess.run([sys.executable, "-B", str(script), str(path), str(self.root / "short-review"),
                                         "--fps", str(fps), "--shot", "8"], check=False, capture_output=True, text=True)
        self.assertEqual(review_failure.returncode, 1)
        self.assertIn("ends before", review_failure.stderr)
        self.assertFalse((self.root / "short-review").exists())

    @staticmethod
    def make_clip(path, fps, length, shade):
        subprocess.run([*FFMPEG, "-y", "-f", "lavfi", "-i", f"color=0x{shade:02x}{shade:02x}{shade:02x}:s=36x64:r={fps}",
                        "-frames:v", str(length), "-c:v", "libx264", str(path)], check=True)


if __name__ == "__main__":
    unittest.main()
