import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from intelligence.seo_page_probe import confirm_page_probe, confirm_page_latency


class SeoPageProbeTests(unittest.TestCase):
    def test_transient_unavailable_response_is_confirmed_before_failure(self):
        samples = iter([
            {"available": False, "canonical_ok": False, "http_status": 404},
            {"available": True, "canonical_ok": True, "http_status": 200},
        ])
        result = confirm_page_probe(lambda: next(samples), attempts=3, delay_seconds=0)
        self.assertTrue(result["available"])
        self.assertTrue(result["canonical_ok"])
        self.assertEqual(result["probe_attempts"], 2)
        self.assertEqual([x["http_status"] for x in result["probe_history"]], [404, 200])

    def test_persistent_404_remains_unavailable_after_bounded_attempts(self):
        result = confirm_page_probe(
            lambda: {"available": False, "canonical_ok": False, "http_status": 404},
            attempts=3, delay_seconds=0
        )
        self.assertFalse(result["available"])
        self.assertEqual(result["probe_attempts"], 3)

    def test_canonical_mismatch_is_rechecked(self):
        samples = iter([
            {"available": True, "canonical_ok": False, "http_status": 200},
            {"available": True, "canonical_ok": True, "http_status": 200},
        ])
        result = confirm_page_probe(lambda: next(samples), attempts=3, delay_seconds=0)
        self.assertTrue(result["canonical_ok"])
        self.assertEqual(result["probe_attempts"], 2)

    def test_success_stops_without_extra_requests(self):
        calls = []
        def probe():
            calls.append(1)
            return {"available": True, "canonical_ok": True, "http_status": 200}
        result = confirm_page_probe(probe, attempts=3, delay_seconds=0)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["probe_attempts"], 1)

    def test_latency_confirmation_uses_bounded_median(self):
        samples = iter([180, 210])
        result = confirm_page_latency(1191, lambda: next(samples), attempts=3, delay_seconds=0)
        self.assertEqual(result["response_time_ms"], 210)
        self.assertEqual(result["latency_samples_ms"], [1191, 180, 210])
        self.assertEqual(result["latency_probe_attempts"], 3)

    def test_latency_confirmation_preserves_initial_sample_on_followup_errors(self):
        def fail():
            raise RuntimeError("temporary network failure")
        result = confirm_page_latency(1191, fail, attempts=3, delay_seconds=0)
        self.assertEqual(result["response_time_ms"], 1191)
        self.assertEqual(result["latency_samples_ms"], [1191])
        self.assertEqual(len(result["latency_probe_errors"]), 2)

    def test_latency_confirmation_rejects_invalid_bounds(self):
        with self.assertRaises(ValueError):
            confirm_page_latency(1000, lambda: 100, attempts=0, delay_seconds=0)
        with self.assertRaises(ValueError):
            confirm_page_latency(1000, lambda: 100, attempts=1, delay_seconds=-1)

    def test_attempts_must_be_positive(self):
        with self.assertRaises(ValueError):
            confirm_page_probe(lambda: {}, attempts=0, delay_seconds=0)

    def test_delay_must_not_be_negative(self):
        with self.assertRaises(ValueError):
            confirm_page_probe(lambda: {}, attempts=1, delay_seconds=-1)


if __name__ == "__main__":
    unittest.main()
