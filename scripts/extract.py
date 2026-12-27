"""Run the 20-trait ORepE extraction with a separate checkpoint per trait."""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np
from huggingface_hub import snapshot_download

from stories import ROOT, DEFAULT_DIR, MANIFEST, read_trait
sys.path.insert(0, str(ROOT / 'src'))
from orepe import ORepEModel, extract_trait_bank

MODEL = 'Qwen/Qwen2.5-0.5B-Instruct'
MODEL_KEY = 'qwen2.5-0.5b-instruct'
REVISION = '7ae557604adf67be50417f59c2c2f167def9a775'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stories-dir', type=Path, default=DEFAULT_DIR)
    parser.add_argument('--device', choices=('cpu', 'cuda', 'mps'), default='mps')
    parser.add_argument('--local-files-only', action='store_true')
    args = parser.parse_args()
    run = ROOT / 'runs' / args.device
    checkpoints = run / 'checkpoints'
    checkpoints.mkdir(parents=True, exist_ok=True)
    traits = [entry['trait'] for entry in MANIFEST['traits']]
    rows = []
    for entry in MANIFEST['traits']:
        path = args.stories_dir / (entry['trait'] + '.jsonl')
        rows.extend(read_trait(path, entry))

    model_dir = snapshot_download(
        repo_id=MODEL, revision=REVISION, local_files_only=args.local_files_only,
        allow_patterns=['*.json', '*.safetensors', 'merges.txt', '*.jinja', '*.model'],
    )
    wrapper = ORepEModel.from_pretrained(
        model_dir, dtype='float32', device_map={'': args.device},
        attn_implementation='eager', local_files_only=True,
    )
    start = time.monotonic()
    bank = extract_trait_bank(
        wrapper, rows, method='orepe', model_key=MODEL_KEY, min_mass=0.80,
        expected_traits=traits, expected_topics=None, uniform_agreement=True,
        grouped_by_trait=True, checkpoint_dir=checkpoints,
        protocol_tag=f'model={MODEL}|dtype=float32|attn=eager|device={args.device}',
    )
    dest = bank.save(run / 'directions.npz')
    summary = {
        'model': MODEL, 'model_revision': REVISION, 'model_key': MODEL_KEY,
        'method': 'orepe', 'device': str(wrapper.input_device), 'dtype': 'float32',
        'layers': bank.layers, 'hidden_size': bank.hidden_size, 'traits': bank.traits,
        'candidate_stories': {e['trait']: e['count'] for e in MANIFEST['traits']},
        'retained_stories_by_trait': {}, 'retained_topics_by_trait': {},
        'seconds': round(time.monotonic() - start, 2),
        'direction_bank': str(dest.relative_to(ROOT)),
    }
    for trait in traits:
        with np.load(checkpoints / f'{trait}.npz', allow_pickle=False) as z:
            summary['retained_stories_by_trait'][trait] = int(z['n_stories'])
            summary['retained_topics_by_trait'][trait] = len(z['topic_ids'])
    (run / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(f'Saved {dest}')


if __name__ == '__main__':
    main()
