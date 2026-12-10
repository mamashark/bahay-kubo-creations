# City Reel Studio

Produce 12-second city reels under `cities/` and POV memory reels under `pov/`. Both use the same [PS2 style lock](style/ps2-style-lock.md), [v2 animation workflow](style/workflow-v2.md) and local production scripts.

## City reels

1. Open a terminal in this directory and run `git init`.
2. Install Codex CLI if needed (`npm install -g @openai/codex@latest`), then run `codex` and sign in.
3. Add your original Davao photos to `cities/davao-city/references/`.
4. Ask Codex: "Read AGENTS.md and prepare the Stage 1 storyboard for Davao City from my reference photos. Include USeP and stop for my approval. Save the storyboard in cities/davao-city/storyboard.md."
5. Approve the storyboard, then generate stills one at a time in ChatGPT (or an available image tool). Save as 01.png–08.png in the stills folder.
6. Prepare the versioned animation prompts using approved stills and the [PS2 style lock](style/ps2-style-lock.md). Run `python3 scripts/preflight.py cities/davao-city --workflow v2`.
7. Follow the [v2 animation workflow](style/workflow-v2.md) for a single multi-reference render or eight individually reviewed clips compiled locally. The [Davao pilot instructions](cities/davao-city/workflow-v2/README.md#test-one-individual-clip) show how to try one clip before committing to the full reel.

This starter is a local file scaffold, not an installed app. It requires no API key for the manual workflow. Git ignores raw reference images, generated stills and video outputs to keep private assets and large media out of your repository. Back them up separately. No images from prior chats are included.

## Start a POV episode

1. For a new Merkado PH episode, copy [the episode starter](pov/merkado-ph/templates/episode/) into `pov/merkado-ph/episodes/<episode-slug>/`. For another setting, use the same episode starter under `pov/<project>/episodes/<episode-slug>/`, create a project reference library and copy the structure of the shared specifications and manifest. Replace all Merkado-specific evidence and update relative links. Give the new project equivalent media ignore rules before adding private files.
2. Set the title, viewpoint character and eight memory beats. File original photos in the project's shared reference library and map their exact relative paths to storyboard scene IDs. Record visual evidence in the shared environment and character specifications, then submit the storyboard for approval.
3. Use the [POV production guide](pov/merkado-ph/production.md) for still prompts, the two animation routes, frame-accurate compilation and visual review. Pass the new episode folder to the same scripts used for city reels.

The [Merkado PH module](pov/merkado-ph/README.md) contains two preliminary episodes and a shared reference library.
