#!/usr/bin/env python3
"""案例检索：中文关键词+多标签组合(AND)。用法: case_search.py [关键词...] [--tag 标签]... [--limit N]"""
import json,sys,os,argparse
ap=argparse.ArgumentParser(); ap.add_argument("keywords",nargs="*"); ap.add_argument("--tag",action="append",default=[]); ap.add_argument("--limit",type=int,default=20)
a=ap.parse_args()
idx=json.load(open(os.path.join(os.path.dirname(__file__),"..","references","case-index.json")))
hits=[]
for c in idx["cases"]:
    text=" ".join([c.get("title",""),c.get("technique",""),c.get("category",""),c.get("author","")]+c.get("tags",[]))
    if a.keywords and not all(k in text for k in a.keywords): continue
    if a.tag and not all(any(t in tag for tag in c.get("tags",[])) or t in c.get("category","") for t in a.tag): continue
    hits.append(c)
for c in hits[:a.limit]:
    print(c["id"],c.get("title") or c.get("technique"),"|",c.get("category",""),"|",",".join(c.get("tags",[])),"|",c.get("author",""),"|",c.get('github_file') or c.get('source',''))
print(f"{len(hits)} hits (showing {min(len(hits),a.limit)})")
sys.exit(0 if hits else 2)
