#!/usr/bin/env python3
"""Detect and conform eight shots from one local render to the Studio cut grid."""

import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from compile_reel import FFMPEG, frame_boundaries, probe


def video_info(path):
    streams = probe(path)
    videos = [stream for stream in streams if stream["codec_type"] == "video"]
    if len(videos) != 1:
        raise ValueError("Supply a file with exactly one video stream.")
    video = videos[0]
    if int(video.get("nb_read_frames", 0)) <= 0 or Fraction(video["avg_frame_rate"]) <= 0:
        raise ValueError("Source must have decoded frames and a positive frame rate.")
    return video, [stream["codec_type"] for stream in streams]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_frame_clock(path, video):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames", "-show_entries",
         "frame=best_effort_timestamp", "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    timestamps = [int(frame["best_effort_timestamp"]) for frame in json.loads(result.stdout)["frames"]]
    ticks_per_frame = 1 / (Fraction(video["avg_frame_rate"]) * Fraction(video["time_base"]))
    if (len(timestamps) != int(video["nb_read_frames"])
            or any(left >= right for left, right in zip(timestamps, timestamps[1:]))
            or any(abs(pts - timestamps[0] - index * ticks_per_frame) > 1 for index, pts in enumerate(timestamps))):
        raise ValueError("Source frame timestamps do not follow a constant frame clock.")


def detect_cuts(path, threshold):
    filters = (f"settb=1/1,setpts=N,select='gte(scene,{float(threshold)})',"
               "metadata=mode=print:key=lavfi.scene_score:file=-:direct=1")
    result = subprocess.run(
        [*FFMPEG, "-xerror", "-noautorotate", "-i", str(path), "-map", "0:V:0", "-an", "-vf", filters,
         "-fps_mode", "passthrough", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    )
    return [{"frame": int(frame), "score": float(score)} for frame, score in re.findall(
        r"(?m)^frame:\s*\d+\s+pts:\s*(\d+)[^\n]*\nlavfi\.scene_score=([0-9.]+)$", result.stdout
    )]


def retime_plan(source_cuts, target_cuts, source_fps, target_fps, review_threshold):
    lengths = zip(source_cuts, source_cuts[1:], target_cuts, target_cuts[1:])
    plan = []
    for shot_id, (start, end, target_start, target_end) in enumerate(lengths, 1):
        kept = target_end - target_start
        available = end - start
        speed = Fraction(available * target_fps, kept) / source_fps
        indices = [start]
        if kept > 1:
            intervals = kept - 1
            indices = [start + (2 * index * (available - 1) + intervals) // (2 * intervals)
                       for index in range(kept)]
        plan.append({
            "shot_id": f"{shot_id:02}",
            "source_frames": [start, end],
            "target_frames": [target_start, target_end],
            "speed_ratio": str(speed),
            "speed_percent": round(100 * float(speed), 2),
            "selected_source_frames": indices,
            "dropped_frames": available - len(set(indices)),
            "repeated_frames": kept - len(set(indices)),
            "substantial_speed_change": abs(speed - 1) >= review_threshold,
        })
    return plan


def retime_filters(plan, fps):
    inputs = "".join(f"[s{i}]" for i in range(len(plan)))
    filters = [f"[0:v:0]split={len(plan)}{inputs}"]
    for i, shot in enumerate(plan):
        start, end = shot["source_frames"]
        target_start, target_end = shot["target_frames"]
        available, kept = end - start, target_end - target_start
        filter_chain = f"[s{i}]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS"
        if kept == 1:
            filter_chain += ",trim=end_frame=1"
        elif available == 1:
            filter_chain += f",tpad=stop_mode=clone:stop={kept - 1}"
        else:
            # Frame s starts at its nearest-neighbour midpoint on the target clock.
            # The extra clone establishes the EOF timestamp without entering the kept span.
            filter_chain += (f",tpad=stop_mode=clone:stop=1,settb=1/{2 * (available - 1) * fps},"
                             f"setpts='max(0,(2*N-1)*{kept - 1})',fps={fps}:start_time=0:round=up,"
                             f"trim=end_frame={kept}")
        filters.append(f"{filter_chain},settb=1/{fps},setpts=N[v{i}]")
    outputs = "".join(f"[v{i}]" for i in range(len(plan)))
    filters.append(f"{outputs}concat=n={len(plan)}:v=1:a=0,settb=1/{fps},setpts=N[video]")
    return ";".join(filters)


def frame_hashes(path, pixel_format):
    result = subprocess.run(
        [*FFMPEG, "-xerror", "-noautorotate", "-i", str(path), "-map", "0:V:0", "-an",
         "-c:v", "rawvideo", "-threads:v", "1", "-pix_fmt", f"+{pixel_format}",
         "-fps_mode", "passthrough", "-f", "framehash", "-"],
        check=True, capture_output=True, text=True,
    )
    return [line.rsplit(",", 1)[-1].strip() for line in result.stdout.splitlines()
            if line and not line.startswith("#")]


def cut_report(detected, expected):
    measured = {row["frame"] for row in detected}
    return {
        "detections": detected,
        "missing_expected_cuts": sorted(set(expected) - measured),
        "extra_detected_cuts": sorted(measured - set(expected)),
    }


def describe_video(video, stream_types):
    frame_count = int(video["nb_read_frames"])
    fps = Fraction(video["avg_frame_rate"])
    container_duration = video.get("duration_ts")
    duration = (int(container_duration) * Fraction(video["time_base"]) if container_duration is not None
                else frame_count / fps)
    return {
        "resolution": [video["width"], video["height"]],
        "pixel_format": video["pix_fmt"],
        "frame_rate": str(fps),
        "decoded_frames": frame_count,
        "duration_seconds": float(duration),
        "duration_basis": "video stream timestamps" if container_duration is not None else "decoded frames and frame rate",
        "stream_types": stream_types,
    }


def write_report(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".conform-report-", dir=path.parent) as temp:
        candidate = Path(temp) / "report.json"
        candidate.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        os.link(candidate, path)


def conform(source, output, report_path, source_video, target, fps, plan, threshold, report):
    output.parent.mkdir(parents=True, exist_ok=True)
    pixel_format = source_video["pix_fmt"]
    source_hashes = frame_hashes(source, pixel_format)
    if len(source_hashes) != int(source_video["nb_read_frames"]):
        raise ValueError("Source frame hashes do not match the probed decoded count.")
    with TemporaryDirectory(prefix=".conform-", dir=output.parent) as temp:
        candidate = Path(temp) / "master.mp4"
        subprocess.run(
            [*FFMPEG, "-xerror", "-noautorotate", "-i", str(source), "-filter_complex", retime_filters(plan, fps),
             "-map", "[video]", "-an", "-c:v", "libx264", "-qp", "0", "-pix_fmt", f"+{pixel_format}",
             "-fps_mode", "passthrough", "-enc_time_base", f"1:{fps}",
             "-video_track_timescale", str(fps * 1000), "-movflags", "+faststart", str(candidate)],
            check=True,
        )
        video, stream_types = video_info(candidate)
        check_frame_clock(candidate, video)
        info = describe_video(video, stream_types)
        duration = int(video["duration_ts"]) * Fraction(video["time_base"])
        if (info["resolution"] != [source_video["width"], source_video["height"]] or info["pixel_format"] != pixel_format
                or info["decoded_frames"] != target[-1] or Fraction(info["frame_rate"]) != fps or duration != 12
                or stream_types != ["video"]):
            raise ValueError("Master failed resolution, format, clock, duration, decoded frame count or silence checks.")
        expected = [source_hashes[index] for shot in plan for index in shot["selected_source_frames"]]
        if frame_hashes(candidate, pixel_format) != expected:
            raise ValueError("Master frames do not match the planned source selections at every frame and cut.")
        if sha256(source) != report["source"]["sha256"]:
            raise ValueError("Source changed during conform.")
        report["output"] = {
            **info, "file": output.name, "sha256": sha256(candidate), "frame_mapping_verified": True,
            "verified_boundaries": target, "scene_check": cut_report(detect_cuts(candidate, threshold), target[1:-1]),
        }
        os.link(candidate, output)
        try:
            write_report(report_path, report)
        except OSError:
            output.unlink()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--source-cuts", nargs=9, type=int, metavar="FRAME",
                        help="Operator-reviewed boundaries in decoded source frames, including zero and exclusive end.")
    parser.add_argument("--fps", type=int, help="Target storyboard frame rate. Defaults to the integer source rate.")
    parser.add_argument("--threshold", type=Fraction, default=Fraction("0.30"), help="FFmpeg scene score threshold.")
    parser.add_argument("--review-threshold", type=Fraction, default=Fraction("0.15"),
                        help="Absolute speed change requiring review, as a fraction of normal speed.")
    parser.add_argument("--approve-speed-changes", action="store_true", help="Acknowledge flagged shot speeds after review.")
    parser.add_argument("--output", type=Path, help="New silent MP4. Without it, only inspect or plan.")
    parser.add_argument("--report", type=Path, help="New JSON report. Defaults beside the output when conforming.")
    args = parser.parse_args()
    try:
        if not (0 < args.threshold <= 1 and 0 < args.review_threshold < 1):
            raise ValueError("Choose positive thresholds with scene threshold at most 1 and speed threshold below 1.")
        if args.output and (args.source_cuts is None or args.output.suffix.lower() != ".mp4"):
            raise ValueError("Conforming requires explicit operator-reviewed --source-cuts and a new .mp4 output.")
        report_path = args.report
        if args.output and report_path is None:
            report_path = args.output.with_suffix(".conform.local.json")
        paths = [path for path in (args.output, report_path) if path is not None]
        if (len({path.resolve() for path in [args.source, *paths]}) != len(paths) + 1
                or any(path.exists() or path.is_symlink() for path in paths)):
            raise ValueError("Source, output and report must be distinct, with new output and report paths.")

        source_hash = sha256(args.source)
        source_video, source_streams = video_info(args.source)
        check_frame_clock(args.source, source_video)
        source_fps = Fraction(source_video["avg_frame_rate"])
        if args.fps is None and source_fps.denominator != 1:
            raise ValueError("Specify a whole-number target --fps for a fractional source rate.")
        fps = args.fps if args.fps is not None else int(source_fps)
        target = frame_boundaries(fps)
        source_count = int(source_video["nb_read_frames"])
        detections = detect_cuts(args.source, args.threshold)
        report = {
            "source": {**describe_video(source_video, source_streams), "file": args.source.name,
                       "sha256": source_hash},
            "scene_threshold": float(args.threshold),
            "detected_source_boundaries": [0, *[row["frame"] for row in detections], source_count],
            "source_detections": detections,
            "target_fps": fps,
            "target_boundaries": target,
        }
        if args.source_cuts is not None:
            cuts = args.source_cuts
            if cuts[0] != 0 or cuts[-1] != source_count or any(a >= b for a, b in zip(cuts, cuts[1:])):
                raise ValueError("Source cuts must increase strictly from zero to the exclusive decoded frame count.")
            plan = retime_plan(cuts, target, source_fps, fps, args.review_threshold)
            report.update(operator_source_boundaries=cuts, shots=plan, method="nearest source frame; no interpolation",
                          substantial_speed_threshold=float(args.review_threshold),
                          substantial_speed_changes_acknowledged=args.approve_speed_changes)
            flagged = [shot["shot_id"] for shot in plan if shot["substantial_speed_change"]]
            if args.output and flagged and not args.approve_speed_changes:
                raise ValueError(f"Review substantial speed changes in shots {', '.join(flagged)} before conforming.")
        if args.output:
            conform(args.source, args.output, report_path, source_video, target, fps, plan, args.threshold, report)
        else:
            if sha256(args.source) != source_hash:
                raise ValueError("Source changed during inspection.")
            if report_path:
                write_report(report_path, report)
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Conform failed: {error}\n")


if __name__ == "__main__":
    main()
