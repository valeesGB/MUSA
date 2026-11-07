# Classifier feasibility v1

TASK-027 diagnostic artifacts; **no-go for adopting the proposed six-target screen**.
No generator requests are used as reference labels. See the
[experiment](../../docs/experiments/2026-11-07-classifier-feasibility.md) for measured
metrics, runtime, commands and limitations; the
[reference specification](../../docs/datasets/irmas-feasibility.md) owns selection.

`protocol.json` was committed before inference. `development.json` and
`heldout.json` identify original human-labeled audio. `essentia.json` and
`panns.json` retain ordered vocabularies, all native scores, per-clip timing/errors,
model/manifest/protocol hashes. `summary.json` records development-only thresholds,
per-label split metrics and an empty eligible-target list. `run.json` identifies
the execution environment. Large audio and model weights remain in ignored data/.

Run metric replay using only Python standard library:

```sh
uv run --no-sync python scripts/validate_instrument_classifiers.py summarize
```

Precision is TP/(TP+FP), null when no predictions; recall is TP/reference positives,
null when no positives. Coverage is reported as both predicted fraction of all
references and successful-inference fraction. Failures count against recall.
These are **annotation-agreement diagnostics**, not exhaustive instrument-presence
accuracy. No target absence or isolated instrumentation can be inferred.

## Proposed-target vocabulary audit

Labels below establish vocabulary availability, not a validated score-combination
rule. Do not adopt unions/maxima or substitute specific subclasses without new
predeclared validation. Exact diagnostic mappings for the eleven reference classes
are in `protocol.json`.

| Target | Essentia labels | PANNs labels | Independent-reference limit / disposition |
| --- | --- | --- | --- |
| piano | piano, electricpiano | Piano, Electric piano | IRMAS piano diagnostic only; no production eligibility |
| guitar | guitar, acousticguitar, electricguitar, classicalguitar | Guitar, Acoustic guitar, Electric guitar | Specific acoustic/electric diagnostics; generic target not validated |
| bass | bass, acousticbassguitar, doublebass | Bass guitar, Double bass | No matched main IRMAS labels; P/R undefined for this target |
| drums | drums, drummachine, percussion | Drum kit, Drum, Drum machine, Percussion | No matched held-out IRMAS main labels; P/R undefined |
| strings | strings, violin, viola, cello | String section, Bowed string instrument, Violin, fiddle, Cello | Solo violin/cello labels do not validate sections; target P/R undefined |
| synthesizer | synthesizer | Synthesizer | No IRMAS main label; P/R undefined |

The six-target matrix is retained, with no replacement instruments and no generated
pilot. TASK-028 must address the no-go before freezing an executable screen.
