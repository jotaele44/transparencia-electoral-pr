"""RC28 pinned Centinelas full CLI → isolated Hub candidate smoke test.

All records are synthetic. Source exporter repositories are immutable checkouts.
No upstream main, production, voter records, network source polling or public
notification. This tests *one* exact pinned integration surface, not deployment.
"""
from __future__ import annotations
from datetime import datetime,timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from jsonschema import Draft7Validator
import argparse,csv,json,os,subprocess,sys

PIN_CENT="3b80bb5e5bae3df1d1a358ffc250d42887132991"
PIN_HUB_BASE="048931c3ae1334ec16ad0d9a0b9ede4cb2958506"
PIN_HUB_CAND="217d80c3daae20427e8c0a94eacbe1e330c7f98b"
PIN_HELPERS="0f62e4bdde10b5ac82787a329d6f15481ab9c7f0"

def git_head(path):
    return subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()
def run_export(cmd,cwd,env):
    p=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True)
    return p
def main():
    a=argparse.ArgumentParser()
    for key in ("centinelas","hub_base","hub_candidate","helpers"):
        a.add_argument("--"+key,required=True)
    x=a.parse_args()
    c=Path(x.centinelas).resolve()
    hb=Path(x.hub_base).resolve()
    h=Path(x.hub_candidate).resolve()
    help=Path(x.helpers).resolve()
    for name,path,pin in [("Centinelas",c,PIN_CENT),("Hub base",hb,PIN_HUB_BASE),
                          ("Hub candidate",h,PIN_HUB_CAND),("helpers",help,PIN_HELPERS)]:
        if git_head(path)!=pin:raise AssertionError(name+" exact pinned SHA mismatch")
    loc=lambda q:json.loads((q/"schemas/federation_observation.schema.json").read_text())["properties"]["location"]
    base=Draft7Validator(loc(hb));cand=Draft7Validator(loc(h))
    now=datetime.now(timezone.utc).isoformat().replace("+00:00","Z")
    env=os.environ.copy()
    env["PYTHONPATH"]=str(help/"packages/prii_export_utils/src")+os.pathsep+env.get("PYTHONPATH","")
    with TemporaryDirectory(prefix="rc28-pinned-admin-contract-") as td:
        work=Path(td)
        ledger=work/"synthetic-ledger.jsonl"
        signal={"signal_id":"rc28-synthetic-001","matter_id":"rc28-synthetic-matter",
                "source_id":"rc28-synthetic-source","captured_at":now,"confidence_score":0,
                "is_synthetic":True,"signal_type":"electoral_source_publication",
                "title":"Synthetic CEE publication fixture","summary":"No real voter, no real misconduct finding",
                "agencies":["CEE"],"municipalities":["San Juan"],"signal_stage":"under_review",
                "beat":"electoral_process","evidence_tier":"T1","handoff_status":"not_handed_off"}
        ledger.write_text(json.dumps(signal)+"\n",encoding="utf-8")
        registry=work/"source-registry.csv"
        with registry.open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=["source_id","name","source_family","active","scrape_method"])
            writer.writeheader()
            writer.writerow({"source_id":signal["source_id"],"name":"Synthetic CEE","source_family":"official_electoral_source",
                             "active":"yes","scrape_method":"manual"})
        out=work/"export"
        args=[sys.executable,"scripts/federation_export.py","--ledger",str(ledger),
              "--sources",str(registry),"--out",str(out),"--mode","test"]
        p=run_export(args,c,env)
        if p.returncode!=0:raise AssertionError("Centinelas actual full exporter failed: "+p.stderr[-500:])
        manifest=json.loads((out/"manifest.json").read_text())
        counts={row["stream"]:row["record_count"] for row in manifest["files"]}
        if any(counts.get(k)!=1 for k in ("sources","observations","source_monitors")):
            raise AssertionError("real full exporter conservation failed: "+str(counts))
        observation=json.loads((out/"observations.jsonl").read_text().strip())
        location=observation.get("location")
        if location!={"municipality":"San Juan"}:
            raise AssertionError("raw administrative location not conserved")
        if not observation.get("synthetic") or "lat" in location or "lon" in location:
            raise AssertionError("synthetic marker missing or point fabricated")
        if not list(base.iter_errors(location)):
            raise AssertionError("old Hub schema unexpectedly accepts municipality-only location")
        if list(cand.iter_errors(location)):
            raise AssertionError("candidate Hub schema rejects full exporter output")
        for bad in ({"municipality":"San Juan","lat":18.4655},{"lat":18.4655},
                    {"municipality":""},{"lon":-66.1057},{}):
            if not list(cand.iter_errors(bad)):
                raise AssertionError("malformed administrative/point location accepted")
        sys.path.insert(0,str(h/"src"))
        from hub.validate import validate_package
        from hub.correlate import _municipality,_point
        if validate_package(out,validate_rows=True):raise AssertionError("candidate Hub full package rejected")
        if _municipality(observation)!="SAN JUAN" or _point(observation) is not None:
            raise AssertionError("Hub correlation fabricated geometry or lost municipality")
        source=out/"sources.jsonl"
        saved=source.read_bytes()
        source.write_bytes(saved+b'{"tampered":true}\n')
        if not validate_package(out,validate_rows=True):
            raise AssertionError("Hub failed to detect package corruption")
        source.write_bytes(saved)
        if validate_package(out,validate_rows=True):
            raise AssertionError("Hub failed package restore")
        prod=run_export([sys.executable,"scripts/federation_export.py","--ledger",str(ledger),
               "--sources",str(registry),"--out",str(work/"production-rejection"),"--mode","production"],c,env)
        if prod.returncode==0 or "synthetic rows are not allowed" not in prod.stderr+prod.stdout:
            raise AssertionError("production mode did not reject synthetic input")
        print("RC28_PINNED_FULL_EXPORTER_ADMIN_LOCATION_PASS: real Centinelas CLI, exact Hub dev schema, row conservation, corrupt-input rejection, package restore and production synthetic rejection")
        print("RC28_LIMIT: TEST_ONLY; no approved upstream production schema change, no voter data, no real federation rollback")

if __name__=="__main__":main()
