---
name: bkc-handover
description: Coordinate shared Bahay Kubo Creations work between Work and Codex. Use to claim files, resolve overlapping work, transfer ownership, or acknowledge a handover.
---

# BKC Handover

The agent doing the work owns its claim and outgoing entry. The receiver acknowledges the handover in its own outgoing file. The operator remains responsible for approvals.

## Inputs and references

Identify the production or milestone, task, current and next owner, exact file scope, completed work and evidence, dependencies, open decisions and approval status. Use [COLLABORATION.md](../../../COLLABORATION.md), [development status](../../../DEVELOPMENT-STATUS.md), the [production queue](../../../handover/PRODUCTION-QUEUE.md), [Work to Codex](../../../handover/WORK-TO-CODEX.md), and [Codex to Work](../../../handover/CODEX-TO-WORK.md). Resolve links against the BKC checkout. If the session has no authorized write access to it, return a draft for the repository owner and mark the claim or handover as unrecorded.

## Procedure

1. Inspect Git status and read the queue, relevant handovers and affected files. Confirm the owner and dependencies. For requested edits, record the task, owner and exact paths in the queue before changing those files. Check folder claims against paths inside them. If a claim overlaps, leave the affected files alone, identify the conflict and coordinate a release or transfer. Read-only inspection needs no edit claim.
2. Re-read shared files immediately before updating them. Preserve intervening changes. If an edit conflicts with another owner's work, pause on that file and reconcile with the owner before continuing.
3. After significant work, append to the outgoing file for the agent who performed it. Include date, task, owner, completion status, verified evidence, dependencies, outstanding decisions and approvals, next action, and next owner. Mark unverified checks and pending approvals clearly. Use redacted summaries in tracked files and keep private evidence in ignored local records. When receiving work, acknowledge it in your own outgoing file without claiming actions you did not verify.
4. Verify the queue, outgoing entry and any status updates agree about ownership, dependencies and pending approvals. Update development status for a changed checkpoint and the changelog for a workflow change. Release your claim at handover. Review the diff for overwrites, missing decisions and private content. Report any part of the transfer still pending.

Recording or acknowledging a handover grants no approval for a production gate, paid request, upload, retry, destructive operation, or publication. Record approval only from the authorized reviewer and for its actual scope.
