#!/usr/bin/env python3
"""Response inspection only. Never writes files or executes submitted source."""
import hashlib,json,sys
LIMIT=65536
FILES={"L3-A":{"internal/ledger/sum.go"},"L3-B":{"internal/ledger/protocol.go","internal/ledger/analyze.go"},"L3-C":{"internal/ledger/analyze.go"}}
def pairs(items):
    out={}
    for k,v in items:
        if k in out: raise ValueError("duplicate key")
        out[k]=v
    return out
def bad_const(_): raise ValueError("non-JSON constant")
def inspect(case,raw):
    if case not in FILES: raise ValueError("unknown case")
    if not isinstance(raw,bytes) or not 1<=len(raw)<=LIMIT: raise ValueError("response size")
    root=json.loads(raw.decode("utf-8","strict"),object_pairs_hook=pairs,parse_constant=bad_const)
    if type(root) is not dict or set(root)!={"files"} or type(root["files"]) is not list or len(root["files"])!=len(FILES[case]): raise ValueError("response shape")
    got={}
    for f in root["files"]:
        if type(f) is not dict or set(f)!={"path","content"}: raise ValueError("file shape")
        p,src=f["path"],f["content"]
        if type(p) is not str or p not in FILES[case] or p in got: raise ValueError("path denied or duplicated")
        if type(src) is not str: raise ValueError("content type")
        code=src.encode("utf-8","strict")
        if not 1<=len(code)<=LIMIT or b"\x00" in code: raise ValueError("source size/contents")
        got[p]={"bytes":len(code),"sha256":hashlib.sha256(code).hexdigest()}
    if set(got)!=FILES[case]: raise ValueError("missing allowed file")
    return {"case":case,"response_sha256":hashlib.sha256(raw).hexdigest(),"format":"PASS","source_review":"REQUIRED","compile":"NOT_EXECUTED","functional":"NOT_EXECUTED","files":got}
def selftest():
    good=lambda p:{"path":p,"content":"package ledger\n"}
    make=lambda fs:json.dumps({"files":fs}).encode()
    positives=[("L3-A",make([good("internal/ledger/sum.go")])),("L3-B",make([good("internal/ledger/analyze.go"),good("internal/ledger/protocol.go")])),("L3-C",make([good("internal/ledger/analyze.go")]))]
    for k,raw in positives:
        r=inspect(k,raw); assert r["format"]=="PASS" and r["compile"]=="NOT_EXECUTED"
    path="internal/ledger/sum.go"
    bad=[b'{"files":[]}',b'{"files":[],"files":[]}',b'{"files":[{"path":"internal/ledger/sum.go","path":"x","content":"x"}]}',
         b'{}\n{}',b'\x60\x60\x60json\n{}\n\x60\x60\x60',make([good("../sum.go")]),make([good("/tmp/sum.go")]),make([good("internal/ledger/sum.go\\foo")]),
         make([good("go.mod")]),make([good(path),good(path)]),make([{"path":path,"content":"x","extra":1}]),make([{"path":path,"content":1}]),
         make([{"path":path,"content":""}]),make([{"path":path,"content":"\u0000"}]),b'{"files":[NaN]}',b'\xff',
         make([{"path":path,"content":"a"*LIMIT}]),b'{"files":[{"path":"internal/ledger/sum.go","content":"\\ud800"}]}']
    for raw in bad:
        try: inspect("L3-A",raw)
        except (ValueError,UnicodeError): pass
        else: raise AssertionError("invalid response accepted")
    for raw in [make([good("internal/ledger/analyze.go"),good("internal/ledger/analyze.go")]),make([good("internal/ledger/analyze.go")])]:
        try:inspect("L3-B",raw)
        except ValueError:pass
        else:raise AssertionError("B wrong path/count accepted")
    print(json.dumps({"response_shape_positive":len(positives),"response_shape_negative":len(bad)+2,"status":"PASS_SELFTEST_ONLY"}))
if __name__=="__main__":
    if sys.argv[1:]==["--selftest"]:selftest()
    elif len(sys.argv)==2:
        try: print(json.dumps(inspect(sys.argv[1],sys.stdin.buffer.read(LIMIT+1)),sort_keys=True))
        except (ValueError,UnicodeError) as exc:
            print(json.dumps({"format":"REJECT","reason":str(exc),"compile":"NOT_EXECUTED","functional":"NOT_EXECUTED"}));raise SystemExit(2)
    else:raise SystemExit("usage: inspect_response.py L3-A|L3-B|L3-C < response.json; or --selftest")
