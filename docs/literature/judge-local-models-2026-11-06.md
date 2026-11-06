# Local direct-audio judge candidates

## State

Verified primary-source survey, accessed 2026-11-06. Shortlist and resource
estimates are proposals; no candidate was downloaded or executed. Local resource
observations below are a read-only inventory, not inference acceptance evidence.
This note contributes the local family to TASK-015; it is not an exhaustive
ranking of available models or a final judge adoption.

## Updated

2026-11-06.

## Related records

[TASK-015](../tasks/TASK-015-judge-survey.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[Qwen2-Audio source summary](qwen2-audio.md), [literature index](index.md).
Manuscript integration: TODO after empirical study evidence.

## Comparison

All three accept audio plus a textual instruction and return text. Music task
coverage motivates testing; it does not establish reliable ratings of short,
isolated loops, production usability, exact BPM/key or human agreement.

| Candidate and proposed immutable revision | Music/non-speech evidence | Input envelope | License/access | Resources and pilot disposition |
| --- | --- | --- | --- | --- |
| `Qwen/Qwen2-Audio-7B-Instruct` at `0a095220c30b7b31434169c3086508ef3ea5bf0a` | Official repository includes AIR-Bench sound and MusicCaps-based music evaluation; reported initial-framework results may fluctuate after HF conversion. | Pinned processor: 16 kHz, 30-second/480,000-sample feature window; text configuration 8,192 positions. Treat longer clips as unsupported until an explicit segmentation policy is frozen. | Card declares Apache-2.0; public, ungated API response. | 16.79 GB safetensors on disk. First pilot candidate: relatively simple audio-to-text path. Actual GPU memory/latency TODO. [Card/config](https://huggingface.co/Qwen/Qwen2-Audio-7B-Instruct/tree/0a095220c30b7b31434169c3086508ef3ea5bf0a), [official evaluation](https://github.com/QwenLM/Qwen2-Audio#evaluation). |
| `Qwen/Qwen2.5-Omni-7B` at `ae9e1690543ffd5c0221dc27f79834d0294cba00` | Card includes music categories in OmniBench/MMAU and MusicCaps caption evaluation. | Processor declares 16 kHz, 300-second/4,800,000-sample window; thinker text configuration 32,768 positions. This is configuration evidence, not validated maximum duration for every combination of inputs. | Pinned LICENSE is Apache-2.0; public, ungated API response. | 22.36 GB safetensors. Text-only output can disable talker; card describes approximately 2 GB saved. Reserve comparison: extra multimodal/output machinery complicates a small first pilot. [Pinned source](https://huggingface.co/Qwen/Qwen2.5-Omni-7B/tree/ae9e1690543ffd5c0221dc27f79834d0294cba00). |
| `nvidia/audio-flamingo-3-hf` at `7d4bae64ee29878af6504ae6f6bb3e40492838ad` | Card explicitly covers speech, sound and music; lists music training/testing datasets. | 16 kHz processor, 30-second windows; card allows 10 minutes, truncates longer audio and specifies 16,000 input text tokens. Config context length is 32,768, which is not a replacement for the card's input text limit. | NVIDIA OneWay Noncommercial License; use limited to noncommercial research. Public, ungated API response. | 33.39 GB safetensors; card test hardware A100 80 GB, not a minimum requirement. Second pilot candidate conditional on compatible isolated runtime and research-use terms. [Pinned source](https://huggingface.co/nvidia/audio-flamingo-3-hf/tree/7d4bae64ee29878af6504ae6f6bb3e40492838ad). |

Disk bytes are sums of `.safetensors` sibling sizes returned by the official
Hugging Face model API with `?blobs=true`, expressed as decimal GB. They are not
VRAM estimates; stored dtype, runtime dtype, activations, KV cache, batch size
and attention implementation change inference memory. All selected revisions
were resolved from the API's `sha` field on the access date. Recheck availability
before downloading and preserve these revisions instead of following `main`.

The Omni card's 31.11/41.85/60.19 GB BF16 table concerns **15/30/60-second video**,
with Flash Attention 2 and an additional practical-memory caveat. It must not be
reported as measured audio-only memory or as evidence that long audio fits one
A6000. The AF3 configuration identifies Transformers `5.0.0rc1`; this is serialization
metadata, not a tested dependency lock.

## Primary-source verification

In addition to reading the cards and official Qwen repository above, the survey
fetched the following small files directly from each pinned HF revision:

- Qwen2-Audio: `preprocessor_config.json`, `config.json`, `README.md`.
- Qwen2.5-Omni: `preprocessor_config.json`, `config.json`, `README.md`, `LICENSE`.
- AF3 HF: `processor_config.json`, `config.json`, `README.md`,
  `static/NVIDIA_OneWay_Noncommercial_License.docx` (read its XML text).

[AF3 license](https://huggingface.co/nvidia/audio-flamingo-3-hf/blob/7d4bae64ee29878af6504ae6f6bb3e40492838ad/static/NVIDIA_OneWay_Noncommercial_License.docx)
section 3.3 defines its permitted use as noncommercial research; redistribution
also carries attribution/license obligations. The HF conversion and original
`nvidia/audio-flamingo-3` repository are distinct artifacts: do not substitute
one silently. No paid provider or inference endpoint was called.

## Read-only workstation inventory

Observed 2026-11-06 in the existing MUSA checkout, using `nvidia-smi`, `free -h`,
`df -h /home /tmp`, cache directory listings, and Python package metadata through
`uv run --no-sync`. Values are transient:

| Resource | Observation |
| --- | --- |
| GPUs | Two NVIDIA RTX A6000, each 49,140 MiB total; 48,593 and 48,584 MiB free |
| Host memory | 251 GiB total, 224 GiB available |
| Project/home filesystem | Approximately 1.1 TiB free |
| `/tmp` | tmpfs, 125 GiB free; avoid persistent weight storage here |
| Existing environment | PyTorch 2.5.1, Transformers 4.51.3; `accelerate` not listed by inspected metadata |
| Project models | `data/models/clap`, approximately 2.2 GB total |
| HF cache | Approximately 292 GB; none of the three candidate repository directories present |

The inspected cache contains text/other multimodal models, including Qwen3.5,
Qwen3.6 and Gemma models. A directory name does not demonstrate audio-input
support, complete weights or suitability as a music judge; none is adopted here.
These checks inspected names and aggregate sizes, not credentials or user data.

Inference feasibility is **plausible, unverified**. One A6000 is a reasonable
initial target for one short candidate at a time; two cards provide a potential
sharding fallback, not one unified 96 GB allocation. Runtime smoke checks must
measure peak VRAM, loading, supported attention kernels, preprocessing, structured
output and failures. Preserve the retrieval environment: create an isolated
`uv` environment and lock the tested judge dependencies later in TASK-019.

## Pilot recommendation and explicit exclusions

Propose Qwen2-Audio as the minimal first local adapter, with AF3 HF as the second
local comparator if the research-use restriction is acceptable. Keep Omni as a
reserve; adding it should answer a defined pilot question rather than imply that
newer or broader models are better judges. No final model selection follows from
this survey. Exact dependency versions and decoder settings remain TODO for the
protocol/contracts tasks.

For a comparable bounded smoke test, propose one opaque candidate and one English
query per request, one short clip within all selected input envelopes, text output
only, and batch size one. TASK-016 must freeze duration, channel mixing/resampling,
long-clip behavior, output budget and seed/decoding; never silently truncate loop
content or use catalog tags as perceptual evidence. Pairwise capability requires
its own presentation and order-control checks.

Exclude CLAP from direct judging: it is the retrieval representation and cannot
supply independent generative rubric judgments. Exclude speech transcription-only
paths as sufficient evidence of instrumental music understanding. No exhaustive
survey or automatic exclusion of all speech-capable models is implied. No model
has demonstrated trustworthy BPM/key estimation or production usability scoring.

Local marginal provider charge is zero under an owned-workstation assumption;
power, disk, download time and researcher time remain costs. Proposed budgeting
unit: `GPU-hours × measured wall-power kW × local EUR/kWh`, plus any storage cost.
Runtime, wall power and tariff are TODO; do not invent a euro total or throughput.
A proposed 100-request development cap is an operational starting point only,
not the frozen pilot sample size or an estimate of statistical adequacy. No
weights, GPU inference or paid calls were used in this survey.
