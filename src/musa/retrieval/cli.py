"""JSON structured-query interface. stdout is exclusively a Response document."""
import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

from .contracts import Query
from .engine import RetrievalEngine


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True, help='portable dense bundle directory')
    parser.add_argument('--audio-root', type=Path, required=True)
    parser.add_argument('--query', required=True, help='Query JSON file, or - for stdin')
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--descriptor-manifest', type=Path)
    parser.add_argument('--descriptor-root', type=Path)
    parser.add_argument('--descriptor-input-root', type=Path)
    parser.add_argument('--checkpoint', type=Path, help='pinned CLAP checkpoint (required for text)')
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    parser.add_argument('--dense-only', action='store_true', help='disable BM25/RRF; preserve every constraint')
    args = parser.parse_args(argv)
    try:
        payload = sys.stdin.read() if args.query == '-' else Path(args.query).read_text()
        query = Query.model_validate_json(payload)
        # Third-party CLAP constructors print progress; protect machine-readable stdout.
        with redirect_stdout(sys.stderr):
            engine = RetrievalEngine(args.bundle, args.audio_root, catalog=args.catalog,
                descriptor_manifest=args.descriptor_manifest, descriptor_root=args.descriptor_root,
                descriptor_input_root=args.descriptor_input_root)
            if query.text:
                if args.checkpoint is None:
                    raise ValueError('text query requires --checkpoint pointing to the pinned CLAP checkpoint')
                from .clap import ClapEncoder
                engine.encoder = ClapEncoder(args.checkpoint, device=args.device)
            response = engine.retrieve(query, use_bm25=not args.dense_only)
        print(response.model_dump_json(indent=2))
        return 0
    except (ValueError, OSError, RuntimeError, ImportError, KeyError) as exc:
        print(json.dumps({'error': type(exc).__name__, 'message': str(exc)}, allow_nan=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
