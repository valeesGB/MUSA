# Prompt labels and descriptive audio coherence v1

No thresholds or overall musical-quality pass. Independent accuracy is unassessed.

| Group | Attempts | Duration available | BPM available | Role available | Timbre available |
| --- | ---: | ---: | ---: | ---: | ---: |
| all | 144 | 144 | 144 | 144 | 144 |
| role=bass | 36 | 36 | 36 | 36 | 36 |
| role=drums | 36 | 36 | 36 | 36 | 36 |
| role=keys | 36 | 36 | 36 | 36 | 36 |
| role=lead | 36 | 36 | 36 | 36 | 36 |
| bpm=80.0 | 48 | 48 | 48 | 48 | 48 |
| bpm=110.0 | 48 | 48 | 48 | 48 | 48 |
| bpm=140.0 | 48 | 48 | 48 | 48 | 48 |
| timbre=acoustic drum kit | 18 | 18 | 18 | 18 | 18 |
| timbre=electric bass | 18 | 18 | 18 | 18 | 18 |
| timbre=electric guitar | 18 | 18 | 18 | 18 | 18 |
| timbre=electronic drum kit | 18 | 18 | 18 | 18 | 18 |
| timbre=monophonic synthesizer | 18 | 18 | 18 | 18 | 18 |
| timbre=piano | 18 | 18 | 18 | 18 | 18 |
| timbre=synthesized bass | 18 | 18 | 18 | 18 | 18 |
| timbre=synthesizer pad | 18 | 18 | 18 | 18 | 18 |

Numeric summaries (absolute deviations in seconds/BPM; cosine margins):

```json
{
  "attempts": 144,
  "bpm": {
    "maximum": 118.76802884615384,
    "mean": 25.48388566786541,
    "metric": "absolute",
    "minimum": 0.74951171875,
    "n": 144
  },
  "coverage": {
    "bpm": {
      "available": 144
    },
    "duration": {
      "available": 144
    },
    "role": {
      "available": 144
    },
    "timbre": {
      "available": 144
    }
  },
  "duration": {
    "maximum": 0.0,
    "mean": 0.0,
    "metric": "absolute",
    "minimum": 0.0,
    "n": 144
  },
  "role": {
    "maximum": 0.29795273594371674,
    "mean": 0.03857047868966551,
    "metric": "margin",
    "minimum": -0.24928642366846743,
    "n": 144,
    "ranks": {
      "1": 93,
      "2": 32,
      "3": 12,
      "4": 7
    }
  },
  "timbre": {
    "maximum": 0.3570508199119423,
    "mean": 0.10425759486906494,
    "metric": "margin",
    "minimum": -0.09228689168794463,
    "n": 144,
    "ranks": {
      "1": 123,
      "2": 21
    }
  }
}
```

All labels, deviations, half/double tempo comparisons, scores, ranks, ties, margins and evidence references are in coherence.json. Key is not_requested; acoustic diagnostics are optional. Classifier abstention is preserved.

JSON SHA-256: `2ad1ddb9622dd30d7cc5bf55503a16506f8054f24426793c9973187deeb1e8ae`.
