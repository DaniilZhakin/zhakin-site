# INTERNATIONAL TRADING GROUP — рабочий контур

**Статус:** проектируемая операционная документация формируемого коммерческого направления ZHAKIN TEAM.  
**Версия:** 0.9 · 19 декабря 2026 года  
**Назначение:** единая рабочая основа для команды; не заменяет юридическое заключение, договор, банковское подтверждение или разрешение регулятора.

## Состав комплекта

1. [Trading Strategy](trading-strategy.md) — позиционирование, товарная и географическая стратегия, этапы запуска.
2. [Supplier Register](supplier-register.md) — структура реестра поставщиков и доказательная база.
3. [Buyer Verification](buyer-verification.md) — проверка покупателя, полномочий, бенефициаров и реальности спроса.
4. [Buyer Register](buyer-register.md) — структура защищённого реестра покупателей и уровни подтверждения спроса.
5. [Deal Intake Template](deal-intake-template.md) — структурированная карточка первичного запроса v0.2, Request ID, статусы, Evidence Register, Gates A–H и правила конвертации в Deal.
6. [Deal Economics](deal-economics.md) — экономика сделки, формирование цены, сценарии и критерии go/no-go.
7. [Trade Compliance](trade-compliance.md) — санкции, экспортный контроль, AML/KYC, товарные и транспортные ограничения.
8. [Deal Control Workflow](deal-control-workflow.md) — жизненный цикл сделки, контрольные ворота, роли, журнал решений и порядок закрытия.
9. [Supplier Intelligence Database](supplier-intelligence-database.md) — модель данных, доказательная база и статусы проверки поставщиков.
10. [Financial Deal Calculator](financial-deal-calculator.md) — функциональная спецификация расчёта маржи, денежных потоков, валютных рисков и сценариев.

## INTERNATIONAL TRADE CONTROL CENTER — проектирование

11. [Control Center Data Model](control-center-data-model.md) — каноническая модель данных, связей, версий и контрольных решений v0.2.
12. [Control Center UX Specification](control-center-ux-specification.md) — целевая навигация, рабочие экраны, роли, пользовательские сценарии и критерии приёмки; интерфейс не реализован.
13. [Protected Registers Backend Architecture](protected-registers-backend-architecture.md) — проектная архитектура защищённого backend, доступа, доказательств и аудита; не развёрнута.
14. [Register Lifecycle Alignment](register-lifecycle-alignment.md) — единая модель Product, Counterparty и Trade Request registers, DealVersion и deal-scoped controls.
15. [Deal Intake → Report Integration Map](deal-intake-report-integration-map.md) — каноническая связь Request, Deal, DealVersion, Evidence, Gates, аналитического отчёта и отдельного заключения.
16. [PDF Analytical Report & ZHAKIN TEAM Conclusion Standard](pdf-analytical-report-standard.md) — обязательные разделы отчёта, доказательные статусы, readiness gates, риски, контроль качества и ограничения.
17. [Print-ready PDF Analytical Report template](templates/itg-analytical-report-template.html) — самостоятельный пустой HTML-шаблон A4 для отдельного аналитического отчёта.
18. [Separate ZHAKIN TEAM Written Conclusion template](templates/itg-written-conclusion-template.html) — самостоятельный HTML-шаблон A4 второго PDF-артефакта; [Automated report-template QA](../../tests/test_itg_report_template.py) проверяет структуру, а [PDF generator](../../scripts/itg_generate_report_package.py) формирует отдельные черновые PDF и проверяет A4-геометрию/текстовые привязки; визуальная проверка остаётся обязательной.
19. [Report Package Generation & Evidence-Binding Contract](report-package-generation-contract.md) — контракт двух PDF-артефактов, неизменяемого манифеста, фиксации доказательств, версионности, QA и условий выпуска FINAL; production API/хранилище/approval service не реализованы.
20. [Report Package Manifest JSON Schema](schemas/report-package-manifest.schema.json) — строгий контракт манифеста двух отдельных PDF-артефактов, неизменяемого snapshot/evidence binding, версий шаблонов и QA-статусов.
21. [Full Trading Deal Card](deal-card-specification.md) и [JSON Schema](schemas/deal-card.schema.json) — единая карточка сделки, её 13 разделов, version binding, Gates A–H, доказательства, экономика, риски и связь с PDF-пакетом; только проектная спецификация.
22. [Deal Card → Canonical Data Model Crosswalk](deal-card-data-model-crosswalk.md) — соответствие 13 разделов карточки каноническим сущностям ITG-DATA-001, обнаруженные пробелы схемы и условия перехода к реализации.

23. [Draft PDF Package Generator](../../scripts/itg_generate_report_package.py) — WeasyPrint-генератор двух самостоятельных A4 PDF, scaffold контента, манифест с фактическими SHA-256 и защита от перезаписи; [generator tests](../../tests/test_itg_pdf_generator.py), [dependency set](../../requirements-itg-report-generator.txt), [CI workflow](../../.github/workflows/itg-pdf-package-generator.yml).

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
