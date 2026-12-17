# INTERNATIONAL TRADING GROUP — рабочий контур

**Статус:** проектируемая операционная документация формируемого коммерческого направления ZHAKIN TEAM.  
**Версия:** 0.5 · 17 декабря 2026 года  
**Назначение:** единая рабочая основа для команды; не заменяет юридическое заключение, договор, банковское подтверждение или разрешение регулятора.

## Состав комплекта

1. [Trading Strategy](trading-strategy.md) — позиционирование, товарная и географическая стратегия, этапы запуска.
2. [Supplier Register](supplier-register.md) — структура реестра поставщиков и доказательная база.
3. [Buyer Verification](buyer-verification.md) — проверка покупателя, полномочий, бенефициаров и реальности спроса.
4. [Buyer Register](buyer-register.md) — структура защищённого реестра покупателей и уровни подтверждения спроса.
5. [Deal Intake Template](deal-intake-template.md) — единая карточка первичного запроса и решение о допуске к проработке.
6. [Deal Economics](deal-economics.md) — экономика сделки, формирование цены, сценарии и критерии go/no-go.
7. [Trade Compliance](trade-compliance.md) — санкции, экспортный контроль, AML/KYC, товарные и транспортные ограничения.
8. [Deal Control Workflow](deal-control-workflow.md) — жизненный цикл сделки, контрольные ворота, роли, журнал решений и порядок закрытия.
9. [Supplier Intelligence Database](supplier-intelligence-database.md) — модель данных, доказательная база и статусы проверки поставщиков.
10. [Financial Deal Calculator](financial-deal-calculator.md) — функциональная спецификация расчёта маржи, денежных потоков, валютных рисков и сценариев.

## INTERNATIONAL TRADE CONTROL CENTER — проектирование

Следующий архитектурный пакет описывает целевую систему управления торговыми операциями. Это проектная документация, а не работающий продукт:

11. [Control Center Architecture](control-center-architecture.md) — модули, сквозной процесс, системные границы и принципы.
12. [Control Center Data Model](control-center-data-model.md) — логические сущности, доказательства и версионирование.
13. [Control Center Security & Access](control-center-security-access.md) — классификация данных, роли, технические контроли и go-live gates.
14. [Control Center MVP & Acceptance](control-center-mvp-acceptance.md) — состав MVP, исключения, этапы и критерии приёмки.
15. [Control Center Dashboard UI](control-center-dashboard-ui.md) — интерфейс внутренней панели, фирменная карточка, десять контрольных блоков и критерии адаптации.
16. [Geography Allowlist Policy](geography-allowlist-policy.md) — географическая политика, локальные исключения конкретной сделки, проверка транзита и fail-closed правила.
17. [Geography Screening Service Spec](geography-screening-service-spec.md) — серверный API-контракт, нормализация геоданных, version binding, аудит и тестовая матрица GEO-001…GEO-026.
18. [Geography Screening Test Plan](geography-screening-test-plan.md) — уровни испытаний, критерии приёмки и проверка всех GEO-001…GEO-026.
19. [Geography Screening Reference Tests](../../tests/test_geography_screening_reference.py) — исполняемая синтетическая модель и 26 unit-сценариев; не production-код.
20. [Geography Screening Contract Audit](geography-screening-contract-audit-001.md) — сверка спецификации, reference model, тест-плана и UI.
21. [Geography Screening Backend Contract](geography-screening-backend-contract.md) — целевой контракт Deal Snapshot Adapter, API, авторизации, clearance binding, idempotency и аудита; backend не реализован.
22. [OpenAPI 3.1](openapi/geography-screening.openapi.yaml) — машинно-читаемый черновик внутреннего API.
23. [Deal Snapshot JSON Schema](schemas/deal-snapshot.schema.json) — схема неизменяемой версии сделки и локальных исключений.
24. [Clearance Binding JSON Schema](schemas/clearance-binding.schema.json) — схема привязки решения к сделке, версии, политике и доказательствам.
25. [Synthetic Contract Fixtures](fixtures/geography-screening-contract-fixtures.json) — синтетические сценарии для будущих contract tests.
26. [Contract Artifact Tests](../../tests/test_geography_screening_contract_artifacts.py) — структурные проверки JSON/OpenAPI артефактов; не заменяют полноценную валидацию или backend tests.
27. [Register Lifecycle Alignment](register-lifecycle-alignment.md) — единая модель Product, Counterparty и Trade Request registers, DealVersion и deal-scoped controls.
28. [Protected Registers Backend Architecture](protected-registers-backend-architecture.md) — проектная архитектура защищённого backend, доступа, доказательств и аудита; не развёрнута.
29. [ITG Registers OpenAPI 3.1](openapi/itg-registers.openapi.yaml) — черновой контракт реестров; не является действующим API.
30. [PDF Analytical Report & ZHAKIN TEAM Conclusion Standard](pdf-analytical-report-standard.md) — обязательные разделы отчёта, доказательные статусы, readiness gates, риски, контроль качества и ограничения.
31. [Print-ready PDF report template](templates/itg-analytical-report-template.html) — пустой фирменный HTML-шаблон A4 для заполнения и сохранения в PDF; содержит основной отчёт и отдельное заключение ZHAKIN TEAM.

## Контрольные правила

- Направление находится в стадии формирования; не заявлять о действующей торговой инфраструктуре, заключённых контрактах или гарантированных поставках без подтверждающих документов.
- Каждый потенциальный рынок, запрос и объём рассматриваются после проверки конечного покупателя, полномочий, спроса и правовой допустимости.
- Ни одна сделка не переходит к обязательствам, авансам, бронированию транспорта или отгрузке до документированной проверки контрагентов, товара, маршрута, банков, страховщиков и применимых правовых режимов.
- Не использовать посреднические цепочки с нераскрытыми участниками, номинальными получателями, неясным конечным пользователем или непрозрачным платежом.
- Не смешивать коммерческую деятельность ZHAKIN TEAM с деятельностью БФ «УСЕРДИЕ».
- Любой вывод о санкционной допустимости должен быть подтверждён профильным юристом/комплаенс-специалистом по конкретным юрисдикциям и сторонам сделки.
- Географические ограничения и решения фиксируются применительно к конкретной сделке; отдельное ограничение не становится глобальным запретом для страны или справочника ITG.

## Конфиденциальность и репозиторий

В Git-репозитории допускаются только пустые шаблоны, инструкции и обезличенные контрольные стандарты. Заполненные карточки сделок, KYC/UBO-досье, финансовые документы, банковская переписка, персональные данные и результаты скрининга конкретных контрагентов должны храниться в отдельной защищённой системе с разграничением доступа и журналом действий. Не отправлять конфиденциальные документы через публичную страницу.
