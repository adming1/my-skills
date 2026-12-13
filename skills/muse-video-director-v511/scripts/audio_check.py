#!/usr/bin/env python3
"""音频校验：退出码/解码错误/采样率/声道/时长差/逐秒音量/静默段分类。
预期静默可用 --expect-silence 起-止,起-止 声明；未声明的长静默报意外断层。
用法: audio_check.py <file> [--expect-rate 48000] [--expect-silence 65-75,89-96]
退出码 0正常 2异常 1错误"""
import subprocess,sys,json,re,argparse
ap=argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--expect-rate",type=int,default=48000); ap.add_argument("--expect-silence",default="")
a=ap.parse_args(); f=a.file
exp=[]
for part in filter(None,a.expect_silence.split(",")):
    s,e=part.split("-"); exp.append((float(s),float(e)))
p=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",f],capture_output=True,text=True)
if p.returncode!=0: print("ERROR ffprobe exit",p.returncode,p.stderr[:200]); sys.exit(1)
d=json.loads(p.stdout); issues=[]
aud=[s for s in d["streams"] if s["codec_type"]=="audio"]; vid=[s for s in d["streams"] if s["codec_type"]=="video"]
if not aud: issues.append("无音轨")
for s in aud:
    print(f"audio codec={s['codec_name']} rate={s.get('sample_rate')} ch={s.get('channels')} dur={s.get('duration')}")
    if int(s.get("sample_rate",0))!=a.expect_rate: issues.append(f"采样率{s.get('sample_rate')}!={a.expect_rate}")
    if int(s.get("channels",0))!=2: issues.append(f"声道{s.get('channels')}!=2")
if vid and aud:
    vd=float(vid[0].get("duration") or d["format"]["duration"]); ad=float(aud[0].get("duration") or 0)
    print(f"video_dur={vd:.3f} audio_dur={ad:.3f} diff={abs(vd-ad):.3f}")
    if abs(vd-ad)>0.15: issues.append("音视频时长差>0.15s")
p=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","null","-"],capture_output=True,text=True)
errs=[l for l in p.stderr.splitlines() if l.strip()]
print(f"ffmpeg_decode_exit={p.returncode} decode_errors={len(errs)}")
if p.returncode!=0: issues.append(f"ffmpeg解码退出码{p.returncode}")
if errs: issues.append(f"解码错误{len(errs)}条: {errs[0][:120]}")
dur=float(d["format"]["duration"]); vols=[]
for sec in range(int(dur)):
    p=subprocess.run(["ffmpeg","-v","info","-ss",str(sec),"-t","1","-i",f,"-af","volumedetect","-f","null","-"],capture_output=True,text=True)
    m=re.search(r"mean_volume:\s*(-?[\d.]+) dB",p.stderr); vols.append(float(m.group(1)) if m else -99)
print("per_second_mean_volume_dB:",vols)
# 长静默段(>=3秒, <-50dB)分类
silent=[i for i,v in enumerate(vols) if v<-50]; runs=[]
for i in silent:
    if runs and i==runs[-1][1]+1: runs[-1][1]=i
    else: runs.append([i,i])
for s,e in runs:
    if e-s+1>=3:
        expected=any(s>=es-1 and e<=ee for es,ee in exp)
        print(f"silence_run {s}-{e+1}s {'预期静默' if expected else '意外音频断层?'}")
        if not expected: issues.append(f"未声明长静默 {s}-{e+1}s")
loud=[i for i,v in enumerate(vols) if v>-6]
if loud: issues.append(f"异常高音量秒 {loud}")
print("speech_like_seconds:",[i for i,v in enumerate(vols) if v>-35])
if issues: print("ISSUES:",issues); sys.exit(2)
print("AUDIO OK")
