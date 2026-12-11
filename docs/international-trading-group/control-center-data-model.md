# International Trade Control Center — логическая модель данных

**Версия:** 0.1 · 11 декабря 2026 года  
**Статус:** концептуальная схема; физическая БД и миграции не созданы.

## 1. Правила

Каждая запись получает UUID, timestamps, автора и версию. Факты отделяются от оценок и решений. Подтверждённые сведения всегда ссылаются на Evidence. Сделки и решения версионируются; история не перезаписывается. Реальные KYC-данные и банковские документы не включаются в Git или тестовые наборы.

## 2. Основные сущности

| Сущность | Основные атрибуты | Связи |
|---|---|---|
| Counterparty | id, legal_name, jurisdiction, entity_type, lifecycle_status | UBO, contacts, evidence, deals |
| BeneficialOwner | id, counterparty_id, control_basis, verification_status | Counterparty, Evidence |
| Contact | id, counterparty_id, business_role, authority_status | Counterparty, Evidence |
| Product | id, description, HS_status, origin_status, specification_ref | Deal, Evidence |
| SupplierOffer | id, supplier_id, product_id, quantity_basis, price, currency, validity | Deal, Evidence |
| BuyerDemand | id, buyer_id, product_id, quantity, delivery_window, demand_level | Deal, Evidence |
| Deal | id, deal_code, owner_id, current_version, lifecycle_status | DealVersion |
| DealVersion | id, deal_id, version_no, parties, product, route, commercial_terms | Deal, Gates, Models |
| Route | id, origin, destination, transit_points, mode, version | DealVersion, providers |
| Evidence | id, type, source, received_at, verified_at, valid_until, classification, storage_ref | Domain records |
| GateDecision | id, deal_version_id, gate_type, status, reviewer, decision_at, valid_until | Evidence, AuditEvent |
| FinancialModel | id, deal_version_id, model_version, model_type, base_currency, status | Costs, FX, Scenarios |
| CostLine / FXRate | amount, currency, unit_basis / pair, rate, source, observed_at | FinancialModel |
| Shipment / Milestone | deal_version, reference, planned/actual dates, status | Evidence |
| Approval | id, deal_version_id, decision, approver, conditions | GateDecision, AuditEvent |
| AuditEvent | actor, action, entity, before/after hash, timestamp | Domain records |

Регистрационные идентификаторы, налоговые номера, банковские счета и исходные документы хранятся как защищённые значения/ссылки в отдельном vault или документном хранилище, а не в открытых полях общего реестра.

## 3. Evidence registry

Каждое доказательство включает тип, источник и способ получения, дату получения, срок актуальности, связанную сущность и версию, класс доступа, контроль целостности, защищённую ссылку, проверяющего и результат. Статусы: RECEIVED, PENDING_REVIEW, VERIFIED, REJECTED, EXPIRED, SUPERSEDED.

VERIFIED подтверждает проверку документа в конкретном контексте, но не гарантирует истинность всех содержащихся в нём утверждений.

## 4. Версионирование сделки

Deal — постоянный идентификатор процесса; DealVersion — неизменяемый снимок существенных условий. Новая версия создаётся при изменении сторон, UBO, полномочий, товара, HS-классификации, происхождения, конечного использования, количества, цены, валюты, сроков, Incoterms® 2020/named place, маршрута, перевозчика, страховщика, банка, плательщика, получателя или договорной роли.

Все GateDecision и Approval привязаны к DealVersion. Решение по версии N не переносится автоматически на версию N+1.

## 5. Контроль целостности

- DealVersion ссылается только на существующие сущности.
- GateDecision обязательно привязан к версии сделки.
- Approval невозможен при обязательном HOLD, FAIL, EXPIRED или незапущенном gate.
- Финансовая конвертация требует курса, источника и даты.
- Shipment создаётся только после требуемого утверждения.
- Старые решения сохраняются в аудите, но отмечаются как неприменимые к новой версии.

## 6. Тестовые данные и открытые вопросы

Использовать только синтетические сущности с явным префиксом TEST и доменами .invalid. Не использовать реальные названия организаций, контакты, регистрационные номера, документы или банковские реквизиты.

До физической схемы утвердить мастер-источник контрагентов, дедупликацию, классификацию данных, справочники стран/валют/товаров, сроки хранения, удаление, интеграции и формат аудитного экспорта.
