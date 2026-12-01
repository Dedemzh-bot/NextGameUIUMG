# Existing quality audit version 2: passive text visibility

- Problem: quality-audit/1 checked source-bound anchors and frozen library fonts
  but could report review-ready while unchanged native TextBlocks stayed Visible.
  Variable exposure and render opacity zero did not remove their hit-testing
  behavior. General passive-text rules were not applied by this audit path.
- Authority/scope: the current user explicitly requested the tool correction
  and five existing text visibility repairs. Task assets and private approvals
  remain outside the plugin. This source change adds no asset execution.
- Owner: existing UMG Build quality audit; both Build and Art SKILL entries adopt
  version 2 for new/revised Layout 0.4 tasks. Existing Layout/snapshot/executor
  contracts and business code are unchanged.
- Compatibility: the policy/report use version 2 explicitly. Version 1 still
  validates its original closed input and returns its original anchor/font-only
  report without passive-text fields. Font inventory remains version 1. Never
  relabel old reports or rewrite frozen policies to claim this new coverage.
- Machine condition: inspect the merged final properties of every exact native
  `/Script/UMG.TextBlock`, independent of changed-property status, isVariable,
  renderOpacity and current visibility. Block Visible and missing/unknown enums.
  Preserve Hidden, Collapsed and existing non-hit-testable semantics. A normal
  active-text repair targets SelfHitTestInvisible under explicit asset scope.
- Classification boundary: no guessed inheritance, naming or font-presence rule
  reclassifies editable/rich/custom interactive text. The result lists every
  inspected native text node and any font-bearing classes outside this check.
  The narrow leaf-text preservation of HitTestInvisible does not approve it on
  containers with interactive descendants or certify every general passive rule.
- Evidence: version 2 carries the exact classification-rule file binding and a
  closed per-node record of class, variable flag, before/final visibility, opacity,
  explicit visibility target and verdict. Counts cover unchanged/hidden nodes too.
  Runtime overrides and all-passive-class coverage remain explicitly false.
- Registration: rule index 0.31 and matching routing add
  `existing-quality.passive-text-visibility`; package local version becomes
  `0.1.0+codex.20261111.uiquality2`. No cache or remote consumer lock is edited.
- Validation plan/status: no tests are added, modified or run under the current
  authorization. Syntax, closed-schema/route checks and audits of real current
  production layouts are recorded separately with actual results. No Editor or
  pointer-interaction pass is inferred from those offline checks.
- Migration/rollback: freeze a new version 2 policy beside the current actual
  baseline and accepted Layout, retain its report and continue the normal gates.
  Source files were backed up before edits; restore only this exact allowlist if
  rollback is requested, preserving prior local changes. Historical policies and
  reports remain intact. Installation belongs to the primary coordinator after
  ongoing Editor work, not this source-edit task.
