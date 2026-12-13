#!/usr/bin/env python3
"""V5.1 全脚本测试：正常+故意失败，报告退出码与峰值内存。合成测试素材用ffmpeg本地生成，不耗生成额度。"""
import subprocess,os,sys,json,resource,tempfile,shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TD=tempfile.mkdtemp(prefix="v51test_")
def run(args):
    p=subprocess.run([sys.executable]+args,capture_output=True,text=True)
    peak=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024
    return p.returncode,(p.stdout+p.stderr).strip().splitlines()[-3:],round(peak,1)
def ff(args): subprocess.run(["ffmpeg","-v","error"]+args,check=True)
# 素材: 立体声左440右880 / 单声道 / 2秒视频(1秒黑1秒白,突变) 带48k立体声 / 静默视频
ff(["-f","lavfi","-i","sine=440:d=1","-f","lavfi","-i","sine=880:d=1","-filter_complex","[0][1]amerge=inputs=2","-ac","2","-ar","44100",f"{TD}/stereo.wav","-y"])
ff(["-f","lavfi","-i","sine=440:d=1","-ac","1","-ar","22050",f"{TD}/mono.wav","-y"])
ff(["-f","lavfi","-i","color=black:s=160x284:r=24:d=1","-f","lavfi","-i","color=white:s=160x284:r=24:d=1","-f","lavfi","-i","sine=440:d=2","-filter_complex","[0][1]concat=n=2:v=1:a=0[v]","-map","[v]","-map","2","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-ac","2","-shortest",f"{TD}/clip.mp4","-y"])
results=[]
def T(name,args,expect):
    code,out,peak=run(args); ok=(code==expect)
    results.append((name,expect,code,peak,"PASS" if ok else "FAIL",out))
    print(f"{name}: expect={expect} exit={code} peakMB={peak} {'PASS' if ok else 'FAIL'}")
# audio_normalize 立体声保右声道
T("audio_normalize stereo",[f"{ROOT}/scripts/audio_normalize.py",f"{TD}/stereo.wav",f"{TD}/stereo48.wav"],0)
# 验证左右不同: 分别测左右声道主频能量(用astats RMS, 左440右880经带通)
def chan_rms(f,ch,freq):
    p=subprocess.run(["ffmpeg","-v","info","-i",f,"-af",f"pan=mono|c0=c{ch},bandpass=f={freq}:w=100,astats=metadata=1","-f","null","-"],capture_output=True,text=True)
    import re; m=re.findall(r"RMS level dB: (-?[\d.]+|-inf)",p.stderr); return float(m[-1]) if m and m[-1]!="-inf" else -99
l440,r440,l880,r880=chan_rms(f"{TD}/stereo48.wav",0,440),chan_rms(f"{TD}/stereo48.wav",1,440),chan_rms(f"{TD}/stereo48.wav",0,880),chan_rms(f"{TD}/stereo48.wav",1,880)
ok=l440>r440+10 and r880>l880+10
print(f"左右声道验证 L440={l440} R440={r440} L880={l880} R880={r880} {'PASS 右声道未丢失' if ok else 'FAIL'}")
results.append(("stereo channels preserved",0,0 if ok else 1,0,"PASS" if ok else "FAIL",[]))
T("audio_normalize mono",[f"{ROOT}/scripts/audio_normalize.py",f"{TD}/mono.wav",f"{TD}/mono48.wav"],0)
T("audio_normalize missing file (故意失败)",[f"{ROOT}/scripts/audio_normalize.py",f"{TD}/nope.wav",f"{TD}/x.wav"],1)
T("qc quick",[f"{ROOT}/scripts/qc_report.py",f"{TD}/clip.mp4","--mode","quick"],2)  # 黑->白突变应报异常
T("qc full",[f"{ROOT}/scripts/qc_report.py",f"{TD}/clip.mp4","--mode","full"],2)
T("qc missing (故意失败)",[f"{ROOT}/scripts/qc_report.py",f"{TD}/nope.mp4"],1)
T("audio_check normal",[f"{ROOT}/scripts/audio_check.py",f"{TD}/clip.mp4"],0)
T("audio_check wrong rate file (故意失败)",[f"{ROOT}/scripts/audio_check.py",f"{TD}/stereo.wav"],2)
T("decode_verify expect-black declared",[f"{ROOT}/scripts/decode_verify.py",f"{TD}/clip.mp4","--expect-black","0-1"],0)
T("decode_verify undeclared black (故意失败)",[f"{ROOT}/scripts/decode_verify.py",f"{TD}/clip.mp4"],2)
# timeline
st={"project":"t","genre":"g","stage":"s","budget":{"planned_clips":1,"used_clips":0},"assets":[],"shots":[{"id":"S01","status":"x","duration":2.0}],"pending_review":[],"open_issues":[]}
json.dump(st,open(f"{TD}/state.json","w"))
T("timeline ok",[f"{ROOT}/scripts/timeline_check.py",f"{TD}/state.json",f"{TD}/clip.mp4"],0)
st["shots"][0]["duration"]=5.0; json.dump(st,open(f"{TD}/state_bad.json","w"))
T("timeline mismatch (故意失败)",[f"{ROOT}/scripts/timeline_check.py",f"{TD}/state_bad.json",f"{TD}/clip.mp4"],2)
T("project_state init",[f"{ROOT}/scripts/project_state.py","init",f"{TD}/new.json","测试","手绘口播"],0)
T("project_state init overwrite refuse (故意失败)",[f"{ROOT}/scripts/project_state.py","init",f"{TD}/new.json","覆盖","x"],2)
T("project_state validate ok",[f"{ROOT}/scripts/project_state.py","validate",f"{TD}/new.json"],0)
open(f"{TD}/broken.json","w").write('{"project":123}')
T("project_state validate broken (故意失败)",[f"{ROOT}/scripts/project_state.py","validate",f"{TD}/broken.json"],2)
T("case_search 转场",[f"{ROOT}/scripts/case_search.py","转场","--limit","3"],0)
T("case_search multi-tag",[f"{ROOT}/scripts/case_search.py","--tag","转场","--tag","卡点","--limit","3"],0)
T("case_search no hit (故意失败)",[f"{ROOT}/scripts/case_search.py","不存在的关键词xyz"],2)
T("extract_frames",[f"{ROOT}/scripts/extract_frames.py",f"{TD}/clip.mp4",f"{TD}/frames","7"],0)
T("extract_frames missing (故意失败)",[f"{ROOT}/scripts/extract_frames.py",f"{TD}/nope.mp4",f"{TD}/frames2"],1)
fails=[r for r in results if r[4]=="FAIL"]
print(f"TOTAL {len(results)} PASS {len(results)-len(fails)} FAIL {len(fails)}")
shutil.rmtree(TD)
sys.exit(1 if fails else 0)
