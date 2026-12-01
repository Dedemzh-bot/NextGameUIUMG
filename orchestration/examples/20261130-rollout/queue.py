"""This rollout's local task queue. Codex supplies the worker and the reviewer."""
import argparse
import hashlib
import json
import runpy
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PLAN = ROOT / "plan.json"
DB = ROOT / "work.sqlite"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(task):
    folder = ROOT / "packages" / task["id"]
    if not folder.is_dir() or folder.resolve() != folder:
        raise ValueError(f"交付目录缺失或被重定向 {folder}")
    files = {}
    for path in sorted(folder.rglob("*")):
        if path.resolve() != path:
            raise ValueError(f"交付目录中存在重定向 {path}")
        if path.is_file():
            files[path.relative_to(folder).as_posix()] = digest(path)
    for name in task["requires"]:
        if name not in files or (folder / name).stat().st_size == 0:
            raise ValueError(f"{task['id']} 缺交付物 {name}")
    return files


def init(db, tasks):
    if db.execute("SELECT count(*) FROM sqlite_master WHERE name='work'").fetchone()[0]:
        if db.execute("SELECT value FROM meta WHERE key='plan'").fetchone()[0] != digest(PLAN):
            raise ValueError("plan.json 与建单时不同，请保留此轮，在新版本中安排变更")
        return
    if (ROOT / "packages").is_dir() and any((ROOT / "packages").iterdir()):
        raise ValueError("发现已有工包但缺少队列记录，请恢复本轮 work.sqlite，禁止重新派发已有工作")
    seen = set()
    for t in tasks:
        if t["id"] in seen or not set(t["after"]) <= seen:
            raise ValueError(f"重复或未按依赖排序 {t['id']}")
        seen.add(t["id"])
    db.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    db.execute("INSERT INTO meta VALUES ('plan', ?)", (digest(PLAN),))
    db.execute("CREATE TABLE work (id TEXT PRIMARY KEY, state TEXT NOT NULL, owner TEXT, ticket TEXT, files TEXT, note TEXT)")
    db.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY, at TEXT, task TEXT, action TEXT, actor TEXT, note TEXT)")
    db.executemany("INSERT INTO work(id,state) VALUES (?, 'queued')", [(t["id"],) for t in tasks])


def check_seals(tasks, rows):
    faults = []
    for t in tasks:
        row = rows[t["id"]]
        if row["state"] == "reviewed":
            try:
                current = inventory(t)
                old = json.loads(row["files"])
                faults.extend(f"{t['id']}/{name}" for name in sorted(set(current) | set(old))
                              if current.get(name) != old.get(name))
            except (ValueError, OSError) as exc:
                faults.append(str(exc))
    if faults:
        raise ValueError("前序交付发生变化，暂停派发及签收。需核对的文件：" + "，".join(faults))


def replay_hosts(rows):
    """Recompute the approved historical report in memory using today's readers."""
    if rows["03-hosts"]["state"] != "reviewed":
        return "③宿主工包尚未签收"
    folder = ROOT / "packages" / "03-hosts"
    project = ROOT.parents[2]
    expected = json.loads((folder / "host-selection.json").read_text(encoding="utf-8"))
    producer = project / "Tools/CodexMarketplace/plugins/nextgame-ui/skills/build-nextgame-umg/scripts/select_preview_hosts.py"
    for tool in (folder / "select_hosts.py", producer):
        collect = runpy.run_path(str(tool))["collect"]
        observed = collect(project, folder / "orbital.json")
        if observed != expected:
            changed = sorted(key for key in observed.keys() | expected.keys() if observed.get(key) != expected.get(key))
            raise ValueError(f"{tool.name} 的③宿主复算结果变化，请核对 " + "、".join(changed))
    return "③工包与项目正式入口均已复算，完整回执与签收版本一致"


def replay_entry(rows):
    """Run the formal Art facade on the two signed diagnostic receipts."""
    if rows["01-entry"]["state"] != "reviewed":
        return "①诊断尚未签收"
    project = ROOT.parents[2]
    folder = ROOT / "packages" / "01-entry"
    delivery = json.loads((folder / "delivery.json").read_text(encoding="utf-8"))
    examples = {run["case"]: run for run in delivery["observedRuns"]}
    for name in ("failed", "final"):
        run = examples[name]
        argv = [sys.executable, "-B", "-X", "utf8", "Tools/NextGameUIArt/tools/art_tool.py",
                "task-status", *run["commandFromProjectRoot"][5:]]
        result = subprocess.run(argv, cwd=project, capture_output=True, encoding="utf-8")
        if result.returncode:
            raise ValueError(f"①正式诊断入口 {name} 退出 {result.returncode}: {result.stderr.strip()}")
        expected = json.loads((project / run["receipt"]["path"]).read_text(encoding="utf-8"))
        if json.loads(result.stdout) != expected:
            raise ValueError(f"①正式诊断入口的 {name} 完整回执与签收记录不一致")
    return "①正式入口重新读取失败与最终产物，两份完整诊断与签收版本一致"


def replay_lookup(rows):
    if rows["04-reuse"]["state"] != "reviewed":
        return "④组件联查尚未签收"
    project = ROOT.parents[2]
    folder = ROOT / "packages" / "04-reuse"
    receipt = json.loads((folder / "delivery.json").read_text(encoding="utf-8"))
    for run in receipt["commandsFromProjectRoot"]:
        argv = [sys.executable, "-B", "-X", "utf8", "Tools/NextGameUIArt/tools/art_tool.py",
                "component-lookup", *run["argv"][5:]]
        result = subprocess.run(argv, cwd=project, capture_output=True, encoding="utf-8")
        if result.returncode != run["exitCode"] or json.loads(result.stdout) != json.loads(
                (folder / run["stdout"]).read_text(encoding="utf-8")):
            raise ValueError(f"④正式入口的 {run['stdout']} 与签收结果不一致")
    return "④正式入口重新联查货币与道具格，两份完整回执与签收版本一致"


def replay_roles(rows):
    if rows["02-inputs"]["state"] != "reviewed":
        return "②角色输入尚未签收"
    project = ROOT.parents[2]
    historical = project / "Saved/CodexUIRequirements/role-test2-weapon-r3-20260903"
    script = (project / "Tools/CodexMarketplace/plugins/nextgame-ui/skills"
              / "analyze-nextgame-ui-requirements/scripts/prepare_agent_inputs.py")
    receipt = json.loads((ROOT / "packages/02-inputs/delivery.json").read_text(encoding="utf-8"))
    roles = receipt["roleComparison"]
    with tempfile.TemporaryDirectory(prefix="nextgame-role-replay-") as tmp:
        root = Path(tmp)
        for relative in ("request-packet.json", "contexts/normalized-context.json", "inputs/shared-widget-shortlist.json"):
            target = root / relative
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(historical / relative, target)
        for version in ("v1", "v2"):
            batch = root / version
            argv = [sys.executable, "-B", "-X", "utf8", script, "prepare", root / "request-packet.json",
                    "--context", root / "contexts/normalized-context.json", "--output-dir", batch / "agent-inputs",
                    "--role-attach", "asset-decomposition:registry-shortlist=" + str(root / "inputs/shared-widget-shortlist.json")]
            for role in roles:
                argv.extend(("--role", role))
            if version == "v2":
                argv.extend(("--focused-projection", "v2"))
            result = subprocess.run(argv, cwd=project, capture_output=True, encoding="utf-8")
            if result.returncode:
                raise ValueError(f"②角色生成入口 {version} 退出 {result.returncode}: {result.stdout} {result.stderr}")
            for role, stats in roles.items():
                if digest(batch / "contexts/roles" / f"{role}.json") != stats[version]["contextSha256"]:
                    raise ValueError(f"②角色 {version}/{role} 的投影与签收结果不一致")
    return "②从历史原始输入重建了两种版本、三个角色的输入，六份投影哈希一致"


def check_integrated(task_id):
    """Guard stage-owned production files as later work edits shared entry points."""
    if task_id not in ("02-inputs", "04-reuse", "05-delivery"):
        return
    project = ROOT.parents[2]
    path = ROOT / "packages" / task_id / "integrated.json"
    receipt = json.loads(path.read_text(encoding="utf-8"))
    files = receipt["files"]
    if not files:
        raise ValueError(f"{task_id} 缺正式落地文件清单")
    for relative, sha in files.items():
        target = (project / relative).resolve()
        if not target.is_relative_to(project / "Tools") or digest(target) != sha:
            raise ValueError(f"{task_id} 正式文件已变化，请复核 {relative}")
    if task_id == "05-delivery":
        for page, book in receipt["formalBooks"].items():
            target = (project / book["path"]).resolve()
            if not target.is_relative_to(project / "Saved") or digest(target) != book["sha256"]:
                raise ValueError(f"⑤签收工作簿已变化，请复核 {page}")


def parse():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("status")
    sub.add_parser("history")
    sub.add_parser("verify", help="检查全部封存工包并用当前读取器重新分析③历史输入")
    claim = sub.add_parser("claim", help="自动领取第一项就绪工作并返回派单包")
    claim.add_argument("--owner", required=True)
    for action in ("packet", "review", "hold", "reclaim"):
        s = sub.add_parser(action)
        s.add_argument("id")
        if action != "packet":
            s.add_argument("--by", required=True)
            s.add_argument("--note", required=True)
        if action in ("review", "hold"):
            s.add_argument("--ticket", required=True)
    return p.parse_args()


def main():
    args = parse()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    tasks = plan["tasks"]
    with sqlite3.connect(DB, timeout=10) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN IMMEDIATE")
        init(db, tasks)
        rows = {r["id"]: r for r in db.execute("SELECT * FROM work")}
        if args.action == "history":
            return [dict(r) for r in db.execute("SELECT * FROM events ORDER BY seq")]
        check_seals(tasks, rows)
        for task_id, row in rows.items():
            if row["state"] == "reviewed":
                check_integrated(task_id)
        if args.action == "verify":
            return {"packages": "matched", "hostReplay": replay_hosts(rows),
                    "entryReplay": replay_entry(rows), "roleReplay": replay_roles(rows), "lookupReplay": replay_lookup(rows)}

        def state(t):
            r = rows[t["id"]]
            if r["state"] != "queued":
                return r["state"]
            return "ready" if all(rows[k]["state"] == "reviewed" for k in t["after"]) else "waiting"

        def packet(t):
            open_items = []
            if rows["03-compare"]["state"] == "reviewed":
                comparison = ROOT / "packages" / "03-compare" / "comparison.json"
                assessment = json.loads(comparison.read_text(encoding="utf-8"))["pilotAssessment"]
                if assessment["productionComparison"] == "pending":
                    open_items.append({"from": "03-compare", "evidence": str(comparison),
                                       "scope": "货币历史试点已复核；新样本端到端效率、返工和漏检尚待独立生产对照。后续引用③须保留此范围。"})
            return {**t, "state": state(t), "owner": rows[t["id"]]["owner"],
                    "scope": plan["constraints"], "writeOnlyUnder": str(ROOT / "packages" / t["id"]),
                    "readFrom": [str(ROOT / "packages" / k) for k in t["after"]],
                    "carryForward": open_items}

        if args.action == "status":
            return [{"id": t["id"], "title": t["title"], "state": state(t), "owner": rows[t["id"]]["owner"],
                     "needs": [k for k in t["after"] if rows[k]["state"] != "reviewed"],
                     "note": rows[t["id"]]["note"]} for t in tasks]
        if args.action == "claim":
            task = next((t for t in tasks if state(t) == "ready"), None)
            if not task:
                return {"assigned": False, "next": "查看 status 中的进行中、暂停和依赖项"}
            who, note = args.owner.strip(), "按依赖和优先级领取"
        else:
            task = next((t for t in tasks if t["id"] == args.id), None)
            if not task:
                raise ValueError(f"未知工单 {args.id}")
            if args.action == "packet":
                return packet(task)
            who, note = args.by.strip(), args.note.strip()
        if not who or not note:
            raise ValueError("需要责任人及具体说明")
        key = task["id"]
        row = rows[key]
        result = {"task": key}
        if args.action in ("claim", "reclaim"):
            if args.action == "reclaim" and state(task) not in ("active", "hold"):
                raise ValueError("仅接管已核对过的进行中或暂停工单")
            ticket = secrets.token_hex(12)
            db.execute("UPDATE work SET state='active', owner=?, ticket=?, note=? WHERE id=?", (who, ticket, note, key))
            result = {**packet(task), "state": "active", "owner": who, "ticket": ticket}
        else:
            if state(task) != "active" or not secrets.compare_digest(args.ticket, row["ticket"] or ""):
                raise ValueError("领取凭证过期或工单未处于执行中")
            if args.action == "review":
                if who.casefold() == row["owner"].casefold():
                    raise ValueError("请由另一名实际复核者签收")
                files = inventory(task)
                check_integrated(key)
                if key != "03-hosts" and rows["03-hosts"]["state"] == "reviewed":
                    result["hostReplay"] = replay_hosts(rows)
                if rows["01-entry"]["state"] == "reviewed":
                    result["entryReplay"] = replay_entry(rows)
                if rows["04-reuse"]["state"] == "reviewed":
                    result["lookupReplay"] = replay_lookup(rows)
                if rows["02-inputs"]["state"] == "reviewed":
                    result["roleReplay"] = replay_roles(rows)
                db.execute("UPDATE work SET state='reviewed', ticket=NULL, files=?, note=? WHERE id=?",
                           (json.dumps(files, ensure_ascii=False), note, key))
                result["sealedFiles"] = len(files)
            else:
                db.execute("UPDATE work SET state='hold', ticket=NULL, note=? WHERE id=?", (note, key))
        db.execute("INSERT INTO events(at,task,action,actor,note) VALUES (?,?,?,?,?)",
                   (datetime.now(timezone.utc).isoformat(), key, args.action, who, note))
        return result


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    try:
        print(json.dumps(main(), ensure_ascii=False, indent=2))
    except (OSError, ValueError, sqlite3.Error) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
