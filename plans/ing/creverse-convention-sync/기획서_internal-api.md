# 기획서 — internal-api (`../spring-boot-internal-api-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 규약 변경 (설계 계획 §3)

## 1. 요구사항

[`기획서_public-api.md`](기획서_public-api.md) §1 의 C1·C2·T1~T4·J1~J4·N1~N4·E1~E3 을 그대로 적용한다. E1 의 허용 목록은 비어 있다 (OAuth2 예외가 없다).

## 2. 대상

### 2.1 이식성

public §2.1 과 같은 6파일. `BASE` 리터럴은 `com.rex.api.internal.skeleton`.

### 2.2 테스트 트랜잭션

| 스펙 | 매니저 |
|---|---|
| `service/product/ProductBizServiceTest` | `mainTransactionManager` |
| `persistence/jpa/service/sub/NoteJpaEntityServiceIntegrationTest` | `subTransactionManager` |

- 중복 확장: `KotestIntegrationProjectConfig`·`KotestE2eProjectConfig`.

### 2.3 JDBC

| 리포지토리 | 형태 | 내용 |
|---|---|---|
| `persistence/jdbc/repository/main/ProductJdbcRepository` (신규) | interface `CrudRepository<ProductJdbcEntity, Long>` | 판매 중 상품 ID 조회를 `@Query` + `@Param("CATEGORY_ID")` 로 |
| `persistence/jdbc/repository/sub/NoteJdbcRepository` | class (지금 형태) | SQL 형식 규칙(「데이터베이스」 4 — 모든 테이블 `AS` 별칭)에 맞춰 `FROM note AS n` 으로 |

- `ProductJdbcEntityService` 는 JDBC API 주입을 지우고 리포지토리에 위임한다.

### 2.4 명명

- `SoftDeletableExampleEntity` → `SoftDeletableExampleJpaEntity`.
- 메서드: `ProductJpaRepository.getAllByCategoryId`, `NoteJdbcRepository`·`NoteJdbcEntityService.findAllIdsByTitle`, `UnresolvedPlaceholderGuard.findUnresolved` 와 검출 테스트가 더 찾는 것.

### 2.5 예외

- `GlobalExceptionHandler` 의 `IllegalArgumentException`·`NoSuchElementException` 핸들러를 지운다. JDK 예외 발생 지점 판정은 단위 구현 설계.

## 3. 문서 요구사항

public §3 과 같다. `CLAUDE.md` 는 기존 영문 서술을 유지한다.
