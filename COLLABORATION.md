# Work and Codex collaboration

The local Bahay Kubo Creations repository is the single source of truth. Bring decisions from chat into the repository and identify who confirmed them. GitHub holds audited version history. Keep private evidence in ignored local records.

| Owner | Responsibilities |
|---|---|
| ChatGPT Work | Creative direction, storytelling, visual production, reference analysis, Higgsfield integration and editorial review. |
| Codex | Software engineering, technical validation, automation, FFmpeg processing, testing and GitHub management. |
| Operator | Confirms material unknowns, rights and likeness permissions, creative approvals, uploads, request-specific spending and publication. |

## Starting and coordinating work

1. Read [AGENTS.md](AGENTS.md), the latest [development status](DEVELOPMENT-STATUS.md), [queue](handover/PRODUCTION-QUEUE.md) and the relevant entries in both directional handovers. Inspect Git status and the affected files, including uncommitted changes.
2. Check the task owner, dependencies and pending approvals. Before editing, the owner records the active task and file scope in the queue. Coordinate changes to shared documents sequentially. If another agent owns an overlapping file, hand off the proposed change or wait for the owner to release it.
3. Re-read shared files immediately before updating them. Preserve intervening changes. If edits conflict, pause work on that file and reconcile with its owner.

## Completing and handing off work

After significant work, Work appends to [Work to Codex](handover/WORK-TO-CODEX.md) and Codex appends to [Codex to Work](handover/CODEX-TO-WORK.md). Record date, task, owner, completion status, evidence, dependencies, outstanding decisions, approvals and next owner. The receiving agent acknowledges completion in its own outgoing handover. Release the file claim and update the queue. Update development status when the production checkpoint changes and the changelog when the workflow changes.

## Production and publication

Use the [original City Reel crosswalk](playbook/SOURCE-MAP.md), [production playbook](playbook/PLAYBOOK-v2.md) and [Workflow v3](playbook/WORKFLOW-v3.md) for their existing evidence, timing, style, approval, render and finishing requirements. Work owns the provider session. Codex verifies local inputs, records and outputs. A technical pass leaves editorial and rights decisions with the operator.

Obtain explicit approval before media uploads, each paid generation or retry, and publication. Verify the actual bindings and live quote for the specific request. Keep credentials, personal information, original references, production media and private manifests out of GitHub. Before staging, Codex audits tracked and candidate paths. Before committing or pushing, review the complete staged diff and obtain explicit publication approval under the [archive procedure](playbook/PUBLISH-ARCHIVE.md).
