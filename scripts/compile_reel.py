#!/usr/bin/env python3
"""Compile eight local shots on the City Reel Studio 12-second cut grid."""

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


CUTS_CENTISECONDS = (0, 134, 230, 380, 573, 711, 849, 1033, 1200)
DEFAULT_FPS = 24
FFMPEG = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin"]


def frame_boundaries(fps):
    """Round absolute cut times to the nearest frame, rounding ties up."""
    if fps < 1:
        raise ValueError("Select a positive whole-number frame rate.")
    boundaries = [(time * fps + 50) // 100 for time in CUTS_CENTISECONDS]
    if any(start >= end for start, end in zip(boundaries, boundaries[1:])):
        raise ValueError(f"{fps} fps leaves an empty shot on the cut grid.")
    return boundaries


def probe(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-count_frames",
            "-show_entries",
            "stream=codec_type,width,height,pix_fmt,avg_frame_rate,nb_read_frames,time_base,duration_ts",
            "-of", "json", str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)["streams"]


def compile_reel(clips, output, boundaries, fps, width, height):
    if output.exists() or output.is_symlink():
        raise ValueError(f"Output already exists: {output}")
    for clip in clips:
        if not clip.is_file():
            raise ValueError(f"Input clip does not exist: {clip}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".city-reel-", dir=output.parent) as temp:
        normalized = []
        for index, (clip, start, end) in enumerate(
            zip(clips, boundaries, boundaries[1:]), start=1
        ):
            target = Path(temp) / f"{index:02}.nut"
            frames = end - start
            # Cover the 9:16 canvas based on display aspect ratio, then center crop.
            scale_width = f"if(gte(dar,9/16),ceil({height}*dar/2)*2,{width})"
            scale_height = f"if(gte(dar,9/16),{height},ceil({width}/dar/2)*2)"
            filters = (
                f"setpts=PTS-STARTPTS,fps={fps},trim=end_frame={frames},"
                f"scale=w='{scale_width}':h='{scale_height}':flags=neighbor,"
                f"crop={width}:{height},setsar=1,format=yuv420p"
            )
            subprocess.run(
                [
                    *FFMPEG, "-i", str(clip), "-map", "0:V:0", "-an",
                    "-vf", filters, "-c:v", "ffv1", str(target),
                ],
                check=True,
            )
            streams = probe(target)
            actual = int(streams[0].get("nb_read_frames", 0)) if streams else 0
            if actual != frames:
                raise ValueError(
                    f"Shot {index:02} ({clip.name}) has {actual} usable frames at "
                    f"{fps} fps. It needs {frames} frames ({frames / fps:.3f} s)."
                )
            normalized.extend(["-i", str(target)])

        inputs = "".join(f"[{index}:v]" for index in range(len(clips)))
        # Assign one timestamp per frame on the exact output clock after concatenation.
        concat = f"{inputs}concat=n={len(clips)}:v=1:a=0,settb=1/{fps},setpts=N[video]"
        candidate = Path(temp) / "reel.mp4"
        subprocess.run(
            [
                *FFMPEG, *normalized, "-filter_complex", concat, "-map", "[video]",
                "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                "-fps_mode", "passthrough", "-enc_time_base", f"1:{fps}",
                "-video_track_timescale", str(fps * 1000), "-movflags", "+faststart",
                str(candidate),
            ],
            check=True,
        )
        streams = probe(candidate)
        if len(streams) != 1 or streams[0]["codec_type"] != "video":
            raise ValueError("Compiled reel must contain one video stream and no audio.")
        video = streams[0]
        if (
            (video["width"], video["height"]) != (width, height)
            or Fraction(video["avg_frame_rate"]) != fps
            or int(video["nb_read_frames"]) != boundaries[-1]
            or video["duration_ts"] * Fraction(video["time_base"]) != 12
        ):
            raise ValueError("Compiled reel failed the frame count, duration or format check.")
        # Publish only a verified file. A hard link also prevents overwrite races.
        os.link(candidate, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS)
    parser.add_argument("--size", default="1080x1920", help="Even 9:16 output size.")
    parser.add_argument("--output", type=Path, help="New .mp4 output path.")
    parser.add_argument("--print-grid", action="store_true", help="Show cuts without media.")
    parser.add_argument("clips", nargs="*", type=Path, help="Clips in shot order 01–08.")
    args = parser.parse_args()
    try:
        boundaries = frame_boundaries(args.fps)
        width, height = map(int, args.size.lower().split("x"))
        if min(width, height) < 2 or width % 2 or height % 2 or width * 16 != height * 9:
            raise ValueError("Use positive even 9:16 dimensions (for example 1080x1920).")
        if args.print_grid:
            for index, (start, end) in enumerate(zip(boundaries, boundaries[1:]), 1):
                print(f"{index:02}: [{start}, {end})  {end - start} frames")
            print(f"Total: {boundaries[-1]} frames at {args.fps} fps (12.00 s)")
            return
        if len(args.clips) != 8 or args.output is None or args.output.suffix.lower() != ".mp4":
            raise ValueError("Provide eight clips in order and --output with a new .mp4 path.")
        compile_reel(args.clips, args.output, boundaries, args.fps, width, height)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Compile failed: {error}\n")
    print(f"Saved {args.output} ({boundaries[-1]} frames at {args.fps} fps, silent).")


if __name__ == "__main__":
    main()
