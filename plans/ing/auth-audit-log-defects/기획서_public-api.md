# 기획서 — public-api (`../spring-boot-public-api-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 보안·결함 수정 (설계 계획 §3)

## 1. 요구사항

| ID | 요구사항 |
|---|---|
| P1 | 소셜 콜백(`GET /auth/oauth2/{provider}/callback`)의 로그인 처리가 실패하면 브라우저는 JSON 오류가 아니라 콜백 페이지 리다이렉트를 받는다 |
| P2 | 리다이렉트 쿼리의 `error_description` 은 고정 문장이고 예외 메시지·provider 오류 원문이 들어가지 않는다 |
| P3 | 로그인 처리가 실패하면 세션 로그인도, 2차 인증 대기 상태도 만들지 않는다 |
| P4 | 미연동 소셜 계정의 실패 감사는 지금처럼 커밋되고, JSON 소셜 로그인(`POST /auth/oauth2/{provider}/login`)은 지금처럼 401 이다 |
| P5 | 감사 로그 저장은 입력 문자열 길이 때문에 실패하지 않는다. 긴 로그인 ID 의 로그인 실패는 401 이고 실패 감사·실패 기록이 남는다 |
| P6 | `introspect` 는 인증된 클라이언트에 발급되지 않은 토큰을 inactive 로 답한다 |
| P7 | `revoke` 는 다른 클라이언트에 발급된 토큰을 폐기하지 않고 400 `invalid_request` 로 답한다. 알 수 없는 토큰은 지금처럼 200 이다 |
| P8 | 4xx 경고 로그에는 응답 `reason` 만 남는다. 검증 실패·형 변환 실패의 입력값이 로그에 남지 않는다 |

## 2. 소셜 콜백 실패 응답 (P1~P4)

리다이렉트 대상은 지금의 실패 리다이렉트와 같은 `BrowserSecurityPaths.DEMO_CALLBACK` 이다.

| 로그인 처리 결과 | 리다이렉트 쿼리 `error` | `error_description` | 로그 |
|---|---|---|---|
| 미연동 소셜 계정 | `social_account_not_linked` | `연동되지 않은 소셜 계정입니다. 먼저 계정에 소셜 로그인을 연동해주세요.` | warn — provider·`error` 만 |
| 그 밖의 업무 예외 4xx — 계정 잠금 423, 차단 IP 403, 비활성 사용자 401, provider 토큰·사용자 정보 조회 실패(`SocialAuthBizService` 가 401 `AuthenticationException` 으로 감싼다) | `login_failed` | `소셜 로그인에 실패했습니다.` | warn — provider·`error` 만 (provider 실패 원인은 `SocialAuthBizService` 가 이미 error 로그·실패 감사로 남긴다) |
| 5xx 업무 예외, 업무 예외가 아닌 예외 (Redis·DB 장애 등 예상하지 못한 오류) | `server_error` | `일시적인 오류로 로그인하지 못했습니다.` | error — 스택 |
| 성공 | (지금과 같음) 세션 로그인 후 쿼리 없이 리다이렉트 | — | — |
| 2차 인증 필요 | (지금과 같음) 2단계 화면으로 리다이렉트 | — | — |

- 기존 실패 리다이렉트(`invalid_state`·`missing_code`·provider 가 준 `error`)는 바뀌지 않는다.
- provider 통신 실패를 `server_error` 로 따로 구분하지 않는다. 지금 계약(JSON 소셜 로그인에서 401)을 유지하고, 브라우저에는 같은 `login_failed` 를 보낸다.
- 데모 콜백 페이지 안내와 문서의 콜백 실패 코드 목록에 세 코드를 더한다.

## 3. 감사 로그 길이 (P5)

| 컬럼 | 길이 (DDL `V1__create_auth_schema.sql` `audit_logs`) |
|---|---|
| `event_category` | 50 |
| `username` | 100 |
| `ip_address` | 45 |
| `user_agent` | 500 |
| `resource_type` | 50 |
| `resource_id` | 100 |
| `action` | 50 |
| `description` | 1000 |
| `failure_reason` | 500 |
| `session_id` | 64 |
| `client_id` | 64 |

- 저장 직전에 앞에서부터 컬럼 길이만큼 남긴다. 자른 끝이 서로게이트 쌍의 앞쪽 반이면 그 글자를 버린다.
- `old_value`·`new_value`(TEXT)·`event_type`·`result`(enum) 는 대상이 아니다.
- 감사 조회 API 응답은 바뀌지 않는다 (저장된 값이 잘렸을 뿐).

## 4. 토큰 소유 확인 (P6·P7)

| 요청 | 토큰 | 응답 | 부수 효과 |
|---|---|---|---|
| `POST /oauth2/introspect` | 자기 클라이언트에 발급, 활성 | 200 `active: true` + 메타데이터 (지금과 같음) | 없음 |
| `POST /oauth2/introspect` | 다른 클라이언트에 발급 | 200 `{"active": false}` | 없음 |
| `POST /oauth2/introspect` | 알 수 없음·만료·폐기 | 200 `{"active": false}` (지금과 같음) | 없음 |
| `POST /oauth2/revoke` | 자기 access | 200 | 그 access 폐기 (지금과 같음) |
| `POST /oauth2/revoke` | 자기 refresh | 200 | 그 refresh 와 그것으로 발급된 access 폐기 (지금과 같음) |
| `POST /oauth2/revoke` | 다른 클라이언트에 발급 | 400 `{"error": "invalid_request", "error_description": "토큰이 이 클라이언트에 발급되지 않았습니다"}` | 없음 |
| `POST /oauth2/revoke` | 알 수 없음 | 200 (지금과 같음) | 없음 |

- 오류 본문 모양은 기존 OAuth2 오류 응답(`OAuth2AuthorizationController` 의 `OAuth2Exception` 핸들러)과 같다.

## 5. 4xx 경고 로그 (P8)

- `GlobalExceptionHandler.respond` 의 4xx 로그: `{구분 코드} {예외 클래스 이름}: {응답 reason}`.
- 5xx 로그는 지금처럼 `{구분 코드} {예외 클래스 이름}` + 스택이다.
- 응답 본문은 바뀌지 않는다.

## 6. 문서 요구사항

| 파일 | 내용 |
|---|---|
| `CLAUDE.md` 예외 처리 절 | 「로그는 `respond` 한 곳 — 4xx `warn`(응답 문장만, 예외 메시지는 거부된 입력값을 담을 수 있어 쓰지 않는다), 5xx `error`(스택)」. 소셜 콜백 실패 코드, 감사 길이 자르기, 토큰 소유 확인 한 줄씩 |
| `README.md` | 소셜 로그인·OAuth2 절에 콜백 실패 코드와 introspect·revoke 소유 확인 |
| `docs/` 의 콜백·introspect·revoke 서술 | 위 표와 같은 내용 |
| `templates/demo/auth/callback.html` | 실패 쿼리 설명에 세 코드 |
