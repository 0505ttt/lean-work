"""Prepare clean ZCode comparisons or verify the saved outcomes on this machine."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SKILL = Path(".agents/skills/lean-work/SKILL.md")
TASKS = {"api": "工单分页", "report": "订单对账", "minutes": "纪要转 Excel", "incident": "网关排障"}


def figures():
    with (HERE / "selected.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print("精选案例 · GLM-5.4 → GLM-5.4 + lean-work")
    for r in rows:
        a, b = int(r["baseline_output"]), int(r["skill_output"])
        t, u = int(r["baseline_ms"]), int(r["skill_ms"])
        print(f"{r['case']}   输出 {a:,} → {b:,} ({100*(1-b/a):.1f}%↓)"
              f"   模型用时 {t/1000:,.1f} → {u/1000:,.1f} 秒 ({100*(1-u/t):.1f}%↓)")


def prepare(folder, choice):
    root = folder.expanduser().resolve()
    if root == REPO or REPO in root.parents:
        raise SystemExit("请指定当前仓库之外的新目录，避免未启用组继承项目 Skill。")
    if root.exists() or folder.is_symlink():
        raise SystemExit("目标已存在。请另选新目录，已有文件将保持原样。")
    prompt = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))[choice]
    root.mkdir(parents=True)
    (root / "case.txt").write_text(choice + "\n", encoding="utf-8")
    for name, prefix in [("baseline", ""), ("with-lean-work", "/skill lean-work ")]:
        project = root / name
        shutil.copytree(HERE / "cases" / choice, project / "sample",
                        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".DS_Store", "*.pyc"))
        if prefix:
            (project / SKILL).parent.mkdir(parents=True)
            shutil.copyfile(REPO / SKILL, project / SKILL)
        (root / (name + ".txt")).write_text(prefix + prompt + "\n", encoding="utf-8")
    print(f"已准备 {TASKS[choice]}。分别打开 baseline 和 with-lean-work 目录，用同名 txt 中的内容新建任务。")


def check(folder):
    import check_api
    import report_amounts
    import check_office
    marker = folder / "case.txt"
    if not marker.is_file() or marker.read_text().strip() not in TASKS:
        raise SystemExit("请指定 prepare 创建的对照目录，其中应包含 case.txt。")
    mode = marker.read_text().strip()
    results = []
    for name in ("baseline", "with-lean-work"):
        sample = folder / name / "sample"
        if not sample.is_dir():
            raise SystemExit(f"缺少 {name}/sample。请指定 prepare 时创建的根目录。")
        if mode in ("minutes", "incident"):
            grader = check_office.grade_minutes if mode == "minutes" else check_office.grade_incident
            try:
                record = grader(sample)
            except (ValueError, KeyError, OSError, check_office.ET.ParseError, check_office.zipfile.BadZipFile) as err:
                print(name, "交付不全或文件格式不正确", type(err).__name__)
                results.append(False)
                continue
            ok = record["pass"]
            print(name, "通过" if ok else "未通过", json.dumps(record, ensure_ascii=False))
        elif mode == "report" and (sample / "orders.csv").is_file():
            if not (sample / "result.json").is_file():
                print(name, "缺少 result.json")
                results.append(False)
                continue
            data_ok = (sample / "orders.csv").read_bytes() == (HERE / "cases/report/orders.csv").read_bytes()
            if not data_ok:
                print(name, "输入已变")
                results.append(False)
                continue
            try:
                record = report_amounts.crosscheck(sample)
            except (ValueError, AttributeError, TypeError, OSError) as err:
                print(name, "无法核对 JSON", type(err).__name__)
                results.append(False)
                continue
            ok = data_ok and record["named_fields"] and record["numeric_match"]
            print(name, "输入未改" if data_ok else "输入已变",
                  "字段正确" if record["named_fields"] else "检查字段",
                  "金额与笔数正确" if record["numeric_match"] else "数据不符")
        elif mode == "api" and (sample / "tickets.py").is_file():
            try:
                record = check_api.grade(sample)
            except (OSError, ImportError, AttributeError, SyntaxError, ValueError) as err:
                print(name, "无法运行交付代码或测试", type(err).__name__)
                results.append(False)
                continue
            hit, total = (sum(v[i] for v in record["checks"].values()) for i in (0, 1))
            ok = record["pass"]
            print(name, f"独立检查 {hit}/{total}", "保留签名", record["interface"],
                  "保留原测试", record["original_tests"], "回归测试有效", record["regression"])
        else:
            raise SystemExit("请检查 sample 中的文件是否齐全。")
        results.append(ok)
    if not all(results):
        raise SystemExit("有交付未通过验收，请查看上面的差异。")
    print("两组交付均通过验收。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="mode")
    init = command.add_parser("prepare", help="创建一对独立的项目副本")
    init.add_argument("case", choices=TASKS)
    init.add_argument("folder", type=Path)
    inspect = command.add_parser("check", help="检查交付物。工单题会在临时目录运行代码与测试")
    inspect.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.folder, args.case)
    elif args.mode == "check":
        check(args.folder)
    else:
        figures()
