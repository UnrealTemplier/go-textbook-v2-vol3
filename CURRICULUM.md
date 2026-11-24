# Детальное оглавление Тома 3 (`go-textbook-v2-vol3`)

> **Название тома:** Том 3. Промышленный бэкенд, API, Архитектура и Брокеры  
> **Целевая версия Go:** `Go 1.22–1.24` (`go 1.24` в `project/go.mod`)  
> **Сквозной проект:** `OrderStream` (`project/step01/` … `project/step08/`, `project/final/`) — событийная система обработки заказов (REST + OpenAPI + Protobuf/gRPC + SSE + Test/Fuzz harness + Hexagonal/DDD + RabbitMQ/NATS + Kafka Commit Log + Outbox/Inbox/CQRS/ES + Durable Saga в духе Temporal). Автономные тесты работают под `go test -race ./...` без Docker; рядом лежат реальные контракты `openapi.yaml`, `orders.proto`, `Makefile`, `Taskfile.yml`, `.golangci.yml` и `docker-compose.yml`.  
> **Объём:** 10 модулей, **138 уроков** (+ 10 вводных страниц разделов `00. О разделе.md` = 148 файлов). Бюджет урока: **1 500–2 300 слов**, 2–3 упражнения с `> [!solution]`.  
> **Стандарты стиля:** `../STYLE_GUIDE.md` (60% GoPL / 30% UNIX Memoir / 10% Петцольд), `../QUOTES_BANK.md`, автопроверка `book/tools/check_style_vol3.py`.

---

## Карта вводимых понятий по модулям (линейный контракт)

| Модуль | Каталог в `sources/` | Уроков | Ключевые вводимые понятия | Шаг `OrderStream` |
|---:|---|---:|---|---|
| **1** | `1. Промышленный HTTP-сервис на Go` | 12 | `http.ServeMux` 1.22+ vs `chi`/`gin`/`gorilla/mux`, цепочки middleware (RequestID, recovery, таймауты, `MaxBytesReader`), строгий JSON и валидация, бюджет дедлайнов `context`, 12-Factor config, явный DI, RFC 9457 Problem Details, `/healthz`/`/readyz`, Graceful Shutdown, `slog`, worker pool | `step01/` |
| **2** | `2. Проектирование REST API, контракты и OpenAPI` | 14 | Эволюция контрактов, Resource-Oriented Design, семантика и идемпотентность HTTP-методов, статусы, cursor vs OFFSET пагинация, `Cache-Control`/`ETag`/CDN-граница, `Idempotency-Key`, Token Bucket/Sliding Window rate limiting, версионирование и `Sunset`, OpenAPI 3.1 + `oapi-codegen`/`ogen` | `step02/` + `api/openapi.yaml` |
| **3** | `3. gRPC, GraphQL, Real-time и API Gateway` | 13 | JSON vs Protobuf wire format (`varint`, теги, length-delimited), `proto3`, Unary & 3 вида Streaming gRPC, интерцепторы/метаданные/статусы/дедлайны, транскодирование REST↔gRPC, GraphQL и DataLoader против `N+1`, WebSocket, SSE, Long Polling, API Gateway и BFF | `step03/` + `api/proto/...` |
| **4** | `4. Продвинутый Go Toolchain, модули и CI_CD` | 15 | Архитектура `cmd/go`, кэш сборки, `go env`/`go list`, `go vet`/`go fix`/`gofmt`/`goimports`, `go generate`, `go.mod`/`go.sum`/MVS, SemVer v2+, `replace`/`exclude`/`retract`/`tool`, `GOPROXY`/`GOSUMDB`, `go.work`, `golangci-lint`, `Makefile`/`Taskfile`, кросс-компиляция и CGO, отладочные символы, GitHub Actions/GitLab CI, GoReleaser | `Makefile`, `Taskfile.yml`, `.golangci.yml` |
| **5** | `5. Промышленное тестирование — архитектура, моки и контракты` | 14 | Пирамида тестирования и экономика обратной связи, DI для тестируемости, детерминизм и устранение flaky-тестов, кэш `go test`/`TestMain`/build tags, table-driven/`t.Parallel`/`t.Helper`/`t.TempDir`/`t.Setenv`/`t.Cleanup`, plain Go vs `testify`, Golden/Snapshot, Fake/Mock/Stub/Spy, `gomock`/overmocking, `httptest`, `bufconn`, OpenAPI & Consumer-Driven Contract testing | `step04/` (часть 1) |
| **6** | `6. Интеграционные тесты, конкурентность, фаззинг и QA в CI` | 14 | Rollback-транзакции против очистки БД, `testcontainers-go` (жизненный цикл и Ryuk), PostgreSQL/Redis/Kafka в тестах, WireMock/HTTP стабы, `go test -race` и диагностика гонок, дедлоки и утечки горутин, виртуальные часы и барьеры, `go test -fuzz`, Property-Based Testing, нагрузочные тесты и `p95`/`p99`, организация тестов, покрытие и параллелизм в CI | `step04/` (часть 2) |
| **7** | `7. Архитектура сервисов и System Design` | 15 | Границы абстракции, FR/NFR и SLA/SLO/SLI, Latency/Throughput/Availability, Stateless vs Stateful, монолит → модульный монолит → микросервисы, DDD (Bounded Context, Aggregate), Layered/Hexagonal/Clean Architecture, `cmd`/`internal` и DI, Sync vs Async, Data Pipelines/Batch vs Stream/Backpressure, LB/Service Discovery в дизайне, Strangler Fig, Cost Optimization, методика и разбор задач System Design | `step05/` |
| **8** | `8. Фундамент асинхронности, RabbitMQ и NATS` | 14 | Асинхронность и брокеры, At-Most/At-Least/Exactly-Once, порядок, Durability и Backpressure, DLQ и Exponential Backoff, RabbitMQ AMQP (каналы/vhosts, Exchanges Direct/Fanout/Topic/Headers, Queues/Bindings, ACK/NACK, Publisher Confirms, Prefetch/QoS, DLX/TTL, Quorum Queues/HA), NATS Core vs JetStream, субъекты `*`/`>`, Request-Reply, матрица выбора RabbitMQ/NATS/Kafka | `step06/` |
| **9** | `9. Apache Kafka и потоковая обработка` | 12 | Распределённый Commit Log, топики/партиции/offsets, продюсер (батчинг/`acks`/сжатие) и консьюмер, Consumer Groups и ребалансировка, ключи партиционирования и горячие партиции, Idempotent Producer & EOS, сегменты/page cache/`sendfile`, Retention/Log Compaction/tombstones, Kafka Streams и stateful Go-консьюмеры, Kafka Connect и Debezium CDC, Schema Registry, тюнинг `franz-go` | `step07/` |
| **10** | `10. Событийные паттерны, Temporal и финал OrderStream` | 15 | Pub/Sub vs Work Queue vs EDA, Transactional Outbox и ликвидация dual-write, Inbox и дедупликация, CQRS и проекции, Event Sourcing и снапшоты, Saga (хореография vs оркестрация и компенсации), Workflow Orchestration, архитектура Temporal (Task Queues, воркеры, история событий), Durable Execution и детерминизм replay, ретраи/компенсации в Temporal, Temporal vs Cadence/Zeebe/Airflow, промышленные консьюмеры, async observability (lag/throughput/tracing), финал `OrderStream`, мостик к Тому 4 | `step08/` + `final/` + `docker-compose.yml` |

---

## Границы «Одного канонического дома» (что ушло в другие тома)

* **Том 1:** базовый `net/http`, старт `go run/build/test/fmt/mod`, базовые `testing`/`httptest` и `-race`, минимальный `Dockerfile`.
* **Том 2:** `database/sql`, `pgx`/`sqlx`/`sqlc`, пул соединений, миграции expand-and-contract, Redis/ClickHouse под капотом, Outbox/CQRS/Saga со стороны SQL-таблиц.
* **Том 4 (будущий):** глубокий Docker (`scratch`/`distroless`, кэш слоёв), Nginx/Envoy/HAProxy на уровне конфигов и L4/L7-балансировки, Kubernetes, Auth/JWT/OAuth2/RBAC/mTLS и AppSec, Observability (`Prometheus`/`OpenTelemetry`/трассировка/алертинг), Resilience (`Circuit Breaker`/`Bulkhead`/Load Shedding/Chaos Engineering), консенсус (`Raft`/`Paxos`, `CAP`/`PACELC`).
* **Том 5 (будущий):** внутреннее устройство `go test -race`, бенчмарки и `pprof`/`trace`/`perf`/профилирование в CI, глубокая отладка Delve и рантайм Go.

---

## Реестр Zero Knowledge Loss (учёт всех доноров → 138 уроков Тома 3)

> Учтены **100% целевых доноров** из `/home/ut/work/go-textbook/sources/`:  
> **M8** (41 ст., без Docker → Том 4 и базового `go test` → Том 1/M5), **M9** (44 ст., без базового HTTP → Том 1, БД → Том 2, Auth/Resilience/Docker/Nginx/Obs → Том 4), **M10** (40 ст., без Auth/mTLS/Obs → Том 4), **M11** (54 ст., без Replication/Sharding/CAP/Consistency → Том 2/4 и Resilience/Obs/Security/Chaos → Том 4), **M13** (66 ст. полностью!), **M15** (80 ст., без бенчмарков/профилирования → Том 5), плюс профильные перекрытия **M3** (ст. 25–27, 31, 33) и **M14.09** (ст. 1–7).

### Модуль 1. `1. Промышленный HTTP-сервис на Go` (12 уроков)
| Урок в Томе 3 | Исходные доноры (`~/work/go-textbook/sources/`) |
|---|---|
| `1. От учебного HTTP-сервиса к промышленному бэкенду OrderStream.md` | `9. Бэкенд на Go (Практика разработки)/1. Обзор раздела. Как писать реальные сервисы.md` + `9.../2. Архитектура простого HTTP сервиса.md` |
| `2. Роутинг в Go — http.ServeMux 1.22+ против chi, gin и gorilla_mux.md` | `9.../3. net_http сервер с нуля.md` + `9.../4. Роутинг. ServeMux, gin, chi, gorilla mux.md` |
| `3. Цепочки Middleware — трассировка, recovery, таймауты и лимиты тела.md` | `9.../5. Middleware. Цепочки обработки.md` |
| `4. Запросы, ответы и строгая валидация входных данных.md` | `9.../6. Обработка запросов и ответов.md` + `9.../7. Валидация входных данных.md` |
| `5. JSON API в продакшене — контракты, числа, время и строгий декодер.md` | `9.../8. JSON API best practices.md` |
| `6. Контекст в HTTP-сервисе — отмены, дедлайны и бюджеты SLA.md` | `9.../9. Работа с context в HTTP.md` + `9.../31. Таймауты и SLA.md` |
| `7. Конфигурация 12-Factor — ENV, флаги, файлы и валидация на старте.md` | `9.../11. Конфигурация приложения.md` + `9.../12. ENV, flags и config файлы.md` + `11.../18. Конфигурация приложения и 12 Factor App.md` |
| `8. Dependency Injection в Go — явная сборка зависимостей без магии.md` | `9.../13. Dependency Injection в Go.md` |
| `9. Обработка ошибок в сервисах и стандарт RFC 9457 Problem Details.md` | `9.../15. Error handling в сервисах.md` + `10.../9. Error handling в API.md` |
| `10. Healthcheck, readiness probes и Graceful Shutdown под нагрузкой.md` | `9.../10. Graceful shutdown.md` + `9.../16. Healthcheck и readiness probe.md` |
| `11. Структурированные логи slog и аудит запросов на границе HTTP.md` | `9.../14. Логирование. structured logging.md` |
| `12. Фоновые задачи в процессе — worker pools и границы внутрипроцессных очередей.md` | `9.../26. Background jobs.md` + `9.../27. Очереди задач.md` |

### Модуль 2. `2. Проектирование REST API, контракты и OpenAPI` (14 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Что такое API и контракт — цена ломающих изменений.md` | `10.../1. Обзор раздела. Как проектировать интерфейсы.md` + `10.../2. Что такое API и контракт.md` |
| `2. Архитектура REST и ресурсно-ориентированный дизайн (Resource-Oriented Design).md` | `10.../3. REST. Основные принципы.md` + `10.../4. Resource oriented design.md` |
| `3. HTTP-методы, безопасность и идемпотентность операций.md` | `10.../5. HTTP методы и идемпотентность.md` |
| `4. Коды статусов HTTP и диагностика ошибок контракта.md` | `10.../6. Статусы HTTP.md` |
| `5. Пагинация, фильтрация и сортировка — cursor против OFFSET.md` | `10.../10. Pagination, filtering, sorting.md` |
| `6. HTTP-кэширование — Cache-Control, ETag, условные запросы и граница CDN.md` | `10.../12. Caching HTTP.md` + `3.../31. CDN, Edge и кеширование HTTP.md` |
| `7. Ключи идемпотентности (Idempotency-Key) для платёжных и заказных API.md` | `9.../28. Idempotency.md` + `10.../13. Idempotency ключи.md` |
| `8. Rate Limiting и квоты на уровне API — алгоритмы, заголовки и защита.md` | `9.../18. Rate limiting.md` + `10.../11. Rate limiting в API.md` + `10.../30. API rate limiting и quotas.md` + `11.../38. Rate Limiting и защита системы.md` + `3.../33. DDoS, Rate Limiting и базовая защита сетевых сервисов.md` |
| `9. Версионирование API и стратегии устаревания (Deprecation).md` | `9.../32. API versioning.md` + `10.../8. Versioning API.md` + `10.../37. Version deprecation стратегии.md` + `11.../46. Версионирование сервисов и API.md` |
| `10. Обратная совместимость контрактов — правила безопасной эволюции.md` | `10.../27. Backward compatibility.md` |
| `11. OpenAPI и Swagger — проектирование API-first.md` | `10.../14. OpenAPI и Swagger.md` |
| `12. Генерация Go-серверов и клиентов из OpenAPI (oapi-codegen и ogen).md` | `10.../15. Генерация клиентов и серверов.md` |
| `13. Документация API, которой пользуются разработчики.md` | `9.../33. Документация API.md` + `10.../36. Документация API best practices.md` |
| `14. Граничные случаи и производительность REST API в OrderStream.md` | `10.../38. Edge cases API.md` + `10.../39. API performance.md` + `10.../40. Итоги раздела. Хороший API глазами Go разработчика.md` |

### Модуль 3. `3. gRPC, GraphQL, Real-time и API Gateway` (13 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Форматы сериализации — JSON против Protocol Buffers по байтам.md` | `10.../7. Форматы данных JSON vs Protobuf.md` |
| `2. Protocol Buffers — синтаксис proto3, varint, wire format и эволюция схем.md` | `10.../17. Protocol Buffers.md` |
| `3. gRPC в Go — архитектура поверх HTTP_2, кодогенерация и Unary RPC.md` | `10.../16. gRPC. Основы.md` + `3.../26. gRPC, Protocol Buffers и сетевые особенности RPC.md` |
| `4. Потоковая передача в gRPC — Server, Client и Bidirectional Streaming.md` | `10.../18. gRPC streaming.md` |
| `5. Интерцепторы, метаданные, статусы ошибок и дедлайны в gRPC.md` | `10.../16. gRPC. Основы.md` + `10.../9. Error handling в API.md` + `9.../31. Таймауты и SLA.md` |
| `6. gRPC против REST — инженерная матрица выбора и транскодирование.md` | `10.../19. gRPC vs REST.md` |
| `7. GraphQL — схема, резолверы, DataLoader и проблема N+1 в Go.md` | `10.../20. GraphQL. Основы.md` |
| `8. Когда GraphQL оправдан, а когда вредит архитектуре.md` | `10.../21. Когда использовать GraphQL.md` |
| `9. WebSocket в Go — двусторонние соединения, heartbeat и масштабирование.md` | `10.../22. WebSocket.md` + `3.../25. WebSocket, SSE и долгоживущие соединения.md` |
| `10. Server-Sent Events (SSE) — потоковые обновления статуса заказа поверх HTTP.md` | `10.../23. Server Sent Events.md` + `3.../25. WebSocket, SSE и долгоживущие соединения.md` |
| `11. Long Polling и выбор транспорта для задач реального времени.md` | `10.../24. Long polling.md` |
| `12. API Gateway — маршрутизация, агрегация и единая точка входа.md` | `10.../25. API Gateway.md` + `11.../35. API Gateway и BFF.md` + `3.../27. Прокси, Reverse Proxy и API Gateway.md` + `14.../09. Паттерны/4. API Gateway.md` |
| `13. Паттерн BFF (Backend for Frontend) и практический шаг OrderStream step03.md` | `10.../26. BFF pattern.md` + `11.../35. API Gateway и BFF.md` + `14.../09. Паттерны/5. BFF.md` + `14.../09. Паттерны/6. Backend for frontend.md` |

### Модуль 4. `4. Продвинутый Go Toolchain, модули и CI_CD` (15 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Архитектура Go Toolchain — компилятор, кэш сборки и флаги go build.md` | `8.../1..5` (обзор, toolchain, `go build`, `go run`, `go install`) |
| `2. Интроспекция проекта — go env, go list и граф пакетов.md` | `8.../10. go env. Переменные окружения.md` + `8.../11. go list и introspection проекта.md` |
| `3. Статический анализ и гигиена — go vet, go fix, gofmt и goimports.md` | `8.../7. go vet...md` + `8.../7.1. go fix...md` + `8.../8. go fmt и goimports...md` |
| `4. Кодогенерация через go generate — дисциплина и воспроизводимость.md` | `8.../9. go generate. Генерация кода.md` |
| `5. Модули Go — go.mod, go.sum и алгоритм Minimal Version Selection.md` | `8.../12. Модули. go.mod и go.sum.md` |
| `6. Семантическое версионирование (SemVer), v2+ и совместимость модулей.md` | `8.../13. Versioning. SemVer и совместимость.md` |
| `7. Управление зависимостями — replace, exclude, retract и директива tool.md` | `8.../14. Dependency management. replace, exclude.md` |
| `8. Приватные модули, GOPROXY, GOSUMDB и кэширование зависимостей.md` | `8.../15. Private modules и proxy.md` + `8.../16. Go proxy и кеширование зависимостей.md` |
| `9. Мультимодульные рабочие пространства (go.work) в монорепозиториях.md` | `8.../17. Workspaces. go work.md` |
| `10. Линтеры и golangci-lint — настройка правил и quality gates.md` | `8.../18. Линтеры. golangci lint.md` + `8.../19. Конфигурация линтеров.md` + `8.../30. Линтинг и quality gates.md` |
| `11. Автоматизация сборки — Makefile против Taskfile в Go-проектах.md` | `8.../20. Makefile для Go проектов.md` + `8.../21. Taskfile как альтернатива Makefile.md` |
| `12. Кросс-компиляция, CGO и влияние на переносимость бинарников.md` | `8.../32. Кросс компиляция Go.md` + `8.../33. Сборка под разные платформы.md` + `8.../34. CGO и его влияние на сборку.md` |
| `13. Отладочные символы, reproducible builds и артефакты сборки.md` | `8.../35. Debug сборки и символы.md` + `8.../37. Артефакты сборки.md` |
| `14. Пайплайны CI_CD для Go — GitHub Actions и GitLab CI.md` | `8.../26..29` + `8.../36. Профилирование в CI.md` |
| `15. Релизный пайплайн — GoReleaser, semantic release и changelog.md` | `8.../31` + `8.../38..40` |

### Модуль 5. `5. Промышленное тестирование — архитектура, моки и контракты` (14 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Роль тестирования в промышленном бэкенде — Unit, Integration и E2E.md` | `15.../01. Фундамент/1` + `2` |
| `2. Пирамида тестирования и экономика обратной связи.md` | `15.../01. Фундамент/3. Пирамида тестирования.md` |
| `3. Тестируемый дизайн кода и Dependency Injection для тестов.md` | `15.../01. Фундамент/4` + `8` |
| `4. Детерминизм, изоляция тестов и анатомия flaky-тестов.md` | `15.../01. Фундамент/5` + `6` + `7` |
| `5. Пакет testing и go test под капотом — кэш, TestMain и теги сборки.md` | `15.../02. testing пакет/1..3` + `8.../6. go test...md` |
| `6. Продвинутый testing — Table-Driven, Subtests, t.Parallel и t.Helper.md` | `15.../02. testing пакет/4..7` |
| `7. Ресурсы в тестах — t.TempDir, t.Setenv, t.Cleanup и временные артефакты.md` | `15.../02. testing пакет/8` + `9` |
| `8. Plain Go против testify (assert и require) — диагностика падений.md` | `15.../03. Assertions и tooling/1..3, 6` |
| `9. Golden tests и Snapshot testing для сложных структур и ответов.md` | `15.../03. Assertions и tooling/4, 5` |
| `10. Тестовые дублёры — Fake против Mock, Stub и Spy.md` | `15.../04. Моки/1, 2, 6` |
| `11. Ручные моки, gomock и testify_mock — границы и антипаттерн overmocking.md` | `15.../04. Моки/3..5, 7` |
| `12. Тестирование HTTP и REST API — httptest, middleware и валидация JSON.md` | `9.../34` + `10.../33` + `15.../06/1..4, 6, 7` |
| `13. Тестирование gRPC-сервисов — bufconn, интерцепторы и стримы.md` | `15.../06. HTTP и API тестирование/5. Тестирование gRPC.md` |
| `14. Контрактное тестирование API — OpenAPI-валидация и Consumer-Driven Contracts.md` | `10.../34` + `15.../04/8` + `15.../06/8` + `11.../48` |

### Модуль 6. `6. Интеграционные тесты, конкурентность, фаззинг и QA в CI` (14 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Интеграционное тестирование — когда моки больше не спасают.md` | `9.../35. Интеграционные тесты.md` + `15.../05/1` |
| `2. Базы данных в интеграционных тестах — транзакции с rollback против очистки.md` | `15.../05. Интеграционные тесты/2, 3` |
| `3. Testcontainers в Go — эфемерные контейнеры и жизненный цикл стенда.md` | `15.../05. Интеграционные тесты/4. testcontainers go.md` |
| `4. Интеграционные тесты с PostgreSQL и Redis в testcontainers-go.md` | `15.../05. Интеграционные тесты/5, 6` |
| `5. Тестирование Kafka, очередей и внешних HTTP API (WireMock и стабы).md` | `15.../05. Интеграционные тесты/7..10` |
| `6. Тестирование конкурентного кода и детектор гонок go test -race.md` | `15.../07. Конкурентность/1..3` |
| `7. Поиск взаимных блокировок, утечек горутин и тестирование каналов.md` | `15.../07. Конкурентность/4..6` |
| `8. Детерминированное тестирование конкурентности — виртуальные часы и барьеры.md` | `15.../07. Конкурентность/7` |
| `9. Встроенный фаззинг в Go (go test -fuzz) и управление корпусом.md` | `15.../08. Фаззинг/1, 3` |
| `10. Property-Based Testing — проверка инвариантов вместо частных примеров.md` | `15.../08. Фаззинг/2` |
| `11. Реальные баги, найденные фаззингом, и критерии его окупаемости.md` | `15.../08. Фаззинг/4, 5` |
| `12. Нагрузочное тестирование API — Load, Stress и перцентили p95 и p99.md` | `9.../36` + `15.../09. Производительность/4..7` *(15.09.1–3 → Том 5)* |
| `13. Организация тестов, нейминг, ловушки покрытия и отладка падений.md` | `15.../10. Практика и CI/1, 2, 5, 6, 8, 9` |
| `14. Тестирование в CI_CD — параллелизм, скорость против надёжности и шаг step04.md` | `15.../10. Практика и CI/3, 4, 7, 10` |

### Модуль 7. `7. Архитектура сервисов и System Design` (15 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. От кода к архитектуре систем — уровни абстракции и границы ответственности.md` | `11.../1, 2` |
| `2. Функциональные и нефункциональные требования, SLA, SLO и SLI в дизайне.md` | `11.../3, 4` |
| `3. Компромиссы проектирования — Latency, Throughput, Availability и масштабирование.md` | `11.../5, 6` |
| `4. Stateless против Stateful сервисов и граница состояния.md` | `11.../7` |
| `5. Монолит, модульный монолит и микросервисы — эволюция от SOA без мифов.md` | `11.../8..11` |
| `6. Domain-Driven Design в Go — Bounded Context, Aggregate и единый язык.md` | `11.../12` |
| `7. Трёхслойная, Гексагональная (Ports & Adapters) и Чистая архитектура.md` | `11.../13..15` |
| `8. Структура Go-проекта (cmd, internal) и архитектурный Dependency Injection.md` | `11.../16, 17` |
| `9. Синхронное против асинхронного взаимодействия — RPC, REST и Messaging.md` | `11.../19, 20` |
| `10. Конвейеры данных — Data Pipeline, Batch против Stream и Backpressure.md` | `11.../41..43` |
| `11. Топология масштабирования — балансировка нагрузки и Service Discovery на уровне дизайна.md` | `11.../33, 34` |
| `12. Миграция архитектуры без простоя — Strangler Fig и эволюция границ.md` | `11.../47` |
| `13. Оптимизация стоимости (Cost Optimization) и архитектурные антипаттерны.md` | `11.../50, 53` + `14.../09/7` |
| `14. Методика System Design — декомпозиция, оценки на салфетке и узкие места.md` | `11.../51` |
| `15. Разбор канонических задач System Design и шаг OrderStream step05.md` | `11.../52, 54` |

### Модуль 8. `8. Фундамент асинхронности, RabbitMQ и NATS` (14 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Асинхронная архитектура и зачем нужны брокеры сообщений.md` | `13.../01. Фундамент асинхронности/1..3` |
| `2. Семантика доставки — At-Most-Once, At-Least-Once и реальная цена Exactly-Once.md` | `13.../01/4` + `11.../27` |
| `3. Порядок сообщений, долговечность (Durability) и Backpressure в очередях.md` | `13.../01/5..7` |
| `4. Dead Letter Queue, стратегии повторов и идемпотентность обработки.md` | `13.../01/8..10` |
| `5. RabbitMQ — архитектура AMQP, брокер, каналы и виртуальные хосты.md` | `13.../02. RabbitMQ/1` |
| `6. Обменники RabbitMQ (Exchanges) — Direct, Fanout, Topic и Headers.md` | `13.../02. RabbitMQ/2` |
| `7. Очереди, привязки (Bindings) и сложные паттерны маршрутизации.md` | `13.../02. RabbitMQ/3, 6` |
| `8. Подтверждения доставки (ACK_NACK), Publisher Confirms, Prefetch и QoS.md` | `13.../02. RabbitMQ/4, 5` |
| `9. Dead Letter Exchanges и паттерны отложенных повторов в RabbitMQ.md` | `13.../02. RabbitMQ/7, 8` |
| `10. Кластеризация, Quorum Queues, HA и тюнинг производительности RabbitMQ.md` | `13.../02. RabbitMQ/9, 10` |
| `11. NATS — легковесный брокер, маршрутизация по субъектам и Request-Reply.md` | `13.../04. NATS/1, 3, 4` |
| `12. Core NATS против JetStream — персистентность, потоки и консьюмеры.md` | `13.../04. NATS/2, 5` |
| `13. Когда выбирать NATS, RabbitMQ или Kafka — честная матрица компромиссов.md` | `13.../04. NATS/6, 7` |
| `14. Практика OrderStream step06 — маршрутизация, QoS, ретраи и DLQ на Go.md` | `project/step06/` |

### Модуль 9. `9. Apache Kafka и потоковая обработка` (12 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Архитектура Apache Kafka — распределённый журнал коммитов (Commit Log).md` | `13.../03. Kafka/1` |
| `2. Топики, партиции и смещения (Offsets) — модель масштабирования.md` | `13.../03. Kafka/2` |
| `3. Продюсер и консьюмер Kafka — батчинг, acks, сжатие и poll-цикл.md` | `13.../03. Kafka/3` |
| `4. Группы консьюмеров (Consumer Groups) и протоколы ребалансировки.md` | `13.../03. Kafka/4` |
| `5. Порядок сообщений, ключи партиционирования и проблема горячих партиций.md` | `13.../03. Kafka/5` |
| `6. Идемпотентный продюсер, транзакции и Exactly-Once Semantics (EOS) в Kafka.md` | `13.../03. Kafka/6` |
| `7. Хранилище Kafka под капотом — сегменты, page cache и zero-copy sendfile.md` | `13.../03. Kafka/7` |
| `8. Политики хранения — Retention, Log Compaction и tombstones.md` | `13.../03. Kafka/8` |
| `9. Потоковая обработка — Kafka Streams и stateful-консьюмеры на Go.md` | `13.../03. Kafka/9` |
| `10. Kafka Connect и Change Data Capture (CDC) с Debezium.md` | `13.../03. Kafka/10` |
| `11. Schema Registry и совместимая эволюция событийных схем.md` | `13.../03. Kafka/11` |
| `12. Производительность Kafka, тюнинг Go-клиентов (franz-go) и шаг step07.md` | `13.../03. Kafka/12` + `project/step07/` |

### Модуль 10. `10. Событийные паттерны, Temporal и финал OrderStream` (15 уроков)
| Урок в Томе 3 | Исходные доноры |
|---|---|
| `1. Модели Pub_Sub, Work Queue и Event-Driven Architecture (канонический разбор).md` | `11.../21, 22` + `13.../05/1..3` |
| `2. Паттерн Transactional Outbox — ликвидация проблемы двойной записи.md` | `13.../05. Паттерны и архитектура/6. Outbox pattern.md` |
| `3. Паттерн Inbox и идемпотентные обработчики сообщений.md` | `13.../05/7. Inbox pattern.md` + `13.../07/4. Idempotent handlers.md` |
| `4. CQRS в событийных системах — модели записи, проекции и задержка чтения.md` | `11.../23` + `13.../05/5` + `14.../09/2` |
| `5. Event Sourcing и брокеры — журнал событий, снапшоты и пересборка состояния.md` | `11.../24` + `13.../05/4` + `14.../09/3` |
| `6. Паттерн Saga — хореография против оркестрации и компенсирующие транзакции.md` | `11.../25, 26` + `13.../05/8, 9` + `13.../06/4` + `14.../09/1` |
| `7. Оркестрация рабочих процессов (Workflow Orchestration) — зачем одного брокера мало.md` | `13.../06. Оркестрация процессов/1` |
| `8. Архитектура Temporal — кластер, Task Queues, воркеры и история событий.md` | `13.../06. Оркестрация процессов/2` |
| `9. Durable Execution в Go — детерминизм воркфлоу, активности и replay.md` | `13.../06. Оркестрация процессов/3` |
| `10. Повторы, таймауты и компенсации Saga в Temporal.md` | `13.../06. Оркестрация процессов/5` |
| `11. Temporal против Cadence, Zeebe и Airflow — выбор оркестратора.md` | `13.../06. Оркестрация процессов/6, 7` |
| `12. Промышленные Go-консьюмеры — конкурентность, батчинг, poison pills и shutdown.md` | `13.../07. Практика/1..3, 5, 6` |
| `13. Тестирование и наблюдаемость асинхронных систем — lag, throughput и контекст трассировки.md` | `13.../05/10` + `13.../07/7..9` |
| `14. Практика OrderStream (финал) — сборка REST, RPC, Outbox, Kafka-лога, CQRS и Saga.md` | Разбор `project/step08/` и `project/final/` |
| `15. Итоги Тома 3 — карта промышленного бэкенда и мостик к Тому 4.md` | `9.../44` + `13.../07/10` |
