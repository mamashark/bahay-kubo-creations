---
name: bkc-storyboard
description: Develop a Bahay Kubo Creations concept, creative brief, reference plan, or shot-by-shot storyboard. Use for creative planning and brief, evidence, and storyboard review before still production.
---

# BKC Storyboard

Work leads creative direction and reference assessment. Codex checks the local timeline, source mappings and approval scope. The operator reviews the brief, evidence, continuity locks and storyboard.

## Inputs and references

Start with [bkc-studio](../bkc-studio/SKILL.md) when the project or current gate is unclear. Gather the concept or latest board, audience, platform, emotional objective, intended format, point of view, fidelity mode and available evidence. Follow the [master playbook](../../../playbook/PLAYBOOK-v2.md#3-storyboard-and-shot-design) and [Reference Fidelity Mode](../../../playbook/REFERENCE-FIDELITY.md). Use the [storyboard](../../../templates/storyboard.md), [shot](../../../templates/shot-template.json), and [reference entry](../../../templates/reference-entry.json) templates. Resolve references in the BKC checkout. With limited access, use authorized excerpts and mark unverified sources and checks.

## Procedure

1. Develop or refine the brief. Specify what the audience should feel, whose perspective carries the story and how the viewing platform shapes the delivery. Apply this to city reels, character POVs, personal memories, cultural stories and new formats. Keep unresolved audience and other operator decisions pending. Use the fixed eight-shot, 12-second grid only for `standard-12s`. For another format, adapt the storyboard template, propose a timeline and review criteria for operator approval, and use manual timing checks. The current CLI supports the standard grid.
2. Inventory available references by shot and approved use. Record source ID, provenance, rights, visible evidence and uncertainties. Apply the selected mode. Documentary needs factual support for material claims. In Memory Reconstruction, preserve known geometry and defining details, and label plausible gestures, held objects and bounded viewpoints as proposed staging. A photograph of every gesture is unnecessary. In Fictional Storytelling, use the approved design as evidence for invented elements and review permissions for real subjects. For a missing material reference or permission, ask a targeted question, reframe around supported evidence, or leave the affected beat pending. Continue unrelated draft work.
3. Plan the [character](../../../templates/character.md) and [environment](../../../templates/environment.md) locks before finalizing the sequence. Map sightlines and fixed geometry. For first-person shots, specify visible hands, sleeves and held objects. For third-person shots, specify the subject's silhouette, wardrobe, position and camera relation. For mixed views, track identity, props and screen direction across cuts. For city reels, check the intended daylight progression against the evidence and flag discontinuities.
4. Sequence the emotional beats and time each action to its slot. Record starting composition, one main action, independent background activity and an ambient cue using the playbook's format rules. Draft self-contained per-shot production prompts with the approved or proposed scene, viewpoint, visible subject, action, light, style and framing. Include the relevant reference roles and IDs with each prompt. Keep drafts provisional while approvals are open and distinguish reference IDs from actual provider attachments.
5. Check the sequence, timing, evidence labels, reference mapping, and consistency of locks and prompts. Use the [Quickstart](../../../QUICKSTART.md#approve-the-story-and-stills) for `studio.py scopes` on supported projects. Treat a missing prerequisite or scope mismatch as a pending review. Use the [approval checklist](../../../templates/approval-checklist.md) for G0–G2. Record the operator's decisions against the reviewed version. Technical validation does not approve the creative gate.

Return the versioned brief, evidence mapping, continuity locks, timed board, prompt drafts and outstanding approvals. Use [bkc-handover](../bkc-handover/SKILL.md) to pass approved inputs to [bkc-visual-production](../bkc-visual-production/SKILL.md). Keep still production pending for any affected gate awaiting review or permission.
