"""Portable read-only facade for the NextGameUI tool workspace (Python 3.11+)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ART = ROOT / "Tools/NextGameUIArt"
DESIGN = ROOT / "Tools/NextGameUIDesign"
PLUGIN = ROOT / "Tools/CodexMarketplace/plugins/nextgame-ui"
RESOURCES = ROOT / "Tools/UIResourceImport"
WEB = ROOT / "Workbench"
REVIEW = "nextgame-ui-review-notes/1"
PYTHON = [sys.executable, "-B", "-X", "utf8"]
SOURCES = {"design": DESIGN, "art": ART}


def need(value, message):
    if not value:
        raise ValueError(message)


def read_json(path):
    def distinct(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, f"重复字段 {key}")
            result[key] = value
        return result
    return json.loads(path.read_bytes().decode("utf-8-sig"), object_pairs_hook=distinct)


def relative(path):
    path = path.resolve()
    need(path.is_file() and path.is_relative_to(ROOT), f"入口必须位于工具组目录内 {path}")
    return path.relative_to(ROOT).as_posix()


def guidelines():
    # Both standalone packages carry GOV-010. Detect divergent copies before rendering.
    items = []
    for source in SOURCES.values():
        text = (source / "spec/00-governance.md").read_text(encoding="utf-8-sig")
        section = text.split("## NG-UI-GOV-010 ", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"^- `([a-z]+)` \*\*(.+?)\*\* (.+)$", section, re.M)
        need(len(rows) == 8 and len({r[0] for r in rows}) == 8, "评审项缺失或重复")
        need(not items or items == rows, "Art 与 Design 的制作评审规则有差异")
        items = rows
    checks = [dict(id=i, title=t, detail=d) for i, t, d in items]
    digest = hashlib.sha256(json.dumps(checks, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return {"format": REVIEW, "rule": "NG-UI-GOV-010", "version": "1.0.0",
            "criteriaSha256": digest, "checks": checks}


def summarize_notes(path):
    data, guide = read_json(path), guidelines()
    need(isinstance(data, dict) and data.get("format") == REVIEW and
         data.get("criteriaSha256") == guide["criteriaSha256"], "评审记录格式或条款摘要不符")
    for field in ("page", "revision"):
        need(isinstance(data.get(field), str) and data[field].strip(), f"缺少 {field}")
    decisions = data.get("items")
    need(isinstance(decisions, dict) and set(decisions) == {c["id"] for c in guide["checks"]},
         "评审项与当前版本不一致")
    pending, issues, documented, omitted = [], [], [], []
    for check in guide["checks"]:
        item = decisions[check["id"]]
        need(isinstance(item, dict) and isinstance(item.get("note"), str), "评审项格式无效")
        status = item.get("status")
        need(status in ("open", "evidence", "issue", "na"), "未知评审状态")
        if status == "issue":
            issues.append(check["title"])
        if status == "open" or not item["note"].strip():
            pending.append(check["title"])
        elif status == "evidence":
            documented.append(check["title"])
        elif status == "na":
            omitted.append(check["title"])
    return {"page": data["page"], "revision": data["revision"], "pending": pending, "issues": issues,
            "evidenceRecorded": documented, "notApplicable": omitted, "executionAllowed": False,
            "evidenceVerified": False, "scope": "记录完整性，未核实凭据或授予验收"}, int(bool(pending or issues))


def routes():
    data = read_json(WEB / "routes.json")
    seen = set()
    for row in data:
        need(row["id"] not in seen, "入口 ID 重复")
        seen.add(row["id"])
        row["source"] = relative(ROOT / row["source"])
    skills = {p.parent.name for p in (PLUGIN / "skills").glob("*/SKILL.md")}
    need(skills == {Path(row["source"]).parent.name for row in data if row["source"].endswith("/SKILL.md")},
         "插件技能与工作台入口不一致")
    return data


def rules():
    # Use the official reader to check exact rule IDs and extract normalized sections once per package.
    result = []
    for key, source in SOURCES.items():
        records = read_json(source / "data/migration-map.json")["rules"]
        argv = [arg for row in records for arg in ("--rule-id", row["rule_id"])]
        packet = invoke(source / "tools/resolve_ui_spec.py", ["rules", *argv], collect=True)
        titles = {r["rule_id"]: r["title"] for r in records}
        for item in packet["reading_packet"]:
            result.append(dict(domain=key, id=item["rule_id"], title=titles[item["rule_id"]],
                               source=relative(source / item["file"]), text=item["text"]))
    return result


def invoke(script, args, *, collect=False, allow_pending=False):
    relative(script)
    result = subprocess.run([*PYTHON, script, *args], cwd=ROOT, capture_output=collect)
    if not collect:
        return result.returncode
    if result.returncode != 0 and not (allow_pending and result.returncode == 1):
        raise ValueError((result.stderr or result.stdout).decode("utf8", "replace")[:1200])
    return json.loads(result.stdout)


def doctor(installed=None, collect=False):
    args = ["--art-root", ART, "--design-root", DESIGN, "--resource-root", RESOURCES,
            "--plugin-source", PLUGIN, "--format", "json" if collect else "text"]
    if installed:
        args += ["--plugin-installed", Path(installed).resolve()]
    return invoke(ART / "tools/ui_toolchain_doctor.py", args, collect=collect, allow_pending=True)


def build():
    diagnostic = doctor(collect=True)
    data = dict(routes=routes(), rules=rules(), guide=guidelines(),
                plugin=read_json(PLUGIN / ".codex-plugin/plugin.json")["version"],
                pending=[f["code"] for f in diagnostic["findings"]],
                queries=sorted(read_json(ART / "data/component-links.v1.json")["routes"]))
    # All data goes into an inert JSON node. Rendering uses textContent, never HTML from a package.
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (WEB / "workbench.html").read_text(encoding="utf-8")
    need(template.count("__WORKSPACE__") == 1, "工作台模板缺少唯一的数据入口")
    output = ROOT / "NextGameUI.html"
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=ROOT, mode="w", encoding="utf-8", delete=False) as f:
            temp = Path(f.name)
            f.write(template.replace("__WORKSPACE__", payload))
        os.replace(temp, output)
    finally:
        if temp:
            temp.unlink(missing_ok=True)
    return {"workbench": str(output), "routes": len(data["routes"]), "ruleEntries": len(data["rules"]),
            "skillCount": sum(r["source"].endswith("/SKILL.md") for r in data["routes"]),
            "diagnostic": diagnostic["summary"]}


def main():
    parser = argparse.ArgumentParser(description="NextGameUI • 本地工具导航与只读诊断")
    sub = parser.add_subparsers(dest="action")
    sub.add_parser("catalog", help="列出流程入口、输入与产物").add_argument("query", nargs="?", default="")
    sub.add_parser("doctor", help="核对跨包身份及待验证项").add_argument("--installed", type=Path)
    comp = sub.add_parser("component", help="查询精确组件键")
    comp.add_argument("key")
    task = sub.add_parser("task", help="只读诊断制作任务，额外参数传给 task-status")
    task.add_argument("directory", type=Path)
    task.add_argument("options", nargs=argparse.REMAINDER)
    rule = sub.add_parser("rules", help="读取指定来源的精确规则")
    rule.add_argument("source", choices=tuple(SOURCES))
    rule.add_argument("ids", nargs="+")
    sub.add_parser("review", help="核对评审记录完整性").add_argument("notes", type=Path)
    sub.add_parser("build-workbench", help="仅重建工具组根目录下的 NextGameUI.html")
    args = parser.parse_args()
    code = 0
    if args.action == "doctor":
        return doctor(args.installed)
    if args.action == "component":
        return invoke(ART / "tools/art_tool.py", ["component-lookup", args.key, "--project-root", ROOT])
    if args.action == "task":
        allowed = {"--index", "--plan", "--checkpoint", "--requirement", "--bundle", "--readback",
                   "--acceptance", "--final-receipt", "--request-packet", "--review-draft", "--host-evidence"}
        need(len(args.options) % 2 == 0 and all(x in allowed for x in args.options[::2]),
             "只允许显式任务材料选项，路径请与选项分开")
        options = list(args.options)
        for i in range(0, len(options), 2):
            if options[i] == "--host-evidence":
                options[i+1] = str(Path(options[i+1]).resolve())
        return invoke(ART / "tools/art_tool.py", ["task-status", args.directory.resolve(), "--project-root", ROOT, *options])
    if args.action == "rules":
        return invoke(SOURCES[args.source] / "tools/resolve_ui_spec.py",
                      ["rules", *[s for rid in args.ids for s in ("--rule-id", rid)]])
    if args.action == "build-workbench":
        result = build()
    elif args.action == "review":
        result, code = summarize_notes(args.notes)
    else:
        query = getattr(args, "query", "").casefold()
        result = [r for r in routes() if query in " ".join(r.values()).casefold()]
        code = 0 if result else 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, TypeError, KeyError, IndexError) as error:
        print(json.dumps({"error": str(error), "executionAllowed": False}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
