from pathlib import Path
import re
import unittest
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "prototypes" / "itg-control-center" / "index.html"


class PrototypeHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.views = []
        self.buttons = []
        self.forms = 0
        self.scripts = 0
        self.external_assets = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "section" and "view" in attrs.get("class", "").split():
            self.views.append(attrs.get("id"))
        if tag == "button" and attrs.get("data-view"):
            self.buttons.append(attrs["data-view"])
        if tag == "form":
            self.forms += 1
        if tag == "script":
            self.scripts += 1
        for key in ("src", "href"):
            value = attrs.get(key, "")
            if value.startswith(("http://", "https://", "//")):
                self.external_assets.append(value)


class ITGPrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.parser = PrototypeHTMLParser()
        cls.parser.feed(cls.html)

    def test_demo_is_explicitly_non_indexable(self):
        self.assertRegex(self.html, r'<meta[^>]+name="robots"[^>]+content="noindex,nofollow,noarchive"')
        self.assertIn("SYNTHETIC DEMO", self.html)
        self.assertIn("ТОЛЬКО СИНТЕТИЧЕСКИЕ ДАННЫЕ", self.html)

    def test_required_workspace_views_exist(self):
        expected = {"overview", "requests", "deals", "counterparties", "products", "controls", "reports", "audit"}
        self.assertEqual(set(self.parser.views), {"view-" + x for x in expected})
        self.assertEqual(set(self.parser.buttons), expected)

    def test_demo_data_is_synthetic(self):
        for marker in ("TEST-REQ-", "TEST-DEAL-", "TEST-CP-", "TEST-PRD-", ".invalid"):
            if marker == ".invalid":
                # The prototype warns that all sample domains are reserved; no real domains are used.
                self.assertIn(marker, self.html)
            else:
                self.assertIn(marker, self.html)
        self.assertIn("NO NETWORK", self.html)
        self.assertIn("LOCAL ONLY", self.html)

    def test_no_persistence_or_network_capabilities(self):
        forbidden = (
            r"\blocalStorage\b", r"\bsessionStorage\b", r"\bindexedDB\b",
            r"\bdocument\.cookie\b", r"\bfetch\s*\(", r"\bXMLHttpRequest\b",
            r"\bWebSocket\b", r"\beval\s*\(", r"\bimportScripts\s*\("
        )
        for pattern in forbidden:
            self.assertIsNone(re.search(pattern, self.html), pattern)

    def test_no_external_assets_or_duplicate_ids(self):
        self.assertEqual(self.parser.external_assets, [])
        self.assertEqual(len(self.parser.ids), len(set(self.parser.ids)), "HTML IDs must be unique")

    def test_no_real_clearance_or_production_claim(self):
        for phrase in ("не выполняются", "не имеет backend", "NOT FOR COMMERCIAL OPERATIONS"):
            self.assertIn(phrase, self.html)
        self.assertIn("не результаты проверки", self.html)
        self.assertIn("юридического clearance", self.html)

    def test_pages_deployment_skips_global_site_scripts(self):
        deploy = (ROOT / ".github" / "workflows" / "pages-deploy.yml").read_text(encoding="utf-8")
        self.assertIn("if path.as_posix() == 'prototypes/itg-control-center/index.html':", deploy)
        self.assertIn("continue", deploy)

    def test_request_creation_is_present_but_local(self):
        self.assertEqual(self.parser.forms, 1)
        self.assertIn("addEventListener(\"submit\"", self.html)
        self.assertIn("requests.push(", self.html)
        self.assertIn("Запись существует только в памяти этой вкладки", self.html)


if __name__ == "__main__":
    unittest.main()
