# Ch_Bottleneck_Models package

## Contents

- `Ch_Bottleneck_Models.qmd` - Quarto chapter source; no YAML front matter.
- `references-bottleneck-models.bib` - verified BibTeX records used by the chapter.
- `REFERENCE_AUDIT.md` - verification trail for refereed papers and foundational sources.
- `figures/` - five original, accessible chapter figures.
- `make_figures.py` - reproducible figure-generation script.

## Integration into Integrated Production Systems

1. Copy `Ch_Bottleneck_Models.qmd` to `Chapters/Ch_Bottleneck_Models.qmd`.
2. Copy the five PNG files to the book's `figures/` folder. The chapter already references them as `figures/bnm-*.png`.
3. Append the entries from `references-bottleneck-models.bib` to the root `references.bib` after checking for duplicate keys.
4. Add `Chapters/Ch_Bottleneck_Models.qmd` to the `chapters:` list in `_quarto.yml`.
5. Render the complete book so chapter numbering, citations, and cross-references resolve.

## Design conformance

- Chapter key: `bnm`.
- First line is the labeled chapter heading; there is no chapter-level YAML.
- All section, definition, example, exercise, equation, table, and figure labels use the `bnm` prefix.
- Concept modules follow the established sequence: plain-language explanation, formal definition, importance, Industrial Engineering relevance, implementation, worked example, collapsed solution, common mistakes, retrieval practice, explain-it-simply prompt, and further reading.
- Exercises include Level 1 (Recall), Level 2 (Apply), and Level 3 (Analyze/Design).
- Every figure has a caption and `fig-alt` text.

## Source use

The uploaded OPT slides and Gramdi pipe transcript informed the chapter's pedagogical framing. The chapter does not copy their diagrams. It uses original figures and supports technical claims with the verified literature in `REFERENCE_AUDIT.md`.
