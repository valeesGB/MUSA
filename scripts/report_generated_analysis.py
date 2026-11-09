"""Bounded analysis of copies of TASK-030's five diagnostic outputs."""
import json
from pathlib import Path
import shutil

from musa.generated.analysis import process, POLICY
from musa.generated.artifacts import load_bundle
from musa.generated.runner import verify_pcm
from musa.retrieval.clap import ClapEncoder
from musa.retrieval.contracts import file_hash


def main():
    target = Path('data/generated/analysis-smoke-v1')
    if target.exists():
        raise FileExistsError('use a fresh output directory for the diagnostic report')
    primary = file_hash(Path('data/generated/primary-v1/manifest.json'))
    encoder = ClapEncoder(Path('data/models/clap/music_audioset_epoch_15_esc_90.14.pt'), device='cpu')
    report = {'policy_sha256': file_hash(POLICY), 'bundles': []}
    for name in ('smoke-v1', 'smoke-repeat-v1'):
        source = Path('data/generated')/name
        root = target/name
        source_hash = file_hash(source/'manifest.json')
        shutil.copytree(source, root)
        first = process(root, target/'cache', encoder)
        before = file_hash(root/'manifest.json')
        replay = process(root, target/'cache', encoder)
        assert file_hash(root/'manifest.json') == before
        assert file_hash(source/'manifest.json') == source_hash
        _, records = load_bundle(root/'manifest.json')
        verify_pcm(root, records)
        latest = {}
        for r in records.values():
            if r.kind == 'label':
                key = (r.audio_id, r.field)
                if key not in latest or latest[key].version < r.version:
                    latest[key] = r
        report['bundles'].append(dict(source=str(source), source_manifest_sha256=source_hash,
            output=str(root), output_manifest_sha256=before, first=first, replay=replay,
            record_count=len(records),
            latest_labels=[r.model_dump(mode='json') for r in latest.values()],
            descriptors=[r.model_dump(mode='json') for r in records.values() if r.kind == 'descriptors'],
            predictions=[r.model_dump(mode='json') for r in records.values() if r.kind == 'prediction']))
    assert primary == file_hash(Path('data/generated/primary-v1/manifest.json'))
    report['primary_manifest_sha256'] = primary
    report['primary_unchanged'] = True
    output = Path('docs/experiments/artifacts/generated-analysis-v1/report.json')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps([dict(first=b['first'], replay=b['replay'], records=b['record_count']) for b in report['bundles']], indent=2))


if __name__ == '__main__':
    main()
