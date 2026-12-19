# Q14 · 冻结实验包

保持 Q13 的艺术与视觉复验，另加主体连续运动、几何与遮挡检查。与 Q13 分开使用。未包含任何样本、日志、评审或授权信息。

在解压目录执行 `python3 prepare.py` 校验指纹。用下面的命令在包外生成一个独立任务。输入目录应有 instruction.md 和可选的 material 文件夹。JOB 需要是尚未创建的目录。

```sh
python3 prepare.py --brief "$BRIEF" --out "$JOB"
```

工作目录为 `$JOB/work`，把 `$JOB/system.md` 追加到原生系统提示，完整输入是 `$JOB/input.txt`，已含交付要求。四份 Skill 位于工作目录的 `.claude/skills/`。不要把说明、版本、历史成片或评分记录放入工作目录。用 `--arm B6` 或 `--arm H0` 可在另一个新目录准备纯提示或原生对照。准备阶段完全离线。

评测环境为官方 Qwen3.8-27B、Claude Code High，原生 Write、Read、Edit、Glob、Grep、Bash 工具，Bash 自动允许 python3 子命令。Python 3 可用 Playwright 与 Pillow，CHROME_HEADLESS 指向离线 Chrome for Testing 159.0.8154.107。输出入口为 `work/output/index.html`，只交付 output 目录。生成需使用单独受控环境与模型账号，保持原生执行循环。不要向执行模型暴露评审或其他密钥。
