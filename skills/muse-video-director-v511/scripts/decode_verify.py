#!/usr/bin/env python3
"""自动验收（技术检查）：ffmpeg退出码/解码错误/时间戳断层/采样率/声道/时长差/黑场/冻结/异常音量。
技术通过 != 人工观感通过，观感须人工连续观看确认。
用法: decode_verify.py <file> [--expect-black 起-止,...] 退出码0技术通过 2技术异常 1错误"""
import subprocess,sys,json,argparse,re
ap=argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--expect-black",default="")
a=ap.parse_args(); f=a.file
exp=[]
for part in filter(None,a.expect_black.split(",")):
    s,e=part.split("-"); exp.append((float(s),float(e)))
p=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",f],capture_output=True,text=True)
if p.returncode!=0: print("ERROR ffprobe exit",p.returncode); sys.exit(1)
d=json.loads(p.stdout); issues=[]
for s in d["streams"]: print(s["codec_type"],s["codec_name"],s.get("width"),s.get("height"),s.get("r_frame_rate"),s.get("sample_rate"),s.get("channels"))
print("duration",d["format"]["duration"],"size",d["format"]["size"])
aud=[s for s in d["streams"] if s["codec_type"]=="audio"]; vid=[s for s in d["streams"] if s["codec_type"]=="video"]
if aud:
    if int(aud[0].get("sample_rate",0))!=48000: issues.append("采样率!=48000")
    if int(aud[0].get("channels",0))!=2: issues.append("声道!=2")
    if vid and abs(float(vid[0].get("duration",0))-float(aud[0].get("duration",0)))>0.15: issues.append("音视频时长差>0.15s")
else: issues.append("无音轨")
if not vid:
    issues.append("无视频轨: 纯音频文件不得通过成片验收, 请用audio_check.py")
else:
    v=vid[0]
    if not v.get("width") or not v.get("height"): issues.append("视频分辨率无效")
    rfr=v.get("r_frame_rate","0/1")
    try:
        n,dn=rfr.split("/"); fps=float(n)/float(dn)
    except Exception: fps=0
    if fps<=0: issues.append("视频帧率无效")
    nb=v.get("nb_frames")
    if not nb or int(nb)<=0:
        p=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-count_packets","-show_entries","stream=nb_read_packets","-of","csv=p=0",f],capture_output=True,text=True)
        nb=p.stdout.strip()
    print(f"video_track {v.get('width')}x{v.get('height')} fps={fps} frames={nb}")
    if not nb or int(nb)<=0: issues.append("无可解码视频帧")

p=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","null","-"],capture_output=True,text=True)
errs=[l for l in p.stderr.splitlines() if l.strip()]
print(f"ffmpeg_decode_exit={p.returncode} decode_errors={len(errs)}")
if p.returncode!=0 or errs: issues.append(f"解码异常 exit={p.returncode} errors={len(errs)}")
# 音频时间戳断层: astats/aresample 检测 discontinuity via ffmpeg -v info
p=subprocess.run(["ffmpeg","-v","info","-i",f,"-map","0:a?","-af","aresample=async=1:first_pts=0","-f","null","-"],capture_output=True,text=True)
disc=[l for l in p.stderr.splitlines() if "discontinuity" in l.lower() or "timestamp" in l.lower() and "error" in l.lower()]
print("audio_timestamp_discontinuities:",len(disc))
if disc: issues.append(f"音频时间戳断层{len(disc)}处")

# 音频packet级时间戳检查 (ffprobe pts/dts/duration)
p=subprocess.run(["ffprobe","-v","error","-select_streams","a:0","-show_entries","packet=pts_time,dts_time,duration_time","-of","csv=p=0",f],capture_output=True,text=True)
packets=[]
for line in p.stdout.splitlines():
    parts=line.split(",")
    if len(parts)>=3:
        try: packets.append((float(parts[0]),float(parts[1]),float(parts[2])))
        except ValueError: pass
rate=int(aud[0].get("sample_rate",48000)) if aud else 48000
normal_dur=1024/rate  # AAC一帧1024采样; 其他编码近似
abnormal=[(round(s,6),round(d,6)) for s,_,d in packets if d>max(0.5,20*normal_dur)]
gaps=[]; overlaps=[]; backwards=[]
for (s1,_,d1),(s2,_,d2) in zip(packets,packets[1:]):
    delta=s2-(s1+d1)
    if s2<s1: backwards.append((round(s1,3),round(s2,3)))
    elif delta>0.1: gaps.append((round(s1+d1,3),round(s2,3),round(delta,3)))
    elif delta<-0.05: overlaps.append((round(s1,3),round(s2,3),round(delta,3)))
print(f"audio_packets={len(packets)} normal_packet_dur~{normal_dur:.4f}s abnormal_long_packets={abnormal}")
print(f"timestamp_gaps={gaps[:10]} overlaps={overlaps[:10]} backwards={backwards[:10]}")
if abnormal: issues.append(f"异常长音频包{len(abnormal)}个{abnormal}")
if gaps: issues.append(f"音频时间戳缺失区间{len(gaps)}处{gaps[:5]}")
if overlaps: issues.append(f"音频时间戳重叠{len(overlaps)}处")
if backwards: issues.append(f"音频时间戳倒退{len(backwards)}处")
p=subprocess.run(["ffmpeg","-v","info","-i",f,"-vf","blackdetect=d=0.5:pix_th=0.10,freezedetect=n=-60dB:d=2","-an","-f","null","-"],capture_output=True,text=True)
for l in p.stderr.splitlines():
    m=re.search(r"black_start:([\d.]+) black_end:([\d.]+)",l)
    if m:
        s,e=float(m.group(1)),float(m.group(2)); expected=any(s>=es-1 and e<=ee+1 for es,ee in exp)
        print(f"black {s}-{e} {'预期(系统界面/片尾)' if expected else '未声明黑场'}")
        if not expected and e-s>=0.5: issues.append(f"未声明黑场{s}-{e}")
    if "freeze_start" in l: print(l.strip()[:140],"(静帧:片尾字幕/定格属预期,其他须人工确认)")
p=subprocess.run(["ffmpeg","-v","info","-i",f,"-af","volumedetect","-f","null","-"],capture_output=True,text=True)
m=re.search(r"max_volume:\s*(-?[\d.]+) dB",p.stderr)
if m:
    print("max_volume_dB",m.group(1))
    if float(m.group(1))>-0.1: issues.append("异常音量接近削波")
print("TECHNICAL:", "FAIL "+str(issues) if issues else "PASS")
print("人工观感: 待人工连续观看确认（技术通过不等于观感通过）")
sys.exit(2 if issues else 0)
