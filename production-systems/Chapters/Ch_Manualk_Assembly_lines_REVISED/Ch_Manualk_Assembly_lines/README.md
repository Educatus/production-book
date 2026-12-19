# Manual Assembly Lines chapter package

## Contents

- `Ch_Manualk_Assembly_lines.qmd` — Quarto chapter source, intentionally without YAML front matter to match the existing chapter convention.
- `references-manual-assembly-lines.bib` — bibliography containing the 18 works cited in the chapter.
- `figures/` — four original monochrome instructional figures.
- `make_figures.py` — reproducible source for the figures.
- `manual_line_des.py` — verified event-calendar implementation for Monte Carlo replication of the serial-line discrete-event simulation.
- `test_manual_line_des.py` — deterministic, state-accounting, and reproducibility regression tests for the DES.
- `CHANGELOG.md` — summary of the corrected Monte Carlo/DES methodology, equations, example, and implementation.
- `REFERENCE_AUDIT.md` — verification record for the principal refereed sources.

## Integration in the Production-Book project

1. Copy `Ch_Manualk_Assembly_lines.qmd` to the project's `Chapters/` folder.
2. Copy the contents of `figures/` to the project-level `figures/` folder.
3. Merge `references-manual-assembly-lines.bib` into the project-level bibliography, removing duplicate keys if needed.
4. Add `Chapters/Ch_Manualk_Assembly_lines.qmd` to the chapter list in `_quarto.yml`.
5. Render the entire Quarto book so chapter, figure, table, equation, algorithm, and exercise cross-references resolve.

## Design notes

- Chapter key: `mal`; cross-reference labels use the `mal` prefix.
- The requested filename retains `Manualk` exactly as specified; the displayed chapter title uses the correct phrase “Manual Assembly Lines.”
- The chapter distinguishes average-demand satisfaction from percentile or per-shift service-level requirements.
- The corrected simulation section distinguishes one DES trajectory from the Monte Carlo replication layer; defines terminating and steady-state runs; implements blocking after service and zero-buffer direct handoff; and separates installed buffer capacity, expected waiting WIP, and total line WIP.
- The reference simulation requires Python with NumPy and SciPy.
- Run `python -m unittest -v test_manual_line_des.py` from this folder to repeat the DES regression tests.
- The numerical size bands for method selection are explicitly labeled as practical starting rules, not theoretical cutoffs.
- Figures use monochrome patterns and direct labels so color is not required to interpret them.

## Validation

The source was checked for missing bibliography keys, broken local figure paths, unmatched fenced code blocks, and placeholder text. The simulation code passed deterministic special-case tests and a stochastic replication run. A Pandoc HTML parse with cite processing completed; Quarto-specific cross-references should be validated by rendering in the destination book project.
