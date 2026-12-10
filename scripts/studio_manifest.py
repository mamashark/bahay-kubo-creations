"""Local manifest validation for the standard Bahay Kubo production profile."""

import hashlib
import json
import re
import struct
import zlib
from datetime import date
from decimal import Decimal
from pathlib import Path

from compile_reel import CUTS_CENTISECONDS, frame_boundaries

ROOT = Path(__file__).resolve().parents[1]
SHOT_IDS = [f"{number:02}" for number in range(1, 9)]
DEFAULT_FIDELITY = "documentary"
DEFAULT_STILL_DIMENSIONS = (1024, 1536)
WORKFLOW_ROUTES = {"A": "multi_reference", "B": "multi_reference", "C": "start_frame"}
H3_PLUGIN_MODEL = "minimax_h3"
H3_PLUGIN_CAPABILITIES = {
    "minimum_seconds": 4,
    "maximum_seconds": 15,
    "reference_limit": 9,
    "resolutions": ["2K"],
    "aspect_ratios": ["9:16"],
    "whole_seconds": True,
    "actual_start_frame": True,
    "actual_end_frame": True,
}
FIDELITY_MODES = (DEFAULT_FIDELITY, "memory_reconstruction", "fictional_storytelling")
EVIDENCE_CATEGORIES = {"photographically_verified", "operator_confirmed", "proposed_reconstruction", "unknown"}
PRESETS = {
    "city": ["Opening landmark", "Local transport", "Everyday street or memory", "Local food",
             "Sunset landmark", "Local gathering", "Nightlife", "Quiet night closer"],
    "pov": ["Establish viewpoint", "Enter the routine", "Recognize a detail", "Interact",
            "Shift the setting", "Shared moment", "Personal beat", "Close the memory"],
    "childhood": ["Arrival", "Familiar route", "Daily ritual", "Snack or meal",
                  "Afternoon change", "Play", "Evening", "Quiet keepsake"],
    "diaspora": ["Place today", "Journey", "Familiar detail", "Food memory",
                 "Change of setting", "Community", "Reflection", "Quiet connection"],
    "culture": ["Establish place", "Arrival", "Preparation", "Material detail",
                "Setting change", "Shared practice", "Gathering", "Quiet closer"],
    "community": ["Open", "Arrive", "Prepare", "Serve", "Shift", "Gather", "Connect", "Close"],
    "memory": ["Opening cue", "Movement", "Familiar place", "Sensory detail",
               "Transition", "Shared moment", "Reflection", "Closing image"],
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def fingerprint(value):
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def project_file(project, name, boundary):
    require(filled(name) and not Path(name).is_absolute(), f"Expected a relative path: {name}")
    path = (project / name).resolve()
    require(path.is_relative_to(boundary.resolve()), f"Path leaves its allowed directory: {name}")
    return path


def asset(project, row, boundary):
    path = project_file(project, row["path"], boundary)
    require(path.is_file(), f"Missing asset: {row['path']}")
    require(digest(path) == row["sha256"], f"Missing or changed SHA-256: {row['path']}")
    return path


def png_size(path):
    with path.open("rb") as stream:
        header = stream.read(33)
    require(
        len(header) == 33 and header[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"
        and zlib.crc32(header[12:29]) == int.from_bytes(header[29:], "big"),
        f"Invalid PNG header: {path.name}",
    )
    return struct.unpack(">II", header[16:24])


def centered_crop(width, height):
    """Largest in-bounds integer 9:16 rectangle at native pixel scale."""
    scale = min(width // 9, height // 16)
    require(scale > 0, "Source PNG is too small for an exact 9:16 crop")
    crop_width, crop_height = 9 * scale, 16 * scale
    return [(width - crop_width) // 2, (height - crop_height) // 2, crop_width, crop_height]


def crop_rect(shot, *, source=None):
    dimensions = shot["still"].get("native_dimensions", DEFAULT_STILL_DIMENSIONS)
    require(isinstance(dimensions, (list, tuple)) and len(dimensions) == 2
            and all(type(value) is int and value > 0 for value in dimensions),
            f"Shot {shot['id']} needs positive integer native still dimensions")
    source_width, source_height = dimensions
    if source is not None:
        actual = png_size(source)
        require(actual == (source_width, source_height),
                f"Shot {shot['id']} still must be {source_width}x{source_height} as specified "
                f"(PNG is {actual[0]}x{actual[1]})")

    rect = shot["render_input"]["crop"]
    require(isinstance(rect, (list, tuple)) and len(rect) == 4 and all(type(value) is int for value in rect),
            f"Shot {shot['id']} needs an integer crop")
    x, y, width, height = rect
    require(
        x >= 0 and y >= 0 and width > 0 and height > 0 and width * 16 == height * 9
        and x + width <= source_width and y + height <= source_height,
        f"Invalid 9:16 crop rectangle in shot {shot['id']}",
    )
    return rect


def reviewed(row, label):
    require(row["status"] == "pass" and filled(row["by"]) and filled(row["note"]),
            f"Human approval missing: {label}")
    date.fromisoformat(row["date"] or "")


def by_id(rows, field, label):
    ids = [row[field] for row in rows]
    require(all(filled(item) for item in ids), f"Missing ID in {label}")
    require(len(ids) == len(set(ids)), f"Duplicate ID in {label}")
    return dict(zip(ids, rows))


def unique_assets(rows, label, check_hashes=True):
    paths = [row["path"] for row in rows]
    require(len(paths) == len(set(paths)), f"Duplicate paths in {label}")
    if check_hashes:
        hashes = [row["sha256"] for row in rows if row["sha256"] is not None]
        require(len(hashes) == len(set(hashes)), f"Duplicate content in {label}")


def project_manifest(project, name):
    local = project_file(project, f"{name}.local.json", project)
    path = local if local.is_file() else project_file(project, f"{name}.json", project)
    return read_json(path)


def load_project(project):
    data = project_manifest(project, "project")
    require(data["schema_version"] == 2, "Unsupported project schema version")
    require(data["preset"] in PRESETS, "Unknown preset")
    require(data.get("reference_fidelity_mode", DEFAULT_FIDELITY) in FIDELITY_MODES,
            "Unknown reference fidelity mode")
    require(data["format"]["profile"] == "standard-12s", "Unsupported timeline profile")
    require(type(data["format"]["fps"]) is int and data["format"]["fps"] > 0, "Invalid project FPS")
    frame_boundaries(data["format"]["fps"])
    shots = by_id(data["shots"], "id", "shots")
    require(list(shots) == SHOT_IDS, "Shots must be 01 through 08 in order")
    require(all(
        [shot["start_cs"], shot["end_cs"]] == list(CUTS_CENTISECONDS[i:i + 2])
        and type(shot["start_cs"]) is int and type(shot["end_cs"]) is int
        for i, shot in enumerate(shots.values())
    ), "Timeline boundaries do not match the fixed cut grid")
    refs = project_manifest(project, "reference-manifest")
    require(refs["schema_version"] == 2, "Unsupported reference schema version")
    references = by_id(refs["references"], "id", "reference manifest")
    unique_assets(references.values(), "reference manifest", check_hashes=False)
    for shot in shots.values():
        ids = shot["reference_ids"]
        require(isinstance(ids, list) and len(ids) == len(set(ids)) and set(ids) <= references.keys(),
                f"Invalid reference mapping for shot {shot['id']}")
        if "reference_evidence" in shot:
            evidence = shot["reference_evidence"]
            require(isinstance(evidence, dict) and evidence.keys() == EVIDENCE_CATEGORIES
                    and all(isinstance(items, list) and all(map(filled, items)) for items in evidence.values()),
                    f"Invalid reference evidence categories in shot {shot['id']}")
        crop_rect(shot)
    return data, shots, references


def validate_sources(project, data, shots, refs, workspace, *, crops=True):
    for field in ("title", "audience", "platform"):
        require(filled(data[field]), f"Brief needs {field}")
    require(filled(data["budget"]["unit"]), "Brief needs a budget unit")
    amount(data["budget"]["ceiling"], "budget ceiling")
    reviewed(data["brief_review"], "brief")
    require({"style", "character", "environment"} <= data["locks"].keys(), "Missing required locks")
    for field, record in data["locks"].items():
        asset(project, record, workspace)
        reviewed(record["review"], f"{field} continuity lock")
    storyboard = data["storyboard"]
    asset(project, storyboard, workspace)
    reviewed(storyboard["review"], "storyboard")
    require(storyboard["scope"] == storyboard_scope(data, shots, refs), "Storyboard approval scope changed")
    for ref in refs.values():
        asset(project, ref, workspace)
        require(filled(ref["provenance"]) and filled(ref["rights"]), f"Reference {ref['id']} lacks provenance or rights")
        reviewed(ref["review"], f"source reference {ref['id']}")
    unique_assets(refs.values(), "source references")
    unique_assets([shot["still"] for shot in shots.values()], "approved stills")
    for key, shot in shots.items():
        if data.get("reference_fidelity_mode", DEFAULT_FIDELITY) != "fictional_storytelling":
            require(any(refs[ref]["role"] == "source" for ref in shot["reference_ids"]),
                    f"Shot {key} has no authentic source reference")
        bg = shot["background_actions"]
        require(isinstance(bg, list) and len(bg) == 2 and bg[0] != bg[1] and all(map(filled, bg)), f"Shot {key} needs two distinct background actions")
        for field in ("scene", "camera", "main_action", "ambient_motion", "lighting", "local_detail"):
            require(filled(shot[field]), f"Shot {key} is missing {field}")
        still = shot["still"]
        path = asset(project, still, project)
        rect = crop_rect(shot, source=path)
        for field in ("visual_review", "character_review", "environment_review"):
            reviewed(still[field], f"shot {key} {field}")
        require(still["scope"] == fingerprint({"still": still["sha256"], "storyboard": storyboard["scope"]}),
                f"Shot {key} still approval scope changed")
        if crops:
            crop = shot["render_input"]
            path = asset(project, crop, project)
            require(png_size(path) == tuple(rect[2:]), f"Shot {key} crop has incorrect dimensions")
            require(crop["scope"] == fingerprint({"source": still["scope"], "crop": rect, "sha256": crop["sha256"]}),
                    f"Shot {key} crop approval scope changed")
            reviewed(crop["review"], f"shot {key} crop safety")
    if crops:
        unique_assets([shot["render_input"] for shot in shots.values()], "render inputs")


def story_fields(shot):
    return {key: value for key, value in shot.items()
            if key not in {"still", "render_input", "selected_clip"}}


def storyboard_scope(data, shots, refs):
    scope = {"storyboard": data["storyboard"]["sha256"],
             "shots": [story_fields(shot) for shot in shots.values()],
             "references": refs, "locks": data["locks"]}
    if "reference_fidelity_mode" in data:
        scope["reference_fidelity_mode"] = data["reference_fidelity_mode"]
    return fingerprint(scope)


def prompt_for(shots, route):
    preserve = (
        "Preserve the attached source's composition, identity, wardrobe, geometry, texture, colour "
        "and baked light. Animate only visible details from the first frame in real time, "
        "with believable weight, foot contact, gravity and wheel rotation where applicable. "
        "Keep motion in frame. No zooms, crossfades, morphs, titles, HUD, speech or music."
    )
    if route == "multi_reference":
        blocks = ["12.00 seconds, vertical 9:16, silent. Eight shots separated by seven instantaneous hard cuts.",
                  preserve, "Preservation order: " + ", ".join(f"@Image {int(key)}" for key in shots) + "."]
    else:
        key = next(iter(shots))
        blocks = [f"Shot {key}. Vertical 9:16, silent, one continuous shot. Begin from the attached starting frame.",
                  preserve]
    for key, shot in shots.items():
        actions = " | ".join([shot["camera"], shot["main_action"], *shot["background_actions"], shot["ambient_motion"]])
        prefix = f"{shot['start_cs'] / 100:.2f}–{shot['end_cs'] / 100:.2f} | " if route == "multi_reference" else ""
        suffix = f" | @Image {int(key)}" if route == "multi_reference" else ""
        blocks.append(prefix + actions + suffix)
    return "\n\n".join(blocks) + "\n"


def amount(value, label):
    require(type(value) in (str, int, float), f"Unknown {label}")
    result = Decimal(str(value))
    require(result.is_finite() and result >= 0, f"Invalid {label}")
    return result


def route_config(request, data):
    config = request["configuration"]
    for field in ("provider", "model", "mode", "attachment_method", "resolution"):
        require(filled(config[field]), f"Missing provider {field}")
    require(config["route"] in ("multi_reference", "start_frame"), "Unsupported provider route")
    require(config["style_sha256"] == data["locks"]["style"]["sha256"], "Route style does not match the approved style")
    require(type(config["tagged_prompt"]) is bool, "Declare whether the interface needs reference chips")
    require(config["route"] == "multi_reference" or not config["tagged_prompt"],
            "Start-frame profile uses the dedicated frame slot")
    return config


def binding_scope(request):
    return fingerprint({field: request[field] for field in (
        "attempt_id", "configuration", "duration_seconds", "aspect_ratio", "audio",
        "prompt", "references", "binding_evidence",
    )})


def quote_scope(request):
    return fingerprint({
        "binding": binding_scope(request),
        "capabilities": request["capabilities"],
        "quote_evidence": request["quote_evidence"],
        "unit": request["cost"]["unit"],
        "quote": request["cost"]["quote"],
    })


def validate_workflow_request(project, request, bindings, duration):
    config = request["configuration"]
    route = config.get("workflow_route")
    require(WORKFLOW_ROUTES.get(route) == config["route"], "Workflow v3 route and render mode disagree")
    require(route == "C" or config["provider"] == "Higgsfield", "Routes A and B require Higgsfield")
    capabilities = request["capabilities"]
    if route == "A":
        require(config["model"] == H3_PLUGIN_MODEL, "Route A supports the MiniMax H3 plugin catalogue entry")
        for field, value in H3_PLUGIN_CAPABILITIES.items():
            require(capabilities.get(field) == value, f"MiniMax H3 plugin catalogue mismatch: {field}")
        require(config["resolution"] == "2K", "MiniMax H3 plugin route requires 2K")
        require(all(filled(row["provider_asset_id"]) for row in bindings.values()),
                "Record every actual plugin reference media ID")
    if capabilities.get("whole_seconds") is True:
        require(duration == duration.to_integral_value(), "Provider duration must be in whole seconds")
    ids = [row["provider_asset_id"] for row in bindings.values() if row["provider_asset_id"] is not None]
    require(all(map(filled, ids)) and len(ids) == len(set(ids)), "Provider media IDs must be distinct when exposed")
    reviewed(request["capability_review"], "current provider surface and model capabilities")
    asset(project, request["binding_evidence"], project)
    asset(project, request["quote_evidence"], project)
    require(request["binding_scope"] == binding_scope(request), "Request binding review scope changed")
    require(request["quote_scope"] == quote_scope(request), "Request quote scope changed")


def validate_request(project, data, shots, request, workspace):
    require(request["schema_version"] == 2 and request["status"] == "ready", "Request must be schema 2 and ready")
    key = request["attempt_id"]
    require(filled(key) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key), "Invalid attempt ID")
    config = route_config(request, data)
    workflow_version = request.get("workflow_version")
    require(workflow_version == 3 or (workflow_version is None and "workflow_route" not in config),
            "Invalid rendering workflow version")
    route = config["route"]
    bindings = by_id(request["references"], "shot_id", "request references")
    if route == "multi_reference":
        require(list(bindings) == SHOT_IDS, "Multi-reference must attach all eight shots in order")
        minimum = Decimal("12")
    else:
        require(len(bindings) == 1 and bindings.keys() <= shots.keys(), "Start-frame request needs one valid shot")
        shot = shots[next(iter(bindings))]
        grid = frame_boundaries(data["format"]["fps"])
        i = SHOT_IDS.index(shot["id"])
        minimum = Decimal(grid[i + 1] - grid[i]) / data["format"]["fps"]
    capabilities = request["capabilities"]
    require(filled(capabilities["documentation"]) and filled(capabilities["pricing_evidence"]),
            "Record provider documentation and current quote evidence")
    date.fromisoformat(capabilities["verified_on"] or "")
    duration = amount(request["duration_seconds"], "request duration")
    require(amount(capabilities["minimum_seconds"], "minimum duration") <= duration
            <= amount(capabilities["maximum_seconds"], "maximum duration"),
            "Request duration exceeds provider limits")
    require(duration >= minimum and (route != "multi_reference" or duration == minimum), "Incorrect render duration")
    require(type(capabilities["reference_limit"]) is int and capabilities["reference_limit"] >= len(bindings),
            "Provider reference limit is insufficient")
    audio_strategy = config.get("audio_strategy", "provider_off")
    silent = audio_strategy == "provider_off" and capabilities["silent"] is True
    strip = (workflow_version == 3 and audio_strategy == "strip_locally"
             and capabilities.get("native_audio") is True)
    require(config["resolution"] in capabilities["resolutions"] and "9:16" in capabilities["aspect_ratios"]
            and request["aspect_ratio"] == "9:16" and request["audio"] == "off" and (silent or strip),
            "Verify provider resolution, vertical aspect ratio and silent output")
    require(route != "start_frame" or capabilities["actual_start_frame"] is True, "Provider lacks actual start-frame support")
    prompt = asset(project, request["prompt"], project).read_text(encoding="utf-8")
    limit = capabilities["prompt_limit"]
    require(type(limit) is int and 0 < len(prompt.strip()) and len(prompt) <= min(limit, 7000), "Prompt is empty or over provider limit")
    labels = []
    for key, row in bindings.items():
        crop = shots[key]["render_input"]
        require((row["path"], row["sha256"]) == (crop["path"], crop["sha256"]), f"Shot {key} maps to the wrong render input")
        if workflow_version == 3:
            require(row.get("crop_approval_scope") == crop["scope"], f"Shot {key} crop approval scope changed")
        require(row["attached_to_request"] is True and row["thumbnail_verified"] is True,
                f"Shot {key} is missing verified request attachment")
        require(filled(row["actual_reference_label"]), f"Shot {key} requires the actual reference slot or chip")
        labels.append(row["actual_reference_label"])
        if config["tagged_prompt"]:
            require(row["all_required_mentions_verified"] is True, f"Shot {key} has unverified prompt mentions")
    require(len(labels) == len(set(labels)), "Duplicate actual reference labels")
    if route == "multi_reference":
        validate_prompt_grid(prompt, config["tagged_prompt"])
    else:
        key = next(iter(bindings))
        require(prompt.startswith(f"Shot {key}. ") and "@Image " not in prompt,
                f"Start-frame motion prompt does not map to shot {key}")
    reviewed(request["binding_review"], "actual provider attachment and mapping")
    if workflow_version == 3:
        validate_workflow_request(project, request, bindings, duration)
    purpose = request["purpose"]
    require(purpose in ("pilot", "production"), "Choose pilot or production")
    if purpose == "production":
        qualification = read_json(project_file(project, request["qualification"], workspace))
        require(qualification["configuration"] == config, "Rendering route changed and needs a new pilot")
        require(qualification["result"] == "pass", "Missing passing route qualification or approved pilot")
        evidence = asset(project, qualification["evidence"], workspace)
        reviewed(qualification["review"], "route qualification")
        if workflow_version == 3 and config["workflow_route"] == "A":
            require(evidence.parent.parent == project / "renders" and evidence.name == "result.json",
                    "Route A qualification requires a registered local pilot result")
            pilot = read_json(evidence.parent / "request.json")
            result = read_json(evidence)
            require(pilot.get("workflow_version") == 3 and pilot["purpose"] == "pilot"
                    and pilot["configuration"] == config and result["attempt_id"] == pilot["attempt_id"]
                    and result["outcome"] == "approved",
                    "Route A needs an approved pilot of this configuration")
            asset(project, result["output"], evidence.parent)
            asset(project, result["visual_evidence"], evidence.parent)
    cost = request["cost"]
    budget = data["budget"]
    require(filled(cost["unit"]) and cost["unit"] == budget["unit"], "Cost unit must match the budget")
    quote = amount(cost["quote"], "quote")
    cap = amount(cost["approved_limit"], "approved cost")
    require(quote <= cap <= amount(budget["ceiling"], "budget ceiling"), "Quote is outside approved budget")
    reviewed(request["spend_review"], "request-specific cost")
    require(request["approval_scope"] == request_scope(request), "Request changed since cost approval")


def validate_prompt_grid(prompt, tagged):
    lines = re.findall(r"^(\d+\.\d\d)–(\d+\.\d\d) \| (.+)$", prompt, re.M)
    expected = [(f"{a / 100:.2f}", f"{b / 100:.2f}") for a, b in zip(CUTS_CENTISECONDS, CUTS_CENTISECONDS[1:])]
    require([(a, b) for a, b, _ in lines] == expected, "Prompt timeline differs from the fixed grid")
    if tagged:
        tags = re.findall(r"@Image (\d+)\b", prompt)
        require(tags == [str(i) for i in range(1, 9)] * 2 and all(
            action.endswith(f" | @Image {i}") for i, (_, _, action) in enumerate(lines, 1)
        ), "Prompt reference mentions differ from the ordered shot mapping")
    else:
        require("@Image " not in prompt, "Remove unbound placeholder tags for this interface")


def request_scope(request):
    return fingerprint({key: value for key, value in request.items() if key not in {"approval_scope", "spend_review"}})
