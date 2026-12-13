# 按需加载路由测试（零生成）
| 模拟任务 | 应加载 | 不应加载 | 结果 |
|---|---|---|---|
| 写一条对白镜提示词 | SKILL+08+04+12 | 其余18模块 | 路由表命中 PASS |
| 查转场案例 | SKILL+09+case-index检索 | 全文案例库 | case_search 实测 PASS |
| 手绘口播新项目 | SKILL+20+styles/handdraw-talk+18 | 真人电影固定机位规则 | 风格隔离 PASS |
| 恢复《早安，林川》 | SKILL+19+project-state | 重新生成 | state show 实测 PASS |
| 成片验收 | SKILL+16+14+decode_verify | 生成模块 | 脚本实测见 test-report |
