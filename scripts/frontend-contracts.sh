#!/usr/bin/env bash
# 공통 파일과 계약 테스트의 선언을 대조한다. 실행 여부는 각 저장소의 테스트에서 검증한다.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
from pathlib import Path
import re

vue = Path('../vue-frontend-skeleton')
svelte = Path('../svelte-frontend-skeleton')
errors = []

def compare(a, b):
    if a.read_bytes() != b.read_bytes():
        errors.append(f'내용 불일치: {a}, {b}')

for path in ['tests/contract-cases.md', '.github/workflows/ci.yml',
             'scripts/ci-e2e.sh', 'scripts/preview.mjs',
             *[f'config/application-{p}.yml' for p in ('local', 'dev', 'staging', 'prod')]]:
    compare(vue / path, svelte / path)

left, right = vue / 'app', svelte / 'src/lib'
paths = {'config/profile-schema.ts', 'auth/routes.ts', 'auth/sign-in.ts',
         'auth/decide-route.ts', 'auth/session-reset.ts', 'auth/token-store.ts',
         'auth/refresher.ts', 'auth/guard.ts', 'api/client.ts'}
for base in (left, right):
    paths.update(str(p.relative_to(base)) for p in base.glob('api/*.ts'))
for path in sorted(paths):
    compare(left / path, right / path)

def conventions(path):
    header = '## 프론트 공통 규약'
    body = path.read_text().split(header, 1)[1].split('\n## ', 1)[0].strip()
    if not body:
        raise ValueError(path)
    return body

baseline = conventions(vue / 'CLAUDE.md')
for repo in (vue, svelte):
    for path in ['CLAUDE.md', '.claude/rules/conventions.md']:
        if conventions(repo / path) != baseline:
            errors.append(f'공통 규약 불일치: {repo / path}')
    cases = (repo / 'tests/contract-cases.md').read_text()
    expected = re.findall(r'^\|\s*(FE-[A-Z0-9]+-\d+)\s*\|\s*(unit|component|e2e)\s*\|', cases, re.M)
    if not expected or len(expected) != len(dict(expected)):
        errors.append(f'{repo} 계약 목록이 비었거나 중복됨')
    found = set()
    for level in ('unit', 'component', 'e2e'):
        pattern = '*.e2e.ts' if level == 'e2e' else '*.test.ts'
        for path in (repo / 'tests' / level).rglob(pattern):
            for case in re.findall(r"""^\s*test\(\s*['"](FE-[A-Z0-9]+-\d+)\s""", path.read_text(), re.M):
                found.add((case, level))
    if set(expected) != found:
        errors.append(f'{repo} 계약 ID 또는 테스트 층 불일치: {sorted(set(expected) ^ found)}')
    print(f'{repo} 계약 {len(expected)}건, 구현 {len(found)}건')
if errors:
    raise SystemExit('\n'.join(errors))
PY
