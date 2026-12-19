# Revision notes

## Corrected Monte Carlo and discrete-event simulation section

- Distinguished a discrete-event simulation trajectory from the Monte Carlo replication layer.
- Added separate terminating-shift and steady-state run designs.
- Defined the demand-rate estimand, two-sided confidence interval, and one-sided lower confidence bound for expected throughput.
- Corrected finite-buffer semantics: capacity counts waiting places, zero capacity permits direct handoff, and blocking occurs after service.
- Separated installed buffer capacity, mean interstation waiting WIP, and total line WIP.
- Added a necessary mean-bottleneck screen so buffers are not incorrectly used to compensate for inadequate station capacity.
- Added a self-contained event-calendar simulator with simultaneous-event handling, post-warm-up statistics, independent replication streams, station-specific common-random-number streams, and time-integrated WIP.
- Added four regression tests covering one-station operation, deterministic zero-buffer handoff, station-state accounting, and reproducibility.
- Reworked the three-station exercise and example: none of the tested buffers can meet 250 units per 420-minute shift because station 2 has a 104.33-second mean time versus a 100.8-second takt.
- Corrected the Quarto smoothness-index equation and its notation.
- Regenerated the Monte Carlo/DES workflow figure and revalidated the chapter source.
