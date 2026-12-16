# 公司侧交接 · Slides 人类偏好校准

当前目标是验证 [方案 B](scheme-b.json) 用于 Harness 搜索时的排序与分数区间。保留训练侧原有 tiered。原始投票、作品、评审包、日志及密钥留在公司侧。按照数据授权范围回传汇总或匿名逐行结果。仓库为私有仓库，仍需遵守公司的数据导出要求。

## 先确认现有数据

在公司侧找到 generative-reward-agent 的 rl-rewards checkout 及以下本地目录。记录实际提交、数据版本和各 split 覆盖量。目录来自仓库文档，机器上的实际位置可能不同。

- research_notes/l3-overnight/manifests/elo10_manifest.json 与 research_notes/elo10-rl-alignment/alignment_results.json。核对哪个字段来自真实人类，哪个来自 Elo、模型或规则。单列不同来源。不要把模型强弱先验当投票。
- research_notes/l3-overnight/slides_bench、slides_stress_bench、slides_stress_holdout 下的 packets、runs、原始 HTML 和本地依赖。旧版 runs-v33-rc2 可能是 C10 的历史评审，不能直接充当 .37 同版本结果。
- 如果能找到 q38-run/anchors 旁的 user-ceiling-picks.json、registry 和对应的两份候选，优先报告这 20 对用户亲自盲选的高端比较。RL-G8 和 stress 单列。网站 FDB 是辅助数据，不能混作 Slides 人类偏好。

## 在公司侧重放

[采集补丁](slides-eval-b.patch) 适用于 generative-reward-agent 的 `5aeebf5d4056bc9c39ddef66ff3db0ca4ff28298`。使用该提交的独立干净 worktree，按该仓库的说明启动 Python 和 Chromium 环境。以下命令从 slides-harness 根目录执行，`G` 指向该 worktree。补丁只需应用一次，默认 RL 路径保留原来的行为。

```bash
set -e
C="$PWD/experiments/calibration"
: "${G:?Set G to the isolated reward worktree}"
git -C "$G" apply --check "$C/slides-eval-b.patch"
git -C "$G" apply "$C/slides-eval-b.patch"
export PYTHONPATH="$G/scripts:$G${PYTHONPATH:+:$PYTHONPATH}"
python3 -m unittest discover -s "$G/tests" -p 'test_slides_eval_b.py' -v
```

对每条完整的 V3.3 记录执行以下命令。四个变量分别是同一作品的 check/record.json、含 index.html 的原始目录、原始 1920x1080 PNG 目录和原始 layout.json。先核对布局及翻页方式，保留 build 步数。只在隔离评测环境打开获准使用的 HTML。

```bash
python3 "$C/replay.py" "$RECORD" "$DECK" "$STILLS" "$LAYOUT"
```

[脚本](replay.py) 在本机重采静态事实，固定原始 PNG、Judge 回答、动效事实、L1 与 L2。无模型调用。每行含旧分层和连续 B 两列。用 saved 与 slides-eval-b-v1 比较四组，recaptured_default 供测量采集漂移。若默认 DOM 卡住，该行缺失并在 stderr 提示。recovered_fade 表示触发过一次透明度切页恢复。缺测与漂移需单报。若已知版本不一致、记录缺失或只有 L3，另列覆盖，勿补零。

需要端到端新评审时，复制有效的本地 judges 配置，保持原有后端设置，在 v33 下添加 `"capture_profile": "slides-eval-b-v1"`。若原配置回退到 v31，先完整复制该段到 v33。用原始 HTML 重新运行，核对结果的 `visual.v33.capture_profile`。旧评审包不能直接启用新采集。该路径可能产生额外 API 费用，也可能改变动效证据和 Judge 回答，单独报告。

## 评分与验收

1. 参考基线为 5aeebf5，scorer 2026-11-10.37，Slides V3.3，27 静态项与 8 动态项。先匹配 artifact、brief、重复编号、投票方向与 split，避免将人类标签、作者、候选名或已知分数送给 Judge。
2. 优先按相同 Judge 回答比较四组，分别为旧规则 + tiered、旧规则 + B、修正采集 + tiered、修正采集 + B。B 使用 `--l3 v33 --scoring continuous_scalar --params-json @/absolute/path/to/scheme-b.json`。使用相同的有效样本集合对比并报告各组缺测。默认自动门控策略可能随计分模式改变。
3. 旧分可从原始 check/record.json 用 severity.score 在内存重算。仅有 reward.json 时检查是否能从 subscores 完整重放。新采集需要原始 HTML 或足够细的媒体、方框信息，原聚合 JSON 无法找回被丢弃的 SVG。若只有 L3，不填造 L1/L2，单独报设计与动态排序。不要改写旧 run。
4. 请分别给出整体、每个 split 和人类高端对的命中、平局、失败、覆盖、按题平均、分差与高质量分布。预测平局记半分，单列人类平局。先在相同作品内平均重复评分，再按投票比较，按 brief 做置信区间。报告优胜样本的 P10/P50/P90、达到 0.70/0.80/0.85 的比例、弱作品误入率和最大的逆序。相对获胜不等于绝对顶尖。高端对和独立 holdout 不参与调参。
5. 若允许，回传到 experiments/calibration/results/ 下的新目录。推荐 summary.md、scores.csv、pairs.csv。匿名 scores 字段为 artifact_id,brief_id,split,repeat,quality_group,variant,scorer,masked,tier,L2,static,motion,C,L3,R,skip_reason。匿名 pairs 字段为 brief_id,split,left_id,right_id,winner,label_source。两份表共用不可逆的匿名 ID。若只能返回汇总，则只交 summary.md。先确认共享范围，再向仓库提交。

## 本机已知对照

[pilot-replay.csv](pilot-replay.csv) 是两道自拟题的参数探索，saved 为已存判断，facts_only_counterfactual 为只替换个别采集字段的诊断。不是人类偏好校准结果。[tiered-30.json](tiered-30.json) 只供历史对照。需要复测的现象是全屏背景与主题 SVG 同框，以及数据图的单位格被计入重复卡片。

### 修复后实测

[静态重采结果](pilot-recapture.csv) 使用上述补丁和脚本，2026-12-16。六套中有五套完整 V3.3 记录。四页键盘翻页，无额外 build。Sonnet B 在 T1 停止，缺少完整 L3。

| 成片 | 原始分层 | 仅改为 B | 修复采集 + B |
| --- | ---: | ---: | ---: |
| Opus A 夜间传粉 | 0.879 | 0.585 | 0.729 |
| Haiku A 夜间传粉 | 0.862 | 0.331 | 0.331 |
| Opus B 雨洪 | 0.822 | 0.487 | 0.513 |
| Haiku B 雨洪 | 0.818 | 0.200 | 0.200 |
| Sonnet A 夜间传粉 | 0.792 | 0.203 | 0.203 |

- Opus A 原有全屏背景吞掉同框 SVG。现在保留各外层 SVG，再走原有像素与图形验证。方案 B 静态分 0.399 → 0.686。
- Opus B 的数据阵列含 80 个空白小色块。修复后等尺寸框计数 89 → 9，静态分 0.256 → 0.307。0.513 的总分仍值得检查。不要依此样本继续调高分。
- Haiku B 默认 DOM 重采未能区分页，已省略该对照行。修复后仅此例触发透明度切页恢复。另四套默认重采的总分均复现已存结果。
- 两组 Opus 和 Haiku 的原始分层总分已同向，分差从 0.016、0.004 扩大到 0.398、0.312。两题都参与过诊断，不能据此估计独立人类一致率或高端命中率。

## 公司侧回传结果

- [2026-12-16 `.37` 人类偏好校准与方案 B 验证报告](results/2026-12-16-v37-scheme-b/summary.md)
- [匿名逐行评分表 (`scores.csv`)](results/2026-12-16-v37-scheme-b/scores.csv) · [匿名盲投对表 (`pairs.csv`)](results/2026-12-16-v37-scheme-b/pairs.csv) · [运行与版本元数据 (`run_meta.json`)](results/2026-12-16-v37-scheme-b/run_meta.json)
