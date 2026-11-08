# FSLD role-score validation

Frozen mapping; development-only thresholds. Cluster intervals account for uploader groups.
Annotation agreement on a selected reference subset; not calibrated probabilities or generated-domain validity.

| Role | Threshold | Dev positives | Heldout positives | Precision | Recall | Precision lower | Recall lower | AP | AUROC | Disposition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bass | 0.301 | 35 | 32 | 0.227 | 0.625 | 0.111 | 0.383 | 0.242 | 0.640 | criterion not met |
| drums | 0.446 | 50 | 50 | 0.571 | 0.720 | 0.380 | 0.556 | 0.608 | 0.804 | criterion not met |
| keys | 0.241 | 28 | 44 | 0.251 | 0.977 | 0.155 | 0.904 | 0.294 | 0.452 | criterion not met |
| lead | 0.106 | 50 | 50 | 0.286 | 1.000 | 0.189 | 1.000 | 0.273 | 0.489 | criterion not met |

Vocal: no positive support; fx/other: unsupported null scores.
Lower bounds use cluster-bootstrap quantile 0.05/8; coverage is approximate, not exact.
Raw-sum argmax is a separate diagnostic, never a production screening rule.

development raw argmax: accuracy 0.233, macro F1 0.196.
heldout raw argmax: accuracy 0.227, macro F1 0.172.
