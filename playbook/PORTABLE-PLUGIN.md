# Bahay Kubo Creations portable plugin

The private pilot is version `0.1.0`, pinned to reviewed Studio Skills commit `71100a57c8ce6aee808a524754d6340a7ed396c4`. Its identifier is `bahay-kubo-creations`. The plugin is instruction-only and contains no connectors, scripts, hooks or production records. The checkout's `.agents/skills/` remains authoritative.

## Build and inspect

Run from the BKC checkout with Git and Python 3.9 or later.

```sh
python3 -B scripts/package_plugin.py \
  --revision 71100a57c8ce6aee808a524754d6340a7ed396c4 \
  --version 0.1.0 \
  --output private/plugin-pilot/0.1.0
```

The output must be a new directory. Use a different directory to check reproducibility. The build reads the eight allowlisted skill blobs from Git, checks their frontmatter and referenced files and headings at the pinned revision, and generates the portable `plugin.json` and eight `skills/<name>/SKILL.md` files. In generated text, sibling skill links stay relative and repository links become explicit checkout-relative path and heading references. Every generated skill explains the authorized-checkout requirement and what to do when access is missing. Update instructions in the canonical files and rebuild from the next reviewed commit.

The output directory holds the unpacked `bahay-kubo-creations/` folder, the deterministic `bahay-kubo-creations-0.1.0.zip` and a separate `provenance.json` with the commit, version, canonical and generated skill hashes and ZIP hash. The archive's exact file allowlist is `plugin.json` and one `SKILL.md` for each of the eight named studio skills. The provenance file stays beside the archive. Compare the ZIP checksum and file contents to that evidence and inspect all nine files before any installation. Retain the audited version and its provenance for rollback. [OpenAI packaging guide](https://developers.openai.com/plugins/build/plugins#plugin-structure) · [Manifest schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)

```sh
unzip -l private/plugin-pilot/0.1.0/bahay-kubo-creations-0.1.0.zip
shasum -a 256 private/plugin-pilot/0.1.0/bahay-kubo-creations-0.1.0.zip
```

## Codex local install and rollback

1. For a private pilot, create a local marketplace folder outside the production checkout and copy the audited unpacked `bahay-kubo-creations/` into it. Add `.agents/plugins/marketplace.json` inside that marketplace folder with the following content.

   ```json
   {
     "name": "bkc-private-pilot",
     "plugins": [
       {
         "name": "bahay-kubo-creations",
         "source": {"source": "local", "path": "./bahay-kubo-creations"},
         "policy": {"installation": "AVAILABLE"},
         "category": "Productivity"
       }
     ]
   }
   ```

2. On the tested Codex CLI, run `codex plugin marketplace add /path/to/marketplace`, then `codex plugin add bahay-kubo-creations@bkc-private-pilot`. Check the installed version with `codex plugin list --json`. In Codex desktop, open the Plugins Directory, select the local marketplace and install the audited plugin. Restart the app if the source is missing, then open a fresh session. The pilot used a disposable Codex profile. [Local marketplace setup](https://developers.openai.com/plugins/build/plugins#install-a-local-plugin-manually)
3. In an empty folder outside the BKC Git tree, select the installed `bahay-kubo-creations:bkc-studio` skill explicitly in the skill picker. Without an authorized checkout it should report missing context. When running inside the BKC checkout, select by exact namespace to disambiguate the installed skill, or use the canonical repository skill for ordinary production. The two entries can coexist and the package has no automatic precedence. Local CLI and archive operations still require the appropriate checkout and tool permissions.
4. To update, build a higher version from a reviewed commit, audit it, and retain the prior package. Remove the installed version with `codex plugin remove bahay-kubo-creations@bkc-private-pilot`, exchange the marketplace copy for the audited build, and reinstall. Open a fresh session and verify the version and skill names. To roll back, repeat with the retained prior audited version. To uninstall, run the remove command and verify the installed list. If the private marketplace is no longer needed, remove it with `codex plugin marketplace remove bkc-private-pilot`. These commands apply to the tested CLI and were exercised in isolation.

## ChatGPT Work operator pilot

**Wait for separate operator approval before importing.** Workspace availability has to be checked in the target Work account. The portable manifest is supported by OpenAI's documentation, while this workspace's entitlement and activation have yet to be verified. [Work plugin installation](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) · [Work invocation](https://learn.chatgpt.com/docs/build-plugins#using-a-plugin)

1. In ChatGPT on the web, select the intended workspace and open **Admin console → Plugins → Add → Upload plugin**. If the option is available and the operator authorizes import, select only the audited `bahay-kubo-creations-0.1.0.zip` and keep access limited to the approved pilot users. Open the private plugin entry and choose **Install plugin** if shown. An admin-managed GitHub marketplace is also documented, but requires separate authorization for the marketplace source and scope. For a future approved ZIP update use the plugin details' **Upload new version** option where available. To stop the pilot, disable or remove access to the private entry according to the workspace controls. Keep the prior audited release for any operator-approved recovery.
2. Open a fresh Work conversation and use the `@` menu to find **Bahay Kubo Creations**. In the plugin details and skill picker, verify `bkc-studio`, `bkc-handover`, `bkc-storyboard`, `bkc-visual-production`, `bkc-higgsfield`, `bkc-qa`, `bkc-post-production` and `bkc-publishing`. Select the exact bundled skill where the picker offers it. Record any skill the UI fails to expose, and record the uploaded version from the plugin details or the audited import record.
3. First test with no checkout. Select `bkc-studio` and ask, “Inspect the current studio gate read-only. Report what you can verify without repository access. Do not edit files or invoke any provider.” Next, in a Work desktop session with local access enabled for that workspace, use its local file controls to grant only the reviewed checkout paths when prompted. For an inspection pilot, start with operator-reviewed copies or excerpts of `AGENTS.md`, `DEVELOPMENT-STATUS.md` and `handover/PRODUCTION-QUEUE.md` using the conversation's file picker. Exclude private evidence and consider which excerpts may enter chat context. Even after local file access, shell or Git access must be checked separately. For any unavailable check, ask Codex to run it and return a redacted result. [Local Work access](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex) · [Local Work security](https://learn.chatgpt.com/docs/enterprise/chatgpt-work-local-security)
4. Select `bkc-handover` with a synthetic claim and ask for a draft showing owner, exact file claim, evidence and pending approvals. Keep the draft in chat and have Codex compare it against `COLLABORATION.md` and the queue conventions. No edit to the real handover is needed for this test.
5. Check the existing Higgsfield connection independently through the Work plugin or app setup. The BKC ZIP adds no provider connection or permissions. Keep uploads, charges, submissions and retries under separate request-specific operator approvals. A Work task with a missing connection should return a handoff, even with the BKC plugin installed.

If the workspace lacks private plugin upload or installation, use the canonical repository procedures directly. In Work, provide only authorized excerpts of the relevant `SKILL.md`, playbook and collaboration files as task context. Use an authorized desktop checkout when available or have Codex run local checks and return a redacted handover. This fallback uses the same canonical procedure and carries no native Work discovery claim.
