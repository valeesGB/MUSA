# RM-004 automatic evaluation

State: executed and replayed. Updated: 2026-11-18.

The [frozen protocol](../evaluation/automatic-evaluation-protocol-v1.md)
and [shared-control amendment](../evaluation/automatic-evaluation-shared-controls-v1.md)
govern [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md).
The [evidence archive](artifacts/automatic-evaluation-v1/evidence.tar.gz) contains
the control recipes and WAV hashes, 5,382 observations, 3,944 paired comparisons,
stratified summaries and the run manifest. Audio remains local.

## Reference and timing results

The renderer produced 236 unique WAVs spanning 240 planned identities.
Silence, sustained sine, DC and boundary step were byte-identical across A/B
recipes. Each was scored once as a shared diagnostic outside the two splits.
The remaining composition, renderer-family and audio-hash partitions passed
the split check. A second render reproduced every WAV hash and the full manifest.

All 236 duration checks matched exact frames, sample rates and channels. The
original 120-BPM prior hit the inclusive 4% direct window on 48/48 regular
development and 48/48 regular held-out controls. Mean absolute error was
1.8293 BPM in development and 1.8287 BPM held out. Half/double windows added
zero hits in either regular stratum. Gain halving left all 96 regular BPM values
unchanged. The 80-BPM prior increased held-out mean absolute error by 25.79 BPM.
The separate 140-BPM prior increased it by 0.00055 BPM on the same rows.
Three silence and six stereo-cancellation comparisons were unavailable across
the three priors. Ramps, noise, sustained audio and other fixtures without a
single nominal target retain the estimator responses and failure reasons.
The saving of positive estimates on fixtures without a beat target limits how
an available BPM estimate can be interpreted.

Duration on all 192 released recordings was exactly 10 s by independent RIFF
parsing and decoder agreement. Saved generated BPM estimates have mean absolute
deviation of 25.42 BPM from the request. These deviations are descriptive.
Independently known generated beat timings are unavailable.

## CLAP references and robustness

All 2,568 scheduled CLAP rows are available. On the 48 held-out instrument
originals, the construction role was uniquely top-ranked in 20 four-role tests
and the construction timbre in 7 all-eight tests. Gain halving changed the
held-out top set in 1/48 role and 10/48 timbre tests. Reversal changed it in
21/48 role and 19/48 timbre tests. Inside-role pairs are evaluated for each
applicable construction role. Wider candidate sets, paraphrases, exact ties,
margins and scores are available in the sidecars. The mixtures preserve the
two stem ranks and gains. Silence, sustained and cancellation probes retain
scores without class targets.

The encoder is shared with retrieval and uses the AudioSet/LAION music
checkpoint. Procedural tags record recipe intent and support construction-tag
comparisons. They provide no evidence of perceptual role, acoustic timbre
identity or mixture audibility. No generated CLAP inputs were rescored.

## Technical diagnostics

All 22 control observations and 192 generated observations are available.
Quiet, digitally clipped, and opposing-channel controls triggered their
respective flags in both splits. Silence triggered the all-zero flag in the
shared diagnostics. Boundary step and sustained sine both triggered the
endpoint flag. This demonstrates that the endpoint rule can respond to
periodic signals cut at different phases.

The 192 generated files are 44.1 kHz IEEE float audio. There were 24
full-scale excursion flags and 66 endpoint flags. No output was flagged as
all-zero, quiet or potentially cancelled. The package retains raw per-channel
values and estimated beat-distance observations. Vocals, isolated part,
audible artifacts, musical usability and perceptual loop quality stay
unsupported. Key was never requested.

## Reproduction and verification

Run the [recorded commands](artifacts/automatic-evaluation-v1/commands.txt) from
the repository root with the existing pinned Python environment and local CLAP
assets. Stage directories and the local source release are disjoint. The
command list includes source checksum and inventory verification. The final
technical stage revalidated 4,258 release files and replayed all 192 original
attempt records from saved evidence. No release files were written.

For inference-free replay, verify the archive and unpack into an empty directory.

```sh
cd docs/experiments/artifacts/automatic-evaluation-v1
sha256sum -c checksums.sha256
cd ../../../..
replay_dir=$(mktemp -d)
tar -xzf docs/experiments/artifacts/automatic-evaluation-v1/evidence.tar.gz -C "$replay_dir"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  uv run --no-sync python -m scripts.report_automatic_v1 replay "$replay_dir"
```

All 330 implementation tests passed. Report replay checks the complete score
schedule, hash joins, paired rows and byte-exact summary. Generated summaries
are fixed-cohort descriptions with 96 matched A/B pairs and 48 four-seed groups.
The grouped control intervals describe variability in the sampled recipes.
Intervals are suppressed for fewer than five groups and undefined replicates.
No external-domain or human assessment was performed. The report preserves
classifier abstention and null validation receipts.
