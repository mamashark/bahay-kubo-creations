# Reference Fidelity Mode

Choose one mode in the brief, carry it through the shot and asset specifications, and review it at G1 and G2. Use the same evidence labels in every mode.

| Mode | Manifest value | Treatment |
|---|---|---|
| DOCUMENTARY | `documentary` | Strict photographic and factual evidence for what the production depicts. Anchor location and appearance to primary visual sources. Substantiate material actions, relationships and events with reliable records. Frame out unknowns and exclude proposed reconstructions of material claims. A stylized image can still follow documentary evidence. |
| MEMORY RECONSTRUCTION | `memory_reconstruction` | Preserve documented architecture, signage, layout, furnishings, products and other defining details. Use operator-confirmed memories to resolve material gaps. Propose believable movements, gestures, objects in use and alternate camera angles without a historical photo for every action. Preserve known spatial relationships. Keep a material reconstruction visibly identified in the production records until the operator approves it as staging. |
| FICTIONAL STORYTELLING | `fictional_storytelling` | Work within the approved visual, narrative and continuity specification. Fully invented scenes can use that specification as their basis. Mark real people, brands, places or events when used, and follow the same permission requirements. |

| Evidence label | Record |
|---|---|
| **Photographically verified** | Exact reference ID and what is directly visible. A photo verifies only its own view and visible details. A reference can establish an object without establishing its date or co-location with another object. |
| **Operator-confirmed** | Who confirmed the detail, when, the exact statement and its limits. Keep identifying details in local notes. A selected story beat establishes creative intent. A separate factual recollection can establish a historical detail. |
| **Proposed artistic reconstruction** | What will be staged or designed, why it is plausible, and which documented anchors it preserves. A human can approve a reconstruction for use while its evidence label stays the same. |
| **Unknown / historically uncertain** | The unresolved fact and whether it affects a material visual claim. Keep consequential unknowns outside the frame or resolve them with a targeted operator question. |

In Memory Reconstruction, ask for more evidence when the remaining choice would materially change recognizable geometry, branding, historical chronology, co-location or likeness. For incidental movement, held objects, gestures and framing, propose a bounded option and show it for approval. Create a shared geometry specification for recurring environments. Seasonal variants and new viewpoints must retain the same fixed architecture, fixture relationships and sightlines.

Keep factual photos, approved artistic references and approved continuity stills distinct in the prompt. Attach approved examples that demonstrate the look. Use rights-cleared artwork and likenesses only. Never infer consent from private possession, page publication or operator approval of a storyboard.

Select the mode with `studio.py new ... --fidelity memory_reconstruction` or record `reference_fidelity_mode` in the project manifest. New projects default to Documentary. Existing manifests without the field keep their source requirement and approval fingerprints. With an explicit mode, changing it invalidates a prior storyboard scope. The validator checks mode, the shape of any structured evidence notes, and source presence for real-world modes. Factual adequacy, reconstruction, narrative and artwork remain human decisions.
