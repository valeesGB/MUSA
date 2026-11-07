<p align="center">
  <img src="assets/musa-logo.svg" alt="MUSA" width="480">
</p>

<h1 align="center">Multimodal Understanding and Sound Arrangement</h1>

MUSA is a project for assisted music production through multimodal retrieval over
audio libraries. Its broader direction connects sound discovery, composition,
and DAW control through REAPER and the Model Context Protocol (MCP).

The current focus is a reusable **Python retrieval engine and CLI**: search for
audio loops using English descriptions and explicit musical constraints, such as
instrument role, tempo, and key. The library will combine audio representations
and text metadata; the first interface will accept text and structured constraints.

## Current state

Dataset ingestion and catalog generation are implemented for the Freesound Loop
Dataset (FSLD). The [recorded download run](docs/experiments/2026-11-05-fsld-download.md)
contains a 400-loop proxy (100 per role) and 9,486 full-library WAV files with
archive, audio, and catalog integrity checks. The [catalog audit](docs/experiments/2026-11-05-fsld-catalog-audit.md) records
annotation provenance, separate key corrections and conservative per-field
evaluation eligibility; musical correctness remains independently unvalidated.

Cached CPU acoustic descriptors are implemented and [verified on all 400 proxy loops](docs/experiments/2026-11-05-acoustic-descriptors.md). [Resumable CLAP extraction and exact dense retrieval](docs/experiments/2026-11-05-dense-retrieval.md) are verified on all 400 proxy loops; strict hybrid retrieval and the JSON CLI are [verified](docs/experiments/2026-11-05-engine-cli.md); automatic benchmark evaluation is [verified on the proxy](docs/experiments/2026-11-05-proxy-evaluation.md) and [scaled to the full library](docs/experiments/2026-11-05-full-library-evaluation.md). See the [reproduction guide](docs/design/retrieval-reproduction-v1.md) for the complete end-to-end workflow. The
[retrieval roadmap](docs/roadmaps/RM-001-multimodal-retrieval.md) completed through:

1. Audit catalog annotations and define query/result contracts.
2. Extract cached acoustic descriptors and audio-text embeddings.
3. Combine semantic search, lexical search, and explicit musical filters.
4. Evaluate automatically on the proxy, then scale to the full library.

[CLAP encoder settings](docs/design/clap-candidate-v1.md) are validated and frozen; BM25 and rank fusion are [adopted](docs/design/lexical-fusion-v1.md); the [CPU acoustic baseline](docs/design/acoustic-descriptors-v1.md) is fixed. Automatic evaluation covers constraints and annotation-based
checks; perceived stylistic relevance remains unvalidated. LLM query
interpretation, reference-audio queries, composition, and REAPER integration are
longer-term work beyond the first retrieval deliverable.

## Getting started

Use Python 3.11 or newer. With `uv` installed, run from the repository root:

```sh
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev,audio]"

# Run implementation checks
pytest tests

# Download audio and build the 400-loop proxy catalog
python scripts/download_proxy_dataset.py --quota-per-role 100 --seed 42
```

The download command fetches external dataset files. Raw audio and shared
annotations live under `data/raw/fsld/`; generated CSV and Parquet catalogs live
under `data/processed/`. See the [dataset notes](docs/datasets/fsld.md) for layout,
provenance, and known limits.

## Repository layout

| Path | Contents |
| --- | --- |
| `src/musa/` | Python implementation and data pipelines |
| `tests/` | Implementation checks |
| `scripts/` | Repeatable ingestion, analysis, and figure commands |
| `assets/` | MUSA branding and architecture diagrams |
| `docs/` | Scope, design, data notes, experiments, and execution plans |
| `thesis/` | LaTeX documentation and manuscript sources |

## Project documentation

Start with the [knowledge base](docs/README.md), [current status](docs/status.md),
and [confirmed scope](docs/context.md). Explore the
[retrieval design](docs/design/index.md), [datasets](docs/datasets/index.md),
[evaluation plans](docs/evaluation/index.md), and
[recorded runs](docs/experiments/index.md). Planned work is tracked in the
[roadmap](docs/roadmaps/index.md) and [task](docs/tasks/index.md) registries.

For manuscript builds and exports, see the [writing documentation](docs/manuscript/index.md).
Coding agents should read [AGENTS.md](AGENTS.md) before making changes.

## Default semantic evaluator

The default evaluator is now **MOSS with the simpler single-audio relevance task**:
no-match, partial-match, strong-match or insufficient evidence, plus a brief audible
reason. It is an operational choice for exploratory comparison, not validated
human relevance ground truth; earlier diagnostic failures remain recorded.

Use the isolated MOSS environment and frozen pool prepared by TASK-017:

```sh
export UV_PROJECT_ENVIRONMENT="$HOME/.cache/musa-moss-venv"
# Prepare/review inputs, then run one full MOSS replica on each GPU.
uv run --no-sync python scripts/run_judges.py prepare
uv run --no-sync python scripts/run_judges.py run
uv run --no-sync python scripts/run_judges.py summarize --artifact output/judges/default-v2.1/moss/public.json --report output/judges/default-v2.1/moss/report.md
uv run --no-sync python scripts/run_judges.py verify output/judges/default-v2.1/moss/public.json
```

The benchmark compares frozen A/B/D top-five outputs over the ten development/pilot
queries, keeps all150 ranked slots/exclusions, and quarantines the final split.
Identical query/audio units are judged once and reused across rank memberships.
Ten cross-GPU checks test replica label consistency. Workers keep models resident
for their assigned requests and exit after the run; this does not install a
persistent network service. Loading and parallel wall time are recorded separately.
[Task and setup](docs/tasks/TASK-025-moss-default-benchmark.md).

Explicit legacy `--plan` executions (or `--legacy`) retain complex schemas and
final-go checks. Reproduce historical configurations at their recorded commits;
new defaults do not reinterpret old failures or receipts.

## Optional CLAP validation

TASK-005's [adopted encoder protocol](docs/design/clap-candidate-v1.md) provides a small
reproducible smoke test and portable CPU query compatibility check. GPU acceptance
is complete; full-proxy extraction and retrieval remain TASK-006.
Use a separate Python 3.12 environment to avoid changing the acoustic environment:

```sh
uv venv --python 3.12 .venv-clap
uv pip sync --python .venv-clap/bin/python requirements/clap.lock
uv pip install --python .venv-clap/bin/python --no-deps -e .
mkdir -p data/models/clap
curl -L --fail -o data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  https://huggingface.co/lukewys/laion_clap/resolve/b3708341862f581175dba5c356a4ebf74a9b6651/music_audioset_epoch_15_esc_90.14.pt
.venv-clap/bin/python scripts/validate_clap.py \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output-dir data/processed/clap_gpu_1
# Repeat with output directory data/processed/clap_gpu_2, then compare:
.venv-clap/bin/python scripts/validate_clap.py \
  --compare-bundles data/processed/clap_gpu_1 data/processed/clap_gpu_2
# Check the transferred bundle on CPU:
.venv-clap/bin/python scripts/validate_clap.py \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --verify-cpu data/processed/clap_gpu_1
```

The first model construction downloads the pinned tokenizer and configuration.
`--device cpu` permits CPU development checks and explicitly leaves GPU acceptance
pending. Default CUDA runs require both workstation RTX A6000 GPUs to enumerate
and allocate successfully. See the [GPU experiment record](docs/experiments/2026-11-05-clap-gpu-validation.md)
for measured results and limitations.

## Search the proxy

Use the pinned CLAP environment for semantic queries. Set `BUNDLE` to the completed
portable directory from `scripts/extract_embeddings.py` and `MUSA_ROOT` to the
checkout containing the unchanged `data/` tree:

```sh
export BUNDLE=/path/to/proxy-bundle
export MUSA_ROOT=/path/to/musa
printf '%s\n' '{"text":"warm analog bass loop"}' > /tmp/semantic.query.json
printf '%s\n' '{"text":"warm analog bass loop","role":"bass","bpm":{"target":120,"tolerance":0.04}}' > /tmp/constrained.query.json
printf '%s\n' '{"role":"bass","bpm":{"target":99999,"tolerance":0}}' > /tmp/impossible.query.json

.venv-clap/bin/python scripts/retrieve.py --bundle "$BUNDLE" \
  --audio-root "$MUSA_ROOT" --query /tmp/constrained.query.json \
  --checkpoint "$MUSA_ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt"
# Repeat with /tmp/semantic.query.json; impossible requests need no encoder:
python scripts/retrieve.py --bundle "$BUNDLE" --audio-root "$MUSA_ROOT" \
  --query /tmp/impossible.query.json
```

The command returns a validated JSON Response with ranked paths, scores,
provenance and independent constraint diagnostics. Impossible requests return zero
results; constraints are never relaxed. Use `--query -` for stdin and
`--dense-only` to disable lexical fusion while preserving constraints. Optional
acoustic filtering accepts `--descriptor-manifest PATH` and, when separate,
`--descriptor-input-root PATH` pointing to its original sample artifacts.
Errors exit 2 with an actionable stderr message. Installed environments also
provide `musa-retrieve`; `python -m musa.retrieval.cli` is equivalent.

```python
from pathlib import Path
from musa.retrieval import Query, RetrievalEngine
from musa.retrieval.clap import ClapEncoder

engine = RetrievalEngine(Path("/path/to/proxy-bundle"), Path("/path/to/musa"),
    encoder=ClapEncoder(Path("data/models/clap/music_audioset_epoch_15_esc_90.14.pt")))
query = Query(text="warm analog bass loop", role="bass", top_k=5)
response = engine.retrieve(query)
print(response.model_dump_json(indent=2))
```

Reuse one engine/encoder across queries. `verify_encoder()`, `encode_query(query)`
and `retrieve(query, query_vector=vector)` support separate initialization,
encoding and ranking measurements. See [API details](docs/design/engine-cli-v1.md)
and [actual proxy verification](docs/experiments/2026-11-05-engine-cli.md).

## Reproduce retrieval and evaluation

The [retrieval reproduction guide](docs/design/retrieval-reproduction-v1.md)
connects isolated environment/model preparation, audited samples, CPU descriptors,
resumable GPU embeddings, checksummed transfer/import, exact indexing and CLI
queries to the frozen proxy/full evaluator. It also assesses roadmap completion
against evidence. Final full-library findings remain pending TASK-012; artifact
integrity and constraint compliance do not validate perceived relevance.

## Standalone FIGMA comparison

[TASK-026's protocol](docs/evaluation/figma-retrieval-v1.md) compares official
FIGMA text retrieval over the same full library with frozen A/B/D ranks on ten
non-final queries. It uses a separate uv environment, resumable extraction and
fresh blinded simpler-MOSS labels under union split ownership. See the
[experiment and reproduction commands](docs/experiments/2026-11-07-figma-retrieval.md).
This comparison preserves retrieval defaults and the final-study gate.
