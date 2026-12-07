# Том 3. Промышленный бэкенд, API, Архитектура и Брокеры

> Фундаментальный учебник по промышленной разработке бэкенда на Go: производственный `net/http` и middleware, REST API и OpenAPI 3.1, gRPC/Protobuf, GraphQL, WebSocket/SSE и API Gateway, продвинутый Go toolchain и CI/CD, архитектура тестирования, Testcontainers, фаззинг и бенчмарки, System Design, RabbitMQ, NATS, Apache Kafka, Transactional Outbox, CQRS/ES, Saga и Temporal.

* **Серия:** `go-textbook-v2` (Том 3 из 7)
* **Версия:** `0.9.0` (контент, сквозной проект и иллюстрации собраны и проверены; впереди Фактчек v5 → `1.0.0`)
* **Входные требования:** Пройдены Тома 1–2 (Go, первый HTTP-сервис, SQL и базы данных).
* **Целевая версия Go:** `Go 1.24` (`go 1.24` в `project/go.mod`)
* **Движок:** `html-textbook-engine` v1.19.0 (100% Offline-First, сборка в `dist/` для `file:///` и GitHub Pages)

## Структура тома (`sources/`) — 10 модулей, 148 статей (138 глав + 10 обзоров)

1. `1. Промышленный HTTP-сервис на Go` — 12 глав + обзор
2. `2. Проектирование REST API, контракты и OpenAPI` — 14 глав + обзор
3. `3. gRPC, GraphQL, Real-time и API Gateway` — 13 глав + обзор
4. `4. Продвинутый Go Toolchain, модули и CI_CD` — 15 глав + обзор
5. `5. Промышленное тестирование — архитектура, моки и контракты` — 14 глав + обзор
6. `6. Интеграционные тесты, конкурентность, фаззинг и QA в CI` — 14 глав + обзор
7. `7. Архитектура сервисов и System Design` — 15 глав + обзор
8. `8. Фундамент асинхронности, RabbitMQ и NATS` — 14 глав + обзор
9. `9. Apache Kafka и потоковая обработка` — 12 глав + обзор
10. `10. Событийные паттерны, Temporal и финал OrderStream` — 15 глав + обзор

В тексте тома встроены 220 диаграмм Mermaid и 55 иллюстраций в `sources/*/media/` (10 инженерных обложек разделов, 34 технических SVG-схемы и 11 фотографий с Wikimedia Commons, атрибутированных в `credits.toml`).

## Сквозной проект тома (`project/`) и практика читателя

`OrderStream` — событийная система обработки заказов (`project/step01/`..`project/step08/`, `project/final/` с точкой входа `project/final/cmd/orderstream/main.go`), контракт `project/api/openapi.yaml` (OpenAPI 3.1), схема `project/api/proto/orderstream/v1/orders.proto` (Protobuf v3 / gRPC), инфраструктура `project/docker-compose.yml` (PostgreSQL 17, RabbitMQ 4, NATS JetStream, Kafka KRaft, Temporal), а также `Makefile`, `Taskfile.yml` и `.golangci.yml`. Сквозные шаги написаны на стандартной библиотеке Go без внешних зависимостей, чтобы полный прогон тестов и фаззинга воспроизводимо выполнялся локально и в CI без Docker.

Практика читателя строится по **двухрепозиторному стандарту**:
- **Рабочая тетрадь `~/go-textbook-v2-practice-vol3/`** — единый Git-репозиторий с одним корневым `go.mod` (`module practice/vol3`), где каждый отдельный Go-пример, контракт, конфиг и упражнение живут в своей неизменяемой подпапке (`mXX/YY-slug/01-.../`, `ex01-.../`).
- **Отдельный репозиторий проекта `~/orderstream/`** — самостоятельный Git-репозиторий (`module orderstream`), который читатель развивает ветками и релизными тегами от `v0.1.0-step01` до `v1.0.0`, сверяясь с эталонными снимками в `project/`.

Запуск тестов проекта с детектором гонок:
```bash
cd project && go vet ./... && go test -race -count=1 ./...
```

## Сборка и проверка локально

```bash
python3 -m pip install -r requirements.txt
python3 book/tools/check_style_vol3.py sources
python3 -m engine.build --all --strict
python3 -m engine.audit --strict --katex-runtime       # локально (нужен Firefox)
python3 -m engine.audit --strict --no-mermaid-runtime  # базовый аудит (как в CI)
```

Открыть локально: `xdg-open dist/index.html`.
