# ITG-GEO-TEST-REPORT-001 — отчёт синтетического прогона

**Дата:** 12 декабря 2026 года  
**Статус:** DEAL-SCOPED REVISION — GitHub Actions run #23 SUCCESS, 25/25; previous global-IR-block model superseded.  
**Репозиторий:** DaniilZhakin/zhakin-site  
**Базовый успешный прогон:** feature/trade-control-center-prototype / Draft PR #226. Исправленная модель — Draft PR #228.  
**Проверенный PR merge commit:** 447c99be0f5f545718f7b0f770155dcdef85f5e4  
**PR head SHA:** 13c64a702ffce3cd45ba6fd2d5c431645ceca8c5  
**Workflow run:** 49005327482 · run #23  
**Job:** Synthetic geography screening tests · job ID 150731439843  
**Тестовый файл:** tests/test_geography_screening_reference.py  
**Среда CI:** GitHub-hosted Ubuntu 26.04 · Python 3.12.16

## 1. Результат

GitHub Actions завершил workflow со статусом SUCCESS. Выполнено 25 тестовых методов; 25 завершились успешно, 0 failures, 0 errors. Шаг Run synthetic reference tests завершился success; вывод: `Ran 25 tests ... OK`.

| Группа | Проверки | Результат |
|---|---|---|
| Географическая нормализация и локальное исключение | GEO-001…GEO-005, GEO-021…GEO-025 | 10/10 PASS |
| Неопределённость и полнота маршрута | GEO-006…GEO-011 | 6/6 PASS |
| Версии, snapshot и expiry | GEO-012…GEO-014 | 3/3 PASS |
| Положительный контрольный сценарий | GEO-015 | 1/1 PASS |
| Caller payload allowlist | GEO-016 | 1/1 PASS |
| Idempotency key | GEO-017 | 1/1 PASS |
| Сохранение FAIL при сбое зависимости | GEO-018 | 1/1 PASS |
| Повторная доставка события | GEO-019 | 1/1 PASS |
| Целостность audit hash chain | GEO-020 | 1/1 PASS |
## 2. Интерпретация

Синтетическая reference model демонстрирует ожидаемые базовые инварианты: достоверный BLOCKED имеет приоритет над HOLD; неизвестность и неполнота не дают PASS; clearance связан с версией сделки и snapshot hash; caller payload ограничен allowlist полей; повторные ключи/события обрабатываются идемпотентно; изменение audit payload выявляется hash-chain проверкой.

## 3. Границы результата

Успешный CI подтверждает только корректное выполнение синтетической reference model. Он НЕ является приёмкой backend и не подтверждает промышленную готовность:

1. Модель работает в памяти процесса; постоянного хранилища, транзакций и конкурентного доступа нет.
2. Географический справочник и alias set — искусственные TEST fixtures, не официальный ISO-реестр и не санкционный/юридический список.
3. GEO-016 проверяет допустимые поля request payload, но не реальный HTTP/API gateway, аутентификацию или авторизацию.
4. GEO-017 и GEO-019 проверяют логику в памяти, но не distributed idempotency, очереди, retry или race conditions.
5. GEO-020 проверяет hash chain в памяти, но не append-only storage, WORM-хранилище, подпись или независимую проверку журнала.
6. GEO-011 и GEO-018 моделируют отказ зависимости на уровне функции, а не fault injection в распределённой системе.
7. Не выполнены contract, integration, concurrency, penetration, privacy, legal или independent security tests.

**Вывод:** GEO-001…GEO-025 пройдены на уровне синтетической reference model в CI. Статус backend остаётся NOT IMPLEMENTED; полная программа приёмки остаётся OPEN.

## 4. Исправление deal-scoped revision

- Глобальная блокировка IR удалена: IR / IRN / 364 и aliases сохраняются в master geography registry как canonical IR / RESOLVED.
- Исключение хранится в deal_exclusions конкретной immutable deal version; только совпадение в этой сделке даёт FAIL. Другие сделки проходят собственную market policy.
- Первый CI-прогон новой модели (run #10, commit 5992ac17ead9d32af797dc8544ad04703fa723ee) завершился результатом 23/24. Единственный сбой GEO-018 вызван старой фикстурой без deal_exclusions; фикстура исправлена. После дополнительного правила fail-closed для неразрешимых deal_exclusions run #18 выявил пропуск фиксации exclusion_errors в reasons. Исправление внесено в commit 9f6cb8559a95ddf69d7d4183cb7f41098cef8aae. GitHub Actions run #19 завершился SUCCESS: 25 tests, 0 failures, 0 errors; job ID 150724770524. Повторная проверка после обновления документов: run #20 SUCCESS, 25 tests, 0 failures, 0 errors; job ID 150724960194; HEAD a0d0409529acc98f9d761be4c4c03ef841702503.
- В тест test_023 добавлена проверка той же IR географии во второй сделке: без локального исключения она получает HOLD по синтетической market policy, а не FAIL от чужой сделки. Отдельная контрольная сделка с APPROVED тестовыми странами получает PASS.

## 5. Следующий этап

1. Провести независимый code review reference model и согласовать семантику с ITG-GEO-SVC-001.
2. Спроектировать contract tests для Deal Snapshot Adapter и clearance validation.
3. Отдельно определить persistent idempotency, event delivery, audit storage и concurrency tests.
4. После утверждения владельцами сервиса/политики — реализовать минимальный backend prototype в изолированной ветке.
5. Не подключать реальные источники, контрагентские данные или production до отдельного security/privacy/legal approval.


## 6. Последний подтверждённый CI-прогон

Run #23 (`49005327482`) проверил PR merge commit `447c99be0f5f545718f7b0f770155dcdef85f5e4`, включающий head `13c64a702ffce3cd45ba6fd2d5c431645ceca8c5` и base `42a66cbc37843dfec068bc6f6c41761ee2adfcc8`. Job `150731439843` завершился SUCCESS. Логи подтверждают GEO-001…GEO-025: 25 tests, 0 failures, 0 errors. В частности, подтверждены сохранение IR в справочнике, отсутствие наследования локального исключения между сделками, привязка исключения к версии и HOLD при неразрешимом исключении.


## 7. Дополнительная проверка после независимого аудита — GEO-026

12 декабря 2026 года reference model дополнена проверкой запрета повторного использования clearance между разными сделками при совпадающих `deal_version_id`, `snapshot_hash` и `policy_version`. Проверка `deal_id` включена в `validate_clearance()`.

- GitHub Actions run #28: SUCCESS.
- Run ID: 49008406960; job ID: 150741390952.
- Проверенный PR head SHA: `39080f1286adb463e371bd7e45d9093e4d0ca78b`.
- Логи подтверждают: `test_026_clearance_cannot_be_reused_across_deals ... ok`; `Ran 26 tests`; `OK`.
- Результат: 26/26 синтетических тестов, 0 failures, 0 errors.

Этот прогон по-прежнему подтверждает только reference model. Backend и полная программа контрактной/интеграционной приёмки остаются NOT IMPLEMENTED / OPEN.


## 8. Повторный CI после синхронизации полного комплекта документов

- GitHub Actions run #30: SUCCESS.
- Run ID: 49008534015; job ID: 150741811840.
- Проверенный PR head SHA: `55a9df298616f7d4dd7efb9ee60d732fbe17cbb2`.
- Лог подтверждает GEO-026: `test_026_clearance_cannot_be_reused_across_deals ... ok`; `Ran 26 tests`; `OK`.
- Результат: 26/26, 0 failures, 0 errors.

Прогон охватывает актуальный head PR после синхронизации README, спецификации, плана испытаний и отчёта аудита. Backend по-прежнему NOT IMPLEMENTED.


## 9. Расширенная проверка артефактов контракта — 13 декабря 2026 года

Текущий workflow PR #228 расширен: теперь он запускает оба набора файлов по шаблону `test_geography_screening_*.py`.

- GitHub Actions workflow: **Trade Geography Reference Tests**, run #45.
- Run ID: `49010950014`; job ID: `150749803198`.
- Проверенный head SHA: `3253ecf7ee994a048381fb462a70703706e47426`.
- Результат workflow/job: **SUCCESS**.
- Состав набора: 26 методов reference model + 10 структурных проверок контрактных артефактов = **36 тестовых методов**.
- Контрактные проверки охватывают JSON Schema, обязательные поля deal/version binding, локальную область исключения, synthetic fixtures, запрет browser override и наличие основных OpenAPI endpoints.

Граница результата: 10 дополнительных проверок подтверждают структуру и согласованность черновых файлов OpenAPI/JSON Schema/fixtures, но не являются полной валидацией спецификаций внешними валидаторами и не заменяют API/backend integration tests.

**Итог:** текущий CI PR #228 успешно проверяет 36 тестовых методов. Backend остаётся NOT IMPLEMENTED; contract runtime, integration, security, privacy и legal acceptance остаются OPEN.
