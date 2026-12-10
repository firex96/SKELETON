# 기획서 — batch (`../spring-batch-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 보안·결함 수정 (설계 계획 §3)

## 1. 요구사항

[`기획서_public-api.md`](기획서_public-api.md) 의 P8 만 적용한다. 응답 문장 필드 이름이 `message` 다. P1~P7 은 해당 없음.

## 2. 4xx 경고 로그

- `GlobalExceptionHandler.respond` 의 4xx 로그: `{코드} {예외 클래스 이름}: {응답 message}`. 5xx 는 지금처럼 스택.
- 경로 변수 형 변환 실패(`MethodArgumentTypeMismatchException`)·본문 형식 오류(`HttpMessageNotReadableException`)처럼 예외 메시지에 입력값이 들어가는 4xx 도 로그에는 응답 `message` 만 남는다.
- 응답 본문(`message`·`details`)은 바뀌지 않는다.

## 3. 문서 요구사항

| 파일 | 내용 |
|---|---|
| `CLAUDE.md` 예외 처리 절 | 「로그는 `respond` 한 곳 — 4xx `warn`(응답 문장만), 5xx `error`(스택)」 |
