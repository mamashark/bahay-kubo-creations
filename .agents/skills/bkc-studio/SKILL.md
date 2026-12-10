---
name: bkc-studio
description: Start, resume, or inspect a Bahay Kubo Creations production. Use for a new brief, a production status check, or deciding its next gate and owner.
---

# BKC Studio

This is the entry point for BKC productions of any format. Codex handles repository and technical checks. Work leads creative decisions and provider activity. The operator owns approvals.

## Inputs and references

Identify the production or proposed concept, the requested action, and the intended deliverable. For a new brief, collect the audience, platform, format, fidelity mode, and budget if applicable. Begin with [AGENTS.md](../../../AGENTS.md), [development status](../../../DEVELOPMENT-STATUS.md), [collaboration](../../../COLLABORATION.md), and the [production queue](../../../handover/PRODUCTION-QUEUE.md). Read the relevant entries in both directional handovers. Use the [master playbook](../../../playbook/PLAYBOOK-v2.md) for gates and the [Quickstart](../../../QUICKSTART.md) for CLI commands and templates. Resolve these paths against the BKC checkout. In a session without repository access, use authorized excerpts and state which checks need the repository owner.

## Procedure

1. Check Git status and locate the existing project and its latest approved records before proposing changes. Use [bkc-handover](../bkc-handover/SKILL.md) to coordinate edits. Keep earlier production files and approvals intact.
2. For a new production, prepare a provisional brief using the [project template](../../../templates/project.json) and select the [reference fidelity mode](../../../playbook/REFERENCE-FIDELITY.md). Use `python3 -B scripts/studio.py new` as documented in the Quickstart only when the user requested scaffolding and the destination is new. For an inspection or resume, run `python3 -B scripts/studio.py status <project>` for CLI-backed projects and compare the result with documented human reviews. For legacy or manual productions, inspect their existing files and use the applicable playbook checks without migrating them.
3. Offer the 12-second, eight-shot 9:16 reel and PS2-era look as studio defaults for a new project. Apply the fixed grid where the project uses `standard-12s`. If another format is requested, record its proposed timeline and review criteria for operator approval, then use the playbook's manual workflow. The current CLI validates the standard grid only. Preserve an existing production's approved format and style.
4. In Memory Reconstruction, preserve documented anchors and spatial relationships. Label evidence, confirmed memories, proposed reconstruction and unknowns. Keep drafting plausible gestures, incidental details and bounded viewpoints while marking them as proposed. Escalate gaps that materially affect the depiction or permissions, and keep draft staging provisional until reviewed.
5. Report the format, current gate, observed validation result, missing inputs or approvals, and the next eligible action and owner. Use the relevant playbook section and [approval checklist](../../../templates/approval-checklist.md) for that action. Diagnose the first reported problem in scope, preserve any additional untested gates as pending, and avoid guessing missing decisions. For a provider handoff, use [Workflow v3](../../../playbook/WORKFLOW-v3.md) and route live checks to the authorized session.

A successful technical check does not grant human approval. Keep production gates pending until their required reviews are recorded. Obtain explicit authorization for paid requests, uploads, retries, destructive operations and publication. After significant work, use bkc-handover to record the result and next owner.
