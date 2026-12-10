# Local implementation report

This report records the original Studio v2 implementation. See [Development Status](../DEVELOPMENT-STATUS.md) for subsequent work, verified outcomes and current production gates.

## Repository layout

```text
AGENTS.md, README.md, QUICKSTART.md
playbook/
  PLAYBOOK-v2.md, SOURCE-MAP.md, PUBLISH-ARCHIVE.md, IMPLEMENTATION.md
  archive/             Previous root instructions and README
  case-studies/        Davao attachment incident and migration status
templates/             Project, shot, source, request, qualification, cost and QA templates
scripts/               Studio CLI and manifest checks, plus the historical tools
tests/                 Synthetic validation and FFmpeg integration tests
style/                 Historical PS2 style lock and animation workflow
cities/davao-city/     Historical city reel, source assets and workflow-v2
pov/merkado-ph/        Shared brand, style and references, with Suki and Tindera drafts
projects/              Generated when a new production uses this destination
bkc-studio-v2-kit/      Supplied v2 source kit
bahay-kubo-studio-kit/  Earlier source kit
```

Modified `.gitignore`, `AGENTS.md` and `README.md`. Added `QUICKSTART.md`, `scripts/studio.py`, `scripts/studio_manifest.py`, `tests/test_studio.py` and the playbook, templates and Merkado files listed below. SHA-256 comparison confirmed all 97 pre-existing files in the Davao, Merkado, style and source-kit trees remained identical. The archived root instructions preserve the prior text. The source PDF stayed out of the repository.

- `playbook/` gained the playbook, crosswalk, publishing and archival guide, this report, two historical root copies and two Davao case files.
- `templates/` gained `project.json`, `shot-template.json`, `reference-manifest.json`, `reference-entry.json`, `render-request.json`, `route-qualification.json`, `attempt-result.json`, `cost-settlement.json`, `approval-checklist.md`, `qa-report.md`, `storyboard.md`, `character.md`, `environment.md`, `style-board.md` and `still-prompt.md`.
- `pov/merkado-ph/` gained `brand.md`, `style-board.md` and `shared-references.json`. Both episodes gained `project.json` and `reference-manifest.json`. Their existing storyboard text and specifications remain historical working documents. Use the root quickstart for new manifests and motion prompts.

The compiler's existing cumulative half-up math already matched the required grid. The studio CLI reuses it and checks approvals and asset fingerprints before assembling. The new crop command writes a distinct versioned derivative. The new video prompt describes motion and preservation of visible source features. The still-image style lock and historical video prompts retain the earlier styling language. Multi-reference qualification is configuration-specific and keeps start-frame pilot results scoped to the start-frame route. Remote provider work, publication, finishing, custom timelines and local still-only motion remain operator-controlled.

## Verification

Run the tests from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/preflight.py cities/davao-city
python3 -B scripts/preflight.py cities/davao-city --workflow v2
git status --short --branch
```

| Check | Result |
|---|---|
| Presets and local scaffolding | All seven presets, draft status and refusal to overwrite an existing project passed. |
| Source integrity | Missing asset, changed hash, duplicate shot ID and duplicate still bytes, out-of-workspace path and invalid mapping rejected. |
| Dimensions and review gates | Invalid native still and crop dimensions, missing character/environment/crop approvals and stale storyboard scope rejected. Local crop generation and no-overwrite check passed. PNG dimension checks read and verify the image header. Crop preparation decodes the still with FFmpeg. |
| Provider request structure | Qualified multi-reference, pilot and actual start-frame paths passed against synthetic evidence. Wrong shot or crop, duplicate label, missing thumbnail/attachment attestation, unresolved mentions, unqualified model, failed qualification, absent starting-frame capability, missing spend approval and changed request scope rejected. |
| Attempt costs | Local registration, cumulative cap, prompt snapshot, immutable results, open reservations and later settlement passed. Synthetic reviews represent recorded attestations. |
| Timing and assembly | All cumulative cut boundaries at 24 and 30 fps passed. Both silent 12-second test masters decoded to 288 and 360 frames respectively. Actual decoded shot ranges matched the cut grid. A one-frame-short clip failed without publishing output. |
| Frame sampling | FFmpeg extracted 24 samples from each assembled test master and refused the short individual clip. |
| Existing production compatibility | Both Davao preflights passed with the actual eight local stills. Both Merkado manifests loaded as pending evidence drafts. Original assets were byte-for-byte unchanged. |
| Git exclusions | Local private media, raw attempts, private manifest variants, secrets and source PDF exclusion checked. Repository staging was left untouched. |

## Outstanding approvals and checks

- The successful Davao MP4 was unavailable. Its actual cuts, specs and fidelity could not be rechecked. The exact successful settings and quote, shot 06 lighting, tight crop margins and final audio/export approval remain open.
- Original Merkado shop and likeness photos are pending. Environment, brand, character, still and crop approvals for both episodes are pending.
- Provider attachment, reference chips, current capabilities, account pricing and billing require direct operator evidence for each paid request. No live UI or API validation, paid rendering, route pilots, external uploads or publishing were performed.
- Human assessment of production motion, source fidelity, grade, music rights, 2K/HDR colour management, final release and platform delivery was outside local technical testing. The manual still-animation alternative did not produce production clips.

After implementation approval, intake original Merkado references and approve the Suki storyboard before generating still 01. Use the [Git publishing instructions](PUBLISH-ARCHIVE.md#first-github-publication) separately when ready.
