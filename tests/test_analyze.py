import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from api_cost_lens.analyze import render_table, summarize


class AnalyzeTests(unittest.TestCase):
    def test_summarize_groups_by_provider(self) -> None:
        rows = [
            {
                "timestamp": "2026-01-01T00:00:00Z",
                "provider": "demo",
                "model": "fast",
                "status_code": "200",
                "latency_ms": "100",
                "input_tokens": "10",
                "output_tokens": "20",
                "usd_cost": "0.001",
            },
            {
                "timestamp": "2026-01-01T00:00:01Z",
                "provider": "demo",
                "model": "fast",
                "status_code": "500",
                "latency_ms": "300",
                "input_tokens": "5",
                "output_tokens": "7",
                "usd_cost": "0.002",
            },
        ]

        summary = summarize(rows)[0]

        self.assertEqual(summary.calls, 2)
        self.assertEqual(summary.error_rate, 0.5)
        self.assertEqual(summary.avg_latency_ms, 200)
        self.assertAlmostEqual(summary.usd_cost, 0.003)

    def test_render_table_includes_header(self) -> None:
        table = render_table([])

        self.assertIn("group,calls,error_rate", table)


if __name__ == "__main__":
    unittest.main()
