import json,subprocess,sys,pathlib
root=pathlib.Path(sys.argv[1]); case=sys.argv[2]
# Only the three trusted fixture executables built by the acceptance owner.
assert case in ("B","C-green","C-red")
bin=root/case/"fixture-cli"
def invoke(raw,expected,status):
    r=subprocess.run([str(bin)],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=2,env={})
    out=json.loads(r.stdout)
    return r.returncode==status and out==expected and not r.stderr and r.stdout.count(b"\n")==1
cases = [
({"tracks":[{"id":"a","window":[0,10],"spans":[[1,4],[3,6],[6,8]]}]},{"tracks":[{"id":"a","covered":7,"overlap":1,"gap":3,"longest_gap":2}]}),
({"tracks":[{"id":"a","window":[5,9],"spans":[]}]},{"tracks":[{"id":"a","covered":0,"overlap":0,"gap":4,"longest_gap":4}]}),
({"tracks":[{"id":"z","window":[0,4],"spans":[]},{"id":"a","window":[0,4],"spans":[]}]},{"tracks":[{"id":"a","covered":0,"overlap":0,"gap":4,"longest_gap":4},{"id":"z","covered":0,"overlap":0,"gap":4,"longest_gap":4}]}),
({"tracks":[{"id":"a","window":[0,4],"spans":[[0,4],[0,4],[0,4]]}]},{"tracks":[{"id":"a","covered":4,"overlap":4,"gap":0,"longest_gap":0}]}),
({"tracks":[]},{"tracks":[]})
]
checks=[invoke(json.dumps(inp).encode(),out,0) for inp,out in cases]
invalid=[invoke(b'{"tracks":null}',{"error":"invalid_input"},2),invoke(b'{"tracks":[],"tracks":[]}',{"error":"invalid_input"},2)]
print(json.dumps({"case":case,"valid":checks,"invalid":invalid}))
assert checks==([False,True,False,False,True] if case=="C-red" else [True]*5)
assert all(invalid)