"""Local Workflow v3 handoffs and provider evidence. No network operations."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from compile_reel import frame_boundaries, probe
from studio_manifest import (
    H3_PLUGIN_CAPABILITIES, H3_PLUGIN_MODEL, WORKFLOW_ROUTES, asset, by_id, digest,
    filled, project_file, read_json, require, reviewed, validate_prompt_grid,
)


def valid_attempt_id(key):
    return isinstance(key, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) is not None


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def prepare_handoff(project, data, shots, key, route, shot_id, prompt_name, untagged, template):
    require(valid_attempt_id(key), "Invalid package and attempt ID")
    fallback = route == "C"
    require((shot_id in shots) if fallback else shot_id is None, "Select exactly one --shot for Route C")
    selected = {shot_id: shots[shot_id]} if fallback else shots
    prompt_name = prompt_name or ("workflow-v2/motion-prompts/" + shot_id + ".txt"
                                  if fallback else "workflow-v2/video-prompt.txt")
    source_prompt = project_file(project, prompt_name, project)
    prompt = source_prompt.read_text(encoding="utf-8")
    if untagged and not fallback:
        prompt = re.sub(r"^Preservation order: .*\n\n| \| @Image \d+(?=$)", "", prompt, flags=re.M)
    tagged = not (fallback or untagged)
    require(0 < len(prompt.strip()) and len(prompt) <= 7000, "Motion prompt is empty or over 7,000 characters")
    if fallback:
        require(prompt.startswith(f"Shot {shot_id}. ") and "@Image " not in prompt,
                "Motion prompt must match the selected starting-frame shot")
    else:
        validate_prompt_grid(prompt, tagged)

    destination = project_file(project, f"private/workflow-v3/{key}", project)
    require(destination.is_relative_to(project / "private") and not destination.exists(),
            "Use a new private package ID")
    directory = destination.relative_to(project)
    destination.parent.mkdir(parents=True, exist_ok=True)
    draft = read_json(template)
    draft.update(workflow_version=3, attempt_id=key, purpose="pilot", duration_seconds=None if fallback else 12,
                 binding_evidence={"path": None, "sha256": None}, binding_scope=None,
                 quote_evidence={"path": None, "sha256": None}, quote_scope=None,
                 capability_review=deepcopy(draft["binding_review"]))
    draft["configuration"].update(
        workflow_route=route, route=WORKFLOW_ROUTES[route],
        provider=None if fallback else "Higgsfield",
        model=H3_PLUGIN_MODEL if route == "A" else None,
        resolution="2K" if route == "A" else None,
        audio_strategy=None, tagged_prompt=tagged, style_sha256=data["locks"]["style"]["sha256"],
    )
    if route == "A":
        draft["capabilities"].update(deepcopy(H3_PLUGIN_CAPABILITIES))
    draft["cost"]["unit"] = data["budget"]["unit"]
    row_template = draft["references"][0]
    draft["references"] = []
    fps = data["format"]["fps"]
    grid = frame_boundaries(fps)
    manifest = {"workflow_version": 3, "project_id": data["project_id"], "route": route,
                "aspect_ratio": "9:16", "duration_seconds": 12, "fps": fps,
                "frame_boundaries": grid, "prompt": {}, "references": []}

    with TemporaryDirectory(prefix=".handoff-", dir=destination.parent) as temp:
        stage = Path(temp) / "handoff"
        stage.mkdir()
        prompt_file = stage / "prompt.txt"
        prompt_file.write_text(prompt, encoding="utf-8")
        draft["prompt"] = {"path": (directory / "prompt.txt").as_posix(), "sha256": digest(prompt_file)}
        manifest["prompt"] = {"archive_path": "prompt.txt", "sha256": draft["prompt"]["sha256"]}
        with ZipFile(stage / "render-ready.zip", "x", ZIP_DEFLATED) as bundle:
            bundle.write(prompt_file, "prompt.txt")
            for slot, (shot, values) in enumerate(selected.items(), 1):
                crop = values["render_input"]
                path = asset(project, crop, project)
                content = path.read_bytes()
                require(hashlib.sha256(content).hexdigest() == crop["sha256"],
                        f"Render input changed during packaging: {shot}")
                entry = f"inputs/{shot}.png"
                bundle.writestr(entry, content)
                index = int(shot) - 1
                manifest["references"].append({
                    "slot": slot, "shot_id": shot, "archive_path": entry, "local_path": crop["path"],
                    "sha256": crop["sha256"], "dimensions": crop["crop"][2:],
                    "crop_approval_scope": crop["scope"], "timeline_frames": grid[index:index + 2],
                    "logical_marker": f"@Image {slot}" if tagged else None,
                })
                row = dict(row_template, shot_id=shot, path=crop["path"], sha256=crop["sha256"],
                           crop_approval_scope=crop["scope"])
                draft["references"].append(row)
            manifest_text = json_text(manifest)
            bundle.writestr("references.json", manifest_text)
        (stage / "references.json").write_text(manifest_text, encoding="utf-8")
        (stage / "request.local.json").write_text(json_text(draft), encoding="utf-8")
        stage.rename(destination)
    return directory


def submission_record(attempt):
    for name in ("submission-resolution.json", "submission.json"):
        path = attempt / name
        if path.is_file():
            return read_json(path)
    return None


def submission_path(home, attempt, request, event):
    require(request.get("workflow_version") == 3 and event.get("workflow_version") == 3
            and event["attempt_id"] == request["attempt_id"], "Submission record does not match the v3 reservation")
    require(event["request_scope"] == request["approval_scope"], "Submission record does not match the approved request scope")
    state = event["state"]
    require(state in ("submitted", "ambiguous", "not_submitted"), "Unknown submission state")
    reviewed(event["review"], "provider submission or reconciliation")
    job = event["provider_job_id"]
    if state == "submitted":
        require(filled(job), "Record the provider's actual generation job ID")
        for path in home.glob("*/request.json"):
            if path.parent == attempt:
                continue
            receipt = submission_record(path.parent)
            require(not receipt or receipt["provider_job_id"] != job
                    or read_json(path)["configuration"]["provider"] != request["configuration"]["provider"],
                    "Provider job ID already belongs to another attempt")
    else:
        require(job is None, "A provider job ID requires a submitted receipt")
    previous = submission_record(attempt)
    if previous is None:
        return attempt / "submission.json"
    require(previous["state"] == "ambiguous" and state != "ambiguous",
            "Submission is already recorded; only ambiguity can be reconciled")
    return attempt / "submission-resolution.json"


def validate_workflow_result(project, attempt, request, result, output):
    receipt = submission_record(attempt)
    require(receipt and receipt["state"] != "ambiguous", "Reconcile submission before recording a result")
    require("provider_job_id" in result and result["provider_job_id"] == receipt["provider_job_id"],
            "Result job ID does not match the recorded submission")
    if receipt["state"] == "not_submitted":
        require(result["outcome"] == "cancelled", "An unsubmitted attempt can only be cancelled")
    if result["outcome"] != "approved":
        return
    require(any(stream["codec_type"] == "video" for stream in probe(output)),
            "An approved candidate must contain a video stream")
    assessment = read_json(asset(project, result["visual_evidence"], attempt))
    require(assessment["output_sha256"] == result["output"]["sha256"], "Visual evidence refers to a different output")
    reviews = by_id(assessment["shots"], "shot_id", "visual review shots")
    require(list(reviews) == [row["shot_id"] for row in request["references"]],
            "Visual evidence must cover all bound shots in order")
    fps = assessment["review_fps"]
    cuts = assessment["observed_boundaries"]
    require(type(fps) is int and fps > 0 and isinstance(cuts, list) and len(cuts) == len(reviews) + 1
            and all(type(frame) is int and frame >= 0 for frame in cuts)
            and all(start < end for start, end in zip(cuts, cuts[1:])),
            "Visual evidence needs observed frame boundaries at the recorded review FPS")
    for row in request["references"]:
        review = reviews[row["shot_id"]]
        require(review["source_sha256"] == row["sha256"], "Visual evidence refers to a different source crop")
        reviewed(review["review"], f"visual fidelity for shot {row['shot_id']}")
