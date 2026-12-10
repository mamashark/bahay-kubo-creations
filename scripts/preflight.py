"""Check local inputs and prompt style-lock coverage before rendering."""

import argparse
from pathlib import Path
import re
import struct

from compile_reel import CUTS_CENTISECONDS


ROOT = Path(__file__).resolve().parents[1]


def check_stills(city, issues):
    for number in range(1, 9):
        path = city / "stills" / f"{number:02}.png"
        try:
            with path.open("rb") as file:
                header = file.read(24)
            if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
                raise ValueError("invalid PNG header")
            width, height = struct.unpack(">II", header[16:24])
            if (width, height) != (1024, 1536):
                raise ValueError(f"{width}x{height}, expected 1024x1536; review provider compatibility")
            print(f"OK {path.name}: {width}x{height}")
        except (OSError, ValueError) as error:
            issues.append(f"{path.name}: {error}")


def check_prompt(path, issues, style_lock=None):
    try:
        prompt = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        issues.append(f"{path}: {error}")
        return ""
    if not prompt.strip() or len(prompt) > 7000:
        issues.append(f"{path}: prompt must contain 1–7000 characters.")
    if style_lock:
        if style_lock in prompt:
            print(f"OK {path.name}: PS2 style lock present ({len(prompt)} characters)")
        else:
            issues.append(f"{path}: missing the verbatim PS2 style lock.")
    return prompt


def check_master(path, issues, style_lock=None):
    prompt = check_prompt(path, issues, style_lock)
    if not prompt:
        return
    for number in range(1, 9):
        ref = f"@Image {number}"
        if len(re.findall(rf"{ref}(?!\d)", prompt)) != 2:
            issues.append(f"{path}: expected two {ref} placeholders.")
    if style_lock:
        timeline = re.findall(r"^(\d\d\.\d\d)–(\d\d\.\d\d) \| .*? \| @Image (\d+)$", prompt, re.M)
        expected = [
            (f"{start / 100:05.2f}", f"{end / 100:05.2f}", str(number))
            for number, (start, end) in enumerate(zip(CUTS_CENTISECONDS, CUTS_CENTISECONDS[1:]), 1)
        ]
        if timeline != expected:
            issues.append(f"{path}: timeline or reference order differs from the cut grid.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("city", nargs="?", type=Path, default=ROOT / "cities/davao-city")
    parser.add_argument("--workflow", choices=("legacy", "v2"), default="legacy")
    parser.add_argument("--mode", choices=("multi", "clips", "both"), default="both", help="Prompts to check in v2.")
    args = parser.parse_args()
    issues = []
    check_stills(args.city, issues)
    if args.workflow == "legacy":
        check_master(args.city / "video-prompt.txt", issues)
    else:
        style_path = ROOT / "style/ps2-style-lock.md"
        try:
            style_lock = style_path.read_text(encoding="utf-8").split("```text\n", 1)[1].split("\n```", 1)[0].strip()
            if not style_lock:
                raise ValueError("empty prompt block")
        except (OSError, ValueError, IndexError) as error:
            parser.exit(1, f"CHECK: Cannot read PS2 style lock from {style_path}: {error}\n")
        workflow = args.city / "workflow-v2"
        if args.mode in ("multi", "both"):
            check_master(workflow / "video-prompt.txt", issues, style_lock)
        if args.mode in ("clips", "both"):
            for number in range(1, 9):
                path = workflow / "motion-prompts" / f"{number:02}.txt"
                prompt = check_prompt(path, issues, style_lock)
                if prompt and f"stills/{number:02}.png" not in prompt:
                    issues.append(f"{path}: expected opening still stills/{number:02}.png.")
        print("Manual style review required: compare each approved crop against the PS2 style lock.")
        print("Record geometry, texture, lighting and colour cues before submission. Visual fidelity is not machine-verified.")
    for issue in issues:
        print(f"CHECK: {issue}")
    print("Manual review required: geography, character continuity, crop, provider reference chips, cost and timing.")
    return bool(issues)


if __name__ == "__main__":
    raise SystemExit(main())
