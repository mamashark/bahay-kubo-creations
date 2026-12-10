# Studio Workflow v3

Workflow v3 adds a local handoff and evidence trail for provider rendering. The creative and approval gates stay in the Studio v2 production playbook. The standard reel is silent, 9:16 and 12.00 seconds, with eight shots and seven instantaneous hard cuts. Use the approved crops as the authority for appearance. Give each shot one primary action, two independent background actions and an ambient cue. Keep movement in real time, camera motion small and prompts focused on motion. Compare the output with the approved crops in motion and at the cuts. [Production playbook](PLAYBOOK-v2.md) · [Davao case study](case-studies/DAVAO-CASE-STUDY.md)

| Route | Request | Qualification |
|---|---|---|
| A · Higgsfield plugin | One 12-second multi-reference request in a ChatGPT session with Higgsfield tools present | Preferred after a reviewed, separately approved pilot of the same configuration. The pilot exercises all eight actual bindings. |
| B · Higgsfield web | One 12-second multi-reference request, prepared and submitted manually in the browser | Match documented, approved evidence for the exact configuration or qualify it with a pilot. |
| C · Individual image-to-video | One actual opening-frame request per shot, then approved clips assembled locally with FFmpeg | Pilot the actual start-frame route and visual style. Each clip request needs its own attachments, quote and spend approval. |

Davao established that media-library uploads and actual request attachments are different. Its successful result is evidence for the web attachment method. The exact successful settings and price are still undocumented. Moving to a plugin, using a materially different model, mode, attachment method, resolution or style needs its own evidence and approval. A start-frame pilot qualifies the start-frame route only. Keep the historical Davao project and prior prompts for reproducibility. [Davao case study](case-studies/DAVAO-CASE-STUDY.md)

## Local Codex and the connected ChatGPT session

**Local Codex / Studio CLI** checks approved sources and exact crops, packages files and prepares a local draft, validates recorded evidence, reserves approved costs, records submission receipts and results, samples frames, and assembles the silent master. All commands here are local. Local records are Studio data and are never passed through wholesale as provider tool arguments.

**Connected ChatGPT session / operator** inspects the actual installed tool descriptions and model catalogue, obtains authorization before uploading, takes the exact approved PNGs and prompt, verifies the ordered request bindings and any required mentions, and obtains a quote for those settings. After the operator approves this exact local reservation and explicitly authorizes submission, the connected session can submit the approved request once and return the actual job ID and later result metadata. For Route B the operator performs those steps in Higgsfield web.

A connection in ChatGPT gives no implicit filesystem access or local CLI integration. Extract the ZIP locally and explicitly transfer the intended files to the authorized surface if it can receive them. Verify the files by digest and thumbnail where supported. Upload authorization is separate from cost and submission approval. If the surface cannot receive approved PNGs, show exact request bindings, or quote the actual configuration before submission, use Route B or C after applying their gates.

## MiniMax H3 plugin catalogue

The operator confirmed the plugin model ID `minimax_h3`, model name MiniMax H3, up to 9 image references, 4–15 whole seconds, 2K, vertical 9:16, and optional start and end frames. Route A uses 8 images and 12 seconds at 2K. The model identifier is for the plugin catalogue and is separate from web labels and API identifiers. Public descriptions provide background on H3. The connected session still must verify the model, available fields, mode, prompt limit, attachment semantics, audio behavior and account quote. [Higgsfield model selection](https://higgsfield.ai/enterprise-help-center/platform/ai-models) · [MiniMax H3 Reference-to-Video overview](https://console.higgsfield.ai/models/minimax/h3/reference-to-video/playground)

Route A's drafting defaults cover the operator-confirmed catalogue subset. Leave optional start and end frames unused for the standard eight-reference reel. Mixing dedicated frames with the multi-reference request calls for verified support and a separately qualified configuration. Reference-to-video guides an output. A dedicated starting-frame control is required for Route C. If audio can be disabled, record `configuration.audio_strategy: "provider_off"` and verified `capabilities.silent: true`. If the actual surface generates native audio with no off setting, a reviewed request can use `"strip_locally"` with verified `capabilities.native_audio: true`. Retain the raw result privately and use a silent local master. These are Studio recording fields, independent of any provider setting names.

## Prepare a private handoff

The CLI requires approved stills, approved crops, approved sources and locks, and the brief and budget gates. Use the existing motion prompts, or point to a reviewed revision with `--prompt`. The output is a private directory with one `render-ready.zip`, an extracted prompt, the ordered manifest, and a separate local request draft. The archive has only approved crop PNGs, the motion draft and the ordered handoff manifest. It excludes original photos, likeness material, cost records and provider IDs. Crop hashes are verified before packaging.

```sh
episode=projects/my-memory
python3 -B scripts/studio.py prepare-v3 "$episode" plugin-pilot --route A
python3 -B scripts/studio.py prepare-v3 "$episode" web-pilot --route B
python3 -B scripts/studio.py prepare-v3 "$episode" clip-01-pilot --route C --shot 01
```

Choose the route for the attempt. The example commands prepare independent drafts without submitting. Use `--untagged` for explicitly verified ordered-only binding. The tagged master has exactly two logical references per shot and both must be resolved through the actual supported controls. A draft can be inspected with `unzip -l`. Use a new package/attempt ID for a material change or later attempt.

## Bind, quote, approve and reserve

1. Inspect the eight actual attachments on the request. Match each to the ZIP manifest's ordered slot, local basename, SHA-256 and thumbnail. Capture the actual label and provider media ID where exposed. Route A requires distinct media IDs for all eight selected attachments. Check the actual request assembly or supported structured reference list and the provider-resolved order. A media library, pasted tags and generated images are separate evidence. For Route C verify the selected opening frame in its dedicated control.
2. Fill the draft's model, mode, attachment method, settings and capability review using the actual surface. Leave unsupported controls out of the provider request. Store redacted local binding evidence and reference it by path and hash in `binding_evidence`. Scope the human binding review to this exact list and prompt using `binding-scope`. Where chips are required verify both mentions per shot.
3. Obtain the actual account quote for these settings and refs. Record the displayed units and amount, where and when it was seen, and a redacted local artifact by path and hash in `quote_evidence`. Record `quote-scope` for the verified quote. The cost unit must match the project budget. The approved attempt limit must cover the quote and fit in the remaining budget.
4. An operator approves the current request and records the spend review. A new configuration or Route A's first use stays a `pilot`. A production request links the approved qualification. For Route A use the registered, approved pilot's `renders/<pilot-id>/result.json` and SHA-256 in the [qualification template](../templates/route-qualification.json), with the identical configuration and a human review.
5. Set the request status to `ready` and record `request-scope` after the human approval. Run validation and register locally. Registration snapshots the exact prompt, request, binding evidence and quote evidence and reserves the approved cap. It makes no provider call. If any material info changes, recalculate the affected scopes and obtain the corresponding review again. Changes to reference selection, order, file hash or crop approval, media IDs, prompt and render settings invalidate the affected binding, quote and spend records.

```sh
request=private/workflow-v3/plugin-pilot/request.local.json
python3 -B scripts/studio.py binding-scope "$episode" "$request"
python3 -B scripts/studio.py quote-scope "$episode" "$request"
python3 -B scripts/studio.py request-scope "$episode" "$request"
python3 -B scripts/studio.py validate "$episode" --request "$request"
python3 -B scripts/studio.py register "$episode" "$request"
```

Use [the plugin handoff instructions](../templates/plugin-handoff-v3.md) when working in connected ChatGPT. Before submitting, compare the live configuration, scope and quote with the reserved version and obtain explicit submission authorization. Stop if anything differs.

## Job receipts, outcomes and cost history

Record the provider's actual generation job ID with the reservation's `approval_scope` using [the submission template](../templates/submission-v3.json). Use `submitted` when the job ID is known, `ambiguous` when a call may have submitted without a usable receipt, and `not_submitted` only after confirming the generation never started. Studio blocks new reservations while a v3 reservation lacks a receipt or has an ambiguous state. It preserves the first receipt and records a separate resolution for an ambiguous state.

For a timeout, lost response or uncertain charge, check provider job history and billing with read-only controls before considering another request. A paid, failed, rejected or ambiguous request never triggers an automatic retry. A later manual attempt needs a new attempt ID, quote and explicit approval. Close an unsubmitted reservation at zero only on verified evidence. Keep unknown charges reserved until settled.

Save the raw candidate inside its assigned `renders/<attempt-id>/` folder. Inspect opening, middle and final frames, real-time playback, and both sides of each cut. Record geometry, identity, clothing, architecture, textures, signage, food presentation, shadows, contact, drift and cut timings. For an approved result, use [the visual assessment template](../templates/visual-assessment-v3.json). Provide one reviewed entry per bound shot, with its source crop hash, the output hash, review frame rate and observed frame boundaries. For an eight-shot candidate supply nine boundaries, including the exclusive end. For a single clip supply the opening boundary and the exclusive end of the reviewed span. Result registration links the assessment and raw output by hash, and requires the recorded job ID. Use [the v3 result template](../templates/attempt-result-v3.json).

```sh
python3 -B scripts/studio.py submission "$episode" submission.local.json plugin-pilot
python3 -B scripts/studio.py result "$episode" result.local.json plugin-pilot
python3 -B scripts/studio.py settle "$episode" settlement.local.json plugin-pilot
python3 -B scripts/studio.py history "$episode"
python3 -B scripts/studio.py costs "$episode"
```

Use settlement only for an unresolved actual charge after registering an outcome. Keep outputs, receipts, hashes, assessment and ledger in private backed-up storage; redact credentials and signed media URLs. [Settlement template](../templates/cost-settlement.json) · [Archive and publishing](PUBLISH-ARCHIVE.md)

## Frame-accurate post-production

For Routes A and B, use the local conform command on a visually accepted multi-shot candidate with a constant source frame clock. The first command detects cut candidates and reports source properties. The second uses operator-corrected boundaries for a timing plan and records all speed changes. Use `review_frames.py --cuts` at the source frame rate to inspect those cuts. The example boundaries are from The Suki and should be replaced with the reviewed boundaries of the actual input. [The Suki case study](case-studies/MERKADO-THE-SUKI-CASE-STUDY.md)

```sh
source_render="$episode/renders/plugin-pilot/candidate.mp4"
python3 -B scripts/conform_reel.py "$source_render"
python3 -B scripts/conform_reel.py "$source_render" --fps 24 \
  --source-cuts 0 32 56 97 154 193 225 269 294 \
  --report "$episode/renders/plugin-pilot/conform-plan.local.json"
python3 -B scripts/review_frames.py "$source_render" \
  "$episode/renders/plugin-pilot/observed-review" --fps 24 --cuts 0 32 56 97 154 193 225 269 294
```

After reviewing the plan, run the conform with `--output` and the same reviewed boundaries. For shots at or above the 15% default speed threshold, the operator supplies `--approve-speed-changes` after review. The command keeps the source intact, preserves decoded pixel format and coded resolution, creates a silent lossless MP4 and saves a JSON report beside it. Its frame hashes confirm the chosen decoded frame at each target position. Scene-score detections are a separate check that can miss subtle cuts or flag movement within a shot. Review any missing or extra detections, the cut frames, and full-speed playback. The command requires FFmpeg with libx264 support for the source pixel format. Keep the archived raw candidate if a separate colour-managed or delivery encode is needed.

```sh
python3 -B scripts/conform_reel.py "$source_render" --fps 24 \
  --source-cuts 0 32 56 97 154 193 225 269 294 --approve-speed-changes \
  --output "$episode/exports/v2/conformed-silent.mp4"
```

Route C starts with eight individually approved clips. Apply the existing clip hashes and scopes, then use `studio.py compile` to trim to the fixed grid, concatenate with hard cuts and remove audio. At 24 fps the standard boundaries are 0, 32, 55, 91, 138, 171, 204, 248 and 288. At 30 fps they are 0, 40, 69, 114, 172, 213, 255, 310 and 360. Keep the historical Edits preset as a finishing starting point, with 2K and HDR where properly supported and colour-managed. Publication is a separate manual approval. [Studio assembly](../QUICKSTART.md#assemble-or-finish) · [Original finishing preset](PLAYBOOK-v2.md#8-assembly-and-finishing)
