# 如何复现这次小样本试跑

用独立的运行目录，模型在空工作目录中只收到一个 brief。两个题目和用于奖励的 checklist 在生成前编写，结果属于自拟的冒烟测试。两个题目都要求四页英文、离线 HTML、1920×1080 舞台和键盘导航。Checklist 只覆盖部分内容和结构要求，L2 满分不保证实现了每一种交互。评审使用奖励仓库的现有逻辑。

## 环境与隔离

- 本机 macOS，Claude Code 2.1.348、Claude Max 登录态，Python 3.12、Playwright 1.62.0、Chromium Headless Shell 151.0.7922.34 build 1234、Pillow、NumPy、PyYAML、Node、GNU timeout。字体为 host，正式实验前应和 RL 端对齐。
- 奖励仓库使用 `rl-rewards` 上的 `5aeebf5`、scorer `2026-11-10.37`。默认 tiered、V3.3、auto，L2 文本与 L3 静态、动态评审使用官方 DeepSeek API，DSH 0.2.1-rc.2，low。不得省略 judges 文件的 official 配置。L2、L3 可并行，分段时间不可相加估计墙钟。
- 首次试跑的运行目录为 `~/slides-harness-runs/pilot01`。下列命令复用其隔离环境。若需重建，准备 `runtime/.venv` 和 `runtime/node_modules`，分别装上述 Python 包和 `@deepseek-ai/dsh@0.2.1-rc.2`。在同一用户下安装匹配的 Playwright chromium-headless-shell。若换机需检查 grade.sh 的浏览器路径。
- 运行时使用 safe-mode、acceptEdits、六种内置工具及 Python 命令白名单，无额外 prompt、Skill、Hook 或辅助工具。这是受控 H0，存在工具权限拦截。safe-mode 不构成工作目录沙箱。仅在可信任务中使用，正式批量前隔离挂载模型工作区和评分目录。若后续依赖自动发现 Skills，先验证加载方式并在相同启动条件重跑 H0。
- 原始事件和评审文件保留在运行目录，可能含输入、代码和内联图片。仓库只收录对比页、脱敏统计、成片和评审图片。凭证通过仅评审进程可用的环境配置传入，不要将密钥写进命令、运行元数据或仓库。订阅回执的 API 标价不能当作实际扣款。

## 手动重放一条

在本目录中执行。下列示例会消耗订阅额度和少量评审 API。先确保当前 shell 没有会改写 Claude 路由的环境变量。

```bash
BASE="$HOME/slides-harness-runs/pilot01"
RUN="$HOME/slides-harness-runs/replay-$(date +%s)"
PY="$BASE/runtime/.venv/bin/python3"
"$PY" prepare.py "$RUN" "$HOME/Desktop/generative-reward-agent" "$BASE/runtime"
bash "$RUN/generate.sh" sa
# 仅在评分阶段指向本机受保护、只含官方 API key 的临时文件
DEEPSEEK_KEY_FILE="$PRIVATE_JUDGE_FILE" bash "$RUN/grade.sh" sa
"$PY" report.py "$RUN" "$RUN/review"
```

任务后缀 a 为夜间传粉，b 为城市雨洪。前缀 s 为 Sonnet 5 High，h 为 Haiku 4.5 默认，空前缀为 Opus 5.5 High。初次 Opus 由订阅默认解析，复现脚本已显式锁定。每个编号在同一目录只生成一次，默认 1200 秒硬超时。复跑评分需另设工作目录，单列失败和重试，不能选最好的一次。

打开 `review/index.html`。对照 `events-*.jsonl` 的实际模型、工具顺序、返回码和结果用量，确认 `eval-*/reward.json` 的 scorer、masked、tier、timing 和 R，再查 `l3.json` 中的分项与证据。图像来自 `check/shots/output` 和 `check/runtime/output`，仅供 Meta Agent 使用。报告中的工具数按请求计，包括被拒绝的操作。读图只统计成功的 Read 图像操作，并不覆盖所有可能的视觉检查。结果缺测时保留空值。

## 低层失败后的独立诊断

本次只对 sb 追加了设计诊断。原始评审目录不动，指向相同的成片、brief 和 judges 文件。只有已完成正式评分且确有诊断价值时再做这一步。

```bash
DEEPSEEK_KEY_FILE="$PRIVATE_JUDGE_FILE" bash "$RUN/grade.sh" sb diag-sb l3_only
"$PY" report.py "$RUN" "$RUN/review"
```

对照页会把额外分项放在对应成片下，保持主表中被跳过的 L3 为空。诊断开销另计。主表总分只取 eval 目录的正式结果。
