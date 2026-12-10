# Merkado PH · Episode 01 — The Suki

**Outcome:** Visually successful MiniMax H3 multi-reference production, confirmed by the operator. All eight intended scenes were present in order with seven hard cuts. The raw timing drifted from the storyboard and included unwanted audio. The operator produced the corrected silent master externally with FFmpeg.

## Evidence

| Property | Original render, operator-reported | Silent master, verified locally |
|---|---|---|
| Resolution | 1440 × 2560 | 1440 × 2560 |
| Frame rate | 24 fps | 24 fps |
| Duration | 12.25 s | 12.00 s |
| Decoded frames | 294 | 288 |
| Stream content | Video and unwanted audio | One video stream |
| Boundaries, exclusive end | 0, 32, 56, 97, 154, 193, 225, 269, 294 | 0, 32, 55, 91, 138, 171, 204, 248, 288 |

The local silent master passed FFprobe verification. At an FFmpeg scene-score threshold of 0.30, all seven interior cuts were detected at the target frames. The original boundary measurements came from the operator. The original was unavailable in the workspace for a local checksum or frame-by-frame comparison. The exact provider surface, job ID, binding record, cost and external per-frame retiming method are unrecorded. This case documents the visual result and local master verification. Workflow v3 route qualification still requires matching request and pilot evidence. [Workflow v3](../WORKFLOW-v3.md)

## Timing and review

The speeds below are the effective source-length divided by target-length ratios at 24 fps. They describe the conform implied by the supplied boundaries. They do not reconstruct the exact FFmpeg commands or the frames used externally.

| Shot | Original frames | Target frames | Implied speed | Review flag at 15% |
|---|---|---|---:|---|
| 01 · Approach | [0, 32) | [0, 32) | 100.00% | |
| 02 · Browse | [32, 56) | [32, 55) | 104.35% | |
| 03 · Pancit Canton | [56, 97) | [55, 91) | 113.89% | |
| 04 · Checkout | [97, 154) | [91, 138) | 121.28% | Faster grocery placement |
| 05 · Halo-Halo | [154, 193) | [138, 171) | 118.18% | Faster spoon lift |
| 06 · Barbecue | [193, 225) | [171, 204) | 96.97% | |
| 07 · Chicken Lomi | [225, 269) | [204, 248) | 100.00% | |
| 08 · Taho | [269, 294) | [248, 288) | 62.50% | Slower gesture and upward tilt |

Check hand contact and pace in shots 04 and 05, and watch shot 08 for visible holds in the final gesture. Review playback and motion before publication. Keep the raw candidate beside its private request records when available, and archive the corrected silent master separately. The reusable conform command splits on the reviewed source boundaries, fits each detected scene to its own storyboard slot and verifies the new output before publication. [Master playbook](../PLAYBOOK-v2.md#8-assembly-and-finishing)
