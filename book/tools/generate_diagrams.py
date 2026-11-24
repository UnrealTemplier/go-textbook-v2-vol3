#!/usr/bin/env python3
"""
book/tools/generate_diagrams.py
Генерация 34 точных технических SVG-схем Тома 3 в едином стиле инженерного чертежа
(1040×460, светлый фон #fcfaf5, тёмный контур #1e293b, акценты #0369a1 и #c2410c,
invert_dark = true, license = "own") и обновление соответствующих media/credits.toml.
"""

import os
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from book.tools.commons_fetch import credits_block, write_credits  # noqa: E402
from engine.media import image_size, load_credits  # noqa: E402


def wrap_svg(w: int, h: int, title: str, subtitle: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#e2e8f0" stroke-width="0.7"/>
    </pattern>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1e293b"/>
    </marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#0369a1"/>
    </marker>
    <marker id="arrowOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#c2410c"/>
    </marker>
  </defs>
  <style>
    .bg {{ fill: #fcfaf5; }}
    .frame {{ fill: none; stroke: #1e293b; stroke-width: 2; }}
    .box {{ fill: #ffffff; stroke: #1e293b; stroke-width: 1.8; }}
    .box-accent {{ fill: #f0f9ff; stroke: #0369a1; stroke-width: 2; }}
    .box-warm {{ fill: #fff7ed; stroke: #c2410c; stroke-width: 2; }}
    .box-dark {{ fill: #f1f5f9; stroke: #334155; stroke-width: 1.8; }}
    .line {{ fill: none; stroke: #1e293b; stroke-width: 2; }}
    .line-blue {{ fill: none; stroke: #0369a1; stroke-width: 2.2; }}
    .line-orange {{ fill: none; stroke: #c2410c; stroke-width: 2.2; }}
    .line-dash {{ fill: none; stroke: #64748b; stroke-width: 1.6; stroke-dasharray: 6 4; }}
    .h1 {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 18px; font-weight: 700; fill: #0f172a; }}
    .sub {{ font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 13px; fill: #334155; }}
    .mono {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13px; fill: #0f172a; }}
    .mono-sm {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 11.5px; fill: #334155; }}
    .mono-bold {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13.5px; font-weight: 700; fill: #0f172a; }}
    .mono-blue {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13.5px; font-weight: 700; fill: #0369a1; }}
    .mono-orange {{ font-family: "JetBrains Mono", "Fira Code", monospace; font-size: 13.5px; font-weight: 700; fill: #c2410c; }}
    .label {{ font-family: "Inter", "IBM Plex Sans", sans-serif; font-size: 12.5px; fill: #475569; }}
  </style>
  <rect width="{w}" height="{h}" class="bg"/>
  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" fill="url(#grid)"/>
  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" class="frame"/>
  <rect x="16" y="16" width="{w - 32}" height="58" fill="#f8fafc" stroke="#1e293b" stroke-width="1.6"/>
  <rect x="16" y="16" width="8" height="58" fill="#0369a1"/>
  <text x="38" y="42" class="h1">{title}</text>
  <text x="38" y="63" class="sub">{subtitle}</text>
{body}
</svg>
'''


DIAGRAMS = [
    # --- МОДУЛЬ 1 (3 схемы) ---
    {
        "dir": "sources/1. Промышленный HTTP-сервис на Go",
        "filename": "http-middleware-onion-pipeline.svg",
        "w": 1040, "h": 460,
        "title": "ПОРЯДОК СЛОЁВ MIDDLEWARE В ORDERSTREAM («ЛУКОВИЦА»)",
        "subtitle": "Почему RequestID и Recovery стоят снаружи, а MaxBytesReader и WithTimeout — ближе к обработчику",
        "caption": "Цепочка middleware в Go: входной запрос проходит слои слева направо и возвращается через них же с заголовками и логом",
        "alt": "Схема слоёв middleware HTTP-сервера OrderStream от RequestID до обработчика ServeMux",
        "body": '''
  <rect x="42" y="102" width="150" height="230" rx="6" class="box-dark"/>
  <text x="117" y="132" text-anchor="middle" class="mono-bold">1. RequestID</text>
  <text x="117" y="156" text-anchor="middle" class="label">Читает или</text>
  <text x="117" y="174" text-anchor="middle" class="label">создаёт ID,</text>
  <text x="117" y="192" text-anchor="middle" class="label">кладёт в ctx</text>
  <text x="117" y="210" text-anchor="middle" class="label">и заголовок</text>

  <line x1="192" y1="180" x2="220" y2="180" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="224" y="102" width="150" height="230" rx="6" class="box-warm"/>
  <text x="299" y="132" text-anchor="middle" class="mono-orange">2. Recovery</text>
  <text x="299" y="156" text-anchor="middle" class="label">Ловит panic</text>
  <text x="299" y="174" text-anchor="middle" class="label">через defer,</text>
  <text x="299" y="192" text-anchor="middle" class="label">отдаёт 500</text>
  <text x="299" y="210" text-anchor="middle" class="label">с trace_id</text>

  <line x1="374" y1="180" x2="402" y2="180" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="406" y="102" width="155" height="230" rx="6" class="box-dark"/>
  <text x="483" y="132" text-anchor="middle" class="mono-bold">3. slog Audit</text>
  <text x="483" y="156" text-anchor="middle" class="label">Замеряет время</text>
  <text x="483" y="174" text-anchor="middle" class="label">и statusRecorder</text>
  <text x="483" y="192" text-anchor="middle" class="label">после выхода</text>
  <text x="483" y="210" text-anchor="middle" class="label">внутренних слоёв</text>

  <line x1="561" y1="180" x2="589" y2="180" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="593" y="102" width="175" height="230" rx="6" class="box-accent"/>
  <text x="680" y="132" text-anchor="middle" class="mono-blue">4. Body &amp; Timeout</text>
  <text x="680" y="156" text-anchor="middle" class="label">MaxBytesReader (1 МБ)</text>
  <text x="680" y="174" text-anchor="middle" class="label">+ context.WithTimeout</text>
  <text x="680" y="192" text-anchor="middle" class="label">защищают RAM и</text>
  <text x="680" y="210" text-anchor="middle" class="label">бюджет SLA</text>

  <line x1="768" y1="180" x2="796" y2="180" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="800" y="102" width="198" height="230" rx="6" class="box"/>
  <text x="899" y="132" text-anchor="middle" class="mono-bold">5. ServeMux Handler</text>
  <text x="899" y="158" text-anchor="middle" class="mono-sm">POST /orders</text>
  <text x="899" y="178" text-anchor="middle" class="mono-sm">GET /orders/{id}</text>
  <text x="899" y="204" text-anchor="middle" class="label">decodeStrictJSON +</text>
  <text x="899" y="222" text-anchor="middle" class="label">доменная валидация</text>

  <path d="M 899 332 L 899 368 L 117 368 L 117 336" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="260" y="346" width="520" height="44" rx="4" class="box-warm"/>
  <text x="520" y="373" text-anchor="middle" class="mono-orange">Обратный путь: запись заголовка X-Request-Id, статуса и аудит-лога в slog</text>
  <text x="520" y="422" text-anchor="middle" class="label">Ошибочный порядок (Recovery внутри Logging) ломает фиксацию статуса 500 в метриках и логах.</text>
'''
    },
    {
        "dir": "sources/1. Промышленный HTTP-сервис на Go",
        "filename": "rfc9457-problem-details-anatomy.svg",
        "w": 1040, "h": 460,
        "title": "АНАТОМИЯ ОТВЕТА RFC 9457 (APPLICATION/PROBLEM+JSON)",
        "subtitle": "Машиночитаемый контракт ошибок OrderStream вместо разнородных строк {\"error\":\"...\"}",
        "caption": "Структура ошибки RFC 9457 Problem Details: поля type, title, status, detail, instance и trace_id для корреляции с логами",
        "alt": "Схема полей JSON-ответа стандарта RFC 9457 Problem Details в OrderStream",
        "body": '''
  <rect x="42" y="102" width="465" height="318" rx="6" class="box"/>
  <text x="274" y="130" text-anchor="middle" class="mono-blue">HTTP/1.1 422 Unprocessable Entity</text>
  <text x="274" y="150" text-anchor="middle" class="mono-sm">Content-Type: application/problem+json</text>
  <rect x="64" y="168" width="420" height="232" rx="4" class="box-dark"/>
  <text x="82" y="196" class="mono">{</text>
  <text x="102" y="222" class="mono-blue">"type": "https://errors.orderstream.local/http/422",</text>
  <text x="102" y="248" class="mono">"title": "Validation Failed",</text>
  <text x="102" y="274" class="mono">"status": 422,</text>
  <text x="102" y="300" class="mono">"detail": "items[0].price_minor must be positive",</text>
  <text x="102" y="326" class="mono">"instance": "/orders",</text>
  <text x="102" y="352" class="mono-orange">"trace_id": "a4f90c21b8e04d12"</text>
  <text x="82" y="378" class="mono">}</text>

  <rect x="545" y="102" width="452" height="58" rx="4" class="box-accent"/>
  <text x="565" y="127" class="mono-blue">type (URI-идентификатор класса ошибки)</text>
  <text x="565" y="147" class="label">Стабильный машинный ключ для switch на клиенте</text>

  <rect x="545" y="172" width="452" height="58" rx="4" class="box"/>
  <text x="565" y="197" class="mono-bold">title &amp; status (краткое имя + HTTP-код)</text>
  <text x="565" y="217" class="label">title неизменен для одного type; status дублирует код ответа</text>

  <rect x="545" y="242" width="452" height="58" rx="4" class="box"/>
  <text x="565" y="267" class="mono-bold">detail &amp; instance (конкретика инцидента)</text>
  <text x="565" y="287" class="label">Безопасное сообщение без SQL-запросов и стектрейсов</text>

  <rect x="545" y="312" width="452" height="108" rx="4" class="box-warm"/>
  <text x="565" y="339" class="mono-orange">trace_id (расширение для поддержки)</text>
  <text x="565" y="361" class="label">Совпадает с request_id в JSON-логах slog и позволяет</text>
  <text x="565" y="381" class="label">мгновенно найти внутреннюю причину сбоя 5xx</text>
  <text x="565" y="401" class="label">без раскрытия внутренней архитектуры пользователю.</text>
'''
    },
    {
        "dir": "sources/1. Промышленный HTTP-сервис на Go",
        "filename": "graceful-shutdown-drain-timeline.svg",
        "w": 1040, "h": 460,
        "title": "ТАЙМЛАЙН GRACEFUL SHUTDOWN И ПРОБЫ /READYZ",
        "subtitle": "Почему остановка процесса без предварительного снятия с балансировщика обрывает запросы с кодом 502",
        "caption": "Последовательность при SIGTERM: отключение /readyz (503), пауза дренирования, srv.Shutdown(ctx) и WorkerPool.Close()",
        "alt": "Временная диаграмма Graceful Shutdown сервиса OrderStream при получении SIGTERM",
        "body": '''
  <line x1="70" y1="150" x2="970" y2="150" class="line" marker-end="url(#arrow)"/>
  <text x="70" y="128" class="mono-bold">t = 0</text>
  <text x="270" y="128" class="mono-blue">t = 0..2с (Drain)</text>
  <text x="530" y="128" class="mono-bold">t = 2..8с (HTTP Shutdown)</text>
  <text x="800" y="128" class="mono-orange">t = 8..10с (Workers)</text>

  <circle cx="95" cy="150" r="7" fill="#c2410c"/>
  <circle cx="315" cy="150" r="7" fill="#0369a1"/>
  <circle cx="575" cy="150" r="7" fill="#1e293b"/>
  <circle cx="835" cy="150" r="7" fill="#0369a1"/>

  <rect x="42" y="180" width="210" height="145" rx="6" class="box-warm"/>
  <text x="147" y="208" text-anchor="middle" class="mono-orange">1. SIGTERM</text>
  <text x="147" y="232" text-anchor="middle" class="label">svc.SetReady(false)</text>
  <text x="147" y="252" text-anchor="middle" class="label">GET /readyz → 503</text>
  <text x="147" y="272" text-anchor="middle" class="label">GET /healthz → 200</text>
  <text x="147" y="298" text-anchor="middle" class="label">(процесс ещё жив)</text>

  <rect x="275" y="180" width="225" height="145" rx="6" class="box-accent"/>
  <text x="387" y="208" text-anchor="middle" class="mono-blue">2. Снятие с LB</text>
  <text x="387" y="232" text-anchor="middle" class="label">Балансировщик видит 503</text>
  <text x="387" y="252" text-anchor="middle" class="label">и убирает под из ротации.</text>
  <text x="387" y="272" text-anchor="middle" class="label">Новые клиенты идут</text>
  <text x="387" y="292" text-anchor="middle" class="label">на соседние реплики.</text>

  <rect x="523" y="180" width="225" height="145" rx="6" class="box"/>
  <text x="635" y="208" text-anchor="middle" class="mono-bold">3. srv.Shutdown(ctx)</text>
  <text x="635" y="232" text-anchor="middle" class="label">Закрыт TCP-листенер,</text>
  <text x="635" y="252" text-anchor="middle" class="label">idle keep-alive закрыты.</text>
  <text x="635" y="272" text-anchor="middle" class="label">Активные POST /orders</text>
  <text x="635" y="292" text-anchor="middle" class="label">успешно доотвечают 201.</text>

  <rect x="770" y="180" width="228" height="145" rx="6" class="box-dark"/>
  <text x="884" y="208" text-anchor="middle" class="mono-bold">4. pool.Close()</text>
  <text x="884" y="232" text-anchor="middle" class="label">close(tasks) + wg.Wait()</text>
  <text x="884" y="252" text-anchor="middle" class="label">Фоновые аудиты и сброс</text>
  <text x="884" y="272" text-anchor="middle" class="label">буферов логов завершены</text>
  <text x="884" y="292" text-anchor="middle" class="label">до os.Exit(0).</text>

  <rect x="42" y="348" width="956" height="72" rx="4" class="box-accent"/>
  <text x="520" y="376" text-anchor="middle" class="mono-blue">Жёсткий бюджет остановки: drain + HTTP shutdown + WorkerPool.Close &lt; terminationGracePeriodSeconds (обычно 30с)</text>
  <text x="520" y="400" text-anchor="middle" class="label">Иначе оркестратор пришлёт SIGKILL, и незавершённые операции в памяти будут мгновенно оборваны.</text>
'''
    },
    # --- МОДУЛЬ 2 (4 схемы) ---
    {
        "dir": "sources/2. Проектирование REST API, контракты и OpenAPI",
        "filename": "idempotency-key-state-machine.svg",
        "w": 1040, "h": 460,
        "title": "АВТОМАТ СОСТОЯНИЙ IDEMPOTENCY-KEY В ORDERSTREAM",
        "subtitle": "Защита неидемпотентного POST /v1/orders от сетевых повторов, гонок и подмены полезной нагрузки",
        "caption": "Жизненный цикл ключа идемпотентности: вычисление SHA-256 от тела запроса, кэшированный повтор (200) и отказ при конфликте (409)",
        "alt": "Диаграмма состояний проверки Idempotency-Key с хешем тела запроса в REST API",
        "body": '''
  <rect x="42" y="130" width="235" height="90" rx="6" class="box"/>
  <text x="159" y="160" text-anchor="middle" class="mono-bold">POST /v1/orders</text>
  <text x="159" y="182" text-anchor="middle" class="mono-sm">Idempotency-Key: K</text>
  <text x="159" y="202" text-anchor="middle" class="label">hash = SHA256(body)</text>

  <line x1="277" y1="175" x2="325" y2="175" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="330" y="110" width="240" height="130" rx="6" class="box-accent"/>
  <text x="450" y="142" text-anchor="middle" class="mono-blue">CheckOrStore(K, hash)</text>
  <text x="450" y="168" text-anchor="middle" class="label">Запись K есть в хранилище</text>
  <text x="450" y="188" text-anchor="middle" class="label">и TTL ещё не истёк?</text>
  <text x="450" y="216" text-anchor="middle" class="mono-sm">(блокировка / atomic INSERT)</text>

  <line x1="570" y1="138" x2="660" y2="122" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="570" y1="175" x2="660" y2="215" class="line" marker-end="url(#arrow)"/>
  <line x1="570" y1="215" x2="660" y2="330" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="665" y="92" width="335" height="78" rx="6" class="box"/>
  <text x="832" y="118" text-anchor="middle" class="mono-blue">Нет ключа → Создаём заказ</text>
  <text x="832" y="140" text-anchor="middle" class="label">Сохраняем (K, hash, 201, body) в TX</text>
  <text x="832" y="158" text-anchor="middle" class="label">Ответ клиенту: 201 Created</text>

  <rect x="665" y="185" width="335" height="84" rx="6" class="box-dark"/>
  <text x="832" y="212" text-anchor="middle" class="mono-bold">Ключ есть, hash совпал</text>
  <text x="832" y="234" text-anchor="middle" class="label">Заказ повторно НЕ создаётся</text>
  <text x="832" y="254" text-anchor="middle" class="label">Ответ: 200 OK + Idempotency-Replayed: true</text>

  <rect x="665" y="285" width="335" height="84" rx="6" class="box-warm"/>
  <text x="832" y="312" text-anchor="middle" class="mono-orange">Ключ есть, hash ДРУГОЙ</text>
  <text x="832" y="334" text-anchor="middle" class="label">Ошибка клиента: повторно использован ключ</text>
  <text x="832" y="354" text-anchor="middle" class="label">Ответ: 409 Conflict (Problem Details)</text>

  <rect x="42" y="385" width="958" height="44" rx="4" class="box-dark"/>
  <text x="520" y="412" text-anchor="middle" class="label">В распределённой среде ключ обязан лежать в PostgreSQL или Redis с TTL (24–72 ч), а не в локальной мапе процесса.</text>
'''
    },
    {
        "dir": "sources/2. Проектирование REST API, контракты и OpenAPI",
        "filename": "cursor-vs-offset-etag-flow.svg",
        "w": 1040, "h": 460,
        "title": "CURSOR-ПАГИНАЦИЯ И УСЛОВНЫЙ КЭШ ETAG (304 / 412)",
        "subtitle": "Стабильные выборки без пропуска строк и оптимистичная блокировка обновлений по HTTP",
        "caption": "Сравнение OFFSET и Keyset Cursor, а также работа заголовков If-None-Match (экономия трафика 304) и If-Match (защита от lost update 412)",
        "alt": "Схема работы cursor-пагинации и условных HTTP-заголовков ETag If-None-Match и If-Match",
        "body": '''
  <rect x="42" y="96" width="465" height="328" rx="6" class="box"/>
  <text x="274" y="124" text-anchor="middle" class="mono-blue">CURSOR (KEYSET) ПРОТИВ OFFSET</text>
  <rect x="64" y="142" width="420" height="106" rx="4" class="box-warm"/>
  <text x="274" y="166" text-anchor="middle" class="mono-orange">OFFSET 100000 LIMIT 20 — ЛОМАЕТСЯ</text>
  <text x="274" y="188" text-anchor="middle" class="label">1. База читает и выбрасывает 100 000 строк.</text>
  <text x="274" y="208" text-anchor="middle" class="label">2. При вставке нового заказа окно сдвигается:</text>
  <text x="274" y="228" text-anchor="middle" class="label">клиент видит дубликаты или теряет записи.</text>

  <rect x="64" y="264" width="420" height="140" rx="4" class="box-accent"/>
  <text x="274" y="288" text-anchor="middle" class="mono-blue">GET /v1/orders?cursor=b3JkLTAwMg&amp;limit=20</text>
  <text x="274" y="312" text-anchor="middle" class="mono-sm">WHERE id &gt; 'ord-002' ORDER BY id LIMIT 20</text>
  <text x="274" y="338" text-anchor="middle" class="label">Прямой поиск по B-Tree индексу: O(log N).</text>
  <text x="274" y="358" text-anchor="middle" class="label">Непрозрачный Base64-курсор позволяет</text>
  <text x="274" y="378" text-anchor="middle" class="label">менять внутренний ключ без поломки API.</text>

  <rect x="535" y="96" width="463" height="328" rx="6" class="box"/>
  <text x="766" y="124" text-anchor="middle" class="mono-blue">ETAG: ЧТЕНИЕ (304) И ЗАПИСЬ (412)</text>
  <rect x="558" y="142" width="417" height="120" rx="4" class="box-dark"/>
  <text x="766" y="168" text-anchor="middle" class="mono-bold">GET /v1/orders/ord-1 + If-None-Match: "9a1c"</text>
  <text x="766" y="192" text-anchor="middle" class="label">ETag совпадает → 304 Not Modified (тело = 0 байт)</text>
  <text x="766" y="214" text-anchor="middle" class="label">ETag изменился → 200 OK + новый ETag: "f08b"</text>
  <text x="766" y="236" text-anchor="middle" class="label">ETag(id, version, status) в step02</text>

  <rect x="558" y="278" width="417" height="126" rx="4" class="box-warm"/>
  <text x="766" y="304" text-anchor="middle" class="mono-orange">PATCH /v1/orders/ord-1/cancel + If-Match</text>
  <text x="766" y="328" text-anchor="middle" class="label">Если заказ уже изменил другой клиент (stale ETag):</text>
  <text x="766" y="350" text-anchor="middle" class="mono-bold">412 Precondition Failed</text>
  <text x="766" y="374" text-anchor="middle" class="label">Защита от тихого перезатирания (Lost Update).</text>
'''
    },
    {
        "dir": "sources/2. Проектирование REST API, контракты и OpenAPI",
        "filename": "rate-limit-token-bucket-vs-sliding.svg",
        "w": 1040, "h": 460,
        "title": "АЛГОРИТМЫ RATE LIMITING: TOKEN BUCKET И SLIDING WINDOW",
        "subtitle": "Контроль всплесков трафика, защита от «краевого эффекта» и честные заголовки 429 Too Many Requests",
        "caption": "Сравнение Token Bucket (допускает контролируемый burst) и Sliding Window Counter (сглаживает границу минуты)",
        "alt": "Сравнение алгоритмов ограничения частоты запросов Token Bucket и Sliding Window",
        "body": '''
  <rect x="42" y="98" width="465" height="325" rx="6" class="box-accent"/>
  <text x="274" y="128" text-anchor="middle" class="mono-blue">TOKEN BUCKET (CORESTEP02)</text>
  <rect x="75" y="148" width="175" height="130" rx="6" class="box"/>
  <text x="162" y="176" text-anchor="middle" class="mono-bold">Ведро: burst = 10</text>
  <circle cx="115" cy="212" r="11" fill="#0369a1"/>
  <circle cx="145" cy="212" r="11" fill="#0369a1"/>
  <circle cx="175" cy="212" r="11" fill="#0369a1"/>
  <circle cx="205" cy="212" r="11" fill="#cbd5e1"/>
  <text x="162" y="252" text-anchor="middle" class="label">Пополнение rate/sec</text>

  <line x1="250" y1="212" x2="295" y2="212" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="300" y="148" width="182" height="130" rx="6" class="box-dark"/>
  <text x="391" y="176" text-anchor="middle" class="mono-bold">Allow(clientKey)</text>
  <text x="391" y="202" text-anchor="middle" class="label">tokens &gt;= 1 → -1 токен</text>
  <text x="391" y="222" text-anchor="middle" class="label">иначе → 429 +</text>
  <text x="391" y="242" text-anchor="middle" class="mono-orange">Retry-After: N</text>

  <text x="274" y="314" text-anchor="middle" class="label">Плюсы: O(1) памяти на ключ (2 числа: tokens и last),</text>
  <text x="274" y="334" text-anchor="middle" class="label">пропускает короткий всплеск (burst) клиента,</text>
  <text x="274" y="354" text-anchor="middle" class="label">ограничивая среднюю скорость на длинном интервале.</text>
  <text x="274" y="388" text-anchor="middle" class="mono-sm">Заголовки: RateLimit-Remaining · Retry-After</text>

  <rect x="535" y="98" width="463" height="325" rx="6" class="box"/>
  <text x="766" y="128" text-anchor="middle" class="mono-orange">FIXED WINDOW VS SLIDING WINDOW</text>
  <rect x="562" y="148" width="410" height="106" rx="4" class="box-warm"/>
  <text x="767" y="174" text-anchor="middle" class="mono-orange">Ловушка Fixed Window (лимит = 100/мин)</text>
  <text x="767" y="198" text-anchor="middle" class="label">100 запросов в 12:00:59 + 100 запросов в 12:01:01</text>
  <text x="767" y="218" text-anchor="middle" class="label">= 200 запросов за 2 секунды (двойной пробой SLA).</text>

  <rect x="562" y="272" width="410" height="128" rx="4" class="box-dark"/>
  <text x="767" y="298" text-anchor="middle" class="mono-bold">Sliding Window Counter</text>
  <text x="767" y="324" text-anchor="middle" class="mono-sm">count = prev * (1 - elapsed/window) + curr</text>
  <text x="767" y="350" text-anchor="middle" class="label">Взвешивает прошлое и текущее окно за O(1) памяти.</text>
  <text x="767" y="372" text-anchor="middle" class="label">В кластере хранится в Redis (INCR + EXPIRE / Lua).</text>
'''
    },
    {
        "dir": "sources/2. Проектирование REST API, контракты и OpenAPI",
        "filename": "openapi-first-codegen-flow.svg",
        "w": 1040, "h": 460,
        "title": "API-FIRST WORKFLOW: OPENAPI 3.1 → OAPI-CODEGEN / OGEN",
        "subtitle": "Контракт проверяется в CI раньше кода, а серверные интерфейсы и SDK генерируются без ручного копирования DTO",
        "caption": "Пайплайн API-first в OrderStream: проектирование openapi.yaml, линтер совместимости, генерация Go-кода и тесты соответствия",
        "alt": "Схема процесса API-first разработки на OpenAPI 3.1 и кодогенерации для Go",
        "body": '''
  <rect x="42" y="128" width="215" height="190" rx="6" class="box-accent"/>
  <text x="149" y="160" text-anchor="middle" class="mono-blue">1. api/openapi.yaml</text>
  <text x="149" y="186" text-anchor="middle" class="label">Ревью схемы до кода:</text>
  <text x="149" y="206" text-anchor="middle" class="label">ресурсы, поля int64,</text>
  <text x="149" y="226" text-anchor="middle" class="label">Idempotency-Key,</text>
  <text x="149" y="246" text-anchor="middle" class="label">ProblemDetails 4xx/5xx</text>
  <text x="149" y="284" text-anchor="middle" class="mono-sm">OpenAPI 3.1.0</text>

  <line x1="257" y1="223" x2="295" y2="223" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="300" y="128" width="210" height="190" rx="6" class="box-dark"/>
  <text x="405" y="160" text-anchor="middle" class="mono-bold">2. Линтер &amp; Diff</text>
  <text x="405" y="186" text-anchor="middle" class="label">Spectral / oasdiff</text>
  <text x="405" y="206" text-anchor="middle" class="label">блокирует в PR:</text>
  <text x="405" y="226" text-anchor="middle" class="label">- удаление поля</text>
  <text x="405" y="246" text-anchor="middle" class="label">- смену типа поля</text>
  <text x="405" y="266" text-anchor="middle" class="label">- новый required</text>

  <line x1="510" y1="223" x2="548" y2="223" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="553" y="128" width="215" height="190" rx="6" class="box-accent"/>
  <text x="660" y="160" text-anchor="middle" class="mono-blue">3. go generate</text>
  <text x="660" y="186" text-anchor="middle" class="label">oapi-codegen (strict)</text>
  <text x="660" y="206" text-anchor="middle" class="label">или ogen (без reflect)</text>
  <text x="660" y="228" text-anchor="middle" class="mono-sm">StrictServerInterface</text>
  <text x="660" y="250" text-anchor="middle" class="mono-sm">+ Typed Client SDK</text>
  <text x="660" y="284" text-anchor="middle" class="label">Компилятор ловит дрейф</text>

  <line x1="768" y1="223" x2="806" y2="223" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="811" y="128" width="187" height="190" rx="6" class="box-warm"/>
  <text x="904" y="160" text-anchor="middle" class="mono-orange">4. Бизнес-код</text>
  <text x="904" y="186" text-anchor="middle" class="label">Реализация методов</text>
  <text x="904" y="206" text-anchor="middle" class="label">в internal/service</text>
  <text x="904" y="232" text-anchor="middle" class="label">Правка gen/* руками</text>
  <text x="904" y="252" text-anchor="middle" class="label">запрещена в CI</text>
  <text x="904" y="284" text-anchor="middle" class="mono-sm">git diff --exit-code</text>

  <rect x="42" y="348" width="956" height="70" rx="4" class="box"/>
  <text x="520" y="376" text-anchor="middle" class="mono-bold">Контрактный тест в CI проверяет реальные ответы httptest на соответствие openapi.yaml</text>
  <text x="520" y="398" text-anchor="middle" class="label">Документация, SDK клиентов и серверная валидация больше не расходятся со временем.</text>
'''
    },
    # --- МОДУЛЬ 3 (4 схемы) ---
    {
        "dir": "sources/3. gRPC, GraphQL, Real-time и API Gateway",
        "filename": "protobuf-wire-format-vs-json.svg",
        "w": 1040, "h": 460,
        "title": "JSON ПРОТИВ PROTOBUF WIRE FORMAT (ТЕГИ И VARINT)",
        "subtitle": "Почему бинарный формат Protobuf сжимает сообщения OrderStream в 2–4 раза и парсится без поиска строковых ключей",
        "caption": "Побайтовое сравнение JSON-объекта и кодировки Protobuf: 1-байтный тег (field_number << 3 | wire_type), varint (LEB128) и префикс длины",
        "alt": "Сравнение формата JSON и бинарного wire-формата Protocol Buffers по байтам",
        "body": '''
  <rect x="42" y="98" width="956" height="118" rx="6" class="box-warm"/>
  <text x="64" y="126" class="mono-orange">JSON (текстовый контракт — ~68 байт):</text>
  <rect x="64" y="142" width="912" height="52" rx="4" class="box"/>
  <text x="84" y="173" class="mono">{"order_id":"ord-1","customer_id":"c-1","amount":149900}</text>

  <rect x="42" y="236" width="956" height="188" rx="6" class="box-accent"/>
  <text x="64" y="264" class="mono-blue">PROTOBUF WIRE FORMAT (project/step03 — всего 18 байт):</text>

  <rect x="64" y="284" width="290" height="82" rx="4" class="box"/>
  <text x="209" y="310" text-anchor="middle" class="mono-bold">Поле 1 (string): "ord-1"</text>
  <text x="209" y="332" text-anchor="middle" class="mono-blue">0x0A (tag=1,wire=2) · 0x05 (len=5)</text>
  <text x="209" y="352" text-anchor="middle" class="mono-sm">6F 72 64 2D 31  (7 байт)</text>

  <rect x="374" y="284" width="290" height="82" rx="4" class="box"/>
  <text x="519" y="310" text-anchor="middle" class="mono-bold">Поле 2 (string): "c-1"</text>
  <text x="519" y="332" text-anchor="middle" class="mono-blue">0x12 (tag=2,wire=2) · 0x03 (len=3)</text>
  <text x="519" y="352" text-anchor="middle" class="mono-sm">63 2D 31  (5 байт)</text>

  <rect x="684" y="284" width="292" height="82" rx="4" class="box-dark"/>
  <text x="830" y="310" text-anchor="middle" class="mono-bold">Поле 3 (int64): 149900</text>
  <text x="830" y="332" text-anchor="middle" class="mono-orange">0x18 (tag=3,wire=0)</text>
  <text x="830" y="352" text-anchor="middle" class="mono-sm">varint 8C 93 09  (4 байта)</text>

  <text x="520" y="402" text-anchor="middle" class="label">Старший бит байта в varint = флаг продолжения; незнакомые теги пропускаются без падения (обратная совместимость).</text>
'''
    },
    {
        "dir": "sources/3. gRPC, GraphQL, Real-time и API Gateway",
        "filename": "grpc-http2-four-streaming-modes.svg",
        "w": 1040, "h": 460,
        "title": "ЧЕТЫРЕ РЕЖИМА GRPC ПОВЕРХ ОДНОГО TCP-СОЕДИНЕНИЯ HTTP/2",
        "subtitle": "Мультиплексирование потоков (Streams), передача метаданных в HEADERS и управление потоком (Flow Control)",
        "caption": "Сравнение Unary, Server Streaming, Client Streaming и Bidirectional Streaming в gRPC поверх HTTP/2",
        "alt": "Диаграмма четырёх моделей взаимодействия gRPC: Unary, Server Streaming, Client Streaming и Bidirectional Streaming",
        "body": '''
  <rect x="42" y="98" width="225" height="250" rx="6" class="box"/>
  <text x="154" y="128" text-anchor="middle" class="mono-blue">1. UNARY RPC</text>
  <text x="154" y="148" text-anchor="middle" class="mono-sm">GetOrder(req) → resp</text>
  <line x1="70" y1="190" x2="238" y2="190" class="line-blue" marker-end="url(#arrowBlue)"/>
  <text x="154" y="182" text-anchor="middle" class="label">1 HEADERS + 1 DATA</text>
  <line x1="238" y1="245" x2="70" y2="245" class="line-orange" marker-end="url(#arrowOrange)"/>
  <text x="154" y="237" text-anchor="middle" class="label">1 DATA + TRAILERS (status)</text>
  <text x="154" y="315" text-anchor="middle" class="label">Аналог обычного RPC</text>

  <rect x="285" y="98" width="225" height="250" rx="6" class="box-accent"/>
  <text x="397" y="128" text-anchor="middle" class="mono-blue">2. SERVER STREAMING</text>
  <text x="397" y="148" text-anchor="middle" class="mono-sm">WatchOrderEvents(req)</text>
  <line x1="313" y1="186" x2="480" y2="186" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="480" y1="226" x2="313" y2="226" class="line-orange" marker-end="url(#arrowOrange)"/>
  <line x1="480" y1="254" x2="313" y2="254" class="line-orange" marker-end="url(#arrowOrange)"/>
  <line x1="480" y1="282" x2="313" y2="282" class="line-orange" marker-end="url(#arrowOrange)"/>
  <text x="397" y="320" text-anchor="middle" class="label">Лента событий заказа</text>

  <rect x="528" y="98" width="225" height="250" rx="6" class="box"/>
  <text x="640" y="128" text-anchor="middle" class="mono-blue">3. CLIENT STREAMING</text>
  <text x="640" y="148" text-anchor="middle" class="mono-sm">UploadBatch → Summary</text>
  <line x1="556" y1="186" x2="723" y2="186" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="556" y1="214" x2="723" y2="214" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="556" y1="242" x2="723" y2="242" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="723" y1="284" x2="556" y2="284" class="line-orange" marker-end="url(#arrowOrange)"/>
  <text x="640" y="320" text-anchor="middle" class="label">Потоковая загрузка батчей</text>

  <rect x="771" y="98" width="227" height="250" rx="6" class="box-warm"/>
  <text x="884" y="128" text-anchor="middle" class="mono-orange">4. BIDIRECTIONAL</text>
  <text x="884" y="148" text-anchor="middle" class="mono-sm">stream In ↔ stream Out</text>
  <line x1="800" y1="188" x2="968" y2="188" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="968" y1="220" x2="800" y2="220" class="line-orange" marker-end="url(#arrowOrange)"/>
  <line x1="800" y1="252" x2="968" y2="252" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="968" y1="284" x2="800" y2="284" class="line-orange" marker-end="url(#arrowOrange)"/>
  <text x="884" y="320" text-anchor="middle" class="label">Независимые Send/Recv</text>

  <rect x="42" y="368" width="956" height="58" rx="4" class="box-dark"/>
  <text x="520" y="393" text-anchor="middle" class="mono-bold">Заголовки grpc-timeout, x-trace-id и grpc-status идут в HTTP/2 HEADERS и TRAILERS</text>
  <text x="520" y="413" text-anchor="middle" class="label">Окно HTTP/2 (WINDOW_UPDATE) автоматически тормозит отправителя, если получатель не успевает вычитывать стрим.</text>
'''
    },
    {
        "dir": "sources/3. gRPC, GraphQL, Real-time и API Gateway",
        "filename": "realtime-ws-sse-longpoll.svg",
        "w": 1040, "h": 460,
        "title": "СРАВНЕНИЕ ТРАНСПОРТОВ РЕАЛЬНОГО ВРЕМЕНИ: LONG POLLING, SSE И WEBSOCKET",
        "subtitle": "Накладные расходы на соединения, направление потока и автоматическое восстановление связи",
        "caption": "Сравнение сетевой модели Long Polling, Server-Sent Events (SSE) и WebSocket по трафику, дуплексу и переподключению",
        "alt": "Сравнительная схема протоколов реального времени: Long Polling, SSE и WebSocket",
        "body": '''
  <rect x="42" y="98" width="305" height="325" rx="6" class="box"/>
  <text x="194" y="128" text-anchor="middle" class="mono-bold">LONG POLLING (HTTP)</text>
  <rect x="64" y="148" width="260" height="125" rx="4" class="box-dark"/>
  <text x="194" y="176" text-anchor="middle" class="mono-sm">GET /events?since=41 (ждёт 25с)</text>
  <text x="194" y="198" text-anchor="middle" class="mono-sm">← 200 OK [ev-42] + закрытие</text>
  <text x="194" y="220" text-anchor="middle" class="mono-sm">GET /events?since=42 (новый)</text>
  <text x="194" y="248" text-anchor="middle" class="label">Окно потери между запросами</text>
  <text x="194" y="308" text-anchor="middle" class="label">Нагрузка: повторные HTTP headers</text>
  <text x="194" y="328" text-anchor="middle" class="label">Плюс: работает за любым старым прокси</text>
  <text x="194" y="368" text-anchor="middle" class="mono-orange">Сложность: джиттер от Thundering Herd</text>

  <rect x="368" y="98" width="305" height="325" rx="6" class="box-accent"/>
  <text x="520" y="128" text-anchor="middle" class="mono-blue">SERVER-SENT EVENTS (SSE)</text>
  <rect x="390" y="148" width="260" height="125" rx="4" class="box"/>
  <text x="520" y="176" text-anchor="middle" class="mono-sm">GET /orders/ord-1/events</text>
  <text x="520" y="198" text-anchor="middle" class="mono-blue">← Content-Type: text/event-stream</text>
  <text x="520" y="220" text-anchor="middle" class="mono-sm">← id: ev-1\ndata: PAID\n\n</text>
  <text x="520" y="248" text-anchor="middle" class="label">Реконнект + Last-Event-ID из коробки</text>
  <text x="520" y="308" text-anchor="middle" class="label">Направление: только Сервер → Клиент</text>
  <text x="520" y="328" text-anchor="middle" class="label">Мультиплексируется в HTTP/2</text>
  <text x="520" y="368" text-anchor="middle" class="mono-blue">Идеально для статусов OrderStream</text>

  <rect x="694" y="98" width="304" height="325" rx="6" class="box-warm"/>
  <text x="846" y="128" text-anchor="middle" class="mono-orange">WEBSOCKET (RFC 6455)</text>
  <rect x="716" y="148" width="260" height="125" rx="4" class="box"/>
  <text x="846" y="176" text-anchor="middle" class="mono-sm">GET /ws + Upgrade: websocket</text>
  <text x="846" y="198" text-anchor="middle" class="mono-orange">← 101 Switching Protocols</text>
  <text x="846" y="220" text-anchor="middle" class="mono-sm">↔ Двусторонние фреймы + Ping/Pong</text>
  <text x="846" y="248" text-anchor="middle" class="label">Постоянный сокет (readPump/writePump)</text>
  <text x="846" y="308" text-anchor="middle" class="label">Направление: полный дуплекс (binary/text)</text>
  <text x="846" y="328" text-anchor="middle" class="label">Нужен Pub/Sub шины при N репликах</text>
  <text x="846" y="368" text-anchor="middle" class="mono-orange">Контроль медленных клиентов (close)</text>
'''
    },
    {
        "dir": "sources/3. gRPC, GraphQL, Real-time и API Gateway",
        "filename": "api-gateway-and-bff-topology.svg",
        "w": 1040, "h": 460,
        "title": "API GATEWAY И BFF (BACKEND FOR FRONTEND) В ORDERSTREAM",
        "subtitle": "Разделение сквозной сетевой границы (Gateway) и клиентских агрегаторов (Web BFF / Mobile BFF) поверх gRPC-ядра",
        "caption": "Топология с API Gateway (маршрутизация и квоты) и специализированными BFF-сервисами, собирающими данные из заказов, платежей и доставки",
        "alt": "Архитектурная схема API Gateway, Web BFF, Mobile BFF и внутренних микросервисов",
        "body": '''
  <rect x="42" y="128" width="155" height="90" rx="6" class="box"/>
  <text x="119" y="166" text-anchor="middle" class="mono-bold">Web Browser</text>
  <text x="119" y="188" text-anchor="middle" class="label">REST + SSE</text>

  <rect x="42" y="254" width="155" height="90" rx="6" class="box"/>
  <text x="119" y="292" text-anchor="middle" class="mono-bold">Mobile App</text>
  <text x="119" y="314" text-anchor="middle" class="label">Компактный JSON</text>

  <line x1="197" y1="173" x2="250" y2="215" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="197" y1="299" x2="250" y2="255" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="255" y="128" width="180" height="216" rx="6" class="box-warm"/>
  <text x="345" y="162" text-anchor="middle" class="mono-orange">API GATEWAY</text>
  <text x="345" y="192" text-anchor="middle" class="label">TLS-терминация</text>
  <text x="345" y="214" text-anchor="middle" class="label">Auth &amp; Rate Limits</text>
  <text x="345" y="236" text-anchor="middle" class="label">Request-Id / Routing</text>
  <text x="345" y="272" text-anchor="middle" class="mono-sm">Без доменной</text>
  <text x="345" y="290" text-anchor="middle" class="mono-sm">логики (no God GW)</text>

  <line x1="435" y1="195" x2="490" y2="173" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="435" y1="275" x2="490" y2="299" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="495" y="120" width="215" height="104" rx="6" class="box-accent"/>
  <text x="602" y="150" text-anchor="middle" class="mono-blue">Web BFF (step03)</text>
  <text x="602" y="174" text-anchor="middle" class="label">BuildBFFSummary (3 горутины)</text>
  <text x="602" y="194" text-anchor="middle" class="label">с общим context.WithCancel</text>

  <rect x="495" y="246" width="215" height="104" rx="6" class="box-accent"/>
  <text x="602" y="276" text-anchor="middle" class="mono-blue">Mobile BFF</text>
  <text x="602" y="300" text-anchor="middle" class="label">Урезанные поля под</text>
  <text x="602" y="320" text-anchor="middle" class="label">мобильный экран и 3G/4G</text>

  <line x1="710" y1="160" x2="778" y2="145" class="line" marker-end="url(#arrow)"/>
  <line x1="710" y1="236" x2="778" y2="236" class="line" marker-end="url(#arrow)"/>
  <line x1="710" y1="305" x2="778" y2="325" class="line" marker-end="url(#arrow)"/>

  <rect x="783" y="106" width="215" height="72" rx="6" class="box-dark"/>
  <text x="890" y="138" text-anchor="middle" class="mono-bold">OrderService (gRPC)</text>
  <text x="890" y="158" text-anchor="middle" class="label">Статус заказа</text>

  <rect x="783" y="198" width="215" height="72" rx="6" class="box-dark"/>
  <text x="890" y="230" text-anchor="middle" class="mono-bold">PaymentService (gRPC)</text>
  <text x="890" y="250" text-anchor="middle" class="label">Факт оплаты</text>

  <rect x="783" y="290" width="215" height="72" rx="6" class="box-dark"/>
  <text x="890" y="322" text-anchor="middle" class="mono-bold">ShippingService (gRPC)</text>
  <text x="890" y="342" text-anchor="middle" class="label">Трек-номер доставки</text>

  <text x="520" y="408" text-anchor="middle" class="label">Веб- и мобильная команды эволюционируют свои BFF независимо, не ломая внутренние gRPC-контракты ядра.</text>
'''
    },
    # --- МОДУЛЬ 4 (3 схемы) ---
    {
        "dir": "sources/4. Продвинутый Go Toolchain, модули и CI_CD",
        "filename": "go-mvs-dependency-resolution.svg",
        "w": 1040, "h": 460,
        "title": "АЛГОРИТМ MINIMAL VERSION SELECTION (MVS) В МОДУЛЯХ GO",
        "subtitle": "Почему Go выбирает минимальную версию, удовлетворяющую всем требованиям графа, без скачка на «последнюю»",
        "caption": "Сравнение выбора версий в MVS: итоговая версия пакета — максимум из явно запрошенных минимальных версий (v1.3.0 вместо v1.9.0)",
        "alt": "Схема работы алгоритма Minimal Version Selection в системе модулей Go",
        "body": '''
  <rect x="42" y="170" width="205" height="90" rx="6" class="box-accent"/>
  <text x="144" y="202" text-anchor="middle" class="mono-blue">orderstream (main)</text>
  <text x="144" y="226" text-anchor="middle" class="label">require A v1.2.0</text>
  <text x="144" y="244" text-anchor="middle" class="label">require B v1.4.0</text>

  <line x1="247" y1="196" x2="315" y2="145" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="247" y1="234" x2="315" y2="285" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="320" y="102" width="215" height="86" rx="6" class="box"/>
  <text x="427" y="132" text-anchor="middle" class="mono-bold">Модуль A (v1.2.0)</text>
  <text x="427" y="156" text-anchor="middle" class="label">require C v1.1.0</text>
  <text x="427" y="174" text-anchor="middle" class="mono-sm">(есть также C v1.9.0)</text>

  <rect x="320" y="242" width="215" height="86" rx="6" class="box"/>
  <text x="427" y="272" text-anchor="middle" class="mono-bold">Модуль B (v1.4.0)</text>
  <text x="427" y="296" text-anchor="middle" class="label">require C v1.3.0</text>

  <line x1="535" y1="145" x2="615" y2="195" class="line" marker-end="url(#arrow)"/>
  <line x1="535" y1="285" x2="615" y2="235" class="line" marker-end="url(#arrow)"/>

  <rect x="620" y="145" width="378" height="145" rx="6" class="box-dark"/>
  <text x="809" y="176" text-anchor="middle" class="mono-blue">ИТОГОВЫЙ СПИСОК СБОРКИ (MVS)</text>
  <text x="809" y="204" text-anchor="middle" class="mono-bold">max(v1.1.0, v1.3.0) = C v1.3.0</text>
  <text x="809" y="230" text-anchor="middle" class="label">C v1.9.0 НЕ ставится автоматически —</text>
  <text x="809" y="250" text-anchor="middle" class="label">сборка 100% воспроизводима во времени,</text>
  <text x="809" y="270" text-anchor="middle" class="label">а проверка хешей идёт через go.sum + GOSUMDB.</text>

  <rect x="42" y="355" width="956" height="62" rx="4" class="box-warm"/>
  <text x="520" y="382" text-anchor="middle" class="mono-orange">Мажорная версия v2+ меняет путь импорта (/v2) — разные мажорные версии живут рядом без конфликта.</text>
  <text x="520" y="402" text-anchor="middle" class="label">Обновление до новой версии происходит только по явному go get, а не при случайном коммите автора библиотеки.</text>
'''
    },
    {
        "dir": "sources/4. Продвинутый Go Toolchain, модули и CI_CD",
        "filename": "cicd-quality-gates-goreleaser.svg",
        "w": 1040, "h": 460,
        "title": "КОНВЕЙЕР CI/CD И QUALITY GATES ДЛЯ GO-ПРОЕКТА",
        "subtitle": "Принципы Fail-Fast, единая сборка (Build Once) и кэширование модулей в GitHub Actions / GitLab CI",
        "caption": "Этапы CI/CD от локальных проверок до GoReleaser: кэширование GOCACHE/GOMODCACHE, линтинг, race detector и публикация артефактов",
        "alt": "Схема CI/CD пайплайна Go с этапами форматирования, анализа, тестирования и GoReleaser",
        "body": '''
  <rect x="42" y="110" width="170" height="175" rx="6" class="box-dark"/>
  <text x="127" y="140" text-anchor="middle" class="mono-bold">1. Гигиена (5с)</text>
  <text x="127" y="168" text-anchor="middle" class="mono-sm">gofmt -l .</text>
  <text x="127" y="190" text-anchor="middle" class="mono-sm">go vet ./...</text>
  <text x="127" y="212" text-anchor="middle" class="mono-sm">go mod verify</text>
  <text x="127" y="246" text-anchor="middle" class="label">Мгновенный отсев</text>
  <text x="127" y="264" text-anchor="middle" class="label">сломанных PR</text>

  <line x1="212" y1="197" x2="245" y2="197" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="250" y="110" width="185" height="175" rx="6" class="box-accent"/>
  <text x="342" y="140" text-anchor="middle" class="mono-blue">2. Линтинг (20с)</text>
  <text x="342" y="168" text-anchor="middle" class="mono-sm">golangci-lint run</text>
  <text x="342" y="192" text-anchor="middle" class="label">errcheck · govet</text>
  <text x="342" y="212" text-anchor="middle" class="label">bodyclose · errorlint</text>
  <text x="342" y="246" text-anchor="middle" class="label">Единые правила в</text>
  <text x="342" y="264" text-anchor="middle" class="mono-sm">.golangci.yml</text>

  <line x1="435" y1="197" x2="468" y2="197" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="473" y="110" width="230" height="175" rx="6" class="box-accent"/>
  <text x="588" y="140" text-anchor="middle" class="mono-blue">3. Тесты и гонки (45с)</text>
  <text x="588" y="168" text-anchor="middle" class="mono-sm">go test -race -count=1</text>
  <text x="588" y="192" text-anchor="middle" class="label">Регрессионный корпус</text>
  <text x="588" y="212" text-anchor="middle" class="label">фазз-тестов без -fuzz</text>
  <text x="588" y="246" text-anchor="middle" class="label">Кэш: GOMODCACHE +</text>
  <text x="588" y="264" text-anchor="middle" class="label">GOCACHE по go.sum</text>

  <line x1="703" y1="197" x2="736" y2="197" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="741" y="110" width="257" height="175" rx="6" class="box-warm"/>
  <text x="869" y="140" text-anchor="middle" class="mono-orange">4. Релиз (по тегу v*)</text>
  <text x="869" y="168" text-anchor="middle" class="mono-sm">GoReleaser + -trimpath</text>
  <text x="869" y="192" text-anchor="middle" class="label">linux/amd64 · linux/arm64</text>
  <text x="869" y="212" text-anchor="middle" class="label">checksums.txt + SBOM</text>
  <text x="869" y="246" text-anchor="middle" class="label">Подпись cosign +</text>
  <text x="869" y="264" text-anchor="middle" class="label">Changelog из коммитов</text>

  <rect x="42" y="315" width="956" height="104" rx="6" class="box"/>
  <text x="520" y="346" text-anchor="middle" class="mono-bold">ПРАВИЛО НАДЁЖНОГО CI: GIT FETCH-DEPTH 0 + ВОСПРОИЗВОДИМАЯ СБОРКА</text>
  <text x="520" y="372" text-anchor="middle" class="label">Поверхностный клон ломает git describe и автогенерацию changelog по тегам.</text>
  <text x="520" y="394" text-anchor="middle" class="label">Однажды собранный и проверенный бинарник не пересобирается заново для продакшена (Build Once).</text>
'''
    },
    {
        "dir": "sources/4. Продвинутый Go Toolchain, модули и CI_CD",
        "filename": "cross-compile-cgo-matrix.svg",
        "w": 1040, "h": 460,
        "title": "КРОСС-КОМПИЛЯЦИЯ В GO И ЦЕНА CGO_ENABLED=1",
        "subtitle": "Чистый бинарник без системных библиотек против скрытой зависимости от glibc и заголовочных файлов C",
        "caption": "Сравнение чистой статической сборки CGO_ENABLED=0 (нативная кросс-компиляция) и CGO_ENABLED=1 (привязка к libc и C-тулчейну)",
        "alt": "Сравнение кросс-компиляции Go с CGO_ENABLED=0 и CGO_ENABLED=1",
        "body": '''
  <rect x="42" y="102" width="465" height="318" rx="6" class="box-accent"/>
  <text x="274" y="132" text-anchor="middle" class="mono-blue">CGO_ENABLED=0 (ЧИСТЫЙ GO)</text>
  <rect x="68" y="152" width="412" height="72" rx="4" class="box"/>
  <text x="274" y="178" text-anchor="middle" class="mono-bold">GOOS=linux GOARCH=arm64 go build</text>
  <text x="274" y="202" text-anchor="middle" class="label">Один компилятор и линкер на любой ОС-хосте</text>

  <rect x="68" y="242" width="412" height="156" rx="4" class="box-dark"/>
  <text x="274" y="270" text-anchor="middle" class="mono-bold">Что получаем на выходе:</text>
  <text x="274" y="296" text-anchor="middle" class="label">+ Статический ELF без внешних .so (работает в scratch)</text>
  <text x="274" y="318" text-anchor="middle" class="label">+ Чистый Go DNS-резолвер (без блокировки потоков ОС)</text>
  <text x="274" y="340" text-anchor="middle" class="label">+ Быстрая переносимая сборка в CI за секунды</text>
  <text x="274" y="368" text-anchor="middle" class="mono-blue">Стандарт для OrderStream в контейнерах</text>

  <rect x="535" y="102" width="463" height="318" rx="6" class="box-warm"/>
  <text x="766" y="132" text-anchor="middle" class="mono-orange">CGO_ENABLED=1 (ОБЁРТКА НАД C)</text>
  <rect x="560" y="152" width="412" height="72" rx="4" class="box"/>
  <text x="766" y="178" text-anchor="middle" class="mono-bold">Нужен C-компилятор (gcc / zig cc / musl)</text>
  <text x="766" y="202" text-anchor="middle" class="label">Например: librdkafka, SQLite C, -race детектор</text>

  <rect x="560" y="242" width="412" height="156" rx="4" class="box"/>
  <text x="766" y="270" text-anchor="middle" class="mono-orange">Скрытая цена и риски:</text>
  <text x="766" y="296" text-anchor="middle" class="label">- Динамическая привязка к версии glibc (падает на Alpine)</text>
  <text x="766" y="318" text-anchor="middle" class="label">- Переключение стека горутины на поток ОС (~10–50× дороже)</text>
  <text x="766" y="340" text-anchor="middle" class="label">- Ломается кросс-сборка без sysroot целевой архитектуры</text>
  <text x="766" y="368" text-anchor="middle" class="mono-sm">Для -race в Alpine обязателен пакет gcc + musl-dev</text>
'''
    },
    # --- МОДУЛЬ 5 (2 схемы) ---
    {
        "dir": "sources/5. Промышленное тестирование — архитектура, моки и контракты",
        "filename": "test-pyramid-and-doubles-matrix.svg",
        "w": 1040, "h": 460,
        "title": "ПИРАМИДА ТЕСТИРОВАНИЯ И МАТРИЦА ТЕСТОВЫХ ДУБЛЁРОВ",
        "subtitle": "Баланс скорости обратной связи и выбор между Fake, Stub, Spy и Mock без хрупкости overmocking",
        "caption": "Слева — пирамида (Unit → Contract/Transport → E2E); справа — назначение тестовых дублёров Джерарда Месароша в Go",
        "alt": "Схема пирамиды тестирования и классификации тестовых дублёров Fake, Stub, Spy и Mock",
        "body": '''
  <rect x="42" y="98" width="440" height="325" rx="6" class="box"/>
  <text x="262" y="128" text-anchor="middle" class="mono-blue">ПИРАМИДА ОБРАТНОЙ СВЯЗИ</text>
  <polygon points="262,152 330,224 194,224" class="box-warm"/>
  <text x="262" y="206" text-anchor="middle" class="mono-orange">E2E</text>
  <polygon points="190,232 334,232 385,302 139,302" class="box-dark"/>
  <text x="262" y="274" text-anchor="middle" class="mono-bold">Integration · Contract · bufconn</text>
  <polygon points="135,310 389,310 442,384 82,384" class="box-accent"/>
  <text x="262" y="354" text-anchor="middle" class="mono-blue">Unit &amp; Domain Tests (t.Parallel, мс)</text>
  <text x="262" y="408" text-anchor="middle" class="label">Чем выше слой — тем дороже отладка и выше риск flaky-падений.</text>

  <rect x="512" y="98" width="486" height="325" rx="6" class="box"/>
  <text x="755" y="128" text-anchor="middle" class="mono-blue">ЧЕТЫРЕ ТИПА ДУБЛЁРОВ (STEP 04)</text>

  <rect x="536" y="148" width="212" height="114" rx="4" class="box-accent"/>
  <text x="642" y="174" text-anchor="middle" class="mono-blue">FAKE (In-Memory)</text>
  <text x="642" y="198" text-anchor="middle" class="label">Настоящая логика в памяти</text>
  <text x="642" y="218" text-anchor="middle" class="label">(MemoryStore, FakeClock).</text>
  <text x="642" y="242" text-anchor="middle" class="mono-sm">Лучший выбор для тестов</text>

  <rect x="764" y="148" width="212" height="114" rx="4" class="box-dark"/>
  <text x="870" y="174" text-anchor="middle" class="mono-bold">STUB (Заглушка)</text>
  <text x="870" y="198" text-anchor="middle" class="label">Возвращает готовый ответ</text>
  <text x="870" y="218" text-anchor="middle" class="label">или ошибку (httptest server).</text>
  <text x="870" y="242" text-anchor="middle" class="mono-sm">Без проверки вызовов</text>

  <rect x="536" y="278" width="212" height="122" rx="4" class="box-dark"/>
  <text x="642" y="304" text-anchor="middle" class="mono-bold">SPY (Шпион)</text>
  <text x="642" y="328" text-anchor="middle" class="label">Записывает факты вызовов</text>
  <text x="642" y="348" text-anchor="middle" class="label">(SpyPublisher.Messages).</text>
  <text x="642" y="376" text-anchor="middle" class="mono-sm">Прост без кодогенерации</text>

  <rect x="764" y="278" width="212" height="122" rx="4" class="box-warm"/>
  <text x="870" y="304" text-anchor="middle" class="mono-orange">MOCK (gomock)</text>
  <text x="870" y="328" text-anchor="middle" class="label">Проверяет точный сценарий</text>
  <text x="870" y="348" text-anchor="middle" class="label">вызовов и аргументов.</text>
  <text x="870" y="376" text-anchor="middle" class="mono-sm">Опасность: overmocking</text>
'''
    },
    {
        "dir": "sources/5. Промышленное тестирование — архитектура, моки и контракты",
        "filename": "contract-testing-openapi-cdc.svg",
        "w": 1040, "h": 460,
        "title": "КОНТРАКТНОЕ ТЕСТИРОВАНИЕ: OPENAPI И CONSUMER-DRIVEN CONTRACTS",
        "subtitle": "Как остановить Mock Drift (дрейф заглушек) до выката сервисов в общее E2E-окружение",
        "caption": "Два контура проверки: потребитель формирует контракт (Pact), а поставщик (OrderStream) доказывает соответствие в своём CI",
        "alt": "Схема контрактного тестирования OpenAPI и Consumer-Driven Contracts с Pact Broker",
        "body": '''
  <rect x="42" y="112" width="275" height="190" rx="6" class="box-accent"/>
  <text x="179" y="144" text-anchor="middle" class="mono-blue">CONSUMER (Frontend / Billing)</text>
  <text x="179" y="174" text-anchor="middle" class="label">1. Юнит-тесты бьют в Mock</text>
  <text x="179" y="194" text-anchor="middle" class="label">Pact с ожидаемыми полями:</text>
  <text x="179" y="218" text-anchor="middle" class="mono-sm">id · customer_id · total_minor</text>
  <text x="179" y="256" text-anchor="middle" class="label">2. Генерирует файл контракта</text>
  <text x="179" y="276" text-anchor="middle" class="mono-bold">consumer-orderstream.json</text>

  <line x1="317" y1="207" x2="380" y2="207" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="385" y="112" width="245" height="190" rx="6" class="box-dark"/>
  <text x="507" y="144" text-anchor="middle" class="mono-bold">PACT BROKER / SCHEMA</text>
  <text x="507" y="176" text-anchor="middle" class="label">Хранит версии контрактов</text>
  <text x="507" y="196" text-anchor="middle" class="label">и матрицу совместимости.</text>
  <rect x="412" y="220" width="190" height="58" rx="4" class="box"/>
  <text x="507" y="246" text-anchor="middle" class="mono-orange">can-i-deploy?</text>
  <text x="507" y="266" text-anchor="middle" class="label">Ворота перед продом</text>

  <line x1="695" y1="207" x2="635" y2="207" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="700" y="112" width="298" height="190" rx="6" class="box-warm"/>
  <text x="849" y="144" text-anchor="middle" class="mono-orange">PROVIDER (OrderStream CI)</text>
  <text x="849" y="174" text-anchor="middle" class="label">3. Поднимает свой HTTP-хендлер</text>
  <text x="849" y="194" text-anchor="middle" class="label">с StateHandlers и прогоняет</text>
  <text x="849" y="214" text-anchor="middle" class="label">все ожидания Consumer.</text>
  <text x="849" y="250" text-anchor="middle" class="mono-sm">ValidateOrderContractJSON</text>
  <text x="849" y="272" text-anchor="middle" class="label">+ проверка против openapi.yaml</text>

  <rect x="42" y="330" width="956" height="90" rx="6" class="box"/>
  <text x="520" y="362" text-anchor="middle" class="mono-bold">ПОЧЕМУ ЭТО БЫСТРЕЕ И НАДЁЖНЕЕ E2E-СТЕНДА</text>
  <text x="520" y="388" text-anchor="middle" class="label">Если разработчик OrderStream переименует total_minor в amount, его собственный CI упадёт за 2 секунды —</text>
  <text x="520" y="408" text-anchor="middle" class="label">ещё до слияния PR, без поднятия десятка чужих микросервисов.</text>
'''
    },
    # --- МОДУЛЬ 6 (4 схемы) ---
    {
        "dir": "sources/6. Интеграционные тесты, конкурентность, фаззинг и QA в CI",
        "filename": "testcontainers-ryuk-lifecycle.svg",
        "w": 1040, "h": 460,
        "title": "ЖИЗНЕННЫЙ ЦИКЛ TESTCONTAINERS-GO И ОЧИСТКА RYUK",
        "subtitle": "Изоляция интеграционных тестов без ручных docker-compose, конфликтов портов и забытых контейнеров",
        "caption": "Запуск эфемерных PostgreSQL/Redis/Kafka через testcontainers-go: случайный порт, WaitStrategy и гарантированная уборка сторожем Ryuk",
        "alt": "Диаграмма жизненного цикла testcontainers-go с TestMain, случайными портами и контейнером Ryuk",
        "body": '''
  <rect x="42" y="112" width="210" height="190" rx="6" class="box-accent"/>
  <text x="147" y="144" text-anchor="middle" class="mono-blue">1. TestMain (пакет)</text>
  <text x="147" y="172" text-anchor="middle" class="label">Запускает контейнер</text>
  <text x="147" y="192" text-anchor="middle" class="label">1 раз на пакет вместо</text>
  <text x="147" y="212" text-anchor="middle" class="label">старта в каждом тесте.</text>
  <text x="147" y="246" text-anchor="middle" class="mono-sm">postgres:17-alpine</text>
  <text x="147" y="266" text-anchor="middle" class="mono-sm">kafka · valkey</text>

  <line x1="252" y1="207" x2="288" y2="207" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="293" y="112" width="225" height="190" rx="6" class="box"/>
  <text x="405" y="144" text-anchor="middle" class="mono-bold">2. Порты &amp; Wait</text>
  <text x="405" y="172" text-anchor="middle" class="label">Случайный порт хоста</text>
  <text x="405" y="192" text-anchor="middle" class="mono-sm">(0 → 49152..65535)</text>
  <text x="405" y="220" text-anchor="middle" class="label">WaitForLog("ready")</text>
  <text x="405" y="240" text-anchor="middle" class="label">или WaitForSQL</text>
  <text x="405" y="266" text-anchor="middle" class="label">исключает гонки старта</text>

  <line x1="518" y1="207" x2="554" y2="207" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="559" y="112" width="215" height="190" rx="6" class="box-dark"/>
  <text x="666" y="144" text-anchor="middle" class="mono-bold">3. Изоляция тестов</text>
  <text x="666" y="172" text-anchor="middle" class="label">Rollback транзакции,</text>
  <text x="666" y="192" text-anchor="middle" class="label">отдельная схема на</text>
  <text x="666" y="212" text-anchor="middle" class="label">подтест или TRUNCATE.</text>
  <text x="666" y="246" text-anchor="middle" class="label">Накат реальных миграций</text>
  <text x="666" y="266" text-anchor="middle" class="label">и проверка SQL-диалекта</text>

  <line x1="774" y1="207" x2="810" y2="207" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="815" y="112" width="183" height="190" rx="6" class="box-warm"/>
  <text x="906" y="144" text-anchor="middle" class="mono-orange">4. Сторож Ryuk</text>
  <text x="906" y="172" text-anchor="middle" class="label">Держит TCP-соединение</text>
  <text x="906" y="192" text-anchor="middle" class="label">с процессом go test.</text>
  <text x="906" y="220" text-anchor="middle" class="label">Даже при Ctrl+C или</text>
  <text x="906" y="240" text-anchor="middle" class="label">панике удалит все</text>
  <text x="906" y="260" text-anchor="middle" class="label">контейнеры и сети.</text>

  <rect x="42" y="330" width="956" height="86" rx="6" class="box"/>
  <text x="520" y="362" text-anchor="middle" class="mono-bold">РАЗДЕЛЕНИЕ ТЕГОВ СБОРКИ: //go:build integration</text>
  <text x="520" y="388" text-anchor="middle" class="label">Обычный go test ./... проходит без демона контейнеров за миллисекунды, а интеграционные тесты запускаются явно.</text>
'''
    },
    {
        "dir": "sources/6. Интеграционные тесты, конкурентность, фаззинг и QA в CI",
        "filename": "race-detector-vector-clocks.svg",
        "w": 1040, "h": 460,
        "title": "ДЕТЕКТОР ГОНОК GO TEST -RACE И ВЕКТОРНЫЕ ЧАСЫ (THREADSANITIZER)",
        "subtitle": "Почему гонка данных (Data Race) — это не только неверное число, но и разрыв структуры string/slice/map в памяти",
        "caption": "Отслеживание отношения Happens-Before через векторные часы в ThreadSanitizer и устранение гонки мьютексом или барьером",
        "alt": "Схема работы детектора гонок Go -race с векторными часами двух горутин",
        "body": '''
  <rect x="42" y="102" width="465" height="318" rx="6" class="box-warm"/>
  <text x="274" y="132" text-anchor="middle" class="mono-orange">БЕЗ СИНХРОНИЗАЦИИ → WARNING: DATA RACE</text>
  <rect x="66" y="152" width="195" height="105" rx="4" class="box"/>
  <text x="163" y="180" text-anchor="middle" class="mono-bold">Горутина G1</text>
  <text x="163" y="204" text-anchor="middle" class="mono-sm">Write at 0x00c00018</text>
  <text x="163" y="226" text-anchor="middle" class="label">orders["ord-1"] = v</text>

  <rect x="285" y="152" width="195" height="105" rx="4" class="box"/>
  <text x="382" y="180" text-anchor="middle" class="mono-bold">Горутина G2</text>
  <text x="382" y="204" text-anchor="middle" class="mono-sm">Read at 0x00c00018</text>
  <text x="382" y="226" text-anchor="middle" class="label">_ = orders["ord-1"]</text>

  <rect x="66" y="274" width="414" height="122" rx="4" class="box"/>
  <text x="273" y="302" text-anchor="middle" class="mono-orange">Shadow Memory (ThreadSanitizer)</text>
  <text x="273" y="326" text-anchor="middle" class="label">Для каждых 8 байт хранит 4 теневых слова:</text>
  <text x="273" y="346" text-anchor="middle" class="mono-sm">[TID, Epoch, Size, IsWrite]</text>
  <text x="273" y="370" text-anchor="middle" class="label">Векторы часов несравнимы (нет Happens-Before) → отчёт</text>

  <rect x="535" y="102" width="463" height="318" rx="6" class="box-accent"/>
  <text x="766" y="132" text-anchor="middle" class="mono-blue">С МЬЮТЕКСОМ / КАНАЛОМ → HAPPENS-BEFORE</text>
  <rect x="562" y="152" width="408" height="105" rx="4" class="box"/>
  <text x="766" y="180" text-anchor="middle" class="mono-blue">G1: mu.Lock() → Write → mu.Unlock()</text>
  <line x1="766" y1="194" x2="766" y2="220" class="line-blue" marker-end="url(#arrowBlue)"/>
  <text x="766" y="240" text-anchor="middle" class="mono-blue">G2: mu.Lock() → Read → mu.Unlock()</text>

  <rect x="562" y="274" width="408" height="122" rx="4" class="box-dark"/>
  <text x="766" y="302" text-anchor="middle" class="mono-bold">Практические правила -race:</text>
  <text x="766" y="326" text-anchor="middle" class="label">1. -race ловит гонку только в реально исполненной ветке.</text>
  <text x="766" y="348" text-anchor="middle" class="label">2. Расход RAM в ~5–10× и CPU в ~2–5×: для CI, не в прод.</text>
  <text x="766" y="370" text-anchor="middle" class="label">3. В тестах используйте барьер close(start) вместо time.Sleep.</text>
'''
    },
    {
        "dir": "sources/6. Интеграционные тесты, конкурентность, фаззинг и QA в CI",
        "filename": "coverage-guided-fuzzing-loop.svg",
        "w": 1040, "h": 460,
        "title": "ЦИКЛ COVERAGE-GUIDED ФАЗЗИНГА (GO TEST -FUZZ)",
        "subtitle": "Как мутатор находит паники и нарушения инвариантов в FuzzParseOrderRequest, расширяя карту покрытия ветвей",
        "caption": "Механика go test -fuzz: seed-корпус → мутации → проверка инварианта → добавление новых путей покрытия → сохранение сбоя в testdata/fuzz",
        "alt": "Схема работы встроенного coverage-guided фаззера Go на примере FuzzParseOrderRequest",
        "body": '''
  <rect x="42" y="128" width="195" height="170" rx="6" class="box-dark"/>
  <text x="139" y="160" text-anchor="middle" class="mono-bold">1. Seed Corpus</text>
  <text x="139" y="188" text-anchor="middle" class="mono-sm">f.Add("cust-1|RUB|1500")</text>
  <text x="139" y="210" text-anchor="middle" class="mono-sm">f.Add("bad-input")</text>
  <text x="139" y="246" text-anchor="middle" class="label">Стартовые входы</text>
  <text x="139" y="266" text-anchor="middle" class="label">и прошлые баги</text>

  <line x1="237" y1="213" x2="275" y2="213" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="280" y="128" width="205" height="170" rx="6" class="box-accent"/>
  <text x="382" y="160" text-anchor="middle" class="mono-blue">2. Мутатор</text>
  <text x="382" y="188" text-anchor="middle" class="label">Перестановка байтов,</text>
  <text x="382" y="208" text-anchor="middle" class="label">вставка разделителей |,</text>
  <text x="382" y="228" text-anchor="middle" class="label">граничные числа, UTF-8</text>
  <text x="382" y="264" text-anchor="middle" class="mono-sm">~360 000 exec/sec</text>

  <line x1="485" y1="213" x2="523" y2="213" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="528" y="128" width="225" height="170" rx="6" class="box"/>
  <text x="640" y="160" text-anchor="middle" class="mono-bold">3. ParseOrderRequest</text>
  <text x="640" y="188" text-anchor="middle" class="label">Инструментирован</text>
  <text x="640" y="208" text-anchor="middle" class="label">счётчиками ветвей (AST)</text>
  <text x="640" y="236" text-anchor="middle" class="label">Проверка инварианта:</text>
  <text x="640" y="258" text-anchor="middle" class="mono-sm">AmountMinor &gt; 0, no panic</text>

  <line x1="753" y1="175" x2="795" y2="152" class="line-orange" marker-end="url(#arrowOrange)"/>
  <line x1="753" y1="245" x2="795" y2="265" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="800" y="102" width="198" height="96" rx="6" class="box-warm"/>
  <text x="899" y="130" text-anchor="middle" class="mono-orange">Падение / Паника!</text>
  <text x="899" y="154" text-anchor="middle" class="label">Запись вложений в</text>
  <text x="899" y="174" text-anchor="middle" class="mono-sm">testdata/fuzz/... → PR</text>

  <rect x="800" y="218" width="198" height="96" rx="6" class="box-accent"/>
  <text x="899" y="246" text-anchor="middle" class="mono-blue">Новая ветка кода</text>
  <text x="899" y="270" text-anchor="middle" class="label">Вход добавляется в</text>
  <text x="899" y="290" text-anchor="middle" class="label">корпус для новых мутаций</text>

  <rect x="42" y="340" width="956" height="76" rx="4" class="box-dark"/>
  <text x="520" y="370" text-anchor="middle" class="mono-bold">Регрессионная защита: каждый файл в testdata/fuzz автоматически прогоняется при обычном go test ./...</text>
  <text x="520" y="394" text-anchor="middle" class="label">Фаззинг наиболее окупаем для парсеров, бинарных протоколов (Protobuf), сериализаторов и валидаторов границ.</text>
'''
    },
    {
        "dir": "sources/6. Интеграционные тесты, конкурентность, фаззинг и QA в CI",
        "filename": "latency-tail-p50-p95-p99.svg",
        "w": 1040, "h": 460,
        "title": "РАСПРЕДЕЛЕНИЕ ЗАДЕРЖЕК: ПОЧЕМУ СРЕДНЕЕ ВРЁТ О P95 И P99",
        "subtitle": "Хвостовая задержка (Tail Latency), эффект усиления при веерных RPC-вызовах и Coordinated Omission",
        "caption": "Гистограмма задержек: при среднем значении 18 мс хвост p99 уходит за 240 мс; в BFF с 5 параллельными вызовами страдает каждый 20-й пользователь",
        "alt": "График распределения задержек API с медианой p50, 95-м и 99-м перцентилями",
        "body": '''
  <rect x="42" y="98" width="585" height="325" rx="6" class="box"/>
  <text x="334" y="128" text-anchor="middle" class="mono-blue">ГИСТОГРАММА ВРЕМЕНИ ОТВЕТА ORDERSTREAM</text>
  <line x1="82" y1="340" x2="592" y2="340" class="line" marker-end="url(#arrow)"/>
  <line x1="82" y1="340" x2="82" y2="152" class="line" marker-end="url(#arrow)"/>

  <rect x="108" y="205" width="42" height="135" fill="#0369a1" opacity="0.85"/>
  <rect x="158" y="172" width="42" height="168" fill="#0369a1"/>
  <rect x="208" y="218" width="42" height="122" fill="#0369a1" opacity="0.8"/>
  <rect x="258" y="268" width="42" height="72" fill="#64748b"/>
  <rect x="308" y="302" width="42" height="38" fill="#64748b"/>
  <rect x="358" y="318" width="42" height="22" fill="#c2410c" opacity="0.8"/>
  <rect x="408" y="324" width="42" height="16" fill="#c2410c"/>
  <rect x="458" y="328" width="42" height="12" fill="#c2410c"/>
  <rect x="508" y="326" width="42" height="14" fill="#c2410c"/>

  <line x1="179" y1="154" x2="179" y2="352" class="line-dash"/>
  <text x="179" y="148" text-anchor="middle" class="mono-blue">p50 = 14 мс</text>

  <line x1="379" y1="185" x2="379" y2="352" class="line-dash"/>
  <text x="379" y="178" text-anchor="middle" class="mono-bold">p95 = 95 мс</text>

  <line x1="529" y1="218" x2="529" y2="352" class="line-orange"/>
  <text x="529" y="210" text-anchor="middle" class="mono-orange">p99 = 240 мс</text>

  <text x="334" y="388" text-anchor="middle" class="label">Среднее (mean) = 24 мс маскирует долгие GC-паузы и блокировки пула БД.</text>

  <rect x="650" y="98" width="348" height="325" rx="6" class="box-dark"/>
  <text x="824" y="128" text-anchor="middle" class="mono-orange">ДВЕ ЛОВУШКИ ЗАМЕРОВ</text>

  <rect x="672" y="150" width="304" height="118" rx="4" class="box"/>
  <text x="824" y="176" text-anchor="middle" class="mono-bold">1. Tail Amplification в BFF</text>
  <text x="824" y="200" text-anchor="middle" class="label">Если запрос ждёт N = 10 подзапросов</text>
  <text x="824" y="220" text-anchor="middle" class="label">с p99 = 240 мс, вероятность упереться</text>
  <text x="824" y="240" text-anchor="middle" class="mono-orange">в хвост: 1 - 0.99^10 ≈ 9.6%</text>

  <rect x="672" y="284" width="304" height="118" rx="4" class="box-warm"/>
  <text x="824" y="310" text-anchor="middle" class="mono-orange">2. Coordinated Omission</text>
  <text x="824" y="334" text-anchor="middle" class="label">Closed-loop генератор ждёт ответа,</text>
  <text x="824" y="354" text-anchor="middle" class="label">притормаживая во время паузы сервера.</text>
  <text x="824" y="376" text-anchor="middle" class="label">Используйте Open-loop (k6 / Vegeta).</text>
'''
    },
    # --- МОДУЛЬ 7 (3 схемы) ---
    {
        "dir": "sources/7. Архитектура сервисов и System Design",
        "filename": "hexagonal-ports-adapters-rings.svg",
        "w": 1040, "h": 460,
        "title": "ГЕКСАГОНАЛЬНАЯ АРХИТЕКТУРА (PORTS &amp; ADAPTERS) В STEP 05",
        "subtitle": "Правило зависимостей: внешние драйверы БД и HTTP зависят от портов домена, а домен не импортирует инфраструктуру",
        "caption": "Слои OrderStream в project/step05: входящие адаптеры (HTTP/gRPC) → UseCase → домен OrderAggregate → порты → адаптеры хранения/событий",
        "alt": "Схема гексагональной архитектуры Ports and Adapters в проекте OrderStream",
        "body": '''
  <rect x="42" y="138" width="215" height="190" rx="6" class="box-dark"/>
  <text x="149" y="168" text-anchor="middle" class="mono-bold">PRIMARY ADAPTERS</text>
  <text x="149" y="192" text-anchor="middle" class="label">HTTP Handler (REST)</text>
  <text x="149" y="214" text-anchor="middle" class="label">gRPC OrderService</text>
  <text x="149" y="236" text-anchor="middle" class="label">Kafka Consumer / CLI</text>
  <text x="149" y="274" text-anchor="middle" class="mono-sm">Перевод DTO → команды</text>

  <line x1="257" y1="233" x2="312" y2="233" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="318" y="102" width="404" height="262" rx="8" class="box-accent"/>
  <text x="520" y="132" text-anchor="middle" class="mono-blue">ЯДРО ПРИЛОЖЕНИЯ (0 ВНЕШНИХ ИМПОРТОВ)</text>

  <rect x="344" y="150" width="352" height="90" rx="6" class="box"/>
  <text x="520" y="178" text-anchor="middle" class="mono-bold">OrderAggregate + Money (Domain)</text>
  <text x="520" y="200" text-anchor="middle" class="label">Инварианты: сумма, валюты, переходы статусов</text>
  <text x="520" y="220" text-anchor="middle" class="mono-sm">MarkReserved() · MarkPaid() · PullEvents()</text>

  <rect x="344" y="256" width="352" height="88" rx="6" class="box"/>
  <text x="520" y="284" text-anchor="middle" class="mono-bold">OrderUseCase + Driven Ports</text>
  <text x="520" y="306" text-anchor="middle" class="mono-sm">type OrderRepository interface · type EventSink interface</text>
  <text x="520" y="326" text-anchor="middle" class="label">Явный DI в NewOrderUseCase(repo, sink, now)</text>

  <line x1="775" y1="233" x2="725" y2="233" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="780" y="138" width="218" height="190" rx="6" class="box-warm"/>
  <text x="889" y="168" text-anchor="middle" class="mono-orange">SECONDARY ADAPTERS</text>
  <text x="889" y="194" text-anchor="middle" class="label">PostgreSQL Repo</text>
  <text x="889" y="216" text-anchor="middle" class="label">InMemoryRepoAdapter</text>
  <text x="889" y="238" text-anchor="middle" class="label">SliceSink / Kafka Sink</text>
  <text x="889" y="274" text-anchor="middle" class="mono-sm">Реализуют порты ядра</text>

  <rect x="42" y="382" width="956" height="44" rx="4" class="box"/>
  <text x="520" y="409" text-anchor="middle" class="label">Стрелка зависимостей направлена внутрь к домену: база данных и транспорт легко заменяются в тестах без правок логики.</text>
'''
    },
    {
        "dir": "sources/7. Архитектура сервисов и System Design",
        "filename": "monolith-modular-vs-microservices.svg",
        "w": 1040, "h": 460,
        "title": "МОНОЛИТ, МОДУЛЬНЫЙ МОНОЛИТ И МИКРОСЕРВИСЫ",
        "subtitle": "Сравнение по задержкам вызовов, изоляции данных (Bounded Context) и операционному налогу",
        "caption": "Эволюция архитектуры: от переплетённого «кома грязи» к модульному монолиту через internal-пакеты и выносу микросервисов при реальной нужде",
        "alt": "Сравнение классического монолита, модульного монолита и микросервисной архитектуры",
        "body": '''
  <rect x="42" y="102" width="305" height="318" rx="6" class="box-warm"/>
  <text x="194" y="132" text-anchor="middle" class="mono-orange">1. МОНОЛИТ «БОЛЬШОЙ КОМ»</text>
  <rect x="66" y="152" width="257" height="130" rx="4" class="box"/>
  <text x="194" y="182" text-anchor="middle" class="mono-bold">Общие таблицы &amp; циклы импортов</text>
  <text x="194" y="208" text-anchor="middle" class="label">Заказы лезут в таблицы биллинга,</text>
  <text x="194" y="228" text-anchor="middle" class="label">JOIN по всей базе, глобальный стейт</text>
  <text x="194" y="256" text-anchor="middle" class="mono-sm">Вызов: ~50 нс (функция Go)</text>
  <text x="194" y="316" text-anchor="middle" class="label">Быстрый старт для MVP,</text>
  <text x="194" y="336" text-anchor="middle" class="label">но деградирует при росте команд</text>
  <text x="194" y="376" text-anchor="middle" class="mono-orange">Риск: изменение ломает всё</text>

  <rect x="368" y="102" width="305" height="318" rx="6" class="box-accent"/>
  <text x="520" y="132" text-anchor="middle" class="mono-blue">2. МОДУЛЬНЫЙ МОНОЛИТ</text>
  <rect x="392" y="152" width="257" height="130" rx="4" class="box"/>
  <text x="520" y="180" text-anchor="middle" class="mono-bold">internal/orders · internal/billing</text>
  <text x="520" y="206" text-anchor="middle" class="label">Строгие контракты пакетов Go,</text>
  <text x="520" y="226" text-anchor="middle" class="label">свои схемы БД без чужих JOIN</text>
  <text x="520" y="256" text-anchor="middle" class="mono-blue">Вызов: ~50 нс + 1 ACID транзакция</text>
  <text x="520" y="316" text-anchor="middle" class="label">1 бинарник, 1 CI, нет сетевых</text>
  <text x="520" y="336" text-anchor="middle" class="label">таймаутов и распределённых гонок</text>
  <text x="520" y="376" text-anchor="middle" class="mono-blue">Золотой стандарт старта системы</text>

  <rect x="694" y="102" width="304" height="318" rx="6" class="box"/>
  <text x="846" y="132" text-anchor="middle" class="mono-bold">3. МИКРОСЕРВИСЫ</text>
  <rect x="718" y="152" width="256" height="130" rx="4" class="box-dark"/>
  <text x="846" y="180" text-anchor="middle" class="mono-bold">Отдельные сервисы и БД</text>
  <text x="846" y="206" text-anchor="middle" class="label">Связь через gRPC / Kafka + Outbox</text>
  <text x="846" y="226" text-anchor="middle" class="label">Независимые деплои и скейлинг</text>
  <text x="846" y="256" text-anchor="middle" class="mono-orange">Вызов: 1–10 мс (в 100 000× дольше)</text>
  <text x="846" y="316" text-anchor="middle" class="label">Оправданы при &gt;20–30 инженерах</text>
  <text x="846" y="336" text-anchor="middle" class="label">или разном профиле нагрузки CPU/RAM</text>
  <text x="846" y="376" text-anchor="middle" class="mono-sm">Требуют Saga, OTel, CI/CD, K8s</text>
'''
    },
    {
        "dir": "sources/7. Архитектура сервисов и System Design",
        "filename": "strangler-fig-migration-phases.svg",
        "w": 1040, "h": 460,
        "title": "МИГРАЦИЯ АРХИТЕКТУРЫ ПО ПАТТЕРНУ STRANGLER FIG",
        "subtitle": "Безопасный вынос модуля заказов из монолита через фасад маршрутизации, теневое чтение и канарейку",
        "caption": "Три фазы паттерна Strangler Fig: перехват маршрутов на прокси, двойная синхронизация через CDC/Outbox и вывод старого кода",
        "alt": "Схема трёх фаз миграции Strangler Fig от монолита к новому сервису OrderStream",
        "body": '''
  <rect x="42" y="102" width="305" height="318" rx="6" class="box"/>
  <text x="194" y="132" text-anchor="middle" class="mono-bold">ФАЗА 1: ФАСАД И ПЕРЕХВАТ</text>
  <rect x="68" y="156" width="253" height="58" rx="4" class="box-accent"/>
  <text x="194" y="184" text-anchor="middle" class="mono-blue">API Gateway / Proxy</text>
  <text x="194" y="202" text-anchor="middle" class="label">100% трафика идёт в монолит</text>
  <line x1="194" y1="214" x2="194" y2="254" class="line" marker-end="url(#arrow)"/>
  <rect x="68" y="258" width="253" height="72" rx="4" class="box-dark"/>
  <text x="194" y="288" text-anchor="middle" class="mono-bold">Legacy Монолит</text>
  <text x="194" y="310" text-anchor="middle" class="label">Заказы + Пользователи + Склад</text>
  <text x="194" y="378" text-anchor="middle" class="label">Новый сервис OrderStream пока пуст</text>

  <rect x="368" y="102" width="305" height="318" rx="6" class="box-accent"/>
  <text x="520" y="132" text-anchor="middle" class="mono-blue">ФАЗА 2: SHADOW &amp; CANARY</text>
  <rect x="394" y="156" width="253" height="58" rx="4" class="box"/>
  <text x="520" y="184" text-anchor="middle" class="mono-bold">Proxy (5% → 50% /orders)</text>
  <text x="520" y="202" text-anchor="middle" class="label">Сравнение ответов Shadow Read</text>
  <line x1="460" y1="214" x2="445" y2="254" class="line" marker-end="url(#arrow)"/>
  <line x1="580" y1="214" x2="595" y2="254" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="386" y="258" width="122" height="72" rx="4" class="box-dark"/>
  <text x="447" y="290" text-anchor="middle" class="mono-sm">Монолит</text>
  <text x="447" y="310" text-anchor="middle" class="label">остаток</text>
  <rect x="522" y="258" width="132" height="72" rx="4" class="box-warm"/>
  <text x="588" y="290" text-anchor="middle" class="mono-orange">OrderStream</text>
  <text x="588" y="310" text-anchor="middle" class="label">новая БД</text>
  <text x="520" y="378" text-anchor="middle" class="label">Данные мигрируют через CDC / Dual-Read</text>

  <rect x="694" y="102" width="304" height="318" rx="6" class="box-warm"/>
  <text x="846" y="132" text-anchor="middle" class="mono-orange">ФАЗА 3: ВЫВОД LEGACY</text>
  <rect x="720" y="156" width="252" height="58" rx="4" class="box"/>
  <text x="846" y="184" text-anchor="middle" class="mono-bold">Proxy: 100% → OrderStream</text>
  <text x="846" y="202" text-anchor="middle" class="label">Старые роуты отключены</text>
  <line x1="846" y1="214" x2="846" y2="254" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="720" y="258" width="252" height="72" rx="4" class="box-accent"/>
  <text x="846" y="288" text-anchor="middle" class="mono-blue">OrderStream (v1)</text>
  <text x="846" y="310" text-anchor="middle" class="label">Собственная схема и деплой</text>
  <text x="846" y="378" text-anchor="middle" class="label">Мёртвый код в монолите удалён</text>
'''
    },
    # --- МОДУЛЬ 8 (3 схемы) ---
    {
        "dir": "sources/8. Фундамент асинхронности, RabbitMQ и NATS",
        "filename": "sync-cascade-vs-async-backpressure.svg",
        "w": 1040, "h": 460,
        "title": "СИНХРОННЫЙ КАСКАД ОТКАЗОВ ПРОТИВ ОЧЕРЕДИ С BACKPRESSURE",
        "subtitle": "Как буфер брокера сглаживает всплески трафика (Load Leveling) и изолирует падение смежных сервисов",
        "caption": "Сравнение синхронной цепочки HTTP/gRPC (умножение вероятности отказов) и асинхронной шины с ограниченной очередью и prefetch",
        "alt": "Сравнение синхронного каскада отказов и асинхронного буфера очереди с backpressure",
        "body": '''
  <rect x="42" y="98" width="956" height="132" rx="6" class="box-warm"/>
  <text x="64" y="126" class="mono-orange">СИНХРОННАЯ ЦЕПОЧКА: доступность A_total = 0.99 × 0.99 × 0.95 ≈ 93.1%</text>
  <rect x="64" y="146" width="175" height="62" rx="4" class="box"/>
  <text x="151" y="175" text-anchor="middle" class="mono-bold">Order API</text>
  <text x="151" y="195" text-anchor="middle" class="label">держит горутину</text>
  <line x1="239" y1="177" x2="290" y2="177" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="295" y="146" width="185" height="62" rx="4" class="box"/>
  <text x="387" y="175" text-anchor="middle" class="mono-bold">Склад (RPC)</text>
  <text x="387" y="195" text-anchor="middle" class="label">99% SLA</text>
  <line x1="480" y1="177" x2="531" y2="177" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="536" y="146" width="185" height="62" rx="4" class="box"/>
  <text x="628" y="175" text-anchor="middle" class="mono-bold">Платёж (RPC)</text>
  <text x="628" y="195" text-anchor="middle" class="label">99% SLA</text>
  <line x1="721" y1="177" x2="772" y2="177" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="777" y="146" width="198" height="62" rx="4" class="box-warm"/>
  <text x="876" y="175" text-anchor="middle" class="mono-orange">Email / PDF (упал!)</text>
  <text x="876" y="195" text-anchor="middle" class="label">Таймаут кладёт весь чекаут</text>

  <rect x="42" y="252" width="956" height="172" rx="6" class="box-accent"/>
  <text x="64" y="280" class="mono-blue">АСИНХРОННЫЙ РАЗВЯЗЫВАЮЩИЙ КОНТУР: ВРЕМЕННАЯ НЕЗАВИСИМОСТЬ И BACKPRESSURE</text>
  <rect x="64" y="302" width="185" height="84" rx="4" class="box"/>
  <text x="156" y="334" text-anchor="middle" class="mono-bold">Order API</text>
  <text x="156" y="356" text-anchor="middle" class="label">202 Accepted за 4 мс</text>
  <text x="156" y="374" text-anchor="middle" class="label">пик 10 000 RPS</text>

  <line x1="249" y1="344" x2="310" y2="344" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="315" y="302" width="285" height="84" rx="4" class="box-dark"/>
  <text x="457" y="334" text-anchor="middle" class="mono-blue">Очередь с fsync + MaxLength</text>
  <text x="457" y="356" text-anchor="middle" class="label">[ m5 | m4 | m3 | m2 | m1 ]</text>
  <text x="457" y="374" text-anchor="middle" class="label">Защита диска от OOM-переполнения</text>

  <line x1="600" y1="344" x2="660" y2="344" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="665" y="302" width="310" height="84" rx="4" class="box"/>
  <text x="820" y="334" text-anchor="middle" class="mono-bold">Воркеры (QoS Prefetch = N)</text>
  <text x="820" y="356" text-anchor="middle" class="label">Выгребают в своём темпе 500 msg/s</text>
  <text x="820" y="374" text-anchor="middle" class="label">При сбое — экспоненциальный Retry → DLQ</text>
'''
    },
    {
        "dir": "sources/8. Фундамент асинхронности, RabbitMQ и NATS",
        "filename": "rabbitmq-exchanges-bindings-dlx.svg",
        "w": 1040, "h": 460,
        "title": "МОДЕЛЬ RABBITMQ: EXCHANGE, BINDING, PREFETCH И DLX",
        "subtitle": "Путь сообщения от Publisher Confirms через Topic Exchange в рабочую очередь, Wait Queue и Dead Letter Queue",
        "caption": "Маршрутизация в RabbitMQ (step06): Topic Exchange по ключам * и #, подтверждение ACK/NACK с prefetch и отвод сбоев в DLQ",
        "alt": "Схема обмена сообщениями в RabbitMQ через Exchanges, Bindings, Prefetch и Dead Letter Exchange",
        "body": '''
  <rect x="42" y="135" width="165" height="100" rx="6" class="box"/>
  <text x="124" y="170" text-anchor="middle" class="mono-bold">Order Producer</text>
  <text x="124" y="194" text-anchor="middle" class="mono-sm">orders.ru.created</text>
  <text x="124" y="216" text-anchor="middle" class="label">Publisher Confirm</text>

  <line x1="207" y1="185" x2="255" y2="185" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="260" y="115" width="215" height="140" rx="6" class="box-accent"/>
  <text x="367" y="146" text-anchor="middle" class="mono-blue">Topic Exchange</text>
  <text x="367" y="170" text-anchor="middle" class="mono-sm">orders.events</text>
  <text x="367" y="198" text-anchor="middle" class="label">* = 1 слово</text>
  <text x="367" y="218" text-anchor="middle" class="label"># = 0+ слов</text>
  <text x="367" y="238" text-anchor="middle" class="label">(Direct / Fanout / Topic)</text>

  <line x1="475" y1="155" x2="560" y2="132" class="line-blue" marker-end="url(#arrowBlue)"/>
  <text x="518" y="128" text-anchor="middle" class="mono-sm">orders.*.created</text>
  <line x1="475" y1="215" x2="560" y2="245" class="line" marker-end="url(#arrow)"/>
  <text x="518" y="246" text-anchor="middle" class="mono-sm">orders.#</text>

  <rect x="565" y="96" width="215" height="84" rx="6" class="box"/>
  <text x="672" y="126" text-anchor="middle" class="mono-bold">billing.q (Quorum)</text>
  <text x="672" y="148" text-anchor="middle" class="label">Raft-репликация в кластере</text>
  <text x="672" y="166" text-anchor="middle" class="mono-sm">QoS prefetch = 10</text>

  <rect x="565" y="205" width="215" height="84" rx="6" class="box-dark"/>
  <text x="672" y="235" text-anchor="middle" class="mono-bold">audit.q</text>
  <text x="672" y="257" text-anchor="middle" class="label">Полный аудит всех</text>
  <text x="672" y="275" text-anchor="middle" class="label">событий домена</text>

  <line x1="780" y1="138" x2="825" y2="138" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="830" y="96" width="168" height="84" rx="6" class="box-accent"/>
  <text x="914" y="128" text-anchor="middle" class="mono-blue">Go Consumer</text>
  <text x="914" y="150" text-anchor="middle" class="label">ACK → удалить</text>
  <text x="914" y="168" text-anchor="middle" class="label">NACK(requeue=false)</text>

  <path d="M 914 180 L 914 335 L 785 335" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="460" y="305" width="320" height="84" rx="6" class="box-warm"/>
  <text x="620" y="335" text-anchor="middle" class="mono-orange">DLX → Wait Queue (TTL) / billing.q.dlq</text>
  <text x="620" y="357" text-anchor="middle" class="label">При attempts &lt; MaxRetries → отложенный возврат;</text>
  <text x="620" y="375" text-anchor="middle" class="label">иначе — карантин в DLQ с x-death заголовками.</text>
'''
    },
    {
        "dir": "sources/8. Фундамент асинхронности, RabbitMQ и NATS",
        "filename": "nats-subjects-and-jetstream.svg",
        "w": 1040, "h": 460,
        "title": "NATS: CORE NATS (SUBJECT ROUTING) ПРОТИВ JETSTREAM",
        "subtitle": "Сверхлёгкая доставка «огонь-и-забыл» в памяти против персистентных стримов на диске и Raft",
        "caption": "Сравнение Core NATS (шаблоны * и >, Request-Reply, At-Most-Once) и NATS JetStream (Stream Retention, Ack/Nak/Term, Pull Consumer)",
        "alt": "Схема работы субъектов Core NATS и персистентных стримов NATS JetStream",
        "body": '''
  <rect x="42" y="102" width="465" height="318" rx="6" class="box"/>
  <text x="274" y="132" text-anchor="middle" class="mono-blue">CORE NATS (AT-MOST-ONCE, В ПАМЯТИ)</text>
  <rect x="66" y="154" width="416" height="92" rx="4" class="box-dark"/>
  <text x="274" y="180" text-anchor="middle" class="mono-bold">Маршрутизация по субъектам (Sublist Trie)</text>
  <text x="274" y="204" text-anchor="middle" class="mono-sm">orders.*.paid  ↔  orders.ru.paid</text>
  <text x="274" y="226" text-anchor="middle" class="mono-sm">orders.&gt;       ↔  orders.ru.paid.v1</text>

  <rect x="66" y="264" width="416" height="134" rx="4" class="box"/>
  <text x="274" y="290" text-anchor="middle" class="mono-bold">Request-Reply поверх Inbox Multiplexer</text>
  <text x="274" y="314" text-anchor="middle" class="label">Один ответственный _INBOX.* без открытия HTTP-портов.</text>
  <text x="274" y="338" text-anchor="middle" class="mono-orange">Если подписчик офлайн или медленный —</text>
  <text x="274" y="358" text-anchor="middle" class="label">сообщение отбрасывается (Slow Consumer Dropped).</text>

  <rect x="535" y="102" width="463" height="318" rx="6" class="box-accent"/>
  <text x="766" y="132" text-anchor="middle" class="mono-blue">NATS JETSTREAM (ПЕРСИСТЕНТНЫЙ СТРИМ)</text>
  <rect x="560" y="154" width="412" height="92" rx="4" class="box"/>
  <text x="766" y="180" text-anchor="middle" class="mono-bold">Stream ORDERS (Raft-репликация R=3)</text>
  <text x="766" y="204" text-anchor="middle" class="label">Политики: Limits · Interest · WorkQueue</text>
  <text x="766" y="226" text-anchor="middle" class="mono-sm">Дедупликация по окну Nats-Msg-Id</text>

  <rect x="560" y="264" width="412" height="134" rx="4" class="box-dark"/>
  <text x="766" y="290" text-anchor="middle" class="mono-bold">Pull Consumer + Ack / Nak / InProgress / Term</text>
  <text x="766" y="314" text-anchor="middle" class="label">Консьюмер сам запрашивает батч Fetch(32)</text>
  <text x="766" y="336" text-anchor="middle" class="label">под свой темп (встроенный backpressure).</text>
  <text x="766" y="362" text-anchor="middle" class="mono-blue">Один бинарник на Go (~20 МБ), 0 JVM/Erlang</text>
'''
    },
    # --- МОДУЛЬ 9 (3 схемы) ---
    {
        "dir": "sources/9. Apache Kafka и потоковая обработка",
        "filename": "kafka-commit-log-consumer-groups.svg",
        "w": 1040, "h": 460,
        "title": "ПАРТИЦИОНИРОВАННЫЙ COMMIT LOG KAFKA И CONSUMER GROUPS",
        "subtitle": "Порядок внутри партиции по ключу order_id и эксклюзивное владение партициями внутри одной группы",
        "caption": "Топик Kafka из 3 партиций, хеширование ключа FNV-1a/Murmur2 и распределение партиций между участниками Consumer Group",
        "alt": "Схема партиционированного Commit Log Kafka и распределения партиций между Consumer Groups",
        "body": '''
  <rect x="42" y="175" width="165" height="110" rx="6" class="box"/>
  <text x="124" y="206" text-anchor="middle" class="mono-bold">Order Producer</text>
  <text x="124" y="228" text-anchor="middle" class="mono-sm">key = order_id</text>
  <text x="124" y="250" text-anchor="middle" class="label">hash(key) % 3</text>
  <text x="124" y="268" text-anchor="middle" class="mono-sm">(PID, Seq)</text>

  <line x1="207" y1="210" x2="265" y2="145" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="207" y1="230" x2="265" y2="230" class="line-blue" marker-end="url(#arrowBlue)"/>
  <line x1="207" y1="250" x2="265" y2="315" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="270" y="98" width="335" height="270" rx="6" class="box-accent"/>
  <text x="437" y="124" text-anchor="middle" class="mono-blue">ТОПИК orders.lifecycle (3 партиции)</text>

  <rect x="292" y="138" width="290" height="58" rx="4" class="box"/>
  <text x="310" y="162" class="mono-bold">P0:</text>
  <text x="355" y="162" class="mono-sm">[0:ord-1] [1:ord-4] [2:ord-1] →</text>
  <text x="437" y="184" text-anchor="middle" class="label">Строгий порядок событий одного заказа</text>

  <rect x="292" y="208" width="290" height="58" rx="4" class="box"/>
  <text x="310" y="232" class="mono-bold">P1:</text>
  <text x="355" y="232" class="mono-sm">[0:ord-2] [1:ord-2] [2:ord-5] →</text>
  <text x="437" y="254" text-anchor="middle" class="label">Append-only смещения (Offsets)</text>

  <rect x="292" y="278" width="290" height="58" rx="4" class="box"/>
  <text x="310" y="302" class="mono-bold">P2:</text>
  <text x="355" y="302" class="mono-sm">[0:ord-3] [1:ord-6] →</text>
  <text x="437" y="324" text-anchor="middle" class="label">Независимое чтение по __consumer_offsets</text>

  <line x1="605" y1="167" x2="668" y2="155" class="line" marker-end="url(#arrow)"/>
  <line x1="605" y1="237" x2="668" y2="175" class="line" marker-end="url(#arrow)"/>
  <line x1="605" y1="307" x2="668" y2="275" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="673" y="98" width="325" height="270" rx="6" class="box"/>
  <text x="835" y="124" text-anchor="middle" class="mono-bold">CONSUMER GROUP: billing-cg</text>
  <rect x="698" y="142" width="275" height="72" rx="4" class="box-dark"/>
  <text x="835" y="168" text-anchor="middle" class="mono-blue">Worker A читает P0, P1</text>
  <text x="835" y="192" text-anchor="middle" class="label">Фиксация offset после обработки</text>

  <rect x="698" y="234" width="275" height="72" rx="4" class="box-warm"/>
  <text x="835" y="260" text-anchor="middle" class="mono-orange">Worker B читает P2</text>
  <text x="835" y="284" text-anchor="middle" class="label">Больше воркеров, чем партиций = простой</text>

  <text x="835" y="340" text-anchor="middle" class="label">CooperativeStickyAssignor: переезд без паузы</text>

  <text x="520" y="405" text-anchor="middle" class="label">Другие Consumer Groups (analytics-cg, search-cg) читают те же партиции независимо, не удаляя сообщения.</text>
'''
    },
    {
        "dir": "sources/9. Apache Kafka и потоковая обработка",
        "filename": "kafka-zero-copy-sendfile.svg",
        "w": 1040, "h": 460,
        "title": "ХРАНИЛИЩЕ KAFKA: PAGE CACHE И ZERO-COPY SENDFILE(2)",
        "subtitle": "Почему чтение из диска в сеть в Kafka обходится без копирования байтов в user-space память процесса",
        "caption": "Сравнение классического read()+write() (4 копирования и 4 смены контекста) с zero-copy sendfile(2) (DMA напрямую из Page Cache в NIC)",
        "alt": "Сравнение классического пути read/write и zero-copy sendfile в Linux и Apache Kafka",
        "body": '''
  <rect x="42" y="98" width="956" height="156" rx="6" class="box-warm"/>
  <text x="64" y="126" class="mono-orange">ОБЫЧНЫЙ ПУТЬ read() + write(): 4 КОПИРОВАНИЯ И 4 ПЕРЕКЛЮЧЕНИЯ КОНТЕКСТА</text>
  <rect x="64" y="148" width="175" height="76" rx="4" class="box"/>
  <text x="151" y="182" text-anchor="middle" class="mono-bold">NVMe / Disk</text>
  <text x="151" y="202" text-anchor="middle" class="label">файл сегмента .log</text>
  <line x1="239" y1="186" x2="285" y2="186" class="line" marker-end="url(#arrow)"/>
  <rect x="290" y="148" width="180" height="76" rx="4" class="box-dark"/>
  <text x="380" y="182" text-anchor="middle" class="mono-bold">Kernel Page Cache</text>
  <text x="380" y="202" text-anchor="middle" class="label">1. DMA copy</text>
  <line x1="470" y1="168" x2="520" y2="168" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="525" y="148" width="190" height="76" rx="4" class="box"/>
  <text x="620" y="182" text-anchor="middle" class="mono-orange">User-Space Heap</text>
  <text x="620" y="202" text-anchor="middle" class="label">2. CPU copy + 3. обратно</text>
  <line x1="715" y1="186" x2="765" y2="186" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="770" y="148" width="205" height="76" rx="4" class="box-dark"/>
  <text x="872" y="182" text-anchor="middle" class="mono-bold">Socket Buffer → NIC</text>
  <text x="872" y="202" text-anchor="middle" class="label">4. DMA в сетевую карту</text>

  <rect x="42" y="274" width="956" height="150" rx="6" class="box-accent"/>
  <text x="64" y="302" class="mono-blue">ZERO-COPY sendfile(2): ДАННЫЕ НЕ ВХОДЯТ В USER-SPACE БРОКЕРА</text>
  <rect x="64" y="324" width="195" height="76" rx="4" class="box"/>
  <text x="161" y="358" text-anchor="middle" class="mono-bold">NVMe / Сегмент .log</text>
  <text x="161" y="378" text-anchor="middle" class="label">+ разреженный .index</text>
  <line x1="259" y1="362" x2="320" y2="362" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="325" y="324" width="235" height="76" rx="4" class="box"/>
  <text x="442" y="358" text-anchor="middle" class="mono-blue">Kernel Page Cache (OS)</text>
  <text x="442" y="378" text-anchor="middle" class="label">Горячие батчи уже в RAM</text>
  <line x1="560" y1="362" x2="725" y2="362" class="line-blue" marker-end="url(#arrowBlue)"/>
  <text x="642" y="352" text-anchor="middle" class="mono-blue">DMA scatter-gather</text>
  <rect x="730" y="324" width="245" height="76" rx="4" class="box"/>
  <text x="852" y="358" text-anchor="middle" class="mono-blue">Сетевая карта (NIC)</text>
  <text x="852" y="378" text-anchor="middle" class="label">При включённом TLS: kTLS / CPU</text>
'''
    },
    {
        "dir": "sources/9. Apache Kafka и потоковая обработка",
        "filename": "kafka-log-compaction-tombstones.svg",
        "w": 1040, "h": 460,
        "title": "LOG COMPACTION И TOMBSTONES В КАФКА (STEP 07)",
        "subtitle": "Хранение последнего актуального снимка по каждому ключу order_id и корректное удаление через nil-запись",
        "caption": "Работа Log Cleaner в Kafka (CompactPartition в project/step07): сжатие старых версий ключа и удаление записи после tombstone",
        "alt": "Схема работы Log Compaction и записей-надгробий tombstone в Apache Kafka",
        "body": '''
  <rect x="42" y="98" width="956" height="132" rx="6" class="box"/>
  <text x="64" y="126" class="mono-bold">ДО УПЛОТНЕНИЯ (DIRTY / НЕАКТИВНЫЕ СЕГМЕНТЫ ЛОГА):</text>
  <rect x="64" y="144" width="142" height="62" rx="4" class="box-dark"/>
  <text x="135" y="170" text-anchor="middle" class="mono-sm">off=0 · ord-1</text>
  <text x="135" y="192" text-anchor="middle" class="label">PENDING</text>

  <rect x="218" y="144" width="142" height="62" rx="4" class="box-dark"/>
  <text x="289" y="170" text-anchor="middle" class="mono-sm">off=1 · ord-2</text>
  <text x="289" y="192" text-anchor="middle" class="label">PENDING</text>

  <rect x="372" y="144" width="142" height="62" rx="4" class="box-accent"/>
  <text x="443" y="170" text-anchor="middle" class="mono-blue">off=2 · ord-1</text>
  <text x="443" y="192" text-anchor="middle" class="label">PAID (latest)</text>

  <rect x="526" y="144" width="142" height="62" rx="4" class="box-warm"/>
  <text x="597" y="170" text-anchor="middle" class="mono-orange">off=3 · ord-2</text>
  <text x="597" y="192" text-anchor="middle" class="label">nil (Tombstone)</text>

  <rect x="680" y="144" width="142" height="62" rx="4" class="box-accent"/>
  <text x="751" y="170" text-anchor="middle" class="mono-blue">off=4 · ord-3</text>
  <text x="751" y="192" text-anchor="middle" class="label">RESERVED</text>

  <rect x="834" y="144" width="142" height="62" rx="4" class="box"/>
  <text x="905" y="170" text-anchor="middle" class="mono-sm">Активный</text>
  <text x="905" y="192" text-anchor="middle" class="label">хвост (не трогаем)</text>

  <line x1="520" y1="230" x2="520" y2="268" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="42" y="272" width="956" height="150" rx="6" class="box-accent"/>
  <text x="64" y="300" class="mono-blue">ПОСЛЕ LOG COMPACTION (СОХРАНЕНО ПОСЛЕДНЕЕ СОСТОЯНИЕ, ПРОШЛЫЕ И TOMBSTONE ОЧИЩЕНЫ):</text>
  <rect x="64" y="320" width="220" height="64" rx="4" class="box"/>
  <text x="174" y="348" text-anchor="middle" class="mono-blue">off=2 · ord-1 → PAID</text>
  <text x="174" y="368" text-anchor="middle" class="label">Старый off=0 удалён</text>

  <rect x="308" y="320" width="280" height="64" rx="4" class="box-warm"/>
  <text x="448" y="348" text-anchor="middle" class="mono-orange">ord-2: сперва Tombstone окна</text>
  <text x="448" y="368" text-anchor="middle" class="label">delete.retention.ms → затем физически стёрт</text>

  <rect x="612" y="320" width="220" height="64" rx="4" class="box"/>
  <text x="722" y="348" text-anchor="middle" class="mono-blue">off=4 · ord-3 → RESERVED</text>
  <text x="722" y="368" text-anchor="middle" class="label">Порядок смещений сохранён</text>

  <text x="520" y="408" text-anchor="middle" class="label">Важно: слишком агрессивное удаление tombstone вызывает «воскрешение зомби» на отстающих консьюмерах.</text>
'''
    },
    # --- МОДУЛЬ 10 (5 схем) ---
    {
        "dir": "sources/10. Событийные паттерны, Temporal и финал OrderStream",
        "filename": "dual-write-vs-transactional-outbox.svg",
        "w": 1040, "h": 460,
        "title": "ПРОБЛЕМА ДВОЙНОЙ ЗАПИСИ ПРОТИВ TRANSACTIONAL OUTBOX",
        "subtitle": "Почему запись в PostgreSQL и публикация в Kafka без общей локальной транзакции неминуемо расходятся при сбоях",
        "caption": "Слева — две несвязанные точки отказа при Dual Write; справа — атомарная запись в таблицы orders + outbox и фоновый Relay / CDC",
        "alt": "Сравнение ошибки двойной записи Dual Write и паттерна Transactional Outbox",
        "body": '''
  <rect x="42" y="98" width="450" height="325" rx="6" class="box-warm"/>
  <text x="267" y="128" text-anchor="middle" class="mono-orange">DUAL WRITE (ВСЕГДА ЛОМАЕТСЯ)</text>
  <rect x="70" y="152" width="394" height="72" rx="4" class="box"/>
  <text x="267" y="180" text-anchor="middle" class="mono-bold">1. DB COMMIT (Order создан)</text>
  <text x="267" y="202" text-anchor="middle" class="label">2. Сеть моргнула / процесс упал (OOM) до Kafka.Send</text>

  <rect x="70" y="242" width="394" height="78" rx="4" class="box"/>
  <text x="267" y="270" text-anchor="middle" class="mono-orange">Результат: заказ есть в БД, события нет в мире</text>
  <text x="267" y="294" text-anchor="middle" class="label">Обратный порядок (сперва Kafka, потом БД):</text>
  <text x="267" y="312" text-anchor="middle" class="label">откат БД оставит в брокере событие-призрак.</text>
  <text x="267" y="378" text-anchor="middle" class="mono-sm">2PC между БД и брокером слишком хрупок и медлен</text>

  <rect x="520" y="98" width="478" height="325" rx="6" class="box-accent"/>
  <text x="759" y="128" text-anchor="middle" class="mono-blue">TRANSACTIONAL OUTBOX (STEP 08)</text>
  <rect x="546" y="150" width="426" height="92" rx="4" class="box"/>
  <text x="759" y="176" text-anchor="middle" class="mono-blue">BEGIN TX → INSERT orders + INSERT outbox → COMMIT</text>
  <text x="759" y="200" text-anchor="middle" class="label">Либо зафиксированы обе строки, либо ни одной.</text>
  <text x="759" y="220" text-anchor="middle" class="mono-sm">SaveOrderWithOutbox() гарантирует атомарность</text>

  <line x1="759" y1="242" x2="759" y2="274" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="546" y="278" width="426" height="120" rx="4" class="box-dark"/>
  <text x="759" y="306" text-anchor="middle" class="mono-bold">Relay (FOR UPDATE SKIP LOCKED) или Debezium CDC</text>
  <text x="759" y="330" text-anchor="middle" class="label">Читает unpublished-строки и публикует в брокер</text>
  <text x="759" y="352" text-anchor="middle" class="label">с гарантией At-Least-Once → далее Inbox у получателя.</text>
  <text x="759" y="378" text-anchor="middle" class="mono-sm">Партиционирование outbox по дате защищает от bloat</text>
'''
    },
    {
        "dir": "sources/10. Событийные паттерны, Temporal и финал OrderStream",
        "filename": "inbox-cqrs-event-sourcing-flow.svg",
        "w": 1040, "h": 460,
        "title": "INBOX, EVENT SOURCING И CQRS-ПРОЕКЦИЯ В ORDERSTREAM",
        "subtitle": "Как из потока событий At-Least-Once строится идемпотентная витрина чтения с защитой от дублей и устаревших версий",
        "caption": "Связка Event Sourcing (журнал переходов), Inbox (таблица event_id) и CQRS Read Model (OrderReadView с оптимистичной версией)",
        "alt": "Архитектурная схема Event Sourcing, Transactional Inbox и CQRS-проекции чтения",
        "body": '''
  <rect x="42" y="128" width="215" height="190" rx="6" class="box-dark"/>
  <text x="149" y="158" text-anchor="middle" class="mono-bold">1. Event Store</text>
  <text x="149" y="186" text-anchor="middle" class="mono-sm">OrderCreated (v1)</text>
  <text x="149" y="208" text-anchor="middle" class="mono-sm">OrderReserved (v2)</text>
  <text x="149" y="230" text-anchor="middle" class="mono-sm">OrderPaid (v3)</text>
  <text x="149" y="268" text-anchor="middle" class="label">Append-only + OCC</text>
  <text x="149" y="286" text-anchor="middle" class="label">(aggregate_id, ver)</text>

  <line x1="257" y1="223" x2="298" y2="223" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="303" y="128" width="220" height="190" rx="6" class="box-accent"/>
  <text x="413" y="158" text-anchor="middle" class="mono-blue">2. Commit Log</text>
  <text x="413" y="186" text-anchor="middle" class="label">Доставка At-Least-Once:</text>
  <text x="413" y="208" text-anchor="middle" class="label">сетевой повтор может</text>
  <text x="413" y="228" text-anchor="middle" class="label">принести ev-101 дважды</text>
  <text x="413" y="252" text-anchor="middle" class="label">или нарушить порядок</text>
  <text x="413" y="274" text-anchor="middle" class="label">между партициями.</text>

  <line x1="523" y1="223" x2="564" y2="223" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="569" y="128" width="215" height="190" rx="6" class="box-warm"/>
  <text x="676" y="158" text-anchor="middle" class="mono-orange">3. Inbox (step08)</text>
  <text x="676" y="186" text-anchor="middle" class="mono-sm">INSERT inbox (event_id)</text>
  <text x="676" y="208" text-anchor="middle" class="mono-sm">ON CONFLICT DO NOTHING</text>
  <text x="676" y="242" text-anchor="middle" class="label">Отсекает дубли в одной</text>
  <text x="676" y="262" text-anchor="middle" class="label">TX с обновлением</text>
  <text x="676" y="282" text-anchor="middle" class="label">проекции чтения.</text>

  <line x1="784" y1="223" x2="825" y2="223" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="830" y="128" width="168" height="190" rx="6" class="box"/>
  <text x="914" y="158" text-anchor="middle" class="mono-bold">4. CQRS View</text>
  <text x="914" y="186" text-anchor="middle" class="mono-sm">OrderReadView</text>
  <text x="914" y="212" text-anchor="middle" class="label">WHERE ver &lt; newVer</text>
  <text x="914" y="242" text-anchor="middle" class="label">Быстрый GET + ETag</text>
  <text x="914" y="264" text-anchor="middle" class="label">+ SSE Push клиенту</text>

  <rect x="42" y="346" width="956" height="72" rx="4" class="box-dark"/>
  <text x="520" y="374" text-anchor="middle" class="mono-bold">Read-Your-Own-Writes: передача min_version или мгновенное SSE-обновление скрывают eventual consistency</text>
  <text x="520" y="396" text-anchor="middle" class="label">Снапшоты агрегата каждые K событий ускоряют пересборку состояния длинных историй без потери полноты.</text>
'''
    },
    {
        "dir": "sources/10. Событийные паттерны, Temporal и финал OrderStream",
        "filename": "saga-choreography-vs-orchestration.svg",
        "w": 1040, "h": 460,
        "title": "ПАТТЕРН SAGA: ХОРЕОГРАФИЯ ПРОТИВ ОРКЕСТРАЦИИ И LIFO-ОТКАТ",
        "subtitle": "Семантическая компенсация вместо распределённых блокировок 2PC при сбое доставки или оплаты",
        "caption": "Сравнение децентрализованной хореографии (связь через события) и оркестратора Saga (step08.RunOrderSaga) с обратной компенсацией",
        "alt": "Сравнение паттернов Saga: хореография, оркестрация и последовательность LIFO-компенсаций",
        "body": '''
  <rect x="42" y="98" width="440" height="325" rx="6" class="box"/>
  <text x="262" y="128" text-anchor="middle" class="mono-bold">ХОРЕОГРАФИЯ (БЕЗ ЦЕНТРА)</text>
  <rect x="72" y="152" width="120" height="58" rx="4" class="box-accent"/>
  <text x="132" y="186" text-anchor="middle" class="mono-sm">Orders</text>
  <line x1="192" y1="181" x2="225" y2="181" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="230" y="152" width="120" height="58" rx="4" class="box-accent"/>
  <text x="290" y="186" text-anchor="middle" class="mono-sm">Inventory</text>
  <line x1="350" y1="181" x2="380" y2="181" class="line-blue" marker-end="url(#arrowBlue)"/>
  <rect x="385" y="152" width="76" height="58" rx="4" class="box-accent"/>
  <text x="423" y="186" text-anchor="middle" class="mono-sm">Pay</text>

  <text x="262" y="250" text-anchor="middle" class="label">+ Нет единой точки отказа (подходит для 2–3 шагов).</text>
  <text x="262" y="274" text-anchor="middle" class="mono-orange">- При 5+ сервисах логика размазывается по подпискам,</text>
  <text x="262" y="294" text-anchor="middle" class="label">трудно увидеть статус заказа целиком и поймать циклы.</text>
  <text x="262" y="346" text-anchor="middle" class="mono-sm">Риск циклических событий A → B → A</text>

  <rect x="505" y="98" width="493" height="325" rx="6" class="box-accent"/>
  <text x="751" y="128" text-anchor="middle" class="mono-blue">ОРКЕСТРАЦИЯ (RUNORDERSAGA В STEP 08)</text>

  <rect x="530" y="152" width="135" height="66" rx="4" class="box"/>
  <text x="597" y="180" text-anchor="middle" class="mono-bold">1. Reserve</text>
  <text x="597" y="200" text-anchor="middle" class="mono-blue">OK → стек [Rel]</text>
  <line x1="665" y1="185" x2="698" y2="185" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="703" y="152" width="135" height="66" rx="4" class="box"/>
  <text x="770" y="180" text-anchor="middle" class="mono-bold">2. Charge</text>
  <text x="770" y="200" text-anchor="middle" class="mono-blue">OK → стек [Rel,Ref]</text>
  <line x1="838" y1="185" x2="868" y2="185" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="873" y="152" width="102" height="66" rx="4" class="box-warm"/>
  <text x="924" y="180" text-anchor="middle" class="mono-orange">3. Dispatch</text>
  <text x="924" y="200" text-anchor="middle" class="mono-orange">ERROR!</text>

  <path d="M 924 218 L 924 275 L 860 275" class="line-orange" marker-end="url(#arrowOrange)"/>
  <rect x="530" y="246" width="325" height="72" rx="4" class="box-warm"/>
  <text x="692" y="274" text-anchor="middle" class="mono-orange">Компенсация в обратном порядке (LIFO):</text>
  <text x="692" y="298" text-anchor="middle" class="mono-bold">RefundPayment() → ReleaseInventory()</text>

  <text x="751" y="352" text-anchor="middle" class="label">Все переходы и таймеры описаны в одном Go-функции оркестратора;</text>
  <text x="751" y="372" text-anchor="middle" class="label">компенсирующие активности обязаны быть идемпотентными и допускать повторы.</text>
'''
    },
    {
        "dir": "sources/10. Событийные паттерны, Temporal и финал OrderStream",
        "filename": "temporal-durable-replay-history.svg",
        "w": 1040, "h": 460,
        "title": "DURABLE EXECUTION И REPLAY В TEMPORAL (МОДЕЛЬ STEP 08)",
        "subtitle": "Как воркфлоу переживает перезапуск Go-процесса, восстанавливая локальные переменные без повторного списания денег",
        "caption": "Механика Replay в Temporal: сопоставление команд кода workflow с журналом HistoryEvent и подстановка сохранённых результатов завершённых активностей",
        "alt": "Схема работы Event History и детерминированного Replay в Temporal при сбое воркера",
        "body": '''
  <rect x="42" y="102" width="435" height="318" rx="6" class="box-dark"/>
  <text x="259" y="132" text-anchor="middle" class="mono-bold">ИСТОРИЯ СОБЫТИЙ НА СЕРВЕРЕ TEMPORAL</text>
  <rect x="66" y="152" width="386" height="44" rx="4" class="box"/>
  <text x="259" y="179" text-anchor="middle" class="mono-sm">1. WorkflowExecutionStarted (ord-s8)</text>
  <rect x="66" y="204" width="386" height="44" rx="4" class="box-accent"/>
  <text x="259" y="231" text-anchor="middle" class="mono-blue">2. ActivityCompleted: ReserveInventory = "res-1"</text>
  <rect x="66" y="256" width="386" height="44" rx="4" class="box-accent"/>
  <text x="259" y="283" text-anchor="middle" class="mono-blue">3. ActivityCompleted: ChargePayment = "pay-1"</text>
  <rect x="66" y="308" width="386" height="44" rx="4" class="box-warm"/>
  <text x="259" y="335" text-anchor="middle" class="mono-orange">4. Worker-1 упал (SIGKILL) до Dispatch!</text>
  <text x="259" y="388" text-anchor="middle" class="label">Состояние не потеряно: журнал хранится в Temporal Server.</text>

  <line x1="477" y1="260" x2="528" y2="260" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="533" y="102" width="465" height="318" rx="6" class="box-accent"/>
  <text x="765" y="132" text-anchor="middle" class="mono-blue">REPLAY НА НОВОМ GO-ВОРКЕРЕ (WORKER-2)</text>

  <rect x="558" y="152" width="414" height="54" rx="4" class="box"/>
  <text x="765" y="176" text-anchor="middle" class="mono-sm">runStep("ReserveInventory") → найдено в истории!</text>
  <text x="765" y="194" text-anchor="middle" class="label">Сеть НЕ вызывается, мгновенно возвращается "res-1"</text>

  <rect x="558" y="216" width="414" height="54" rx="4" class="box"/>
  <text x="765" y="240" text-anchor="middle" class="mono-sm">runStep("ChargePayment") → найдено в истории!</text>
  <text x="765" y="258" text-anchor="middle" class="label">Деньги повторно НЕ списываются, результат "pay-1"</text>

  <rect x="558" y="280" width="414" height="58" rx="4" class="box-warm"/>
  <text x="765" y="305" text-anchor="middle" class="mono-orange">runStep("DispatchShipment") → НОВЫЙ ШАГ</text>
  <text x="765" y="324" text-anchor="middle" class="label">Реально запускает активность и пишет событие #5</text>

  <text x="765" y="372" text-anchor="middle" class="mono-bold">Запрещено в Workflow: time.Now(), rand, map-итерация, прямой I/O</text>
  <text x="765" y="394" text-anchor="middle" class="label">Только детерминированный код + workflow.Now / SideEffect.</text>
'''
    },
    {
        "dir": "sources/10. Событийные паттерны, Temporal и финал OrderStream",
        "filename": "orderstream-final-architecture.svg",
        "w": 1040, "h": 460,
        "title": "ПОЛНАЯ АРХИТЕКТУРА ORDERSTREAM (PROJECT/FINAL)",
        "subtitle": "Объединение REST/Idempotency, Hexagonal Aggregate, Durable Saga, Outbox, Commit Log, Inbox, CQRS и SSE",
        "caption": "Финальная сквозная схема OrderStream в project/final/orderstream.go: путь команды записи и путь проекции чтения",
        "alt": "Полная сквозная архитектура проекта OrderStream в project/final",
        "body": '''
  <rect x="42" y="112" width="165" height="205" rx="6" class="box"/>
  <text x="124" y="142" text-anchor="middle" class="mono-bold">HTTP / REST</text>
  <text x="124" y="168" text-anchor="middle" class="mono-sm">POST /v1/orders</text>
  <text x="124" y="188" text-anchor="middle" class="label">Idempotency-Key</text>
  <text x="124" y="208" text-anchor="middle" class="label">TokenBucket + 9457</text>
  <line x1="56" y1="228" x2="192" y2="228" class="line-dash"/>
  <text x="124" y="252" text-anchor="middle" class="mono-sm">GET /v1/orders/{id}</text>
  <text x="124" y="272" text-anchor="middle" class="label">ETag 304 + CQRS</text>
  <text x="124" y="294" text-anchor="middle" class="mono-sm">GET .../events (SSE)</text>

  <line x1="207" y1="175" x2="245" y2="175" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="250" y="102" width="245" height="150" rx="6" class="box-accent"/>
  <text x="372" y="130" text-anchor="middle" class="mono-blue">Write Path + Saga</text>
  <text x="372" y="156" text-anchor="middle" class="mono-bold">OrderAggregate (step05)</text>
  <text x="372" y="178" text-anchor="middle" class="label">RunOrderSaga (step08):</text>
  <text x="372" y="198" text-anchor="middle" class="label">Reserve → Charge → Dispatch</text>
  <text x="372" y="222" text-anchor="middle" class="mono-sm">+ OutboxRecord (атомарно)</text>

  <line x1="495" y1="175" x2="533" y2="175" class="line-blue" marker-end="url(#arrowBlue)"/>

  <rect x="538" y="102" width="220" height="150" rx="6" class="box-dark"/>
  <text x="648" y="130" text-anchor="middle" class="mono-bold">Commit Log (step07)</text>
  <text x="648" y="158" text-anchor="middle" class="label">Relay → PartitionedLog</text>
  <text x="648" y="180" text-anchor="middle" class="mono-sm">AppendIdempotent(pid,seq)</text>
  <text x="648" y="204" text-anchor="middle" class="label">FNV-1a по order_id</text>
  <text x="648" y="224" text-anchor="middle" class="label">CommitOffset("cqrs-cg")</text>

  <line x1="758" y1="175" x2="796" y2="175" class="line-orange" marker-end="url(#arrowOrange)"/>

  <rect x="801" y="102" width="197" height="150" rx="6" class="box-warm"/>
  <text x="899" y="130" text-anchor="middle" class="mono-orange">Inbox + Read View</text>
  <text x="899" y="158" text-anchor="middle" class="label">inboxSeen[EventID]</text>
  <text x="899" y="180" text-anchor="middle" class="mono-sm">readView[id] (CQRS)</text>
  <text x="899" y="204" text-anchor="middle" class="label">RPCEngine.PublishEvent</text>
  <text x="899" y="224" text-anchor="middle" class="label">→ Live SSE клиенту</text>

  <path d="M 899 252 L 899 302 L 207 302" class="line-orange" marker-end="url(#arrowOrange)"/>
  <text x="555" y="292" text-anchor="middle" class="mono-sm">Чтения GET + SSE обслуживаются из проекции без блокировки ядра записи</text>

  <rect x="250" y="340" width="748" height="78" rx="6" class="box"/>
  <text x="624" y="368" text-anchor="middle" class="mono-bold">ВСЕ ШАГИ ПРОВЕРЕНЫ UNDER GO TEST -RACE -COUNT=1 + GO TEST -FUZZ</text>
  <text x="624" y="392" text-anchor="middle" class="label">Следующий рубеж (Том 4): Raft/CAP-консенсус, Circuit Breaker/Chaos, OAuth2/mTLS, Prometheus/OTel и Kubernetes.</text>
'''
    },
]


def main() -> int:
    for item in DIAGRAMS:
        media_dir = os.path.join(ROOT, item["dir"], "media")
        os.makedirs(media_dir, exist_ok=True)
        svg = wrap_svg(item["w"], item["h"], item["title"], item["subtitle"], item["body"])
        ET.fromstring(svg)
        dest = os.path.join(media_dir, item["filename"])
        with open(dest, "w", encoding="utf-8", newline="\n") as fp:
            fp.write(svg)
        size = image_size(dest)
        kb = len(svg.encode("utf-8")) / 1024.0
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
            [f"Техническая SVG-схема Тома 3 ({size[0]}×{size[1]}, {kb:.1f} КБ)"],
        )
        write_credits(credits_path, item["filename"], block)
        load_credits(credits_path)
        print(f"OK   {os.path.relpath(dest, ROOT)} ({kb:.1f} КБ)")
    print(f"\nСгенерировано схем: {len(DIAGRAMS)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
