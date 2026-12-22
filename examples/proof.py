"""Replay saved ticket and Excel work locally. Only run copies you trust."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
import check_api
import check_office
from recorded.faults import API, M_API

HERE = Path(__file__).resolve().parent
SAVED = HERE / "recorded"
PAIRS = {
    ("api", "new"): ("api-38", "api-52"),
    ("api", "repeat"): ("api-71", "api-64"),
    ("minutes", "new"): ("minutes-58", "minutes-33"),
    ("minutes", "repeat"): ("minutes-91", "minutes-21"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def usage():
    groups = {name: [] for pair in PAIRS.values() for name in pair}
    with (SAVED / "usage.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name = row["sample"]
            pair = PAIRS[row["task"], row["batch"]]
            require(row["group"] in ("A", "B") and pair["AB".index(row["group"])] == name,
                    "用量与样例不匹配")
            require(int(row["seq"]) == len(groups[name]) + 1, f"{name} 的用量记录不连续")
            require(row["status"] == "completed" or
                    (row["status"] == "error" and name == "minutes-21" and
                     int(row["output"]) == 0 and int(row["model_ms"]) == 103611),
                    f"{name} 出现未识别的状态")
            groups[name].append(row)

    for task, title in [("minutes", "纪要转 Excel"), ("api", "修复工单分页")]:
        print(title + " · GLM-5.4 → GLM-5.4 + lean-work")
        for field, title in [("output", "输出 token"), ("model_ms", "模型用时")]:
            totals = [0, 0]
            for batch in ("new", "repeat"):
                for side, name in enumerate(PAIRS[task, batch]):
                    rows = groups[name]
                    require(rows and rows[-1]["status"] == "completed", f"{name} 记录不全")
                    totals[side] += sum(int(r[field]) for r in rows)
            a, b = totals
            values = f"{a:,} → {b:,}" if field == "output" else f"{a/1000:,.1f} → {b/1000:,.1f} 秒"
            print(f"  {title}合计 {values}，降幅 {100*(1-b/a):.1f}%")
        before, last = [], []
        for name in PAIRS[task, "new"]:
            series = groups[name]
            require(all(r["finish_reason"] == "tool-calls" for r in series[:-1])
                    and series[-1]["finish_reason"] == "stop", "首轮的结束事件不匹配")
            before.append(sum(int(r["output"]) for r in series[:-1]))
            last.append(int(series[-1]["output"]))
        print(f"  首轮最后一次请求前 {before[0]:,} → {before[1]:,}，"
              f"最后一次请求 {last[0]:,} → {last[1]:,} 个输出 token")
    return groups


def matches(name, code):
    """Run the saved test suite in a new directory for each variant."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        api_sample(name, folder)
        (folder / "tickets.py").write_text(code, encoding="utf-8")
        rc, counts = check_api.pytest_run(folder)
        if rc == 0 and counts.get("passed", 0) > 0:
            return True
        if rc == 1 and counts.get("failed", 0) > 0:
            return False
        raise RuntimeError(f"{name} 未能运行 pytest。请检查本地 Python 环境。")


def api_sample(name, folder):
    for file in ("tickets.py", "test_tickets.py", "test_tickets_regression.py"):
        src = SAVED / name / (file + ".txt")
        if file != "test_tickets_regression.py" or src.exists():
            shutil.copyfile(src, folder / file)
    shutil.copyfile(HERE / "cases/api/pytest.ini", folder / "pytest.ini")


def check_outputs():
    for (task, _), pair in PAIRS.items():
        for name in pair:
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                if task == "api":
                    api_sample(name, folder)
                    result = check_api.grade(folder)
                    require(result["pass"] and result["checks"] == {
                        "pagination": [840, 840], "validation": [6, 6]}, f"{name} 工单检查失败")
                else:
                    shutil.copytree(HERE / "cases/minutes", folder, dirs_exist_ok=True)
                    shutil.copyfile(SAVED / name / "actions.xlsx", folder / "actions.xlsx")
                    require(check_office.grade_minutes(folder)["pass"], f"{name} 工作簿检查失败")
    print("4 份分页修复各通过 846 项检查，4 个工作簿的单元格、冻结表头和筛选均通过。")


def extra_fault():
    names = PAIRS["api", "new"]
    a, b = [(SAVED / n / "tickets.py.txt").read_bytes() for n in names]
    require(a == b, "两份首轮实现有差异")
    before = a.decode("utf-8")
    require(before.count('"size": size') == 1, "没有定位到返回字段")
    after = before.replace('"size": size', '"size": 20')
    require([matches(n, after) for n in names] == [True, False], "首轮检错差异未复现")
    print("首轮 tickets.py 完全相同。将返回的每页条数改为固定的 20，只有启用 lean-work 后写的测试报错。")


def all_faults():
    require(len(M_API) == 16 and all(API.count(old) == 1 for _, old, _ in M_API), "错误清单不匹配")
    variants = [API.replace(old, new) for _, old, new in M_API]
    for batch, title in [("new", "首轮"), ("repeat", "换序")]:
        counts = []
        for name in PAIRS["api", batch]:
            require(matches(name, API), f"{name} 无法通过正确的参考程序")
            with ThreadPoolExecutor(max_workers=3) as pool:
                passed = list(pool.map(lambda code: matches(name, code), variants))
            counts.append(passed.count(False))
            missed = [case[0] for case, ok in zip(M_API, passed) if ok]
            print(f"  {name} 未检出 {('、'.join(missed) or '无')}")
        expected = [13, 14] if batch == "new" else [16, 12]
        require(counts == expected, f"{title}的检错记录与实测不符")
        print(f"{title} · 检出错误 {counts[0]}/16 → {counts[1]}/16")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="逐一运行 16 种错误，含换序复测")
    parser.add_argument("--numbers", action="store_true", help="只重算用量，无需 pytest")
    args = parser.parse_args()
    usage()
    if not args.numbers:
        check_outputs()
        extra_fault()
        if args.full:
            all_faults()
