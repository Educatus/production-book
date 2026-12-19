"""Verified event-calendar model for a serial manual assembly line.

Model conventions
-----------------
* Infinite raw supply before station 1.
* One dedicated server per station.
* Finite buffers contain waiting units only.
* Blocking after service: a completed unit remains at its station when the
  downstream buffer and station cannot accept it.
* A zero-capacity buffer permits direct handoff, but no waiting place.
* No failures, rework, scrap, or shared operators unless the model is extended.

The discrete-event simulation (DES) generates one stochastic trajectory.
Independent replications are the Monte Carlo layer used to estimate the mean.
"""

from __future__ import annotations

from dataclasses import dataclass
import heapq
from math import sqrt
from statistics import mean, stdev
from typing import Callable, Sequence

import numpy as np
from scipy.stats import t as student_t

Sampler = Callable[[np.random.Generator], float]
Unit = tuple[int, float]  # (unit id, time unit entered station 1)


@dataclass(frozen=True)
class RunResult:
    output: int
    throughput: float
    mean_buffer_wip: tuple[float, ...]
    mean_line_wip: float
    utilization: tuple[float, ...]
    starvation: tuple[float, ...]
    blocking: tuple[float, ...]
    mean_flow_time: float


def triangular_sampler(low: float, mode: float, high: float) -> Sampler:
    """Return a sampler after validating a triangular specification."""
    if not (0 <= low <= mode <= high) or high <= 0:
        raise ValueError("Require 0 <= low <= mode <= high and high > 0.")

    def sample(rng: np.random.Generator) -> float:
        return float(rng.triangular(low, mode, high))

    return sample


def station_sampler(task_samplers: Sequence[Sampler]) -> Sampler:
    """Create a station-time sampler as the sum of its assigned task times."""
    tasks = tuple(task_samplers)
    if not tasks:
        raise ValueError("A station must contain at least one task sampler.")

    def sample(rng: np.random.Generator) -> float:
        return sum(draw(rng) for draw in tasks)

    return sample


def simulate_serial_line(
    station_samplers: Sequence[Sampler],
    buffer_capacities: Sequence[int],
    warmup: float,
    horizon: float,
    rngs: Sequence[np.random.Generator] | np.random.Generator,
) -> RunResult:
    """Run one terminating observation after an optional warm-up.

    Use warmup=0 for a shift that really begins empty. For a continuously
    operated line, choose warm-up independently (for example, with Welch plots)
    and let horizon be the post-warm-up observation length.
    """
    samplers = tuple(station_samplers)
    m = len(samplers)
    if m < 1:
        raise ValueError("At least one station is required.")
    if len(buffer_capacities) != m - 1:
        raise ValueError("A line with m stations requires m-1 buffers.")
    if any(int(b) != b or b < 0 for b in buffer_capacities):
        raise ValueError("Buffer capacities must be nonnegative integers.")
    if warmup < 0 or horizon <= 0:
        raise ValueError("Require warmup >= 0 and horizon > 0.")

    # A separate stream per station preserves the nth service-time draw at that
    # station when buffer alternatives are compared with common random numbers.
    # Accepting one generator remains convenient for a single diagnostic run.
    if isinstance(rngs, np.random.Generator):
        station_rngs = (rngs,) * m
    else:
        station_rngs = tuple(rngs)
        if len(station_rngs) != m:
            raise ValueError("Provide one random-number generator per station.")

    capacities = tuple(int(b) for b in buffer_capacities)
    buffers: list[list[Unit]] = [[] for _ in capacities]
    status = ["free"] * m  # free, processing, blocked
    units: list[Unit | None] = [None] * m
    events: list[tuple[float, int, int]] = []  # time, tie-breaker, station
    event_sequence = 0
    next_unit_id = 0

    output = 0
    flow_times: list[float] = []
    buffer_area = [0.0] * (m - 1)
    processing_area = [0.0] * m
    blocked_area = [0.0] * m
    starved_area = [0.0] * m
    end_time = warmup + horizon

    def start_service(j: int, unit: Unit, now: float) -> None:
        nonlocal event_sequence
        if status[j] != "free":
            raise RuntimeError("Attempted to start a nonfree station.")
        duration = float(samplers[j](station_rngs[j]))
        if not np.isfinite(duration) or duration <= 0:
            raise ValueError("Every sampled processing time must be finite and > 0.")
        status[j] = "processing"
        units[j] = unit
        event_sequence += 1
        heapq.heappush(events, (now + duration, event_sequence, j))

    def dispatch(now: float) -> None:
        """Resolve all zero-time transfers and starts at the current event time."""
        nonlocal next_unit_id
        changed = True
        while changed:
            changed = False

            # Downstream stations first take the oldest queued unit; if their
            # buffer is empty, a blocked upstream unit can be handed off directly.
            for j in range(m - 1, 0, -1):
                if status[j] != "free":
                    continue
                if buffers[j - 1]:
                    unit = buffers[j - 1].pop(0)
                    start_service(j, unit, now)
                    changed = True
                elif status[j - 1] == "blocked":
                    unit = units[j - 1]
                    if unit is None:
                        raise RuntimeError("Blocked station has no unit.")
                    status[j - 1] = "free"
                    units[j - 1] = None
                    start_service(j, unit, now)
                    changed = True

            # A blocked station releases to a waiting buffer when a slot exists.
            # The completed unit is not counted in the buffer until this transfer.
            for j in range(m - 2, -1, -1):
                if status[j] == "blocked" and len(buffers[j]) < capacities[j]:
                    unit = units[j]
                    if unit is None:
                        raise RuntimeError("Blocked station has no unit.")
                    buffers[j].append(unit)
                    status[j] = "free"
                    units[j] = None
                    changed = True

            # Station 1 has infinite raw supply; a unit enters the WIP boundary
            # only when service at station 1 starts.
            if status[0] == "free":
                next_unit_id += 1
                start_service(0, (next_unit_id, now), now)
                changed = True

    def integrate(left: float, right: float) -> None:
        """Accumulate state-time only over the observation window."""
        a = max(left, warmup)
        b = min(right, end_time)
        dt = b - a
        if dt <= 0:
            return
        for k, queue in enumerate(buffers):
            buffer_area[k] += len(queue) * dt
        for j, state in enumerate(status):
            if state == "processing":
                processing_area[j] += dt
            elif state == "blocked":
                blocked_area[j] += dt
            elif j > 0:  # station 1 has an infinite source and is not starved
                starved_area[j] += dt

    dispatch(0.0)
    previous_time = 0.0

    while previous_time < end_time:
        if not events:
            raise RuntimeError("Event calendar became empty before the run ended.")
        now = events[0][0]
        if now > end_time:
            integrate(previous_time, end_time)
            break

        integrate(previous_time, now)

        # Process every service completion at this time before zero-time moves.
        simultaneous: list[int] = []
        while events and events[0][0] == now:
            _, _, j = heapq.heappop(events)
            simultaneous.append(j)

        for j in simultaneous:
            if status[j] != "processing" or units[j] is None:
                raise RuntimeError("Invalid completion event.")
            if j == m - 1:
                unit = units[j]
                status[j] = "free"
                units[j] = None
                if warmup < now <= end_time:
                    output += 1
                    flow_times.append(now - unit[1])
            else:
                status[j] = "blocked"  # completed unit remains at station j

        dispatch(now)
        previous_time = now

    mean_buffer_wip = tuple(area / horizon for area in buffer_area)
    mean_line_wip = (
        sum(buffer_area) + sum(processing_area) + sum(blocked_area)
    ) / horizon

    return RunResult(
        output=output,
        throughput=output / horizon,
        mean_buffer_wip=mean_buffer_wip,
        mean_line_wip=mean_line_wip,
        utilization=tuple(area / horizon for area in processing_area),
        starvation=tuple(area / horizon for area in starved_area),
        blocking=tuple(area / horizon for area in blocked_area),
        mean_flow_time=mean(flow_times) if flow_times else float("nan"),
    )


def run_replications(
    station_samplers: Sequence[Sampler],
    buffer_capacities: Sequence[int],
    warmup: float,
    horizon: float,
    replications: int,
    base_seed: int = 20261209,
    confidence: float = 0.95,
) -> dict[str, object]:
    """Monte Carlo replication of the DES with a CI for mean throughput."""
    if replications < 2:
        raise ValueError("Use at least two replications to estimate simulation error.")
    if not (0 < confidence < 1):
        raise ValueError("confidence must lie between zero and one.")

    children = np.random.SeedSequence(base_seed).spawn(replications)

    def one_run(child: np.random.SeedSequence) -> RunResult:
        station_streams = [
            np.random.default_rng(stream) for stream in child.spawn(len(station_samplers))
        ]
        return simulate_serial_line(
            station_samplers,
            buffer_capacities,
            warmup,
            horizon,
            station_streams,
        )

    runs = [one_run(child) for child in children]

    rates = [run.throughput for run in runs]
    rate_mean = mean(rates)
    alpha = 1.0 - confidence
    half_width = float(student_t.ppf(1.0 - alpha / 2.0, replications - 1)) * (
        stdev(rates) / sqrt(replications)
    )

    return {
        "replications": replications,
        "mean_throughput": rate_mean,
        "throughput_ci": (rate_mean - half_width, rate_mean + half_width),
        "ci_half_width": half_width,
        "mean_output": mean(run.output for run in runs),
        "mean_buffer_wip": tuple(
            mean(run.mean_buffer_wip[k] for run in runs)
            for k in range(len(buffer_capacities))
        ),
        "mean_line_wip": mean(run.mean_line_wip for run in runs),
        "mean_utilization": tuple(
            mean(run.utilization[j] for run in runs)
            for j in range(len(station_samplers))
        ),
        "mean_starvation": tuple(
            mean(run.starvation[j] for run in runs)
            for j in range(len(station_samplers))
        ),
        "mean_blocking": tuple(
            mean(run.blocking[j] for run in runs)
            for j in range(len(station_samplers))
        ),
        "mean_flow_time": mean(run.mean_flow_time for run in runs),
        "runs": runs,
    }


if __name__ == "__main__":
    # Times are in seconds. The observation is one 420-minute shift after a
    # long warm-up, representing a continuously operated line.
    stations = [
        triangular_sampler(80, 95, 125),
        triangular_sampler(78, 100, 135),
        triangular_sampler(82, 98, 128),
    ]
    shift = 420 * 60
    for buffers in [(0, 0), (1, 1), (3, 3)]:
        summary = run_replications(
            stations,
            buffers,
            warmup=10 * shift,
            horizon=shift,
            replications=200,
            base_seed=314159,
        )
        lo, hi = summary["throughput_ci"]
        print(
            f"B={buffers}: mean output={summary['mean_output']:.2f}/shift, "
            f"95% CI=({lo * shift:.2f}, {hi * shift:.2f}), "
            f"buffer WIP={sum(summary['mean_buffer_wip']):.2f}"
        )
