#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
R=$PWD
G=REWARD_CHECKOUT
export PATH="$R/runtime/.venv/bin:$R/runtime/node_modules/.bin:$PATH"
export CHROME_HEADLESS=$(find "$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1234" -name chrome-headless-shell -type f |head -1)
export DSH_BIN="$R/runtime/node_modules/.bin/dsh" DEEPSEEK_KEY_FILE="${DEEPSEEK_KEY_FILE:?missing}" DSH_TIMEOUT=300 REWARD_DEADLINE_SEC=600
x=$1
case "$x" in ha|hb|sa|sb|a|b) ;; *) exit 2;; esac
test ! -e "$R/${2:-eval-$x}" || { echo "Choose a new work directory" >&2; exit 1; }
cd "$G"
python3 scripts/reward.py "$R/run-$x/output" --brief "${x: -1}" --registry "$R/registry.json" --judges "$R/judges.json" --work "$R/${2:-eval-$x}" --l3 v33 --scoring "${3:-tiered}"
