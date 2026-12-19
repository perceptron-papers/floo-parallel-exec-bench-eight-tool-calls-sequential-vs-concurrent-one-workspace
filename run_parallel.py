import concurrent.futures, json, os, subprocess, time
os.environ["PATH"] = os.path.expanduser("~/.local/bin") + ":" + os.environ["PATH"]
def floo(*a, check=True):
    r = subprocess.run(["floo","--json","--org","floo-org",*a], capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(f"{a} rc={r.returncode} {r.stdout} {r.stderr}")
    return r
TASK = r'''
import json, sys, time, hashlib, os
i=int(sys.argv[1]); t0=time.time()
time.sleep(2.0)  # stands in for an API/tool wait
h=hashlib.sha256(str(i).encode()).hexdigest()
for _ in range(20000): h=hashlib.sha256(h.encode()).hexdigest()
os.makedirs("/work/out",exist_ok=True)
open(f"/work/out/{i}.json","w").write(json.dumps({"i":i,"digest":h[:16]}))
print(json.dumps({"i":i,"inner_s":round(time.time()-t0,3)}))
'''
def one(sb,i):
    t0=time.perf_counter(); r=floo("sandboxes","exec",sb,"--","python3","-c",TASK,str(i))
    return {"i":i,"wall_s":round(time.perf_counter()-t0,3),"stdout":r.stdout.strip()[-200:]}
res={}
t0=time.perf_counter(); r=floo("sandboxes","create","--app","perceptron-comparisons-1219","--size","small","--keep-warm","0","--timeout","900")
d=json.loads(r.stdout); sb=d["data"]["id"] if "data" in d else d["id"]; res["create_s"]=round(time.perf_counter()-t0,3)
try:
    t0=time.perf_counter(); seq=[one(sb,i) for i in range(8)]; res["sequential_s"]=round(time.perf_counter()-t0,3); res["seq"]=seq
    floo("sandboxes","exec",sb,"--","python3","-c","import shutil; shutil.rmtree('/work/out',ignore_errors=True)")
    t0=time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(8) as ex: par=list(ex.map(lambda i: one(sb,i), range(8)))
    res["parallel_s"]=round(time.perf_counter()-t0,3); res["par"]=par
    r=floo("sandboxes","ls",sb,"/work/out"); res["ls_out"]=r.stdout.strip()
    r=floo("sandboxes","exec",sb,"--","python3","-c","import json,glob; print(json.dumps(sorted(json.load(open(f))['i'] for f in glob.glob('/work/out/*.json'))))")
    res["verify_out"]=r.stdout.strip()
finally:
    floo("sandboxes","terminate",sb,"--yes-i-know-this-destroys-data",check=False)
print(json.dumps(res,indent=2)); json.dump(res,open("results.json","w"),indent=2)
