#!/usr/bin/env python3
"""Deterministic contract checks over explicitly synthetic fixture records."""
import json, sys
from datetime import datetime
from pathlib import Path

def dt(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))
data=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else "fixtures/trucking-engine-e2e.synthetic.json").read_text())
assert data["synthetic"] is True
t0=dt(data["attempt"]["decision_time_t0"])
src={x["id"]:x for x in data["sources"]}
checks=[]
def check(name, condition):
    assert condition, "FAIL: "+name
    checks.append(name)

check("five authorized source classes", {x["class"] for x in data["sources"] if x["permission"]=="AUTHORIZED"} >= {"FMCSA","CARRIER","BROKER","LOAD","ECONOMIC"})
check("confirmed identity link is explicit", next(x for x in data["identity_links"] if x["id"]=="il1")["status"]=="CONFIRMED")
check("ambiguous identity remains unresolved", next(x for x in data["identity_links"] if x["id"]=="il2")["status"]=="AMBIGUOUS")
check("T0 predicate evidence is authorized", all(src[p["source"]]["permission"]=="AUTHORIZED" for p in data["predicates"] if p.get("source")))
check("future-effective fact cannot support T0", dt(data["future_only_fact"]["effective_at"])>t0)
check("missing predicate remains UNKNOWN", next(p for p in data["predicates"] if p["name"]=="insurance")["result"]=="UNKNOWN")
check("proprietary rule remains UNKNOWN", next(p for p in data["predicates"] if p["name"]=="broker_rule")["result"]=="UNKNOWN")
check("stale predicate remains UNKNOWN", data["stale_predicate"]["result"]=="UNKNOWN" and data["stale_predicate"]["evidence_age_days"]>data["stale_predicate"]["freshness_days"])
check("duplicate gate delivery deduplicates", len({g["dedupe_key"] for g in data["gate_events"]})==1)
check("observed gate reason is not inferred", data["gate_events"][0]["reason"] is None)
check("late evidence is append-only after T0", all(dt(r["at"])>t0 for r in data["resolutions"]))
check("late confirm and contradiction remain distinct", {r["relation"] for r in data["resolutions"]}=={"CONFIRMS_T0","CONTRADICTS_T0"})
check("load unavailable is not assumed", data["unavailable_load"]["status"]=="NOT_OBSERVED")
check("exact offered load links to attempt", data["load_offer"]["attempt"]==data["attempt"]["id"] and dt(data["load_offer"]["available_at"])<=t0)
check("load lifecycle records booking and delivery", {e["event"] for e in data["load_events"]} >= {"BOOKED","DELIVERED"})
realized=sum(e["amount"] for e in data["economics"] if e["kind"]=="REALIZED")
check("only realized amounts enter realized total", realized==5000 and all(e["kind"]!="REALIZED" for e in data["economics"] if e["id"] in {"e2","e3"}))
check("economic records retain source provenance", all(e["source"] in src for e in data["economics"]))
keys=[(x["category"],x["transaction_id"]) for x in data["duplicate_costs"]]
check("duplicate cost transaction is detectable", len(keys)!=len(set(keys)))
check("unauthorized source cannot support predicates", src["no"]["permission"]=="UNAUTHORIZED" and all(p.get("source")!="no" for p in data["predicates"]))
print(f"PASS: {len(checks)} synthetic contract checks")
for name in checks: print(" - "+name)
