# Publishing and archival

1. Keep each attempt's request, actual binding evidence, prompt, costs and output hash with access-controlled media. If copyright or privacy requires redaction, retain a safe QA summary separately.
2. Keep the approved crops, source stills, original photos, selected clips, accepted raw output, clean silent master, final MP4 and any editor project as separate files in backed-up private storage. Save relative-path manifests, final technical metadata and a source-to-output checksum inventory. Verify the backup opens before considering the archive complete.
3. Review the final cuts, lighting, colour, titles and safe area, audio, caption, rights and release permissions. Use 2K when supported. Export correctly managed HDR only when the material and workflow support it. Record the reviewer, date, final file hash, caption and publishing decision. Publish manually after explicit approval and record the actual URL and date once live.
4. Commit reviewed studio code and text documentation to Git. Keep private media, raw attempts, the source PDF, request evidence, private paths or identifiers, credentials and customer records in local backups. Before the first commit review all staged names and the complete diff.

## First GitHub publication

The configured `origin` already points to `https://github.com/mamashark/bahay-kubo-creations.git`. At inspection, local `master` was unborn, no local refs or staged files existed, and the HTTPS remote advertised no refs. Recheck before staging or pushing. If GitHub now advertises history, stop and inspect it before using the initial-publication commands.

```sh
git status --short --branch
git remote -v
git ls-remote --symref origin
git status --short --ignored
```

After reviewing the files for private information and confirming the remote remains empty, these commands stage the studio implementation and public production text. The supplied source kits remain local in this initial staging selection. Review them independently before adding them.

```sh
git add -- .gitignore AGENTS.md README.md QUICKSTART.md playbook templates scripts tests style cities/davao-city pov/merkado-ph
git diff --cached --name-status
git diff --cached --check
git diff --cached
```

After reviewing the staged diff and approving publication of these files:

```sh
git commit -m "Build Bahay Kubo Creations production framework"
git branch -m main
git push -u origin main
```
