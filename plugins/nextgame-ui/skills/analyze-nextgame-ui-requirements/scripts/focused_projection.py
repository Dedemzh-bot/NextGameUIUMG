"""Opt-in focused-role projection over a validated first-round normalized context."""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any, Iterable

from _contract_common import collect_canonical_ids

# Only these three classes of records may be omitted. Other sections (including
# open questions, sources, explicit user decisions and proposed models) are roots.
FILTERED = ("elements", "preliminaryClaims", "evidence")
IMAGE_KEYS = frozenset("id kind nameHint regionId parent familyId runtimeControlled inBuildScope scopedOutReason bounds geometry evidenceIds claimIds properties".split())
CLAIM_KEYS = frozenset("id type statement evidenceIds status confidence impact blocksBuild subjectRefs".split())
EVIDENCE_KEYS = frozenset("id kind description sourceKey sourceDimensions pixelBounds bounds measurementMethod confidence".split())


def _strings(value: Any) -> Iterable[str]:
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from _strings(child)
    elif isinstance(value, str):
        yield value


def _observation_shape(element: dict) -> bool:
    geometry = element.get("geometry", {})
    props = element.get("properties", {})
    if set(element) - IMAGE_KEYS or not isinstance(geometry, dict) or set(geometry) - {"evidenceIds"}:
        return False
    if not isinstance(props, dict) or set(props) - {"observations", "observation", "sourceRole"}:
        return False
    observations = props.get("observations", {})
    if not isinstance(observations, dict) or set(observations) - {"evidenceIds"}:
        return False
    for fields in (geometry, observations):
        ids = fields.get("evidenceIds", [])
        if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
            return False
    bounds = element.get("bounds")
    if not _vector(bounds, 4) or not all(isinstance(element.get(k), str) for k in ("nameHint", "scopedOutReason")):
        return False
    return all(isinstance(props[key], str) for key in ("observation", "sourceRole") if key in props)


def _vector(value: Any, length: int) -> bool:
    return isinstance(value, list) and len(value) == length and all(type(n) in (int, float) for n in value)


def _known_claim(row: dict) -> bool:
    return (not (set(row) - CLAIM_KEYS) and isinstance(row.get("statement"), str)
            and type(row.get("confidence")) in (int, float))


def _known_evidence(row: dict) -> bool:
    if set(row) - EVIDENCE_KEYS or not all(isinstance(row.get(k), str) for k in ("description", "sourceKey")):
        return False
    if type(row.get("confidence")) not in (int, float) or not isinstance(row.get("measurementMethod", ""), str):
        return False
    return all(k not in row or _vector(row[k], size)
               for k, size in (("bounds", 4), ("pixelBounds", 4), ("sourceDimensions", 2)))


def narrow(context: dict, role: str) -> tuple[dict | None, str | None]:
    """Retain semantic roots, then copy their complete dependency owners in source order."""
    records = {}
    owner_of = {}
    for section in FILTERED:
        for row in context[section]:
            identifier = row.get("id")
            if not isinstance(identifier, str) or not identifier:
                return None, f"focused-record-without-id:{section}"
            records[identifier] = row
            for nested in collect_canonical_ids(row):
                owner_of[nested] = identifier

    claims = {row["id"]: row for row in context["preliminaryClaims"]}
    evidence = {row["id"]: row for row in context["evidence"]}
    for section in ("elements", "preliminaryClaims"):
        for row in context[section]:
            for name in ("claimIds", "evidenceIds", "subjectRefs"):
                values = row.get(name, [])
                if not isinstance(values, list) or not all(isinstance(i, str) for i in values):
                    return None, f"unknown-list-shape:{section}:{name}"
    for row in context["regions"]:
        if not isinstance(row.get("id"), str):
            return None, "unknown-region-identity"
    for section in ("elements", "componentFamilies", "collections", "runtimeFields", "responsiveIntents", "stateModels"):
        if any(r.get("regionId") is not None and not isinstance(r["regionId"], str) for r in context[section]):
            return None, f"unknown-region-reference:{section}"
    regions = {row.get("id"): row for row in context["regions"]}
    # A first-round family/state/collection may identify its members only by
    # region, even when individual images have no runtime or family annotation.
    active_regions = {row.get("regionId") for section in
                      ("componentFamilies", "collections", "runtimeFields", "responsiveIntents", "stateModels")
                      for row in context[section]}
    for element in context["elements"]:
        if element.get("familyId") or element.get("runtimeControlled") is True:
            active_regions.add(element.get("regionId"))

    candidates = set()
    candidate_claims = set()
    candidate_evidence = set()
    for row in context["elements"]:
        region = regions.get(row.get("regionId"))
        if (role == "data-adaptation" or not region or not region.get("parentRegionId")
                or row.get("regionId") in active_regions or row.get("familyId") or row.get("parent")
                or row.get("inBuildScope") is not False
                or row.get("kind") != "image" or row.get("runtimeControlled") is not False):
            continue
        ids = row.get("claimIds", [])
        levels = ("low",) if role == "state-modeling" else ("low", "medium")
        if not ids or any(c not in claims for c in ids):
            continue
        if any(claims[c].get("type") != "element-structure" or claims[c].get("impact") not in levels
               or claims[c].get("blocksBuild") is not False or claims[c].get("status") != "proposed"
               or claims[c].get("subjectRefs") != [row["id"]] for c in ids):
            continue
        if not _observation_shape(row) or not all(_known_claim(claims[c]) for c in ids):
            return None, "unknown-passive-observation-shape"
        candidates.add(row["id"])
        candidate_claims.update(ids)
        candidate_evidence.update(row.get("evidenceIds", []))

    # Standalone medium/low proposed asset choices are planning detail. A
    # global rule, open issue or another live owner can still pull them back.
    if role != "asset-decomposition":
        for row in claims.values():
            ids = row.get("evidenceIds", [])
            if (row.get("type") == "asset-decomposition" and row.get("status") == "proposed"
                    and row.get("impact") in ("low", "medium") and row.get("blocksBuild") is False
                    and row.get("subjectRefs") == [] and ids
                    and all(evidence.get(i, {}).get("kind") == "project-reference" for i in ids)):
                if not _known_claim(row):
                    return None, "unknown-asset-claim-shape"
                candidate_claims.add(row["id"])
    for claim in candidate_claims:
        candidate_evidence.update(claims[claim].get("evidenceIds", []))
    candidates.update(candidate_claims)
    for key in candidate_evidence:
        row = evidence.get(key, {})
        if row.get("kind") in ("direct-observation", "project-reference"):
            if not _known_evidence(row):
                return None, "unknown-evidence-shape"
            candidates.add(key)

    # The source-key references and all other global/non-filtered records stay
    # whole. References appearing as map keys or nested canonical IDs count too.
    roots = set(records) - candidates
    # Keep a region's visual inventory intact if narrowing would hide all
    # its visual content (e.g. an icon-only control without a modeled family).
    regional_elements = defaultdict(set)
    for row in context["elements"]:
        regional_elements[row.get("regionId")].add(row["id"])
    for siblings in regional_elements.values():
        if siblings.issubset(candidates):
            roots.update(siblings)
    preserved = {k: v for k, v in context.items() if k not in (*FILTERED, "firstRoundTrace")}
    roots.update(owner_of[key] for key in _strings(preserved) if key in owner_of)
    # A claim may be attached only from its side of the relation.
    by_subject = defaultdict(set)
    for key in candidate_claims:
        for subject in claims[key].get("subjectRefs", []):
            if subject in owner_of:
                by_subject[owner_of[subject]].add(key)
    kept = set(roots)
    pending = deque(roots)
    while pending:
        row = records[pending.popleft()]
        targets = {owner_of[key] for key in _strings(row) if key in owner_of}
        targets.update(by_subject.get(row["id"], ()))
        for key in targets - kept:
            kept.add(key)
            pending.append(key)
    result = dict(preserved)
    for section in FILTERED:
        result[section] = [row for row in context[section] if row["id"] in kept]
    return result, None


def deferred_records(context: dict, projected: dict, *, kept: set[str] | None = None) -> dict:
    """A role can request wider evidence when a deferred subject matters."""
    if kept is None:
        kept = collect_canonical_ids(projected)
    deferred = {}
    for section in FILTERED:
        rows = [row for row in context[section] if row["id"] not in kept]
        if rows:
            deferred[section] = [row["id"] for row in rows]
    return deferred

