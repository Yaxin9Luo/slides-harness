# 公司侧交接 · Slides 人类偏好校准

当前目标是验证 [方案 B](scheme-b.json) 用于 Harness 搜索时的排序与分数区间。保留训练侧原有 tiered。原始投票、作品、评审包、日志及密钥留在公司侧。按照数据授权范围回传汇总或匿名逐行结果。仓库为私有仓库，仍需遵守公司的数据导出要求。

## 先确认现有数据

在公司侧找到 generative-reward-agent 的 rl-rewards checkout 及以下本地目录。记录实际提交、数据版本和各 split 覆盖量。目录来自仓库文档，机器上的实际位置可能不同。

- research_notes/l3-overnight/manifests/elo10_manifest.json 与 research_notes/elo10-rl-alignment/alignment_results.json。核对哪个字段来自真实人类，哪个来自 Elo、模型或规则。单列不同来源。不要把模型强弱先验当投票。
- research_notes/l3-overnight/slides_bench、slides_stress_bench、slides_stress_holdout 下的 packets、runs、原始 HTML 和本地依赖。旧版 runs-v33-rc2 可能是 C10 的历史评审，不能直接充当 .37 同版本结果。
- 如果能找到 q38-run/anchors 旁的 user-ceiling-picks.json、registry 和对应的两份候选，优先报告这 20 对用户亲自盲选的高端比较。RL-G8 和 stress 单列。网站 FDB 是辅助数据，不能混作 Slides 人类偏好。

## 评分与验收

1. 参考基线为 5aeebf5，scorer 2026-11-10.37，Slides V3.3，27 静态项与 8 动态项。先匹配 artifact、brief、重复编号、投票方向与 split，避免将人类标签、作者、候选名或已知分数送给 Judge。
2. 优先按相同 Judge 回答比较四组，分别为旧规则 + tiered、旧规则 + B、修正采集 + tiered、修正采集 + B。B 使用 `--l3 v33 --scoring continuous_scalar --params-json @/absolute/path/to/scheme-b.json`。使用相同的有效样本集合对比并报告各组缺测。默认自动门控策略可能随计分模式改变。
3. 旧分可从原始 check/record.json 用 severity.score 在内存重算。仅有 reward.json 时检查是否能从 subscores 完整重放。新采集需要原始 HTML 或足够细的媒体、方框信息，原聚合 JSON 无法找回被丢弃的 SVG。若只有 L3，不填造 L1/L2，单独报设计与动态排序。不要改写旧 run。
4. 请分别给出整体、每个 split 和人类高端对的命中、平局、失败、覆盖、按题平均、分差与高质量分布。预测平局记半分，单列人类平局。先在相同作品内平均重复评分，再按投票比较，按 brief 做置信区间。报告优胜样本的 P10/P50/P90、达到 0.70/0.80/0.85 的比例、弱作品误入率和最大的逆序。相对获胜不等于绝对顶尖。高端对和独立 holdout 不参与调参。
5. 若允许，回传到 experiments/calibration/results/ 下的新目录。推荐 summary.md、scores.csv、pairs.csv。匿名 scores 字段为 artifact_id,brief_id,split,repeat,quality_group,variant,scorer,masked,tier,L2,static,motion,C,L3,R,skip_reason。匿名 pairs 字段为 brief_id,split,left_id,right_id,winner,label_source。两份表共用不可逆的匿名 ID。若只能返回汇总，则只交 summary.md。先确认共享范围，再向仓库提交。

## 本机已知对照

[pilot-replay.csv](pilot-replay.csv) 是两道自拟题的参数探索，saved 为已存判断，facts_only_counterfactual 为只替换个别采集字段的诊断。不是人类偏好校准结果。[tiered-30.json](tiered-30.json) 只供历史对照。需要复测的现象是全屏背景与主题 SVG 同框，以及数据图的单位格被计入重复卡片。
