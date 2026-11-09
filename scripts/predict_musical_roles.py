#!/usr/bin/env python3
"""Export experimental prompt-blind CLAP scores; all successful outputs abstain."""
import argparse
import json
from pathlib import Path
from musa.retrieval.clap import ClapEncoder
from musa.retrieval.contracts import configuration_hash, file_hash
from musa.screening.models import Producer
from musa.screening.roles import POLICY, configuration
from musa.screening.batch import load_inputs, predict_batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sample-manifest', 'descriptor-manifest', 'audio-root', 'input-root', 'checkpoint', 'cache', 'output-dir'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--sample-input-root', type=Path)
    parser.add_argument('--device', default='cpu')
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--policy', choices=[POLICY], default=POLICY)
    parser.add_argument('--sample-ids', nargs='+', help='Optional ordered subset; no duplicates or unknown IDs')
    args = parser.parse_args()
    samples, descriptors = load_inputs(args.sample_manifest, args.descriptor_manifest, args.input_root, args.sample_input_root)
    if args.sample_ids:
        by_id = {s.sample_id: s for s in samples}
        if len(set(args.sample_ids)) != len(args.sample_ids) or not set(args.sample_ids) <= set(by_id):
            parser.error('duplicate or unknown sample IDs')
        samples = [by_id[sid] for sid in args.sample_ids]
        descriptors = [d for d in descriptors if d.sample_id in args.sample_ids]
    encoder = ClapEncoder(args.checkpoint, device=args.device)
    config = configuration(encoder, args.policy)
    producer = Producer(configuration=config, configuration_sha256=configuration_hash(config), runtime=encoder.metadata(),
                        sample_manifest_sha256=file_hash(args.sample_manifest), descriptor_manifest_sha256=file_hash(args.descriptor_manifest))
    print(json.dumps(predict_batch(samples, descriptors, args.audio_root, args.cache, args.output_dir, encoder, producer, catalog=args.catalog)))


if __name__ == '__main__':
    main()
