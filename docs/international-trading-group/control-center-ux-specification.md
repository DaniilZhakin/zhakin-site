# INTERNATIONAL TRADE CONTROL CENTER — интерфейс и функциональная спецификация

**Document ID:** ITG-UX-001  
**Version:** 0.1 · 17 декабря 2026 года  
**Status:** WORKING DESIGN — NOT APPROVED — NOT IMPLEMENTED  
**Related:** ITG-BE-001; ITG-REG-ALIGN-001; ITG-DEAL-INTAKE-001; ITG-DEAL-REPORT-MAP-001; ITG-REPORT-001.

## 1. Назначение и границы

Документ определяет целевой интерфейс внутреннего Trade Control Center (TCC): навигацию, рабочие экраны, ролевые возможности, состояния данных, пользовательские сценарии и критерии приёмки.

TCC — внутренний защищённый инструмент для управления запросами, контрагентами, продуктами, сделками, доказательствами, контрольными решениями и отчётами. Это не публичный каталог предложений, не открытая CRM и не торговая площадка.

**Текущий статус:** интерфейс не реализован; backend, БД, аутентификация, MFA, хранилище доказательств и production API не развёрнуты. Спецификация не разрешает собирать реальные данные или использовать TCC в коммерческой деятельности.

## 2. Принципы интерфейса

1. Одна запись — один canonical ID. Разные модули показывают одни и те же сущности и не создают параллельные реестры.
2. Раздельные статусы: lifecycle, evidence quality, control decision, approval и publication eligibility.
3. Сделка и версия всегда видны. Любое решение, отчёт или финансовая модель показывает Deal ID и Deal Version ID.
4. Неизвестное не маскируется: UNKNOWN / NOT PROVIDED / NOT CHECKED / NOT ASSESSED вместо нуля или ложного отрицания.
5. Fail closed: ошибка интеграции, истёкшее доказательство, недостаток полномочий или конфликт версии блокирует соответствующее действие.
6. Разделение обязанностей: создатель записи не может единолично подтверждать собственную проверку и утверждать критическое решение.
7. Минимизация данных: обзорные экраны не показывают полные персональные, банковские и UBO-данные.
8. Аудируемость: существенное изменение и каждое решение имеют автора, дату, причину и ссылки на доказательства.
9. Mobile-first для чтения, desktop-first для сложной проверки. Ключевые статусы и задачи доступны на телефоне.
10. Без ложной автоматизации: UI не обозначает проверку выполненной без серверного результата и audit event.

## 3. Информационная архитектура

| Раздел | Назначение | Основные сущности |
|---|---|---|
| Overview | Очереди задач, просроченные действия и блокирующие вопросы | Derived views / tasks |
| Trade Requests | Первичные обращения, полнота, назначение, квалификация | TradeRequest |
| Counterparties | Юридические лица, площадки, контакты и область проверки | Counterparty, Site, Contact |
| Product Register | Товарные категории, спецификации и доказательства | Product, ProductSpecification |
| Buyer / Demand | Представления спроса без отдельного master-реестра | TradeRequest, Counterparty, BuyerDemand |
| Supplier / Supply | Представления предложений без отдельного master-реестра | Counterparty, SupplierOffer |
| Deals | Сделки, версии, этапы, ответственные и действия | Deal, DealVersion |
| Deal Economics | Стоимость, валюты, котировки, сценарии | FinancialModel, CostLine, FXRate |
| Control Center | Контрольные ворота, география и профильные решения | GateDecision, DealRestriction |
| Evidence | Метаданные доказательств, сроки и проверка | Evidence |
| Approvals | Очередь независимых решений | Approval |
| Reports | Аналитические отчёты и отдельные заключения | AnalyticalReport, Conclusion |
| Audit | История действий, изменений, чтения и экспорта | AuditEvent |
| Administration | Пользователи, роли, разрешения и справочники | User, Role, Permission |

Buyer / Demand и Supplier / Supply — фильтрованные представления канонических записей, а не отдельные источники данных. Скрытие пункта меню не заменяет серверную авторизацию.

## 4. Overview

### Верхняя панель
- Название INTERNATIONAL TRADE CONTROL CENTER.
- Среда DEMO / STAGING / PRODUCTION — только если она подтверждена сервером.
- Пользователь, активная роль, сессия и безопасный выход.
- Уведомления о назначенных задачах и сроках.
- Глобальный поиск только по разрешённым пользователю полям.

### Рабочие показатели
Показывать фактическое количество:
- новых Trade Requests;
- запросов с неполными сведениями;
- сделок на проверке и сделок в HOLD;
- обязательных gates без решения;
- доказательств, ожидающих проверки или истекающих;
- approvals, ожидающих независимого решения;
- отчётов, требующих QA;
- просроченных задач и ближайших контрольных дат.

Для каждого показателя указывать время обновления и активный фильтр. Не показывать выручку, прогнозы или «успешность сделок» без утверждённой методики и валидированных данных. Очереди фильтруются по ответственному, стадии, возрасту, следующему действию и сроку.

## 5. Trade Requests

Список содержит Request ID, дату и источник, направление BUY_REQUEST / SELL_OFFER / PARTNERSHIP / OTHER, заявителя и роль, товар, количество и единицу, географию при наличии данных, completeness status, lifecycle status, ответственного, срок и связанный Deal ID.

Карточка запроса:
1. исходная запись и Overview;
2. заявитель и заявленная роль;
3. товар и коммерческие условия;
4. посредническая цепочка;
5. completeness checklist;
6. Evidence references;
7. Activity log;
8. Qualification decision.

Действия: назначить ответственного; запросить недостающие неконфиденциальные сведения; выполнить разрешённый переход lifecycle; принять решение о квалификации; создать связанный Deal только после выполнения правил конвертации. Исходный запрос после конвертации не переписывается; исправления фиксируются отдельными событиями.

## 6. Counterparty Register

Список отображает legal name, jurisdiction, entity type, declared roles, onboarding status, evidence status, scope of approval, reviewer, expiry и дату обновления.

Карточка включает:
- основные регистрационные сведения;
- юридические площадки / Sites;
- деловые контакты и заявленные полномочия;
- ownership links и UBO review reference без раскрытия чувствительных значений в общем обзоре;
- capabilities и подтверждения;
- evidence register;
- связанные Requests и Deals;
- scoped decisions и restrictions;
- audit history.

Статусы идентификации, возможностей, комплаенса и разрешения к конкретной сделке показываются раздельно. APPROVED_FOR_DEFINED_SCOPE не означает универсальное одобрение контрагента.

## 7. Product Register

Карточка продукта включает category, commercial name, variant, specification version, измеримые атрибуты, unit of measure, tolerance, HS/CN code и его статус, origin reference, packaging, storage, standards и evidence.

Отдельно отображаются record status, evidence status и publication status. Категория товара без подтверждённой спецификации не является предложением. Активная запись продукта не подтверждает наличие товара или возможность поставки.

## 8. Deal Workspace — центральный экран

### Постоянная шапка
На каждом экране сделки показывать Deal ID и Deal Version ID, lifecycle status, Deal Owner, стороны с учётом разрешений, товар и спецификацию, количество и единицу, origin → destination, дату версии, общий control outcome и ближайшее действие.

Сводный статус не скрывает отдельные gate decisions. При обязательном HOLD или FAIL нельзя показывать «готово к исполнению».

### Вкладки рабочего пространства

| Вкладка | Содержание | Основные действия |
|---|---|---|
| Summary | Стороны, товар, маршрут, коммерческие условия, открытые вопросы | Просмотр, назначение задачи |
| Parties | Buyer, seller, agents, brokers, representatives | Привязка проверенных Counterparty IDs |
| Product & Supply | Specification, origin, availability, quality, quantity | Новая версия спецификации |
| Route & Services | Origin, destination, transit, carriers, terminals, insurer | Изменение маршрута с версионированием |
| Economics | Price basis, costs, FX, funding, scenarios | Новая модель и сравнение |
| Evidence | Evidence IDs, classification, status, validity, reviewer | Передача на проверку |
| Gates | A–H, статус, владелец, основания, условия, expiry | Назначение reviewer и решение |
| Restrictions | Deal/version-scoped geography and service restrictions | Создание и пересмотр с обоснованием |
| Approvals | Решения, полномочия, условия и срок действия | Независимое утверждение / отказ |
| Reports | ITG-REPORT-001 и отдельное заключение | Черновик, QA, выпуск версии |
| Timeline | Неизменяемая последовательность событий | Фильтр событий и audit detail |

### Смена версии
Create new version требует причины изменения, перечня изменённых полей и подтверждения пользователя. Сервер создаёт новую версию, snapshot и audit event, а также перечень gates, evidence и approvals для повторной оценки. UI предупреждает, что старые решения не переносятся автоматически. Исторический DealVersion не редактируется на месте.

## 9. Evidence Workbench

Таблица содержит Evidence ID, предмет, связанную сущность, Deal ID / Deal Version ID, тип и источник, received date / valid until, access classification, status, reviewer, integrity/hash indicator и связи superseded-by / supersedes.

Операции: создать метаданные; инициировать защищённую загрузку в одобренное хранилище; назначить проверяющего; записать область и результат проверки; пометить истёкшим или заменённым; открыть документ только после серверной проверки прав.

Файл не открывается по постоянной публичной ссылке. Signed URL, если реализован, короткоживущий. Audit не содержит содержимое документа или секреты.

## 10. Gate & Approval Workbench

Для каждого gate A–H отображаются предмет проверки, применимая Deal Version, статус NOT ASSESSED / PASS / HOLD / FAIL, reviewer, Evidence IDs и актуальность, основание, условия, дата решения, expiry и policy version.

Approval дополнительно проверяет полномочия approver, конфликт интересов, разделение обязанностей, обязательные gate decisions и соответствие точной версии сделки.

NOT ASSESSED не считается PASS. Критический FAIL не компенсируется баллами. HOLD нельзя обойти кнопкой override коммерческого пользователя. Интерфейс не изобретает исключения из требований права или утверждённой политики.

## 11. Reports & Conclusion

Экран показывает Report ID, Deal ID, Deal Version ID, версию ITG-REPORT-001, статус DRAFT / IN_REVIEW / QA_FAILED / READY_FOR_ISSUE / ISSUED / SUPERSEDED, полноту Evidence Register, открытые gates, дату среза данных, автора, reviewer и QA owner.

Основной аналитический отчёт и отдельное заключение ZHAKIN TEAM — самостоятельные deliverables, связанные общими Report ID / Deal Version ID. Выпуск отчёта не является одобрением сделки и не заменяет Gate H Approval.

## 12. Ролевая матрица

Матрица проектная; до запуска требуются конкретные владельцы и утверждённое делегирование.

| Роль | Просмотр | Создание / редактирование | Проверка / решение | Утверждение |
|---|---|---|---|---|
| ITG_ADMIN | Конфигурация и разрешённые записи | Пользователи, роли, справочники | Не утверждает собственную сделку автоматически | Нет автоматического права |
| DEAL_OWNER | Назначенные Requests / Deals | Intake, коммерческие поля, задачи | Не подтверждает независимые проверки | Не утверждает собственную сделку |
| COUNTERPARTY_REVIEWER | Разрешённые Counterparty dossiers | Identity / authority metadata | Counterparty review | Нет |
| PRODUCT_REVIEWER | Product / specification | Product evidence metadata | Product / supply gate | Нет |
| COMPLIANCE_REVIEWER | Разрешённый scope сделки | Compliance review records | Gate D / scoped restrictions | В пределах мандата |
| LEGAL_REVIEWER | Договорная структура | Legal review and conditions | Legal findings | В пределах делегирования |
| FINANCE_REVIEWER | Разрешённые economics / payment fields | Financial model inputs | Financial / banking review | В пределах делегирования |
| APPROVER | Разрешённый decision pack | Decision record | Независимая оценка | Только в пределах письменных полномочий |
| AUDITOR | Разрешённый audit scope | Нет | Нет | Нет |
| PUBLIC | Только публичные страницы | Нет | Нет | Нет |

Сервер проверяет права на каждом запросе, включая чтение, поиск, экспорт и скачивание. UI-фильтры не являются механизмом безопасности.

## 13. Состояния интерфейса и ошибки

Для каждого модуля обязательны loading, empty state, access denied, session expired, validation error, stale version / concurrency conflict, integration unavailable, evidence expired / superseded, action pending / confirmed и server error с correlation ID.

Нельзя показывать оптимистический PASS до подтверждения сервером. 401 — аутентификация/сессия; 403 — отказ в доступе; 404 — отсутствие или недоступность объекта без утечки закрытых записей; 409 — конфликт версии; 422 — ошибка бизнес-валидации; 429 — ограничение частоты. Сбой compliance integration переводит зависимую проверку в HOLD.

## 14. Поиск, фильтры и экспорт

Поиск ограничен разрешёнными полями и объектами. Фильтры: record type, lifecycle, owner/reviewer, Request/Deal/Version ID, product category, HS status, origin/destination/transit, gate/evidence status, expiry, next action, due date и created/updated range.

Экспорт — отдельное разрешение. Каждый экспорт регистрируется в AuditEvent, ограничивается выбранным scope и не включает скрытые персональные или банковские поля по умолчанию.

## 15. Адаптивность и доступность

- Desktop: таблицы с фильтрами и detail workspace с вкладками.
- Tablet: сворачиваемая навигация, горизонтальная прокрутка или карточное представление.
- Mobile: одна колонка, крупные touch targets, статусы в начале карточки, действия не зависят от hover.
- Статус не обозначается только цветом; всегда есть текстовая метка.
- Контраст интерактивных элементов и текста — WCAG 2.2 AA.
- Полная клавиатурная навигация, видимый focus, labels, заголовки и сообщения об ошибках.
- Масштабирование текста без потери ключевых функций.

## 16. Приёмочные сценарии synthetic-data prototype

1. DEMO banner виден на всех экранах; все сущности синтетические и имеют TEST-префикс / домены .invalid.
2. Request ID, Deal ID и Deal Version ID различаются и связаны.
3. Buyer / Demand и Supplier / Supply используют один Counterparty ID без дубликатов.
4. Lifecycle, evidence, gate, approval и publication statuses визуально разделены.
5. Deal workspace явно фиксирует версию.
6. Изменение существенного поля создаёт новую версию и требует переоценки старых approvals.
7. NOT ASSESSED, HOLD, FAIL и истёкшее доказательство блокируют отображение готовности.
8. Пользователь без полномочий не получает объект через прямой URL/API.
9. Невозможны self-approval и обход обязательных gates.
10. Экспорт и доступ к доказательству оставляют audit events.
11. Недоступность screening adapter приводит к HOLD.
12. Mobile, keyboard и text scaling проверены на основных сценариях.
13. Публичная часть сайта не содержит ссылку на несуществующий production login.
14. Тестовый набор не содержит реальных персональных, банковских или конфиденциальных данных.

## 17. Последовательность реализации

**Phase 0 — Governance:** назначить data owner, владельцев процессов, роли, юридическую модель, data residency, retention, threat model и provider decision.

**Phase 1 — UX prototype:** изолированный интерактивный прототип на синтетических данных, без реального API, файлов и production credentials.

**Phase 2 — API & schema:** утвердить canonical schema, OpenAPI, error model, pagination, concurrency, audit и contract tests.

**Phase 3 — Protected staging:** identity/MFA, RBAC, object-level authorization, database, private evidence storage, audit и резервное восстановление.

**Phase 4 — Security validation:** negative authorization, penetration testing, privacy review, file scanning, concurrency, backup/restore, incident response и независимая проверка.

**Phase 5 — Controlled pilot:** после письменного go-live approval и назначения ответственных; ограниченный набор пользователей и данных.

**Phase 6 — Production:** после подтверждённой приёмки всех контрольных требований.

## 18. Решения, требующие утверждения владельца проекта

До прототипа и production необходимо определить владельца данных и оператора обработки; владельцев ролей и полномочий; размещение БД и документов; юрисдикции хранения и передачи; сроки хранения и удаления; интеграции и источники; бюджет и эксплуатационную ответственность; уполномоченных лиц по выпуску отчётов; юридическую и коммерческую роль соответствующего юрлица.

**Итог:** спецификация задаёт целевую структуру TCC. Она не подтверждает, что система разработана, защищена, введена в эксплуатацию или готова принимать реальные сделки.
