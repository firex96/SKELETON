# Svelte 프론트 CI

대상은 ../svelte-frontend-skeleton이다. 이번 담당자가 Vue·Svelte에 동시에 반영하는 스켈레톤 전용 CI 설정이다. 파생 프로젝트는 CI를 각각 관리하며 기존 파생 반영·결함 조사 대상 없음. 백엔드 4종에 대한 검색과 제외 판정은 [설계 계획](설계_계획.md)에 있다.

.github/workflows/ci.yml에서 네 uses를 아래 GitHub 공식 릴리스의 전체 커밋 SHA로 고정하고 옆에 버전 주석을 단다. setup-java에 problem-matcher: true를 지정해 Java 오류 표시를 유지한다. README의 CI 안내와 CLAUDE.md의 구조 표에 고정 방식을 기록한다. 공통 규약 절은 바꾸지 않는다.

- [actions/checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) → `3d3c42e5aac5ba805825da76410c181273ba90b1` (두 곳)
- [actions/setup-node v7.2.0](https://github.com/actions/setup-node/releases/tag/v7.2.0) → `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` (한 곳)
- [actions/setup-java v6.3.0](https://github.com/actions/setup-java/releases/tag/v6.3.0) → `d1374f8ac74474200d16ef8ecee22c7ae7a51880` (한 곳)

모두 action.yml의 runs.using이 node24다. ubuntu-latest에서 main push와 pull_request, contents read, 양쪽 persist-credentials false, Node 24·pnpm 12.15.0·Temurin 21, 경로와 백엔드 ref 10cce0776ec7745daa69782c93b01c5815ce4012, 실행 순서·제한 시간을 유지한다. 앱·화면·API·프로필·생성 절차 변경 없음.
