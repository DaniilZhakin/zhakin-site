# ITG-GEO-AUDIT-001 — независимая сверка контракта и reference model

**Дата:** 12 декабря 2026 года  
**Версия:** 0.1  
**Область:** INTERNATIONAL TRADING GROUP / Trade Control Center  
**Ветка:** `feature/trade-deal-scoped-geo-exclusion`  
**Статус:** аудит спецификации, синтетической reference model, плана испытаний и HTML-прототипа; backend не реализован.

## 1. Резюме

Проведена сверка четырёх артефактов: ITG-GEO-SVC-001, ITG-GEO-TEST-001, `tests/test_geography_screening_reference.py` и `prototypes/trade-control-center/index.html`.

Обнаружен один существенный дефект reference model: `validate_clearance()` проверяла совпадение `deal_version_id`, `snapshot_hash` и `policy_version`, но не проверяла `deal_id`. При совпадающих version ID и hash результат PASS одной сделки мог ошибочно считаться применимым к другой сделке. Это нарушало принцип привязки решения к полной идентичности сделки.

Дефект исправлен в reference model: теперь проверяется также `result.deal_id == snapshot.deal_id`. Добавлен регрессионный сценарий GEO-026. Спецификация и план испытаний синхронизированы.

## 2. Результаты проверки

| Область | Результат | Комментарий |
|---|---|---|
| Deal-scoped exclusion | CONSISTENT | Локальное исключение применяется только к конкретной immutable deal version; общий справочник IR не блокируется. |
| Decision priority | CONSISTENT | FAIL > HOLD > PASS; неизвестность и неполнота не дают PASS. |
| Version binding | PARTIALLY FIXED | Проверка clearance теперь включает deal_id, deal_version_id, snapshot_hash и policy_version. Backend-контракт должен enforce-ить это на сервере. |
| API trust boundary | SPECIFIED / NOT IMPLEMENTED | Спецификация запрещает доверять browser payload; реального API gateway и Deal Snapshot Adapter пока нет. |
| Idempotency and audit | REFERENCE ONLY | Проверены только in-memory модели; persistent storage, concurrency и distributed replay не реализованы. |
| UI prototype | CONSISTENT / DEMO ONLY | Нет аутентификации, реальных данных, API и функций проведения сделок; ограничения явно показаны в интерфейсе. |

## 3. Исправление GEO-026

**Сценарий:** clearance первой сделки предъявлен для другой сделки, у которой случайно совпадают `deal_version_id`, `snapshot_hash` и `policy_version`.

**Ожидаемый результат:** `valid=false`, поскольку clearance связан не только с версией и содержимым снимка, но и с `deal_id`.

**Изменения:**
1. В `validate_clearance()` добавлена обязательная проверка `deal_id`.
2. В reference test suite добавлен `test_026_clearance_cannot_be_reused_across_deals`.
3. В ITG-GEO-SVC-001 добавлен сценарий GEO-026.
4. В ITG-GEO-TEST-001 добавлен сценарий GEO-026 и требование к контрактным/интеграционным испытаниям.
5. README обновлён: тестовый набор содержит 26 синтетических unit-сценариев.

## 4. Проверка интерфейса

HTML-прототип не подключён к сервису и корректно обозначен как DEMO ENVIRONMENT. Показатели не имитируют реальные данные; реестр сделок показывает отсутствие подключения; статусы модулей — «Планируется». В футере запрещено использование прототипа для конфиденциальных данных и production до отдельной реализации backend, MFA/RBAC, аудита и review.

На данном этапе UI не должен получать полномочия принимать или переопределять географическое решение. Источник статуса — только серверный screening resource для конкретной версии сделки.

## 5. Открытые технические зависимости

Следующие пункты остаются вне текущего результата и не должны считаться выполненными:

- авторитетный Deal Snapshot API и проверка принадлежности deal/version;
- серверное хранилище versioned geography registry, alias registry и policy bundles;
- API gateway, service authentication, RBAC и deal-level authorization;
- транзакционная idempotency и защита от race conditions;
- append-only audit storage и независимая проверка целостности;
- событийная повторная проверка при изменении сделки, политики и evidence;
- контрактные, интеграционные, fault-injection, concurrency, penetration, privacy и legal review.

## 6. Итоговый статус

- Reference model: исправление GEO-026 внесено; GitHub Actions run #30 завершился SUCCESS — 26 tests, 0 failures, 0 errors; проверенный PR head SHA 55a9df298616f7d4dd7efb9ee60d732fbe17cbb2.
- Документация: синхронизирована до GEO-026.
- UI: только демонстрационный прототип.
- Backend: NOT IMPLEMENTED.
- Production readiness: NOT ACCEPTED / NOT AUTHORIZED.

Успешный CI reference model не заменяет API contract tests, интеграционные испытания или юридическое/compliance решение по конкретной сделке.
