---
name: bkc-publishing
description: Prepare or audit a Bahay Kubo Creations creative release, production archive, or GitHub checkpoint. Use for final delivery review, rights checks, release authorization, or remote verification.
---

# BKC Publishing

Work owns creative finish and editorial review. Codex verifies exact delivery files, local archives and Git checkpoints. The operator authorizes each release. Use [Publishing and archival](../../../playbook/PUBLISH-ARCHIVE.md) and resolve links in the BKC checkout. Identify the requested route, assets or paths, destination, evidence and approval scope before acting. Record the media release and GitHub checkpoint as separate decisions.

## A. Creative media release

1. Start with the verified master from [bkc-post-production](../bkc-post-production/SKILL.md), reviewed storyboard and exact prospective export. Follow [G9–G10](../../../templates/approval-checklist.md) and [bkc-qa](../bkc-qa/SKILL.md). Review full playback for story, character, environment, brand, cuts, pacing and continuity. Keep the finish aligned with BKC's nostalgic digital storytelling. Review title, typography and safe area, cover image, caption, colour and sound. Treat the [finishing presets](../../../playbook/PLAYBOOK-v2.md#8-assembly-and-finishing) as optional starting points.
2. For each intended destination (Instagram Reels, Facebook, TikTok or YouTube Shorts), check the current official export, caption, cover and AI disclosure requirements for the account and publishing method. Verify the actual delivery file against them, including aspect ratio, resolution, frame rate, duration, audio and colour. Check privacy and clearance for people, likenesses, artwork and reproduction of references. Verify that selected music is licensed for the destination and intended use. In-app music rights may differ across platforms and from rights for a baked-in export. Keep the affected destination pending if rights, disclosure or required reviews are unresolved.
3. Obtain explicit operator approval for the exact media version and destination, including upload authorization when required. Include the approved title, cover, caption, music and disclosures in the review. Return material changes for review. Publish manually after approval and record verified live URLs, date, destinations, export hash, reviewer, rights and release decisions. Keep originals, corrected master, release exports, editor files, manifests and rights evidence separate in private storage. Verify the backup opens and that the checksum inventory matches.

## B. Technical GitHub release

1. Follow the [GitHub checkpoint procedure](../../../playbook/PUBLISH-ARCHIVE.md#github-checkpoint) and [collaboration protocol](../../../COLLABORATION.md). Inspect branch, remote, exact working and staged diffs, and ensure the documentation, changelog, queue and handover agree. Run applicable automated tests and report skipped or failing checks. Review sensitive paths and contents before staging. Confirm ignore rules and check the index and relevant history for prior tracked copies.
2. Stage only the exact audited public files. Recheck the entire staged diff, names, contents and whitespace. Exclude original photographs, likeness references, customer information, credentials, private manifests, generated videos and other private or large production assets. Keep the checkpoint pending if unexpected changes or sensitive content are found.
3. Confirm explicit operator authorization to commit and push that audited scope to the intended remote branch. Reverify the diff if it changes. After the approved push, compare local `HEAD` with the live remote ref and report the commit and working-tree status. Keep Git and media authorizations separate. A Git approval leaves the creative release pending until separately approved, and a media approval leaves the Git checkpoint pending until separately approved.

Use [bkc-handover](../bkc-handover/SKILL.md) to record the exact checkpoint or verified publication, the archive or test evidence, open approvals and next owner. Keep sensitive records local and use redacted summaries in tracked documentation.
