# Essentia MTG-Jamendo instrument tagging

## State

Source-verified candidate survey, 2026-11-07; not adopted for screening.

## Updated

2026-11-08.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md), [literature index](index.md),
[measured validation](../experiments/2026-11-07-classifier-feasibility.md).

## Source and interface

The official [instrument metadata](https://essentia.upf.edu/models/classification-heads/mtg_jamendo_instrument/mtg_jamendo_instrument-discogs-effnet-1.json)
specifies version 1, a 40-output multilabel sigmoid head over 1,280-dimensional
Discogs-EffNet embeddings. Its ordered vocabulary is preserved in the
[score artifact](../../benchmarks/classifier-feasibility-v1/essentia.json).
The metadata credits Pablo Alonso and cites Alonso-Jiménez, Serra and Bogdanov,
*Music Representation Learning Based on Editorial Metadata from Discogs*, ISMIR 2022.
Citation key: `alonso2022music`; no manuscript insertion in this task.

The [official inference interface](https://essentia.upf.edu/reference/std_TensorflowPredictEffnetDiscogs.html)
requires 16 kHz audio and 128-frame patches. The experiment averages patch scores,
repeats the final partial patch and retains native fixed-batch handling.
Short-clip results depend on these choices; scores do not certify exclusive instrumentation.

## Licensing and limits

[UPF licensing](https://essentia.upf.edu/licensing_information.html) distinguishes
Essentia's AGPLv3/non-commercial offer and proprietary options from model weights'
CC BY-NC-SA 4.0 terms. Dependencies have additional terms. No weights are redistributed.
Runtime and reference-domain limitations are measured in the experiment, not
inferred from publisher aggregate metrics.

## Open questions

Target-domain presence/absence validation and licenses for any later deployment
remain required before TASK-028 can adopt screening.

## Inference reassessment — 2026-11-08

V2 audits the installed build `v2.1_beta5-1389-g36ec3d92` against its
[pinned EffnetDiscogs source](https://github.com/MTG/essentia/blob/36ec3d92/src/algorithms/machinelearning/tensorflowpredicteffnetdiscogs.cpp).
The standard wrapper zero-pads the waveform to fill a fixed batch and removes
padding-patch outputs with `lastBatchMode=same`. Thus `lastPatchMode=repeat`
alone does not describe every boundary operation. V2 explicitly records batch,
patch, output-node and aggregation settings. Its
[numerical audit](../../benchmarks/classifier-feasibility-v2/essentia-inference-audit.json)
checks patch/head shapes, defaults versus explicit settings and original score
replay. This is implementation consistency evidence, not an independent golden
prediction test. Native scheduler warnings persist; their origin is not proven.
Follow the [v2 experiment](../experiments/2026-11-08-classifier-presence-feasibility.md)
for class-specific evidence; v1 zero thresholded recall does not prove incapability.
