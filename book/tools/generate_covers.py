#!/usr/bin/env python3
"""
book/tools/generate_covers.py
Генерация 10 обложек разделов Тома 3 в едином стиле инженерного чертежа
(Bell Labs Technical Journal / Blueprint, 1200×675, светлый фон #fcfaf5 + тёмные линии + акценты #0369a1 и #c2410c,
invert_dark = true, license = "own") и обновление соответствующих media/credits.toml.
"""

import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from book.tools.commons_fetch import credits_block, write_credits  # noqa: E402
from engine.media import load_credits  # noqa: E402

HEADER = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
  <defs>
    <pattern id="minorGrid" width="25" height="25" patternUnits="userSpaceOnUse">
      <path d="M 25 0 L 0 0 0 25" fill="none" stroke="#e2e8f0" stroke-width="0.8"/>
    </pattern>
    <pattern id="majorGrid" width="125" height="125" patternUnits="userSpaceOnUse">
      <rect width="125" height="125" fill="url(#minorGrid)"/>
      <path d="M 125 0 L 0 0 0 125" fill="none" stroke="#cbd5e1" stroke-width="1.4"/>
    </pattern>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1e293b"/>
    </marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#0369a1"/>
    </marker>
    <marker id="arrowOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#c2410c"/>
    </marker>
  </defs>
  <style>
    .bg { fill: #fcfaf5; }
    .frame { fill: none; stroke: #1e293b; stroke-width: 2.5; }
    .inner-frame { fill: none; stroke: #475569; stroke-width: 1; }
    .box { fill: #ffffff; stroke: #1e293b; stroke-width: 2; }
    .box-accent { fill: #f0f9ff; stroke: #0369a1; stroke-width: 2.2; }
    .box-warm { fill: #fff7ed; stroke: #c2410c; stroke-width: 2.2; }
    .box-dark { fill: #f1f5f9; stroke: #334155; stroke-width: 2; }
    .line { fill: none; stroke: #1e293b; stroke-width: 2.2; }
    .line-blue { fill: none; stroke: #0369a1; stroke-width: 2.4; }
    .line-orange { fill: none; stroke: #c2410c; stroke-width: 2.4; }
    .line-dash { fill: none; stroke: #64748b; stroke-width: 1.6; stroke-dasharray: 6 4; }
    .title { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 23px; font-weight: 700; fill: #0f172a; }
    .sub { font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 15px; fill: #334155; }
    .mono { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 14px; fill: #0f172a; }
    .mono-bold { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 15px; font-weight: 700; fill: #0f172a; }
    .mono-blue { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 14px; font-weight: 700; fill: #0369a1; }
    .mono-orange { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 14px; font-weight: 700; fill: #c2410c; }
    .label { font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 13px; fill: #475569; }
    .stamp { font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 11px; fill: #475569; letter-spacing: 0.5px; }
  </style>
  <rect width="1200" height="675" class="bg"/>
  <rect x="25" y="25" width="1150" height="625" fill="url(#majorGrid)"/>
  <rect x="25" y="25" width="1150" height="625" class="frame"/>
  <rect x="31" y="31" width="1138" height="613" class="inner-frame"/>
'''


def footer_block(code: str, title: str, subtitle: str) -> str:
    return f'''
  <rect x="31" y="31" width="1138" height="68" fill="#f8fafc" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="31" y="31" width="135" height="68" fill="#0369a1"/>
  <text x="98" y="72" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#ffffff">{code}</text>
  <text x="188" y="61" class="title">{title}</text>
  <text x="188" y="84" class="sub">{subtitle}</text>

  <rect x="775" y="592" width="394" height="52" fill="#f8fafc" stroke="#1e293b" stroke-width="1.5"/>
  <line x1="910" y1="592" x2="910" y2="644" stroke="#475569" stroke-width="1"/>
  <line x1="1060" y1="592" x2="1060" y2="644" stroke="#475569" stroke-width="1"/>
  <text x="842" y="613" text-anchor="middle" class="stamp">GO-TEXTBOOK-V2</text>
  <text x="842" y="632" text-anchor="middle" class="mono-blue">VOL.3 · GO 1.24</text>
  <text x="985" y="613" text-anchor="middle" class="stamp">ЛИСТ / ЧЕРТЁЖ</text>
  <text x="985" y="632" text-anchor="middle" class="mono">{code}</text>
  <text x="1115" y="613" text-anchor="middle" class="stamp">МАСШТАБ</text>
  <text x="1115" y="632" text-anchor="middle" class="mono">1 : 1</text>
</svg>
'''


COVERS = [
    {
        "dir": "sources/1. Промышленный HTTP-сервис на Go",
        "filename": "cover-module-01-http-service.svg",
        "code": "MOD 01",
        "title": "ПРОМЫШЛЕННЫЙ HTTP-СЕРВИС НА GO",
        "subtitle": "12 глав: ServeMux 1.22+, цепочка middleware, строгий JSON, дедлайны SLA, явный DI, RFC 9457 и Graceful Shutdown",
        "caption": "Инженерная карта Модуля 1: конвейер middleware, строгая валидация и жизненный цикл сервиса OrderStream (project/step01/)",
        "alt": "Инженерный чертёж Модуля 1: цепочка middleware HTTP-сервера OrderStream, конфиг, DI, RFC 9457 и worker pool",
        "body": '''
  <rect x="60" y="135" width="360" height="420" rx="6" class="box"/>
  <text x="240" y="166" text-anchor="middle" class="mono-blue">1. КОНВЕЙЕР MIDDLEWARE</text>
  <rect x="85" y="188" width="310" height="44" class="box-dark"/>
  <text x="240" y="215" text-anchor="middle" class="mono-bold">RequestID (X-Request-Id)</text>
  <line x1="240" y1="232" x2="240" y2="250" class="line" marker-end="url(#arrow)"/>
  <rect x="85" y="252" width="310" height="44" class="box-warm"/>
  <text x="240" y="279" text-anchor="middle" class="mono-orange">Recovery (recover → 500)</text>
  <line x1="240" y1="296" x2="240" y2="314" class="line" marker-end="url(#arrow)"/>
  <rect x="85" y="316" width="310" height="44" class="box-dark"/>
  <text x="240" y="343" text-anchor="middle" class="mono-bold">slog Audit + MaxBytesReader</text>
  <line x1="240" y1="360" x2="240" y2="378" class="line" marker-end="url(#arrow)"/>
  <rect x="85" y="380" width="310" height="44" class="box-accent"/>
  <text x="240" y="407" text-anchor="middle" class="mono-blue">WithTimeout + ServeMux 1.24</text>
  <line x1="240" y1="424" x2="240" y2="444" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="85" y="446" width="310" height="84" class="box"/>
  <text x="240" y="472" text-anchor="middle" class="mono-bold">Handler → Strict JSON</text>
  <text x="240" y="494" text-anchor="middle" class="label">DisallowUnknownFields + io.EOF</text>
  <text x="240" y="514" text-anchor="middle" class="label">Ошибки: RFC 9457 problem+json</text>

  <rect x="460" y="135" width="320" height="230" rx="6" class="box-accent"/>
  <text x="620" y="166" text-anchor="middle" class="mono-blue">2. 12-FACTOR &amp; ЯВНЫЙ DI</text>
  <rect x="485" y="188" width="270" height="58" class="box"/>
  <text x="620" y="212" text-anchor="middle" class="mono-bold">LoadConfigFromEnv + Validate</text>
  <text x="620" y="232" text-anchor="middle" class="label">Fail-fast при старте процесса</text>
  <rect x="485" y="264" width="270" height="78" class="box"/>
  <text x="620" y="290" text-anchor="middle" class="mono-bold">NewService(cfg, store, pool)</text>
  <text x="620" y="312" text-anchor="middle" class="label">Интерфейсы на стороне потребителя</text>
  <text x="620" y="330" text-anchor="middle" class="label">Ноль глобального состояния</text>

  <rect x="820" y="135" width="320" height="230" rx="6" class="box-warm"/>
  <text x="980" y="166" text-anchor="middle" class="mono-orange">3. GRACEFUL DRAIN</text>
  <rect x="845" y="188" width="270" height="52" class="box"/>
  <text x="980" y="212" text-anchor="middle" class="mono-bold">SIGTERM → /readyz = 503</text>
  <text x="980" y="230" text-anchor="middle" class="label">/healthz остаётся 200 OK</text>
  <line x1="980" y1="240" x2="980" y2="262" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="845" y="264" width="270" height="78" class="box"/>
  <text x="980" y="290" text-anchor="middle" class="mono-bold">srv.Shutdown + pool.Close</text>
  <text x="980" y="312" text-anchor="middle" class="label">Дочитывание in-flight HTTP</text>
  <text x="980" y="330" text-anchor="middle" class="label">и очереди WorkerPool</text>

  <rect x="460" y="395" width="680" height="160" rx="6" class="box"/>
  <text x="800" y="426" text-anchor="middle" class="mono-bold">ЗАЩИТА ДОМЕНА ORDERSTREAM (STEP 01)</text>
  <rect x="490" y="448" width="195" height="84" class="box-dark"/>
  <text x="587" y="476" text-anchor="middle" class="mono-bold">Деньги в int64</text>
  <text x="587" y="500" text-anchor="middle" class="label">price_minor в копейках</text>
  <text x="587" y="518" text-anchor="middle" class="label">Никакого float64</text>
  <rect x="705" y="448" width="195" height="84" class="box-accent"/>
  <text x="802" y="476" text-anchor="middle" class="mono-blue">Бюджет SLA</text>
  <text x="802" y="500" text-anchor="middle" class="label">r.Context() → вниз</text>
  <text x="802" y="518" text-anchor="middle" class="label">WithTimeoutCause</text>
  <rect x="920" y="448" width="195" height="84" class="box-warm"/>
  <text x="1017" y="476" text-anchor="middle" class="mono-orange">Аудит в slog</text>
  <text x="1017" y="500" text-anchor="middle" class="label">JSON-строки + trace_id</text>
  <text x="1017" y="518" text-anchor="middle" class="label">Без утечки секретов</text>
'''
    },
    {
        "dir": "sources/2. Проектирование REST API, контракты и OpenAPI",
        "filename": "cover-module-02-rest-openapi.svg",
        "code": "MOD 02",
        "title": "ПРОЕКТИРОВАНИЕ REST API, КОНТРАКТЫ И OPENAPI",
        "subtitle": "14 глав: Resource-Oriented Design, cursor-пагинация, ETag, Idempotency-Key, Rate Limiting и OpenAPI 3.1",
        "caption": "Инженерная карта Модуля 2: контракты REST v1, защита от дублей по Idempotency-Key и API-first схема OpenAPI (project/step02/)",
        "alt": "Инженерный чертёж Модуля 2: жизненный цикл REST-контракта, Idempotency-Key, ETag 304, Token Bucket и OpenAPI 3.1",
        "body": '''
  <rect x="60" y="135" width="335" height="235" rx="6" class="box-accent"/>
  <text x="227" y="166" text-anchor="middle" class="mono-blue">1. IDEMPOTENCY-KEY</text>
  <rect x="85" y="188" width="285" height="52" class="box"/>
  <text x="227" y="211" text-anchor="middle" class="mono-bold">POST /v1/orders + Key + SHA256</text>
  <text x="227" y="229" text-anchor="middle" class="label">Повтор сети с тем же телом</text>
  <line x1="160" y1="240" x2="160" y2="274" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="295" y1="240" x2="295" y2="274" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="82" y="276" width="142" height="72" class="box-dark"/>
  <text x="153" y="302" text-anchor="middle" class="mono-blue">Тот же хеш</text>
  <text x="153" y="324" text-anchor="middle" class="label">200 OK Replay</text>
  <rect x="234" y="276" width="142" height="72" class="box-warm"/>
  <text x="305" y="302" text-anchor="middle" class="mono-orange">Другой хеш</text>
  <text x="305" y="324" text-anchor="middle" class="label">409 Conflict</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-blue">2. КЭШ ETAG &amp; ПАГИНАЦИЯ</text>
  <rect x="455" y="188" width="290" height="74" class="box-dark"/>
  <text x="600" y="213" text-anchor="middle" class="mono-bold">If-None-Match → 304 Not Modified</text>
  <text x="600" y="233" text-anchor="middle" class="mono">If-Match (PATCH) → 412 Stale ETag</text>
  <text x="600" y="251" text-anchor="middle" class="label">Optimistic Concurrency поверх HTTP</text>
  <rect x="455" y="278" width="290" height="70" class="box-accent"/>
  <text x="600" y="304" text-anchor="middle" class="mono-blue">Cursor Pagination (keyset)</text>
  <text x="600" y="326" text-anchor="middle" class="label">O(log N) без дрейфа страниц OFFSET</text>

  <rect x="805" y="135" width="335" height="235" rx="6" class="box-warm"/>
  <text x="972" y="166" text-anchor="middle" class="mono-orange">3. RATE LIMIT &amp; QUOTAS</text>
  <rect x="830" y="188" width="285" height="74" class="box"/>
  <text x="972" y="213" text-anchor="middle" class="mono-bold">Token Bucket / Sliding Window</text>
  <text x="972" y="233" text-anchor="middle" class="mono">RateLimit-Remaining · Retry-After</text>
  <text x="972" y="251" text-anchor="middle" class="label">429 Too Many Requests</text>
  <rect x="830" y="278" width="285" height="70" class="box"/>
  <text x="972" y="304" text-anchor="middle" class="mono-bold">Эволюция и Sunset</text>
  <text x="972" y="326" text-anchor="middle" class="label">Backward compatibility без ломки</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">API-FIRST КОНВЕЙЕР: OPENAPI 3.1 → КОДОГЕНЕРАЦИЯ GO</text>
  <rect x="95" y="448" width="275" height="86" class="box-accent"/>
  <text x="232" y="476" text-anchor="middle" class="mono-blue">api/openapi.yaml</text>
  <text x="232" y="498" text-anchor="middle" class="label">Схемы, статусы, ProblemDetails</text>
  <text x="232" y="518" text-anchor="middle" class="label">Единый источник контракта</text>
  <line x1="370" y1="491" x2="455" y2="491" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="460" y="448" width="280" height="86" class="box-dark"/>
  <text x="600" y="476" text-anchor="middle" class="mono-bold">oapi-codegen / ogen</text>
  <text x="600" y="498" text-anchor="middle" class="label">Типизированные серверы</text>
  <text x="600" y="518" text-anchor="middle" class="label">и клиенты без ручной рутины</text>
  <line x1="740" y1="491" x2="825" y2="491" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="830" y="448" width="275" height="86" class="box-warm"/>
  <text x="967" y="476" text-anchor="middle" class="mono-orange">Живая документация</text>
  <text x="967" y="498" text-anchor="middle" class="label">Примеры curl и сценарии ошибок</text>
  <text x="967" y="518" text-anchor="middle" class="label">Синхронно с CI-проверкой</text>
'''
    },
    {
        "dir": "sources/3. gRPC, GraphQL, Real-time и API Gateway",
        "filename": "cover-module-03-grpc-realtime.svg",
        "code": "MOD 03",
        "title": "GRPC, GRAPHQL, REAL-TIME И API GATEWAY",
        "subtitle": "13 глав: Protobuf wire format, gRPC поверх HTTP/2, GraphQL DataLoader, WebSocket, SSE, Gateway и BFF",
        "caption": "Инженерная карта Модуля 3: бинарный Protobuf, gRPC Streaming, потоки SSE и агрегация BFF (project/step03/)",
        "alt": "Инженерный чертёж Модуля 3: Protobuf varint, четыре режима gRPC, SSE/WebSocket и паттерн BFF",
        "body": '''
  <rect x="60" y="135" width="335" height="235" rx="6" class="box-accent"/>
  <text x="227" y="166" text-anchor="middle" class="mono-blue">1. PROTOBUF WIRE FORMAT</text>
  <rect x="85" y="188" width="285" height="58" class="box"/>
  <text x="227" y="213" text-anchor="middle" class="mono-bold">[Tag: (field &lt;&lt; 3) | wireType]</text>
  <text x="227" y="233" text-anchor="middle" class="label">Varint · Length-Delimited · reserved</text>
  <rect x="85" y="264" width="285" height="82" class="box-dark"/>
  <text x="227" y="290" text-anchor="middle" class="mono-bold">gRPC поверх HTTP/2</text>
  <text x="227" y="312" text-anchor="middle" class="label">Unary · Server · Client · Bidi</text>
  <text x="227" y="330" text-anchor="middle" class="label">Интерцепторы, Metadata, Deadlines</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-blue">2. GRAPHQL И REAL-TIME</text>
  <rect x="455" y="188" width="290" height="72" class="box-warm"/>
  <text x="600" y="214" text-anchor="middle" class="mono-orange">GraphQL + DataLoader</text>
  <text x="600" y="234" text-anchor="middle" class="label">Батчинг против N+1 и лимит глубины</text>
  <rect x="455" y="276" width="290" height="72" class="box-accent"/>
  <text x="600" y="302" text-anchor="middle" class="mono-blue">WebSocket · SSE · Long Polling</text>
  <text x="600" y="324" text-anchor="middle" class="label">text/event-stream и Last-Event-ID</text>

  <rect x="805" y="135" width="335" height="235" rx="6" class="box"/>
  <text x="972" y="166" text-anchor="middle" class="mono-orange">3. API GATEWAY &amp; BFF</text>
  <rect x="830" y="188" width="285" height="62" class="box-dark"/>
  <text x="972" y="213" text-anchor="middle" class="mono-bold">Единая точка входа</text>
  <text x="972" y="233" text-anchor="middle" class="label">Маршрутизация без бизнес-логики</text>
  <line x1="972" y1="250" x2="972" y2="274" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="830" y="276" width="285" height="72" class="box-accent"/>
  <text x="972" y="302" text-anchor="middle" class="mono-blue">BuildBFFSummary (step03)</text>
  <text x="972" y="324" text-anchor="middle" class="label">Параллельный сбор с общим ctx</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">МАТРИЦА ВЫБОРА ТРАНСПОРТА В ORDERSTREAM</text>
  <rect x="88" y="448" width="240" height="86" class="box-dark"/>
  <text x="208" y="476" text-anchor="middle" class="mono-bold">Публичный REST/JSON</text>
  <text x="208" y="498" text-anchor="middle" class="label">Внешние клиенты, CDN,</text>
  <text x="208" y="518" text-anchor="middle" class="label">ETag и OpenAPI</text>
  <rect x="348" y="448" width="240" height="86" class="box-accent"/>
  <text x="468" y="476" text-anchor="middle" class="mono-blue">Межсервисный gRPC</text>
  <text x="468" y="498" text-anchor="middle" class="label">Компактный binary wire,</text>
  <text x="468" y="518" text-anchor="middle" class="label">строгие proto3-контракты</text>
  <rect x="608" y="448" width="240" height="86" class="box-warm"/>
  <text x="728" y="476" text-anchor="middle" class="mono-orange">SSE / WebSocket</text>
  <text x="728" y="498" text-anchor="middle" class="label">Live-статусы заказов</text>
  <text x="728" y="518" text-anchor="middle" class="label">или двусторонний чат</text>
  <rect x="868" y="448" width="245" height="86" class="box-dark"/>
  <text x="990" y="476" text-anchor="middle" class="mono-bold">Транскодирование</text>
  <text x="990" y="498" text-anchor="middle" class="label">grpc-gateway и ConnectRPC</text>
  <text x="990" y="518" text-anchor="middle" class="label">из одного .proto-файла</text>
'''
    },
    {
        "dir": "sources/4. Продвинутый Go Toolchain, модули и CI_CD",
        "filename": "cover-module-04-toolchain-ci.svg",
        "code": "MOD 04",
        "title": "ПРОДВИНУТЫЙ GO TOOLCHAIN, МОДУЛИ И CI/CD",
        "subtitle": "15 глав: cmd/go, MVS, SemVer v2+, go.work, golangci-lint, Makefile/Taskfile, кросс-сборка и GoReleaser",
        "caption": "Инженерная карта Модуля 4: граф сборки cmd/go, выбор версий MVS, quality gates и релизный конвейер",
        "alt": "Инженерный чертёж Модуля 4: архитектура Go Toolchain, алгоритм MVS, линтеры и CI/CD пайплайн",
        "body": '''
  <rect x="60" y="135" width="335" height="235" rx="6" class="box"/>
  <text x="227" y="166" text-anchor="middle" class="mono-blue">1. МОДУЛИ И АЛГОРИТМ MVS</text>
  <rect x="85" y="188" width="285" height="72" class="box-accent"/>
  <text x="227" y="214" text-anchor="middle" class="mono-blue">go.mod + go.sum + GOSUMDB</text>
  <text x="227" y="234" text-anchor="middle" class="label">Минимально достаточная версия</text>
  <text x="227" y="250" text-anchor="middle" class="label">без недетерминированного SAT</text>
  <rect x="85" y="276" width="285" height="72" class="box-dark"/>
  <text x="227" y="302" text-anchor="middle" class="mono-bold">v2+ · replace · tool · go.work</text>
  <text x="227" y="324" text-anchor="middle" class="label">Монорепозитории и CLI-инструменты</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-blue">2. ГИГИЕНА И QUALITY GATES</text>
  <rect x="455" y="188" width="290" height="72" class="box-dark"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">gofmt · go vet · go fix · generate</text>
  <text x="600" y="236" text-anchor="middle" class="label">Интроспекция через go list -json</text>
  <rect x="455" y="276" width="290" height="72" class="box-warm"/>
  <text x="600" y="302" text-anchor="middle" class="mono-orange">golangci-lint (.golangci.yml)</text>
  <text x="600" y="324" text-anchor="middle" class="label">Ворота качества в Makefile / Taskfile</text>

  <rect x="805" y="135" width="335" height="235" rx="6" class="box-accent"/>
  <text x="972" y="166" text-anchor="middle" class="mono-blue">3. СБОРКА И КРОСС-КОМПИЛЯЦИЯ</text>
  <rect x="830" y="188" width="285" height="72" class="box"/>
  <text x="972" y="214" text-anchor="middle" class="mono-bold">CGO_ENABLED=0 GOOS=linux</text>
  <text x="972" y="236" text-anchor="middle" class="label">Статический бинарник без glibc</text>
  <rect x="830" y="276" width="285" height="72" class="box"/>
  <text x="972" y="302" text-anchor="middle" class="mono-bold">-trimpath -ldflags "-s -w"</text>
  <text x="972" y="324" text-anchor="middle" class="label">Воспроизводимые артефакты (SHA256)</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">ПОТОК ДОСТАВКИ: ОТ КОММИТА ДО РЕЛИЗА GORELEASER</text>
  <rect x="88" y="452" width="190" height="76" class="box-dark"/>
  <text x="183" y="484" text-anchor="middle" class="mono-bold">1. fmt + vet</text>
  <text x="183" y="506" text-anchor="middle" class="label">Статический анализ</text>
  <line x1="278" y1="490" x2="318" y2="490" class="line" marker-end="url(#arrow)"/>
  <rect x="322" y="452" width="190" height="76" class="box-accent"/>
  <text x="417" y="484" text-anchor="middle" class="mono-blue">2. golangci-lint</text>
  <text x="417" y="506" text-anchor="middle" class="label">Контракты качества</text>
  <line x1="512" y1="490" x2="552" y2="490" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="556" y="452" width="220" height="76" class="box-accent"/>
  <text x="666" y="484" text-anchor="middle" class="mono-blue">3. go test -race</text>
  <text x="666" y="506" text-anchor="middle" class="label">Кэш GOMODCACHE/GOCACHE</text>
  <line x1="776" y1="490" x2="816" y2="490" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="820" y="452" width="290" height="76" class="box-warm"/>
  <text x="965" y="484" text-anchor="middle" class="mono-orange">4. GoReleaser + Changelog</text>
  <text x="965" y="506" text-anchor="middle" class="label">Матрица ОС/архитектур и checksums</text>
'''
    },
    {
        "dir": "sources/5. Промышленное тестирование — архитектура, моки и контракты",
        "filename": "cover-module-05-testing-contracts.svg",
        "code": "MOD 05",
        "title": "ПРОМЫШЛЕННОЕ ТЕСТИРОВАНИЕ: МОКИ И КОНТРАКТЫ",
        "subtitle": "14 глав: пирамида, детерминизм, Table-Driven, t.Parallel, Golden tests, Fake vs Mock, httptest, bufconn и Pact",
        "caption": "Инженерная карта Модуля 5: пирамида тестирования, дублёры кода и контрактная проверка HTTP/gRPC (project/step04/)",
        "alt": "Инженерный чертёж Модуля 5: пирамида тестирования, матрица Fake/Stub/Spy/Mock и проверка контрактов",
        "body": '''
  <rect x="60" y="135" width="330" height="235" rx="6" class="box-accent"/>
  <text x="225" y="166" text-anchor="middle" class="mono-blue">1. ДЕТЕРМИНИЗМ И TESTING</text>
  <rect x="85" y="188" width="280" height="72" class="box"/>
  <text x="225" y="214" text-anchor="middle" class="mono-bold">t.Run · t.Parallel · t.Helper</text>
  <text x="225" y="236" text-anchor="middle" class="label">Изоляция: t.TempDir, t.Setenv, Cleanup</text>
  <rect x="85" y="276" width="280" height="72" class="box-dark"/>
  <text x="225" y="302" text-anchor="middle" class="mono-bold">Plain Go vs testify + Golden</text>
  <text x="225" y="324" text-anchor="middle" class="label">Быстрый диагноз при падении</text>

  <rect x="425" y="135" width="350" height="235" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-blue">2. ДУБЛЁРЫ БЕЗ OVERMOCKING</text>
  <rect x="450" y="188" width="142" height="72" class="box-accent"/>
  <text x="521" y="216" text-anchor="middle" class="mono-blue">Fake</text>
  <text x="521" y="238" text-anchor="middle" class="label">Рабочая модель</text>
  <rect x="608" y="188" width="142" height="72" class="box-dark"/>
  <text x="679" y="216" text-anchor="middle" class="mono-bold">Stub / Spy</text>
  <text x="679" y="238" text-anchor="middle" class="label">SpyPublisher</text>
  <rect x="450" y="276" width="300" height="72" class="box-warm"/>
  <text x="600" y="302" text-anchor="middle" class="mono-orange">gomock / testify/mock</text>
  <text x="600" y="324" text-anchor="middle" class="label">Осторожно: хрупкость при рефакторинге</text>

  <rect x="810" y="135" width="330" height="235" rx="6" class="box-warm"/>
  <text x="975" y="166" text-anchor="middle" class="mono-orange">3. API И КОНТРАКТЫ</text>
  <rect x="835" y="188" width="280" height="72" class="box"/>
  <text x="975" y="214" text-anchor="middle" class="mono-bold">httptest &amp; gRPC bufconn</text>
  <text x="975" y="236" text-anchor="middle" class="label">Полный стек в памяти без портов</text>
  <rect x="835" y="276" width="280" height="72" class="box"/>
  <text x="975" y="302" text-anchor="middle" class="mono-bold">OpenAPI &amp; CDC (Pact)</text>
  <text x="975" y="324" text-anchor="middle" class="label">Защита от дрейфа схем</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">ПИРАМИДА ОБРАТНОЙ СВЯЗИ ORDERSTREAM</text>
  <rect x="90" y="452" width="320" height="80" class="box-accent"/>
  <text x="250" y="482" text-anchor="middle" class="mono-blue">Unit + Domain (миллисекунды)</text>
  <text x="250" y="506" text-anchor="middle" class="label">Детерминированы, без сети и БД</text>
  <rect x="440" y="452" width="320" height="80" class="box-dark"/>
  <text x="600" y="482" text-anchor="middle" class="mono-bold">Contract + In-Memory Transport</text>
  <text x="600" y="506" text-anchor="middle" class="label">httptest, bufconn, Golden snapshots</text>
  <rect x="790" y="452" width="320" height="80" class="box-warm"/>
  <text x="950" y="482" text-anchor="middle" class="mono-orange">Integration + E2E (секунды)</text>
  <text x="950" y="506" text-anchor="middle" class="label">Точечная проверка реальных границ</text>
'''
    },
    {
        "dir": "sources/6. Интеграционные тесты, конкурентность, фаззинг и QA в CI",
        "filename": "cover-module-06-integration-fuzz-qa.svg",
        "code": "MOD 06",
        "title": "ИНТЕГРАЦИЯ, КОНКУРЕНТНОСТЬ, ФАЗЗИНГ И QA В CI",
        "subtitle": "14 глав: testcontainers-go, go test -race, дедлоки, FakeClock, go test -fuzz, Property-Based, p95/p99 и CI",
        "caption": "Инженерная карта Модуля 6: эфемерные контейнеры, детектор гонок -race, виртуальное время и фаззинг (project/step04/)",
        "alt": "Инженерный чертёж Модуля 6: Testcontainers, гонки данных под -race, FakeClock, Fuzzing и перцентили p95/p99",
        "body": '''
  <rect x="60" y="135" width="335" height="235" rx="6" class="box"/>
  <text x="227" y="166" text-anchor="middle" class="mono-blue">1. TESTCONTAINERS-GO</text>
  <rect x="85" y="188" width="285" height="72" class="box-accent"/>
  <text x="227" y="214" text-anchor="middle" class="mono-blue">PostgreSQL · Redis · Kafka</text>
  <text x="227" y="236" text-anchor="middle" class="label">Случайные порты + wait-стратегии</text>
  <rect x="85" y="276" width="285" height="72" class="box-dark"/>
  <text x="227" y="302" text-anchor="middle" class="mono-bold">Rollback vs TRUNCATE + Ryuk</text>
  <text x="227" y="324" text-anchor="middle" class="label">Стабы WireMock для внешнего HTTP</text>

  <rect x="430" y="135" width="340" height="235" rx="6" class="box-warm"/>
  <text x="600" y="166" text-anchor="middle" class="mono-orange">2. ГОНКИ И ДЕТЕРМИНИЗМ</text>
  <rect x="455" y="188" width="290" height="72" class="box"/>
  <text x="600" y="214" text-anchor="middle" class="mono-bold">go test -race (ThreadSanitizer)</text>
  <text x="600" y="236" text-anchor="middle" class="label">Ловля data race, дедлоков и утечек</text>
  <rect x="455" y="276" width="290" height="72" class="box"/>
  <text x="600" y="302" text-anchor="middle" class="mono-bold">FakeClock + Барьер горутин</text>
  <text x="600" y="324" text-anchor="middle" class="label">Ноль time.Sleep и flaky-падений</text>

  <rect x="805" y="135" width="335" height="235" rx="6" class="box-accent"/>
  <text x="972" y="166" text-anchor="middle" class="mono-blue">3. ФАЗЗИНГ И НАГРУЗКА</text>
  <rect x="830" y="188" width="285" height="72" class="box"/>
  <text x="972" y="214" text-anchor="middle" class="mono-bold">go test -fuzz + Property-Based</text>
  <text x="972" y="236" text-anchor="middle" class="label">1M+ мутаций FuzzParseOrderRequest</text>
  <rect x="830" y="276" width="285" height="72" class="box-dark"/>
  <text x="972" y="302" text-anchor="middle" class="mono-bold">Load / Stress и хвосты p95/p99</text>
  <text x="972" y="324" text-anchor="middle" class="label">Защита от Coordinated Omission</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">ДВУХСКОРОСТНОЙ КОНВЕЙЕР QA В CI</text>
  <rect x="90" y="452" width="465" height="80" class="box-accent"/>
  <text x="322" y="482" text-anchor="middle" class="mono-blue">Каждый PR (секунды)</text>
  <text x="322" y="506" text-anchor="middle" class="label">Unit + Race Detector + Регрессионный корпус Fuzz</text>
  <line x1="555" y1="492" x2="625" y2="492" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="630" y="452" width="480" height="80" class="box-warm"/>
  <text x="870" y="482" text-anchor="middle" class="mono-orange">Интеграционный &amp; Ночной прогон</text>
  <text x="870" y="506" text-anchor="middle" class="label">Testcontainers + длительный -fuzz + Load Stress p99</text>
'''
    },
    {
        "dir": "sources/7. Архитектура сервисов и System Design",
        "filename": "cover-module-07-architecture-design.svg",
        "code": "MOD 07",
        "title": "АРХИТЕКТУРА СЕРВИСОВ И SYSTEM DESIGN",
        "subtitle": "15 глав: SLA/SLO, модульный монолит vs микросервисы, DDD, Hexagonal/Clean, cmd/internal, Strangler Fig",
        "caption": "Инженерная карта Модуля 7: гексагональные порты/адаптеры, границы агрегатов DDD и эволюция архитектуры (project/step05/)",
        "alt": "Инженерный чертёж Модуля 7: Hexagonal Architecture, агрегат OrderAggregate, модульный монолит и System Design",
        "body": '''
  <rect x="60" y="135" width="365" height="235" rx="6" class="box-accent"/>
  <text x="242" y="166" text-anchor="middle" class="mono-blue">1. ГЕКСАГОНАЛЬНОЕ ЯДРО (STEP 05)</text>
  <rect x="85" y="190" width="315" height="72" class="box"/>
  <text x="242" y="216" text-anchor="middle" class="mono-bold">OrderAggregate + Money (int64)</text>
  <text x="242" y="238" text-anchor="middle" class="label">PENDING → RESERVED → PAID / CANCELLED</text>
  <line x1="242" y1="262" x2="242" y2="282" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="85" y="284" width="315" height="66" class="box-dark"/>
  <text x="242" y="310" text-anchor="middle" class="mono-bold">Порты: OrderRepository, EventSink</text>
  <text x="242" y="330" text-anchor="middle" class="label">Адаптеры БД/HTTP зависят от ядра</text>

  <rect x="460" y="135" width="320" height="235" rx="6" class="box"/>
  <text x="620" y="166" text-anchor="middle" class="mono-blue">2. ЭВОЛЮЦИЯ ГРАНИЦ</text>
  <rect x="485" y="190" width="270" height="46" class="box-dark"/>
  <text x="620" y="218" text-anchor="middle" class="mono-bold">Модульный монолит (Bounded Contexts)</text>
  <line x1="620" y1="236" x2="620" y2="254" class="line" marker-end="url(#arrow)"/>
  <rect x="485" y="256" width="270" height="44" class="box-warm"/>
  <text x="620" y="283" text-anchor="middle" class="mono-orange">Strangler Fig без простоя</text>
  <line x1="620" y1="300" x2="620" y2="316" class="line" marker-end="url(#arrow)"/>
  <rect x="485" y="318" width="270" height="36" class="box-accent"/>
  <text x="620" y="341" text-anchor="middle" class="mono-blue">Микросервисы там, где есть масштаб</text>

  <rect x="815" y="135" width="325" height="235" rx="6" class="box"/>
  <text x="977" y="166" text-anchor="middle" class="mono-orange">3. SYSTEM DESIGN</text>
  <rect x="840" y="190" width="275" height="72" class="box-dark"/>
  <text x="977" y="216" text-anchor="middle" class="mono-bold">SLA / SLO / Error Budget</text>
  <text x="977" y="238" text-anchor="middle" class="label">Закон Литтла, Latency vs Throughput</text>
  <rect x="840" y="278" width="275" height="72" class="box-warm"/>
  <text x="977" y="304" text-anchor="middle" class="mono-orange">Cost &amp; Антипаттерны</text>
  <text x="977" y="326" text-anchor="middle" class="label">Нет распределённому монолиту</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">СТРУКТУРА GO-ПРОЕКТА И ПОТОКИ ДАННЫХ</text>
  <rect x="90" y="452" width="315" height="80" class="box-dark"/>
  <text x="247" y="482" text-anchor="middle" class="mono-bold">cmd/ + internal/ + Explicit DI</text>
  <text x="247" y="506" text-anchor="middle" class="label">Сборка зависимостей в точке входа</text>
  <rect x="440" y="452" width="320" height="80" class="box-accent"/>
  <text x="600" y="482" text-anchor="middle" class="mono-blue">Stateless vs Stateful граница</text>
  <text x="600" y="506" text-anchor="middle" class="label">Состояние вынесено в БД / кэш</text>
  <rect x="795" y="452" width="315" height="80" class="box-warm"/>
  <text x="952" y="482" text-anchor="middle" class="mono-orange">Data Pipelines &amp; Backpressure</text>
  <text x="952" y="506" text-anchor="middle" class="label">Защита памяти от всплесков трафика</text>
'''
    },
    {
        "dir": "sources/8. Фундамент асинхронности, RabbitMQ и NATS",
        "filename": "cover-module-08-rabbitmq-nats.svg",
        "code": "MOD 08",
        "title": "АСИНХРОННОСТЬ, RABBITMQ И NATS",
        "subtitle": "14 глав: семантики доставки, AMQP Exchanges/Bindings, ACK/NACK, QoS Prefetch, DLX, Quorum Queues и NATS JetStream",
        "caption": "Инженерная карта Модуля 8: семантики доставки, маршрутизация RabbitMQ, отложенные ретраи DLX и субъекты NATS (project/step06/)",
        "alt": "Инженерный чертёж Модуля 8: RabbitMQ Exchange/Queue/DLQ, QoS prefetch, NATS JetStream и матрица брокеров",
        "body": '''
  <rect x="60" y="135" width="375" height="235" rx="6" class="box-accent"/>
  <text x="247" y="166" text-anchor="middle" class="mono-blue">1. СЕМАНТИКИ ДОСТАВКИ</text>
  <rect x="85" y="188" width="325" height="48" class="box"/>
  <text x="247" y="217" text-anchor="middle" class="mono-bold">At-Most-Once → может терять</text>
  <rect x="85" y="246" width="325" height="52" class="box-dark"/>
  <text x="247" y="276" text-anchor="middle" class="mono-blue">At-Least-Once + Idempotency</text>
  <rect x="85" y="308" width="325" height="44" class="box-warm"/>
  <text x="247" y="335" text-anchor="middle" class="mono-orange">Backpressure + Durability (fsync)</text>

  <rect x="465" y="135" width="345" height="235" rx="6" class="box"/>
  <text x="637" y="166" text-anchor="middle" class="mono-blue">2. RABBITMQ (AMQP 0-9-1)</text>
  <rect x="490" y="188" width="295" height="52" class="box-dark"/>
  <text x="637" y="211" text-anchor="middle" class="mono-bold">Exchanges: Direct / Fanout / Topic</text>
  <text x="637" y="229" text-anchor="middle" class="label">Шаблоны * и # · Publisher Confirms</text>
  <line x1="637" y1="240" x2="637" y2="264" class="line" marker-end="url(#arrow)"/>
  <rect x="490" y="266" width="295" height="82" class="box-warm"/>
  <text x="637" y="292" text-anchor="middle" class="mono-orange">QoS Prefetch + ACK/NACK → DLX</text>
  <text x="637" y="314" text-anchor="middle" class="label">Wait Queues + Quorum Queues (Raft)</text>
  <text x="637" y="334" text-anchor="middle" class="label">Защита от Poison Message Loop</text>

  <rect x="840" y="135" width="300" height="235" rx="6" class="box"/>
  <text x="990" y="166" text-anchor="middle" class="mono-blue">3. NATS &amp; JETSTREAM</text>
  <rect x="865" y="188" width="250" height="72" class="box-accent"/>
  <text x="990" y="214" text-anchor="middle" class="mono-blue">Core NATS (Subject * / &gt;)</text>
  <text x="990" y="236" text-anchor="middle" class="label">Request-Reply и субмиллисекунды</text>
  <rect x="865" y="276" width="250" height="72" class="box-dark"/>
  <text x="990" y="302" text-anchor="middle" class="mono-bold">JetStream Persistence</text>
  <text x="990" y="324" text-anchor="middle" class="label">Raft-стримы и pull-консьюмеры</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">ПРАКТИКА ORDERSTREAM (STEP 06): МАРШРУТИЗАЦИЯ И DLQ</text>
  <rect x="90" y="452" width="290" height="80" class="box-dark"/>
  <text x="235" y="482" text-anchor="middle" class="mono-bold">orders.ru.created</text>
  <text x="235" y="506" text-anchor="middle" class="label">Topic / Subject матчер</text>
  <line x1="380" y1="492" x2="435" y2="492" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="440" y="452" width="310" height="80" class="box-accent"/>
  <text x="595" y="482" text-anchor="middle" class="mono-blue">ConsumeBatch(prefetch)</text>
  <text x="595" y="506" text-anchor="middle" class="label">Повтор с бюджетом MaxRetries</text>
  <line x1="750" y1="492" x2="805" y2="492" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="810" y="452" width="300" height="80" class="box-warm"/>
  <text x="960" y="482" text-anchor="middle" class="mono-orange">billing.q.dlq</text>
  <text x="960" y="506" text-anchor="middle" class="label">Карантин + DeadReason для разбора</text>
'''
    },
    {
        "dir": "sources/9. Apache Kafka и потоковая обработка",
        "filename": "cover-module-09-apache-kafka.svg",
        "code": "MOD 09",
        "title": "APACHE KAFKA И ПОТОКОВАЯ ОБРАБОТКА",
        "subtitle": "12 глав: Commit Log, партиции, Consumer Groups, EOS, сегменты и sendfile, Log Compaction, CDC и Schema Registry",
        "caption": "Инженерная карта Модуля 9: партиционированный журнал коммитов, page cache + sendfile, Debezium CDC и шаг project/step07/",
        "alt": "Инженерный чертёж Модуля 9: партиции Kafka, Consumer Group rebalance, Log Compaction и Schema Registry",
        "body": '''
  <rect x="60" y="135" width="360" height="235" rx="6" class="box-accent"/>
  <text x="240" y="166" text-anchor="middle" class="mono-blue">1. PARTITIONED COMMIT LOG</text>
  <rect x="85" y="188" width="310" height="44" class="box"/>
  <text x="240" y="215" text-anchor="middle" class="mono-bold">P0: [0] [1] [2] [3] → append</text>
  <rect x="85" y="242" width="310" height="44" class="box"/>
  <text x="240" y="269" text-anchor="middle" class="mono-bold">P1: [0] [1] [2] → ключ order_id</text>
  <rect x="85" y="296" width="310" height="52" class="box-dark"/>
  <text x="240" y="320" text-anchor="middle" class="mono-blue">acks=all · ISR · min.insync.replicas</text>
  <text x="240" y="338" text-anchor="middle" class="label">Idempotent (ProducerID, Seq)</text>

  <rect x="450" y="135" width="340" height="235" rx="6" class="box"/>
  <text x="620" y="166" text-anchor="middle" class="mono-blue">2. ДИСК И КООРДИНАЦИЯ</text>
  <rect x="475" y="188" width="290" height="72" class="box-dark"/>
  <text x="620" y="214" text-anchor="middle" class="mono-bold">Сегменты + Page Cache + sendfile</text>
  <text x="620" y="236" text-anchor="middle" class="label">Zero-copy без копирования в heap</text>
  <rect x="475" y="276" width="290" height="72" class="box-warm"/>
  <text x="620" y="302" text-anchor="middle" class="mono-orange">Consumer Groups &amp; Compaction</text>
  <text x="620" y="324" text-anchor="middle" class="label">Кооперативный rebalance · tombstones</text>

  <rect x="820" y="135" width="320" height="235" rx="6" class="box"/>
  <text x="980" y="166" text-anchor="middle" class="mono-orange">3. ЭКОСИСТЕМА ПОТОКОВ</text>
  <rect x="845" y="188" width="270" height="72" class="box-accent"/>
  <text x="980" y="214" text-anchor="middle" class="mono-blue">Kafka Connect + Debezium CDC</text>
  <text x="980" y="236" text-anchor="middle" class="label">Поток из WAL PostgreSQL (pgoutput)</text>
  <rect x="845" y="276" width="270" height="72" class="box-dark"/>
  <text x="980" y="302" text-anchor="middle" class="mono-bold">Schema Registry &amp; franz-go</text>
  <text x="980" y="324" text-anchor="middle" class="label">BACKWARD/FULL · Stateful Streams</text>

  <rect x="60" y="395" width="1080" height="165" rx="6" class="box"/>
  <text x="600" y="426" text-anchor="middle" class="mono-bold">ПРАКТИКА ORDERSTREAM (STEP 07): PARTITIONEDLOG В GO</text>
  <rect x="90" y="452" width="305" height="80" class="box-dark"/>
  <text x="242" y="482" text-anchor="middle" class="mono-bold">PartitionFor(order_id)</text>
  <text x="242" y="506" text-anchor="middle" class="label">FNV-1a: все события заказа в 1 партиции</text>
  <rect x="445" y="452" width="310" height="80" class="box-accent"/>
  <text x="600" y="482" text-anchor="middle" class="mono-blue">AppendIdempotent(pid, seq)</text>
  <text x="600" y="506" text-anchor="middle" class="label">Дедупликация повторов без зазоров</text>
  <rect x="805" y="452" width="305" height="80" class="box-warm"/>
  <text x="957" y="482" text-anchor="middle" class="mono-orange">CompactPartition</text>
  <text x="957" y="506" text-anchor="middle" class="label">Последнее состояние + очистка nil</text>
'''
    },
    {
        "dir": "sources/10. Событийные паттерны, Temporal и финал OrderStream",
        "filename": "cover-module-10-patterns-temporal-final.svg",
        "code": "MOD 10",
        "title": "СОБЫТИЙНЫЕ ПАТТЕРНЫ, TEMPORAL И ФИНАЛ ORDERSTREAM",
        "subtitle": "15 глав: Outbox, Inbox, CQRS, Event Sourcing, Saga, Durable Execution в Temporal, Go-консьюмеры и project/final/",
        "caption": "Инженерная карта Модуля 10: сквозная архитектура OrderStream — от Transactional Outbox и CQRS до replayable Saga (step08/ + final/)",
        "alt": "Инженерный чертёж Модуля 10: Transactional Outbox, Commit Log, Inbox, CQRS Read Model и Temporal Durable Saga",
        "body": '''
  <rect x="60" y="135" width="1080" height="225" rx="6" class="box"/>
  <text x="600" y="166" text-anchor="middle" class="mono-blue">СКВОЗНОЙ ПОТОК НАДЁЖНОСТИ ORDERSTREAM (STEP 08 → FINAL)</text>

  <rect x="85" y="192" width="195" height="140" class="box-accent"/>
  <text x="182" y="220" text-anchor="middle" class="mono-blue">1. Write Tx + Outbox</text>
  <text x="182" y="246" text-anchor="middle" class="mono">OrderAggregate</text>
  <text x="182" y="268" text-anchor="middle" class="mono">+ OutboxRecord</text>
  <text x="182" y="294" text-anchor="middle" class="label">0 двойных записей</text>
  <text x="182" y="314" text-anchor="middle" class="label">в одной транзакции</text>

  <line x1="280" y1="262" x2="318" y2="262" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="322" y="192" width="195" height="140" class="box-dark"/>
  <text x="419" y="220" text-anchor="middle" class="mono-bold">2. Relay → CommitLog</text>
  <text x="419" y="246" text-anchor="middle" class="mono">AppendIdempotent</text>
  <text x="419" y="268" text-anchor="middle" class="mono">orders.lifecycle</text>
  <text x="419" y="294" text-anchor="middle" class="label">Порядок по order_id</text>
  <text x="419" y="314" text-anchor="middle" class="label">Event Sourcing лог</text>

  <line x1="517" y1="262" x2="555" y2="262" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="559" y="192" width="215" height="140" class="box-accent"/>
  <text x="666" y="220" text-anchor="middle" class="mono-blue">3. Inbox + CQRS</text>
  <text x="666" y="246" text-anchor="middle" class="mono">inboxSeen[EventID]</text>
  <text x="666" y="268" text-anchor="middle" class="mono">OrderReadView + ETag</text>
  <text x="666" y="294" text-anchor="middle" class="label">Идемпотентный проектор</text>
  <text x="666" y="314" text-anchor="middle" class="label">+ SSE Live-уведомления</text>

  <line x1="774" y1="262" x2="812" y2="262" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="816" y="192" width="298" height="140" class="box-warm"/>
  <text x="965" y="220" text-anchor="middle" class="mono-orange">4. Durable Saga (Temporal)</text>
  <text x="965" y="246" text-anchor="middle" class="mono">Reserve → Charge → Dispatch</text>
  <text x="965" y="268" text-anchor="middle" class="mono">LIFO: Refund → Release</text>
  <text x="965" y="294" text-anchor="middle" class="label">Детерминированный replay</text>
  <text x="965" y="314" text-anchor="middle" class="label">истории без повторов шагов</text>

  <rect x="60" y="388" width="1080" height="172" rx="6" class="box"/>
  <text x="600" y="420" text-anchor="middle" class="mono-bold">ПРОМЫШЛЕННЫЕ ИНСТРУМЕНТЫ ЭКСПЛУАТАЦИИ И МОСТ К ТОМУ 4</text>
  <rect x="88" y="444" width="235" height="96" class="box-dark"/>
  <text x="205" y="472" text-anchor="middle" class="mono-bold">Консьюмеры Go</text>
  <text x="205" y="496" text-anchor="middle" class="label">Батчинг, poison pills,</text>
  <text x="205" y="516" text-anchor="middle" class="label">шардинг по ключу + drain</text>
  <rect x="348" y="444" width="235" height="96" class="box-accent"/>
  <text x="465" y="472" text-anchor="middle" class="mono-blue">Async Observability</text>
  <text x="465" y="496" text-anchor="middle" class="label">Consumer lag, throughput,</text>
  <text x="465" y="516" text-anchor="middle" class="label">traceparent в заголовках</text>
  <rect x="608" y="444" width="235" height="96" class="box-warm"/>
  <text x="725" y="472" text-anchor="middle" class="mono-orange">Выбор оркестратора</text>
  <text x="725" y="496" text-anchor="middle" class="label">Temporal vs Cadence,</text>
  <text x="725" y="516" text-anchor="middle" class="label">Zeebe и Airflow</text>
  <rect x="868" y="444" width="245" height="96" class="box-dark"/>
  <text x="990" y="472" text-anchor="middle" class="mono-bold">Финал OrderStream</text>
  <text x="990" y="496" text-anchor="middle" class="label">REST + RPC + Outbox + Saga</text>
  <text x="990" y="516" text-anchor="middle" class="label">→ Далее Том 4 (Production)</text>
'''
    },
]


def main() -> int:
    for item in COVERS:
        media_dir = os.path.join(ROOT, item["dir"], "media")
        os.makedirs(media_dir, exist_ok=True)
        svg = HEADER + item["body"] + footer_block(item["code"], item["title"], item["subtitle"])
        ET.fromstring(svg)
        dest = os.path.join(media_dir, item["filename"])
        with open(dest, "w", encoding="utf-8", newline="\n") as fp:
            fp.write(svg)
        credits_path = os.path.join(media_dir, "credits.toml")
        block = credits_block(
            item["filename"],
            {
                "caption": item["caption"],
                "alt": item["alt"],
                "author": "Серия go-textbook-v2",
                "license": "own",
                "invert_dark": True,
            },
            [f"Инженерная обложка {item['code']} Тома 3 ({len(svg.encode('utf-8')) // 1024} КБ)"],
        )
        write_credits(credits_path, item["filename"], block)
        load_credits(credits_path)
        print(f"OK   {os.path.relpath(dest, ROOT)}")
    print(f"\nСгенерировано обложек: {len(COVERS)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
