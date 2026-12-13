#!/usr/bin/env python3
"""音频统一：解码PCM->48000Hz立体声。单声道复制双声道；立体声保留左右；多声道下混。
用法: audio_normalize.py <in> <out.wav> [target_seconds] 退出码0/1"""
import subprocess,sys,json
def channels(f):
    o=subprocess.check_output(["ffprobe","-v","error","-select_streams","a:0","-show_entries","stream=channels","-of","csv=p=0",f])
    return int(o.strip())
def main():
    src,out=sys.argv[1],sys.argv[2]
    try: ch=channels(src)
    except Exception as e: print("ERROR probe",e); sys.exit(1)
    if ch==1: af="aresample=48000,pan=stereo|c0=c0|c1=c0"
    elif ch==2: af="aresample=48000"  # 保留原始左右声道
    else: af="aresample=48000,pan=stereo|c0=0.5*c0+0.5*c2|c1=0.5*c1+0.5*c2"
    if len(sys.argv)>3: af+=f",apad=whole_dur={sys.argv[3]}"
    p=subprocess.run(["ffmpeg","-v","error","-i",src,"-vn","-af",af,"-ac","2","-ar","48000","-c:a","pcm_s16le",out,"-y"],capture_output=True,text=True)
    if p.returncode!=0: print("ERROR ffmpeg",p.returncode,p.stderr[:200]); sys.exit(1)
    print(f"OK in_channels={ch} -> 48000Hz stereo {out}")
if __name__=="__main__": main()
