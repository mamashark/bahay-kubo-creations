# Davao City · workflow v2

The [multi-reference prompt](video-prompt.txt) and [individual motion prompts](motion-prompts/) use the same [PS2 style lock](../../../style/ps2-style-lock.md). This version uses the eight existing stills and the approved edit grid. Shot 06 keeps the existing daylight frame. See the [original validation report](../validation-report.md) for crop, character continuity and location findings. Use the [shared render and review instructions](../../../style/workflow-v2.md) for either workflow.

At 24 fps, the 3.80-second cut is nearest frame 91 (3.80 × 24 = 91.2). This corrects the frame-92 estimate in the original validation report. The editorial time remains 3.80 seconds.

## Source fidelity cues for review

| Still | Compare these features with the render |
|---|---|
| 01 · City Hall | Gold durian facets, rectangular facade planes, repeating brick texels, angular walking silhouette and hard sun shadows. |
| 02 · San Pedro Street | Flat jeepney panels, coarse paint texture, blocky storefronts and hard road shadows. Keep the seated character’s profile and supported shoes. |
| 03 · USeP | Angular eagle feathers, low-poly rocks, broad leaf clusters and the baked-looking dappled contrast on the paving. |
| 04 · Bankerohan | Polygonal durian spikes, flat yellow fruit flesh, coarse tarp textures and the angular face and hand in profile. |
| 05 · People’s Park | Triangular dome facets, blue tile texels, angular fence and warm sunset shading. |
| 06 · Kadayawan | Angular figures, coarse bead and cloth patterns, faceted fruit props and bright daylight. The daylight difference from the original evening storyboard remains an approval item. |
| 07 · Roxas Night Market | Blocky stools and stalls, coarse tarp texture, angular hair and clothes, and warm pools of light around the grill. |
| 08 · Jack’s Ridge | Repeating paving pattern, stepped terrace geometry, simple lamp glow and flat night colours in the skyline. |

## Test one individual clip

1. Run `python3 scripts/preflight.py cities/davao-city --workflow v2 --mode clips`. Open [still 01](../stills/01.png) and [motion prompt 01](motion-prompts/01.txt). The gold durian facets, brick texels and City Hall columns make drift easy to spot.
2. For an authorized manual test, use still 01 as the opening frame in image-to-video mode. Paste the entire prompt and select 9:16, silent output and the shortest supported duration covering the 32 kept frames at 24 fps (about 1.33 seconds). Save the candidate as `cities/davao-city/exports/v2/clips/01.mp4`.
3. Extract the kept frames and watch the full clip.

```sh
python3 scripts/review_frames.py cities/davao-city/exports/v2/clips/01.mp4 \
  cities/davao-city/exports/v2/review-shot-01 --shot 1 --fps 24
```

Compare frames 0, 15 and 31 with still 01. Check the polygonal durian, brick texture, baked shadows and angular character in motion. Pass the pilot only if those cues hold throughout and the step and crane fit inside the kept span. Record the first frame or time of any drift and shorten the camera rise for the next candidate. The remaining shots can use the same process once the pilot passes.
