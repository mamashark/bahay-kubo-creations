# Bahay Kubo Creations — Production Playbook v2.0

**Memories, rendered differently.**  
Operating manual for original nostalgic digital stories, city reels, character POVs and memory montages. Brand is separate from individual projects. This playbook extends the existing City Reel Studio; it does not replace approved Davao assets.

Studio v2 defines production and approval gates. Workflow v3 adds the optional Higgsfield plugin, local request handoffs and job records. The City Reel source crosswalk preserves the original process, timeline and finishing presets. The Davao and Suki case studies record observed outcomes and the evidence still needed to qualify a provider configuration. Use Development Status to resume a specific episode. [Original method](SOURCE-MAP.md) · [Workflow v3](WORKFLOW-v3.md) · [Davao](case-studies/DAVAO-CASE-STUDY.md) · [The Suki](case-studies/MERKADO-THE-SUKI-CASE-STUDY.md) · [Development Status](../DEVELOPMENT-STATUS.md)

## 0. Non-negotiable rules

- Story and the selected [Reference Fidelity Mode](REFERENCE-FIDELITY.md) determine the scene; approved generated stills determine the appearance; motion prompts determine movement only.
- A filename or a typed @ mention is not an attachment. Never authorize a paid generation until the intended images are demonstrably selected in that request and the provider's actual mode is understood.
- Never infer that a reference-to-video input is an exact first-frame anchor. Use a genuine image-to-video/start-frame control when available; verify the result. If unsupported, mark the route unverified and use a different mode/provider or a local fallback.
- No paid calls, uploads to third parties, purchases, automated publication or deletion of originals without explicit permission. No automatic retry of paid jobs. Keep secrets outside Git; use environment variables and a local ignored .env file if needed.
- Do not claim generated, inspected, linked, tested, paid for, uploaded or published assets unless evidence exists. If a capability is unavailable, state the gap.
- Keep originals immutable, use relative paths, store each attempt separately, and record decisions. Real locations, people, packaging, signage, seasonal details and cultural clothing must be sourced or marked as reconstructed. Never use public photos of people as a default when consent is needed; avoid personal information in shipping labels and checkout screens.
- No guarantee of exact visual preservation or cut timing from generative video. A human visual gate is mandatory; automated measures are supplemental.

## 1. Studio architecture

Suggested layout (adapt to existing files without breaking them):

```text
bahay-kubo-creations/
  AGENTS.md                  # concise routing and mandatory gates
  README.md                  # startup commands and overview
  playbook/                  # this policy, versioned
  style/                     # approved style profiles, original anchors
  templates/                 # project, shot and review templates
  scripts/                   # reuse existing preflight/compile/review scripts
  cities/davao-city/         # preserve existing project and workflow-v2
  pov/merkado-ph/            # shared reference library + separate episodes
  projects/                  # optional future formats, not a forced migration
```

Each episode may retain its existing folder. New episodes use `project.json`, `reference-manifest.json`, `storyboard.md`, `character.md`, `environment.md`, `style-board.md`, `references/`, `still-prompts.md`, `workflow-v2/`, `stills/`, `render-inputs/`, `renders/`, `clips/` and `exports/v2/`. Shared references may be relative paths, with no unnecessary copies. Existing files such as `video-prompt.txt`, `render-settings.json`, `validation-report.md` and `workflow-v2/` are retained. For new work, output attempts into `renders/<attempt-id>/` and keep selected clips as `clips/01.mp4` through `08.mp4`. Never overwrite selected files without a backup and explicit approval.

## 2. Production gates (state machine)

| Gate | Deliverables | Pass criteria | Failure path |
|---|---|---|---|
| G0 Brief | project manifest, title, format, fidelity mode, budget ceiling | concept, audience, platform, duration, and authorisations explicit | draft alternatives; no spend |
| G1 References | source inventory, rights/consent notes and evidence labels | each scene meets its fidelity mode or records material gaps | ask the operator about material gaps or reframe |
| G2 Storyboard | shot grid, character and environment locks | one main action per shot, recognizable locations, intentional lighting progression, user approval | revise storyboard only |
| G3 Still anchor | first approved image, character/style lock | user likes art style, scale and crop; compare to source location | regenerate anchor only |
| G4 All stills | approved images and exact render inputs, checksums | identity and style consistent; each actual image reviewed; crop approved | correct affected still only |
| G5 Provider preflight | prompt, mode, verified attachments, price/limits, render plan | real inputs linked, budget and settings verified, operator approval | stop before paid generation |
| G6 Route qualification | successful case study or one approved pilot | same materially relevant provider/model/mode and attachment method, or new reviewed test; visual fidelity verified | diagnose cause, adjust one variable, retry only on approval |
| G7 Batch | individual approved clips or approved multi-shot render | every shot passes visual and timing review | rerender failed shots or choose local fallback |
| G8 Assembly | silent master MP4, timing/technical report | exact frame count, order, dimensions, fps; no unintended cuts or audio | recompile locally |
| G9 Finish | title, grade, licensed audio plan, final export, caption | check safe zones, sound, colour, export and rights | fix edit, not original assets |
| G10 Publish/archive | final MP4, caption, metadata, project log | user approval; publish manually unless explicitly authorized | retain draft |

Use `pending`, `pass` or `fail` for required gates. For an inapplicable human checklist item, document the reason and obtain explicit reviewer approval. Required technical and spend gates have no waiver. Technical pass is not visual approval. A modified approved asset or material settings change invalidates dependent approvals: a changed still invalidates its crop, render binding, associated motion review and affected compilation; a model/mode change invalidates the pilot for that route. Never silently advance gates; downstream drafts are fine if labelled provisional.

## 3. Storyboard and shot design

Record **Documentary**, **Memory Reconstruction** or **Fictional Storytelling** in the project brief using the [Reference Fidelity Mode guide](REFERENCE-FIDELITY.md). Use separate labels for photographed facts, operator confirmations, proposed reconstruction and unknowns. Keep fixed geography and shared assets consistent between episodes. Memory Reconstruction allows plausible actions and bounded alternate angles. Review the impact of material assumptions at G1/G2 and retain their evidence labels after approval.

Default short-form profile: 12.00 s, 9:16, eight shots and seven instantaneous hard cuts. Other formats can have a separately approved manual timeline. The supplied validator and compiler support the standard grid only. Each shot records place, season/time of day, reference IDs, protagonist/wardrobe, starting composition, camera view, one main action, up to two background actions, ambient movement and known uncertainties. For the city preset, use daylight in shots 1–4, sunset in shot 5 and evening/night in shots 6–8; aim for at least five third-person views behind and slightly above the protagonist, varying camera height and distance. Keep movements achievable within each duration. Use diverse camera angles without unnecessary motion. No requirement for every story to take place in one day: memory montages may cross seasons, but lighting transitions should be deliberate.

| Shot | Start s | End s | Duration s | End frame (24 fps) | End frame (30 fps) |
|---|---:|---:|---:|---:|---:|
| 01 | 0.00 | 1.34 | 1.34 | 32 | 40 |
| 02 | 1.34 | 2.30 | 0.96 | 55 | 69 |
| 03 | 2.30 | 3.80 | 1.50 | 91 | 114 |
| 04 | 3.80 | 5.73 | 1.93 | 138 | 172 |
| 05 | 5.73 | 7.11 | 1.38 | 171 | 213 |
| 06 | 7.11 | 8.49 | 1.38 | 204 | 255 |
| 07 | 8.49 | 10.33 | 1.84 | 248 | 310 |
| 08 | 10.33 | 12.00 | 1.67 | 288 | 360 |

End frames are exclusive (frame zero starts the video). Derive each boundary by rounding the cumulative time multiplied by FPS to the nearest frame (ties round up, decimal or rational arithmetic), then subtract successive boundaries. Never independently round durations. Example: 3.80 × 24 = 91.2, rounds to 91, not 92. At 24 fps the clip lengths are 32, 23, 36, 47, 33, 33, 44, 40 frames. At 30 fps they are 40, 29, 45, 58, 41, 42, 55, 50. Exact decimal boundaries are only possible when they land on frames.

## 4. Visual creation: stills only

Default style profile: nostalgic textured low-poly 3D, early-2000s console-inspired, warm saturated colours, angular figures, pixel-textured surfaces, simplified vegetation, baked-looking illumination, clear silhouettes. Use actual approved Davao stills when selecting the Davao look. Separate artistic anchors from factual references, and use the imagery to establish geometry, textures, lighting and silhouettes. Other projects may choose a new approved profile.

- Use actual reference images for architecture, product arrangements, character appearance and cultural details. Separate the real location references from the artistic style anchors so a model cannot confuse their roles.
- Lock character(s) and environment before mass generation. Design a consistent character, wardrobe, hair, bag position, and store layout as appropriate. For true first-person POV, lock hands, sleeve colour and held objects; occasional external views must match the same identity.
- Generate one anchor, review, then generate remaining stills one by one (original playbook default); stop for approval after each image. Never use a rejected image as a style reference. Keep version history and record chosen files and checksums.
- Original default: generate 1024×1536 portrait at native size, preserve original, and create an explicit crop derivative (864×1536, x=80 to 943 inclusive at center), or an approved alternative crop. Keep original untouched. Important hands, heads, signage, props and action inside the final crop. Do not rely on provider auto-crop.
- Use `studio.py crop-plan <png>` for the largest centered integer 9:16 crop from the source dimensions. A source already in exact 9:16 retains its full rectangle. Verify the proposed framing and record the confirmed rectangle and native size. The crop validator checks bounds against the PNG and preserves the original pixels.
- A later animation should use the exact approved crop, not an unseen alternate. Avoid unnecessary rescaling and AI enhancement; final enlargement is an export operation only. Inspect original and crop at actual size, not merely thumbnails.

## 5. Provider selection and reference binding

For each new provider/model/mode, record documentation link and date checked, accepted inputs, min/max duration, resolution, prompt limit, aspect ratio, audio, pricing, and whether starting frame anchoring is actually supported. UI labels and costs may change. Record the actual setting and credit estimate shown before submitting. If the interface does not expose a setting, record `not exposed`, not a guessed value.

**Reference binding gate:** verify source file name, SHA-256, intended shot, uploaded asset identity (if shown), actual selected start-frame thumbnail or attached reference, and the request-specific reference label/chip. For multi-reference mode, verify every image mapping visually and link every required mention using the UI's picker. Uploads library alone is insufficient. A pasted filename is not a provider asset ID. Some modes need no textual tags when a start frame is attached. For API use, verify actual supported request schema, input field and order; use only authorized storage/uploads, and redact signed URLs and credentials from logs. Save a screenshot of the configured request if practical, or operator confirmation in the manifest. Do not claim backend receipt from a UI screenshot alone. A first-frame comparison after rendering provides additional evidence.

For standard eight-shot reels, prefer one qualified 12-second multi-reference generation. Use Workflow v3 Route A after a matching plugin pilot, Route B for qualified manual web rendering, or Route C for individual clips from actual start frames and local assembly. Explicitly add all eight images to the request and verify each mapping against its crop, including actual media IDs on Route A and both mentions where chips are required. The Davao case documents the attachment failure that this check prevents. A prior success may satisfy G6 with matching evidence and human approval. A changed model, mode, provider, style or attachment method requires its own approved pilot. Keep live quote and spend approval tied to each attempt and reconcile ambiguous submissions before reserving another. With explicit approval, a local still montage can use restrained crop-safe camera moves. [Workflow v3](WORKFLOW-v3.md)

## 6. Animation: motion-only by default

Do not repeatedly describe a famous game or ask the video model to recreate the art style. The already-approved visual asset is the authority. Use a compact motion-only prompt; mention a provider reference tag only if actually bound and required. Keep changes in view conservative for short shots. Start with little/no camera motion for the pilot, then add a small move only if fidelity is proven. Do not ask for objects or actions not visible or feasible. Camera crane can reveal unseen geometry and drift; minimize this risk.

Example (attached actual start frame, one shot):

> Animate the attached starting frame. Preserve its character, clothing, composition, geometry, textures, colours and lighting. She completes a natural step in her existing direction; her bag moves slightly. Fountain water flows and the background pedestrian continues walking. Hold the camera position. Animate movement only, without redesigning or restyling the scene. One continuous shot, no new objects, no cuts, no text or audio.

For a start-frame pilot, use one source frame and the shortest supported duration covering the target shot. For a multi-reference pilot, verify all eight attachments and test the actual multi-reference mode at 12 seconds. Use economical settings with adequate review quality and explicit approval for each test. A start-frame test cannot qualify the multi-reference route. Higher resolution is an optional later test (a setting change may alter output). Inspect one paid result before bulk generation. If a render starts with a different scene, diagnose binding/mode before wording. If the first frame matches but later frames drift, simplify motion/camera or switch provider. If repeated failure, stop and evaluate alternatives. No automatic paid retries.

## 7. QA and render attempt log

Record per attempt: shot, exact source/crop checksum, prompt version/hash, provider/model/mode, resolved inputs, settings, quoted cost, actual cost if known, timestamp, output path/hash, findings and decision. Retain rejected outputs locally if useful, do not overwrite approved masters. Redact secrets and personal data. Each new expenditure requires an explicit approved amount; do not treat a budget ceiling as blanket authorization.

Review opening, middle, and final frames plus playback; for a multi-shot video inspect boundaries and all eight shots. Compare source and opening after the same crop/scale; compression, color conversion, and frame selection may cause differences. Optional SSIM/perceptual metrics can flag unexpected changes, not prove identity or correctness. Use manual visual checks for character, textures, geography, composition, lighting, hands, props, physics, continuity, new objects, and motion. Classify issues:

| Severity | Example | Action |
|---|---|---|
| Blocker | unrelated first frame, missing reference, wrong character/place, photorealistic drift, unexpected cost | stop; diagnose before retry |
| Major | lighting reversal, key landmark clipped, broken anatomy, obvious morphing | correct affected input or clip; approval required |
| Minor | small peripheral motion artifact, slight color variation | record, accept only with user approval |

Inspect frame count, fps, resolution, aspect ratio, actual duration, audio tracks, and actual cut placement using existing review script/FFprobe. Quality gate does not require pixel-identical frames during movement; it requires faithful visual continuity. On clip approval record usable starting offset and available frames. Ensure enough approved continuous footage exists; do not silently repeat, freeze or stretch clips.

## 8. Assembly and finishing

Reuse and test existing `scripts/compile_reel.py`, `scripts/preflight.py`, `scripts/review_frames.py` before extending them. Compile approved clips only. Normalize to selected constant frame rate, exact vertical dimensions and compatible SDR color metadata; crop only as approved, avoid unintended stretching or letterboxing. Trim by frame boundaries from cumulative cut grid, concat with hard cuts, remove source audio, output selected exact frame count (288 at 24 fps or 360 at 30 fps for 12 seconds). Validate with FFprobe and visual review. Never invent HDR from SDR; export HDR only when source and workflow support properly managed HDR. Original delivery preset: 2K portrait (1440×2560 if supported), with 1080×1920 SDR H.264 as a practical fallback. Do not label an SDR source as true HDR. Preserve highest-quality raw outputs.

For a visually accepted multi-reference render, use `scripts/conform_reel.py` to detect candidate cuts on the decoded source frame clock. Review both sides of each cut and supply nine corrected boundaries, including zero and the exclusive decoded end. The plan maps the eight source spans to the standard storyboard slots in order. Review substantial speed shifts before conforming. The default review threshold is a 15% change in either direction. A conform preserves the source resolution and selects or repeats the nearest existing frames without interpolation. It writes a new silent lossless master and records every selected frame, drop, repeat, speed ratio and observed cut. It verifies decoded frame count, frame clock, runtime, silence and exact frame mapping before saving the master. Use the detector comparison and playback to resolve any missing or unexpected cuts. Archive the raw render separately. [Workflow v3 conform commands](WORKFLOW-v3.md#frame-accurate-post-production) · [The Suki case study](case-studies/MERKADO-THE-SUKI-CASE-STUDY.md)

For a city reel the original title preset uses “how {City} must feel like...” and Pixelify Sans SemiBold in #FFFF19, size 21 (18 for long names), one centered line near the top for ~0–6.8 s, exposure −39 and contrast +12 in Instagram Edits, original audio muted, and “i could be the one - Ambient (sped up)” by Inan and pandora from the editor music library at full volume starting at 17 seconds. Original export is 2K, vertical 9:16, high quality HDR when supported; the guide cautions to check HDR in project and export settings. Treat those settings as optional design presets, not universal requirements or FFmpeg-equivalent numerical values. Grade by eye; test night shots for crushed blacks. Use actual licensed music from the editing/publishing platform or user-supplied authorized audio; do not assume export rights. Check platform text safe zones and readability. Save clean silent master separately from branded or music versions.

## 9. New project presets

**City / How places feel:** authentic geography, local transport, everyday life, food, landmark, local passion, evening activity, emotional closer. Existing Davao stays intact. The Davao daylight Kadayawan following a sunset is a known unresolved continuity issue, not automatically corrected.

**POV / Merkado PH — The Suki:** arrive at store; browse shelves; choose a favorite item; checkout interaction; summer halo-halo; summer barbecue; winter lomi; winter taho. **The Tindera:** open store; unpack pallets; pack online orders; make halo-halo; grill barbecue; make taho; laugh with customers at checkout; close store. Use shared original reference library and environment lock; no invented layout. Seasonal montage, not literal single day. More than one action may be suggested during brainstorming, but the final shot has one main gesture. All new shots remain pending until photos and storyboard approved.

**Memory montage / future:** childhood, diaspora, community, personal events, other local stories. Same gates; adapt camera, timeline and visual style with user approval.

## 10. Automation policy and acceptance tests

Start local-first. Codex may prepare manifests, folders, prompts, checksums, crop previews, shot timing, test fixtures, and reports without paid services. Actual image generation requires an available capability; do not simulate success. Provider adapters are optional and only added after verifying API schema and user approval; default dry-run, no secret logging, no automatic retries, retain manual route. Never turn a failed or unqualified route into a full batch. User approves creative milestones and real spend. Avoid a dashboard until the underlying process and schemas are proven.

Migration acceptance: existing Davao stills, references, prompts and exports unchanged; no destructive moves of episode data; existing CLI still works or limitations documented; no paid calls. Test new manifests with missing files, duplicate/mismatched IDs, changed hashes, unapproved crop, unbound reference, invalid timeline, failed pilot, insufficient frames, and unknown cost. Test 24 and 30 fps cumulative boundaries and total frames with local synthetic fixtures. A test fixture is not a production image/video. If FFmpeg is unavailable, report the blocker; do not claim compilation was tested. Ensure no path outside intended repo is written and no private files staged without review. Keep an implementation/change log and a known-issues list.

## 11. Daily operator routine

Choose project → inspect status → work on earliest blocked gate → run local validation → review outputs → explicitly approve next gate → repeat. Only upload approved render inputs; verify actual request attachment and cost. Use one multi-reference render for a qualified route; require a pilot for an unqualified route. Save the output and review it against the intended inputs. Assemble individually approved clips if the fallback is needed. Review final video before publishing. Archive project manifest and export metadata so future episodes reuse the tested setup instead of reinventing it.

## 12. Source preservation and operating presets

See the [source crosswalk](SOURCE-MAP.md), [Davao case study](case-studies/DAVAO-CASE-STUDY.md) and [render request template](../templates/render-request.json). The original source is a local reference document, not a file to republish in a public repository without permission. The PDF describes a six-step manual process and optional Codex automation; preserve the manual path when automation is unavailable. The 2026-12-10 Davao case is evidence of a successful multi-reference route, not a guarantee of future results. Exact successful prompt, settings and cost remain unknown until the operator supplies them.

For multi-shot post-production preserve reviewed source cut boundaries, then apply the storyboard grid within the reviewed speed limits. Record the retiming and frame choices alongside the silent master. See [assembly and finishing](#8-assembly-and-finishing).
