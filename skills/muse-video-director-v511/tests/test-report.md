# V5.1 测试报告 2026-12-13
运行: python3 tests/run_tests.py (合成素材ffmpeg本地生成,零生成额度)
结果: 22项全PASS,含10项故意失败(缺文件/错采样率/未声明黑场/时间轴mismatch/覆盖拒绝/坏JSON/无检索命中/突变帧)。
左右声道验证: 左440Hz右880Hz立体声统一后 L440=-21.6 R440=-64.6 L880=-64.7 R880=-21.3 dB,右声道未丢失。
qc full实测 shot14.mp4: read_frames=240 checked=239 anomalies=[] exit0; quick每秒4帧。
峰值内存: 子进程峰值约68MB(ru_maxrss)。
退出码约定: 0正常 2检出异常/校验失败 1执行错误。
尚未支持: 人脸识别一致性判定、音频内容转写(对白文字核对靠人工听)、Seed/严格首尾帧/模型选择(接口无)、缓慢漂移自动判定。

## V5.1.1 回归 (tests/regression_v511.py)
- V1.0 packet级检出异常长音频包4个: (25.00226,4.99774)(32.988927,5.011073)(46.113156,5.986844)(65.109875,15.998125), exit2 PASS
- 纯WAV成片验收拒绝(无视频轨) exit2 PASS; 正常成片 exit0 PASS
- 原22项测试重跑全PASS。案例索引207条 github_file/x_url各205/205补齐, SELF未知。
- 版本冲突: V5.0/V5.1移至~/workspace/archive/video-director-versions/归档, custom-skills只留v511, skill_search只命中最新版; 旧ZIP备份保留。
