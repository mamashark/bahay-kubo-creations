# City Reel Studio animation workflow · v2

The [PS2 style lock](ps2-style-lock.md) applies to both workflows. Keep approved boards, stills, legacy prompts and previous exports in place. Put new animation prompts under each production’s `workflow-v2/` directory and save v2 video and review files under its existing `exports/v2/` directory.

## Preflight

Read the approved storyboard and inspect all eight source frames at their 9:16 crop. Record per-shot visual cues using the [style-lock checklist](ps2-style-lock.md#preflight-review). Check the prompts locally.

```sh
python3 scripts/preflight.py cities/davao-city --workflow v2
```

Use `--mode multi` or `--mode clips` to check just one set of prompts. The script checks filenames, dimensions, prompt length, the exact lock text and the relevant reference mapping. A passing command still requires a visual review of the stills. Before any authorized submission, verify the chosen provider’s reference limit, prompt limit, aspect ratio, duration and price. Keep any provider controls that reinterpret the style, such as prompt enhancement or automatic relighting, off where available.

## A. Multi-reference single render

1. Use the versioned `video-prompt.txt`. Attach the eight approved stills as ordered references and bind both instances of each image placeholder to the matching reference if the interface uses chips.
2. Select reference-to-video, 12 seconds, 9:16, silent output and 2K if available. Use a supported lower resolution if needed. Save an authorized candidate separately, for example as `exports/v2/multi-raw.mp4`.
3. Compare each shot with its source. Verify the actual hard-cut positions, correct any misplaced cuts in the editor and use workflow B if individual shots need replacing or the reel drifts in style.

## B. Individual clips and local compilation

1. Pilot one shot. Use one approved source image as the opening frame and paste its standalone prompt from `workflow-v2/motion-prompts/`. Use the shortest supported duration that covers the kept interval. Keep the principal action in the opening beat and choose the same output format across all eight requests where available.
2. Review each candidate against its source before accepting it. Name approved clips `01.mp4` through `08.mp4` or pass any eight paths in shot order. If a candidate needs a different in-point, choose it in the editor and save the selected continuous segment as a new clip before compilation.
3. Compile with Python 3 and FFmpeg 6.0 or later with `ffprobe` and `libx264` available. Give the output a new path.

```sh
python3 scripts/compile_reel.py --fps 24 --print-grid
python3 scripts/compile_reel.py --fps 24 --size 1080x1920 \
  --output cities/davao-city/exports/v2/compiled.mp4 \
  cities/davao-city/exports/v2/clips/0[1-8].mp4
```

The compiler normalizes to the selected whole-number frame rate, keeps the required opening frames of each clip, center-crops to 9:16 with square pixels, removes source audio and joins the shots with hard cuts. It uses nearest-neighbor scaling to retain pixelated edges and adds no sharpening or interpolation. Use SDR inputs and check the crop before approving any wider clip. For a taller export, `--size 1152x2048` is an exact even 9:16 canvas. The script rejects a short input and publishes the MP4 only after validating its frame count, size, duration and silent stream. Existing outputs cannot be overwritten.

Absolute cut times are rounded to the nearest frame, with ties rounded up. Each shot starts at its rounded boundary and ends immediately before the next boundary. This keeps the total at exactly 12 seconds at a whole-number frame rate without accumulating rounding error. At 24 fps the cut boundaries are **0, 32, 55, 91, 138, 171, 204, 248, 288**. The last boundary is exclusive. Use `--print-grid` for the selected rate.

## Post-render visual review

```sh
python3 scripts/review_frames.py cities/davao-city/exports/v2/compiled.mp4 \
  cities/davao-city/exports/v2/review-compiled --fps 24
```

Use the same command with the single-render candidate for workflow A. Use the source video’s whole-number fps for the review grid when known. The extracted frames follow the **planned** grid. If the single render moves a cut, inspect both sides of the actual cut separately. Add `--shot 1` for an individual clip test. This samples the first, midpoint and last frame within its planned kept span from frame zero.

Compare the samples and full playback with the approved stills. Record a pass or fail per shot, with the time or frame number and the exact changed cue for each failure. Reject any clip that becomes photorealistic at any point, or adds geometry, texture detail, modern lighting or materials. Review motion, contact, continuity and cut timing independently of the style result. The sample extractor makes frames available for inspection. Human review decides fidelity.

For future POV productions, including Merkado PH Customer and Tindera, keep the same asset-fidelity and review requirements. Preserve each episode’s viewpoint, products and character design. Reuse this compiler when the episode uses the eight-shot, 12-second grid.
