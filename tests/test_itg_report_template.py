"""Structural QA for the ITG print-ready report and separate conclusion template.

These checks validate source structure only. They do not render or certify a PDF.
"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "docs/international-trading-group/templates/itg-analytical-report-template.html"
STANDARD_PATH = ROOT / "docs/international-trading-group/pdf-analytical-report-standard.md"


class TolerantHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.errors = []

    def error(self, message):
        self.errors.append(message)


class ITGReportTemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = TEMPLATE_PATH.read_text(encoding="utf-8")
        cls.standard = STANDARD_PATH.read_text(encoding="utf-8")

    def test_001_html_document_parses_and_declares_russian_mobile_viewport(self):
        parser = TolerantHTMLParser()
        parser.feed(self.html)
        parser.close()
        self.assertIn('<html lang="ru">', self.html)
        self.assertIn('<meta name="viewport"', self.html)
        self.assertEqual(parser.errors, [])

    def test_002_all_twenty_mandatory_report_sections_exist_in_order(self):
        headings = re.findall(r"<h2>(.*?)</h2>", self.html, flags=re.I | re.S)
        normalized = [re.sub(r"<[^>]+>", "", item).strip() for item in headings]
        expected = [
            "0. Контроль документа",
            "1. Резюме для руководства",
            "2. Мандат, объём и методология",
            "3. Профиль сделки и структура",
            "4. Проверка контрагентов и корпоративного статуса",
            "5. Полномочия и коммерческая состоятельность",
            "6. Товар, спецификация, качество и происхождение",
            "7. Наличие товара и исполнение поставки",
            "8. География, маршрут и комплаенс",
            "9. Банки, расчёты и финансовые преступления",
            "10. Логистика, поставка и страхование",
            "11. Договорная и правовая структура",
            "12. Рынок и ценовой ориентир",
            "13. Экономика и сценарный анализ",
            "14. Реестр рисков и меры контроля",
            "15. Реестр документов и доказательств",
            "16. Выводы, расхождения и красные флаги",
            "17. Незакрытые вопросы и условия следующего этапа",
            "18. Заключение ZHAKIN TEAM",
            "19. Источники, допущения и ограничения",
            "20. Приложения",
        ]
        positions = []
        for heading in expected:
            self.assertIn(heading, normalized)
            positions.append(normalized.index(heading))
        self.assertEqual(positions, sorted(positions))

    def test_003_document_control_contains_required_identity_and_distribution_fields(self):
        for label in (
            "Report ID", "Deal ID / Version", "Дата выпуска",
            "Дата актуальности доказательств", "Статус документа",
            "Конфиденциальность", "Заказчик / инициатор",
            "Подготовил / проверил", "Список распространения",
            "Стандарт / версия", "История редакций",
        ):
            self.assertIn(label, self.html)

    def test_004_separate_written_conclusion_starts_after_explicit_page_break(self):
        report_end = self.html.index("<h2>20. Приложения</h2>")
        page_break = self.html.index('<div class="page-break"></div>', report_end)
        conclusion = self.html.index("<h1>ОТДЕЛЬНОЕ АНАЛИТИЧЕСКОЕ ЗАКЛЮЧЕНИЕ</h1>")
        self.assertLess(report_end, page_break)
        self.assertLess(page_break, conclusion)
        self.assertIn("ZHAKIN TEAM Written Conclusion", self.html)

    def test_005_a4_print_styles_hide_controls_and_preserve_page_break(self):
        self.assertRegex(self.html, r"@media\s+print\s*\{")
        self.assertRegex(self.html, r"@page\s*\{\s*size:A4")
        self.assertRegex(self.html, r"\.toolbar\s*\{\s*display:none")
        self.assertRegex(self.html, r"\.page-break\s*\{\s*break-before:page")
        self.assertIn("window.print()", self.html)

    def test_006_conclusion_statuses_and_scope_limitations_are_explicit(self):
        for status in ("CONTINUE", "HOLD", "DECLINE"):
            self.assertIn(status, self.html)
        self.assertIn("Не является юридическим/банковским/регуляторным разрешением", self.html)
        self.assertIn("Повторная оценка при изменении", self.html)

    def test_007_geography_is_assessed_per_transaction_not_as_global_country_rule(self):
        self.assertIn("применительно к конкретной сделке", self.html)
        self.assertIn("не создаёт глобального запрета или допуска", self.html)
        self.assertIn("deal-specific restrictions remain deal-specific", self.standard.lower())

    def test_008_standard_requires_manual_pdf_open_and_rendered_output_review(self):
        self.assertIn("final PDF is opened and checked after export", self.standard)
        self.assertIn("automated HTML tests alone do not certify the rendered PDF", self.standard)

    def test_009_report_and_conclusion_share_deal_version_and_evidence_cutoff(self):
        self.assertGreaterEqual(self.html.count("Deal ID / Version"), 2)
        self.assertIn("Дата актуальности доказательств", self.html)
        self.assertIn("Дата / evidence cut-off", self.html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
