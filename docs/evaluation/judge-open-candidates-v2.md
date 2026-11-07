# Open-weight judge follow-up candidates

## State

Source/resource audit and development work, not judge adoption. Earlier frozen
pilot outcomes remain in [TASK-020](../tasks/TASK-020-judge-pilot.md).

## Updated

2026-11-06.

## Related records

[TASK-023](../tasks/TASK-023-open-audio-judges.md), [issue #48](https://github.com/valeesGB/MUSA/issues/48),
[previous matrix](judge-survey-v1.md), [v1.3 configuration](../../benchmarks/judges/v1.3/protocol.json).

## Candidate/source assessment

| Candidate | Verified role / source | Current disposition |
| --- | --- | --- |
| Qwen3-Omni-30B-A3B-Thinking | [Pinned card](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Thinking/blob/2f443cfc4c54b14a815c0e2bb9a9d6cbcd9a748b/README.md): audio understanding with native reasoning/text output. Metadata says `license: other`, `license_name: apache-2.0`; record both rather than flattening the declaration. | 63,440,997,640 weight bytes; all 16 shard hashes verified. Explicit BF16 sharding across both A6000 GPUs; no quantization/offload. Native two-array preprocessing verified. First schema-valid pointwise generation took 146.795 s; all three pairwise attempts time out at 180 s. Development admission blocked for this profile. |
| Qwen3-Omni-30B-A3B-Instruct | [Pinned weights/card](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct/tree/26291f793822fb6be9555850f06dfe95f2d7e695), ungated; metadata `license: other`, `license_name: apache-2.0`; 70,523,299,202 weight bytes verified. Native non-thinking text output with talker disabled. | Both development modes pass. Full v1.6 pilot: 102/102 valid, reliability no-go (coverage 37/42, repeats 8/10, order 3/10, real-over-silence 8/10). Separate simpler v2.0: 62/62 valid, repeat/identity 10/10 and constructed controls 20/20, but silence 8/10 fails. [Evidence](../experiments/2026-11-07-simple-relevance.md); no adoption. |
| MOSS-Music-8B-Instruct | [Official source](https://github.com/OpenMOSS/MOSS-Music/tree/ad107c7ddaa06de168a0dfbc18d3e1e6a40c0e5e) and [pinned weights](https://huggingface.co/OpenMOSS-Team/MOSS-Music-8B-Instruct/tree/fce7f8304e96cc2d3398b8106456cbb2ecec3139): music-specialized captioning/QA model, Qwen3-8B backbone with a separate audio encoder. Apache-2.0 declared. | All 18,105,036,640 weight bytes verified; four official native source files reviewed, pinned and checked before import. Separate-array pointwise/pairwise generation completes in 6.410/9.311 s, but both responses violate strict JSON/schema requirements. V1.4 development format blocker. User-authorized v1.5 grammar remediation yields 102/102 valid outputs, but the complete fresh pilot is no-go; see the [follow-up](../experiments/2026-11-06-moss-structured-judge.md). Separate simpler v2.0 is stable but fails constructed positives 8/10; [diagnostics](../experiments/2026-11-07-simple-relevance.md). |
| Step-Audio-R1 | [Pinned weights/card](https://huggingface.co/stepfun-ai/Step-Audio-R1/tree/60a56dbe86918b0a85b07ec29f2c8983025e7073): audio reasoning, Apache-2.0 declared, 66,974,207,704 weight bytes. | Access pending: unauthenticated pinned config download returns `GatedRepoError`. No third-party identity-sharing terms accepted automatically; no weights downloaded. |
| FIGMA | [Pinned code](https://github.com/nishitanand/FIGMA/tree/0180a03f72fa78ff821e41af6ba045be6b9b91d2): MuQ audio/E5 text encoders with learned projection heads and cosine retrieval scores. MIT code; composite checkpoint CC BY-NC 4.0 per README. | Retrieval comparator proposal, not a drop-in anchored JSON judge. Mapping cosine scores to 1–5 ratings would need independent calibration and a separate protocol. Do not replace the frozen retrieval engine or call its similarity musical ground truth. No checkpoint executed. |
| NVIDIA Audio Flamingo | [Original AF3 runtime](https://github.com/NVIDIA/audio-flamingo/tree/1337fb9dfffe6e40f1d204f137da71e7208b4742), [Music Flamingo branch](https://github.com/NVIDIA/audio-flamingo/tree/a406bdc717eea4fee11f9b49391efd98eec0640b). Prior [native HF observations](../experiments/2026-11-06-flamingo-development.md) remain valid. | Original `generate_content` labels its path single-audio and handles windows/media lists; those lists alone do not prove distinct two-candidate comparison support. HF processors previously reject joint two-clip input. Keep pairwise/full-pilot adoption deferred until an official native joint-input path is verified; no audio concatenation or preference synthesis. |

## Versioning and limits

V1.3 changes only the local model/runtime, native final-channel framing and
reasoning generation budget/deadline. Prompts, rubric, corpus, splits, controls,
selection and gate thresholds are unchanged. A leading native `<think>` channel
may be separated from its final answer; JSON fences, missing closure, malformed
fields and wrong request/candidate bindings still fail. Preserve the complete raw
native response. No substring JSON extraction or response repair is permitted.

Use development queries only until schema/input/resource acceptance. Any eligible
candidate requires a fresh source/configuration freeze and complete reliability
pilot. No benchmark claim above establishes MUSA judge reliability or human
agreement. MOSS and Qwen share Qwen language-model lineage; do not assume their
errors or judgments are independent. Step access and NVIDIA pairing remain
explicit pending conditions. Final inference and new human collection stay gated.

[Recorded development evidence](../experiments/2026-11-06-open-audio-judges.md) distinguishes format/latency blockers from unmeasured reliability. [V1.4](judge-protocol-v1.4.md) pins the MOSS profile and reviewed source hashes; no native output is repaired.
