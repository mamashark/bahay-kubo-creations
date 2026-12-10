# Merkado PH Memory Archive

A nostalgic digital reconstruction of the original Filipino grocery store at Torslanda torg, Gothenburg, Sweden. Both 12-second episodes are memory montages across different days and seasons. The episode titles are production titles. The rendered reels use silent gameplay-style cuts without on-screen titles.

| Episode | Storyboard | Viewpoint |
|---|---|---|
| 01 · The Suki | [pov: you're a suki at Merkado PH...](episodes/01-the-suki/storyboard-v4.md) | Adult regular customer |
| 02 · The Tindera | [pov: you're the tindera at Merkado PH...](episodes/02-the-tindera/storyboard-v2.md) | Adult Tindera |

The archive uses **Memory Reconstruction**. The Suki v4 production has a visually successful MiniMax H3 render and a technically verified silent master. Its final motion, rights and release reviews remain open. The Tindera v2 board remains a draft with reference, likeness and storyboard decisions pending. Earlier boards remain in each episode folder. Use wide gameplay views to establish the shop and first-person or over-the-shoulder views for hands and exchanges. [Suki case study](../../playbook/case-studies/MERKADO-THE-SUKI-CASE-STUDY.md) · [Resume checklist](../../DEVELOPMENT-STATUS.md#resume-production)

## Shared production files

- [Reference-photo checklist](reference-checklist.md) for gathering and analyzing original photographs.
- [Reference manifest](reference-manifest.md) for mapping photographs to scenes and recording evidence.
- [Environment](environment.md), [brand](brand.md) and [character](characters.md) specifications, with the [Davao visual benchmark](style-board.md).
- [Shared visual assets](visual-assets.md), [asset image prompts](asset-prompts.md), [Suki v4 still prompts](episodes/01-the-suki/still-prompts-v4.md), [master motion prompt](episodes/01-the-suki/workflow-v2/video-prompt.txt), [per-shot motion prompts](episodes/01-the-suki/workflow-v2/motion-prompts/) and [operator confirmation](operator-confirmation.md).
- [Production guide](production.md) and [prompt templates](templates/prompt-templates.md) for the existing v2 workflow.
- [Episode starter](templates/episode/) for a new POV episode. Copy it under `episodes/<episode-slug>/`, replace the title and scene IDs, and add its reference mappings to the manifest. The starter and both episode folders share the same directory depth, so their relative links also work after copying within this module.

Keep original photos in the categorized `references/` library. The private inventory and both episode-local manifest overrides carry the exact paths, hashes and current draft mappings. Store approved stills as `stills/01.png` through `08.png` inside each episode. Keep animation prompts in the episode's `workflow-v2/` and render candidates, approved clips and review artifacts in its `exports/v2/`. The module has Git ignore rules for local reference photos, stills and exports. Keep those media backed up separately.

Ask for explicit approval before uploading local references, initiating paid generation or publishing. Follow [AGENTS.md](../../AGENTS.md), the [PS2 style lock](../../style/ps2-style-lock.md) and the [v2 animation workflow](../../style/workflow-v2.md) throughout.
