# Existing UI quality audit

## Opt-in scope and boundaries

`existing-quality-audit/1` and `/2` are separate, read-only audits for a current
`UILayoutSpec 0.4` / `existing-asset-layout-update/2`. It leaves historical
Layout, snapshot and executor semantics unchanged. Explicitly adopt it for a
new task revision, bind its independent source decisions and freeze the
project library inventory before any Font creation/import or asset writing.
Do not infer adoption from the presence of this document or rewrite old passes.

New work and explicitly revised Layout 0.4 tasks adopt version 2. A historical
version 1 policy remains readable with its original anchor/font checks and
version 1 report; it does not gain passive-text coverage. Do not overwrite a
frozen policy/report or describe its previous pass as version 2 verification.
Create a new bound policy with `version: "2"` and retain the new actual report.

The audit reads files only and reuses the canonical Layout/snapshot validators.
It cannot authorize or execute changes. `executionAllowed`, `visualVerified`,
`fontInventoryProvenanceVerified` and `decorativeDeletionAllowed` remain false.
`review-ready` means these declared static constraints agree; it does not
establish source approval, historical existence, complete references, native
rendering or final acceptance. The dedicated executor does not automatically
consume this optional sidecar. The coordinator must retain the audit result
with the exact adopted revision and still satisfy all formal execution gates.

## Source-bound anchor intent

Every added/reparented Canvas relationship and every change to existing Canvas
anchors or alignment must bind a separate design-source record for both axes.
The record identifies `assetPath`, `widgetName`, `horizontal`, `vertical` and
`reason`. Horizontal values are left/center/right/stretch; vertical values are
top/center/bottom/stretch. If alignment changes or the Canvas relationship is
new/reparented, also bind an exact `alignment: {x, y}` vector in that source
record. The record is reached by an RFC 6901 pointer in the policy and must agree
with the merged final native Slot. Unchanged alignment retains the baseline.
Anchors select the resize attachment; alignment selects the local pivot. They
need not be equal: bottom anchor 1, alignment 0 and offset minus the fixed height
is a valid bottom row. Do not rewrite that valid relationship to satisfy an enum.
An omitted intent, mismatched owner, stale source or contradictory Slot blocks
the opted-in audit. Non-Canvas relationships require their actual Slot review;
this version does not reinterpret Canvas decisions as Box alignment.

Resolve intent from the accepted design and the module's semantic owner before
lowering geometry. Never generate the source intent by reading back the target
anchors and use that circular record as design evidence. A correct rectangle
at one viewport cannot establish edge attachment or behavior at another size.
Retain before/after values, the change reason and wider/taller-view evidence.
The tool checks bound values, not the truth of the human/agent's interpretation.

## Frozen existing-library fonts

Every final native TextBlock font, including unchanged and hidden widgets, must
select the exact Font object and observed typeface from the bound pre-write
library inventory. Null, inherited/unlisted defaults and Proof/Pilot assets are
not exempt. The audit checks canonical `/Game/package.object` identity, actual
`.uasset` file mapping into the same project's Content directory and SHA-256.
Existing `/Engine/package.object` fonts are also allowed when the inventory
explicitly binds the associated absolute `engineRoot`; their bytes must map to
that Engine's Content directory. Engine association is reviewed from the bound
source evidence, not inferred from an arbitrary directory's existence.
Changing a size does not authorize changing the family. Style-pack family names
are candidates, not permission to import, duplicate or create a new Font.

Collect the inventory before implementation from existing approved library
assets and retain its actual asset/typeface/version-control source evidence.
Exclude task-created demonstration fonts even if they now exist or were later
committed. Do not rebuild the allowlist after creating an asset to admit it.
If no library font meets the design, record the appearance limitation and choose
among approved existing fonts; do not silently import a replacement. A future
user-authorized library addition needs its own scope and new inventory revision.

`sourceEvidence` binds the pre-write collection/version-control evidence. Hashes
prove byte identity, not historical existence, trustworthy collection or user
approval; those remain explicit coordinator review duties. The audit has no
Font creation/import API and does not claim to intercept unrelated tools.
Nested Widget assets need their own scoped Layout/audit and post-save readback.

## Passive text hit testing in version 2

Version 2 audits the merged final native properties of **every exact
`/Script/UMG.TextBlock`** in the scoped Layout, including unchanged nodes,
variable text, zero-opacity text and inactive text. Classification follows the
existing passive TextBlock rule in `common-widget-rules.md`; variable exposure
and opacity do not turn display text into an input owner. The machine does not
infer passive status for EditableText, RichTextBlock, custom subclasses or a
Widget merely because it has a font or a text-like name. Buttons, editable
fields and other actual interaction owners remain outside this exact-class
check; broader passive-component review duties still apply separately.

`Visible` blocks the audit even when `renderOpacity` is zero or the property is
unchanged. Missing/unknown visibility also blocks it. `Hidden`, `Collapsed`,
`SelfHitTestInvisible` and `HitTestInvisible` retain their distinct semantics;
this scoped leaf-text guard does not normalize them or automatically write an
asset. An authorized fix of active display text normally targets
`SelfHitTestInvisible`. Preserving existing `HitTestInvisible` on a TextBlock
leaf is not authorization to apply it to a container and suppress descendants.
This guard proves only the stated no-Visible condition for the exact class;
it is not a pass for every broader passive-container rule.

The version 2 report adds closed `passiveTextVisibility` evidence with every
checked node's name, exact class, variable flag, before/final visibility,
render opacity, explicit-target flag and passed/blocked status. Summary counts
cover all those nodes, not only this plan's mutations. The report separately
lists other font-bearing classes without claiming their visibility was audited.
`completeForDeclaredClass` covers the exact native class only;
`allPassiveComponentClassesCovered` and `runtimeOverridesVerified` remain false.
Neither this static audit nor opacity proves actual runtime pointer behavior.
Reacquire saved readback after authorized changes and verify relevant runtime
states separately. Version 1 produces no such field or coverage claim.

## Obsolete static decoration

Classify each old visual as retained, replaced, obsolete or unresolved against
the accepted new design, including hidden nodes. Setting obsolete art to
Hidden/Collapsed is not completed cleanup. Variable=false alone is insufficient:
a deletion candidate must also be a pure decorative leaf, absent from the new
design, non-inherited, outside NamedSlot content/ownership and free of Blueprint
graph/binding, animation and native/Lua named lookup references. Keep the actual
reference sources and scope; unknown coverage stays unresolved and is not deleted.

After those conditions are established, an explicitly authorized, independently
supported bounded deletion route may remove only the reviewed names. Preserve
the prior tree, asset bytes, remaining protected identities and replacement
mapping; compile/save, read back and verify the exact removal and unchanged
unrelated tree. Do not change business logic to make deletion possible.

This audit adds no deletion executor or reference-completeness capability.
Layout 0.4 and the current art adapter still cannot delete nodes. Do not loosen
their guards, relabel incomplete references or claim a collapsed node was
removed. Report the missing deletion capability separately from the cleanup
decision. Legacy preserve-hierarchy requests remain unchanged until explicitly
migrated to a supported structural capability.

## Input files and CLI

The closed input schema is `assets/existing-quality-audit.schema.json`.
Bindings use `{path, sha256}`; relative paths resolve beside the containing file.
The policy, Layout, design source, font inventory and baseline snapshot must be
distinct files. Inventory `assetFile` binds the actual project `.uasset` bytes.

Policy fields: `kind: nextgame-ui-existing-quality-policy`, `version: "2"`,
`layout`, `designSource`, `fontInventory`, `anchorBindings`. Each anchor binding
is `{widgetName, jsonPointer}` pointing to the source record above.
Version 2 has the same required fields and adds no exemption list or opt-out
switch for native TextBlocks. Historical version 1 retains its original shape
and semantics. The font inventory remains independently versioned at `"1"`.

Inventory fields: `kind: nextgame-ui-library-font-inventory`, `version: "1"`,
`projectRoot`, optional `engineRoot`, `capturedAt`, `sourceEvidence`, `fonts`. Each font is
`{assetPath, assetFile: {path, sha256}, typefaces: ["Default"]}`; supply actual
observed typeface names, not this example by assumption.

```powershell
python -X utf8 -B skills/build-nextgame-umg/scripts/audit_existing_quality.py --layout TASK/layout.json --policy TASK/quality-policy.json --output TASK/quality-audit.json
python -X utf8 -B skills/build-nextgame-umg/scripts/validate_layout_spec.py TASK/layout.json --quality-policy TASK/quality-policy.json
```

Standalone exit codes are 0 review-ready, 2 blocked, 1 invalid input. The combined
validator returns its normal success/failure exit codes and embeds `qualityAudit`.
Omitting `--quality-policy` preserves the existing validator behavior. The
standalone optional output must be a new file; inputs are never overwritten.
