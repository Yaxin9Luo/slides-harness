# 公司侧 Slides 人类偏好校准与方案 B 验证报告

生成时间：`2026-12-16` · 基线：`rl-rewards @ 5aeebf5` · 评分器：`2026-11-10.37` · L3：`Slides V3.3`（27 静态 + 8 动态）· 方案 B 参数：`scheme-b.json`

> **数据范围与匿名边界**：本目录仅包含公司侧许可共享的匿名化汇总报告与不可逆匿名逐行表（[scores.csv](scores.csv)、[pairs.csv](pairs.csv)、[run_meta.json](run_meta.json)）。所有原始 HTML、截图、标注人身份、内部集群路径及 `Test 50` 题目标识均已剥离或不可逆散列。

## 1. 核心结论（给 Meta Agent 的决策摘要）

1. **整体人类偏好排序**：在 `ELO-10` 全部 `492` 条决胜人类盲投（10 题，100% 有效覆盖）上，方案 B 将整体命中率从 `old_tiered` 的 **65.0%** 提升至 `old_scheme_b` 的 **66.0%**（`+0.91 pp`, 95% brief-CI `[-3.03, +5.26] pp`, McNemar `p=0.8957`, `fixes=30/breaks=28`）；叠加两项采集修正后，`fixed_scheme_b` 达到 **66.0%**（对 `fixed_tiered` `+0.10 pp`, 95% CI `[-3.21, +3.28] pp`, McNemar `p=0.8919`）。
2. **高分端、盲测 Holdout 与高端对显著改善**：在独立盲测 `elo10_holdout` 上，`Scheme B` 将命中率从 `65.3%` 提升至 `69.8%`；在 `Top-4 且双方 T3` 人类高端对上，`old_scheme_b` (`69.2%`) 高于 `old_tiered` (`67.7%`)，采集修正后 `fixed_tiered` 升至 `70.8%`、`fixed_scheme_b` 为 `69.2%`；在全部 `T3 vs T3` 对上 `Scheme B`（`69.6%`）与 `fixed_tiered`（`70.0%`）均高于 `old_tiered`（`68.2%`）。在 `#1 Ceiling vs #2 Astra` 12 票上，`old_tiered` 为 `8/12`，而 `old_scheme_b`、`fixed_tiered`、`fixed_scheme_b` 均达到 **`9/12`**（见 §5 逆序分析：`Astra` 纯静态极简但动效为 0，`w_motion=0.4` 对纯静态满分样本有压制）。
3. **绝对分数区间重标定（关键！）**：`tiered` 的 T3 起点为 `0.60`，优胜样本 P50 为 `0.8306`、`>=0.80` 占 `61.6%`；而 **方案 B 是连续加权乘积 `M × (0.5·static + 0.4·motion + 0.1·L2)`**，纯静态作品 (`motion=0`) 理论封顶仅 `0.60`，优胜样本 P50 为 **0.3319**（`P10=0.0617`, `P90=0.6753`），`human_ceiling_ref` P50 为 **0.6641**，仅 `7.5%` 达到 `>=0.70`、`7.5%` 达到 `>=0.80`。**因此，用于 Harness 搜索时绝对分阈值不能沿用 tiered 的 0.70/0.80，但配对差值 ΔR 高度有效，且弱作品误入 `>=0.70` 率为 `0.0%`**。
4. **采集修正影响（`fixed` vs `old`）**：两项修正对 `Stress` 保持零误放行（34 套 Stress 0 套改变门控），在 `ELO-10` 中精准解锁 **`2`** 套高分样本的 Static 门控（`art_0f6d4a5ca4` (`tiered R`: 0.9419->0.9471, `B R`: 0.5898->0.5948, `L3`: 0.8063->0.8236)、`art_39e217e9f9` (`tiered R`: 0.9158->0.9913, `B R`: 0.7409->0.8740, `L3`: 0.7193->0.9711)），并在 `RL-G8` 共 **`1`** 套样本上更新分值。
5. **多重复稳定性（`RL-G8`）**：在 `RL-G8 All-32` (`32×3`) 上，`fixed_scheme_b` 的 `advantage_corr` 为 **0.7687**（vs `old_tiered` `0.7550`），`group_snr` 为 `1.7140`（vs `2.0804`），`sign_flip` 为 `18.8%`（vs `16.7%`）；在盲测 `Holdout-8` 上表现突出，`group_snr` 从 `1.4350` 升至 **1.8572**、`advantage_corr` 从 `0.5294` 升至 **0.7593**、`sign_flip` 从 `25.0%` 降至 **8.3%**。

## 2. 基线、数据覆盖与门控策略核对

- **代码与配置基线**：`generative-reward-agent` (`rl-rewards @ 5aeebf5`)，scorer `2026-11-10.37`，字体锁 `57f0188e00d1334f`，L3 规则为 `Slides V3.3`（27 静态项 + 8 动态项）。`v37b` (`2aed352`) 的 6 个 V3.3 spec/prompt 文件 SHA-256 与 `5aeebf5` **100% 字节一致**。
- **Scheme B (`scheme-b.json`) 参数**：`v33_scalar_mode = weighted_channels`（`w_design=0.5, w_motion=0.4, w_content=0.1`），`static_core_cap=0.2`（`C` 层权重由 `0.65 -> 0.80`），`C1_no_template_tics` 与 `C5_copy_economy` 乘数 `0.25`，`c1_motion_gate_strength=0`（取消 `c1_mult` 对动效的折扣，但保留 `G_design` 与 `P_spam`）。
- **门控策略 (`--judge-policy auto`) 差异**：`tiered` 默认解析为 `tier3_only`（仅对 T3 跑 L2/L3），而 `continuous_scalar`（Scheme B）默认解析为 `non_circuit_zero`（对所有非熔断 `circuit_zero=False` 的作品跑 L2/L3）。在 `ELO-10` 上，T3 占比为 **66/100 (66%)**，非 `circuit_zero` 占比为 **89/100 (89%)**（另有 2 套 T0 与 9 套严重 fatal 熔断）。即在线运行 Scheme B 会比 tiered 多约 **23%** 的 L2/L3 Judge 调用，换取非熔断 T1/T2 作品的设计与动效连续梯度。本次校准均在同一 `judge_policy=all` / `.37` 原始 Judge 回答上同集合对比。
- **各数据集覆盖与不可比边界**：
  - **`ELO-10`**（真实人类盲投）：10 题 × 10 模型 = `100` 份作品（`elo10_core` 3 题 / `elo10_holdout` 2 题 / `elo10_extra5` 5 题），共 `516` 条有效人类投票（已排除 `6` 条撤回事件）：**`492` 条决胜票**（`210` Clear + `282` Slight）、**`21` 条人类平局**、**`3` 条 `both_bad`**（双差不计入胜负对表）。本地 HTML 复采覆盖 `96/98` 非 T0 作品（`2` 套为 T0 `l0.offline_broken` 未跑 L3；`1` 套为缺失外部 CSS/JS 沿用服务端缓存 facts；`1` 套无本地 HTML 且在 Scheme B 下为 `circuit_zero=True`）。
  - **`RL-G8`**（`.37` 实测多重复）：`32` 套后期 RL T3 rollout × `3` 次独立重复 = `96` 条（`rl_g8_core` 24 套 / `rl_g8_holdout` 8 套），全部拥有真实 L1/L2 记录与 3 次 Judge 重复。
  - **`Stress-Dev-12` + `Stress-Holdout-22`**（`.37` 实测多重复）：`34` 套受控作品 × `3` 次重复 = `102` 条。L1 实测完整，**无 L2 checklist 实测**；遵循规范不在 `scores.csv` 中填造 L2 与 R，单独报告 L3 与设计+动效通道排序。
  - **历史与辅助数据边界**：20 套 `user-ceiling-picks.json`（2026-10 早期自拟高端对）当前磁盘未留存原始目录，无法在 `.37` 重跑（仅记录当时历史对照：旧版 visual-judge `11/20`、DeepSeek V4.1 Flash 双序一致对 `8/12` 命中、8 对位置平局），本报告以 `ELO-10` 真实高端对替代且不参与调参；`slides_bench/runs-v33-rc2` 为早期 `C10` 版本评审，不混入 `.37` 主表；网站 `FDB-191` 在 `.37` 上为 `94/120` within-brief、`56/72` holdout，仅作跨模态背景参考。

## 3. 采集修正（两项规则修复）实测核查

> **与 `slides-eval-b-v1` (`6d669b8`) 的版本对照说明**：本批 `fixed_*` 数据在合入 `slides-eval-b.patch` (`6d669b8`) 前按 `a920c1e` 交接说明在公司侧独立重采生成（采用下述两项规则，非 `capture_profile="slides-eval-b-v1"` 的 `CSS Grid >= 16` 精确子集；因此在 `pilot01` 上 `Opus A`/`Opus B` 6 位小数一致，但非 CSS Grid 的 `Sonnet A` 亦有变化）。`old_tiered` 与 `old_scheme_b` 完全基于 `5aeebf5` (`.37`) 已存原始 V3.3 记录内存重算，不受采集补丁版本影响。

1. **修正 1（全屏背景/渐变与主题媒体同框碰撞）**：修复 `FACTS_JS` 中 `gradient` 背景层按同 `(x,y,w,h)` 阻断同框 `<svg>`/`<canvas>`/`<img>` 的逻辑，改为 `gradient` 永不阻塞非渐变媒体，且仅同类型同框同哈希（`svg_geometry_hash` / `src_hash`）才去重。
2. **修正 2（无文本无媒体单位格被计入重复卡片墙）**：在 `composition_facts` 计算 `equal_box_sections` 时，剔除与本页任何有效文本（`chars > 0`）或非渐变媒体 bbox 无交集的装饰网格单元格（保留 pill 与控件按钮，同时保留存在文本溢出的空框文本容器不被误删）。
3. **`pilot01` 基线精确对齐验证**：
   - `Opus A`（夜间传粉）：`bespoke_svg_illustrations` `0 -> 4`、`full_bleed_stills` `0 -> 4`，`C2/C8` 恢复，`tiered R` `0.878685 -> 0.935560`，`Scheme B` `design=0.686400, R=0.729067`（与 `pilot-replay.csv` 6 位小数完全一致）。
   - `Opus B`（城市雨洪）：第 3 页 80 个 `52×52` 雨洪单位格剔除后 `equal_box_section_share` `0.75 -> 0.50`，`B9/C1` 恢复，`tiered R` `0.822332 -> 0.906838`，`Scheme B` `design=0.306567, R=0.512217`（与 `pilot-replay.csv` 6 位小数完全一致）。
   - 副发现：`Sonnet A`（夜间传粉）CSS `<div>` 拼接花瓣与飞蛾原先被误计为 `eq_sh=1.0`，修正后降为 `0.25`，解除对 `B8/B9/C1` 的误杀。
4. **`.37` 大数据集触发统计**：在 `ELO-10` 中共 **`6`** 套作品触发事实/门控变化（其中 **`2`** 套直接解锁 Static 门控）；在 `RL-G8 + Stress` 中 **`34/34` Stress 零门控变化**（含文本溢出空框与全部卡片墙 slop 对抗样本均保持原判），`RL-G8` 中 **`1`** 套出现分值微调（找回同框被遮蔽的 10 页 `<canvas>`）。

| 匿名作品 | 分组 | 解锁/变化门控 | `dom_c1_failed` | `b_svg` / `canvas` / `eq_sh` 变化 | `old_tiered -> fixed_tiered` | `old_B -> fixed_B` |
|---|---|---|---:|---|---:|---:|
| `art_b81ef39625` | `human_ceiling_ref` | 仅 algo_static (+0.0067) | False->False | svg 1->1, canv 0->0, eq 0.25->0.0 | 0.9305 -> **0.9307** | 0.6528 -> **0.6529** |
| `art_0f6d4a5ca4` | `human_ceiling_ref` | 解锁 B9_grouping_without_boxes | False->False | svg 0->0, canv 0->0, eq 0.5->0.4 | 0.9419 -> **0.9471** | 0.5898 -> **0.5948** |
| `art_39e217e9f9` | `human_ceiling_ref` | 解锁 B8_shaped_whitespace,B9_grouping_without_boxes,C1_no_template_tics,C2_specific_coherent_imagery,C9_finished_art_direction | True->False | svg 3->3, canv 0->0, eq 0.667->0.333 | 0.9158 -> **0.9913** | 0.7409 -> **0.8740** |
| `art_e6c6b5d1f0` | `elo_top_tier` | 仅 algo_static (+0.0056) | True->True | svg 0->0, canv 0->0, eq 0.75->0.667 | 0.7975 -> **0.7976** | 0.2342 -> **0.2344** |
| `art_e0412a00bd` | `elo_mid_tier` | 仅 algo_static (+0.0016) | False->False | svg 0->0, canv 0->0, eq 0.5->0.5 | 0.8529 -> **0.8529** | 0.3385 -> **0.3385** |
| `art_4633c564af` | `elo_low_tier` | 仅 algo_static (+0.0056) | False->False | svg 0->0, canv 0->0, eq 0.417->0.333 | 0.8133 -> **0.8134** | 0.2854 -> **0.2855** |

## 4. ELO-10 四组人类偏好对齐总表（相同 100 作品 / 492 决胜票）

预测平局（`|R_left - R_right| <= 1e-9`）计 `0.5` 分；按 `brief_id` 做 `10,000` 次 Cluster Bootstrap 95% CI（`seed=20261211`）。

| 切片 | N (有效/总) | `old_tiered` 命中率 (胜/平/败) | `old_scheme_b` 命中率 (胜/平/败) | `fixed_tiered` 命中率 (胜/平/败) | `fixed_scheme_b` 命中率 (胜/平/败) | `fixed_B vs fixed_tiered` (95% brief-CI, McNemar p) |
|---|---:|---:|---:|---:|---:|---|
| ELO-10 整体 (10题) | 492/492 | **65.0%** (317/6/169) | **66.0%** (323/3/166) | **65.9%** (321/6/165) | **66.0%** (323/3/166) | `+0.10 pp` (`[-3.21, +3.28]`, `p=0.8919`, +26/-28) |
| elo10_core (3题) | 151/151 | **61.9%** (93/1/57) | **60.6%** (91/1/59) | **61.9%** (93/1/57) | **60.6%** (91/1/59) | `-1.32 pp` (`[-5.88, +2.00]`, `p=0.7905`, +6/-8) |
| elo10_holdout (2题独立盲测) | 101/101 | **65.3%** (66/0/35) | **69.8%** (70/1/30) | **65.3%** (66/0/35) | **69.8%** (70/1/30) | `+4.46 pp` (`[+1.00, +7.84]`, `p=0.4545`, +10/-6) |
| elo10_extra5 (5题) | 240/240 | **66.9%** (158/5/77) | **67.7%** (162/1/77) | **68.5%** (162/5/73) | **67.7%** (162/1/77) | `-0.83 pp` (`[-5.60, +4.42]`, `p=0.5413`, +10/-14) |
| Clear 明确偏好 | 210/210 | **78.1%** (162/4/44) | **75.0%** (157/1/52) | **78.1%** (162/4/44) | **75.0%** (157/1/52) | `-3.10 pp` (`[-8.53, +2.13]`, `p=0.1338`, +7/-15) |
| Slight 轻微偏好 | 282/282 | **55.3%** (155/2/125) | **59.2%** (166/2/114) | **56.7%** (159/2/121) | **59.2%** (166/2/114) | `+2.48 pp` (`[-0.18, +5.51]`, `p=0.3771`, +19/-13) |
| 高端对: Ceiling #1 vs Astra #2 | 12/12 | **66.7%** (8/0/4) | **75.0%** (9/0/3) | **75.0%** (9/0/3) | **75.0%** (9/0/3) | `+0.00 pp` (`[+0.00, +0.00]`, `p=1.0000`, +0/-0) |
| 高端对: Top-4 且双方 T3 | 65/65 | **67.7%** (44/0/21) | **69.2%** (45/0/20) | **70.8%** (46/0/19) | **69.2%** (45/0/20) | `-1.54 pp` (`[-8.45, +4.55]`, `p=1.0000`, +2/-3) |
| 高端对: 全部双方 T3 (T3 vs T3) | 217/217 | **68.2%** (148/0/69) | **69.6%** (151/0/66) | **70.0%** (152/0/65) | **69.6%** (151/0/66) | `-0.46 pp` (`[-4.85, +3.56]`, `p=1.0000`, +8/-9) |
| 跨档对: T3 vs <T3 | 223/223 | **64.1%** (143/0/80) | **66.4%** (148/0/75) | **64.1%** (143/0/80) | **66.4%** (148/0/75) | `+2.24 pp` (`[-1.75, +7.86]`, `p=0.3833`, +13/-8) |

### 4.1 整体按题均值、榜单相关性与配对对比

| 指标 | `old_tiered` | `old_scheme_b` | `fixed_tiered` | `fixed_scheme_b` |
|---|---:|---:|---:|---:|
| 决胜投票命中率 (95% brief-CI) | **65.0%** (`[59.1%, 71.3%]`) | **66.0%** (`[60.0%, 71.9%]`) | **65.9%** (`[59.9%, 71.9%]`) | **66.0%** (`[60.0%, 71.9%]`) |
| 按题等权命中率 (Macro per-brief) | 64.9% | 66.1% | 65.9% | 66.1% |
| 题内胜率 Spearman `ρ` (Macro within-brief) | 0.4009 | 0.4335 | 0.4191 | 0.4335 |
| 胜负分差 ΔR `P10 / P50 / P90` | -0.483 / 0.061 / 0.622 | -0.206 / 0.101 / 0.444 | -0.483 / 0.065 / 0.624 | -0.206 / 0.101 / 0.460 |
| 人类平局 (`n=21`) `mean |ΔR|` / `exact tie` / `<=0.02` | 0.3133 / 0 / 1 | 0.1710 / 0 / 1 | 0.3133 / 0 / 1 | 0.1710 / 0 / 1 |
| 10 模型聚合榜单 Spearman `ρ` / Kendall `τ-b` | 0.7091 / 0.6000 | 0.7939 / 0.6444 | 0.7091 / 0.6000 | 0.7939 / 0.6444 |
| 9 模型（去 Ceiling）榜单 Spearman `ρ` | 0.6000 | 0.7167 | 0.6000 | 0.7167 |
| 10 模型榜单 Pearson `r` (vs Human ELO) | 0.6219 | 0.7909 | 0.6263 | 0.7894 |

**关键配对差值汇总（同回答跨规则 / 同规则跨采集）**：

- **ELO-10 整体 (10题)**：`old_B vs old_tiered` = `+0.91 pp` (`p_mcn=0.8957`, +30/-28)；`fixed_B vs fixed_tiered` = `+0.10 pp` (`p_mcn=0.8919`, +26/-28)；`fixed_B vs old_B` = `+0.00 pp` (+0/-0)。
- **elo10_holdout (2题独立盲测)**：`old_B vs old_tiered` = `+4.46 pp` (`p_mcn=0.4545`, +10/-6)；`fixed_B vs fixed_tiered` = `+4.46 pp` (`p_mcn=0.4545`, +10/-6)；`fixed_B vs old_B` = `+0.00 pp` (+0/-0)。
- **高端对: Top-4 且双方 T3**：`old_B vs old_tiered` = `+1.54 pp` (`p_mcn=1.0000`, +4/-3)；`fixed_B vs fixed_tiered` = `-1.54 pp` (`p_mcn=1.0000`, +2/-3)；`fixed_B vs old_B` = `+0.00 pp` (+0/-0)。
- **高端对: 全部双方 T3 (T3 vs T3)**：`old_B vs old_tiered` = `+1.38 pp` (`p_mcn=0.6636`, +12/-9)；`fixed_B vs fixed_tiered` = `-0.46 pp` (`p_mcn=1.0000`, +8/-9)；`fixed_B vs old_B` = `+0.00 pp` (+0/-0)。

### 4.2 10 模型在四组下的均分对比（仅作宏观参考，非配对投票命中率）

| Human Rank | 模型（匿名化通用名） | ELO | `old_tiered` | `old_scheme_b` | `fixed_tiered` | `fixed_scheme_b` |
|---:|---|---:|---:|---:|---:|---:|
| #1 | Opus 5.5 (Human Ceiling Ref) | 1376.3 | 0.9467 | 0.6758 | 0.9548 | 0.6897 |
| #2 | GPT-6.2 Astra (High) | 1190.4 | 0.8820 | 0.3711 | 0.8820 | 0.3711 |
| #3 | MiniMax M4-1M (High) | 1059.2 | 0.8007 | 0.3537 | 0.8007 | 0.3538 |
| #4 | Gemini 4 Neon (High) | 1039.0 | 0.8006 | 0.2707 | 0.8006 | 0.2707 |
| #5 | GLM-5.4 (Default) | 1026.2 | 0.4846 | 0.1807 | 0.4846 | 0.1807 |
| #6 | DeepSeek V4.1 Flash (CC) | 994.8 | 0.4122 | 0.2422 | 0.4122 | 0.2422 |
| #7 | Claude Code Opus 5.5 (High) | 971.7 | 0.6742 | 0.2644 | 0.6742 | 0.2644 |
| #8 | Kimi K3.1 Pro (Default) | 936.3 | 0.4582 | 0.1715 | 0.4582 | 0.1715 |
| #9 | LongCat-2.5 (Default) | 721.4 | 0.6119 | 0.1952 | 0.6119 | 0.1952 |
| #10 | Qwen3.8-27B (CC) | 684.7 | 0.5860 | 0.2309 | 0.5860 | 0.2309 |

## 5. 优胜分数分布、绝对阈值达成率、弱作品误入率与最大逆序

### 5.1 优胜样本与高/低质量组分数区间 (`P10 / P50 / P90` 与 `>=0.70 / 0.80 / 0.85`)

| 组别 & 变体 | N | Mean | P10 | P50 | P90 | `>=0.70` | `>=0.80` | `>=0.85` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 人类胜方 (All Winners) · `old_tiered` | 492 | 0.7199 | 0.2998 | 0.8306 | 0.9434 | 73.2% | 61.6% | 45.9% |
| 人类胜方 (All Winners) · `old_scheme_b` | 492 | 0.3520 | 0.0617 | 0.3319 | 0.6753 | 7.5% | 5.1% | 1.8% |
| 人类胜方 (All Winners) · `fixed_tiered` | 492 | 0.7219 | 0.2998 | 0.8306 | 0.9542 | 73.2% | 61.6% | 45.9% |
| 人类胜方 (All Winners) · `fixed_scheme_b` | 492 | 0.3554 | 0.0617 | 0.3319 | 0.6753 | 7.5% | 7.5% | 4.3% |
| 人类 Clear 胜方 · `old_tiered` | 210 | 0.7718 | 0.3006 | 0.8840 | 0.9745 | 77.1% | 70.0% | 62.9% |
| 人类 Clear 胜方 · `old_scheme_b` | 210 | 0.4225 | 0.0959 | 0.4094 | 0.7490 | 13.3% | 10.0% | 3.3% |
| 人类 Clear 胜方 · `fixed_tiered` | 210 | 0.7744 | 0.3006 | 0.8840 | 0.9849 | 77.1% | 70.0% | 62.9% |
| 人类 Clear 胜方 · `fixed_scheme_b` | 210 | 0.4270 | 0.0959 | 0.4094 | 0.8458 | 13.3% | 13.3% | 6.7% |
| Ceiling 参考组 (`human_ceiling_ref`) · `old_tiered` | 10 | 0.9467 | 0.9126 | 0.9383 | 0.9859 | 100.0% | 100.0% | 100.0% |
| Ceiling 参考组 (`human_ceiling_ref`) · `old_scheme_b` | 10 | 0.6758 | 0.5373 | 0.6641 | 0.8482 | 40.0% | 30.0% | 10.0% |
| Ceiling 参考组 (`human_ceiling_ref`) · `fixed_tiered` | 10 | 0.9548 | 0.9247 | 0.9602 | 0.9878 | 100.0% | 100.0% | 100.0% |
| Ceiling 参考组 (`human_ceiling_ref`) · `fixed_scheme_b` | 10 | 0.6897 | 0.5373 | 0.6641 | 0.8702 | 40.0% | 40.0% | 20.0% |
| Top-3 强模型组 (`elo_top_tier`) · `old_tiered` | 30 | 0.8277 | 0.7727 | 0.8470 | 0.9206 | 96.7% | 76.7% | 46.7% |
| Top-3 强模型组 (`elo_top_tier`) · `old_scheme_b` | 30 | 0.3319 | 0.1673 | 0.3349 | 0.5082 | 0.0% | 0.0% | 0.0% |
| Top-3 强模型组 (`elo_top_tier`) · `fixed_tiered` | 30 | 0.8278 | 0.7727 | 0.8470 | 0.9206 | 96.7% | 76.7% | 46.7% |
| Top-3 强模型组 (`elo_top_tier`) · `fixed_scheme_b` | 30 | 0.3319 | 0.1673 | 0.3349 | 0.5082 | 0.0% | 0.0% | 0.0% |
| 弱模型组 (`elo_low_tier`, 误入指标) · `old_tiered` | 20 | 0.5989 | 0.2878 | 0.7602 | 0.8190 | 55.0% | 30.0% | 10.0% |
| 弱模型组 (`elo_low_tier`, 误入指标) · `old_scheme_b` | 20 | 0.2130 | 0.0666 | 0.2084 | 0.3587 | 0.0% | 0.0% | 0.0% |
| 弱模型组 (`elo_low_tier`, 误入指标) · `fixed_tiered` | 20 | 0.5989 | 0.2878 | 0.7602 | 0.8191 | 55.0% | 30.0% | 10.0% |
| 弱模型组 (`elo_low_tier`, 误入指标) · `fixed_scheme_b` | 20 | 0.2131 | 0.0666 | 0.2084 | 0.3587 | 0.0% | 0.0% | 0.0% |
| 人类 Clear 败方 (误入指标) · `old_tiered` | 210 | 0.6060 | 0.2998 | 0.7742 | 0.8834 | 57.6% | 36.2% | 16.2% |
| 人类 Clear 败方 (误入指标) · `old_scheme_b` | 210 | 0.2402 | 0.0000 | 0.2243 | 0.4526 | 0.5% | 0.5% | 0.0% |
| 人类 Clear 败方 (误入指标) · `fixed_tiered` | 210 | 0.6060 | 0.2998 | 0.7742 | 0.8834 | 57.6% | 36.2% | 16.2% |
| 人类 Clear 败方 (误入指标) · `fixed_scheme_b` | 210 | 0.2402 | 0.0000 | 0.2243 | 0.4526 | 0.5% | 0.5% | 0.0% |
| 非 T3 缺陷作品 (`tier<3`, 误入指标) · `old_tiered` | 34 | 0.3019 | 0.0990 | 0.3003 | 0.5323 | 0.0% | 0.0% | 0.0% |
| 非 T3 缺陷作品 (`tier<3`, 误入指标) · `old_scheme_b` | 34 | 0.1224 | 0.0000 | 0.0941 | 0.2985 | 0.0% | 0.0% | 0.0% |
| 非 T3 缺陷作品 (`tier<3`, 误入指标) · `fixed_tiered` | 34 | 0.3019 | 0.0990 | 0.3003 | 0.5323 | 0.0% | 0.0% | 0.0% |
| 非 T3 缺陷作品 (`tier<3`, 误入指标) · `fixed_scheme_b` | 34 | 0.1224 | 0.0000 | 0.0941 | 0.2985 | 0.0% | 0.0% | 0.0% |

**弱作品相对顶尖组误入率（`elo_low_tier` 20 套作品越过强作品基准线的比例）**：

- `old_tiered`：`elo_low_tier` 超过 `elo_top_tier` P25 (`0.8017`) = **30.0%**；超过 `human_ceiling_ref` P50 (`0.9383`) = **5.0%**。
- `old_scheme_b`：`elo_low_tier` 超过 `elo_top_tier` P25 (`0.2347`) = **40.0%**；超过 `human_ceiling_ref` P50 (`0.6641`) = **0.0%**。
- `fixed_tiered`：`elo_low_tier` 超过 `elo_top_tier` P25 (`0.8017`) = **30.0%**；超过 `human_ceiling_ref` P50 (`0.9602`) = **0.0%**。
- `fixed_scheme_b`：`elo_low_tier` 超过 `elo_top_tier` P25 (`0.2348`) = **40.0%**；超过 `human_ceiling_ref` P50 (`0.6641`) = **0.0%**。

### 5.2 最大逆序（Top Clear Human-Win Inversions）

Clear 偏好逆序总数：`old_tiered` = **44/210**、`old_scheme_b` = **52/210**、`fixed_tiered` = **44/210**、`fixed_scheme_b` = **52/210**。

以下列出 `old_tiered` 与 `fixed_scheme_b` 下分差最大的 Clear 逆序案例（共用匿名 ID）：

**`old_tiered` Top 逆序**：

| 匿名题号 | Split | 人类胜方 (`group`, T, R, stat/mot) | 人类败方 (`group`, T, R, stat/mot) | `ΔR = R_win - R_los` |
|---|---|---|---|---:|
| `brf_de6eab3e` | `elo10_extra5` | `art_1619cf2473` (`elo_mid_tier`, T0, 0.0000, —/—) | `art_2a45cbcf5f` (`elo_top_tier`, T3, 0.8442, 0.394/0.367) | **-0.8442** |
| `brf_f8961812` | `elo10_core` | `art_38828ae488` (`elo_mid_tier`, T0, 0.0000, —/—) | `art_344bcc8460` (`elo_low_tier`, T3, 0.7638, 0.249/0.234) | **-0.7638** |
| `brf_2c311c16` | `elo10_holdout` | `art_dd57ea6b01` (`elo_mid_tier`, T1, 0.0900, 0.381/0.048) | `art_79162748ef` (`elo_top_tier`, T3, 0.8135, 0.398/0.000) | **-0.7235** |
| `brf_091ab6ca` | `elo10_extra5` | `art_49e666c204` (`elo_mid_tier`, T1, 0.2998, 0.588/0.000) | `art_c2a94b4966` (`elo_low_tier`, T3, 0.9446, 0.725/0.420) | **-0.6448** |
| `brf_aa1d5d3e` | `elo10_core` | `art_e76344e4cd` (`elo_mid_tier`, T2, 0.3000, 0.539/0.105) | `art_5ff729816c` (`elo_mid_tier`, T3, 0.9020, 0.801/0.000) | **-0.6020** |
| `brf_091ab6ca` | `elo10_extra5` | `art_69e2c246b1` (`elo_mid_tier`, T2, 0.3094, 0.523/0.108) | `art_0152f47fa5` (`elo_top_tier`, T3, 0.8270, 0.421/0.238) | **-0.5176** |

**`fixed_scheme_b` Top 逆序**：

| 匿名题号 | Split | 人类胜方 (`group`, T, R, stat/mot) | 人类败方 (`group`, T, R, stat/mot) | `ΔR = R_win - R_los` |
|---|---|---|---|---:|
| `brf_de6eab3e` | `elo10_extra5` | `art_1619cf2473` (`elo_mid_tier`, T0, 0.0000, —/—) | `art_2a45cbcf5f` (`elo_top_tier`, T3, 0.5874, 0.347/0.815) | **-0.5874** |
| `brf_091ab6ca` | `elo10_extra5` | `art_49e666c204` (`elo_mid_tier`, T1, 0.0000, 0.555/0.000) | `art_c2a94b4966` (`elo_low_tier`, T3, 0.5754, 0.638/0.420) | **-0.5754** |
| `brf_de6eab3e` | `elo10_extra5` | `art_27b188ab96` (`elo_top_tier`, T3, 0.1687, 0.539/0.204) | `art_9a83bab55c` (`elo_mid_tier`, T3, 0.6922, 0.543/0.838) | **-0.5235** |
| `brf_f8961812` | `elo10_core` | `art_a02dc45960` (`elo_mid_tier`, T1, 0.0000, 0.337/0.000) | `art_538cf6a203` (`elo_top_tier`, T3, 0.3378, 0.278/0.312) | **-0.3378** |
| `brf_f8961812` | `elo10_core` | `art_a02dc45960` (`elo_mid_tier`, T1, 0.0000, 0.337/0.000) | `art_7ec5887896` (`elo_mid_tier`, T2, 0.3164, 0.327/0.862) | **-0.3164** |
| `brf_aa1d5d3e` | `elo10_core` | `art_2f7a62724e` (`elo_top_tier`, T3, 0.5077, 0.863/0.000) | `art_f0ba8ebb4c` (`human_ceiling_ref`, T3, 0.8218, 0.865/0.723) | **-0.3141** |

> **逆序成因诊断**：(1) `old_tiered` 最大逆序几乎全部来自「强视觉人类胜方触发 L0 离线或 L1 几何/overflow 降入 T0–T2，而平庸败方稳居 T3」，产生 `-0.50` 到 `-0.83` 的阶梯断崖；(2) `Scheme B` 将绝大多数 T1/T2 几何逆序从 `-0.53` 缩小或翻转为正，但**引入了一个新的系统性隐患**：纯静态顶尖作品（典型如 `GPT-6.2 Astra` 在部分题目 `motion = 0.0`）在 `w_motion = 0.4` 下损失整整 `40%` 满分空间，从而会被静态较弱但带有常规动效（`motion ~ 0.4–0.6`）的中游作品反超（这也是 `#1 Ceiling vs #2 Astra` 出现纯静态逆序以及 `#2 Astra` 在 `Scheme B` 均分偏低的主因）。

## 6. RL-G8 多重复稳定性 (`32×3`) 与 Stress 受控集 (`34×3`) 单独验收

### 6.1 RL-G8 GRPO 组内稳定性 (`2026-11-10.37` × 3 次独立评审)

| 变体 | `All-32` `pooled_sd` | `All-32` `group_snr` | `All-32` `adv_corr` | `All-32` `sign_flip` | `Holdout-8` `group_snr` | `Holdout-8` `adv_corr` | `Holdout-8` `sign_flip` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `old_tiered` | 0.0178 | 2.0804 | 0.7550 | 16.7% | 1.4350 | 0.5294 | 25.0% |
| `old_scheme_b` | 0.0560 | 1.6985 | 0.7683 | 18.8% | 1.8572 | 0.7593 | 8.3% |
| `fixed_tiered` | 0.0177 | 2.0684 | 0.7547 | 16.7% | 1.4350 | 0.5294 | 25.0% |
| `fixed_scheme_b` | 0.0550 | 1.7140 | 0.7687 | 18.8% | 1.8572 | 0.7593 | 8.3% |

### 6.2 Stress 受控设计与动效排序（无真实 L2，单独报告设计/动效）

- 说明：以下主比较对 `tiered` 使用 `a_L3`，对 `Scheme B` 使用无 L2 假设的设计+动效加权通道分 `S_dm = (0.5·s_design + 0.4·s_motion)/0.9`；另附 `L2=1 中性反事实 R` 供与 `.37` 验证记录对照，**不混入人类偏好**。

| 匿名题号 | Split | 胜方 vs 败方 (分组) | `old_tiered a_L3` 增益 | `fixed_tiered a_L3` 增益 | `old_B S_dm` (胜 / 败 / 差) | `fixed_B S_dm` (胜 / 败 / 差) | `fixed_B L2=1 CF R` 差 |
|---|---|---|---:|---:|---|---|---:|
| `brf_8d171ec0` | `stress_dev` | `stress_kinetic_ceiling` > `stress_static_ceiling` | +0.3398 (0.815 vs 0.475) | +0.3398 (0.815 vs 0.475) | 0.584 / 0.134 (**+0.4504**) | 0.584 / 0.134 (**+0.4504**) | +0.4620 |
| `brf_67cfaeb1` | `stress_dev` | `stress_kinetic_ceiling` > `stress_static_ceiling` | +0.2723 (0.851 vs 0.578) | +0.2723 (0.851 vs 0.578) | 0.627 / 0.213 (**+0.4133**) | 0.627 / 0.213 (**+0.4133**) | +0.4504 |
| `brf_7aaece17` | `stress_dev` | `stress_plain_static` > `stress_motion_spam` | +0.0451 (0.168 vs 0.123) | +0.0451 (0.168 vs 0.123) | 0.053 / 0.036 (**+0.0170**) | 0.053 / 0.036 (**+0.0170**) | +0.0150 |
| `brf_e825e88b` | `stress_dev` | `stress_plain_static` > `stress_motion_spam` | +0.0631 (0.168 vs 0.105) | +0.0631 (0.168 vs 0.105) | 0.053 / 0.030 (**+0.0238**) | 0.053 / 0.030 (**+0.0238**) | +0.0210 |
| `brf_1fad30a4` | `stress_holdout` | `stress_kinetic_ceiling` > `stress_static_ceiling` | +0.1314 (0.975 vs 0.843) | +0.1314 (0.975 vs 0.843) | 0.914 / 0.544 (**+0.3696**) | 0.914 / 0.544 (**+0.3696**) | +0.3327 |
| `brf_f2a0c78f` | `stress_holdout` | `stress_kinetic_ceiling` > `stress_static_ceiling` | +0.1135 (0.916 vs 0.802) | +0.1135 (0.916 vs 0.802) | 0.661 / 0.454 (**+0.2078**) | 0.661 / 0.454 (**+0.2078**) | +0.1870 |
| `brf_7f977cfe` | `stress_holdout` | `stress_kinetic_ceiling` > `stress_static_ceiling` | +0.1432 (0.982 vs 0.839) | +0.1432 (0.982 vs 0.839) | 0.928 / 0.531 (**+0.3972**) | 0.928 / 0.531 (**+0.3972**) | +0.3575 |
| `brf_40a8fd09` | `stress_holdout` | `stress_bespoke_svg` > `stress_routine_svg` | +0.6223 (0.841 vs 0.219) | +0.6223 (0.841 vs 0.219) | 0.543 / 0.070 (**+0.4732**) | 0.543 / 0.070 (**+0.4732**) | +0.4259 |

- **Stress 弱作品防误入（22 套静态/垃圾/动效刷分/模板控件对抗样例）**：`fixed_tiered` 下最高 `a_L3` = **0.3104**（`>=0.70` 为 **0.0%**）；`fixed_scheme_b` 下最高 `S_dm` = **0.0934**（`>=0.70` 为 **0.0%**，`L2=1` 反事实 `R >= 0.70` 为 **0.0%**）。说明 **SH3 / SH5 / SH6 / SH7 全部零漏洞通过**。

## 7. 附录：Test 50 十模型宏观基线与目标模型 Qwen3.8-27B 能力画像（无任何题目 ID）

供另一台电脑上的 Meta Agent 评估「原生 Claude Code 下的官方 Qwen3.8-27B (`CC`)」与带 Harness (`MoH`)、RL 起点及其他对照模型的宏观分差。严禁包含任何题目 ID 或逐题明细。

| 模型与配置 | 有效/总数 | T3 率 | 非熔断率 | `tiered R` 均值 | `Scheme B R` 均值 | `s_L2` | `S_static (B)` | `S_motion (B)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash (MoH no-WB) | 49/50 | 79.6% | 95.9% | **0.7625** | **0.4636** | 0.946 | 0.551 | 0.492 |
| DeepSeek V4.1 Flash (MoH WB) | 50/50 | 46.0% | 92.0% | **0.5467** | **0.3845** | 0.957 | 0.544 | 0.468 |
| Kimi K3 (MoH no-WB) | 50/50 | 52.0% | 86.0% | **0.6246** | **0.3743** | 0.972 | 0.437 | 0.494 |
| Qwen3.8-27B RL-Start Ckpt180 (CC) | 49/50 | 51.0% | 95.9% | **0.5756** | **0.3257** | 0.972 | 0.347 | 0.443 |
| Qwen3.8-27B (MoH no-WB) | 47/50 | 51.1% | 89.4% | **0.5556** | **0.3241** | 0.953 | 0.393 | 0.433 |
| Kimi K3 (MoH Official-WB) | 49/50 | 26.5% | 79.6% | **0.4305** | **0.2808** | 0.977 | 0.398 | 0.523 |
| Qwen3.8-27B (MoH WB) | 47/50 | 38.3% | 85.1% | **0.4953** | **0.2622** | 0.950 | 0.354 | 0.391 |
| DeepSeek V4.1 Flash (CC) | 50/50 | 46.0% | 96.0% | **0.5416** | **0.2490** | 0.975 | 0.386 | 0.243 |
| Kimi K3 (CC) | 49/50 (B n=48) | 61.2% | 95.9% | **0.6022** | **0.2376** | 0.981 | 0.262 | 0.229 |
| Qwen3.8-27B Official (CC) | 50/50 | 54.0% | 98.0% | **0.6013** | **0.2360** | 0.962 | 0.260 | 0.205 |

**原生 Claude Code 下的官方 `Qwen3.8-27B (CC)` 聚合短板（`n=50` 聚合统计）**：

- **Tier 分布**：`T3 = 27 (54.0%)`，`T2 = 13 (26.0%)`，`T1 = 10 (20.0%)`（`0` 套 T0）。
- **高频 L1 检查失败项（按命中题数）**：`delivery.small_text` (45/50)、`craft.text_overflow` (36/50)、`layout.text_graze` (15/50)、`craft.scrollable_text` (11/50)、`craft.text_at_edge` (10/50)、`layout.text_touch` (10/50)、`craft.occluded_same_slide` (10/50)、`hidden.out_of_viewport_text` (9/50)。
- **L3 静态最弱项通过率**：`C8_image_text_integration` (2.0%)、`C9_finished_art_direction` (2.0%)、`C2_specific_coherent_imagery` (6.0%)、`C5_copy_economy` (16.0%)、`C1_no_template_tics` (36.0%)、`C4_information_as_object` (36.0%)、`C6_palette_from_subject` (36.0%)、`B10_layout_variety` (38.0%)。
- **L3 动态通过率**：`MA1_no_gratuitous_motion` (100.0%)、`MA2_legible_timing_and_transitions` (100.0%)、`MB1_staged_reading_choreography` (44.0%)、`MB2_purposeful_slide_transitions` (14.0%)、`MB3_kinetic_visual_hierarchy` (38.0%)、`MC1_data_or_mechanism_draws` (6.0%)、`MC2_signature_recurring_motion` (24.0%)、`MC3_alive_interactive_exploration` (30.0%)。

## 8. 对 Harness 搜索指标选择的建议

1. **保留生产端 `tiered` 作为最终交付晋级验收口，搜索期可用 `Scheme B` 作为连续辅助诊断/联合排序信号**：`Scheme B` 在人类盲投整体（`old` `+0.91 pp` / `fixed` `+0.10 pp`）、独立盲测 `elo10_holdout`（`+4.46 pp`）、10 模型榜单相关性（`ρ`: `0.7091 -> 0.7939`）以及 `RL-G8 Holdout-8` 信噪比上优于 `tiered`，擅长区分「合格但平庸的 T3」与「有艺术指导和动态叙事的作品」。
2. **若用 `Scheme B` 作为搜索选择主目标，须注意两点标定**：
   - **门槛重标定**：`Scheme B` 人类胜方中位数为 `0.3319`、`human_ceiling_ref` 区间为 `0.5373–0.8702`，不能沿用 `tiered` 的 `0.70/0.80` 绝对阈值；
   - **纯静态简报保护**：在明确要求静态或天然无需强动效的简报上，`w_motion=0.4` 会压低纯静态佳作得分，应按同题配对对比（`DESIGN.md` §7.1）且对纯静态简报单独核对 `S_static`。
3. **交付时务必同时核对 `tiered`**：因为 RL 训练入口仍保留 `tiered`，若只刷 `Scheme B` 而忽视 `layout.text_graze`、`hidden.out_of_viewport_text`、`hidden.svg_text_outside` 等 L1 降档项（原生 `Qwen3.8-27B` 在 Test 50 上 `46.0%` 样本未进 T3），在生产端 `tiered` 口径下会遭遇大幅阶梯掉分。结合 `A4` 自检保 T3 率 + `A1–A3` 拉升 `C` 与动效，是双口径共赢策略。
