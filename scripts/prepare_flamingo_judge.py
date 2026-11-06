#!/usr/bin/env python3
"""Download only pinned native Flamingo inference artifacts, never optional Think weights."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.judging.flamingo import CANDIDATES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', choices=sorted(CANDIDATES), required=True)
    args = parser.parse_args()
    from huggingface_hub import snapshot_download
    model, revision, _ = CANDIDATES[args.candidate]
    files = ['README.md', 'chat_template.jinja', 'config.json', 'generation_config.json',
             'processor_config.json', 'tokenizer.json', 'tokenizer_config.json',
             'added_tokens.json', 'merges.txt', 'special_tokens_map.json', 'vocab.json']
    if args.candidate == 'music-flamingo-2601':
        files += ['model.safetensors', 'static/NVIDIA-OneWay-Noncommercial-License_22Mar2022-academic.docx']
    else:
        files += ['model-*.safetensors', 'model.safetensors.index.json', 'static/NVIDIA_OneWay_Noncommercial_License.docx']
    print(snapshot_download(model, revision=revision, allow_patterns=files, max_workers=4))


if __name__ == '__main__':
    main()
