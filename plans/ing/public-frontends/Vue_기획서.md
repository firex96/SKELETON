# Vue 프론트엔드

## 적용 범위

스캐폴딩은 스켈레톤 전용이다. [공통 계약](공통_계약.md)의 규약과 결함 수정은 도입 구현자가 이번 작업에서 Svelte와 함께 적용한다. 기존 파생 대상 없음.

Nuxt 4의 Vue 3 CSR SPA로 구성한다. app/pages에서 [화면 목업](화면_목업.html)에 맞춰 화면 컴포넌트를 연결하고 app/middleware/auth.global.ts와 SessionGate가 같은 가드 판정을 쓴다. 실제 라우터에서 일치한 페이지와 오류 화면을 구분한다. app/core/runtime.ts에서 API와 세션을 조립한다.

- 로그인은 vee-validate와 Zod를 사용한다. 202 수신 시 비밀번호를 비우고 같은 페이지의 2차 인증으로 전환한다. 성공한 후에만 복귀한다.
- 내 정보에서 상품 ID로 app/pages/products/[id].vue에 진입한다. useProduct는 computed 안에서 ID를 한 번 읽어 키와 조회 함수에 공유한다. 프로필 갱신 후 사용자 쿼리를 무효화한다.
- pnpm dev는 localhost 4120, pnpm preview와 Playwright는 4121을 쓴다. 프로필은 Nuxt envName으로 고르고 appConfig에 검증된 값만 전달한다. nuxi prepare와 타입 검사는 프로필 없이 가능하며 generate는 명시적 프로필이 필요하다. .output/public이 배포 대상이다.
- tests/unit과 tests/component에서 폼 어댑터·세션 반응성·가드와 공통 계약을 확인하고 [테스트 시나리오](테스트_시나리오.md)를 독립 실행한다.
