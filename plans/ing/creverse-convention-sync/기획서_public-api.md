# 기획서 — public-api (`../spring-boot-public-api-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 규약 변경 (설계 계획 §3)
- 단위별 구현: [`convention-test-portability`](../convention-test-portability/구현_설계.md) · [`test-transaction-lifecycle`](../test-transaction-lifecycle/구현_설계.md) · [`jdbc-repository-convention`](../jdbc-repository-convention/구현_설계.md) · [`persistence-naming`](../persistence-naming/구현_설계.md) · [`exception-convention`](../exception-convention/구현_설계.md)

## 1. 요구사항

| ID | 단위 | 요구사항 |
|---|---|---|
| C1 | 이식성 | base package 를 바꾼 사본에서 규약 테스트가 초기화 오류 없이 돌고, 바뀐 패키지의 대상을 1개 이상 스캔한다 |
| C2 | 이식성 | 스켈레톤 자신에서는 규약 테스트의 스캔 대상 수와 최소 수가 지금과 같다 |
| T1 | 테스트 트랜잭션 | 통합·e2e 스펙의 `@Transactional` 은 `transactionManager` 를 적는다. 빠지면 `./gradlew test` 가 실패한다 |
| T2 | 테스트 트랜잭션 | 통합 스펙에 `@Transactional(transactionManager = …)` 을 달면 `Given`·`When` 의 쓰기도 그 컨테이너가 끝날 때 롤백된다 |
| T3 | 테스트 트랜잭션 | `@MockkBean` 호출 기록은 최상위 컨테이너마다 초기화된다 |
| T4 | 테스트 트랜잭션 | Kotest 프로젝트 설정의 Spring 확장은 `SpringExtension` 하나다. 생성자 파라미터로 빈을 받는 스펙이 그대로 돈다 |
| J1 | JDBC | SQL 은 `~JdbcRepository` 에만 있다. `~JdbcEntityService` 는 JDBC API 를 주입받지 않는다 |
| J2 | JDBC | Spring Data JDBC 가 실행하는 리포지토리는 `interface : CrudRepository<~JdbcEntity, Long>`, `NamedParameterJdbcOperations` 로 실행하는 리포지토리는 `@Repository class` + `@Qualifier` 다. 클래스 리포지토리는 `~JdbcEntity` 를 반환하지 않는다 |
| J3 | JDBC | 리포지토리 SQL 의 바인드 이름은 대문자 스네이크다 |
| J4 | JDBC | 리포지토리 SQL 은 실제 MySQL(Testcontainers)에서 실행해 결과를 확인하는 테스트가 있다 |
| N1 | 명명 | 리포지토리 조회는 `find`·`findAll`·`count`·`exists`, EntityService 조회는 `get`·`getAll`·`count`·`exists` 로 시작한다 |
| N2 | 명명 | `find`·`get` 메서드는 `Iterable`·`Page`·`Slice` 를 반환할 때만 `All` 을 붙이고, `All` 뒤 명사는 단수다 (전 계층) |
| N3 | 명명 | `@Entity` 는 `~JpaEntity`, Spring Data JPA 리포지토리는 `~JpaRepository`, `persistence.jpa.service` 의 서비스는 `~JpaEntityService` 다 |
| N4 | 명명 | HTTP 경로·요청·응답 본문은 바뀌지 않는다 |
| E1 | 예외 | `exception/` 의 예외(`Exception` 하위 전부 — checked 포함)는 허용 목록(OAuth2 RFC 형식 예외)을 빼고 `CodedException` 을 상속한다 |
| E2 | 예외 | `GlobalExceptionHandler` 는 `CodedException` 하위 타입마다 핸들러를 따로 두지 않는다 |
| E3 | 예외 | `GlobalExceptionHandler` 는 JDK `IllegalArgumentException`·`NoSuchElementException`·`IllegalStateException` 을 받지 않는다. 클라이언트 입력으로 닿는 JDK 예외는 같은 400 상태의 프로토콜 오류로 응답한다 |
| E4 | 예외 | `POST /oauth2/token` 의 `code`·`redirect_uri`·`refresh_token` 누락은 400 `{"error": "invalid_request", …}` 이다 (지금은 400 `NOT_VALID_ERROR` 본문 — 이 작업의 명시적 계약 변경) |

## 2. 대상

### 2.1 이식성

| 파일 | 지금 | 바뀐 뒤 |
|---|---|---|
| `LayeringConventionTest`·`ServiceNamingConventionTest`·`OneClassPerFileConventionTest` | `getValue(REPO)`, `REPO` 는 `.skeleton` 앞 세그먼트 | 맵에 없는 레포는 기본 최소 수, `REPO` 는 base package 가 세 스켈레톤 중 하나와 정확히 같을 때만(세그먼트 목록 비교) |
| `DeclarationStyleConventionTest`·`TransactionManagerConventionTest`·`MapStructConstructorMappingTest` | `BASE = "com.rex.api.pub.skeleton"` | 테스트 패키지에서 계산 |

### 2.2 테스트 트랜잭션

- 매니저 없는 스펙 4개(`ProductBizServiceTest`·`TestJpaEntityServiceIntegrationTest`·`TestJpaRepositoryTest`·`ProductJpaEntityServiceIntegrationTest`) → `mainTransactionManager`.
- 형제 `Then` 사이에 목 호출 기록을 나눠 세던 컨트롤러 스펙(후보 `SocialAuthControllerTest`·`UserControllerTest`·`OAuth2AuthorizationControllerTest`)은 시나리오마다 최상위 `Given` 으로 나눈다.
- 중복 확장: `KotestIntegrationProjectConfig`·`KotestE2eProjectConfig`.

### 2.3 JDBC

| 리포지토리 | 형태 | 내용 |
|---|---|---|
| `persistence/jdbc/repository/main/ProductJdbcRepository` (신규) | class | `ProductJdbcEntityService` 의 카테고리별 판매 중 상품 ID 조회 SQL |

- public 의 데이터소스는 `main`·`auth` 둘이고 JDBC 샘플 대상은 `main` 뿐이다(`auth` 는 JPA). 그래서 class 형태 예시만 둔다. interface 형태 예시는 internal·batch 에 있다.

### 2.4 명명

- `persistence/jpa/entity/auth/**`·`persistence/jpa/repository/auth/**`·`persistence/jpa/service/auth/**`·`persistence/jpa/service/oauth2/**` 의 엔티티 17·리포지토리 17·EntityService 13 과 `SoftDeletableExampleEntity` 에 `Jpa` 를 붙인다. `@Table`·Flyway·DB 이름은 그대로다.
- `config/UnresolvedPlaceholderGuard.findUnresolved`(컬렉션 반환)는 `findAllUnresolved` 가 된다 — 3레포 `full` 표면이라 3곳 같게, `UnresolvedPlaceholderGuardTest` 와 장치 B 대응 행 리터럴도 함께.
- 메서드 이름은 검출 테스트 위반 목록으로 확정한다. 이 레포에만 있는 MFA·2차 인증 코드(`UserMfaEntityService.isActive` 등)도 대상이다.
- 컨트롤러 메서드 이름이 바뀌면 springdoc `operationId` 가 바뀐다. HTTP 계약은 그대로이고, `operationId` 로 클라이언트를 생성하는 소비자는 없다(기존 파생 프로젝트 없음).

### 2.5 예외

- `GlobalExceptionHandler` 의 `IllegalArgumentException`(400)·`NoSuchElementException`(404) 핸들러를 지운다.
- JDK 예외 발생 지점 판정(설계 계획 §7): 클라이언트 입력으로 닿는 곳은 OAuth2 토큰 엔드포인트 필수 파라미터 누락 세 지점(`OAuth2Exception(invalid_request)` 로, E4)과 비밀번호 인코딩·비교의 BCrypt 72바이트 제한(업무 예외 400·인증 실패로)이다. 나머지는 설정·불변식·호출자 선검증 지점이라 JDK 예외 그대로(500). 지점별 표는 단위 구현 설계에 둔다.

## 3. 문서 요구사항

| 파일 | 내용 |
|---|---|
| `.claude/rules/conventions.md` 「데이터베이스」 3 | 테스트 스펙 매니저 명시 검출 문장, 통합 스펙 롤백 단위 문장 |
| `.claude/rules/conventions.md` 「데이터베이스」 4 (신설) | JDBC 리포지토리 형태 규약 |
| `.claude/rules/conventions.md` 「명명」 | 영속 계층 접두어, 조회 `All`, JPA 클래스 접미사 |
| `.claude/rules/conventions.md` 「타입 선언」 | `*JpaEntity` 표기, 복잡 조회는 `*JdbcRepository` |
| `CLAUDE.md`·`README.md` | 통합 테스트 설명(롤백 단위·Spring 확장), JDBC 서술, 바뀐 클래스·메서드 이름, 예외 규칙(JDK 예외로 상태를 정하지 않는다) |
| `CLAUDE.md` 「Class Naming」 표·「메서드명」 표 | 새 규약과 맞춘다 — `~JpaEntity`·`~JpaRepository`·`~JpaEntityService`, EntityService 조회는 `get`·`getAll`(`find…` 아님), 영속 계층의 복수 반환 `list` 삭제. 규칙 정본은 `.claude/rules/conventions.md` 「명명」 이고 표는 그 예시다 |
| `README.md` 「코딩 규약」 (3레포 `section` 표면) | 예외·JDBC·명명 문장을 3레포 같게. `SoftDeletableExampleEntity` 등 예시 이름 갱신 |
| `docs/**` | 바뀐 클래스·메서드 이름 |
