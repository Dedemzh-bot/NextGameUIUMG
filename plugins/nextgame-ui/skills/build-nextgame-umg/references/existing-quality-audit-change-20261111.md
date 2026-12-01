# Existing UI quality audit change, 2026-11-11

- Problem: existing native updates can omit adaptive metadata; font checks cover
  sizes but not pre-existing library identity; hidden obsolete decoration can be
  mistaken for completed cleanup while no deletion capability exists.
- Authority: explicit current task request to correct tool rules and current UI.
  Task-specific assets, approvals and real evidence remain outside the plugin.
- Change: independent closed `existing-quality-audit/1` input contract and
  read-only audit, optionally invoked through `validate_layout_spec.py
  --quality-policy`. Source-bound per-axis intents and frozen library Font bytes
  constrain the final merged existing Layout 0.4. No historical schema or
  executor behavior changes. The new deletion rule documents eligibility and
  unresolved capabilities; it does not create an executor.
- Routing: rule-index 0.30 adds three opt-in quality rules; rule-card-routing
  references this document's companion exact headings. Earlier rule meanings
  and Layout/snapshot formats remain unchanged.
- Native distinction: anchors determine resize attachment while alignment is
  the local pivot. The separate audit validates axis intent against anchors and
  requires an exact source vector only when alignment changes/newly exists.
  It does not inherit the legacy helper's anchor-equals-alignment assumption;
  valid bottom-anchor/zero-pivot/fixed-negative-offset rows remain readable.
- Migration: prepare new current-source decisions, pre-write font inventory,
  Layout and policy bindings; run the optional audit and retain its result.
  Old layouts remain readable without adoption. Do not reuse old result passes.
- Validation boundary: no tests added, changed or run under this task. Syntax,
  schema/route consistency and actual task audits are separate checks and must
  be reported with their real results. No Editor/visual/deletion pass is implied.
- Publication: source changes only until the primary coordinator performs the
  authorized package/install workflow. Cache bytes and plugin manifest version
  are not edited here. No installed-version or end-to-end claim is made.
- Rollback: remove this new opt-in sidecar/CLI adoption for an explicitly chosen
  task revision or restore this scoped source change. Preserve its evidence;
  never replay a historical asset plan or discard unrelated changes.
