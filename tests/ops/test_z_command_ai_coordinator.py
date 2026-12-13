import unittest
from datetime import datetime, timezone, timedelta

from z_command_ai_coordinator import assess_workflow, build_report, EXPECTED


class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)

    def test_missing_workflow_is_critical(self):
        result = assess_workflow("x.yml", None, None, self.now)
        self.assertEqual(result["severity"], "critical")
        self.assertEqual(result["status"], "MISSING")

    def test_disabled_workflow_is_critical(self):
        result = assess_workflow("x.yml", {"id": 1, "state": "disabled"}, None, self.now)
        self.assertEqual(result["status"], "DISABLED")

    def test_failed_run_is_critical(self):
        workflow = {"id": 1, "state": "active"}
        run = {"status": "completed", "conclusion": "failure", "updated_at": self.now.isoformat()}
        result = assess_workflow("x.yml", workflow, run, self.now)
        self.assertEqual(result["status"], "FAILED")

    def test_stale_success_is_warning(self):
        workflow = {"id": 1, "state": "active"}
        run = {"status": "completed", "conclusion": "success", "updated_at": (self.now - timedelta(hours=40)).isoformat()}
        result = assess_workflow("x.yml", workflow, run, self.now)
        self.assertEqual(result["status"], "STALE")
        self.assertEqual(result["severity"], "warning")

    def test_report_counts_all_expected_robots(self):
        report = build_report(self.now, [], {})
        self.assertEqual(report["summary"]["total"], len(EXPECTED))
        self.assertEqual(report["summary"]["critical"], len(EXPECTED))


if __name__ == "__main__":
    unittest.main()
