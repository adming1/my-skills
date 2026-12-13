#!/usr/bin/env python3
"""项目状态。init不覆盖已有文件（--force才覆盖）；validate结构异常返回非零。
用法: project_state.py init|show|validate <state.json> [项目名 题材] [--force]"""
import json,sys,os,datetime
cmd,path=sys.argv[1],sys.argv[2]; force="--force" in sys.argv
if cmd=="init":
    if os.path.exists(path) and not force:
        print(f"ERROR 已存在 {path}，拒绝覆盖（--force 强制）"); sys.exit(2)
    args=[x for x in sys.argv[3:] if x!="--force"]
    st={"project":args[0] if args else "","genre":args[1] if len(args)>1 else "","stage":"创意讨论","created":datetime.datetime.now().isoformat(timespec="seconds"),"updated":"","budget":{"planned_clips":0,"used_clips":0,"retake_reserve":0},"assets":[],"shots":[],"pending_review":[],"open_issues":[],"lessons":[]}
    json.dump(st,open(path,"w"),ensure_ascii=False,indent=2); print("INIT",path)
elif cmd=="show":
    try: st=json.load(open(path))
    except Exception as e: print("ERROR",e); sys.exit(1)
    print(st.get("project"),st.get("genre"),"阶段:",st.get("stage"),"镜头:",len(st.get("shots",[])),"待审核:",st.get("pending_review"),"未解决:",st.get("open_issues"))
    for s in st.get("shots",[]): print(" ",s.get("id"),s.get("status"),s.get("file",""))
elif cmd=="validate":
    try: st=json.load(open(path))
    except Exception as e: print("INVALID JSON解析失败",e); sys.exit(2)
    errs=[]
    if not isinstance(st,dict): errs.append("根不是对象")
    else:
        for k,t in [("project",str),("genre",str),("stage",str),("budget",dict),("assets",list),("shots",list),("pending_review",list),("open_issues",list)]:
            if k not in st: errs.append(f"缺失字段 {k}")
            elif not isinstance(st[k],t): errs.append(f"字段 {k} 类型应为{t.__name__}")
        if isinstance(st.get("budget"),dict):
            for k in ("planned_clips","used_clips"):
                if not isinstance(st["budget"].get(k),(int,float)): errs.append(f"budget.{k} 非数值")
        if isinstance(st.get("shots"),list):
            for i,s in enumerate(st["shots"]):
                if not isinstance(s,dict) or "id" not in s or "status" not in s: errs.append(f"shots[{i}] 缺id/status")
    if errs: print("INVALID",errs); sys.exit(2)
    print("VALID")
else:
    print("ERROR 未知命令",cmd); sys.exit(1)
