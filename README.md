# Slides Harness

目标是让官方 Qwen3.8-27B 在原生 Claude Code 中，用可移除的 Skill 和 system prompt 提升 HTML Slides 的现有 RL/eval reward。先在订阅模型上搜索，再用官方目标模型验证迁移和内化。

**[Q14 · 公司侧 Test 50 运行说明](harness/q14/TEST50.md)** · 锁定标签 `q14-search06`。从[独立运行包](harness/q14/)开始，先执行 `python3 harness/q14/prepare.py` 校验。Q14 为冻结评测候选。

## 本轮进展

**[Q13 · 可复现运行包与公司侧使用说明](harness/q13/README.md)** · 固定标签 `q13-dev01`。Dev 四题平均 0.3103，交付 3/4。供公司侧 Test 50 复核，暂未晋级正式版。

**[公司侧 Agent 交接与人类偏好校准](experiments/calibration/README.md)** · [方案 B 参数](experiments/calibration/scheme-b.json) · [校准回传报告](experiments/calibration/results/2026-12-16-v37-scheme-b/summary.md)

- [首轮基线报告](experiments/pilot01/README.md) · [本地可视化](experiments/pilot01/review/index.html) · [生成与评审复现](experiments/pilot01/REPLAY.md)
- [设计方案、多路径搜索和选择规则](DESIGN.md)

## Meta Agent 的视觉参考

[八站逐帧图册](experiments/references/index.html) · [图文分析与候选假设](experiments/references/expert-driven.md) · [八站缩略图](experiments/references/golden/overview.jpg)

进入新的上下文后先核对当前实验和路径。形成独立 B 路时只读取冻结的原始轨迹和任务反馈。A 路完成盲读后，按题目难点选择一组人类参考，用原图核对视觉关系，记录“哪一帧、观众看向哪里、下一步看懂了什么”。每次测试一个可以在成片中看见的改变。

下载到本地后，用浏览器打开上述 HTML 文件即可，无需服务。图册、评分细则、测试题和分析报告只给 Meta Agent 使用。执行模型只收到该实验允许的输入。
