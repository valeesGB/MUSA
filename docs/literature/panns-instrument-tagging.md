# PANNs instrument-tagging candidate

## State

Source-verified survey, 2026-11-07; diagnostic use only.

## Updated

2026-11-08.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md), [literature index](index.md),
[measured validation](../experiments/2026-11-07-classifier-feasibility.md).

## Sources and vocabulary

Kong, Cao, Iqbal, Wang, Wang and Plumbley, *PANNs: Large-Scale Pretrained Audio
Neural Networks for Audio Pattern Recognition*, [arXiv:1912.10211](https://arxiv.org/abs/1912.10211).
Citation key: `kong2020panns`. The study concerns general audio tagging, not MUSA silver-label validity.
The official [inference implementation](https://github.com/qiuqiangkong/panns_inference)
provides Cnn14 clip scores using 32 kHz mono audio. The
[checkpoint archive](https://zenodo.org/records/3987831) identifies Cnn14 mAP 0.431;
its published MD5 is verified locally. No model retraining occurs.

The 527-class [AudioSet vocabulary](https://research.google.com/audioset/dataset/index.html)
includes instruments alongside unrelated sound events. Full ordered labels are
preserved in [scores](../../benchmarks/classifier-feasibility-v1/panns.json).
No argmax over all 527 classes or classifier-agreement pseudo-ground-truth is used.
AudioSet's ten-second reference domain differs from three-second development clips;
no artificial repetition is used for PANNs here.

## Licensing and runtime limits

The [official code license](https://github.com/qiuqiangkong/audioset_tagging_cnn/blob/master/LICENSE.MIT)
is MIT. The Zenodo page does not expose a clear separate weight-license statement
in the inspected view: TODO verify weight rights before redistribution/deployment;
code licensing alone is not evidence. No weights are committed. CPU timing and
all prediction failures are recorded in the experiment.

## Inference reassessment — 2026-11-08

The installed 0.1.1 [inference wrapper](https://github.com/qiuqiangkong/panns_inference/blob/master/panns_inference/inference.py)
loads Cnn14 strictly and sets evaluation mode inside inference. Configuration:
32 kHz waveform, 1024-sample Hann FFT, 320-sample hop, 64 mel bands, 50–14,000 Hz,
centered reflective STFT; convolutional temporal max-plus-mean pooling precedes
sigmoid scores. It uses no whole-clip duration normalization. Short inputs must
survive STFT and successive pooling; tested three-second clips do not establish
behavior at arbitrarily short durations.

V2 [audit](../../benchmarks/classifier-feasibility-v2/panns-inference-audit.json)
retains installed source hashes, asserts all CSV indexes/label order, compares
wrapper scores with direct forward calls and compares librosa loading with a
soundfile/channel-mean/resample path. These share libraries and architecture;
exact parity does not establish an independent golden prediction reference.
The [paired duration diagnostics](../experiments/2026-11-08-classifier-presence-feasibility.md)
are exploratory; no cause for the v1 piano domain shift is assumed.
