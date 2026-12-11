import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from seo_latency_confirmation import confirm_home_latency


class ConfirmHomeLatencyTests(unittest.TestCase):
    def test_fast_initial_sample_does_not_trigger_extra_requests(self):
        calls = []
        effective, samples = confirm_home_latency(420, lambda: calls.append(1) or 500)
        self.assertEqual(effective, 420)
        self.assertEqual(samples, [420])
        self.assertEqual(calls, [])

    def test_single_spike_is_filtered_by_median_of_three(self):
        values = iter([310, 355])
        effective, samples = confirm_home_latency(1111, lambda: next(values))
        self.assertEqual(effective, 355)
        self.assertEqual(samples, [1111, 310, 355])

    def test_persistent_slowdown_remains_visible(self):
        values = iter([1280, 1340])
        effective, samples = confirm_home_latency(1111, lambda: next(values))
        self.assertEqual(effective, 1280)
        self.assertEqual(samples, [1111, 1280, 1340])

    def test_one_failed_confirmation_preserves_initial_anomaly(self):
        values = iter([RuntimeError('network'), 500])
        def sample():
            value = next(values)
            if isinstance(value, Exception):
                raise value
            return value
        effective, samples = confirm_home_latency(1111, sample)
        self.assertEqual(effective, 1111)
        self.assertEqual(samples, [1111, 500])

    def test_both_failed_confirmations_preserve_initial_anomaly(self):
        def fail():
            raise RuntimeError('network')
        effective, samples = confirm_home_latency(1111, fail)
        self.assertEqual(effective, 1111)
        self.assertEqual(samples, [1111])


if __name__ == '__main__':
    unittest.main()
