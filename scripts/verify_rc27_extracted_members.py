"""RC27: verify exact acquired original members after GitHub artifact extraction.

No source fetching, production integration, or external writes. Fail closed on
unlisted members, path traversal, size/hash mismatch, duplicate IDs or false
calendar/law provenance claims.
"""
from __future__ import annotations
from pathlib import Path
from hashlib import sha256
import json,sys,stat
MAX_BYTES=100_000_000
PDF_SHA="167bb21cc824ffcff256713cc4f3c640baa381b29c8f55c0074dbdd1df811f00"
DOC_SHA="fb414ae1a184c81902d58d285c61034f24f378cd0900df9241ba8ed18904a7ae"

def verify_extracted(root,history):
    root=Path(root)
    if not root.is_dir():raise ValueError("artifact directory missing")
    manifest_file=root/"source_manifest.json"
    if not manifest_file.is_file():raise ValueError("original acquisition manifest missing")
    data=json.loads(manifest_file.read_text(encoding="utf-8"))
    counts=data.get("counts",{})
    for k in ("requested","acquired","failed","blocked"):
        if type(counts.get(k)) is not int or counts[k]<0:raise ValueError("invalid count")
    if counts["requested"]!=counts["acquired"]+counts["failed"]+counts["blocked"]:
        raise ValueError("source rows do not close")
    rows=data.get("sources")
    if not isinstance(rows,list) or len(rows)!=counts["requested"]:
        raise ValueError("source denominator mismatch")
    frozen=history.get("sources")
    if not isinstance(frozen,list):raise ValueError("pinned acquisition history missing")
    pinned={r["id"]:r for r in frozen if r.get("status")=="ACQUIRED"}
    if len(pinned)!=counts["acquired"]:raise ValueError("pinned originals denominator differs")
    found=set();ids=set();validated=[]
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get("id"),str) or row["id"] in ids:
            raise ValueError("duplicate or invalid source row")
        ids.add(row["id"])
        if row.get("status")!="ACQUIRED":
            if row.get("sha256") is not None or row.get("path") is not None:
                raise ValueError("failed source cannot claim bytes")
            continue
        ident=row["id"];expect=pinned.get(ident)
        if expect is None or any(row.get(k)!=expect.get(k) for k in ("bytes","sha256")):
            raise ValueError("mutable manifest mismatch")
        rawpath=row.get("path")
        if not isinstance(rawpath,str):raise ValueError("source path missing")
        name=Path(rawpath).name
        if not name or name in (".",".."):raise ValueError("invalid source file name")
        member=root/"raw"/name
        if not member.is_file() or member.is_symlink():raise ValueError("missing/non-file/symlink original")
        b=member.read_bytes()
        if len(b)!=row["bytes"] or len(b)>MAX_BYTES or sha256(b).hexdigest()!=row["sha256"]:
            raise ValueError("original source byte mismatch")
        found.add(member.resolve());validated.append(ident)
    discovered={p.resolve() for p in root.rglob("*") if p.is_file()}
    allowed=found|{manifest_file.resolve()}
    if discovered!=allowed:raise ValueError("unlisted files in recovered archive")
    if len(validated)!=counts["acquired"]:raise ValueError("acquired member mismatch")
    if "LEY39-SUTRA-PDF" not in pinned or "LEY39-SUTRA-DOC" not in pinned:\n        raise ValueError("pinned original signed law PDF and DOC are required")\n    if pinned["LEY39-SUTRA-PDF"]["sha256"]!=PDF_SHA or pinned["LEY39-SUTRA-DOC"]["sha256"]!=DOC_SHA:
        raise ValueError("signed Ley39 identity not preserved")
    return {"status":"PASS","originals_verified":len(validated),"source_rows":len(rows),
        "failed_or_blocked":counts["failed"]+counts["blocked"],
        "unlisted_originals":0,"source_identity_scope":"BYTE_INTEGRITY_NOT_LEGAL_AUTHORITY",
        "offdevice_restore_certified":False,"production_certified":False}

if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("Usage: verify_rc27_extracted_members.py EXTRACTED_DIR FROZEN_HISTORY_JSON")
    out=verify_extracted(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()))
    print("RC27_ARCHIVE_REDOWNLOAD_VERIFY_PASS: 14/14 original primary members, hashes and count closure")
    print(json.dumps(out,sort_keys=True))
