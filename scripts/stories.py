"""Fetch the selected files, or validate existing JSONL files before extraction."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / 'data/manifest.json').read_text(encoding='utf-8'))
DEFAULT_DIR = ROOT / 'data/stories'


def read_trait(path, entry):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry['sha256']:
        raise ValueError(f'{path}: SHA-256 mismatch')
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    counts = Counter(r['topic_id'] for r in rows)
    if (len(rows) != entry['count'] or len(rows) != 1200
            or len({r['id'] for r in rows}) != 1200
            or len(counts) != 100 or set(counts.values()) != {12}
            or any(r['trait'] != entry['trait'] for r in rows)):
        raise ValueError(f'{path}: unexpected trait, IDs or topic distribution')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=DEFAULT_DIR)
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    if not args.check_only:
        args.directory.mkdir(exist_ok=True, parents=True)
    for entry in MANIFEST['traits']:
        path = args.directory / (entry['trait'] + '.jsonl')
        if not path.exists() and not args.check_only:
            from huggingface_hub import hf_hub_download
            cached = hf_hub_download(
                repo_id=MANIFEST['dataset'], repo_type='dataset',
                revision=MANIFEST['revision'],
                filename=f'datasets/social_trait_stories/traits/{path.name}',
            )
            read_trait(Path(cached), entry)
            shutil.copyfile(cached, path)
        rows = read_trait(path, entry)
        print(f'{path.name}: {len(rows)} stories, 100 topics, SHA-256 OK')


if __name__ == '__main__':
    main()
