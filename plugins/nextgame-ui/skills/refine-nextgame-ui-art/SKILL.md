---
name: refine-nextgame-ui-art
description: Refine existing NextGame UMG from high-fidelity artwork and cut resources, prepare local art decisions, verify visual results, or collect scoped reference samples. Use as the optional art stage of an existing NextGame UI task or independently for an existing accepted UI. Raw first-time UI requirements still use analyze-nextgame-ui-requirements.
---

# Refine NextGame UI Art

For new work and explicitly revised existing UI, first apply the Build [quality policy](../build-nextgame-umg/references/existing-quality-audit.md): preserve independent anchor intent and current user edits, use only pre-inventoried approved existing Font objects/typefaces, and distinguish obsolete decoration from hidden business states. No font creation/import/duplication is an implicit art fallback. For a new Layout 0.4 update revision, adopt `existing-quality-audit/2` before the normal execution gates: inspect every final native TextBlock, including unchanged, variable and zero-opacity text; Visible blocks, inactive/non-hit-testable semantics remain distinct, and the audit never changes assets. Preserve version 1 history without claiming the new passive-text coverage. Do not infer passive status for interactive/custom text, rewrite historical artifacts or claim this adds deletion support to the art adapter. Report unsupported cleanup as unfinished instead of declaring Collapsed nodes removed.

An explicit `designer-mode-continuation/1` request may bind the [distinct protected Designer continuation receipt](../build-nextgame-umg/references/designer-mode-continuation.md) alongside development-baseline/1 or /2. Ordinary checkpoints retain their complete-v2 requirements; compile/save arguments resolve from preceding actual event results, and an unchanged failed checkpoint never becomes completed by declaration. The opt-in receipt still must prove official compile/save, same-process transports, typed Designer CAS, current bound source and actual post-save evidence.

UI tasks do not authorize game-source or Blueprint business-logic changes. Read [the business-code boundary](../build-nextgame-umg/references/visual-presentation-rules.md#business-code-boundary) before planning or mutation; hand runtime-code dependencies and code conflicts to programmers.

Before analyzing or changing a composed widget, apply [Slot recognition and composition decisions](../build-nextgame-umg/references/shared-widget-reuse.md#slot-recognition-and-composition-decisions) and [whole-component proportional scaling](../build-nextgame-umg/references/visual-presentation-rules.md#whole-component-proportional-scaling). Record the common shell, content providers and intended Slot use; inspect descendant sizing and actual compressed views separately. New components follow [revision-free creation names](../build-nextgame-umg/references/widget-component-naming.md#revision-free-creation-names); existing bindings remain protected.

Before local art decisions or application, apply [production fidelity checks](../build-nextgame-umg/references/production-fidelity-checks.md): verify resource identity and complete-frame responsibilities, trace each accepted native property and retain unsupported or unrendered items as outstanding.

Use one optional stage under the original primary coordinator. `developer-only` keeps the existing build workflow; `formal-art` follows a development baseline; `upgrade-art` and `local-art` start from current existing UMG. Keep the same request identity and accepted design. Missing art resources or unavailable verification remain unfinished items when formal art was requested.

Read [workflow.md](references/workflow.md) for commands and artifact ordering. Before any Editor operation, read [runtime-support.md](references/runtime-support.md) and check the current host's capabilities. Shared chain/version rules remain in [on-demand-art-stage.md](../build-nextgame-umg/references/on-demand-art-stage.md).

The explicit [measured presentation receiver](references/measured-presentation-geometry.md)
uses a separately frozen read-only adoption of an existing completed Art
execution. It preserves the original request/decisions/plan/execution bytes and
adds capture/2 and verification/2 without another apply. Legacy capture/1 and
verification/1 retain their own semantics. Missing actual producer, paint,
loaded/runtime state or color evidence remains pending; a probe or Slot
calculation cannot close preserved-image geometry.

## Authority and decisions

When the scope includes inherited, nested or NamedSlot content, acquire separate raw [composition evidence](../reverse-nextgame-umg/references/slot-composition.md#acquire-before-normalizing) through `ArtEditor.composition_evidence()` / the read-only capture CLI, or the approved field-level fallback. Inspect each relevant host instance and provider before choosing art receivers or a scaling boundary. The unchanged art snapshot/1 remains the apply baseline; its flattened `parentWidgetName` or references digest is not sufficient evidence of Slot placement. Missing composition evidence remains an explicit gap and does not authorize structural edits.

Legacy existing-only native targets may use the Build skill's explicit
[existing-asset-property-update/1](../build-nextgame-umg/references/existing-asset-property-update.md)
route. Bind its full current snapshot/raw-tree evidence and preserve its
accepted native targets; do not substitute a new-build layout, reconstruct
the old Entry, or infer final visual acceptance from property agreement.

For cut-resource reception read **Resource handoff and receiver ownership** in [visual presentation rules](../build-nextgame-umg/references/visual-presentation-rules.md). Resource parameters do not choose native components. UMG standards own class/hit-test mapping; observed legacy properties are not automatically locked design decisions. With an explicit no-nesting-change instruction, initialize `preserveHierarchy: true` and carry `preserve-hierarchy/1` through planning. Authorized geometry adjustments still require a reasoned source revision and review. Class replacement requires a separately supported UMG path and protected-reference verification, not a generic art property write.

Read [visual presentation rules](../build-nextgame-umg/references/visual-presentation-rules.md) before preparing local packets. New initialization enables `presentation-review/1` in the existing pipeline. Review every scoped image and TextBlock, including hidden/unchanged nodes; use local recognition and preserve effect-type and parameter uncertainty separately. For remaining ambiguous text, retain the specific direct-user annotation route or explicitly validate `delegated-art-choice/1` for exact coordinator-selected appearance values; delegation does not confirm their source identification or final appearance. Legacy requests require an explicit new revision to adopt a capability.

- Require the current accepted Requirement, verified baseline Bundle, normalized actual readback, and a separate actual art snapshot. For an unfinished formal-art development build, explicitly adopt `development-baseline/1` for pending previews only, or `development-baseline/2` for the narrow accepted Brush resource gaps and explicit open art judgments in [workflow](references/workflow.md#development-baseline-resource-deferrals). Preserve every original check and require a separate actual primary review for version 2; use the strict compiled/saved actual-state contract; this is not final verification. Preserve immutable baseline files; final Bundle and art evidence must not form circular hash references.
- Use `$receive-nextgame-design` for structured design source revisions. Reopen only affected design gaps, accept the revised source, then plan art; do not silently change locked layout/state/collection decisions or rerun nine raw-analysis roles for resource replacement.
- Keep variable names, program references, collection EntryClass and animation bindings protected. Only observed permitted properties and supported static structural changes can enter an executable plan. Unknown Designer mode and incomplete reference evidence are unresolved facts, not values to guess.
- Record existing exact asset authorization truthfully. An already authorized update does not need a second permission question; `productionAuthorized` must not be inferred from a default or from the existence of a baseline.
- Keep native source-image coordinates separate from render coordinates. `mapped-source-reference/1` declares `sourceSize` and per-region `captureBounds`; it compares original and actual pixels without resampling and does not create canonical or geometry evidence.
- A saved procedural UI Material uses an explicit `procedural-ui-material/1` or `procedural-ui-material/2` contract (no automatic migration) and `source.kind: material`, with graph/property/class, compile/save and current saved-file evidence. Its `evaluationSize` is an evaluation domain, not a texture frame. Resource-free procedural brushes and imported textures keep their original contracts.
- Prefer current project import manifests and actual import readback for resource identity. Atlas/icon IDs and shared resources remain owned by the existing resource workflow. Do not recreate them as standalone textures merely to simplify matching.

## Model and cost boundary

Default to one art judgment Agent. Tools index images, shortlist candidates, measure, lower properties, execute and compare. Give the model a local decision packet, its image and at most the included candidates/scoped samples; ask for structured decisions and uncertainty, not UE Python or tool names. Reuse unchanged packets and decisions. Delegate separate regions only when useful and permitted; keep the selected model and reasoning effort, with no automatic model upgrade.

Reserve each logical model call before dispatch, then record its actual provider usage with the existing token telemetry. A reservation executes no model call. Missing actual usage is unmeasured, not zero; a configured actual-token limit cannot be satisfied with character counts or estimates. Default corrections are at most two, with prior verification required. Stop automatic repair on no improvement, unresolved ambiguity or exhausted budget and report the concentrated issues.

## Completion

Plan, apply, collect final actual state, capture the declared viewport/DPI/state/data/font context, and verify local comparisons. Do not pass a generic thumbnail as canonical capture or label a synthesized snapshot as an actual read. The default art adapter currently reports canonical capture unavailable and supplies no measured Widget geometry. A separate host integration must prove those capabilities with actual evidence; runtime diagnostics, a material compile or synthetic tests do not prove a production art result.

After passed art verification, create the stage bindings, finalize Bundle 0.4, acquire fresh normalized Readback 0.4 and run both final validators. Present the final assets, screenshots, tree, key properties and deviations. The default acceptance 0.1 route requires a later direct user message accepting that concrete result. Only the separate explicit [one-request result delegation 0.2](../document-nextgame-umg/references/delegated-result-acceptance.md) route permits the primary coordinator to perform the actual post-result review under the original user grant; record the coordinator as reviewer and `userHasReviewedResult: false`, then bind the one-use consumption to the frozen result before `$document-nextgame-umg`. An art-choice grant or a generic “complete the workflow” request cannot replace result acceptance.

Any art, preview, Bundle or readback change invalidates earlier result acceptance. Static art parameters do not become programmer-facing API requirements.

Write task artifacts under the current request directory outside the plugin and resource input folder. Samples are scoped `reference-only` project data; they do not train model weights or establish global standards. Report completed capabilities and remaining runtime limitations separately.

## Explicit existing-layout update capability

For authorized collection layout and local existing-tree changes, use the separate [Layout 0.4 / existing-asset-layout-update/2](../build-nextgame-umg/references/existing-asset-layout-update-v2.md) branch with actual snapshot v2, complete accepted Requirement/View/Bundle gates, and the dedicated executor. Historical Layout 0.2/0.3 and art snapshot/1 remain unchanged. Keep runtime code and final render/acceptance boundaries.
