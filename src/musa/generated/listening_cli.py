"""CLI for blinded TASK-035 preparation, verification, and gated response conversion."""
import argparse
import json
import shutil
from pathlib import Path

from musa.retrieval.contracts.artifacts import FileReference
from musa.retrieval.contracts import file_hash
from .artifacts import load_bundle
from .analysis import import_reviews
from .listening import (prepare, verify_package, convert_responses,
                        validate_responses, validate_resource_addendum)


def _convert(args):
    bundle, package = Path(args.bundle), Path(args.package)
    addendum_path = Path(args.resource_addendum)
    addendum = json.loads(addendum_path.read_text())
    validate_resource_addendum(addendum)
    load_bundle(bundle/'manifest.json')
    mapping = json.loads((package/'analysis/private-mapping.json').read_text())
    responses = [json.loads(p.read_text()) for p in sorted(Path(args.responses).glob('*.response.json'))]
    validate_responses(responses, [r['opaque_id'] for r in mapping['items']])
    resource_dir = bundle/'resources/listening'
    resource_dir.mkdir(parents=True, exist_ok=True)
    addendum_target = resource_dir/'resource-addendum.json'
    shutil.copyfile(addendum_path, addendum_target)
    addendum_ref = FileReference(path=addendum_target.relative_to(bundle).as_posix(), sha256=file_hash(addendum_target))
    annotation_rows = convert_responses(responses, mapping, addendum_ref, args.observer, addendum['method'])
    evidence = []
    response_dir = resource_dir/'responses'
    response_dir.mkdir(exist_ok=True)
    for response in responses:
        opaque = response['opaque_id']
        source = Path(args.responses)/f'{opaque}.response.json'
        target = response_dir/source.name
        shutil.copyfile(source, target)
        evidence.append(dict(opaque_id=opaque, path=target.relative_to(bundle).as_posix(), sha256=file_hash(target),
                             annotation_ids=[r['record_id'] for r in annotation_rows
                                             if any(m['opaque_id']==opaque and m['source_audio_id']==r['audio_id'] for m in mapping['items'])]))
    evidence_path = resource_dir/'response-evidence-index.json'
    evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True)+'\n')
    import_reviews(bundle, annotation_rows)
    return dict(annotations=len(annotation_rows), response_files=len(responses), evidence_index=str(evidence_path))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    export = commands.add_parser('export')
    export.add_argument('--bundle', type=Path, required=True)
    export.add_argument('--snapshot-receipt', type=Path, required=True)
    export.add_argument('--audit', type=Path, required=True)
    export.add_argument('--output', type=Path, required=True)
    export.add_argument('--seed', type=int)
    verify = commands.add_parser('verify')
    verify.add_argument('package', type=Path)
    convert = commands.add_parser('convert')
    convert.add_argument('--bundle', type=Path, required=True)
    convert.add_argument('--package', type=Path, required=True)
    convert.add_argument('--responses', type=Path, required=True)
    convert.add_argument('--resource-addendum', type=Path, required=True)
    convert.add_argument('--observer', required=True, help='opaque observer code, not a name')
    args = parser.parse_args(argv)
    if args.command == 'export':
        result = prepare(args.bundle, args.output, args.snapshot_receipt, args.audit, seed=args.seed)
    elif args.command == 'verify':
        result = {'valid': verify_package(args.package)}
    else:
        result = _convert(args)
    print(json.dumps(result, default=str, sort_keys=True))


if __name__ == '__main__':
    main()
