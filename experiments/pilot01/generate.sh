#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
base=$PWD
x=$1
case "$x" in ha|hb) args=(--model claude-haiku-4-5);;
  sa|sb) args=(--model claude-sonnet-5 --effort high);;
  a|b) args=(--model claude-opus-5-5 --effort high);;
  *) echo "Expected sa, sb, ha, hb, a or b" >&2; exit 2;; esac
test ! -e "start-$x" || { echo "Use a fresh run directory" >&2; exit 1; }
unset DEEPSEEK_API_KEY DEEPSEEK_KEY_FILE
cd "run-$x"
export PATH="$base/runtime/.venv/bin:$PATH"
date +%s > ../start-$x
timeout -k 10 1200 claude -p --safe-mode "${args[@]}" --permission-mode acceptEdits --tools 'Write,Read,Edit,Glob,Grep,Bash' --allowedTools 'Write,Read,Edit,Glob,Grep,Bash(python3 *),Bash(python *)' --output-format stream-json --verbose --no-session-persistence < "../brief-${x: -1}/instruction.md" > "../events-$x.jsonl" 2> "../err-$x.log" || { echo $? > ../exit-$x; date +%s > ../end-$x; exit 1; }
date +%s > ../end-$x
