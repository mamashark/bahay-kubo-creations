#!/usr/bin/env python3
"""Extract first, midpoint and last kept frames for visual style review."""

import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from compile_reel import DEFAULT_FPS, FFMPEG, frame_boundaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output_directory", type=Path, help="New directory for PNG samples.")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS, help="Review grid frame rate.")
    parser.add_argument("--shot", type=int, choices=range(1, 9), help="Review one individual clip from its start.")
    parser.add_argument("--cuts", type=int, nargs=9, metavar="FRAME",
                        help="Nine observed boundaries at --fps, with the last frame exclusive.")
    args = parser.parse_args()
    output = args.output_directory
    try:
        planned = frame_boundaries(args.fps)
        boundaries = args.cuts if args.cuts is not None else planned
        if args.cuts is not None and (args.shot is not None or boundaries[0] < 0
                                      or any(a >= b for a, b in zip(boundaries, boundaries[1:]))):
            raise ValueError("Observed cuts require nine increasing, non-negative boundaries and no --shot")
        slots = list(enumerate(zip(boundaries, boundaries[1:]), 1))
        if args.shot is not None:
            number, (start, end) = slots[args.shot - 1]
            slots = [(number, (0, end - start))]
        samples = []
        for number, (start, end) in slots:
            samples.extend([
                (number, "first", start),
                (number, "mid", (start + end - 1) // 2),
                (number, "last", end - 1),
            ])
        if not args.video.is_file():
            raise ValueError(f"Video does not exist: {args.video}")
        if output.exists() or output.is_symlink():
            raise ValueError(f"Review directory already exists: {output}")
        frames = sorted({frame for _, _, frame in samples})
        selection = "+".join(f"eq(n,{frame})" for frame in frames)
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=".city-reel-review-", dir=output.parent) as temp:
            temp = Path(temp)
            subprocess.run(
                [
                    *FFMPEG, "-i", str(args.video), "-map", "0:V:0", "-an",
                    "-vf", f"setpts=PTS-STARTPTS,fps={args.fps},select='{selection}'",
                    "-frames:v", str(len(frames)), "-fps_mode", "passthrough",
                    str(temp / "%03d.png"),
                ],
                check=True,
            )
            files = sorted(temp.glob("*.png"))
            if len(files) != len(frames):
                raise ValueError("Video ends before all expected review frames.")
            files_by_frame = dict(zip(frames, files))
            output.mkdir()
            for number, label, frame in samples:
                target = output / f"shot-{number:02}-{label}-f{frame:04}.png"
                shutil.copyfile(files_by_frame[frame], target)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Review extraction failed: {error}\n")
    print(f"Saved {len(samples)} samples in {output}. Compare them with the matching approved stills.")
    print("Also watch the full clip and inspect any actual cuts that differ from the planned grid.")


if __name__ == "__main__":
    main()
