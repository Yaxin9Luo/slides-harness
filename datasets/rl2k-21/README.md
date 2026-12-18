# `rl2k-21` 分层训练子集（Search / Dev / Test）

从 RL 训练集 `rl2k`（2,000 条已裁决 brief，与 `test50` 和 `pilot01` 零重叠）中按 [DESIGN.md](../../DESIGN.md) §3.1 的题型与载体分布抽样整理的 **21 条离线可测 Slides 查询集**：

- **分组结构**：`search`（7）/ `dev`（7）/ `test`（7）
- **组内同分布配平**：每组严格包含 **4 中文 + 3 英文**、**4 题带真实附件 + 3 题纯文字**，并均覆盖图文写真、数据报表、Canvas/SVG/CSS 交互、艺术/策展视觉、高密度文档、克制型企业/合规汇报、原理机制与 WebGL 7 类场景。
- **离线与篇幅边界**：全部符合 `<= 15` 页分布（固定 6–12 页与自由页混搭）；剔除了依赖外链 CDN 或联网检索的题目；仅保留 `instruction.md` 与原始 `material/` 附件（已去除评委缓存 `_text/` 目录，并清洗 checklist 内的本机路径 provenance）。

## 1. `search` 集（7 题 · 轨迹诊断与迭代发现）

| ID | 语言 | 页数 | 题型定位 | 附件 | L2 项数 | 题目摘要 |
| :--- | :-: | :-: | :--- | :--- | :-: | :--- |
| [`q20k-02038`](briefs/q20k-02038/instruction.md) | zh | 12 | `photo_and_doc` | `MOXIE-PIA24203.jpg`, `MOXIE-primary-readings.docx` | [18](checklists/q20k-02038.json) | 火星制氧装置 MOXIE 工程技术示范与系统取舍分享 |
| [`q20k-02034`](briefs/q20k-02034/instruction.md) | zh | 自由 | `data_report` | `Q3_workshop_data.xlsx`, `team_notes_Q3.txt` | [22](checklists/q20k-02034.json) | 社区自行车互助工坊 Q3 运营、旧件流转与伙伴复盘 |
| [`q20k-14033`](briefs/q20k-14033/instruction.md) | zh | 自由 | `interactive_canvas` | `ciphertext.txt`, `letter-frequency.json` | [14](checklists/q20k-14033.json) | 高中密码学互动课：Canvas 凯撒密码轮 + 频率分析 |
| [`q20k-22635`](briefs/q20k-22635/instruction.md) | zh | 10 | `art_svg` | 无 | [14](checklists/q20k-22635.json) | 中国传统窗棂榫卯几何美学（冰裂纹、步步锦原生 SVG） |
| [`q20k-04031`](briefs/q20k-04031/instruction.md) | en | 10 | `dense_clinical` | `symptom_chart.txt` | [18](checklists/q20k-04031.json) | 热衰竭 vs 热射病临床症状鉴别与现场急救指南 |
| [`q20k-03195`](briefs/q20k-03195/instruction.md) | en | 12 | `formal_executive` | 无 | [12](checklists/q20k-03195.json) | Q3 车队电动化与直流快充基建进度/预算偏差季度汇报 |
| [`q20k-03273`](briefs/q20k-03273/instruction.md) | en | 8 | `mechanism_webgl` | 无 | [20](checklists/q20k-03273.json) | 吉他弦共振驻波与谐波节点物理教学（无外链 WebGL） |

## 2. `dev` 集（7 题 · 候选版本筛选 / Screen）

| ID | 语言 | 页数 | 题型定位 | 附件 | L2 项数 | 题目摘要 |
| :--- | :-: | :-: | :--- | :--- | :-: | :--- |
| [`b16-soc-2019`](briefs/b16-soc-2019/instruction.md) | en | 6 | `photo_museum` | `back-colour.jpg`, `front-colour.jpg` (+2) | [16](checklists/b16-soc-2019.json) | 法国袖珍小提琴（pochette）博物馆多视角导读 |
| [`q20k-17126`](briefs/q20k-17126/instruction.md) | en | 自由 | `data_planning` | `retail_metrics.csv`, `traffic_rerouting.json` | [17](checklists/q20k-17126.json) | 历史市中心步行化改造交通改道与零售经济指标作品集 |
| [`q20k-06883`](briefs/q20k-06883/instruction.md) | en | 自由 | `interactive_canvas` | `planetary_initial_conditions.json` | [14](checklists/q20k-06883.json) | HTML5 Canvas 引力轨道逐帧计算与仿真编程教程 |
| [`q20k-07463`](briefs/q20k-07463/instruction.md) | zh | 自由 | `art_curatorial` | 无 | [15](checklists/q20k-07463.json) | 废弃炼钢厂冷却塔改建沉浸式环境声景艺术展策展档案 |
| [`q20k-15701`](briefs/q20k-15701/instruction.md) | zh | 自由 | `dense_clinical` | `moca_scoring.txt` | [18](checklists/q20k-15701.json) | 蒙特利尔认知评估量表（MoCA）防偏倚施测与画钟计分培训 |
| [`q20k-15605`](briefs/q20k-15605/instruction.md) | zh | 12 | `formal_compliance` | 无 | [16](checklists/q20k-15605.json) | 财务团队跨境转让定价与独立交易原则合规备忘录 |
| [`q20k-03252`](briefs/q20k-03252/instruction.md) | zh | 10 | `mechanism_engineering` | 无 | [14](checklists/q20k-03252.json) | 安全团队 OAuth 2.0 PKCE 授权码防劫持完整请求序列培训 |

## 3. `test` 集（7 题 · 冻结独立验收 / Confirm）

| ID | 语言 | 页数 | 题型定位 | 附件 | L2 项数 | 题目摘要 |
| :--- | :-: | :-: | :--- | :--- | :-: | :--- |
| [`b18-por-2678`](briefs/b18-por-2678/instruction.md) | zh | 自由 | `photo_editorial` | `red-kerchief.jpg` | [18](checklists/b18-por-2678.json) | 莫奈《红头巾》视觉观看短文（整幅/局部放大/上下文对照） |
| [`q20k-10621`](briefs/q20k-10621/instruction.md) | en | 12 | `data_engineering` | `intersection_throughput.csv` | [13](checklists/q20k-10621.json) | 城市四向交叉口逐时车流饱和度计算与绿灯配时培训 |
| [`b17-por-2418`](briefs/b17-por-2418/instruction.md) | zh | 12 | `interactive_svg_css` | `complete-asset-note.md`, `complete-back.svg` (+3) | [17](checklists/b17-por-2418.json) | 数字展览入口三层场景 CSS 横向视差动态插画与按钮演示 |
| [`q20k-09753`](briefs/q20k-09753/instruction.md) | en | 自由 | `art_brand` | 无 | [17](checklists/q20k-09753.json) | 独立日本 16oz 原色赤耳牛仔品牌互动发布页 |
| [`q20k-14811`](briefs/q20k-14811/instruction.md) | zh | 自由 | `dense_technical` | `network_waterfall_trace.txt` | [15](checklists/q20k-14811.json) | 前端关键渲染路径消除 CSS `@import` 串行阻塞与瀑布流分析 |
| [`q20k-20454`](briefs/q20k-20454/instruction.md) | en | 自由 | `formal_executive` | 无 | [13](checklists/q20k-20454.json) | CFO 致采购团队：铝材期货套期保值锁定毛利率风控政策 |
| [`q20k-16406`](briefs/q20k-16406/instruction.md) | zh | 自由 | `mechanism_webgl` | 无 | [12](checklists/q20k-16406.json) | 内联无外链 WebGL Shader 交互模拟散光角膜折射畸变 |

## 在任意机器上生成绝对路径 `registry.json`

仓库只保存相对路径的 [`registry.relative.json`](registry.relative.json)。在工作目录运行实验前（参考 `experiments/pilot01/prepare.py`），可将其物化为绝对路径的 `registry.json`：

```python
import json, pathlib

ds = pathlib.Path('datasets/rl2k-21').resolve()
rel = json.loads((ds / 'registry.relative.json').read_text())
abs_reg = {
    bid: {
        **entry,
        'brief': str((ds / entry['brief']).resolve()),
        'checklist': str((ds / entry['checklist']).resolve()),
    }
    for bid, entry in rel.items()
}
pathlib.Path('/tmp/rl2k-21.registry.json').write_text(json.dumps(abs_reg, ensure_ascii=False, indent=2) + '\n')
```
