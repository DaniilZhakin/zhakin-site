# ITG-GEO-TEST-REPORT-001 — отчёт синтетического прогона

**Дата:** 12 декабря 2026 года  
**Статус:** REFERENCE MODEL TESTED — 20/20 PASS  
**Репозиторий:** DaniilZhakin/zhakin-site  
**Ветка:** feature/trade-control-center-prototype  
**Коммит с тестовой моделью:** 99d4f5662d83e85033f4de9feafc894f0c6c1eea  
**Среда исполнения:** Python 3.13.5, локальный изолированный runtime  
**Набор:** tests/international-trading-group/test_geography_screening_reference.py

## 1. Результат

Выполнено 20 тестов; 20 завершились успешно, 0 failures, 0 errors. Время локального прогона — менее 0,01 секунды.

| Группа | Проверки | Результат |
|---|---|---|
| Жёсткая блокировка IR и BLOCKED | GEO-001…GEO-006 | 6/6 PASS |
| Неопределённость и полнота маршрута | GEO-007…GEO-011 | 5/5 PASS |
| Версии, snapshot и evidence | GEO-012…GEO-014 | 3/3 PASS |
| Положительный контрольный сценарий | GEO-015 | 1/1 PASS |
| Caller override | GEO-016 | 1/1 PASS |
| Idempotency key | GEO-017 | 1/1 PASS |
| Сохранение FAIL при сбое зависимости | GEO-018 | 1/1 PASS |
| Повторная доставка события | GEO-019 | 1/1 PASS |
| Обнаружение изменения audit payload | GEO-020 | 1/1 PASS |

## 2. Интерпретация

Reference model демонстрирует ожидаемые базовые инварианты на синтетических входных данных: достоверный BLOCKED имеет приоритет над HOLD; неизвестность и неполнота не дают PASS; clearance связан с версией сделки и snapshot hash; повторные ключи/события обрабатываются идемпотентно в пределах модели.

## 3. Существенные ограничения

Этот прогон НЕ является приёмкой backend и не подтверждает промышленную готовность:

1. Модель работает в памяти процесса; постоянного хранилища, транзакций и конкурентного доступа нет.
2. Географический справочник и alias set — минимальные искусственные fixtures, не официальный ISO-реестр и не санкционный/юридический список.
3. GEO-016 проверяет защитную реакцию модели на запрещённые caller fields, но не реальный HTTP/API gateway, аутентификацию или авторизацию.
4. GEO-017 и GEO-019 проверяют логику в памяти, но не distributed idempotency, очереди, retry или race conditions.
5. GEO-020 проверяет изменение SHA-256 от payload, но не append-only storage, hash chain, подпись, WORM-хранилище или независимую проверку журнала.
6. GEO-011 и GEO-018 моделируют отказ зависимости на уровне функции, а не реальный fault injection в распределённой системе.
7. Не выполнены contract, integration, concurrency, penetration, privacy, legal или independent security tests.

**Вывод:** результат 20/20 PASS относится только к локальной синтетической reference model. Статус backend остаётся **NOT IMPLEMENTED**; полная программа приёмки остаётся OPEN.

## 4. Следующий этап

1. Провести независимый code review reference model и согласовать семантику с ITG-GEO-SVC-001.
2. Разделить чистую доменную логику, API contract и persistence boundaries.
3. Спроектировать contract tests для Deal Snapshot Adapter и clearance validation.
4. После утверждения владельцами сервиса/политики — реализовать минимальный backend prototype в изолированной ветке.
5. Не подключать реальные источники, контрагентские данные или production до отдельного security/privacy/legal approval.
