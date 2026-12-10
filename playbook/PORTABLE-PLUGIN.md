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

## ChatGPT Work qualification

At Phase 5 checkpoint `3a955e4`, Work successfully followed the canonical `bkc-studio` and `bkc-handover` procedures from an authorized checkout and reported access to all eight canonical skills. Use this operational route for Work. Start with `AGENTS.md`, the applicable files in `.agents/skills/`, the development status and the shared queue. When the checkout is unavailable, supply only operator-reviewed excerpts. Ask Codex to run local shell, Git or technical checks that Work cannot perform and return redacted findings. [Work qualification record](../handover/WORK-TO-CODEX.md#2026-12-10--phase-5-work-qualification-and-integration-review) · [Local Work access](https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex)

The private personal marketplace catalog was configured and its source files matched the audited archive. Native `bkc-studio` invocation in the tested Work session returned `skill package is not available`. The cause is unconfirmed. OpenAI documents desktop marketplace selection, installation and plugin selection from the `@` menu. Its documentation provides no specific resolution for this observed error. Keep native Work execution open as a compatibility limitation. The isolated Codex install and invocation checks apply to Codex. [Local marketplace setup](https://developers.openai.com/plugins/build/plugins#build-your-own-curated-plugin-list) · [Work invocation](https://learn.chatgpt.com/docs/build-plugins#using-a-plugin) · [Plugin availability](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)

### Future authorized native retest

1. Retain the audited version `0.1.0`, the pinned revision and provenance. Recheck the archive checksum, catalog entry and source files before an authorized retest. Use the existing private personal marketplace when available. Preserve existing settings and marketplace entries.
2. Restart ChatGPT desktop, select **Work → Plugins Directory**, and check the local marketplace and installed package version. In a fresh Work conversation without a BKC checkout, select **Bahay Kubo Creations** from the `@` menu and select packaged `bkc-studio` if offered. Request a read-only studio gate inspection. Record installation, picker visibility and actual instruction loading separately. A verified run without repository context should report that context is missing. If the error recurs, record the exact message and stop the native test.
3. When separately authorized, repeat with reviewed repository context and a synthetic handover. Keep any pilot evidence private and report only a redacted result in the repository. Workspace ZIP import, publication and sharing require separate approval and applicable workspace permissions. [Workspace plugin controls](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)

Higgsfield is a separate Work connection. The portable plugin carries no connector or provider permissions. Tool visibility leaves live Route A pending, including actual reference attachments, a current quote, request-specific operator approvals and review of a pilot result.
