# Manuscript and diagram exports

## State

Historical reproduction instructions from 2026-11-02, requiring page rechecking.
No PDFs were built, exported or visually checked during this migration.

## Updated

2026-11-05.

## Related records

[Manuscript index](index.md), [original note](../archive/2026-11-02-multimodal-retrieval.md),
[current status](../status.md), and [outline](outline.md).

## Build and locate pages

Run `make thesis` at the repository root. The diagrams reuse individual SVG
icons converted by `make figures`; layout and text remain native TikZ.
The active assembly is [main.tex](../../thesis/main.tex); the abstract is also
available as [a separate source](../../thesis/chapters/00-abstract.tex).

Inspect the rebuilt PDF and locate the intended pages before extracting them.
The later decision log reports removing the abstract from the main assembly,
so the old extraction indices must not be reused without checking inclusion.
TODO: document a current standalone-abstract build/export command when that
workflow is next needed.

## Historical extraction details

The original note recorded `output/pdf/multimodal-retrieval.pdf` as an export of
thesis PDF pages 5–6, using `pypdf.PdfWriter.add_page` with zero-based indices
4 and 5. It recorded the full five-page abstract export using indices 1 through
5. These indices are historical, not current page locations or verified artifacts.

That workflow excluded `/Annots` so the exported pages did not carry
document-level links, retaining source content streams and extractable text.
After locating pages again, verify exported page count, content, text extraction
and visual appearance. Record the command and actual page selection with the
export evidence; do not infer current page positions from the old build reports.
