# Development status

This checkpoint covers the local Studio v2 framework, Workflow v3 render handoff and two Merkado PH episodes. The standard remains a silent 12-second 9:16 reel with eight shots and seven instantaneous hard cuts.

## Implemented and exercised

| Area | Checkpoint state |
|---|---|
| Original City Reel and Davao | The source crosswalk preserves the original references, fixed timing, PS2 style lock, staged approvals and Edits finishing presets. Davao succeeded on the third attempt once the eight approved images were attached to the actual request. The first two attempts only put them in the media library. Exact model, mode, settings, mention bindings and charge from the successful attempt remain unrecorded. [Crosswalk](playbook/SOURCE-MAP.md) · [Davao case study](playbook/case-studies/DAVAO-CASE-STUDY.md) |
| Studio v2 and Reference Fidelity Modes | The CLI checks fixed timing, evidence, stills, crops, approvals and attempt budgets. Documentary, Memory Reconstruction and Fictional Storytelling use distinct rules for source evidence. Memory Reconstruction distinguishes photographed facts, operator confirmation, proposed reconstruction and material unknowns. Shared fixed geometry anchors proposed gestures and bounded viewpoints. [Master playbook](playbook/PLAYBOOK-v2.md) · [Fidelity modes](playbook/REFERENCE-FIDELITY.md) |
| Merkado shared sources | A public scene inventory and reference IDs link both episodes to one categorized private source library. The local register holds exact file paths, hashes and rights status. The intake has 23 screenshots and 22 unique file hashes. Each episode carries its relevant metadata in an ignored override. [Reference inventory](pov/merkado-ph/reference-manifest.md) |
| The Suki | Storyboard v4 and the matching still prompts document the production. The motion pack includes one eight-reference prompt and eight single-image fallbacks. The operator selected the first checkout still for shot 04. Its later likeness-based alternative was set aside, and the character concept was reserved for Episode 02. [Production files](pov/merkado-ph/README.md) |
| Native crops | The CLI proposes the largest centered integer 9:16 rectangle at native scale. Existing exact 9:16 stills keep the full rectangle. The validator checks the source dimensions, bounds, aspect ratio and output. In Suki, seven 1024 × 1536 sources use `[80,0,864,1536]`. The 941 × 1672 shot 06 uses `[2,4,936,1664]`, ending at exclusive coordinates `(938,1668)`. The previous validator applied a fixed 1536-pixel height limit and rejected this in-bounds crop. The reviewed framing retains the hand, skewer and plate. The original stills are preserved. |
| Workflow v3 | Local commands package approved assets in a private ZIP, validate the capability record, map ordered local hashes to provider media IDs, scope actual binding evidence and the quote, reserve approved credits and record submission, result, visual assessment and settlement. Synthetic regressions exercise the local workflow. [Workflow v3](playbook/WORKFLOW-v3.md) |
| FFmpeg post-production | The conform command detects candidate cuts, accepts operator-supplied boundaries, matches the storyboard grid by frame selection or repetition and flags substantial speed changes. It creates a separate silent master at source resolution and verifies frames and timing. The fallback compiler trims and joins eight accepted clips. Tests exercise both paths with synthetic media. [Post-production](playbook/WORKFLOW-v3.md#frame-accurate-post-production) |

## Outcomes and open decisions

- **The Suki** is visually successful by operator review. The 1440 × 2560 MiniMax H3 original was recovered and verified locally at 24 fps, 294 frames, 12.25 seconds, with all eight scenes, seven hard cuts and unwanted audio. Its boundaries were `0, 32, 56, 97, 154, 193, 225, 269, 294`. The external FFmpeg correction was verified locally at the same resolution and frame rate, with 288 decoded frames, 12.00 seconds, no audio and boundaries `0, 32, 55, 91, 138, 171, 204, 248, 288`. Review the pace and contact in shots 04, 05 and 08, and the packaging and seasonal continuity in full playback. Both SHA-256 values match the operator’s records. The exact external frame selection, provider surface, job ID, binding evidence and cost are unavailable locally. Rights, editorial acceptance and release are separate human reviews. [Suki case study](playbook/case-studies/MERKADO-THE-SUKI-CASE-STUDY.md)
- **Route A** is implemented as an optional local handoff and awaits a live, reviewed qualification. The operator's catalogue lists MiniMax H3 (`minimax_h3`), nine image references maximum, 4–15 whole seconds, 2K, vertical 9:16 and optional start/end frames. The connected ChatGPT session must confirm the current configuration, actual bindings and live quote. The local CLI has no direct provider connection. Route B uses the browser. Route C uses actual per-shot starting frames and local compilation. Suki's historical result does not qualify the exact Route A setup.
- **The Tindera** is the next creative production. It has an eight-shot v2 draft, shared source mappings and preliminary environment and character planning. Its proposed reverse angles, shop hardware, seasonal service order and likeness permission need review. The storyboard is pending approval and no production stills or clips are recorded. [Episode 02 draft](pov/merkado-ph/episodes/02-the-tindera/storyboard-v2.md)
- Scene scores can miss close cuts or flag movement within a shot. The conform requires a fixed source frame clock and FFmpeg/libx264 support for the decoded pixel format. Review the proposed boundaries and speed changes in real time. Colour-managed HDR and finishing in Edits remain operator steps.

The local collaboration setup is complete. Use the [collaboration protocol](COLLABORATION.md) and [production queue](handover/PRODUCTION-QUEUE.md) for ownership and dependencies. Read the relevant [Work to Codex](handover/WORK-TO-CODEX.md) and [Codex to Work](handover/CODEX-TO-WORK.md) entries before starting.

## Reusable Studio Skills · Phase 1

Codex owns the skills milestone. [bkc-studio](.agents/skills/bkc-studio/SKILL.md) routes new, resumed and inspected productions to the applicable gates. [bkc-handover](.agents/skills/bkc-handover/SKILL.md) handles shared file claims, transfers and acknowledgements. Both use the existing playbook, templates and CLI. Alternate formats can follow an operator-approved manual timeline. The current CLI validates `standard-12s`.

The local Codex app server discovered both skills at repository scope. An explicit skill input for each loaded its instructions in a loopback request. The check used a local stub and exercised no hosted model or Work runtime. Both skill files passed YAML and reference checks, and all 21 Studio tests passed.

Keep the repository skill files canonical. For a future Work pilot, package the exact reviewed skill files from a pinned repository revision as a skills-only portable plugin. Verify Work workspace eligibility, discovery and access to the authorized repository context separately. Where Work cannot reach the checkout, use approved excerpts or hand the local check to Codex. No Work package has been built or installed. [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins)

Phase 1 was published as `89335a3`. Local `main` and GitHub `main` were verified at that commit before Phase 2 edits began.

## Reusable Studio Skills · Phase 2

[bkc-storyboard](.agents/skills/bkc-storyboard/SKILL.md) covers briefs, fidelity modes, evidence, continuity planning, timed boards and self-contained shot prompts. [bkc-visual-production](.agents/skills/bkc-visual-production/SKILL.md) covers approved references, reusable visual locks, anchor and per-still review, native crops, and exact approved render inputs. The skills reuse the playbook, templates and CLI. Alternate formats use operator-approved manual checks alongside the current standard-profile tooling.

Codex discovered both skills at repository scope and loaded each skill explicitly against a loopback stub. Local scenario checks covered a Documentary city reel without authentic evidence, a mixed-view Memory Reconstruction POV with proposed staging, a three-shot alternate timeline, and crop geometry and approval failures. The Suki shot 06 crop proposal matched the recorded dimensions and rectangle. All 21 Studio tests passed. Hosted model behavior, Work installation and Work invocation remain untested. The repository files remain the canonical source for any future Work package.

Phase 2 was published as `338b59e`. Local `HEAD` and live `origin/main` matched before Phase 3 edits began.

## Reusable Studio Skills · Phase 3

[bkc-higgsfield](.agents/skills/bkc-higgsfield/SKILL.md) routes qualified provider attempts from live capability checks and exact reference binding through scoped cost approval, submission reconciliation and result registration. [bkc-qa](.agents/skills/bkc-qa/SKILL.md) covers still and video reviews, evidence coverage, defect severity and deterministic finishing. Both use the established playbook and Workflow v3. Work owns the connected provider session and editorial review. Codex owns local technical checks and records. The operator owns approvals.

Codex discovered both skills at repository scope and loaded their instructions explicitly against a loopback stub. Synthetic checks rejected missing, wrong and transposed bindings, stale hashes or approvals, changed quotes and incorrect request duration. All 21 Studio tests passed, including ambiguous submission handling. Read-only checks distinguished The Suki's 12.25-second original with audio from its 12-second silent master and confirmed the expected master cut detections. Synthetic QA reporting separated a missing cut detection from an established missing scene and a sample-only review from complete playback coverage. No new editorial sign-off was recorded. Hosted skill behavior, native Work availability and live Route A qualification remain unverified.

Phase 3 was published as `02008ff`. Local `HEAD` and live `origin/main` matched before Phase 4 edits began.

## Reusable Studio Skills · Phase 4

[bkc-post-production](.agents/skills/bkc-post-production/SKILL.md) routes verified originals and approved clips through local inspection, reviewed cuts and retiming, deterministic conformance or assembly, and independent master verification. [bkc-publishing](.agents/skills/bkc-publishing/SKILL.md) requires distinct media and GitHub approvals and covers destination-specific finishing, rights, archive evidence and remote verification.

All eight skill frontmatter checks passed. Codex discovered both new skills at repository scope and loaded their instructions explicitly against a loopback stub. All 21 Studio tests passed. Targeted local checks rejected a missing original, a wrong hash and invalid source boundaries. The Suki's original and silent master matched their stored hashes before and after read-only inspection. The original has 294 frames and audio. The master has 288 frames, 12.00 seconds, no audio and the expected cut detections. The conform plan flagged shots 04, 05 and 08 for substantial retiming. Synthetic publication walkthroughs held releases with pending editorial, music rights or destination approval and kept Git-only and media-only authorizations separate. No new editorial or rights approval was recorded.

Phase 4 was published as `71100a5`. Local `HEAD` and live `origin/main` matched before Phase 5 edits began.

## Reusable Studio Skills · Phase 5

The private, instruction-only Bahay Kubo Creations plugin `0.1.0` was built from the full Phase 4 commit `71100a57c8ce6aee808a524754d6340a7ed396c4`. The canonical eight repository skills are unchanged. The ignored pilot folder `private/plugin-pilot/0.1.0/` holds the unpacked plugin, deterministic ZIP and separate provenance record. A byte-identical rebuild, exact nine-file allowlist, canonical and generated SHA-256 values, manifest and repository links passed. The bundle contains no provider connections, hooks or production assets. [Packaging and installation](playbook/PORTABLE-PLUGIN.md)

The initial installation in the disposable Codex profile preceded the standalone archive audit. Codex removed that installation, completed the archive audit, and reinstalled the same audited package before qualifying instruction loading. The app server recognized version `0.1.0` and all eight namespaced skills, and captured each skill's full explicit instruction load against a loopback stub. Canonical and plugin entries coexist inside the checkout. The installed names distinguish them, and running outside the checkout isolates plugin discovery. Missing-checkout instructions were loaded in an empty directory, and a denied-read fixture exercised the missing-permission case locally. No hosted task execution was exercised. A synthetic version bump, rollback and final uninstall succeeded. All 21 Studio tests passed.

Phase 5 packaging was published at `3a955e4`. Work completed the operator-approved repository-based qualification at that checkpoint. All eight canonical skills were accessible, and Work followed `bkc-studio` and `bkc-handover` from the checkout. Repository-based execution is the supported Work workflow. [Work qualification](handover/WORK-TO-CODEX.md#2026-12-10--phase-5-work-qualification-and-integration-review)

The private personal marketplace resolves to the audited package. Work's tested native invocation of `bkc-studio` returned `skill package is not available`. Native Work execution remains an unresolved compatibility limitation. The package and its provenance are retained privately for future qualification. Work reported Higgsfield tools in its separate tool inventory. Live Route A is still pending. [Qualification and installation](playbook/PORTABLE-PLUGIN.md#chatgpt-work-qualification)

## Infrastructure freeze

Use the [production queue](handover/PRODUCTION-QUEUE.md) in priority order. Defer the visual production dashboard, further skill packaging and other infrastructure work unless a critical production blocker is identified. Keep the eight canonical skills and portable package as the baseline. Record separately approved production qualifications against their exact tool, files, and scope.

## Resume production

1. Reopen this repository and restore the private backup if needed. Keep the originals in the Merkado reference library and the ignored shared register, per-episode manifest overrides, stills, prepared crops, renders and exports in their established paths. The public Suki project manifest is a draft snapshot; the local override points at the v4 board. The local Tindera override points at its v2 draft.
2. Check each local project. Phase 5 read-only checks again returned `Brief needs audience` for both The Suki and The Tindera. Record the audience in each local brief only after the operator explicitly approves its definition. Complete remaining brief and budget inputs, then resolve the G1/G2 evidence and storyboard reviews. Record approvals only after human review of the current scope.

   ```sh
   suki=pov/merkado-ph/episodes/01-the-suki
   tindera=pov/merkado-ph/episodes/02-the-tindera
   python3 -B scripts/studio.py status "$suki"
   python3 -B scripts/studio.py status "$tindera"
   python3 -B scripts/studio.py scopes "$tindera"
   python3 -B scripts/studio.py validate "$tindera"
   ```

3. For Suki, open the archived silent master under `exports/v2/` in its episode folder. Review cut positions, the flagged movement and continuity, rights and delivery in the editor. Both assets are archived separately in this folder and indexed in the private episode record `production-record.local.json`. Use the existing master for release review. [Case study](playbook/case-studies/MERKADO-THE-SUKI-CASE-STUDY.md) · [Release and archive checklist](playbook/PUBLISH-ARCHIVE.md)
4. For Tindera, review its storyboard, location evidence, character, environment, style and permissions before asking the operator to authorize still 01. Use the approved first still to lock continuity. For each subsequent still, run `studio.py crop-plan` on its PNG, confirm framing, use `studio.py crop` with the reviewed manifest rectangle, then record hashes and scope-specific human approval for each still and crop. Validate and prepare motion prompts after those reviews. [Quickstart](QUICKSTART.md) · [QA checklist](templates/approval-checklist.md)
5. For direct generated-image saving qualification, use an existing authorized generated image if the desktop surface supports it. Save into an ignored location and independently check the expected file, native dimensions and SHA-256. Record the route and any integrity or format change. A new generation or upload requires separate approval.
6. To qualify Route A, use `python3 -B scripts/studio.py prepare-v3 "$tindera" plugin-pilot --route A` when its prerequisites pass, or select an already-approved episode. Obtain explicit upload authorization. In the connected ChatGPT session, verify the live model, all eight actual request attachments and required mentions against the ordered local hashes and media IDs. Obtain the actual quote, record binding, quote and request scopes, and get explicit spend and submission approval. Validate and register locally before submitting once. Record the job ID, review the result and settle the actual charge. Any changed asset, mapping, prompt or setting requires renewed review of affected scopes. Ambiguous submissions need manual reconciliation before any separately approved retry. [Binding and quote procedure](playbook/WORKFLOW-v3.md#bind-quote-approve-and-reserve)
7. For the end-to-end production review, trace the approved brief, evidence, stills, crops and render records through technical and editorial QA, the silent master and the private archive. Review any new result against the approved crops in motion and at the cuts. For a multi-reference candidate run `conform_reel.py` in report mode, review or correct its boundaries and speed changes, then save and verify a new silent master. Use the fallback compile workflow for accepted individual clips. Preserve the raw candidate and keep release manual. [Conform commands](playbook/WORKFLOW-v3.md#frame-accurate-post-production)

## GitHub checkpoint

Run `python3 -B -m unittest discover -s tests -v` and review the exact tracked and candidate paths for credentials, environment secrets, the source PDF, private photos or likeness, customer data, local manifests, media and temporary files. Review `git diff --cached --check` and the complete staged diff after staging the audited files. Keep private assets in the local archive. Commit and push only after explicit publication approval. [Publication gates](playbook/PUBLISH-ARCHIVE.md)
