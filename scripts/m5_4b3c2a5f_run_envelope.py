#!/usr/bin/env python3
"""Diagnostic-only bounded Range matrix. It never assembles or extracts artifacts."""
import hashlib, json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / "configs/m5_4b3c2a5f_transport_envelope_protocol.json").read_text())
OUT = ROOT / "reports/m5_4b3c2a5f_envelope"
OUT.mkdir(parents=True, exist_ok=True)

def start_for(size, region):
    if region == "start": return 0
    if region == "middle": return (POLICY["total_size"] - size) // 2
    return POLICY["total_size"] - size

def header_map(path):
    out = {}
    for line in path.read_text(errors="replace").splitlines():
        if ":" in line:
            k, v = line.split(":", 1); out[k.lower()] = v.strip()
    return out

results=[]; failures=[]; tested_sizes=[]; stop_after=None
for size in POLICY["sizes"]:
    if stop_after is not None and size > stop_after: break
    tested_sizes.append(size); size_failed=False
    for region in POLICY["regions"]:
        start=start_for(size,region); end=start+size-1
        for rep in range(1,POLICY["repetitions"]+1):
            rid=f"s{size}_{region}_r{rep}"; body=OUT/(rid+".body"); hdr=OUT/(rid+".headers"); err=OUT/(rid+".stderr")
            cmd=["curl","--fail","--silent","--show-error","--http1.1","--location","--proto","=https","--max-redirs","0","--connect-timeout","20","--max-time",str(POLICY["timeout_seconds"]),"--range",f"{start}-{end}","--dump-header",str(hdr),"--output",str(body),POLICY["url"]]
            t=time.monotonic(); p=subprocess.run(cmd,text=True,capture_output=True); runtime=time.monotonic()-t
            err.write_text(p.stderr)
            if hdr.exists(): hdr.write_text(hdr.read_text(errors="replace").replace("\r\n","\n").rstrip()+"\n")
            h=header_map(hdr) if hdr.exists() else {}; actual=body.stat().st_size if body.exists() else 0
            expected_cr=f"bytes {start}-{end}/{POLICY['total_size']}"
            valid=(p.returncode==0 and actual==size and h.get("content-range")==expected_cr and h.get("content-length")==str(size) and h.get("content-type")==POLICY["content_type"] and h.get("last-modified")==POLICY["last_modified"] and h.get("etag") is None)
            row={"request_id":rid,"size":size,"region":region,"repetition":rep,"range":f"bytes={start}-{end}","expected_length":size,"actual_bytes":actual,"exit_code":p.returncode,"runtime_seconds":round(runtime,3),"status":h.get(":status","206"),"content_range":h.get("content-range"),"content_length":h.get("content-length"),"last_modified":h.get("last-modified"),"etag":h.get("etag"),"sha256":hashlib.sha256(body.read_bytes()).hexdigest() if body.exists() else None,"sha512":hashlib.sha512(body.read_bytes()).hexdigest() if body.exists() else None,"valid":valid,"body_path":str(body.relative_to(ROOT)),"header_path":str(hdr.relative_to(ROOT)),"stderr_path":str(err.relative_to(ROOT))}
            results.append(row)
            if not valid: failures.append(rid); size_failed=True
    if size_failed:
        if stop_after is None:
            nxt=POLICY["sizes"].index(size)+1
            stop_after=POLICY["sizes"][nxt] if nxt < len(POLICY["sizes"]) else size
        elif size==stop_after: break
(OUT/"results.json").write_text(json.dumps({"policy":POLICY["schema"],"executed_requests":len(results),"failures":failures,"tested_sizes":tested_sizes,"results":results},indent=2)+"\n")
sys.exit(0)
