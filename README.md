# Bahay Kubo Creations

**Memories, rendered differently.**

A local production framework for original city reels, character POVs, Filipino childhood and diaspora memories, cultural stories, and business or community memories. The standard reel runs 12 seconds with eight shots, seven hard cuts and a vertical 9:16 master.

Start with [Quickstart](QUICKSTART.md) or resume from [Development Status](DEVELOPMENT-STATUS.md). The [master playbook](playbook/PLAYBOOK-v2.md) covers the Studio v2 production gates and [Reference Fidelity Modes](playbook/REFERENCE-FIDELITY.md). The [original City Reel crosswalk](playbook/SOURCE-MAP.md) traces the preserved methodology. [Workflow v3](playbook/WORKFLOW-v3.md) covers the optional Higgsfield plugin, manual web rendering and individual image-to-video clips. See [Changelog](CHANGELOG.md) for the checkpoint history.

The [Davao case study](playbook/case-studies/DAVAO-CASE-STUDY.md) documents the successful reference attachment correction. The [Merkado PH module](pov/merkado-ph/README.md) holds the shared reference library structure and both episode boards. [The Suki case study](playbook/case-studies/MERKADO-THE-SUKI-CASE-STUDY.md) records the successful MiniMax H3 render and verified silent timing correction. The Tindera remains in preliminary development.

```sh
python3 -B scripts/studio.py new projects/my-memory --preset childhood --title "My childhood memory"
python3 -B scripts/studio.py status projects/my-memory
```

Local tools use Python 3.9+ on macOS or Linux. FFmpeg and FFprobe are used for crops, assembly and frame review. The CLI packages approved assets, checks the local request and records production history. Provider submission requires explicit authorization in the connected ChatGPT session or web interface. The historical `preflight.py`, `compile_reel.py` and `review_frames.py` commands remain available.

The eight reusable Studio Skills live under `.agents/skills/`. See the [portable plugin guide](playbook/PORTABLE-PLUGIN.md) for private reproducible packaging, local Codex qualification and the Work pilot procedure.

Keep approved media, original photos, request evidence, raw renders, customer data and the original source PDF in private backed-up storage. Use ignored local manifests for private working details. See [publishing and archival](playbook/PUBLISH-ARCHIVE.md) and the [implementation report](playbook/IMPLEMENTATION.md).
