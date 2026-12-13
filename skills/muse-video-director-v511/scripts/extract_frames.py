#!/usr/bin/env python3
"""抽帧+联系表。用法: extract_frames.py <video> <outdir> [frames=7] 退出码0/1"""
import subprocess,sys,os
v,out=sys.argv[1],sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 7
os.makedirs(out,exist_ok=True)
p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True)
if p.returncode!=0: print("ERROR ffprobe",p.stderr[:200]); sys.exit(1)
dur=float(p.stdout.strip())
for i in range(n):
    t=dur*(i+0.5)/n
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",v,"-frames:v","1",f"{out}/f{i:02d}.jpg","-y"],capture_output=True,text=True)
    if p.returncode!=0: print("ERROR ffmpeg",p.stderr[:200]); sys.exit(1)
cols=3; rows=(n+cols-1)//cols
p=subprocess.run(["ffmpeg","-v","error","-i",f"{out}/f%02d.jpg","-filter_complex",f"tile={cols}x{rows}","-frames:v","1",f"{out}/contact.jpg","-y"],capture_output=True,text=True)
if p.returncode!=0: print("ERROR tile",p.stderr[:200]); sys.exit(1)
print(f"OK {n} frames dur={dur:.2f}s -> {out}/contact.jpg")
