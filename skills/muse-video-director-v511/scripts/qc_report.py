#!/usr/bin/env python3
"""逐帧质检（流式）。quick=每秒4帧；full=全部原始帧。
用法: qc_report.py <video> [--mode quick|full] [--threshold 18]
输出实际读取帧数、检测帧数、异常帧编号及时间。退出码:0正常 2异常帧存在 1错误"""
import subprocess,sys,argparse
import numpy as np
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--mode",choices=["quick","full"],default="quick"); ap.add_argument("--threshold",type=float,default=18)
    a=ap.parse_args()
    probe=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate,nb_frames,width,height","-of","csv=p=0",a.video],capture_output=True,text=True)
    if probe.returncode!=0: print("ERROR ffprobe",probe.stderr[:200]); sys.exit(1)
    w,h,rate,nb=probe.stdout.strip().split(",")[:4]
    num,den=rate.split("/"); fps=float(num)/float(den)
    vf="fps=4,scale=160:-1" if a.mode=="quick" else "scale=160:-1"
    # 先取缩放后尺寸
    p=subprocess.run(["ffmpeg","-v","error","-i",a.video,"-vf",vf,"-frames:v","1","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True)
    # 用ffprobe算缩放高
    sw=160; sh=int(round(int(h)*160/int(w)/2)*2)
    cmd=["ffmpeg","-v","error","-i",a.video,"-vf",vf,"-f","rawvideo","-pix_fmt","gray","-"]
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    frame_size=sw*sh; prev=None; read=0; checked=0; anomalies=[]
    eff_fps=4.0 if a.mode=="quick" else fps
    while True:
        buf=proc.stdout.read(frame_size)
        if len(buf)<frame_size: break
        read+=1
        arr=np.frombuffer(buf,dtype=np.uint8).astype(float)
        if prev is not None:
            checked+=1; d=np.abs(arr-prev).mean()
            if d>a.threshold: anomalies.append((read-1,round((read-1)/eff_fps,3),round(float(d),1)))
        prev=arr
    proc.wait()
    if proc.returncode!=0: print("ERROR ffmpeg exit",proc.returncode); sys.exit(1)
    print(f"mode={a.mode} source_fps={fps} declared_frames={nb} read_frames={read} checked_frames={checked}")
    print(f"anomalies(frame_index,time_sec,diff)={anomalies}")
    print("提示仅供人工复查：灰度差突变可能是转场/闪光，缓慢漂移可能无提示，无人脸识别")
    sys.exit(2 if anomalies else 0)
if __name__=="__main__": main()
