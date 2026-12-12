# Created and owned by Shoukhin.
import json,re
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",x):raise ValueError("invalid identifier")
    return x
def number(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid number")
    return x
def items(x,limit=10000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import sqlite3
def run(d,db=":memory:"):
    threshold=number(d["threshold"],1,1000);cooldown=number(d["cooldown"],1,86400*30)
    c=sqlite3.connect(db,timeout=5);c.row_factory=sqlite3.Row
    try:
        c.execute("CREATE TABLE IF NOT EXISTS state(service TEXT PRIMARY KEY, at INTEGER NOT NULL, failures INTEGER NOT NULL, recommended INTEGER)")
        c.commit();events=[]
        with c:
            for x in items(d["observations"]):
                s=ident(x["service"]);t=number(x["at"]);healthy=x["healthy"]
                if type(healthy) is not bool:raise ValueError("invalid health")
                old=c.execute("SELECT * FROM state WHERE service=?",(s,)).fetchone()
                if old and t<=old["at"]:raise ValueError("stale or duplicate observation")
                failures=0 if healthy else min(10**9,(old["failures"] if old else 0)+1)
                last=old["recommended"] if old else None
                if failures>=threshold and (last is None or t-last>=cooldown):
                    last=t;events.append({"service":s,"at":t,"recommendation":"review_recovery","failures":failures})
                c.execute("INSERT INTO state VALUES(?,?,?,?) ON CONFLICT(service) DO UPDATE SET at=excluded.at,failures=excluded.failures,recommended=excluded.recommended",(s,t,failures,last))
            state=[dict(x) for x in c.execute("SELECT * FROM state ORDER BY service LIMIT 10001")]
            if len(state)>10000:raise ValueError("state limit")
        return {"recommendations":events,"state":state}
    finally:c.close()
