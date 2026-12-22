#!/bin/bash
# 그림 글자 전부 다시 만들기(8갈래)
set -o pipefail; cd "$(dirname "$0")/.."
printf '%s\n' ${@:-$(python -c "import sys;sys.path[:0]=['tools'];import ko_gfx;print(*ko_gfx.J)")} | tr -d '\r' | xargs -P 8 -I{} sh -c 'python tools/ko_gfx.py {} > work/ko/{}.log 2>&1 || echo "실패 {}"'
grep -h -B1 "합침\|좁힘\|Error" work/ko/*.log
