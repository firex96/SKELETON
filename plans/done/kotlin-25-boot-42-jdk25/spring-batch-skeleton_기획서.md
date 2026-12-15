# spring-batch-skeleton 갱신

스켈레톤 전용 변경이다. 기존 파생 대상 없음. [공통 계약](공통_계약.md)과 [테스트 시나리오](테스트_시나리오.md)를 적용한다.

build.gradle.kts의 Kotlin 2.5.0, Spring Boot 4.2.0, Java 25와 .github/workflows/ci.yml의 Temurin 25를 맞춘다. README.md·CLAUDE.md의 실행 버전 및 지원 범위를 고친다. Spring Batch는 Boot 관리 버전으로 유지한다. 샘플 Job 수동 실행, 재실행과 DB 라우팅을 검증한다.
