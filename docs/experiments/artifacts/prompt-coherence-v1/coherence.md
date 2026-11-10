# Prompt labels and descriptive audio coherence v1

No thresholds or overall musical-quality pass. Independent accuracy is unassessed.

| Group | Attempts | Duration available | BPM available | Role available | Timbre available |
| --- | ---: | ---: | ---: | ---: | ---: |
| all | 48 | 48 | 48 | 48 | 48 |
| role=bass | 12 | 12 | 12 | 12 | 12 |
| role=drums | 12 | 12 | 12 | 12 | 12 |
| role=keys | 12 | 12 | 12 | 12 | 12 |
| role=lead | 12 | 12 | 12 | 12 | 12 |
| bpm=80.0 | 16 | 16 | 16 | 16 | 16 |
| bpm=110.0 | 16 | 16 | 16 | 16 | 16 |
| bpm=140.0 | 16 | 16 | 16 | 16 | 16 |
| timbre=acoustic drum kit | 6 | 6 | 6 | 6 | 6 |
| timbre=electric bass | 6 | 6 | 6 | 6 | 6 |
| timbre=electric guitar | 6 | 6 | 6 | 6 | 6 |
| timbre=electronic drum kit | 6 | 6 | 6 | 6 | 6 |
| timbre=monophonic synthesizer | 6 | 6 | 6 | 6 | 6 |
| timbre=piano | 6 | 6 | 6 | 6 | 6 |
| timbre=synthesized bass | 6 | 6 | 6 | 6 | 6 |
| timbre=synthesizer pad | 6 | 6 | 6 | 6 | 6 |

Numeric summaries (absolute deviations in seconds/BPM; cosine margins):

```json
{
  "attempts": 48,
  "bpm": {
    "maximum": 118.76802884615384,
    "mean": 25.220282639482637,
    "metric": "absolute",
    "minimum": 0.74951171875,
    "n": 48
  },
  "coverage": {
    "bpm": {
      "available": 48
    },
    "duration": {
      "available": 48
    },
    "role": {
      "available": 48
    },
    "timbre": {
      "available": 48
    }
  },
  "duration": {
    "maximum": 0.0,
    "mean": 0.0,
    "metric": "absolute",
    "minimum": 0.0,
    "n": 48
  },
  "role": {
    "maximum": 0.25111301490646293,
    "mean": 0.05493340779601198,
    "metric": "margin",
    "minimum": -0.183620658421964,
    "n": 48,
    "ranks": {
      "1": 33,
      "2": 10,
      "3": 3,
      "4": 2
    }
  },
  "timbre": {
    "maximum": 0.26821977029819344,
    "mean": 0.09587671129537127,
    "metric": "margin",
    "minimum": -0.05975332106389125,
    "n": 48,
    "ranks": {
      "1": 38,
      "2": 10
    }
  }
}
```

All labels, deviations, half/double tempo comparisons, scores, ranks, ties, margins and evidence references are in coherence.json. Key is not_requested; acoustic diagnostics are optional. Classifier abstention is preserved.

JSON SHA-256: `a78059ec6caa8c1f560d7c2b79a750680ea24d95c8fad9a2fd88ee5f65850764`.
