# SEO 2.6 — Trend Intelligence

## Назначение

Слой 2.6 переводит production SEO monitoring из снимка состояния в накопительную систему наблюдения: результаты проверок сохраняются во времени, сравниваются с предыдущим снимком и проверяются на регрессии.

## Что добавлено

- ежедневный production snapshot;
- история до 30 последних снимков в `monitoring-history/seo-history.json`;
- контроль robots policy и sitemap coverage;
- доступность и SEO-сигналы всех обязательных страниц;
- фактический HTTP `X-Robots-Tag` отдельно от HTML meta robots;
- среднее и максимальное время ответа;
- сравнение текущего состояния с предыдущим снимком;
- автоматическое выявление регрессий и резкого роста среднего response time;
- JSON и Markdown trend report как GitHub Actions artifact.

## Архитектура

`Production → Snapshot → History → Comparison → Anomaly detection → Report`

История ограничена 30 снимками, чтобы контроль оставался компактным и воспроизводимым.

## Безопасность изменений

Слой не изменяет production-сайт. Единственное автоматическое изменение репозитория — обновление файла накопленной истории мониторинга. При отсутствии изменений новый commit не создаётся.

## Следующий уровень

После накопления достаточного ряда наблюдений можно добавить более глубокую baseline-модель: rolling median/percentiles, устойчивые пороги аномалий и автоматическое создание GitHub Issue только при подтверждённой деградации.


## Structured-data policy and health score

The site uses one shared, route-aware JSON-LD recommendation policy in `intelligence/seo_schema_policy.py`. JSON-LD is advisory metadata, not an indexing directive or a universal page requirement.

Structured data is currently recommended for:
- `/centers/` — Expert Centers index;
- `/centers/analytical/monitoring.html` — Analytical Center monitoring;
- `/centers/asset-valuation/` — Asset Valuation Center.

Absence on other routes, including legal, privacy, investment-disclaimer and Wallet prototype pages, is informational and is not reported as a route-level schema warning.

The health score measures crawl and indexability operations: robots policy (20), sitemap coverage (15), availability (25), canonical integrity (20), noindex control (10) and response speed (10). Optional JSON-LD coverage is reported separately and does not reduce the health score. This prevents missing optional metadata from being misrepresented as a production-health or indexing failure.

The shared policy and scoring functions are covered by `tests/test_seo_schema_policy.py` and run before both scheduled trend analysis and recovery verification.
