# Current status

## State

Historical status snapshot taken before the documentation reorganization.
The body is retained with only local Markdown destinations rebased. Contradictory
counts, background-download messages, page counts, annotation claims and old
paths describe prior reports, not current guidance. See [current status](../status.md),
[download evidence](../experiments/2026-11-05-fsld-download.md), and
[open annotation audit](../tasks/TASK-001-catalog-audit.md).

## Updated

2026-11-05 (archived).

## Related records

[Archive index](index.md) and [migration record](../experiments/2026-11-05-docs-reorganization.md).

## Original log

## State

Structured roadmap/task memory is established; browse the
[roadmap registry](../roadmaps/index.md) and [task registry](../tasks/index.md).
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md) preserves the retrieval roadmap
as a draft. [TASK-001](../tasks/TASK-001-catalog-audit.md) is `todo`; no retrieval
implementation or annotation audit has been completed under that roadmap.

Both FSLD datasets are downloaded and verified in this checkout as of 2026-11-05. The proxy contains 400 WAV loops (100 per role; 449,745,014 bytes) in `data/raw/fsld/proxy/audio/`. The full archive is retained at `data/raw/fsld/full/FSL10K.zip` (8,841,802,341 bytes), with all 9,486 WAV loops extracted into `full/audio/` (11,022,096,148 bytes). Both CSV/Parquet catalogs in `data/processed/` resolve to local audio files. Published archive MD5 checksums, extracted audio CRCs, proxy SHA-256 identifiers, and proxy/full byte comparisons all passed. See [download notes](../experiments/2026-11-05-fsld-download.md) and the ignored local report `data/processed/fsld_download_verification.json`. A Python 3.12.14 `.venv` is installed, and all six existing tests passed. The previous manuscript build report is 32 pages; LaTeX was not changed or rebuilt during this download task.

## Completed

- Saved RM-001, created TASK-001, and added reusable templates, registries, and
  save/retrieval instructions on 2026-11-05. Confirmed retrieval scope and
  evaluation constraints are recorded in context; technical defaults remain proposals.

- Restored both datasets on 2026-11-05 after finding this checkout had none
  of the previously reported local data or Python environment. Downloaded the
  proxy with quota 100/role and seed 42, shared annotations/metadata, and the
  full archive; extracted all 9,486 full WAV files. Added and successfully ran
  `scripts/verify_fsld_datasets.py`; recorded commands, source checksums,
  measured sizes, and verification limits in [download notes](../experiments/2026-11-05-fsld-download.md).
  All dataset artifacts and installation metadata remain ignored by Git.

- Downloaded and verified complete FSLD production dataset:
  - Completed download of `FSL10K.zip` (8.84 GB / 8,841,802,341 bytes) into `data/raw/fsld/full/` via `scripts/download_full_dataset.py`.
  - Maintained both datasets simultaneously: 400-loop lightweight proxy dataset (`data/raw/fsld/proxy/audio/`) for rapid local prototyping and full 9,486-loop archive (`data/raw/fsld/full/FSL10K.zip`) for full-scale benchmarking.

- Reorganized data folder for dual proxy & full dataset management:
  - Structured `data/raw/fsld/` into distinct `proxy/` and `full/` subtrees while sharing common ground-truth annotations (`annotations/`), master catalog (`metadata.json`), and binary central directory cache.
  - Relocated the 400 proxy loops to `data/raw/fsld/proxy/audio/` and updated `fsld_proxy_catalog.parquet` and `.csv` paths accordingly.
  - Implemented `FSLDFullPipeline` in `src/musa/data/pipeline.py` and `scripts/download_full_dataset.py`, adding `download_file_resumable` to `ZenodoClient` to support resuming multi-gigabyte downloads over HTTP Range.
  - Pre-generated the master full catalog (`data/processed/fsld_full_catalog.parquet` and `.csv`) with 9,486 entries, linking expert annotations, inferred instrument roles, BPM ground-truth, and BM25 text tags.
  - Launched background download of the full 8.84 GB `FSL10K.zip` archive into `data/raw/fsld/full/` with progress tracking and automatic resume capability.


- Integrated Minecraft font and Julian Gough's End Poem into thesis acknowledgments:
  - Created dedicated chapter file `thesis/chapters/00-acknowledgments.tex`.
  - Installed and configured the dafont Minecraft font (`thesis/fonts/Minecraft.ttf`) for TeX: generated TeX Font Metric (`minecraft.tfm`), custom character encoding (`minecraft.enc`), and NFSS font definition (`t1minecraft.fd`), with dual-engine support for pdfLaTeX and XeLaTeX/LuaLaTeX.
  - Typeset Julian Gough's Minecraft End Poem (CC0) in authentic centered two-voice dialogue: Speaker 1 in Dark Aqua (`#007575`) and Speaker 2 in Dark Green (`#1A752C`), with player name set to `Valees_` (with `\catcode`\_=12` scoping to ensure literal underscores render natively without TeX math mode collisions) and styled glitched thoughts (`\mcglitch`).
  - Added the acknowledgments chapter to `\frontmatter` in `thesis/main.tex` with `\markboth` and table of contents inclusion (`Ringraziamenti`).
  - Verified clean compilation with `make thesis`, producing `thesis/build/main.pdf` (32 pages).

- Implemented MUSA data engineering pipeline for FSLD proxy dataset:
  - Built `src/musa/data/zenodo_client.py`: enables selective HTTP Range requests to remotely parse the central directory of the 8.84 GB `FSL10K.zip` archive on Zenodo (record `3967852`) and decompress only the needed `.wav` and metadata files with exponential backoff and rate limit handling.
  - Built `src/musa/data/fsld_loader.py`: parses and consolidates 4,420 raw annotation records across multiple annotators into 2,936 verified unique sounds, applying majority voting and consensus rules on well-cut and tempo annotations.
  - Built `src/musa/data/sampler.py`: implements stratified deterministic sampling (seed=42) balancing the dataset into exactly 100 loops for each musical role (`bass`, `drums`, `keys`, `lead`).
  - Built `src/musa/data/catalog.py`: computes SHA-256 audio hashes, formats musical keys, constructs text search tags, and exports the catalog into `data/processed/fsld_proxy_catalog.parquet` and `.csv`, strictly implementing Section 4 of `docs/experiments/datasets.md`.
  - Built `src/musa/data/pipeline.py` & `scripts/download_proxy_dataset.py`: created an automated CLI command with progress tracking (`tqdm`), worker concurrency, and atomic caching.
  - Added unit test suite in `tests/` (`test_schemas.py`, `test_sampler.py`, `test_zenodo_client.py`), passing with 100% success.
  - Downloaded 400 pristine 44.1 kHz `.wav` loops (430 MB total) to `data/raw/fsld/audio/` without requiring an 8.84 GB full download. Configured `.gitignore` to prevent any audio or binary dataset files from polluting git.

- Reduced vertical distance between MUSA logo and title text:
  - Nested the logo inside the local `\singlespacing` title block with tightened negative spacing (`\\[-0.15cm]`), dropping the vertical distance from 94px to 27px to match the interline title spacing (19px).
  - Recompiled `thesis/build/main.pdf` (26 pages) and refreshed screenshots in artifact.

- Refined frontispiece title spacing and logo scale:
  - Scaled MUSA vector logo down from `4.8em` to a balanced `3.0em` positioned directly over the title.
  - Reduced interline spacing between the two title rows (`Multimodal Understanding` and `and Sound Arrangement`) by applying local `\singlespacing` with `\fontsize{26}{30}\selectfont`, closing the interline gap by ~72%.
  - Recompiled `thesis/build/main.pdf` (26 pages) and refreshed screenshots in artifact.

- Re-positioned and enlarged MUSA logo on frontispiece:
  - Placed the vector MUSA logo directly above the title (`height=4.8em`).
  - Removed colon/semicolon punctuation between logo and title text.
  - Formatted the title as two clean, balanced lines (`Multimodal Understanding` / `and Sound Arrangement`) at 26pt bold.
  - Recompiled `thesis/build/main.pdf` (26 pages) and refreshed screenshots in artifact.

- Standardized frontispiece typography and finalized thesis metadata:
  - Formatted title lockup at 26pt bold with vector MUSA logo inline, wrapping cleanly to two left-aligned lines (`[MUSA] : Multimodal Understanding / and Sound Arrangement`).
  - Standardized font hierarchy: 26pt bold for title, 17pt bold for subject and candidate/supervisor names, 14pt regular for administrative labels.
  - Set course to *Elementi di Intelligenza Artificiale*.
  - Added *Relatore: Prof. Giancarlo Sperlì* and *Candidato: Valerio Lisita (matr. N46006910)* in balanced side-by-side minipages.
  - Set *Anno Accademico 2025/2026*.
  - Removed `\input{chapters/00-abstract}` from `thesis/main.tex` assembly.
  - Verified compilation of `thesis/build/main.pdf` (26 pages) and refreshed screenshots in artifact.

- Simplified thesis title lockup: updated `thesis/main.tex` and `thesis/chapters/00-abstract.tex` to display exclusively `[MUSA logo] : Multimodal Understanding and Sound Arrangement` on a single line, exactly mirroring the OLMo paper format. Recompiled `thesis/build/main.pdf` (31 pages) and refreshed screenshots in `docs` and artifact.

- Fixed title layout arrangement and logo bounds: resolved the SVG `viewBox` clipping on the outer curves of the letters **M** and **A** in `assets/musa-logo.svg` by adding balanced safety padding (40px horizontal, 30px vertical). Re-rendered vector PDF and PNG assets, and recompiled `thesis/build/main.pdf` (31 pages). Updated high-resolution screenshots in `docs` and artifact.

- Fixed title page paragraph spacing syntax in `thesis/main.tex` (replaced invalid `\\[0.8cm]` after `\par` with `\vspace{0.8cm}`) and wrapped descriptor table in `thesis/chapters/03-architecture.tex` with float and label `tab:retrieval-descriptors`. Validated clean `make thesis` compilation producing `thesis/build/main.pdf`.

- Styled the thesis title page in `thesis/main.tex` and abstract header in `thesis/chapters/00-abstract.tex` with the MUSA vector logo lockup aligned with the thesis title in the style of the OLMo research paper (`[Logo] : <Title>`). Converted `assets/musa-logo.svg` to vector PDF and PNG, and added `sips` conversion fallback in `Makefile`.

- Vectorized and imported the MUSA logo into `assets/`: generated clean SVG assets (`assets/Rounded Magenta Lyre MUSA Logo.svg` and `assets/musa-logo.svg` with tight 1542x481 viewBox; `assets/musa-logo-fullcanvas.svg` with full 2172x724 canvas). Extracted vector paths separating the two-tone palette (`#d71c7b` for "MU" and `#ee4490` for "SA") and validated vector fidelity and PDF compilation via `rsvg-convert`.

- Integrated the 5-chapter outline into the LaTeX manuscript: modularized `thesis/main.tex` to include `chapters/01-introduction.tex`, `chapters/02-background.tex`, `chapters/03-architecture.tex` (incorporating descriptor tables), `chapters/04-experiments.tex` (10-page experimental evaluation and ablation setup), and `chapters/05-conclusions.tex`.

- Created comprehensive thesis outline in `docs/thesis-outline.md`, budgeted for 40 total pages of main content including exactly 10 pages for the experimental chapter (evaluating FSLD, librosa/technical constraints, IR metrics, 4-way ablation, and REAPER DAW workflow).

- Modularized experimental documentation: isolated the active core metrics (technical/librosa constraints, IR metrics, and latency) in `docs/experiments/retrieval-metrics.md`, marked ensemble coherence as future work, and created a dedicated protocol for the ablation study in `docs/experiments/ablation-study.md`.

- Specified datasets and local catalog schema in `docs/experiments/datasets.md`, setting FSLD as the primary starter dataset with an initial 200–500 loop subset for rapid local prototyping without manual slicing friction.

- Imported `assets/MUSA-rag-architecture.excalidraw` from `Projects/thesis`
  (replacing `assets/.gitkeep`) and updated `README.md`.

- Removed the “Visione generale del sistema” heading and made the MUSA
  subtitle and introduction technical: offline indexing, structured queries,
  hybrid retrieval and DAW control through MCP.
  Rebuilt and refreshed the standalone PDF.

- Adopted the user-approved name “MUSA” (Multimodal Understanding and Sound
  Arrangement), updated the heading, contents entry and standalone PDF.

- Removed the visible “Abstract” heading and changed its table-of-contents
  entry to “SONORA”. Suggested “TIMBRA” as an alternative name; not adopted.

- Renamed the abstract to “SONORA”, with the subtitle “Agente per la produzione
  musicale assistita usando RAG multimodale”; rebuilt and refreshed its PDF.

- Added the abstract title “Produzione musicale assistita con recupero
  multimodale” and two sections: general system overview with the pipeline;
  indexing and retrieval explanation with the two detailed diagrams.
- Removed explicit thesis-focus wording from the pipeline legend and caption.
  The abstract now spans five pages (i–v); exports and visual QA were refreshed.
- Moved both retrieval diagrams into the abstract after the general pipeline,
  without duplicating them in the retrieval chapter. The abstract now spans
  initially four pages; its former two-page limit was explicitly removed.
- Refreshed `output/pdf/abstract.pdf` and the separate two-diagram
  export. The retrieval chapter retains the explanations and descriptor table.
- Highlighted analysis, indexing and retrieval with amber borders in the
  abstract pipeline.
- Redesigned both retrieval diagrams with separate SVG icons, short labels,
  descriptor tiles and explicit parallel search branches. Moved extended field
  definitions to `thesis/tables/retrieval-descriptors.tex` and operational notes
  to the retrieval chapter. Shared styling: `thesis/figures/retrieval-style.tex`.
- Refreshed both exported PDFs after build and visual QA.
- Added a proposed retrieval chapter with two detailed TikZ diagrams: library
  ingestion, sound descriptors and catalog structure; query interpretation,
  filtering, vector/lexical retrieval, fusion and top-k selection.
- Added verified librosa and CLAP bibliography entries and source/design notes
  in `docs/literature/multimodal-retrieval.md`. Model and extraction choices
  remain proposals requiring evaluation.
- Exported the two new diagrams to `output/pdf/multimodal-retrieval.pdf`.
  `make thesis`, visual review and the two-page abstract check passed.
- Initially exported two abstract pages; the current export includes all five.
- Initially fitted the abstract and pipeline into two pages: text on page i,
  diagram and caption on page ii. Used local 12 pt text with 1.1 line spacing;
  preserved the prose and the SVG icons. `make thesis` and visual review passed.
- Replaced the single SVG diagram with a native TikZ layout in
  `thesis/figures/pipeline.tex` and nine individual SVG icons in
  `thesis/figures/icons/`, following the user's clarification.
- The pipeline covers library preparation, retrieval, composition, MCP, REAPER,
  and feedback. Text, cards, and arrows are editable directly in LaTeX.
- Included the existing abstract in `main.tex` and corrected its unsupported
  `abstract` environment for `extbook`.
- `make thesis` converts only the icons to vector PDFs under
  `thesis/build/figures/icons/` using `rsvg-convert` (librsvg).
  Build and visual figure-page review completed.
- Added root-level `assets/` with a `.gitkeep` placeholder.
- Consolidated the title page, dedication, introduction, chapters, and conclusion
  into `thesis/main.tex`; removed their separate top-level `.tex` files and unused
  `metadata.tex`. Added `main.pdf` to `.gitignore` and stopped tracking the PDF.
- Rebuilt the current template with `make thesis` on 2026-11-02 after installing
  missing TeX packages in the local user tree and correcting the preamble's
  double-spacing command to `\doublespacing`.
- Separated implementation, manuscript source, and project memory.
- Added agent instructions and VS Code LaTeX configuration.
- Added placeholder chapters, metadata, and bibliography storage.
- Build validation: `make thesis` produces `thesis/build/main.pdf`; the template
  has a non-blocking lipsum warning about Latin hyphenation.

## Next actions

1. Begin [TASK-001](../tasks/TASK-001-catalog-audit.md): audit both FSLD catalogs and
   annotation provenance before using labels for retrieval evaluation.
2. Define query/result contracts, then follow the feature extraction, dense
   baseline, hybrid retrieval, and evaluation milestones in
   [RM-001](../roadmaps/RM-001-multimodal-retrieval.md).
3. Confirm remaining research questions and university requirements.

## Blockers

No dataset download or verification blockers. Research-specific open choices
remain documented in `docs/context.md` and the experiment protocols.
