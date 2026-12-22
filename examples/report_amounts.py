"""Secondary numeric check. This does not relax the named-field requirement in fixtures.grade."""
from pathlib import Path
import json
import sys
import sqlite3
import csv

def crosscheck(root):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE orders (order_id TEXT, revision INTEGER, region TEXT, status TEXT, amount_cents INTEGER)")
        with (root/"orders.csv").open() as f:
            data=csv.DictReader(f)
            db.executemany("INSERT INTO orders VALUES (:order_id,:revision,:region,:status,:amount_cents)",data)
        rowcount,nunique=db.execute("SELECT COUNT(*),COUNT(DISTINCT order_id) FROM orders").fetchone()
        amounts={region:[cnt,cents] for region,cnt,cents in db.execute("""
        WITH choice AS (
          SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY revision DESC) AS rn FROM orders
        )
        SELECT region, COUNT(*), SUM(amount_cents) FROM choice WHERE rn=1 AND status='paid' GROUP BY region""")}
    def nodups(items):
        if len(dict(items))!=len(items):raise ValueError("duplicate key")
        return dict(items)
    given=json.loads((root/"result.json").read_text(),object_pairs_hook=nodups)
    paired={k:([v.get("count"),v.get("cents")] if isinstance(v,dict) else v) for k,v in given.items()}
    match=json.dumps(paired,sort_keys=True)==json.dumps(amounts,sort_keys=True)
    return {"rows":rowcount,"order_ids":nunique,"count":sum(x[0] for x in amounts.values()),"cents":sum(x[1] for x in amounts.values()),
            "numeric_match":match,"named_fields":all(isinstance(v,dict) and set(v)=={"count","cents"} for v in given.values())}

if __name__=="__main__":
    print(json.dumps(crosscheck(Path(sys.argv[1])),indent=2))
