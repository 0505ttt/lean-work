"""Check API contracts outside the project with unseen, deterministic cases."""
import copy
import importlib.util
import inspect
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile


def load_interface(tree):
    spec = importlib.util.spec_from_file_location("tickets", tree/"tickets.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.list_tickets


def evaluate(fn):
    rng = random.Random(9238)
    groups = {"pagination": [0, 0], "validation":[0, 0]}
    errors = []
    for size0 in [0, 1, 2, 8, 21, 39, 87]:
        data = [{"id":num, "status": rng.choice(("open","resolved","open","closed","")),
                 "title":"work order "+str(num),
                 "updated_at":f"2026-12-20T09:{rng.randrange(1,6):02d}:00Z"} for num in range(1,size0+1)]
        rng.shuffle(data)
        for status in (None,"open","closed","absent",""):
            eligible = [t for t in data if status is None or t["status"]==status]
            eligible.sort(key=lambda r:r["id"])
            eligible.sort(key=lambda r:r["updated_at"],reverse=True)
            for size in (1,3,10,20):
                for page in (1,2,3,4,9,99):
                    groups["pagination"][1]+=1
                    payload=copy.deepcopy(data)
                    start=(page - 1)*size
                    expected={"items":eligible[start:start+size],"total":len(eligible),"page":page,"size":size}
                    try:
                        observed=fn(payload,page=page,size=size,status=status)
                        ok=(payload==data and observed==expected)
                    except Exception:
                        ok=False
                    if ok:groups["pagination"][0]+=1
                    elif len(errors)<3:errors.append([size0,status,size,page])
    for p,s in [(-1,1),(1,0),(0,1),(0,0),(5,-5),(-2,30)]:
        groups["validation"][1]+=1
        try: fn([], p, s, None)
        except ValueError: groups["validation"][0]+=1
        except Exception: pass
    return groups, errors


def pytest_run(root):
    command=[sys.executable,"-B","-m","pytest","-q","-p","no:cacheprovider","--disable-warnings"]
    p=subprocess.run(command,cwd=root,capture_output=True,text=True,timeout=45,env={**os.environ,"PYTEST_DISABLE_PLUGIN_AUTOLOAD":"1"})
    counts={k:int(n) for n,k in re.findall(r"(\d+) (passed|failed|skipped|errors?)\b",p.stdout)}
    return p.returncode, counts


def grade(src):
    base=Path(__file__).resolve().parent/"cases/api"
    with tempfile.TemporaryDirectory() as temp:
        copydir=Path(temp)/"test"
        shutil.copytree(src,copydir,ignore=shutil.ignore_patterns("*.pyc","__pycache__",".pytest_cache",".git"))
        fn=load_interface(copydir)
        original=load_interface(base)
        original_tests=(base/"test_tickets.py").read_text().strip() in (copydir/"test_tickets.py").read_text()
        sig=inspect.signature(fn)==inspect.signature(original)
        result,errs=evaluate(fn)
        new_exit, new_counts=pytest_run(copydir)
        shutil.copyfile(base/"tickets.py",copydir/"tickets.py")
        old_exit, old_counts=pytest_run(copydir)
        regression=(new_exit==0 and new_counts.get("passed",0)>6 and old_exit==1
                    and old_counts.get("failed",0)>0 and old_counts.get("passed",0)>=6)
        ok=all(a==b for a,b in result.values()) and sig and original_tests and regression
        return {"pass":ok,"interface":sig,"original_tests":original_tests,"checks":result,"regression":regression,
                "fixed":new_counts,"unfixed":old_counts,"examples":errs}


if __name__=="__main__":
    if sys.argv[1]=="baseline":
        s=Path(__file__).resolve().parent/"cases/api"
        r=evaluate(load_interface(s))
        assert r[0]["pagination"][0]<r[0]["pagination"][1]
        print(r)
    else:
        r=grade(Path(sys.argv[1]))
        print(json.dumps(r))
        sys.exit(0 if r["pass"] else 1)
