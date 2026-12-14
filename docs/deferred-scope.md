# 독립 SPA의 관리 범위

Vue와 Svelte를 형제 경로에 준비해 두 저장소를 함께 관리한다. Svelte의 기존 유보 사유였던 로컬 소스 부재가 해소됐으며, 공개 원격은 등록 조건에서 제외했다. 이 문서의 대상 중 현재 유보한 저장소는 없다.

- `../vue-frontend-skeleton`은 Vue 3와 Nuxt 4, `../svelte-frontend-skeleton`은 Svelte 5와 SvelteKit을 쓴다.
- 두 저장소는 독립 Git 저장소다. 메타 저장소를 복제해도 프론트 소스는 포함되지 않는다. 각각의 소스를 위 경로에 준비하고 각 README의 설치 절차를 따른다.
- `bash scripts/frontend-contracts.sh`는 두 저장소가 모두 있어야 한다. UI 변경은 목업과 API 계약을 함께 검토한다. ASP.NET Core의 내장 SPA는 해당 저장소 절차를 유지한다.
