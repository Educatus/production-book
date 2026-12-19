# Validation report

Validation date: 2026-12-09

- QMD structure: 859 lines, approximately 6,610 words.
- Bibliography: 19 records; all 19 keys are cited; no duplicate keys.
- Cross-references: 53 unique labels; no duplicate labels; all in-chapter references resolve to a declared label.
- Figures: five referenced PNGs exist, have accessible `fig-alt` text, and passed image decoding and visual contact-sheet review.
- Parsing: Pandoc 3.6.4 successfully produced HTML and LaTeX after Quarto cross-reference tokens were neutralized for the citeproc-only test.
- Citation processing: no unresolved bibliography warnings in the sanitized citeproc test.
- Reproducibility: `make_figures.py` compiles and regenerates all figures.
- Placeholder scan: no TODO, TBD, template placeholder, or lorem ipsum text.

## Environment limitation

The Quarto executable was not installed in the validation container, so a native Quarto book render could not be run here. A full project-level render remains required after integration to resolve chapter numbering and book-wide cross-references.
