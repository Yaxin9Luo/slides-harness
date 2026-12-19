# Q14 · 公司侧 Test 50

使用 **`q14-search06`** 标签中的 [Q14 冻结包](README.md)。公司侧提供 Test 50 题集和 Qwen3.8-27B 兼容网关。准备脚本离线运行，不调用模型。

## 1. 获取和校验

已有仓库时可在对应标签的干净检出中执行最后一行。独立下载可用下面的命令。

```sh
git clone --branch q14-search06 --depth 1 https://github.com/Yaxin9Luo/slides-harness.git slides-harness-q14
cd slides-harness-q14
python3 harness/q14/prepare.py
```

预期输出为 `Verified Q14 afaa92d0b8a8506c24a716195463c43b0b259e6077cd3ab813ecc72ed673a04a`。指纹与设置见 [manifest.json](manifest.json)。包内含[系统追加提示](system.md)、[艺术指导](skills/slides-art/SKILL.md)、[主体与动效](skills/slides-motion/SKILL.md)、[视觉复验](skills/slides-visual-check/SKILL.md)和[程序化检查](skills/slides-mechanical-check/SKILL.md)。

## 2. 每题创建独立工作目录

在仓库根目录执行。给每题设置两个绝对路径。输入目录 `BRIEF` 含 UTF-8 原文 `instruction.md`，可选附件放入 `material/`。目标目录 `JOB` 放在仓库和输入目录外，使用尚未创建的新目录。

```sh
python3 harness/q14/prepare.py --arm Q14 --brief "$BRIEF" --out "$JOB"
```

|交给公司执行器的内容|用途|
|---|---|
|`$JOB/work`|Claude Code 工作目录，每题新会话。四份 Skill 已位于 `.claude/skills/`。|
|`$JOB/system.md`|原样追加到 Claude Code 原生系统提示。|
|`$JOB/input.txt`|完整用户输入。已拼接 [delivery.txt](delivery.txt)，避免网关重复追加。|
|`$JOB/work/material/`|如有附件，按原目录结构提供。|
|`$JOB/work/output/index.html`|离线演示入口。连同整个 `output/` 目录送评，保留相对路径。|

仅向执行模型提供本题输入、附件、追加提示和四份 Skill。不要混入其他项目的配置、全局 Skills、评审规则、历史成片或答案。自检代码由模型自行编写、执行和复验，保持原生工具与执行循环，无附加 Hook 或外部代修。

## 3. 生成设置

可直接接公司执行器。原实验使用官方 `qwen/qwen3.8-27b` 和 Claude Code High，内部模型标识按公司网关映射。记录模型快照、路由、推理强度、上下文限制及工具权限。确认网关支持工具调用和读图回传。

下面是单题调用示例，会消耗公司模型额度。预先接好公司网关，在隔离环境中设置 `MODEL`，导出 `CHROME_HEADLESS` 指向离线 Chrome for Testing 159.0.8154.107，并让 PATH 中的 `python3` 可用 Playwright 与 Pillow。不要向生成进程提供评审密钥，原始事件仅留在受控环境。

```sh
(
  set -eu
  cd "$JOB/work"
  test -x "$CHROME_HEADLESS"
  test ! -e "$JOB/events.jsonl"
  claude -p --safe-mode --model "$MODEL" --effort high \
    --permission-mode acceptEdits \
    --tools 'Write,Read,Edit,Glob,Grep,Bash' \
    --allowedTools 'Write,Read,Edit,Glob,Grep,Bash(python3 *)' \
    --append-system-prompt "$(cat "$JOB/system.md")" \
    --output-format stream-json --verbose --no-session-persistence \
    < "$JOB/input.txt" > "$JOB/events.jsonl"
)
```

本地生成没有人工时限，单题生成中位数约 41 分钟，两份超过一小时。如内部平台有硬限制，记录实际限制并单列截断情况。下方评审时限仅适用于交付后的评分。

## 4. 评审与汇总

- 使用[方案 B 参数](../../experiments/calibration/scheme-b.json)和 [reward agent 固定提交](https://github.com/Yaxin9Luo/generative-reward-agent/tree/31e2e9543bec9ceadf96db105a182413109c40d5)。主指标为 `continuous_scalar`，分层分作对照。L3 v33，官方 DeepSeek V4.1 Flash，low，采集配置 `slides-eval-b-v1`。评审总看门狗 3300 秒，L3 总计 1800 秒，单部分 900 秒。
- 锁定 Test 50，每题一次。报告交付率、全量均分、达到 0.700 的题数、严重缺陷、静态、艺术指导 C、动效、分项有效样本数与耗时。未交付计零。基础设施故障另记，保留原件，只在同一成片上补评，单列缺评数。不要按分数重抽或拼接不同版本的最高分。
- 本次只需 Q14。若已有同题对照，确认模型、网关、输入与评审配置一致，再报告配对均差和胜负。Q13 仍在 [harness/q13](../q13/README.md)。`--arm B6` 和 `--arm H0` 仅用于独立的对照目录。
- 本地 11 份均交付，连续均分 0.633，合并 Dev 七题 0.618。Q14 仍为实验候选，Test 50 结果请单独记录。
