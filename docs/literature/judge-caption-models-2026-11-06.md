# Caption generation and text judging candidates

## State

Verified primary-source survey, accessed 2026-11-06; proposed MUSA adaptations.
No weights downloaded, inference performed, paid requests made, latency measured,
or judge quality established. Repository/model metadata availability is not a
successful runtime check. This comparison supplements the individual source notes.

## Updated

2026-11-06.

## Related records

[TASK-015](../tasks/TASK-015-judge-survey.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[CLAIR-A](clair-a.md), [Qwen2-Audio](qwen2-audio.md),
[literature index](index.md). Manuscript integration: TODO after experiments.

## Verified sources and findings

- **Doh, Choi, Lee and Nam (2023), LP-MusicCaps: LLM-Based Pseudo Music
  Captioning**, [arXiv:2307.16372](https://arxiv.org/abs/2307.16372), proposed key
  `doh2023lp`. The [official implementation](https://github.com/seungheondoh/lp-music-caps)
  distinguishes tag-to-caption data generation from audio-to-caption inference;
  only the latter supplies independent audio evidence here. The repository was
  archived in October 2025. Its
  [inference implementation](https://github.com/seungheondoh/lp-music-caps/blob/12fcb31dc37ac2122afcc7943d7f2fa61959a21a/lpmc/music_captioning/captioning.py)
  resamples to 16 kHz mono, zero-pads audio shorter than 10 seconds, and splits
  longer audio into complete 10-second windows, dropping a partial final window.
  Defaults include five beams. This is a concrete truncation hazard for loops.
  [Repository instructions](https://github.com/seungheondoh/lp-music-caps/blob/12fcb31dc37ac2122afcc7943d7f2fa61959a21a/readme.md)
  state CC-BY-NC 4.0, whereas the
  [checkpoint card](https://huggingface.co/seungheondoh/lp-music-caps)
  declares MIT: record the conflict rather than treating the composite as MIT.
- **Liu, Hussain, Sun and Shan (2023), Music Understanding LLaMA: Advancing
  Text-to-Music Generation with Question Answering and Captioning**,
  [arXiv:2308.11276](https://arxiv.org/abs/2308.11276), proposed key
  `liu2023music`. [Official MU-LLaMA instructions](https://github.com/shansongliu/MU-LLaMA/tree/LLaMA-2)
  describe MERT plus Llama-2 7B and an adapter, trained from music caption/QA
  sources. Text-generation benchmarks establish a music-specific motivation,
  not music-loop judging validity. The
  [audio loader](https://github.com/shansongliu/MU-LLaMA/blob/1f502ff4e536a24c47ec45f0679e5e75541449a9/MU-LLaMA/data/utils.py)
  averages channels and resamples to 24 kHz; it does not declare a validated
  maximum input duration. Its inference script enables KNN loading and uses
  sampling by default; pin KNN artifacts and decoding as well as weights.
- **Deng et al. (2024), MusiLingo: Bridging Music and Text with Pre-trained
  Language Models for Music Captioning and Query Response**,
  [arXiv:2309.08730](https://arxiv.org/abs/2309.08730), proposed key
  `deng2024musilingo`. The
  [official repository](https://github.com/zihaod/MusiLingo) specifies MERT-v1-330M,
  Vicuna 7B v0, LP-MusicCaps-MSD pretraining and several instruction checkpoints.
  The [published paper](https://aclanthology.org/2024.findings-naacl.231/)
  states research use under CC-BY-NC-SA; underlying models retain their terms.
  Music-caption/query-response evidence does not validate exact BPM/key or
  production usability. Adapter file checksums and full input limits remain TODO.
- **Wu et al., CLAIR-A**, [existing source summary](clair-a.md): its
  [official code](https://github.com/DavidMChan/clair-a) compares candidate and
  reference caption strings, including a local Phi-4-mini example. Its
  [license](https://github.com/DavidMChan/clair-a/blob/d18b8e87d4b59ce58a1dd78716bbbf682590c77f/LICENSE)
  is MIT. Applying a query-fit rubric to generated captions changes the task;
  do not relabel that adaptation as a replication of CLAIR-A's human-agreement
  result or treat a query as a reference description of what the audio contains.

## Captioner comparison

All costs below concern local inference: zero provider API charge, with electricity,
GPU occupancy and engineering time unmeasured. One RTX A6000 is a proposed
batch-one starting resource, not verified fit. Use sequential model loading so
captioning and text judging need not coexist in VRAM. No maximum-duration guarantee
is inferred from a loader accepting an arbitrary file.

| Candidate | Proposed immutable identity | Input and evidence | Licensing/access and resource assumptions | Recommendation |
| --- | --- | --- | --- | --- |
| Qwen2-Audio-7B-Instruct captioner | `Qwen/Qwen2-Audio-7B-Instruct@0a095220c30b7b31434169c3086508ef3ea5bf0a` | Audio plus fixed description instruction; music capability context in [source note](qwen2-audio.md); pin processor and reject/explicitly segment over-limit files | Apache-2.0 model card; public weights; GPU inference; runtime/VRAM TODO | First pilot candidate: reuse direct-audio adapter with query-independent caption prompt; shared model lineage weakens independence of family comparison |
| LP-MusicCaps transfer | Code `12fcb31dc37ac2122afcc7943d7f2fa61959a21a`; `seungheondoh/lp-music-caps@a96e5171f22fe100feeb8f188894794c94a92e77`, file `transfer.pth` | Music-specific encoder-decoder; 16 kHz mono, 10-second windows; explicit short padding and remainder loss above | HF MIT vs repository CC-BY-NC-4.0 conflict; CUDA code, older dependencies; memory/latency TODO | Alternate captioner for sensitivity analysis after license clarification and explicit tail policy |
| MU-LLaMA LLaMA-2 variant | Code `1f502ff4e536a24c47ec45f0679e5e75541449a9`; adapter `mu-llama/MU-LLaMA@fc74b4ce23e135132ba836300e5a2b481325916e` | Music QA/captioning, 24 kHz mono loader; input duration ceiling TODO | GPL-3.0 code, HF MIT adapter card, Llama-2 terms, MERT CC-BY-NC-4.0; base/KNN files need access and hashes; approximately 14 GB for 7B two-byte weights alone, plus encoder/runtime | Reserve: more provenance/dependency burden for a first bounded pilot |
| MusiLingo | Code `a1984dce9b448395db81e65091f7271eaee02ae8`; choose one long/short/MusicQA adapter, file hash TODO | Music-specific captioning/QA; exact preprocessing/duration cap TODO before execution | Paper research-only CC-BY-NC-SA; Vicuna v0 and MERT dependencies; checkpoint links published, successful downloads not checked; 7B-class weight footprint plus encoder | Reserve until complete adapter identity and terms are documented |

For MU-LLaMA/MusiLingo, the encoder is
[`m-a-p/MERT-v1-330M@5240c2708a5acaee1007f43fb9735c7dcd0b78c9`](https://huggingface.co/m-a-p/MERT-v1-330M).
That card declares CC-BY-NC-4.0; an adapter's MIT declaration does not remove it.

## Local text-judge alternatives

| Candidate | Version, input and license | Hardware/cost assumptions | Proposed role and limits |
| --- | --- | --- | --- |
| Qwen2.5-7B-Instruct | [`Qwen/Qwen2.5-7B-Instruct@a09a35458c702b33eeacc393d103063234e8bc28`](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct); text-only, Apache-2.0; default configuration 32,768 tokens, longer context requires configuration changes | 7.61B parameters: about 15.22 GB decimal two-byte weights alone, plus KV cache/runtime; short batch-one prompts proposed on one A6000; zero API charge | Preferred first pilot: English rubric plus independently cached caption, schema-validated scores/abstentions; JSON support motivation from card is not validity or guaranteed schema compliance |
| Phi-4-mini-instruct | [`microsoft/Phi-4-mini-instruct@cfbefacb99257ffa30c83adab238a50856ac3083`](https://huggingface.co/microsoft/Phi-4-mini-instruct); text-only, MIT; 128K advertised context | 3.8B parameters: about 7.6 GB decimal two-byte weights alone, plus runtime; zero API charge | Lower-memory sensitivity option, also demonstrated by CLAIR-A code; general instruction ability supplies no music-specific validation |

These are weight-only arithmetic estimates, not measured allocation or minimum
VRAM requirements. Keep short prompts; no long-context extension is needed for
one query/caption pair. Pin tokenizer, chat template, dtype, library lock and
decoding along with weights. Greedy decoding is a proposed baseline, not a
claim of reproducibility across GPU/software versions. Hosted text judging is
not needed for this no-charge shortlist; access, prices and provider versions
would require a separately approved execution budget and dated official checks.

## Proposed pilot and information-loss controls

Start with query-independent Qwen2-Audio captions plus Qwen2.5-7B-Instruct text
ratings. Generate one caption per unique audio hash before attaching any query;
never supply catalog tags, retrieval ranks/system, file names or query wording to
the captioner. Cache caption bytes, prompt, preprocessing, model/processor revision,
decoding and audio hash. This isolates a caption bottleneck while reusing the
local audio model; it does not make the two families independent witnesses.

The text judge can assess only stated semantic evidence. Missing bass timbre,
transients, distortion, groove, mix artifacts, looping seams and exact tonal/tempo
information cannot be recovered by fluent reasoning. Mono conversion removes
stereo evidence; resampling changes spectral information; crop/window boundaries
can hide variation. Caption hallucinations can become confident false judgments.
These are methodological risks/inferences, not measured error rates in MUSA.

TASK-016 should define unsupported/abstention states per dimension, retaining
explicit deterministic constraint diagnostics separately. Include silence,
mismatched audio/query, repeated captions, paraphrases, equal-content captions
with different verbosity and caption omissions. Compare caption/direct-audio
outputs on matched audio without pooling unlike dimensions. Audit generated
captions on development examples before selecting prompts; final/pilot labels
must remain isolated. No human-agreement claim follows without matched human data.

Budget planning: let U be unique pooled audio files, W total caption windows,
J query/candidate judgments and R repetitions. Local work is W caption generations
plus J×R text generations; caching captions prevents multiplying caption work by
queries or judging repetitions. For illustration only, 25 queries × 3 systems ×
5 results gives at most 375 initial query/candidate slots before duplicates,
empty ranks and controls. This is arithmetic, not the frozen pool size or a runtime
estimate. GPU-hours/electricity and retry allowance remain TODO after a bounded
smoke run; no monetary performance claim is available from this survey.

## Verification and open questions

Read official repository/model-card text and relevant inference loaders; public
GitHub commit and Hugging Face model API readback supplied the revisions above on
2026-11-06. No generated caption or score was inspected. Pin downloaded file hashes
before TASK-019; resolve license conflicts, duration policies and environment
compatibility before using reserve models. TASK-016 owns rubric/prompt adoption;
TASK-020 owns empirical usefulness and controls. No judge is adopted here.
