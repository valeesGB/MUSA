"""Analyze a copied generated bundle or import independently acquired reviews."""
import argparse
import json
from pathlib import Path
from musa.generated.analysis import process, import_reviews
from musa.retrieval.clap import ClapEncoder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    run = sub.add_parser('process')
    run.add_argument('bundle', type=Path)
    run.add_argument('--cache', type=Path, required=True)
    run.add_argument('--checkpoint', type=Path, required=True)
    run.add_argument('--device', default='cpu')
    run.add_argument('--encoder-configuration', type=Path)
    review = sub.add_parser('import-reviews')
    review.add_argument('bundle', type=Path)
    review.add_argument('records', type=Path, help='JSON array; referenced addenda/policies must exist under bundle root')
    args = parser.parse_args()
    if args.command == 'process':
        encoder = ClapEncoder(args.checkpoint, device=args.device, configuration=(json.loads(args.encoder_configuration.read_text()) if args.encoder_configuration else None))
        print(json.dumps(process(args.bundle, args.cache, encoder), indent=2))
    else:
        import_reviews(args.bundle, json.loads(args.records.read_text()))


if __name__ == '__main__':
    main()
