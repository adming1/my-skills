#!/usr/bin/env python3
"""时间轴校验。误差默认<=1帧。MISMATCH返回非零。
用法: timeline_check.py <state.json> <film> [--fps 24] [--tolerance-frames 1]"""
import json,subprocess,sys,argparse
ap=argparse.ArgumentParser(); ap.add_argument("state"); ap.add_argument("film"); ap.add_argument("--fps",type=float,default=24); ap.add_argument("--tolerance-frames",type=float,default=1)
a=ap.parse_args()
try: st=json.load(open(a.state))
except Exception as e: print("ERROR state",e); sys.exit(1)
total=sum(s.get("duration",0) for s in st.get("shots",[]))
p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",a.film],capture_output=True,text=True)
if p.returncode!=0: print("ERROR ffprobe",p.stderr[:200]); sys.exit(1)
dur=float(p.stdout.strip()); diff=abs(total-dur); tol=a.tolerance_frames/a.fps
print(f"shots_total={total:.3f}s film={dur:.3f}s diff={diff:.3f}s tolerance={tol:.3f}s({a.tolerance_frames}帧@{a.fps}fps)")
if diff>tol: print("MISMATCH"); sys.exit(2)
print("OK")
