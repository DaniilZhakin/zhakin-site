"""Structural QA for the ITG print-ready report and separate conclusion template.

These checks validate source structure only. They do not render or certify a PDF.
"""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "docs/international-trading-group/templates/itg-analytical-report-template.html"
CONCLUSION_PATH = ROOT / "docs/international-trading-group/templates/itg-written-conclusion-template.html"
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
        cls.conclusion_html = CONCLUSION_PATH.read_text(encoding="utf-8")
        cls.standard = STANDARD_PATH.read_text(encoding="utf-8")

    def test_001_html_document_parses_and_declares_russian_mobile_viewport(self):
        for document in (self.html, self.conclusion_html):
            parser = TolerantHTMLParser()
            parser.feed(document)
            parser.close()
            self.assertIn('<html lang="ru">', document)
            self.assertIn('<meta name="viewport"', document)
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
            "18. Итоговая аналитическая позиция",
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

    def test_004_report_and_written_conclusion_are_separate_html_documents(self):
        self.assertNotIn("ОТДЕЛЬНОЕ АНАЛИТИЧЕСКОЕ ЗАКЛЮЧЕНИЕ", self.html)
        self.assertIn("ОТДЕЛЬНОЕ АНАЛИТИЧЕСКОЕ ЗАКЛЮЧЕНИЕ", self.conclusion_html)
        self.assertIn("ZHAKIN TEAM Written Conclusion", self.conclusion_html)
        self.assertIn('<html lang="ru">', self.conclusion_html)
        self.assertIn("</html>", self.conclusion_html)


    def test_005_both_documents_have_independent_a4_print_styles(self):
        for document in (self.html, self.conclusion_html):
            self.assertRegex(document, r"@media\s+print\s*\{")
            self.assertRegex(document, r"@page\s*\{\s*size:A4")
            self.assertRegex(document, r"\.toolbar\s*\{\s*display:none")
            self.assertIn("window.print()", document)


    def test_006_conclusion_statuses_and_scope_limitations_are_explicit(self):
        for status in ("CONTINUE", "HOLD", "DECLINE"):
            self.assertIn(status, self.conclusion_html)
        self.assertIn("Не является юридическим/банковским/регуляторным разрешением", self.conclusion_html)
        self.assertIn("Повторная оценка при изменении", self.conclusion_html)

    def test_007_geography_is_assessed_per_transaction_not_as_global_country_rule(self):
        self.assertIn("применительно к конкретной сделке", self.html)
        self.assertIn("не создаёт глобального запрета или допуска", self.html)
        self.assertIn("deal-specific restrictions remain deal-specific", self.standard.lower())

    def test_008_standard_requires_manual_pdf_open_and_rendered_output_review(self):
        self.assertIn("final PDF is opened and checked after export", self.standard)
        self.assertIn("automated HTML tests alone do not certify the rendered PDF", self.standard)

    def test_009_report_and_conclusion_share_deal_version_and_evidence_cutoff(self):
        self.assertIn("Deal ID / Version", self.html)
        self.assertIn("Deal ID / Version", self.conclusion_html)
        self.assertIn("Дата актуальности доказательств", self.html)
        self.assertIn("Дата / evidence cut-off", self.conclusion_html)
        for label in ("Report Package ID / Revision", "Deal Snapshot SHA-256", "Evidence Set SHA-256"):
            self.assertIn(label, self.html)
            self.assertIn(label, self.conclusion_html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
