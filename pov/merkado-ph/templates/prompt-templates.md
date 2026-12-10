# POV prompt templates

These are authoring patterns for new episodes. Replace every bracketed field after the relevant approval. Paste the complete fenced prompt block from the [PS2 style lock](../../../style/ps2-style-lock.md) into each individual prompt where indicated. Keep it verbatim. Check the original photos and continuity locks at the intended crop before describing anything as visible.

## Individual still

Use one entry per shot in `still-prompts.md`, after storyboard approval.

```text
[Paste the verbatim PS2 style lock.]

Create one 1024×1536 portrait gameplay frame for shot [NN].
Use approved original references [exact filenames and what each establishes].
Preserve [verified architecture, spatial anchors, surfaces, signage, palette and props].
Character [exact approved build, hair and outfit or first-person hands and sleeves].
Frame from [position, height, direction and viewpoint]. Keep recognizable context and key action in the central 84% for a 9:16 center crop.
Pose [character or hands] mid-[main action]. Frame [two approved background action setups] and [visible ambient source].
Match [verified season and baked light] with hard-edged shadows and source colours.
[For shots 02–08, match approved still 01 for style and visible shared character cues. Use the locked scene-specific wardrobe variant where applicable.]
No HUD, overlays, invented logos or watermarks.
```

## Individual motion

Use after all eight stills are approved. Copy the pattern separately to each `workflow-v2/motion-prompts/NN.txt`.

```text
[Paste the verbatim PS2 style lock.]

Use stills/[NN].png as the opening frame. One continuous silent 9:16 shot for edit slot [SS.ss–SS.ss] of the 12-second master. Supply at least [kept frames] frames at [edit fps].
Preserve the visible crop, composition, character identity, props and environment. Camera [approved position and supported movement].
Real-time motion only from frame one. Main action [one beat]. Background [action A] and [action B]. Ambient [visible cue].
Maintain weight, gravity and grounded foot, hand and prop contact. Preserve wheel rotation if a visible wheeled prop moves.
No music, speech, titles, zooms, crossfades, morphing or HUD.
```

## Multi-reference motion

Use after all eight stills are approved. Write to `workflow-v2/video-prompt.txt`. Keep the timeline's two-digit seconds, en dashes and final reference column as shown for local preflight. Use each `@Image N` exactly twice in the finished prompt. Bind both occurrences to the same actual still reference chip when required.

```text
[Paste the verbatim PS2 style lock.]

12 seconds, silent, 9:16, eight shots joined by hard cuts. Real-time motion only from frame one. Preserve approved compositions and all visible identities and source assets. Maintain weight, gravity and grounded contact. Preserve wheel rotation if visible.
No music, speech, titles, zooms, crossfades, morphing or HUD.

Preserve from each source:
@Image 1 [visible anchors and character]
@Image 2 [visible anchors and character]
@Image 3 [visible anchors and character]
@Image 4 [visible anchors and character]
@Image 5 [visible anchors and character]
@Image 6 [visible anchors and character]
@Image 7 [visible anchors and character]
@Image 8 [visible anchors and character]

00.00–01.34 | [camera, main action, two background actions, ambient cue] | @Image 1
01.34–02.30 | [camera, main action, two background actions, ambient cue] | @Image 2
02.30–03.80 | [camera, main action, two background actions, ambient cue] | @Image 3
03.80–05.73 | [camera, main action, two background actions, ambient cue] | @Image 4
05.73–07.11 | [camera, main action, two background actions, ambient cue] | @Image 5
07.11–08.49 | [camera, main action, two background actions, ambient cue] | @Image 6
08.49–10.33 | [camera, main action, two background actions, ambient cue] | @Image 7
10.33–12.00 | [camera, main action, two background actions, ambient cue] | @Image 8
```
