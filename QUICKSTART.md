# Quickstart

Run these commands from the repository root with Python 3.9 or newer. FFmpeg and FFprobe are needed for cropping, compiling and sampling frames. All commands are local.

For an existing production restore the private asset backup and local manifest overrides first. The public checkout contains templates, evidence IDs and versioned prompts. Consult the current [resume checklist](DEVELOPMENT-STATUS.md#resume-production) before starting paid work.

## Start a draft

```sh
python3 -B scripts/studio.py new projects/my-memory --preset childhood --title "My childhood memory"
python3 -B scripts/studio.py status projects/my-memory
```

Presets are `city`, `pov`, `childhood`, `diaspora`, `culture`, `community` and `memory`. A city can live at `cities/<slug>`. For the active Merkado drafts use `pov/merkado-ph/episodes/01-the-suki` or `pov/merkado-ph/episodes/02-the-tindera`. Choose `--fidelity documentary`, `--fidelity memory_reconstruction` or `--fidelity fictional_storytelling`. Documentary is the default. Review the [fidelity rules and evidence labels](playbook/REFERENCE-FIDELITY.md). The current validator supports the standard 12-second grid only. A draft returning an unmet requirement is expected.

## Approve the story and stills

```sh
cp projects/my-memory/project.json projects/my-memory/project.local.json
cp projects/my-memory/reference-manifest.json projects/my-memory/reference-manifest.local.json
python3 -B scripts/studio.py scopes projects/my-memory
```

The ignored local files take precedence. Edit them for private work. Add the audience, platform and project budget to the local project manifest. File reference photos under `references/`, use [the reference entry template](templates/reference-entry.json), and link IDs from each shot. A path is relative to the project. Shot source and lock paths may point to shared files elsewhere inside this repository. For Merkado, intake originals once in the shared register, then copy only the relevant metadata rows to each episode reference manifest and rebase their relative paths. Keep one physical copy of each original.

Record the storyboard with [the shot pattern](templates/shot-template.json), lock character, style and environment, then record human approvals with date, reviewer and findings. Review still 01 before using it as a continuity reference. Review each subsequent native 1024 × 1536 PNG before saving its hash and approval. Use the [still prompt pattern](templates/still-prompt.md) and [approval checklist](templates/approval-checklist.md).

```sh
python3 -B scripts/studio.py hash projects/my-memory/stills/01.png
python3 -B scripts/studio.py scopes projects/my-memory
```

Hash the actual storyboard, locks, source files and stills. Run `scopes` after adding hashes. Copy the printed scope only when approving or re-approving its current contents. The CLI does not create approval records. A changed hash, storyboard mapping, lock, crop or selected clip needs review before its new scope is recorded.

## Prepare exact crops and motion drafts

`crop-plan` calculates the largest centered 9:16 rectangle at native pixel scale using the PNG's actual dimensions. Review the composition and use the proposed values or record a reviewed offset in the local manifest. The command leaves the source and manifests untouched.

```sh
python3 -B scripts/studio.py crop-plan projects/my-memory/stills/01.png
for shot in 01 02 03 04 05 06 07 08; do
  python3 -B scripts/studio.py crop projects/my-memory "$shot" || break
done
python3 -B scripts/studio.py scopes projects/my-memory
python3 -B scripts/studio.py validate projects/my-memory
python3 -B scripts/studio.py prompts projects/my-memory
```

Record each crop's printed SHA-256, re-run `scopes`, and inspect the crop at its actual size before recording its review and scope. Check framing, source detail, character and environmental continuity by eye. A crop defaults to x=80, y=0, 864 × 1536. Use a new filename to prepare and approve a revision. The motion drafts use exactly two ordered logical markers per shot and one master prompt, plus individual starting-frame prompts. For a provider that uses order alone, use `prompts --untagged` when generating the drafts. Where a provider needs a visual chip, bind each logical marker with the actual picker and check all occurrences. Store the local draft and request-specific mapping so the approval can be reproduced.

For an existing source with different native dimensions, record its exact PNG size as `still.native_dimensions: [width, height]` and its crop as `render_input.crop: [x, y, width, height]`. Studio checks the declared size against the source PNG and requires an in-bounds, exact 9:16 rectangle. If the source is already exact 9:16, use the whole image rectangle. The original still and its render input each require human review.

## Choose a Workflow v3 rendering route

After the stills and crops are approved, use `prepare-v3` to package the approved crops, motion prompt and ordered reference manifest in a private ZIP. Route A uses the connected Higgsfield plugin after qualification. Route B uses the Higgsfield website and Route C uses a per-shot starting frame followed by local FFmpeg assembly. The CLI handles local validation, reservations, submission receipts and visual review. Consult the binding, quote and result steps before uploading or submitting. [Workflow v3](playbook/WORKFLOW-v3.md)

```sh
python3 -B scripts/studio.py prepare-v3 projects/my-memory plugin-pilot --route A
python3 -B scripts/studio.py history projects/my-memory
```

## Prepare one legacy manual attempt

```sh
cp templates/render-request.json projects/my-memory/request.local.json
cp templates/route-qualification.json projects/my-memory/qualification.local.json
python3 -B scripts/studio.py request-scope projects/my-memory request.local.json
python3 -B scripts/studio.py validate projects/my-memory --request request.local.json
python3 -B scripts/studio.py register projects/my-memory request.local.json
python3 -B scripts/studio.py costs projects/my-memory
```

Fill both templates before validating a production request. The configuration must match approved evidence for the same provider, model, mode, attachment method, resolution, tagging method and style board. Qualification evidence is a local QA report, approved pilot result or equivalent prior evidence with its SHA-256. For a separate, explicitly authorized pilot, choose `purpose: "pilot"` and leave qualification empty. Pilots still require approved crops, actual request attachments, current capabilities, budget and per-attempt spend approval. A start-frame pilot must use one actual attached opening frame. A multi-reference pilot must exercise the actual eight-reference configuration.

Inspect the request tray with permission to upload where needed, then attest to the selected thumbnails, actual slots or chips and prompt bindings. For a start-frame request keep one matching row, set `route` to `start_frame`, set `tagged_prompt` to false, use the corresponding motion prompt and request a supported duration covering the kept frames. Use the actual UI slot name in `actual_reference_label`. Check the current quote and limitations before manually submitting. Fill the spend review, mark the request `ready`, then copy the printed scope into `approval_scope`. `register` rechecks the request and reserves its approved cap locally under `renders/<attempt-id>/request.json` and snapshots the local prompt beside it. Use a new ID and approval for each retry. A provider attachment or prompt change requires a fresh review.

Save any downloaded candidate privately beside its registered request. Use a fresh result manifest after QA. A rejected or failed render may still be charged. An unknown actual cost keeps the reservation open in the ledger. When the verified charge arrives, fill [the settlement template](templates/cost-settlement.json) as `settlement.local.json` in the project and run `python3 -B scripts/studio.py settle projects/my-memory settlement.local.json attempt-001`. Record a cancelled attempt at zero only after verifying no charge. When recording the outcome, the output path is project-relative and constrained to that attempt folder.

```sh
cp templates/attempt-result.json projects/my-memory/result.local.json
python3 -B scripts/studio.py result projects/my-memory result.local.json attempt-001
python3 -B scripts/studio.py costs projects/my-memory
```

Use the real registered ID in place of `attempt-001`. For a pilot, retain its review and use it to qualify only the configuration actually reviewed. This workflow records evidence and approvals locally. Operator checks are required in the provider and the editor.

## Assemble or finish

For fallback clips, examine the actual opening frame, crop and usable motion. If the selected span starts later, trim into a new source in the editor first so the approved span starts at frame zero. Place or map eight approved clips and hash them, set the FPS and assembly size in the manifest, then record their review and scope. With explicit approval this same step can assemble eight local still-image animation clips exported from an editor. The local CLI does not animate production stills.

```sh
python3 -B scripts/compile_reel.py --print-grid --fps 24
python3 -B scripts/studio.py compile projects/my-memory --output exports/v2/master.mp4 --size 1080x1920
python3 -B scripts/review_frames.py projects/my-memory/exports/v2/master.mp4 projects/my-memory/exports/v2/review --fps 24
```

For a multi-reference candidate, run `python3 -B scripts/conform_reel.py path/to/candidate.mp4` to detect cuts without changing media. Review the boundaries before planning and saving a new silent conform. Archive the raw candidate and silent master separately from the finished delivery. [Conform commands](playbook/WORKFLOW-v3.md#frame-accurate-post-production) · [Edits preset](playbook/PLAYBOOK-v2.md#8-assembly-and-finishing) · [Publishing and archival](playbook/PUBLISH-ARCHIVE.md)

## Verify a checkpoint

```sh
python3 -B -m unittest discover -s tests -v
git diff --check
git status --short --branch
```

Audit both the intended changes and tracked paths for credentials, the original PDF, local manifests, personal data and media before staging. Keep the originals in private storage. Review the staged diff and obtain explicit publication approval before committing or pushing.
