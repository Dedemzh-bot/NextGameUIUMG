#!/usr/bin/env python3
"""Read-only quality audit/1 and /2 for existing Layout 0.4.

This supplements Layout 0.4 validation; it never executes Editor operations,
approves a design, proves reference completeness, or deletes a Widget.
Version 2 additionally checks every exact native TextBlock's final hit testing,
including unchanged, variable and zero-opacity text. Version 1 is unchanged.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / 'assets/existing-quality-audit.schema.json'
KIND = 'nextgame-ui-existing-quality-audit'
PASSIVE_TEXT_CLASS = '/Script/UMG.TextBlock'
PASSIVE_TEXT_VISIBILITIES = frozenset({'SelfHitTestInvisible', 'HitTestInvisible', 'Hidden', 'Collapsed'})


def read_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('Duplicate JSON key: ' + key)
            result[key] = value
        return result
    def constant(value):
        raise ValueError('Non-finite JSON value: ' + value)
    raw = Path(path).read_bytes()
    data = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=pairs, parse_constant=constant)
    json.dumps(data, allow_nan=False)
    return data


def binding(path):
    path = Path(path).resolve(strict=True)
    return {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def bound_path(value, owner, observed):
    path = Path(value['path'])
    path = (Path(owner).parent / path).resolve(strict=True) if not path.is_absolute() else path.resolve(strict=True)
    actual = binding(path)
    if actual['sha256'] != value['sha256']:
        raise ValueError('Stale evidence binding: ' + str(path))
    observed.append(actual)
    return path


def validate(value, definition):
    from jsonschema import Draft202012Validator
    schema = read_json(SCHEMA)
    validator = Draft202012Validator({'$schema': schema['$schema'], '$ref': '#/$defs/' + definition, '$defs': schema['$defs']})
    errors = sorted(validator.iter_errors(value), key=lambda item: str(list(item.path)))
    if errors:
        raise ValueError(definition + ' ' + str(list(errors[0].path)) + ': ' + errors[0].message)


def pointer(value, path):
    if path == '':
        return value
    if not path.startswith('/'):
        raise ValueError('Source pointer must be an RFC 6901 JSON pointer')
    for token in path[1:].split('/'):
        if re.search(r'~(?![01])', token):
            raise ValueError('Invalid JSON pointer escape')
        key = token.replace('~1', '/').replace('~0', '~')
        if isinstance(value, list):
            if not re.fullmatch(r'0|[1-9][0-9]*', key):
                raise ValueError('Invalid JSON array index')
            value = value[int(key)]
        elif isinstance(value, dict):
            value = value[key]
        else:
            raise ValueError('Source pointer traverses a scalar')
    return value


def merge(before, target):
    result = copy.deepcopy(before)
    for key, value in target.items():
        result[key] = merge(result[key], value) if isinstance(value, dict) and isinstance(result.get(key), dict) else copy.deepcopy(value)
    return result


def object_path(value):
    return value.get('refPath') if isinstance(value, dict) else value


def check_canvas_intent(slot, intent, old, parent):
    """Anchors choose resize gravity; alignment chooses the local pivot.

    A bottom anchor with alignment 0 and offset -height is a valid bottom row.
    Never rewrite its pivot merely to match the anchor enum.
    """
    if not parent or parent['classPath'] != '/Script/UMG.CanvasPanel':
        raise ValueError('Source-bound Canvas intent requires an actual Canvas direct parent')
    geometry = slot.get('layoutData', {})
    anchors, alignment = geometry.get('anchors', {}), geometry.get('alignment', {})
    for key in ('anchors', 'alignment'):
        if key in slot and slot[key] != geometry.get(key):
            raise ValueError('Conflicting native layoutData and direct ' + key + ' values')
    for axis, coordinate, choices in [('horizontal', 'x', {0: 'left', 0.5: 'center', 1: 'right'}),
                                      ('vertical', 'y', {0: 'top', 0.5: 'center', 1: 'bottom'})]:
        low = anchors.get('minimum', {}).get(coordinate)
        high = anchors.get('maximum', {}).get(coordinate)
        pivot = alignment.get(coordinate)
        if any(type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1 for value in (low, high, pivot)) or low > high:
            raise ValueError('Invalid native Canvas anchors/alignment on ' + axis)
        actual = 'stretch' if low < high else choices.get(low)
        if actual != intent[axis]:
            raise ValueError('Source ' + axis + ' intent differs from the final native Canvas anchors')
    prior_alignment = old['slot']['properties'].get('layoutData', {}).get('alignment') if old else None
    if alignment != prior_alignment and 'alignment' not in intent:
        raise ValueError('Changed/new Canvas alignment requires an explicit source alignment vector')
    if 'alignment' in intent and alignment != intent['alignment']:
        raise ValueError('Source alignment vector differs from the final native Canvas alignment')


def audit(layout_path, policy_path):
    import existing_asset_update_v2 as native
    layout_path, policy_path = Path(layout_path).resolve(strict=True), Path(policy_path).resolve(strict=True)
    tracked = [binding(layout_path), binding(policy_path), binding(__file__), binding(SCHEMA),
               binding(native.__file__), binding(native.legacy.__file__), binding(native.SCHEMA)]
    layout, policy = read_json(layout_path), read_json(policy_path)
    validate(policy, 'policy')
    review_passive_text = policy['version'] == '2'
    passive_rule = None
    if review_passive_text:
        passive_rule = binding(ROOT / 'references/common-widget-rules.md')
        tracked.append(passive_rule)
    if bound_path(policy['layout'], policy_path, tracked) != layout_path:
        raise ValueError('Policy must bind the exact audited Layout')
    if layout.get('version') != '0.4' or layout.get('capability') != 'existing-asset-layout-update/2':
        raise ValueError('Quality audit/1 and /2 only support existing Layout 0.4')
    result = native.validate_existing_asset_update_v2(layout, spec_path=layout_path)
    if not result['valid']:
        raise ValueError('Canonical Layout validation failed: ' + json.dumps(result, ensure_ascii=False))
    _, asset, baseline = native._baseline(layout, layout_path)
    source_path = bound_path(policy['designSource'], policy_path, tracked)
    inventory_path = bound_path(policy['fontInventory'], policy_path, tracked)
    baseline_path = bound_path(layout['baseline']['snapshot'], layout_path, tracked)
    if len({layout_path, policy_path, source_path, inventory_path, baseline_path}) != 5:
        raise ValueError('Design source and frozen font inventory must be independent files, not the Layout, policy or snapshot')
    source, inventory = read_json(source_path), read_json(inventory_path)
    validate(inventory, 'inventory')
    bound_path(inventory['sourceEvidence'], inventory_path, tracked)
    if not Path(inventory['projectRoot']).is_absolute():
        raise ValueError('Font inventory projectRoot must be absolute')
    project = Path(inventory['projectRoot']).resolve(strict=True)
    if not project.is_dir():
        raise ValueError('Font inventory projectRoot must identify the real project directory')
    engine = None
    if 'engineRoot' in inventory:
        if not Path(inventory['engineRoot']).is_absolute():
            raise ValueError('Font inventory engineRoot must be absolute')
        engine = Path(inventory['engineRoot']).resolve(strict=True)
        if not engine.is_dir():
            raise ValueError('Font inventory engineRoot must identify the associated Engine directory')
    expected_asset = project / 'Content' / (asset['assetPath'].removeprefix('/Game/') + '.uasset')
    if Path(asset['originalAssetFilePath']).resolve(strict=True) != expected_asset.resolve(strict=True):
        raise ValueError('Font inventory and Widget baseline must belong to the same project')
    fonts = {}
    for record in inventory['fonts']:
        ref = record['assetPath']
        if ref in fonts:
            raise ValueError('Duplicate library Font: ' + ref)
        if re.search(r'proof|pilot', ref, re.IGNORECASE):
            raise ValueError('Proof/Pilot fonts cannot enter the library inventory: ' + ref)
        package, name = ref.rsplit('.', 1)
        if package.rsplit('/', 1)[-1] != name or '..' in package or not package.startswith(('/Game/', '/Engine/')):
            raise ValueError('Font must use a canonical /Game or /Engine package.object path: ' + ref)
        font_file = bound_path(record['assetFile'], inventory_path, tracked)
        if package.startswith('/Engine/') and engine is None:
            raise ValueError('An Engine Font requires an explicitly evidenced engineRoot')
        content_root = (project if package.startswith('/Game/') else engine) / 'Content'
        expected = content_root / (package.split('/', 2)[2] + '.uasset')
        if font_file != expected.resolve(strict=True) or not font_file.is_relative_to(content_root.resolve(strict=True)):
            raise ValueError('Font asset bytes do not match their project/Engine object path: ' + ref)
        fonts[ref] = record
    nodes = layout['nodes'] + layout['additions']
    by_id = {node['id']: node for node in nodes}
    by_name = {node['name']: node for node in nodes}
    reparents = {row['nodeId']: row for row in layout['reparents']}
    intents = {}
    for row in policy['anchorBindings']:
        name = row['widgetName']
        if name not in by_name or name in intents:
            raise ValueError('Unknown or duplicate source-bound anchor Widget: ' + name)
        intent = pointer(source, row['jsonPointer'])
        validate(intent, 'anchorIntent')
        if intent['assetPath'] != asset['assetPath'] or intent['widgetName'] != name:
            raise ValueError('Source intent does not identify the exact asset and Widget: ' + name)
        intents[name] = intent
    issues, anchor_rows, font_rows, passive_rows = [], [], [], []
    other_font_classes = set()
    def issue(code, name, message):
        issues.append({'code': code, 'widgetName': name, 'message': message})
    for node in nodes:
        name, old = node['name'], baseline.get(node['name'])
        properties = merge(old['properties'] if old else {}, node['nativeProperties'])
        reparent = reparents.get(node['id'])
        parent_id = reparent['afterParent'] if reparent else node['parent']
        parent = by_id.get(parent_id)
        slot_class = reparent['afterSlotClassPath'] if reparent else node['slotClassPath']
        slot = copy.deepcopy(reparent['nativeSlot']) if reparent else merge(old['slot']['properties'] if old else {}, node['nativeSlot'])
        before_geometry = old['slot']['properties'].get('layoutData', {}) if old else {}
        geometry = slot.get('layoutData', {})
        anchor_change = slot_class == '/Script/UMG.CanvasPanelSlot' and (
            old is None or reparent is not None or
            any(before_geometry.get(key) != geometry.get(key) for key in ('anchors', 'alignment')) or
            any(old['slot']['properties'].get(key) != slot.get(key) for key in ('anchors', 'alignment')))
        if anchor_change and name not in intents:
            issue('quality.anchor-source-required', name, 'Changed/new Canvas anchors or alignment require an independent source-bound per-axis intent.')
        if name in intents:
            if slot_class != '/Script/UMG.CanvasPanelSlot':
                issue('quality.anchor-slot-unsupported', name, 'Anchor audit/1 accepts only Canvas relationships; use actual non-Canvas Slot review separately.')
            else:
                intent = intents[name]
                try:
                    check_canvas_intent(slot, intent, None if reparent else old, parent)
                except ValueError as exc:
                    issue('quality.anchor-intent-mismatch', name, str(exc))
                anchor_rows.append({'widgetName': name, 'changed': anchor_change, 'intent': intent, 'finalSlot': slot})
        if node['classPath'] == '/Script/UMG.TextBlock' or 'font' in properties:
            font = properties.get('font', {})
            ref = object_path(font.get('fontObject'))
            typeface = font.get('typefaceFontName')
            if not isinstance(ref, str) or ref not in fonts:
                issue('quality.font-not-in-frozen-library', name, 'Final fontObject must be an exact pre-frozen library Font; inherited, null and unlisted defaults are not exempt: ' + str(ref))
            elif typeface not in fonts[ref]['typefaces']:
                issue('quality.font-typeface-unobserved', name, 'Typeface must be present in the frozen inventory: ' + str(typeface))
            font_rows.append({'widgetName': name, 'fontObject': ref, 'typefaceFontName': typeface})
        if review_passive_text and node['classPath'] == PASSIVE_TEXT_CLASS:
            visibility = properties.get('visibility')
            opacity = properties.get('renderOpacity')
            old_visibility = old['properties'].get('visibility') if old else None
            allowed = isinstance(visibility, str) and visibility in PASSIVE_TEXT_VISIBILITIES
            if visibility == 'Visible':
                issue('quality.passive-text-visible', name,
                      'A native TextBlock is passive display text. Visible receives hits; opacity, variable exposure and an unchanged property do not exempt it. Use an explicitly authorized non-hit-testable target or preserve its inactive state.')
            elif not allowed:
                issue('quality.passive-text-visibility-unobserved', name,
                      'Final native TextBlock visibility must be observed as SelfHitTestInvisible, HitTestInvisible, Hidden or Collapsed; missing/unknown values cannot pass.')
            passive_rows.append({'widgetName': name, 'classPath': node['classPath'],
                                 'isVariable': node['isVariable'], 'visibility': visibility,
                                 'renderOpacity': opacity, 'beforeVisibility': old_visibility,
                                 'hasExplicitVisibilityTarget': 'visibility' in node['nativeProperties'],
                                 'status': 'passed' if allowed else 'blocked'})
        elif review_passive_text and 'font' in properties:
            other_font_classes.add(node['classPath'])
    report = {'kind': KIND, 'version': policy['version'], 'status': 'blocked' if issues else 'review-ready',
            'readOnly': True, 'executionAllowed': False, 'formalGatesValidated': False, 'visualVerified': False,
            'fontInventoryProvenanceVerified': False, 'decorativeDeletionAllowed': False,
            'assetPath': asset['assetPath'], 'inputs': tracked, 'anchors': anchor_rows, 'fonts': font_rows,
            'issues': issues, 'summary': {'anchorIntentCount': len(anchor_rows), 'fontWidgetCount': len(font_rows), 'blockingIssueCount': len(issues)},
            'limitations': ['Inventory hashes establish identity, not historical existence, authorship or approval; review its bound pre-write source evidence.',
                            'The audit does not import/create Fonts, enumerate references, delete Widgets, or grant execution.',
                            'Run the full formal execution gates and post-save readback/render verification separately; nested assets need their own audits.']}
    if review_passive_text:
        passive_review = {'scope': 'exact-native-TextBlock-final-properties',
                          'classPaths': [PASSIVE_TEXT_CLASS], 'classificationRule': passive_rule,
                          'includesUnchanged': True, 'includesVariable': True, 'includesZeroOpacity': True,
                          'otherClassesWithFontNotVisibilityAudited': sorted(other_font_classes),
                          'completeForDeclaredClass': len(passive_rows) == sum(node['classPath'] == PASSIVE_TEXT_CLASS for node in nodes),
                          'runtimeOverridesVerified': False, 'allPassiveComponentClassesCovered': False,
                          'nodes': passive_rows}
        validate(passive_review, 'passiveTextVisibility')
        report['passiveTextVisibility'] = passive_review
        report['summary'].update(passiveTextWidgetCount=len(passive_rows),
                                 passiveTextBlockingCount=sum(row['status'] == 'blocked' for row in passive_rows))
        report['limitations'].append('Version 2 covers final static properties of exact native TextBlock nodes only. Editable/rich/custom text and nontext interaction require separate actual evidence; no runtime hit test or Lua-driven visibility is verified.')
    for record in tracked:
        if binding(record['path']) != record:
            raise ValueError('Input changed during quality audit: ' + record['path'])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--layout', type=Path, required=True)
    parser.add_argument('--policy', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    requested_version = None
    try:
        requested_version = read_json(args.policy).get('version')
        report = audit(args.layout, args.policy)
        payload = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open('x', encoding='utf-8', newline='\n') as stream:
                stream.write(payload)
        print(payload, end='')
        return 2 if report['status'] == 'blocked' else 0
    except Exception as exc:
        print(json.dumps({'kind': KIND, 'version': requested_version if requested_version in ('1', '2') else None, 'status': 'invalid-input', 'readOnly': True,
                          'executionAllowed': False, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
