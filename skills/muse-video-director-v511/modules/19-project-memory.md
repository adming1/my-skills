# 19 项目持久化与跨会话恢复
- 每项目 project-state.json（模板 templates/project-state.json）：项目名/题材/阶段/镜头表（状态/选段/文件）/资产/预算/待审核项/未解决问题。
- 进度台账 Markdown 与 state 同步；台账落后时以审核记录为准并及时更新。
- 跨会话恢复：先读 state + 台账 + 最近审核结论，再继续；不靠聊天记忆硬记。
- 脚本：scripts/project_state.py（init/show/update/validate）。
- 原始文件、审核素材、旧版本保留不覆盖；状态变更留时间戳。
