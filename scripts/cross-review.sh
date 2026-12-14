#!/usr/bin/env bash
# Claude 주 담당의 산출물 검토 한 표만 실행한다. 계획과 두 독립 검토는 기존 공용 게이트가 맡는다.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 2
source "$HOME/.claude/scripts/cr-lane.sh" || exit 2
if [[ "$(cr_lane_main "$PWD")" != claude ]]; then
  echo "Claude 주 담당 저장소에서만 실행할 수 있습니다." >&2
  exit 12
fi
case "${1:-}" in
  design|code) exec python3 -I scripts/claude-review.py "$@" ;;
  *) echo "사용법: bash scripts/cross-review.sh design plans/ing/<slug> | code --plan <구현_설계.md> [--repo ../형제] -- <파일...>" >&2; exit 2 ;;
esac
