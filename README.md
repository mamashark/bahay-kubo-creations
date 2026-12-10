# Bahay Kubo Creations

**Memories, rendered differently.**

A local production framework for original city reels, character POVs, Filipino childhood and diaspora memories, cultural stories, and business or community memories. The standard reel runs 12 seconds with eight shots, seven hard cuts and a vertical 9:16 master.

Start with [Quickstart](QUICKSTART.md). The [production playbook](playbook/PLAYBOOK-v2.md) covers creative and review policy. The [Davao case study](playbook/case-studies/DAVAO-CASE-STUDY.md) records why media-library uploads alone do not satisfy request attachment. The [Merkado PH module](pov/merkado-ph/README.md) contains draft Suki and Tindera episodes and a [shared evidence register](pov/merkado-ph/shared-references.json).

```sh
python3 -B scripts/studio.py new projects/my-memory --preset childhood --title "My childhood memory"
python3 -B scripts/studio.py status projects/my-memory
```

Local tools use Python 3.9+ on macOS or Linux. FFmpeg and FFprobe are used for crops, assembly and frame review. Manual editing and provider submission remain operator-controlled. The historical `preflight.py`, `compile_reel.py` and `review_frames.py` commands remain available.

Keep approved media, original photos, request evidence, raw renders, customer data and the original source PDF in private backed-up storage. Use ignored local manifests for private working details. See [publishing and archival](playbook/PUBLISH-ARCHIVE.md) and the [implementation report](playbook/IMPLEMENTATION.md).
