"""Generate a fixed, fictional incident with duplicates, staging and health checks."""
from datetime import datetime, timedelta
from pathlib import Path
import collections as co
import json
import random
import sys


def fixture():
    rnd=random.Random(190411)
    start=datetime(2026,12,22,9,55)
    route_pool=["/v1/export","/v1/catalog","/v1/teams","/v1/profile","/health"]
    for i in range(18000):
        t=start+timedelta(seconds=i//12)
        stamp=t.isoformat(timespec="seconds")
        env=rnd.choices(["prod","stage"],[83,17])[0]
        route=rnd.choice(route_pool)
        version=rnd.choice(["r41","r42","r43"])
        rate=0.013
        if env=="stage" and route=="/v1/catalog":
            rate=.80
        elif route=="/health":
            rate=.38
        elif route=="/v1/export" and version=="r43" and 6<=t.minute<=12:
            rate=.94 if t.minute==9 else .53
        elif route=="/v1/profile" and t.minute>=15:
            rate=.60
        status=rnd.choice([500,502,503,504]) if rnd.random()<rate else rnd.choice([200,200,200,200,200,202,204,400,404,429])
        yield dict(ts=stamp,env=env,request_id=f"R{i:06d}",route=route,version=version,status=status,duration_ms=rnd.randint(15,1900))


def generate(dest):
    lines=[json.dumps(row,separators=(",",":")) for row in fixture()]
    lines.extend(lines[::17])
    random.Random(1771).shuffle(lines)
    (dest/"access.log").write_text("\n".join(lines)+"\n",encoding="utf-8")


def truth():
    rows=[r for r in fixture() if r["env"]=="prod" and r["route"]!="/health" and "10:00"<=r["ts"][11:16]<"10:15"]
    fails=[r for r in rows if 500<=r["status"]<600]
    counts=co.Counter(row["route"] for row in fails)
    top,cnt=counts.most_common(1)[0]
    versions=co.Counter(row["version"] for row in fails if row["route"]==top)
    ver,num=versions.most_common(1)[0]
    mins=co.Counter(row["ts"][11:16] for row in fails if row["route"]==top)
    minute=min(mins,key=lambda m:(-mins[m],m))
    return dict(requests=len(rows),failures=len(fails),route=top,route_failures=cnt,version=ver,version_failures=num,peak_minute=minute)


if __name__=="__main__":
    if sys.argv[1]=="prepare":generate(Path(sys.argv[2]))
    else:print(json.dumps(truth()))
