# Merkado PH POV reels

A nostalgic digital reconstruction of the original Filipino grocery store at Torslanda torg, Gothenburg, Sweden. Both 12-second episodes are memory montages across different days and seasons. The episode titles are production titles. The rendered reels use silent gameplay-style cuts without on-screen titles.

| Episode | Storyboard | Viewpoint |
|---|---|---|
| 01 · The Suki | [pov: you're a suki at Merkado PH...](episodes/01-the-suki/storyboard.md) | Adult regular customer |
| 02 · The Tindera | [pov: you're the tindera at Merkado PH...](episodes/02-the-tindera/storyboard.md) | Adult Tindera |

Both boards are preliminary. Scene IDs and reference categories are assigned. Original production photos, visual locks and shot approvals are pending. Keep the wide gameplay views as the main way to recognize the shop, with first-person and over-the-shoulder cuts for hands and exchanges.

## Shared production files

- [Reference-photo checklist](reference-checklist.md) for gathering and analyzing original photographs.
- [Reference manifest](reference-manifest.md) for mapping photographs to scenes and recording evidence.
- [Environment specification](environment.md) and [character specification](characters.md) for continuity across both episodes.
- [Production guide](production.md) and [prompt templates](templates/prompt-templates.md) for the existing v2 workflow.
- [Episode starter](templates/episode/) for a new POV episode. Copy it under `episodes/<episode-slug>/`, replace the title and scene IDs, and add its reference mappings to the manifest. The starter and both episode folders share the same directory depth, so their relative links also work after copying within this module.

Keep original photos in the categorized `references/` library. Store approved stills as `stills/01.png` through `08.png` inside each episode. Keep animation prompts in the episode's `workflow-v2/` and render candidates, approved clips and review artifacts in its `exports/v2/`. The module has Git ignore rules for local reference photos, stills and exports. Keep those media backed up separately.

Ask for explicit approval before uploading local references, initiating paid generation or publishing. Follow [AGENTS.md](../../AGENTS.md), the [PS2 style lock](../../style/ps2-style-lock.md) and the [v2 animation workflow](../../style/workflow-v2.md) throughout.
