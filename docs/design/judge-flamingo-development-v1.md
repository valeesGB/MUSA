# Flamingo development adapter v1

## State

Versioned TASK-019 development extension. No production judge replacement or
pilot/final authorization; frozen v1 and v1.1 bundles remain unchanged.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[matrix](../evaluation/judge-survey-v1.md),
[adapter](../../src/musa/judging/flamingo.py),
[preparation](../../scripts/prepare_flamingo_judge.py),
[smoke](../../scripts/smoke_flamingo_judge.py),
[measured observations](../experiments/2026-11-06-flamingo-development.md).

## Configuration and boundaries

`flamingo-development-v1` selects one exact candidate:

| Candidate | Immutable revision | Native Transformers class |
| --- | --- | --- |
| `nvidia/music-flamingo-2601-hf` | `6b5be086d52f65a1e204cb0faf70bf54e2741ecd` | `MusicFlamingoForConditionalGeneration` |
| `nvidia/audio-flamingo-3-hf` | `7d4bae64ee29878af6504ae6f6bb3e40492838ad` | `AudioFlamingo3ForConditionalGeneration` |

Reuse v1.1 prompt/rubric, splits, request-bound generation grammar, strict JSON
validation, seed 20261106, greedy 768-token decoding, 120-second generation
deadline and bounded runner retries. Models use BF16 and SDPA on one explicit
CUDA device. Native processors receive verified waveform arrays in candidate
order; paths and catalog identities stay out of the model text. Preserve whole
mono 16 kHz clips up to 30 seconds; longer inputs fail before native truncation.
No Think adapters, remote code, quantization, cross-GPU pooling or hosted calls.
Native processors in the locked runtime reject two audio clips for one text
conversation; pairwise requests retain that explicit failure rather than deriving
a preference from separate ratings. See measured evidence.

Model/revision, extension version, source hashes, package versions and the separate
`requirements/flamingo.lock` hash bind the new cache identity. Original model
selection and locked Qwen environment are unchanged. The smoke command selects
only the first development query and first opaque IDs, pointwise then pairwise,
and immediately reopens each terminal result to verify unchanged resume. Raw
responses and manifests remain in ignored output; sanitized evidence is separate.
Generation latency and peak allocated VRAM are measured, rather than inferred
from parameter count. The deadline is Transformers' cooperative `max_time`, not
a hard wall-clock limit on model load or preprocessing.

## Primary-source and license review

Checked the pinned official cards, configs, processors and linked DOCX licenses
before downloading weights. [Music Flamingo card](https://huggingface.co/nvidia/music-flamingo-2601-hf/blob/6b5be086d52f65a1e204cb0faf70bf54e2741ecd/README.md)
links its [academic license](https://huggingface.co/nvidia/music-flamingo-2601-hf/blob/6b5be086d52f65a1e204cb0faf70bf54e2741ecd/static/NVIDIA-OneWay-Noncommercial-License_22Mar2022-academic.docx):
section 3.3 restricts use to academic purposes. [Audio Flamingo 3 card](https://huggingface.co/nvidia/audio-flamingo-3-hf/blob/7d4bae64ee29878af6504ae6f6bb3e40492838ad/README.md)
links its [research license](https://huggingface.co/nvidia/audio-flamingo-3-hf/blob/7d4bae64ee29878af6504ae6f6bb3e40492838ad/static/NVIDIA_OneWay_Noncommercial_License.docx):
section 3.3 restricts use to noncommercial research. Both require license/notices
on redistribution; weights stay outside Git. This run is academic thesis research.
Cards additionally flag Qwen/OpenAI terms for portions of dataset generation;
this is a documented provenance caveat, not a blanket Apache weight license.

Both processors use 16 kHz Whisper features and 30-second windows; cards advertise
20-minute and 10-minute caps respectively. MUSA's stricter 30-second contract
remains in force. Shared Audio Flamingo encoder and Qwen backbone lineage prevent
calling these candidates independent replications. Official capability claims do
not validate exact tempo/key or relevance ratings. TASK-020 owns reliability,
order controls and any later adoption decision.
