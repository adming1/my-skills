#!/usr/bin/env python3
"""V5.1.1回归: V1.0异常长音频包检出 / 纯WAV不得通过成片验收 / 正常成片通过。"""
import subprocess,sys,os,tempfile
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V10=os.path.expanduser("~/workspace/xiaolu-studio-v2.1/projects/最后一次系统更新/preview/全片V1.0无字幕预览.mp4")
def run(args):
    p=subprocess.run([sys.executable]+args,capture_output=True,text=True)
    return p.returncode,p.stdout+p.stderr
fails=0
code,out=run([f"{ROOT}/scripts/decode_verify.py",V10,"--expect-black","64-76,88-97"])
ok=code==2 and "异常长音频包4个" in out and "25.00226" in out and "65.109875" in out
print("V1.0 packet anomaly:",code,"PASS" if ok else "FAIL"); fails+=not ok
for line in out.splitlines():
    if "abnormal_long" in line or "timestamp_gaps" in line: print(" ",line)
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=440:d=2","-ac","2","-ar","48000",f"{td}/pure.wav","-y"],check=True)
    code,out=run([f"{ROOT}/scripts/decode_verify.py",f"{td}/pure.wav"])
    ok=code==2 and "无视频轨" in out
    print("pure WAV rejected:",code,"PASS" if ok else "FAIL"); fails+=not ok
    subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=white:s=160x284:r=24:d=2","-f","lavfi","-i","sine=440:d=2","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2","-shortest",f"{td}/ok.mp4","-y"],check=True)
    code,out=run([f"{ROOT}/scripts/decode_verify.py",f"{td}/ok.mp4"])
    ok=code==0 and "TECHNICAL: PASS" in out
    print("normal film pass:",code,"PASS" if ok else "FAIL"); fails+=not ok
print("REGRESSION", "ALL PASS" if not fails else f"{fails} FAIL")
sys.exit(1 if fails else 0)
