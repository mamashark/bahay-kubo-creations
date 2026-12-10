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
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from compile_reel import FFMPEG, frame_boundaries, probe
import studio
from studio_manifest import (
    PRESETS, SHOT_IDS, binding_scope, digest, fingerprint, load_project, png_size, quote_scope,
    read_json, request_scope, storyboard_scope, validate_request, validate_sources,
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

    def workflow_request(self, key="plugin-pilot"):
        self.cli("prepare-v3", "example", key, "--route", "A", "--untagged")
        path = self.project / f"private/workflow-v3/{key}/request.local.json"
        request = read_json(path)
        request.update(status="ready", capability_review=PASS, binding_review=PASS, spend_review=PASS)
        request["configuration"].update(mode="Fixture reference mode", attachment_method="Fixture ordered IDs",
                                        audio_strategy="strip_locally")
        request["capabilities"].update(documentation="Fixture catalogue", verified_on=PASS["date"],
                                       pricing_evidence="Fixture live quote", prompt_limit=5000, native_audio=True)
        request["cost"].update(quote="3", approved_limit="4")
        for field in ("binding_evidence", "quote_evidence"):
            evidence = path.with_name(field + ".txt")
            evidence.write_text(f"Synthetic {field}", encoding="utf-8")
            request[field] = {"path": evidence.relative_to(self.project).as_posix(), "sha256": digest(evidence)}
        for index, row in enumerate(request["references"], 1):
            row.update(provider_asset_id=f"asset-{index}", actual_reference_label=f"slot {index}",
                       thumbnail_verified=True, attached_to_request=True, uploaded_to_library=True)
        request["binding_scope"] = binding_scope(request)
        request["quote_scope"] = quote_scope(request)
        request["approval_scope"] = request_scope(request)
        write(path, request)
        return path.relative_to(self.project).as_posix(), request

    def test_scaffold_all_presets_and_draft_status(self):
        for preset in PRESETS:
            self.cli("new", preset, "--preset", preset, "--title", preset)
            data, shots, _ = load_project(self.root / preset)
            self.assertEqual(list(shots), SHOT_IDS)
            self.assertEqual(data["preset"], preset)
        self.cli("status", "example", error="Brief needs audience")
        self.cli("new", "example", "--preset", "city", "--title", "Overwrite", error="File exists")

    def test_reference_fidelity_modes_and_legacy_scope(self):
        self.cli("new", "memory", "--preset", "pov", "--title", "Memory",
                 "--fidelity", "memory_reconstruction")
        data, _, _ = load_project(self.root / "memory")
        self.assertEqual(data["reference_fidelity_mode"], "memory_reconstruction")

        legacy = deepcopy(self.data)
        del legacy["reference_fidelity_mode"]
        baseline = storyboard_scope(legacy, self.shots, self.refs)
        legacy["reference_fidelity_mode"] = "documentary"
        self.assertNotEqual(baseline, storyboard_scope(legacy, self.shots, self.refs))
        self.data["reference_fidelity_mode"] = "unknown"
        self.save()
        self.cli("status", "example", error="Unknown reference fidelity mode")
        self.data["reference_fidelity_mode"] = "memory_reconstruction"
        self.shots["01"]["reference_evidence"]["wrong_category"] = ["fixture"]
        self.save()
        self.cli("status", "example", error="Invalid reference evidence categories")

    def test_fictional_shot_can_use_approved_spec_without_source_photo(self):
        self.approve_sources()
        self.shots["01"]["reference_ids"] = []
        self.refresh_story()
        with self.assertRaisesRegex(ValueError, "no authentic source reference"):
            self.sources()
        self.data["reference_fidelity_mode"] = "fictional_storytelling"
        self.refresh_story()
        # A fictional scene clears the source gate but still needs a reviewed still.
        self.shots["01"]["still"]["visual_review"] = dict(PASS, status="pending")
        with self.assertRaisesRegex(ValueError, "visual_review"):
            self.sources()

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

    def test_native_dimensions_must_match_png_and_bound_the_crop(self):
        self.approve_sources()
        shot = self.shots["06"]
        still = shot["still"]
        crop = shot["render_input"]
        still["native_dimensions"] = [941, 1672]
        crop["crop"] = [2, 4, 936, 1664]
        self.save()
        self.cli("status", "example", error="PNG is 1024x1536")

        for rectangle in ([6, 4, 936, 1664], [2, 9, 936, 1664], [2, 4, 937, 1664]):
            with self.subTest(rectangle=rectangle):
                crop["crop"] = rectangle
                self.save()
                self.cli("scopes", "example", error="Invalid 9:16 crop rectangle in shot 06")

    def test_crop_plan_uses_actual_dimensions_and_preserves_exact_portrait(self):
        source = self.project / "stills" / "06.png"
        for width, height, rectangle in (
            (1024, 1536, [80, 0, 864, 1536]),
            (941, 1672, [2, 4, 936, 1664]),
            (900, 1600, [0, 0, 900, 1600]),
            (900, 1580, [9, 6, 882, 1568]),
        ):
            with self.subTest(width=width, height=height):
                png(source, 1, width, height)
                path = source.relative_to(self.root).as_posix()
                before = digest(source)
                self.assertEqual(json.loads(self.cli("crop-plan", path)),
                                 {"native_dimensions": [width, height], "crop": rectangle})
                self.assertEqual(digest(source), before)
        png(source, 1, 8, 16)
        self.cli("crop-plan", source.relative_to(self.root).as_posix(), error="too small")

    @unittest.skipUnless(MEDIA, "FFmpeg and FFprobe required")
    def test_crop_and_validate_nondefault_native_dimensions(self):
        self.approve_sources()
        cases = (
            ("06", [941, 1672], [2, 4, 936, 1664]),
            ("08", [900, 1600], [0, 0, 900, 1600]),
        )
        for key, dimensions, rectangle in cases:
            shot = self.shots[key]
            still = shot["still"]
            crop = shot["render_input"]
            path = self.project / still["path"]
            png(path, int(key), *dimensions)
            still.update(native_dimensions=dimensions, sha256=digest(path))
            still["scope"] = fingerprint({"still": still["sha256"], "storyboard": self.data["storyboard"]["scope"]})
            crop["crop"] = rectangle
            target = self.project / crop["path"]
            target.unlink()
            self.save()
            self.cli("crop", "example", key)
            self.assertEqual(png_size(target), tuple(rectangle[2:]))
            self.assertEqual(digest(path), still["sha256"])
            crop["sha256"] = digest(target)
            crop["scope"] = fingerprint({"source": still["scope"], "crop": rectangle, "sha256": crop["sha256"]})
        self.save()
        output = self.cli("scopes", "example")
        for key, _, _ in cases:
            self.assertIn(f"{key} render_input.scope {self.shots[key]['render_input']['scope']}", output)
        self.cli("status", "example")
        self.cli("validate", "example")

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

    def test_workflow_handoffs_and_draft_gates(self):
        self.cli("prepare-v3", "example", "unapproved", "--route", "A", error="Brief needs audience")
        self.approve_sources()
        self.cli("prompts", "example")
        for route, keys, args in (("A", SHOT_IDS, ["--untagged"]), ("B", SHOT_IDS, []),
                                  ("C", ["06"], ["--shot", "06"])):
            with self.subTest(route=route):
                key = f"handoff-{route.lower()}"
                self.cli("prepare-v3", "example", key, "--route", route, *args)
                directory = self.project / f"private/workflow-v3/{key}"
                with ZipFile(directory / "render-ready.zip") as bundle:
                    self.assertEqual(bundle.namelist(), ["prompt.txt", *[f"inputs/{s}.png" for s in keys],
                                                         "references.json"])
                    manifest = json.loads(bundle.read("references.json"))
                    self.assertEqual(manifest, read_json(directory / "references.json"))
                    self.assertEqual([row["shot_id"] for row in manifest["references"]], keys)
                    for row in manifest["references"]:
                        self.assertEqual(bundle.read(row["archive_path"]), (self.project / row["local_path"]).read_bytes())
                        self.assertEqual(row["sha256"], self.shots[row["shot_id"]]["render_input"]["sha256"])
                request = read_json(directory / "request.local.json")
                self.assertEqual(request["status"], "draft")
                self.assertTrue(all(not row["attached_to_request"] for row in request["references"]))
                self.assertIsNone(request["cost"]["quote"])
        self.cli("prepare-v3", "example", "handoff-a", "--route", "A", error="new private package ID")

    def test_workflow_binding_quote_and_catalogue_changes(self):
        self.approve_sources()
        self.cli("prompts", "example")
        path, request = self.workflow_request()
        self.cli("validate", "example", "--request", path)
        checks = (
            ("references", 0, "attached_to_request", False, "missing verified request attachment"),
            ("references", 0, "provider_asset_id", None, "actual plugin reference media ID"),
            ("references", 0, "provider_asset_id", "asset-2", "must be distinct"),
            ("references", 0, "provider_asset_id", "different", "binding review scope changed"),
            ("configuration", None, "model", "different", "MiniMax H3 plugin catalogue entry"),
            ("capabilities", None, "reference_limit", 8, "catalogue mismatch"),
            ("cost", None, "quote", "3.5", "quote scope changed"),
        )
        for group, index, field, value, failure in checks:
            with self.subTest(field=field, value=value):
                changed = deepcopy(request)
                row = changed[group] if index is None else changed[group][index]
                row[field] = value
                with self.assertRaisesRegex(ValueError, failure):
                    self.gate(changed)

    @unittest.skipUnless(MEDIA, "FFmpeg and FFprobe required")
    def test_workflow_submission_reconciliation_results_and_qualification(self):
        self.approve_sources()
        self.cli("prompts", "example")
        path, pilot = self.workflow_request()
        key = pilot["attempt_id"]
        second_path, second = self.workflow_request("production")
        self.cli("register", "example", path)
        attempt = self.project / "renders" / key
        self.assertEqual(digest(attempt / "binding-evidence.evidence"), pilot["binding_evidence"]["sha256"])
        self.cli("register", "example", second_path, error="Reconcile submission")
        receipt = {"workflow_version": 3, "attempt_id": key, "request_scope": pilot["approval_scope"],
                   "state": "ambiguous", "provider_job_id": None, "review": PASS}
        receipt_path = self.project / "submission.local.json"
        write(receipt_path, receipt)
        self.cli("submission", "example", receipt_path.name, key)
        self.cli("register", "example", second_path, error="Reconcile submission")
        receipt.update(state="submitted", provider_job_id="job-1")
        write(receipt_path, receipt)
        self.cli("submission", "example", receipt_path.name, key)
        self.cli("submission", "example", receipt_path.name, key, error="already recorded")
        self.assertIn("A | submitted | job-1", self.cli("history", "example"))

        output = attempt / "candidate.mp4"
        self.make_clip(output, 24, 288, 120)
        result = {"schema_version": 2, "attempt_id": key, "outcome": "approved",
                  "provider_job_id": "wrong-job", "actual_cost": "3", "review": PASS,
                  "output": {"path": output.relative_to(self.project).as_posix(), "sha256": digest(output)}}
        result_path = self.project / "result.local.json"
        write(result_path, result)
        self.cli("result", "example", result_path.name, key, error="Result job ID does not match")
        evidence = attempt / "visual.local.json"
        checks = [{"shot_id": row["shot_id"], "source_sha256": row["sha256"], "review": PASS}
                  for row in pilot["references"]]
        assessment = {"output_sha256": digest(output), "review_fps": 24,
                      "observed_boundaries": frame_boundaries(24), "shots": checks}
        write(evidence, assessment)
        result.update(provider_job_id="job-1", visual_evidence={"path": evidence.relative_to(self.project).as_posix(),
                                                               "sha256": digest(evidence)})
        write(result_path, result)
        checks[0]["source_sha256"] = "wrong-crop"
        write(evidence, assessment)
        result["visual_evidence"]["sha256"] = digest(evidence)
        write(result_path, result)
        self.cli("result", "example", result_path.name, key, error="different source crop")
        checks[0]["source_sha256"] = pilot["references"][0]["sha256"]
        write(evidence, assessment)
        result["visual_evidence"]["sha256"] = digest(evidence)
        write(result_path, result)
        self.cli("result", "example", result_path.name, key)
        self.assertIn("Actual 3 | Reserved or unknown 0", self.cli("costs", "example"))

        approved = attempt / "result.json"
        qualification_path = self.project / "qualification.local.json"
        write(qualification_path, {"configuration": second["configuration"], "result": "pass", "review": PASS,
                                   "evidence": {"path": approved.relative_to(self.project).as_posix(),
                                                "sha256": digest(approved)}})
        second.update(purpose="production", qualification=qualification_path.name)
        second["approval_scope"] = request_scope(second)
        write(self.project / second_path, second)
        self.cli("register", "example", second_path)
        receipt.update(attempt_id="production", request_scope=second["approval_scope"])
        write(receipt_path, receipt)
        self.cli("submission", "example", receipt_path.name, "production", error="already belongs to another attempt")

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
            if fps == 24:
                observed = grid.copy()
                observed[1] += 1
                directory = self.root / "observed-cuts"
                subprocess.run([sys.executable, "-B", str(script), str(target), str(directory),
                                "--fps", str(fps), "--cuts", *map(str, observed)],
                               check=True, capture_output=True)
                self.assertTrue((directory / f"shot-02-first-f{observed[1]:04}.png").is_file())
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
