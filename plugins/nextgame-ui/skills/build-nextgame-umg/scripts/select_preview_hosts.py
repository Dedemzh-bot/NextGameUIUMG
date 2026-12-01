"""Select representative users of one shared Widget from frozen evidence.

Input adapters: post-build-consumer-actual-index, offline-native-shared-targets,
Slate inspector sidecars, Designer geometry v2 and a Markdown observation table.
Run from the project root. Output is an offline, historical selection receipt.
"""
import argparse
import importlib.util
import json
import math
import re
import sys
from pathlib import Path, PureWindowsPath


def ref_path(value):
    return value.get("refPath") if isinstance(value, dict) else None


def positive_size(value):
    return (isinstance(value, list) and len(value) == 2
            and all(type(n) in (int, float) and math.isfinite(n) and n > 0 for n in value))


def archived_path(recorded, expected, reference_root):
    """Bind a captured absolute path to its same relative location after relocation."""
    suffix = expected.resolve().relative_to(reference_root.resolve())
    source_parts = PureWindowsPath(recorded).parts
    if tuple(p.casefold() for p in source_parts[-len(suffix.parts):]) != tuple(p.casefold() for p in suffix.parts):
        raise ValueError("Recorded path differs from capture layout: " + str(recorded))
    return expected.resolve()


def scoped(root, relative):
    if not relative or PureWindowsPath(relative).anchor or ".." in PureWindowsPath(relative).parts:
        raise ValueError("Expected a path under " + str(root))
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Path escapes " + str(root))
    return path


def collect(project, job_file):
    common_path = Path(__file__).resolve().parents[2] / "analyze-nextgame-ui-requirements/scripts/_contract_common.py"
    spec = importlib.util.spec_from_file_location("ngui_common", common_path)
    common = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    load, digest = common.load_json, common.sha256_file

    def bind(path):
        return {"path": path.resolve().relative_to(project).as_posix(), "sha256": digest(path)}

    job = load(job_file)
    root = scoped(project, job["taskRoot"])
    index_path = scoped(root, job["index"])
    design_path = scoped(root, job["design"])
    report_path = scoped(root, job["observations"]) if job.get("observations") else None
    index, design = load(index_path), load(design_path)
    if index["kind"] != "post-build-consumer-actual-index" or design["kind"] != "offline-native-shared-targets":
        raise ValueError("Unsupported capture-index or design-target format")
    asset = design["assetPath"]
    blueprint = asset + "." + asset.rsplit("/", 1)[-1]
    identities = {blueprint, blueprint + "_C"}
    if not positive_size(design["referenceSize"]):
        raise ValueError("Design referenceSize is unavailable")
    hosts, scanned = {}, set()
    for record in index["assets"]:
        owner = record["assetPath"]
        if owner in scanned:
            raise ValueError("Duplicate asset in capture index: " + owner)
        scanned.add(owner)
        if not owner.startswith("/Game/") or ".." in owner.split("/"):
            raise ValueError("Unsupported asset path: " + owner)
        expected = index_path.parent / "actual" / (owner[len("/Game/"):] + ".json")
        path = archived_path(record["evidence"]["path"], expected, root)
        bound = bind(path)
        if bound["sha256"] != record["evidence"]["sha256"]:
            raise ValueError("Captured snapshot SHA changed: " + owner)
        data = load(path)
        if data["assetPath"] != owner or data["readOnly"] is not True:
            raise ValueError("Snapshot identity or acquisition mismatch: " + owner)
        details = {ref_path(n["info"]["widget"]): n for n in data["selectedNodes"]}
        by_ref = {ref_path(n["widget"]): n for n in data["tree"]["widgets"]}
        for widget_ref, node in by_ref.items():
            if ref_path(node["widgetClassPath"]) not in identities:
                continue
            detail = details.get(widget_ref, {})
            slot = detail.get("slotProperties", {})
            parent = by_ref.get(ref_path(node["parent"]), {})
            parent_class = ref_path(parent.get("widgetClassPath"))
            anchors = slot.get("layoutData", {}).get("anchors", {})
            mode = "unknown"
            if parent_class == "/Script/UMG.CanvasPanel":
                if slot.get("bAutoSize") is True:
                    mode = "auto"
                elif slot.get("bAutoSize") is False and all(
                    isinstance(anchors.get(edge), dict) and {"x", "y"} <= anchors[edge].keys()
                    for edge in ("minimum", "maximum")
                ):
                    mode = "fixed" if anchors["minimum"] == anchors.get("maximum") else "stretch"
            host = hosts.setdefault(owner, {"asset": owner, "snapshot": bound, "slots": [],
                                           "screenshot": None, "desiredSizeObservations": []})
            host["slots"].append({"widget": node["widgetName"], "mode": mode,
                                  "parentClass": parent_class, "autoSize": slot.get("bAutoSize"),
                                  "layout": slot.get("layoutData")})

    report_lines = report_path.read_text(encoding="utf-8-sig").splitlines() if report_path else []
    images = {}
    for number, line in enumerate(report_lines, 1):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not line.lstrip().startswith("|"):
            continue
        for target in re.findall(r"\]\(([^)]+\.png)\)", line, re.IGNORECASE):
            images[(report_path.parent / target).resolve()] = {"line": number, "text": cells[-1]}
    captures = job.get("captures")
    if captures:
        scoped(root, captures)
    for path in (sorted(root.glob(captures)) if captures else []):
        if not path.resolve().is_relative_to(root):
            raise ValueError("Capture escaped its task root")
        capture = load(path)
        image_data = capture.get("image") or {}
        if capture.get("assetPath") not in hosts or not image_data.get("path"):
            continue
        expected = path.parent / PureWindowsPath(image_data["path"]).name
        image_path = archived_path(image_data["path"], expected, root)
        if report_path and image_path not in images:
            continue
        host = hosts[capture["assetPath"]]
        if host["screenshot"] is not None:
            raise ValueError("Multiple reviewed captures for a host; narrow the input slice: " + host["asset"])
        if capture.get("action") != "inspect" or capture.get("assetWrites") is not False:
            raise ValueError("Unexpected observation source: " + str(path))
        with image_path.open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError("Invalid archived PNG: " + str(image_path))
        host["screenshot"] = {"capture": bind(path), "png": bind(image_path),
                              "pid": capture["pid"], "reportRow": images.get(image_path)}
        screen = host["asset"].rsplit("/", 1)[-1]
        if not job.get("geometryPattern"):
            continue
        geometry = scoped(path.parent, job["geometryPattern"].format(screen=screen))
        if not geometry.is_file():
            continue
        measurements = load(geometry)
        if (measurements.get("pid") != capture["pid"] or measurements.get("screen") != screen
                or measurements.get("canonical") is not False):
            raise ValueError("Geometry metadata does not match Designer screenshot: " + str(geometry))
        host["geometry"] = bind(geometry)
        slot_names = {s["widget"] for s in host["slots"]}
        for instance in measurements["instances"]:
            for widget in instance["widgets"]:
                if widget["name"] in slot_names and widget["class"] in identities:
                    size = widget["desiredSize"]
                    host["desiredSizeObservations"].append({
                        "instance": instance["path"], "widget": widget["name"], "desired": size,
                        "positiveDesired": positive_size(size), "localSize": widget.get("localSize"),
                        "paintLocalSize": widget.get("paintLocalSize")})

    groups = {}
    for mode in ["fixed", "auto", "stretch", "unknown"]:
        candidates = []
        for owner, host in hosts.items():
            names = {s["widget"] for s in host["slots"] if s["mode"] == mode}
            if names:
                measured = {w["widget"] for w in host["desiredSizeObservations"]
                            if w["positiveDesired"] and w["widget"] in names}
                candidates.append((bool(host["screenshot"]), len(measured), len(names), owner))
        candidates.sort(key=lambda c: (-c[0], -c[1], -c[2], c[3]))
        groups[mode] = {"representative": candidates[0][3] if candidates else None,
                        "candidates": [{"asset": r[3], ("reviewedCapture" if report_path else "availableCapture"): r[0],
                                        "measuredWidgetCount": r[1], "slotCount": r[2]} for r in candidates]}
    later = None
    if job.get("laterReview"):
        ref = job["laterReview"]
        followup = scoped(root, ref["path"])
        lines = followup.read_text(encoding="utf-8-sig").splitlines()
        later = {"source": bind(followup), "excerpts": [
            {"line": i, "text": lines[i - 1]} for i in ref["lines"] if 1 <= i <= len(lines)]}
        if len(later["excerpts"]) != len(ref["lines"]):
            raise ValueError("Follow-up line is out of bounds")
    gaps = ["本轮当前资产的同帧游戏态截图与所分配几何",
            "代表宿主的多 DPI、宽高屏、长数值与输入命中证据"]
    for mode in ["fixed", "auto"]:
        rep = groups[mode]["representative"]
        if not rep:
            gaps.append(f"{mode} 组没有已识别的宿主")
        elif not hosts[rep]["screenshot"]:
            gaps.append(rep + (" 缺少该时点的已评截图" if report_path else " 缺少该时点的截图"))
        elif not any(w["positiveDesired"] for w in hosts[rep]["desiredSizeObservations"]):
            gaps.append(rep + " 缺少该时点该宿主的有效 Desired Size 实例读数")
    if groups["unknown"]["candidates"]:
        gaps.append("有宿主缺少足以确定布局策略的 Slot 信息")
    return {"format": "nextgame-ui-host-review/1", "status": "historical-selection-current-review-pending",
            "executionAllowed": False, "currentVisualAccepted": False, "abComparisonPerformed": False,
            "input": bind(job_file), "design": {"source": bind(design_path), "asset": asset,
                "status": design["status"], "referenceSize": design["referenceSize"]},
            "captureIndex": bind(index_path), "observationReport": bind(report_path) if report_path else None,
            "scanned": len(scanned), "consumerCount": len(hosts),
            "selectionOrder": ["reviewedScreenshot" if report_path else "availableScreenshot", "measuredWidgetCount", "slotCount", "assetPath"],
            "groups": groups, "hosts": [hosts[k] for k in sorted(hosts)], "laterReview": later,
            "pending": gaps}


def markdown(result):
    size = lambda pair: "×".join(f"{n:g}" for n in pair)
    design, groups = result["design"], result["groups"]
    lines = ["# 公共控件宿主复核", "",
             f"历史快照清单覆盖 {result['scanned']} 项资产，其中 {result['consumerCount']} 个宿主实际使用 {design['asset']}。",
             f"设计目标文件的 referenceSize 为 {size(design['referenceSize'])}。本次复核使用采集证据，当前画面待采集。",
             "", "同一布局策略中，先选有匹配截图的宿主，再按有效 Desired Size 覆盖的不同控件数、同类 Slot 数、资产路径依次排序。",
             "", "| 策略 | 候选宿主数 | 代表宿主 |", "| --- | ---: | --- |"]
    for mode, group in groups.items():
        if group["candidates"] or mode in {"fixed", "auto"}:
            lines.append(f"| {mode} | {len(group['candidates'])} | {group['representative'] or '待补'} |")
    for mode in ["fixed", "auto"]:
        rep = groups[mode]["representative"]
        if not rep:
            continue
        host = next(h for h in result["hosts"] if h["asset"] == rep)
        lines += ["", "## " + rep, "", "实际 Slot：" +
                  "、".join(f"{s['widget']} ({s['mode']})" for s in host["slots"])]
        screen = host["screenshot"]
        if screen:
            row = screen["reportRow"]
            if row:
                lines.append(f"历史观察表第 {row['line']} 行记载：{row['text']}")
            lines.append(f"归档截图：{screen['png']['path']}")
        values = [f"{w['widget']} {size(w['desired'])}" for w in host["desiredSizeObservations"] if w["positiveDesired"]]
        lines.append("该页 Designer 实例的有效 Desired Size：" + ("、".join(values) or "本次输入缺少读数") + "。")
    if result["laterReview"]:
        lines += ["", "## 同一任务的后续修复记录", ""]
        for excerpt in result["laterReview"]["excerpts"]:
            lines.append(f"- 记录第 {excerpt['line']} 行：{excerpt['text']}")
    lines += ["", "## 待验", ""] + ["- " + s for s in result["pending"]]
    lines += ["", "Desired Size 描述控件期望尺寸。以上越界观察来自历史截图评审。"
              "机器回执列出快照、截图、读数、来源哈希及各候选的排序依据。本轮未做 A/B。", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    try:
        result = collect(args.project_root.resolve(), args.input.resolve())
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.exit(2, f"Host evidence could not be resolved: {error}\n")
    print(markdown(result) if args.format == "markdown" else
          json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
