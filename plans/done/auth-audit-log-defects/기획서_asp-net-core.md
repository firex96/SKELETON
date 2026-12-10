# 기획서 — asp-net-core (`../asp-net-core-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 보안·결함 수정 (설계 계획 §3). Kotlin 3종과 같은 결함 클래스의 수동 대조 반영이다.

## 1. 요구사항

| ID | 요구사항 |
|---|---|
| A1 | 4xx 경고 로그에 예외 메시지·예외 객체가 남지 않는다. 최소 API 바인딩 실패(`Failed to bind parameter "int id" from "abc".`)처럼 메시지에 입력값이 들어가는 `BadHttpRequestException` 도 같다 |
| A2 | 4xx 경고 로그에는 에러 코드와 응답 `detail` 이 될 문장(업무 예외 메시지, 프레임워크 4xx 는 없음)만 남는다 |
| A3 | 5xx 는 지금처럼 `LogError(exception, …)` 로 스택을 남긴다 |
| A4 | 응답 ProblemDetails 는 바뀌지 않는다 |
| A5 | 패스키 등록 확인 실패(400)의 경고 로그에는 실패 종류(`attestation.Failure` 의 예외 타입 이름)만 남고, 예외 객체·예외 메시지는 남지 않는다 |

## 2. 해당 없음

- 소셜 콜백: `ExternalLoginEndpoints.CallbackAsync` 가 이미 실패를 `/login?error=…` 로 리다이렉트한다.
- 감사 로그 길이·토큰 소유: 감사 테이블과 introspect·revoke 엔드포인트가 없다.

## 3. 문서 요구사항

| 파일 | 내용 |
|---|---|
| `README.md` 「에러 응답」 | 「기술 정보는 로그에만 남는다」 문장을 「5xx 의 기술 정보는 로그에만 남는다. 4xx 로그는 코드와 사용자 문장만 — 예외 메시지는 입력값을 담을 수 있어 남기지 않는다」로 |
| `Common/Web/GlobalExceptionHandler.cs` 클래스 주석 | 같은 문장 |
| `Common/Web/PasskeyEndpoints.cs` `AddAsync` 주석 | 「확인 실패 로그에는 실패 종류만 — 예외 메시지는 브라우저가 보낸 자격 증명 내용을 담을 수 있다」 |
