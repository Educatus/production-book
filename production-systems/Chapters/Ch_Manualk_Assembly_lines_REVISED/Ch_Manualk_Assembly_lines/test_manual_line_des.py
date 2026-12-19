"""Regression tests for manual_line_des.py."""

import unittest

import numpy as np

from manual_line_des import run_replications, simulate_serial_line, triangular_sampler


def constant(value):
    return lambda rng: float(value)


class SerialLineDESTests(unittest.TestCase):
    def test_one_station_terminating_run(self):
        result = simulate_serial_line(
            [constant(10)], [], warmup=0, horizon=100,
            rngs=[np.random.default_rng(1)]
        )
        self.assertEqual(result.output, 10)
        self.assertAlmostEqual(result.throughput, 0.1)
        self.assertAlmostEqual(result.mean_line_wip, 1.0)
        self.assertAlmostEqual(result.utilization[0], 1.0)
        self.assertAlmostEqual(result.mean_flow_time, 10.0)

    def test_deterministic_balanced_line_and_zero_buffer_handoff(self):
        for buffers in ((0, 0), (1, 1), (5, 5)):
            result = simulate_serial_line(
                [constant(10), constant(10), constant(10)],
                buffers,
                warmup=100,
                horizon=1000,
                rngs=[np.random.default_rng(i) for i in range(3)],
            )
            self.assertEqual(result.output, 100)
            self.assertAlmostEqual(result.throughput, 0.1)
            self.assertEqual(result.mean_buffer_wip, (0.0, 0.0))
            self.assertAlmostEqual(result.mean_line_wip, 3.0)
            self.assertEqual(result.utilization, (1.0, 1.0, 1.0))
            self.assertEqual(result.starvation, (0.0, 0.0, 0.0))
            self.assertEqual(result.blocking, (0.0, 0.0, 0.0))
            self.assertAlmostEqual(result.mean_flow_time, 30.0)

    def test_station_state_fractions_sum_to_one(self):
        result = simulate_serial_line(
            [
                triangular_sampler(8, 10, 14),
                triangular_sampler(7, 11, 16),
                triangular_sampler(9, 10, 13),
            ],
            (0, 1),
            warmup=1000,
            horizon=10000,
            rngs=[np.random.default_rng(i) for i in range(3)],
        )
        for j in range(3):
            total = result.utilization[j] + result.blocking[j] + result.starvation[j]
            self.assertAlmostEqual(total, 1.0, places=10)

    def test_replication_is_reproducible(self):
        stations = [
            triangular_sampler(80, 95, 125),
            triangular_sampler(78, 100, 135),
            triangular_sampler(82, 98, 128),
        ]
        a = run_replications(stations, (1, 1), 1000, 5000, 10, base_seed=99)
        b = run_replications(stations, (1, 1), 1000, 5000, 10, base_seed=99)
        self.assertEqual(a["mean_throughput"], b["mean_throughput"])
        self.assertEqual(a["throughput_ci"], b["throughput_ci"])
        self.assertEqual(a["mean_buffer_wip"], b["mean_buffer_wip"])


if __name__ == "__main__":
    unittest.main()
