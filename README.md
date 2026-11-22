# Том 3. Промышленный бэкенд, API, Архитектура и Брокеры

> REST, OpenAPI, gRPC/Protobuf, GraphQL, WebSocket/SSE, продвинутый toolchain и Testcontainers, архитектура сервисов и System Design, RabbitMQ, Apache Kafka, NATS и Temporal.

* **Серия:** `go-textbook-v2` (Том 3 из 7)
* **Входные требования:** Пройдены Тома 1–2 (Go, первый HTTP-сервис, SQL и базы данных).
* **Целевая версия Go:** `Go 1.22–1.24`
* **Движок:** `html-textbook-engine` (100% Offline-First, сборка в `dist/` для `file:///` и GitHub Pages)

## Сквозной проект тома (`project/`)

OrderStream — событийная система обработки заказов (REST + gRPC + Kafka + Outbox/Saga + Temporal)

Запуск тестов проекта:
```bash
cd project && go test ./...
```

## Сборка и проверка локально

```bash
python3 -m pip install -r requirements.txt
python3 -m engine.build --all --strict
python3 -m engine.audit --strict --no-mermaid-runtime
```

Открыть локально: `xdg-open dist/index.html`.
