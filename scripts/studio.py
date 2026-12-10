#!/usr/bin/env python3
"""Scaffold, inspect and verify a local Bahay Kubo production."""

import argparse
from contextlib import contextmanager
from copy import deepcopy
from decimal import InvalidOperation
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from compile_reel import CUTS_CENTISECONDS, FFMPEG, compile_reel, frame_boundaries
from studio_manifest import (
    DEFAULT_FIDELITY, FIDELITY_MODES, PRESETS, ROOT, SHOT_IDS, WORKFLOW_ROUTES, amount, asset, binding_scope,
    centered_crop, crop_rect, digest, fingerprint, png_size, quote_scope,
    load_project, project_file, prompt_for, read_json, request_scope, require, reviewed,
    storyboard_scope, validate_request, validate_sources,
)
from studio_workflow import (
    prepare_handoff, submission_path, submission_record, valid_attempt_id, validate_workflow_result,
)

TEMPLATES = ROOT / "templates"


def save_json(path, data):
    with TemporaryDirectory(prefix=".manifest-", dir=path.parent) as temp:
        draft = Path(temp) / path.name
        draft.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                         encoding="utf-8")
        os.link(draft, path)


def new_project(destination, title, preset, fidelity=DEFAULT_FIDELITY):
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", destination.name), "Use a lowercase hyphenated project slug")
    destination.mkdir(parents=True, exist_ok=False)
    data = read_json(TEMPLATES / "project.json")
    data.update(project_id=destination.name, title=title, preset=preset, reference_fidelity_mode=fidelity)
    base = read_json(TEMPLATES / "shot-template.json")
    for i, key in enumerate(SHOT_IDS):
        shot = deepcopy(base)
        shot.update(id=key, start_cs=CUTS_CENTISECONDS[i], end_cs=CUTS_CENTISECONDS[i + 1], beat=PRESETS[preset][i])
        shot["still"]["path"] = f"stills/{key}.png"
        shot["render_input"]["path"] = f"render-inputs/{key}.png"
        shot["selected_clip"]["path"] = f"clips/{key}.mp4"
        data["shots"].append(shot)
    save_json(destination / "project.json", data)
    for name in ("reference-manifest.json", "storyboard.md", "character.md", "environment.md",
                 "style-board.md", "approval-checklist.md", "qa-report.md"):
        shutil.copyfile(TEMPLATES / name, destination / name)
    shutil.copyfile(TEMPLATES / "still-prompt.md", destination / "still-prompts.md")
    for folder in ("references", "stills", "render-inputs", "clips", "exports/v2", "workflow-v2/motion-prompts"):
        directory = destination / folder
        directory.mkdir(parents=True)
        (directory / ".gitkeep").touch()


def show_scopes(data, shots, references):
    story = storyboard_scope(data, shots, references)
    print(f"storyboard.scope {story}")
    for key, shot in shots.items():
        still = fingerprint({"still": shot["still"]["sha256"], "storyboard": story})
        crop = fingerprint({"source": still, "crop": crop_rect(shot), "sha256": shot["render_input"]["sha256"]})
        clip = fingerprint({"clip": shot["selected_clip"]["sha256"], "render_input": crop,
                            "format": data["format"]})
        print(f"{key} still.scope {still}")
        print(f"{key} render_input.scope {crop}")
        print(f"{key} selected_clip.scope {clip}")


def prepare_crop(project, shot):
    source = asset(project, shot["still"], project)
    target = project_file(project, shot["render_input"]["path"], project)
    require(source != target and target.is_relative_to(project / "render-inputs") and target.suffix == ".png",
            "Use a new PNG inside render-inputs for the crop")
    require(not target.exists(), f"Crop already exists: {target.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    x, y, width, height = crop_rect(shot, source=source)
    with TemporaryDirectory(prefix=".crop-", dir=target.parent) as temp:
        candidate = Path(temp) / "crop.png"
        subprocess.run([*FFMPEG, "-i", str(source), "-vf", f"crop={width}:{height}:{x}:{y}:exact=1",
                        "-frames:v", "1", str(candidate)], check=True)
        os.link(candidate, target)
    print(f"{target.relative_to(project)}  {digest(target)}")


def write_prompts(project, shots, untagged):
    workflow = project / "workflow-v2"
    files = {f"motion-prompts/{key}.txt": prompt_for({key: shot}, "start_frame") for key, shot in shots.items()}
    master = prompt_for(shots, "multi_reference")
    if untagged:
        master = re.sub(r"^Preservation order: .*\n\n| \| @Image \d+(?=$)", "", master, flags=re.M)
    files["video-prompt.txt"] = master
    require(all(len(text) <= 7000 for text in files.values()), "Draft exceeds 7,000 characters")
    require(not any(project_file(project, f"workflow-v2/{name}", project).exists() for name in files),
            "Motion prompt already exists. Save revisions separately")
    for name, text in files.items():
        path = project_file(project, f"workflow-v2/{name}", project)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as file:
            file.write(text)
    print(f"Wrote {len(files)} motion drafts in {workflow.relative_to(project)}. Review visible details and bind the actual request.")


@contextmanager
def ledger(project):
    home = project_file(project, "renders", project)
    home.mkdir(exist_ok=True)
    with (home / ".ledger.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield home


def ledger_totals(home, unit):
    actual = reserved = amount(0, "zero")
    for path in sorted(home.glob("*/request.json")):
        cost = read_json(path)["cost"]
        require(cost["unit"] == unit, "Recorded attempts use a different budget unit")
        result = path.with_name("result.json")
        settlement = path.with_name("settlement.json")
        if settlement.is_file():
            result = settlement
        entry = read_json(result) if result.is_file() else {}
        if entry.get("actual_cost") is None:
            reserved += amount(cost["approved_limit"], "reserved attempt cost")
        else:
            actual += amount(entry["actual_cost"], "recorded cost")
    return actual, reserved


def validate_reservation(project, data, request, home):
    for path in home.glob("*/request.json"):
        previous = read_json(path)
        if previous.get("workflow_version") == 3:
            receipt = submission_record(path.parent)
            require(receipt and receipt["state"] != "ambiguous",
                    f"Reconcile submission for {previous['attempt_id']} before reserving another attempt")
    actual, reserved = ledger_totals(home, data["budget"]["unit"])
    cap = amount(request["cost"]["approved_limit"], "approved cost")
    require(actual + reserved + cap <= amount(data["budget"]["ceiling"], "budget ceiling"),
            "Cumulative charges and reservations exceed budget")
    attempt = project_file(project, f"renders/{request['attempt_id']}", project)
    require(not attempt.exists(), "Attempt already reserved. A retry requires a new request and approval")
    return attempt


def register(project, data, request):
    with ledger(project) as home:
        attempt = validate_reservation(project, data, request, home)
        with TemporaryDirectory(prefix=".register-", dir=home) as temp:
            draft = Path(temp) / "attempt"
            draft.mkdir()
            prompt = asset(project, request["prompt"], project)
            shutil.copyfile(prompt, draft / "prompt.txt")
            require(digest(draft / "prompt.txt") == request["prompt"]["sha256"], "Prompt changed during registration")
            if request.get("workflow_version") == 3:
                for field in ("binding_evidence", "quote_evidence"):
                    evidence = request[field]
                    source = asset(project, evidence, project)
                    copy = draft / (field.replace("_", "-") + ".evidence")
                    shutil.copyfile(source, copy)
                    require(digest(copy) == evidence["sha256"], f"{field} changed during registration")
            save_json(draft / "request.json", request)
            draft.rename(attempt)
    print("Saved a local request snapshot and cost reservation. Manual submission remains subject to your authorization.")


def record_result(project, key, result):
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key), "Invalid attempt ID")
    with ledger(project):
        attempt = project_file(project, f"renders/{key}", project)
        request = read_json(attempt / "request.json")
        require(result["schema_version"] == 2 and result["attempt_id"] == request["attempt_id"], "Result does not match the attempt")
        require(result["outcome"] in ("approved", "rejected", "failed", "cancelled"), "Invalid attempt outcome")
        reviewed(result["review"], "attempt outcome and cost record")
        if result["actual_cost"] is not None:
            actual = amount(result["actual_cost"], "actual cost")
            require(result["outcome"] != "cancelled" or actual == 0, "Cancelled reservations can close only at verified zero charge")
        output = None
        if result["outcome"] == "approved" or result["output"]["path"] is not None:
            output = asset(project, result["output"], attempt)
        if request.get("workflow_version") == 3:
            validate_workflow_result(project, attempt, request, result, output)
        save_json(attempt / "result.json", result)
    print("Saved local attempt result.")


def settle_attempt(project, key, settlement):
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key), "Invalid attempt ID")
    with ledger(project):
        attempt = project_file(project, f"renders/{key}", project)
        request = read_json(attempt / "request.json")
        result = read_json(attempt / "result.json")
        require(result["actual_cost"] is None, "Attempt already has a verified actual cost")
        require(settlement["schema_version"] == 2 and settlement["attempt_id"] == key
                and settlement["unit"] == request["cost"]["unit"], "Settlement does not match the attempt and cost unit")
        cost = amount(settlement["actual_cost"], "actual cost")
        require(result["outcome"] != "cancelled" or cost == 0, "Cancelled reservations can close only at verified zero charge")
        reviewed(settlement["review"], "actual charge")
        save_json(attempt / "settlement.json", settlement)
    print("Saved the verified charge and released the reservation.")


def record_submission(project, key, event):
    require(valid_attempt_id(key), "Invalid attempt ID")
    with ledger(project) as home:
        attempt = project_file(project, f"renders/{key}", project)
        request = read_json(attempt / "request.json")
        save_json(submission_path(home, attempt, request, event), event)
    print("Saved local submission evidence.")


def show_history(home):
    print("Attempt | Route | Submission | Job ID | Outcome | Quote | Actual | Reserved | Unit")
    for path in sorted(home.glob("*/request.json")):
        request = read_json(path)
        receipt = submission_record(path.parent)
        result_path = path.with_name("result.json")
        settlement_path = path.with_name("settlement.json")
        result = read_json(result_path) if result_path.is_file() else {}
        settlement = read_json(settlement_path) if settlement_path.is_file() else result
        cost = request["cost"]
        actual = settlement.get("actual_cost")
        status = "unrecorded" if request.get("workflow_version") == 3 else "legacy"
        job = receipt["provider_job_id"] if receipt else None
        row = (
            request["attempt_id"], request["configuration"].get("workflow_route", "v2"),
            receipt["state"] if receipt else status, job or "-",
            result.get("outcome", "-"), cost["quote"], actual if actual is not None else "unknown",
            cost["approved_limit"] if actual is None else 0, cost["unit"],
        )
        print(" | ".join(map(str, row)))


def compile_approved(project, data, shots, output, size):
    width, height = map(int, size.lower().split("x"))
    require(min(width, height) >= 2 and width % 2 == height % 2 == 0 and width * 16 == height * 9,
            "Use positive even 9:16 dimensions")
    require(output.suffix.lower() == ".mp4" and output.is_relative_to(project / "exports"),
            "Choose a new .mp4 inside exports")
    require(data["format"]["assembly_size"] == size, "Requested size differs from the approved assembly format")
    clips = []
    for key, shot in shots.items():
        row = shot["selected_clip"]
        reviewed(row["review"], f"shot {key} clip, its opening frame, crop and usable span")
        require(row["scope"] == fingerprint({"clip": row["sha256"], "render_input": shot["render_input"]["scope"],
                                             "format": data["format"]}), f"Shot {key} clip scope changed")
        clips.append(asset(project, row, project))
    require(len({digest(path) for path in clips}) == len(clips), "Duplicate selected clips")
    fps = data["format"]["fps"]
    compile_reel(clips, output, frame_boundaries(fps), fps, width, height)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="Create a draft from a preset")
    new.add_argument("project")
    new.add_argument("--preset", choices=PRESETS, required=True)
    new.add_argument("--title", required=True)
    new.add_argument("--fidelity", choices=FIDELITY_MODES, default=DEFAULT_FIDELITY)
    hash_args = commands.add_parser("hash", help="Hash a local workspace file")
    hash_args.add_argument("file")
    crop_plan = commands.add_parser("crop-plan", help="Calculate a centered 9:16 crop for a local PNG")
    crop_plan.add_argument("file")
    for name in ("status", "scopes", "crop", "prompts", "request-scope", "binding-scope", "quote-scope",
                 "prepare-v3", "validate", "register", "submission", "result", "settle", "history", "costs", "compile"):
        sub = commands.add_parser(name)
        sub.add_argument("project")
        if name in ("request-scope", "binding-scope", "quote-scope", "register", "submission", "result", "settle"):
            sub.add_argument("manifest")
        if name == "validate":
            sub.add_argument("--request")
        if name in ("submission", "result", "settle"):
            sub.add_argument("attempt_id")
        if name == "crop":
            sub.add_argument("shot", choices=SHOT_IDS)
        if name in ("prompts", "prepare-v3"):
            sub.add_argument("--untagged", action="store_true")
        if name == "prepare-v3":
            sub.add_argument("package_id")
            sub.add_argument("--route", choices=WORKFLOW_ROUTES, required=True)
            sub.add_argument("--shot", choices=SHOT_IDS)
            sub.add_argument("--prompt", help="Project-relative motion prompt")
        if name == "compile":
            sub.add_argument("--output", required=True, help="Path relative to the project")
            sub.add_argument("--size", default="1080x1920")
    args = parser.parse_args()
    action = args.command
    try:
        if action == "hash":
            print(digest(project_file(ROOT, args.file, ROOT)))
            return
        if action == "crop-plan":
            dimensions = png_size(project_file(ROOT, args.file, ROOT))
            print(json.dumps({"native_dimensions": dimensions, "crop": centered_crop(*dimensions)}))
            return
        project = project_file(ROOT, args.project, ROOT)
        require(project != ROOT, "Choose a project directory inside the workspace")
        if action == "new":
            new_project(project, args.title, args.preset, args.fidelity)
            print(f"Created draft at {project.relative_to(ROOT)}.")
            return
        data, shots, refs = load_project(project)
        if action == "scopes":
            show_scopes(data, shots, refs)
            return
        scopes = {"request-scope": request_scope, "binding-scope": binding_scope, "quote-scope": quote_scope}
        if action in scopes:
            print(scopes[action](read_json(project_file(project, args.manifest, project))))
            return
        if action == "history":
            show_history(project_file(project, "renders", project))
            return
        if action == "costs":
            actual, reserved = ledger_totals(project / "renders", data["budget"]["unit"])
            print(f"Actual {actual} | Reserved or unknown {reserved} | Ceiling {data['budget']['ceiling']} | Unit {data['budget']['unit']}")
            return
        updates = {"submission": record_submission, "result": record_result, "settle": settle_attempt}
        if action in updates:
            updates[action](project, args.attempt_id, read_json(project_file(project, args.manifest, project)))
            return
        validate_sources(project, data, shots, refs, ROOT, crops=action != "crop")
        if action == "crop":
            prepare_crop(project, shots[args.shot])
        elif action == "prompts":
            write_prompts(project, shots, args.untagged)
        elif action == "prepare-v3":
            directory = prepare_handoff(project, data, shots, args.package_id, args.route, args.shot,
                                        args.prompt, args.untagged, TEMPLATES / "render-request.json")
            print(f"Prepared local handoff in {directory}. Upload, binding, quote and submission are separate gates.")
        elif action == "compile":
            compile_approved(project, data, shots, project_file(project, args.output, project), args.size)
            print(f"Saved silent master {args.output}. Inspect the actual cuts and motion.")
        elif action == "register" or (action == "validate" and args.request):
            path = args.manifest if action == "register" else args.request
            request = read_json(project_file(project, path, project))
            validate_request(project, data, shots, request, ROOT)
            if action == "register":
                register(project, data, request)
            else:
                validate_reservation(project, data, request, project_file(project, "renders", project))
                print("Local request checks passed. Attachment and visual evidence are operator attestations.")
        else:
            print("Local source checks passed. Provider readiness and final approval are separate gates.")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, InvalidOperation, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Studio check: {error}\n")


if __name__ == "__main__":
    main()
