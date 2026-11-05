"""Read-only proxy smoke check using existing authoritative artifacts."""
from pathlib import Path
import argparse
import json
from musa.retrieval.contracts import Manifest, Query, validate_artifact
from musa.retrieval.filters import filter_candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, default=Path('data/processed'))
    args = parser.parse_args()
    root = args.data_root
    sr = root / 'retrieval_contracts'
    samples = validate_artifact(Manifest.model_validate_json((sr/'samples.manifest.json').read_text()),
                                sr, input_root=root/'fsld_audit')
    proxy = [s for s in samples if any(m.catalog == 'proxy' for m in s.memberships)]
    dr = root/'acoustic_descriptors/proxy-run-1'
    descriptors = validate_artifact(Manifest.model_validate_json((dr/'descriptors.manifest.json').read_text()),
                                    dr, samples=proxy, input_root=sr)
    cases = {
        'all': Query(text='loop'),
        'bass': Query(role='bass'),
        'combined': Query(role='bass', bpm={'target':120.}, lfer={'lower':0.,'upper':1.}),
        'impossible': Query(spectral_centroid_hz={'lower':1e9}),
    }
    report = {}
    for name,query in cases.items():
        outcome = filter_candidates(query, samples, catalog='proxy', descriptors=descriptors)
        repeat = filter_candidates(query, list(reversed(samples)), catalog='proxy', descriptors=list(reversed(descriptors)))
        assert outcome == repeat
        assert all(all(o.status == 'passed' for o in c.observations) for c in outcome.eligible)
        report[name] = {'candidates':outcome.candidate_count,'eligible':len(outcome.eligible),
                        'diagnostics':[d.model_dump() for d in outcome.diagnostics]}
    assert report['all']['eligible'] == 400
    assert report['impossible']['eligible'] == 0
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
