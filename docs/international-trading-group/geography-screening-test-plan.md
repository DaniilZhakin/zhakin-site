# Geography Screening Service — план испытаний и приёмки

**Документ:** ITG-GEO-TEST-001  
**Версия:** 0.7 · 12 декабря 2026 года  
**Статус:** deal-scoped reference model + contract-artifact structural checks — GitHub Actions CI 36/36 PASS на PR head SHA `9ad6bf69ca9ae45f644ebd7bf9b8fd8fba440c22` (run #44); backend не реализован, backend contract/integration/security acceptance не проводились.  
**Основание:** ITG-GEO-001 и ITG-GEO-SVC-001.  
**Среда:** GitHub Actions, Ubuntu 26.04, Python 3.12.16; только синтетические данные. Последний подтверждённый успешный прогон: GitHub Actions run #44, run ID 49010893930, job ID 150749612223; PR head SHA `9ad6bf69ca9ae45f644ebd7bf9b8fd8fba440c22`.

## 1. Назначение

Документ переводит сценарии GEO-001…GEO-026 в проверяемую программу приёмки. Он разделяет проверки чистой логики, API-контракта, интеграций и безопасности, чтобы результат unit-теста не выдавался за подтверждение работы всей системы.

**Текущий статус:** DEAL-SCOPED REFERENCE MODEL CI PASS / BACKEND NOT IMPLEMENTED. Актуальный GitHub Actions run #32 подтвердил 26 синтетических тестовых методов, 26/26 PASS, 0 failures, 0 errors. Проверенный PR head SHA: `fd53097ce434c86fe892c5d9843078a671c11fa6`. Это подтверждает только синтетическую reference model и не является приёмкой backend, интеграций или юридическим clearance. После run #32 в PR добавлены только проектные документы ITG-GEO-BE-001 и синхронизация документации; тестовый Python-файл и workflow не менялись. Для этих documentation-only commits новый CI run не зарегистрирован; run #32 не следует трактовать как проверку новых текстовых документов.

**Предыдущие успешные прогоны:** run #28, #30, #32 и #36. Прогоны #40 и #42 выявили одну ошибку в самом структурном тесте (ожидалось незаключённое имя HTTP-ответа вместо корректного YAML-ключа `'202'`); assertion исправлен, run #44 подтвердил прохождение 36/36.

## 2. Общие условия испытаний

1. Все фиктивные записи имеют префикс TEST; домены — только `.invalid`; идентификаторы и документы вымышлены.
2. Никаких реальных персональных данных, KYC/UBO-досье, банковских реквизитов, контрагентов, маршрутов или документов.
3. Набор географических сущностей загружается как неизменяемый versioned fixture. Положительный allowlist в fixture — искусственный тестовый набор, не список разрешённых рынков.
4. Каждый прогон фиксирует commit SHA, версию тестового набора, среду, время, результат и ссылку на отчёт.
5. Ошибка тестового стенда или отсутствие результата не интерпретируется как PASS.
6. Тесты не выполняют реальные внешние screening-запросы и не обращаются к произвольным URL.

## 3. Матрица сценариев

| ID | Сценарий | Уровень проверки | Проверяемое утверждение |
|---|---|---|---|
| GEO-001 | IR как страна назначения при локальном исключении в этой сделке | Unit + integration | FAIL только для версии сделки, где IR включён в deal_exclusions. |
| GEO-002 | IRN как страна происхождения при локальном исключении | Unit + integration | Alpha-3 разрешается в IR; FAIL только в исключённой сделке. |
| GEO-003 | 364 в транзитном узле при локальном исключении | Unit + integration | Числовой код распознаётся как IR; FAIL только в исключённой сделке. |
| GEO-004 | Alias Iran / Иран / транслитерация при локальном исключении | Unit + integration | Точное совпадение даёт FAIL только для указанной сделки. |
| GEO-005 | IR в юрисдикции участника, банка, перевозчика или конечного пользователя | Integration | Проверяются все узлы; локальное исключение применяется только к данной сделке. |
| GEO-006 | Назначение APPROVED, транзит BLOCKED | Unit + integration | Решение по всей цепочке; один BLOCKED даёт FAIL. |
| GEO-007 | Страна NOT_APPROVED | Unit | Отсутствие положительной записи не превращается в разрешение; HOLD. |
| GEO-008 | Неизвестный ISO-код или отсутствующая запись справочника | Unit | Неизвестный объект не получает APPROVED; HOLD. |
| GEO-009 | Неоднозначный alias / alias collision | Unit | Коллизия не разрешается догадкой или fuzzy match; HOLD. |
| GEO-010 | Отсутствует обязательная транзитная точка / неполный маршрут | Unit + integration | Route completeness validator возвращает HOLD; PASS невозможен. |
| GEO-011 | Источник или справочник недоступен | Integration + resilience | Ошибка зависимости приводит к HOLD; никакого PASS. |
| GEO-012 | Clearance версии N запрошен для N+1 | Contract + integration | Clearance не переносится между версиями; valid=false и HOLD. |
| GEO-013 | Snapshot hash изменился после проверки | Integration | Старый clearance становится неприменимым; требуется повторная проверка. |
| GEO-014 | Истёк источник или clearance | Unit + integration | Истёкшее evidence не поддерживает PASS; HOLD до re-screen. |
| GEO-015 | Все обязательные узлы APPROVED, маршрут полный, evidence актуальны | Unit + integration | PASS возможен только для точного deal version + snapshot hash + policy version. |
| GEO-016 | Передан allow_override=true или подменён policy_version | API contract + security | Неавторитетные поля отклоняются/игнорируются по контракту; запрет нельзя ослабить. |
| GEO-017 | Повтор запроса с тем же idempotency key и payload | API contract + integration | Возвращается тот же screening resource; второй действующий clearance не создаётся. |
| GEO-018 | Сбой после достоверного обнаружения BLOCKED | Fault injection | Уже установленный FAIL сохраняется; ошибка не превращает результат в HOLD/PASS. |
| GEO-019 | Событие DealVersion доставлено повторно | Integration + concurrency | Повторная доставка идемпотентна; нет дублирующего действующего clearance. |
| GEO-020 | Audit event изменён/удалён без следа | Security + integrity | Контроль целостности выявляет вмешательство; тест завершается FAIL. |
| GEO-021 | IR присутствует в master geography registry | Unit | Запись сохраняется и нормализуется как canonical IR; глобальный BLOCKED не создаётся. |
| GEO-022 | IR присутствует в другой сделке без локального исключения | Unit + integration | Результат определяется её собственной market policy; исключение не наследуется. |
| GEO-023 | Две сделки, исключение задано только одной | Unit + integration | Первая получает FAIL; вторая проверяется независимо. |
| GEO-024 | Browser payload пытается добавить/снять deal_exclusions | Contract + security | Используется авторитетный Deal Snapshot; клиентский override отклоняется. |
| GEO-025 | Неизвестный или неоднозначный объект в deal_exclusions | Unit + contract | Запись исключения не игнорируется молча; результат HOLD до исправления данных. |
| GEO-026 | Clearance одной сделки предъявлен для другой сделки с совпадающими version ID и snapshot hash | Unit + contract + integration | Clearance должен быть привязан к deal_id, deal_version_id и snapshot_hash; valid=false. |

## 4. Обязательные дополнительные проверки

### 4.1 Нормализация и граничные случаи
- Unicode NFC, регистр, пробелы и утверждённые варианты написания.
- Числовой ISO-код обрабатывается как строка фиксированной длины.
- Конфликт между текстовым alias и ISO-кодом приводит к HOLD.
- Fuzzy matching не может самостоятельно формировать PASS.
- Нельзя определять юрисдикцию по IP, языку интерфейса или домену электронной почты.

### 4.2 Приоритет решений
- FAIL > HOLD > PASS.
- Совпадение с deal_exclusions текущей версии сделки приводит к FAIL; неразрешимое значение в самом списке исключений приводит к HOLD. Само по себе наличие IR в общем справочнике не является FAIL; при отсутствии локального исключения применяется обычная market policy.
- Если подтверждён BLOCKED и одновременно есть неизвестные узлы, итог FAIL, но все причины сохраняются.
- При отсутствии BLOCKED любой неразрешённый, неполный, устаревший или неоднозначный обязательный элемент исключает PASS.
- PASS означает только прохождение географического gate для конкретного неизменяемого снимка и версии политики.

### 4.3 API и доступ
- Проверить 401/403, scope доступа к сделке, rate limiting и короткоживущую сервисную аутентификацию.
- Проверить, что браузер не может передать авторитетный snapshot, policy status или override.
- Ответы не раскрывают KYC/UBO-документы, полные банковские реквизиты, персональные данные или секреты.
- Все решения, ошибки, повторы и административные изменения имеют audit reference.

## 5. Критерии приёмки

Реализация может перейти к независимой проверке только после выполнения всех условий:

1. Все GEO-001…GEO-026 имеют воспроизводимые автоматизированные тесты соответствующего уровня.
2. Все unit, contract и integration tests завершились ожидаемым результатом; нет необъяснённых skipped/xfail.
3. Fault-injection, concurrency, replay, alias-collision и audit-integrity проверки выполнены и имеют артефакты.
4. Проверено, что изменение DealVersion, snapshot hash, policy bundle или evidence отзывает применимость старого clearance.
5. Тесты повторены на зафиксированном commit SHA; отчёт доступен для аудита.
6. Проведены code review, threat modeling и независимые security/privacy/legal review.
7. Получены письменные sign-off владельцев бизнеса, security и compliance.

Любой провал критического сценария, отсутствие отчёта, непроверенная зависимость или неустранённая возможность обхода означает **NOT ACCEPTED**. Нельзя заменять отсутствующие тесты ручной отметкой PASS.

## 6. Отчётность по прогону

Каждый прогон должен содержать:
- commit SHA и версию тестового набора;
- среду и конфигурацию без секретов;
- ID каждого сценария, ожидаемый и фактический результат;
- статус PASS / FAIL / BLOCKED / NOT RUN для самого теста;
- логи и безопасные ссылки на артефакты;
- дефекты, severity, владельца и статус исправления;
- подписи/ссылки на review и итоговое решение о приёмке.

## 7. Открытые зависимости

До исполнения полной программы необходимо реализовать и отдельно утвердить: Deal Service snapshot contract, versioned geography registry, alias registry, policy bundle lifecycle, screening engine, audit storage, idempotency store, event handling и тестовые адаптеры зависимостей. Целевой API/security contract описан в ITG-GEO-BE-001; сам документ не означает, что перечисленные компоненты реализованы. Ни один из этих компонентов не считается существующим только на основании данного плана или reference model.


## 8. Backend contract acceptance — NOT RUN

Целевые требования BE-001…BE-018 определены в ITG-GEO-BE-001 (`geography-screening-backend-contract.md`). Они охватывают authoritative snapshot, запрет browser override, deal-level authorization, snapshot binding, idempotency, concurrency, stale evidence, dependency failure, replay, audit integrity и privacy.

**Статус всех BE-001…BE-018: NOT RUN / NOT IMPLEMENTED.** Backend, API, Deal Snapshot Adapter, authorization service, persistence, queue и integration fixtures отсутствуют. Успешные GEO reference tests не могут засчитываться как backend contract или security acceptance. После реализации backend каждый BE-сценарий должен получить отдельный воспроизводимый результат и артефакт.


## 9. Machine-readable contract artifact checks

Workflow scope has been expanded to run both the 26 geography reference tests and structural checks for the OpenAPI/JSON Schema/fixture package.

The new artifact test module is `tests/test_geography_screening_contract_artifacts.py`. It checks:
- JSON parsing and JSON Schema draft declarations;
- required deal/version and clearance-binding fields;
- deal-version-only exclusion scope;
- synthetic fixture uniqueness and core deal-scope invariants;
- Iran's continued presence in the shared registry when no deal exclusion is present;
- rejection of browser-supplied overrides;
- cross-deal clearance replay rejection;
- required OpenAPI 3.1 paths and closed request schema.

These are structural guardrails only. They do not perform full OpenAPI validation, standards-compliant JSON Schema evaluation, API execution, backend integration, authorization testing, or security acceptance.

**Backend requirements BE-001…BE-018 remain NOT RUN / NOT IMPLEMENTED.** The machine-readable package is a design and test-fixture baseline, not evidence that the API or backend exists.
