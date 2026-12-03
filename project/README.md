# Сквозной проект · Том 3 · `OrderStream`

**Проект:** `OrderStream` — событийная система обработки заказов (промышленный HTTP-сервис, REST/OpenAPI, Protobuf/gRPC-транспорт, SSE и BFF, QA/Fuzz harness, Clean/Hexagonal Architecture, RabbitMQ/NATS-маршрутизация, партиционированный Commit Log в духе Kafka, Transactional Outbox/Inbox, CQRS, Event Sourcing и Durable Saga в духе Temporal).  
**Целевая версия Go:** `Go 1.24` *(0 внешних зависимостей — все тесты проходят под `go test -race ./...` без запущенного Docker; рядом лежат реальные контракты `api/openapi.yaml`, `api/proto/orderstream/v1/orders.proto`, `Makefile`, `Taskfile.yml`, `.golangci.yml` и `docker-compose.yml`)*.  
**Назначение этого каталога:** `project/` хранит **эталонные снимки** шагов (`step01/`..`step08/`, `final/`) для автоматических тестов CI и сверки. Свой собственный развивающийся проект читатель ведёт в отдельном Git-репозитории `~/orderstream/` (ветки и теги `v0.1.0-step01`..`v1.0.0`), а учебные примеры и упражнения — в тетради `~/go-textbook-v2-practice-vol3/`.

## Карта шагов

| Каталог / файл | Модули Тома 3 | Что добавляется на этом шаге |
|---|---|---|
| `api/openapi.yaml`, `api/proto/...` | Модули 2, 3 | Контракты OpenAPI 3.1 и Protobuf v3 / gRPC `OrderService` |
| `Makefile`, `Taskfile.yml`, `.golangci.yml` | Модуль 4 | Воспроизводимая сборка, quality gates и конфигурация линтеров |
| `docker-compose.yml` | Модули 6, 8, 9, 10 | Локальный стенд: PostgreSQL 17, RabbitMQ 4, NATS JetStream, Kafka KRaft, Temporal |
| `step01/` | Модуль 1 | Промышленный HTTP-сервер (`http.ServeMux` 1.22+, middleware, RFC 9457 Problem Details, Config, `slog`, WorkerPool, Graceful Shutdown) |
| `step02/` | Модуль 2 | REST-контракты: `Idempotency-Key`, cursor-пагинация, `ETag`/304/412 и Token Bucket rate limiter |
| `step03/` | Модуль 3 | Бинарный кодек Protobuf wire format (`varint`/теги), RPC-диспетчер с интерцепторами, SSE и BFF-агрегатор |
| `step04/` | Модули 5, 6 | QA harness: ручные дублёры (`SpyPublisher`), `FakeClock`, `AssertGolden`, контрактная проверка JSON и `FuzzParseOrderRequest` |
| `step05/` | Модуль 7 | Hexagonal / Clean Architecture и DDD-агрегат `OrderAggregate` с деньгами в `int64` и явным DI |
| `step06/` | Модуль 8 | Брокер очередей: AMQP Exchanges (`Direct`, `Fanout`, `Topic`), QoS prefetch, retries + DLQ и маршрутизатор субъектов NATS (`*`, `>`) |
| `step07/` | Модуль 9 | Партиционированный Commit Log в духе Kafka: FNV-1a по `order_id`, идемпотентность `(ProducerID, Seq)`, Consumer Groups, оффсеты и Log Compaction |
| `step08/` | Модуль 10 | Transactional Outbox + Relay, Inbox-дедупликатор, Event Sourcing + CQRS-проекция и replayable Saga в духе Temporal |
| `final/` | Модуль 10 (финал) | Единое приложение `OrderStreamApp` и `cmd/orderstream/main.go`, соединяющее все слои с end-to-end и конкурентными тестами |

## Проверка и запуск

```bash
go vet ./...
go test -race -count=1 ./...
go test -fuzz=FuzzParseOrderRequest -fuzztime=3s ./step04
```

Поднятие полной инфраструктуры (PostgreSQL, RabbitMQ, NATS, Kafka, Temporal):
```bash
docker compose up -d
```

Запуск бинарника `OrderStream`:
```bash
go run ./final/cmd/orderstream
```
