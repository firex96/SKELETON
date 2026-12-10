# 기획서 — internal-api (`../spring-boot-internal-api-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 보안·결함 수정 (설계 계획 §3)

## 1. 요구사항

[`기획서_public-api.md`](기획서_public-api.md) 의 P8 만 적용한다. P1~P7 은 해당 없음 — internal-api 에는 소셜 로그인·감사 로그·OAuth2 엔드포인트가 없다.

## 2. 4xx 경고 로그

- `GlobalExceptionHandler.respond` 의 4xx 로그: `{구분 코드} {예외 클래스 이름}: {응답 reason}`. 5xx 는 지금처럼 스택.
- 응답 본문은 바뀌지 않는다.

## 3. 문서 요구사항

| 파일 | 내용 |
|---|---|
| `CLAUDE.md` 「5. Exception Handling Pattern」 | 「Logging happens in one place, `respond` — 4xx `warn` (response text only; the exception message may carry rejected input), 5xx `error` (stack trace)」 (기존 영문 서술 유지) |
