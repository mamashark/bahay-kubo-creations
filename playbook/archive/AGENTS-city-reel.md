# City Reel Studio — production instructions

Produce original 12-second nostalgic city reels inspired by early-2000s low-poly console games. Each city has its own folder under `cities/`. Never initiate a paid image/video generation request, upload local references to a third party, or publish anything without explicit user approval.

Use the [v2 animation workflow](style/workflow-v2.md) and [PS2 style lock](style/ps2-style-lock.md) for new work. This applies to every future POV production, including Merkado PH Customer and Tindera. Carry the style lock into every new still and animation prompt. Preserve original production assets and put v2 prompts and exports in their versioned directories.

## Stage 1 — storyboard
Research actual places and locally recognizable details using reliable sources and user-provided reference photos. Do not invent geography or signage. If browsing is unavailable, mark unverified details and request references. Save `storyboard.md` with 8 shots, each specifying place, one main action, camera position/direction, two background movements, light, local detail, and reference filename. Use the fixed timeline below. Design an adult protagonist and optional adult companion, with locked clothing, hair and build. For Davao, prioritize the user's personal reference photos and include the USeP campus. Wait for approval before generating stills.

| Shot | Start | End | Purpose |
|---|---:|---:|---|
| 1 | 0.00 | 1.34 | Recognizable opening landmark |
| 2 | 1.34 | 2.30 | Local transport |
| 3 | 2.30 | 3.80 | Everyday street or personal memory |
| 4 | 3.80 | 5.73 | Local food |
| 5 | 5.73 | 7.11 | Golden-hour landmark |
| 6 | 7.11 | 8.49 | Local passion or gathering |
| 7 | 8.49 | 10.33 | Nightlife |
| 8 | 10.33 | 12.00 | Quiet city-at-night closer |

## Stage 2 — still images
Write individual prompts into `still-prompts.md`. Generate one at a time if an actual image generation capability is available, otherwise give prompts for ChatGPT image generation and ask the user to save approved PNGs into `stills/01.png` through `08.png`. Do not substitute illustrations or pretend images were generated. Use original retro PS2-era low-poly 3D geometry, low-resolution textures, saturated colors, baked lighting, subtle distance haze, sharp silhouettes, accurate layout, no HUD, overlays, invented logos or watermarks. Prefer a wide third-person camera in at least five shots; vary heights and angles. Keep subjects medium-small and centrally framed. Aim for 1024x1536 portrait, with important content in the central 84% of width to survive a 9:16 center crop. Match character and style to approved still 01; use exact character descriptions and references. All subjects should be poised mid-action. Shots 1–4 daylight, shot 5 sunset, shots 6–8 night. Stop for approval after each image.

## Stage 3 — animation prompt
Only after all eight stills are approved, write `workflow-v2/video-prompt.txt` for a single multi-reference render or `workflow-v2/motion-prompts/01.txt` through `08.txt` for individual image-to-video clips. Include the verbatim PS2 style lock. Keep prompts under 7,000 characters or the provider’s lower limit. Specify 9:16 and the exact 12-second edit grid above. Use eight hard-cut shots in the master prompt and one continuous shot per individual prompt. No music, speech, titles, zooms, crossfades, morphing or HUD. Require lively real-time motion from the first frame, with plausible foot contact, weight, gravity and wheel rotation. Use one main action, two distinct background actions and ambient movement per shot. In the master prompt, reference each approved image twice using @Image N, once in the preservation list and once in the timeline. In each individual prompt use its matching still as the opening frame. Describe only visible source details and protect composition, character appearance and the graphical fidelity of the source assets. Use 'real-time motion only' in place of the word 'slow'. Bind placeholders to actual reference chips when the selected interface requires them.

## Stage 4 — render and finish
Run `python3 scripts/preflight.py cities/davao-city --workflow v2` (substitute the production folder) and review every source against the style-lock checklist. Verify the provider model, pricing, reference limits, duration and resolution before any paid render. Save v2 candidates in `exports/v2/`. For individual clips, run the shared FFmpeg compiler on the approved inputs. For both workflows, compare render frames against the approved stills and reject any photorealistic or modern-looking shot. Review the actual cuts and correct timing in the editor. Treat any finish grade as a starting point and preserve the source palette and baked light. Export vertical 2K/HDR only if supported and correctly color-managed. Use high-quality SDR otherwise. Keep publishing manual. Verify provider capabilities independently before claiming API or MCP support.
