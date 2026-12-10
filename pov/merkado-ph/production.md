# POV production guide

Use the [studio instructions](../../AGENTS.md), [PS2 style lock](../../style/ps2-style-lock.md) and [v2 animation workflow](../../style/workflow-v2.md) at every stage. The rendering target is 2004 GTA San Andreas PS2 gameplay using original scene and character assets. Retain low-poly shapes, angular faces and bodies, pixelated textures, saturated source colours, baked light and hard-edged shadows across photographs translated into stills, stills translated into motion and final grading.

## 1. Prepare and approve the board

Use the [reference checklist](reference-checklist.md) to analyze original photos and the [manifest](reference-manifest.md) to tie evidence and exact filenames to each scene. Lock the [environment](environment.md) and [characters](characters.md) against that evidence. Use the fixed timeline in the episode starter and match the actual periods, light and seasons of the memories. Select camera positions within verified coverage, with wide views where the place needs to read and matched hands and sleeves when the camera is first-person. Take the populated storyboard through approval before generating any still.

## 2. Author and approve stills

Use the [still prompt template](templates/prompt-templates.md#individual-still) to write eight evidence-based entries in the episode's `still-prompts.md`. Include the verbatim style lock in each prompt. Generate one still at a time after the relevant approval, beginning with shot 01 as the style anchor. Check the original photo evidence, approved character, framing and style at each approval gate before moving on. Save approved 1024×1536 PNGs as `stills/01.png` through `08.png`. Keep essential detail within the central 84% of the width and inspect the actual 9:16 center crop.

## 3. Prepare one or both animation routes

After all eight stills are approved, write either `workflow-v2/video-prompt.txt` for one multi-reference render or `workflow-v2/motion-prompts/01.txt` through `08.txt` for individual image-to-video generation. The [animation prompt templates](templates/prompt-templates.md) show how to structure each route. Include the verbatim lock and keep each prompt under 7,000 characters or the provider's lower limit. Preserve composition, character identity, source geometry, textures and lighting. Keep movement in real time from the first frame and within what the source frame can support.

Run commands from the repository root with the episode you are working on.

```sh
episode=pov/merkado-ph/episodes/01-the-suki
python3 scripts/preflight.py "$episode" --workflow v2 --mode multi
python3 scripts/preflight.py "$episode" --workflow v2 --mode clips
```

Run the matching mode for the route you prepared or use `--mode both` if both are ready. Visually check and log geometry, textures, lighting, colour and composition for all eight approved crops. Before any authorized submission, verify model, prompt and reference limits, duration, resolution, aspect ratio and actual pricing. Obtain explicit approval before uploading local references, initiating paid generation or publishing.

- **Multi-reference.** Attach the eight approved stills in shot order and bind both occurrences of each placeholder to the matching chip when the interface uses chips. Request one silent, vertical 12-second reel with eight hard-cut shots. Save the result as a new candidate such as `exports/v2/multi-raw.mp4`. Identify actual cuts and correct them in the editor. Use separately approved clips if the render cannot supply clean footage for the specified cut grid.
- **Individual clips.** Pilot one shot with its matching still as the opening frame, then prepare the remaining shots. Request a continuous shot at a supported duration covering the full kept frame span. Review and choose the in-point. If needed, make a continuous trimmed source in the editor so the selected interval starts at frame zero. Store the accepted inputs as `exports/v2/clips/01.mp4` through `08.mp4`.

## 4. Compile and review

With the same `episode` variable set, use the shared compiler for individually approved clips. The compiler requires Python 3 and FFmpeg 6.0 or later with `ffprobe` and `libx264`. Use existing installations.

```sh
python3 scripts/compile_reel.py --fps 24 --print-grid
python3 scripts/compile_reel.py --fps 24 --size 1080x1920 \
  --output "$episode/exports/v2/compiled.mp4" \
  "$episode"/exports/v2/clips/0[1-8].mp4
python3 scripts/review_frames.py "$episode/exports/v2/compiled.mp4" \
  "$episode/exports/v2/review-compiled" --fps 24
```

The compiler takes the required opening frames, uses nearest-neighbor scaling and a center crop, removes audio, and verifies the final duration and format. At 24 fps the absolute frame boundaries are **0, 32, 55, 91, 138, 171, 204, 248, 288**, with the last boundary exclusive.

Use the same review script with the multi-reference candidate and a fresh review directory. Set `--fps` to the known whole-number source rate for review. For a pilot file add `--shot N` to sample its kept span from frame zero. Inspect the first, midpoint and last kept frame against the corresponding approved still at native scale. Watch every clip, step across the actual cuts and compare them to the intended grid. Log candidate, shot, source file, frame or timestamp, changed visual cue, timing and contact findings, and pass or fail under `exports/v2/`. Reject photorealistic footage, modern CGI, lighting drift, added detail or changes to the store or character. Check foot, hand and prop contact independently of the style pass.

## 5. Finish

Use a 9:16, 24 fps timeline with eight hard cuts and an exact 12-second silent export. Default to high-quality SDR at 1080×1920, using a properly colour-managed SDR timeline and the source palette as the grade reference. Use 1152×2048 when a taller exact 9:16 delivery is supported. Consider HDR only with correctly colour-managed sources and delivery support. Preserve the baked lighting, hard edges and source texture resolution through the grade, and keep motion interpolation, artificial sharpening and relighting off. Verify timing, crop, audio absence, colour and style on the exported file. Save it under a new name in `exports/v2/` and keep publishing manual.
