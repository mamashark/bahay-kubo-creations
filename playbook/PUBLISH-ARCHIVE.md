# Publishing and archival

1. Keep each attempt's request, actual binding evidence, prompt, costs and output hash with access-controlled media. If copyright or privacy requires redaction, retain a safe QA summary separately.
2. Keep the approved crops, source stills, original photos, selected clips, accepted raw output, clean silent master, final MP4 and any editor project as separate files in backed-up private storage. Save relative-path manifests, final technical metadata and a source-to-output checksum inventory. Verify the backup opens before considering the archive complete.
3. Review the final cuts, lighting, colour, titles and safe area, audio, caption, rights and release permissions. Use 2K when supported. Export correctly managed HDR only when the material and workflow support it. Record the reviewer, date, final file hash, caption and publishing decision. Publish manually after explicit approval and record the actual URL and date once live.
4. Audit reviewed studio code and public text before staging. Keep private media, raw attempts, the source PDF, request evidence, private paths or identifiers, credentials and customer records in local backups. Review all staged names and the complete diff after staging.

## GitHub checkpoint

Check the current branch and staging area. Run the tests and review tracked and candidate files for sensitive contents as well as ignored filenames. Stage only the exact audited paths.

```sh
git status --short --branch
git remote -v
git diff --cached --name-status
git diff --cached --check
git diff --cached
```

Obtain explicit approval for the staged checkpoint before committing or pushing. Review the current remote branch before publication. Keep the production release review separate from the code and documentation checkpoint.
