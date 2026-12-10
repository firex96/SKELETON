# 기획서 — batch (`../spring-batch-skeleton`)

- 상위 계획: [`설계_계획.md`](설계_계획.md) · 근거: [`리뷰_이력.md`](리뷰_이력.md)
- 파생 영향도 분류: 규약 변경 (설계 계획 §3)

## 1. 요구사항

[`기획서_public-api.md`](기획서_public-api.md) §1 의 C1·C2·T1~T4·J1~J4·N1~N4·E1~E3 을 적용한다.

- T1 의 대상 소스는 `src/test/integration` 뿐이다 (e2e 소스셋이 없다).
- T2·T3 는 `isolationMode = InstancePerLeaf` 그대로 적용한다.
- E1 의 허용 목록은 비어 있다 — `BatchProcessException`·`ItemNotFoundException` 을 포함해 batch 예외는 모두 `CodedException` 을 상속한다.
- E2 의 예외는 `InvalidJobParameterException` 전용 핸들러다 — 응답에 예외 메시지(Job 파라미터 값)를 싣지 않는 다른 모양이다.
- E3 규약과 그 검출(EX-3)은 batch 에도 적용한다. 지금 batch 핸들러에는 JDK 예외 핸들러가 없어 고칠 코드는 없다.
- J1 의 예외: Spring Batch `ItemReader`·`ItemWriter` 빈의 SQL 은 `~ItemReaderConfiguration`·`~ItemWriterConfiguration` 에 둔다.

## 2. 대상

### 2.1 이식성

public §2.1 의 6파일 + `JobExecutionLookupConventionTest` 의 `MAIN_ROOT` 경로 리터럴. `BASE` 리터럴은 `com.rex.batch.skeleton`.

### 2.2 테스트 트랜잭션

| 스펙 | 매니저 |
|---|---|
| `persistence/jpa/service/SampleJpaEntityServiceIntegrationTest` | `mainTransactionManager` |

- 중복 확장: `KotestIntegrationProjectConfig`.

### 2.3 JDBC

| 리포지토리 | 형태 | 내용 |
|---|---|---|
| `persistence/jdbc/repository/main/SampleJdbcRepository` | interface (지금 형태) | `SampleJdbcEntityService` 의 처리 대상 ID 조회를 `@Query`, 완료 일괄 갱신을 `@Modifying @Query` 로 인터페이스 메서드에 둔다 (커스텀 프래그먼트·별도 클래스 없음 — `@EnableJdbcRepositories` 스캔 대상은 지금 그대로). 바인드 `:STATUS`·`:IDS` |
| `persistence/jdbc/repository/sub/ProductJdbcRepository` (신규) | class | `ProductJdbcEntityService` 의 SQL |

### 2.4 명명

- `SoftDeletableExampleEntity` → `SoftDeletableExampleJpaEntity`.
- 메서드: `getAvailableJobs`·`getErrorLogs`·`getJobExecutions`·`getScheduleConfigs`·`getWebhookTriggerHistory`·`getSamples`·`getPendingSampleIds`·`UnresolvedPlaceholderGuard.findUnresolved` 등 검출 테스트 위반 목록.

## 3. 문서 요구사항

public §3 과 같다.
