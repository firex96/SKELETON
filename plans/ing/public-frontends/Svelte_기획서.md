# Svelte 프론트엔드

## 적용 범위

스캐폴딩은 스켈레톤 전용이다. [공통 계약](공통_계약.md)의 규약과 결함 수정은 도입 구현자가 이번 작업에서 Vue와 함께 적용한다. 기존 파생 대상 없음.

[화면 목업](화면_목업.html)에 따라 SvelteKit 3의 Svelte 5 CSR SPA로 구성한다. src/routes의 루트 +layout.ts는 이동마다 url을 읽고 SessionGate와 같은 가드 판정을 쓴다. 실제 페이지와 오류 화면을 구분한다. src/lib/app/runtime.ts에서 API와 세션을 조립한다.

- 로그인은 Superforms SPA 모드와 Zod를 사용한다. 202 수신 시 비밀번호를 비우고 같은 페이지의 2차 인증으로 전환한다. 성공한 후에만 복귀한다.
- 내 정보에서 상품 ID로 src/routes/(app)/products/[id]/+page.svelte에 진입한다. createQuery 옵션을 만들 때 ID를 한 번 읽고 키와 조회 함수에 공유한다. 재시도 시점에 변경된 getter를 다시 읽지 않는다. 프로필 갱신 후 사용자 쿼리를 무효화한다.
- pnpm dev는 localhost 4110, pnpm preview와 Playwright는 4111을 쓴다. Vite 플러그인이 localbuild를 local로 변환하고 검증한 설정을 virtual:app-config로 제공한다. sync와 타입 검사는 프로필 없이 가능하며 빌드는 명시적 프로필이 필요하다. adapter-static의 build가 배포 대상이다.
- tests/unit과 tests/component에서 폼·세션 반응성·가드와 공통 계약을 확인하고 [테스트 시나리오](테스트_시나리오.md)를 독립 실행한다.
