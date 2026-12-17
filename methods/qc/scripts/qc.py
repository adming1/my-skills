import hashlib, json, sys, pathlib
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def check(state_path):
    s=json.loads(pathlib.Path(state_path).read_text())
    f=s.get("approved_file"); 
    if not f or not pathlib.Path(f).exists(): return {"ok":False,"reason":"missing approved file"}
    h=sha(f)
    if s.get("sha256") and h!=s["sha256"]: return {"ok":False,"reason":"sha mismatch","expected":s["sha256"],"actual":h}
    if s.get("stage") in ("IDEA","DRAFT","REVIEW"): return {"ok":False,"reason":"not approved"}
    return {"ok":True,"sha256":h}
if __name__=="__main__":
    print(json.dumps(check(sys.argv[1]),ensure_ascii=False))
