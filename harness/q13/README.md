# Slides Harness · Q13

**冻结评测版，供公司侧 Test 50 复核。暂未晋级为正式版。**

[Dev 汇总](dev.json) · [运行配置与摘要](manifest.json) · [系统提示](system.md) · [艺术指导](skills/slides-art/SKILL.md) · [视觉复验](skills/slides-visual-check/SKILL.md)

## 交给公司侧运行

固定 Git 标签 `q13-dev01`。Q13 的组合 SHA-256 为 `fa233655a4ef9c8759b304a2665941a1cd22a439b520285b62975df0c3161177`。在解包目录外创建独立任务，只把系统提示追加给原生 Claude Code，将两份 Skill 放在工作区的 `.claude/skills/` 下。无需额外 Hook 或工具。模型自行写代码、渲染、读图、修复和复查。

在仓库根目录，先用 Python 3 校验包。准备任务不联网，不安装依赖，不会请求模型。每题需要原文 `instruction.md`，可附 `material/`。运行前设好两个绝对路径，`BRIEF` 指向该题输入目录，`JOB` 指向尚不存在的任务目录，放在仓库和输入目录之外。

```sh
PACK="$PWD/harness/q13"
python3 "$PACK/prepare.py"
python3 "$PACK/prepare.py" --arm Q13 --brief "$BRIEF" --out "$JOB"
```

- 给模型的输入是 `$JOB/input.txt`，由原文和共同交付要求 `delivery.txt` 拼接而成。若公司运行器已拼接同一份要求，只拼一次。
- 追加提示取 `$JOB/system.md`。工作目录必须是 `$JOB/work`。交付入口是 `$JOB/work/output/index.html`，资源都放在 `output/`。只将交付目录交给评审。
- 可在独立目录用 `--arm B6` 重建同题基线，仅追加 [B6 原文](comparison/B6.md)。`--arm H0` 不追加系统提示，不带 Skill。两个对照使用同一份交付要求。切勿复用已有会话或带有其他项目 Skill 的目录。

### 复现实验的执行设置

本次通过 OpenRouter 运行官方 `qwen/qwen3.8-27b`，Claude Code High。公司侧可接自己的兼容网关，记录模型快照、实际路由、推理强度、上下文限制和工具权限。切换供应商后先验证图像回传和工具调用。网关需要提供 Claude Code 可用的接口。只支持其他协议时使用公司现有适配层。不要将账号或密钥写入题面、仓库和交付目录。

以下为单份 Q13 的调用示意，执行会消耗模型额度。需预先接好公司网关、配置模型标识 `MODEL` 和浏览器可执行文件 `CHROME_HEADLESS`，并让 PATH 中的 `python3` 提供 Playwright 与 Pillow。浏览器需支持离线渲染。公司运行器若已实现这些设置，可直接使用上面的任务目录。

```sh
(
  set -eu
  cd "$JOB/work"
  test -x "$CHROME_HEADLESS"
  claude -p --safe-mode --model "$MODEL" --effort high \
    --permission-mode acceptEdits \
    --tools 'Write,Read,Edit,Glob,Grep,Bash' \
    --allowedTools 'Write,Read,Edit,Glob,Grep,Bash(python3 *)' \
    --append-system-prompt "$(cat "$JOB/system.md")" \
    --output-format stream-json --verbose --no-session-persistence \
    < "$JOB/input.txt" > "$JOB/events.jsonl"
)
```

该命令须在有目录与网络隔离的工作环境运行。模型执行的代码不应能读取评审凭据。事件记录仅留在受控环境。若直接接已有框架，保持原生执行循环，记录模型是否看到了两份 Skill 的完整正文和图片。工具名本身不足以证明已读或未读。

## 验收范围

Search 上 Q13 曾取得四题平均 0.6073。以下为另一组 Dev 题的结果。四题均分是含未交付零分的主指标。右侧分层和视觉分项为有测量值的均值，具体样本数见 [dev.json](dev.json)。

|Dev|交付|四题均分|达到 0.70|有效评审|分层|静态|艺术指导|动效|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|B6|4/4|0.4260|0/4|4/4|0.7492|0.4482|0.3654|0.4962|
|Q13|3/4|0.3103|1/4|3/4|0.6573|0.5822|0.5214|0.3470|

Q13 相对 B6 的配对均差 -0.1156，1 胜 0 平 3 负。去掉增益最大的一题后均差 -0.2870。四题无法确定 50 题的均分。 Q13 有 1 份没有交付有效入口，已按零分保留，没有补抽。 当前没有公司侧 Test 50 成绩。

两版均交付的三题中，Q13 平均 0.4138，B6 平均 0.3685。该子集不含未交付题，不能用于晋级。同题视觉分项的 Q13 减 B6 分别是静态 +0.1668、艺术指导 +0.2051、动效 −0.1063。按未舍入值计算，假设未交付一题取得满分，其余三题固定不变，四题均分最多为 0.5603。该试算仅说明交付失败不能解释全部差距。

7 份交付均已取得有效评审。一次 L3 返回的评审证据超长导致无效结果，归档原件后仅对同一成片补评了一次，前后文件哈希一致。所有有效成绩均已用冻结评分器复算。记录的耗时与工具次数包含未交付轨迹，不能据此判断效率提升。

- Search 的四题曾参与候选选择，Dev 是冻结后另四题的独立比较。每题每版一次，均分等权。未交付按 0 计，缺评与基础设施失败另记。视觉均差仅用两边都有有效视觉分的同题，艺术指导已计入静态。时间和成本不参与质量排序。
- 以[方案 B](../../experiments/calibration/scheme-b.json)的 `continuous_scalar` 为主指标，同报分层分。评审使用 [generative-reward-agent 固定提交](https://github.com/Yaxin9Luo/generative-reward-agent/tree/31e2e9543bec9ceadf96db105a182413109c40d5)，L3 v33、官方 DeepSeek Flash、low、`slides-eval-b-v1`，Chrome for Testing 159.0.8154.107。生成没有人工时限。评审总看门狗 3300 秒，L3 总窗口 1800 秒，单部分 900 秒。
- 组合摘要由 `manifest.json` 的 `components` 字段按 Python `json.dumps(..., sort_keys=True)` 的默认分隔符编码后计算。脚本逐一校验原文。纳入模型的仅为路由 v100、艺术指导 v106、视觉复验 v1，比较臂和交付要求单独校验。
- Test 50 留给公司侧。锁定题集、一次生成规则和评审快照，报告全部 50 份的平均分、交付率、分数分布及分项有效样本数。若需要测量相对提升，在同一网关、同一题面和材料上使用配对基线，分别报告均差、胜负和严重缺陷。不要将不同版本按题拼接、用交付成功子集替代全样本或用 Test 50 逐题调参。
