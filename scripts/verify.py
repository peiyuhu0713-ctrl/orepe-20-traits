"""Check the saved directions and optionally bind each checkpoint to the input JSONL."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from stories import ROOT, MANIFEST, read_trait
sys.path.insert(0, str(ROOT / 'src'))
from orepe.extract import _compute_protocol_fingerprint, _compute_trait_source_fingerprint


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stories-dir', type=Path)
    parser.add_argument('--results', type=Path, default=ROOT / 'results')
    args = parser.parse_args()
    folder = args.results
    summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
    entries = {e['trait']: e for e in MANIFEST['traits']}
    traits = sorted(entries)
    check(len(traits) == 20 and traits == summary['traits'], 'trait list')
    check(sorted(p.stem for p in (folder / 'checkpoints').glob('*.npz')) == traits, 'checkpoint list')
    model = 'Qwen/Qwen2.5-0.5B-Instruct'
    key = 'qwen2.5-0.5b-instruct'
    device = summary['device'].split(':')[0]
    check(summary['model'] == model and summary['model_key'] == key, 'model')
    check(summary['method'] == 'orepe' and summary['dtype'] == 'float32', 'method')
    fingerprint = _compute_protocol_fingerprint(
        method='orepe', model_key=key, num_layers=23, hidden_size=896,
        min_mass=0.80, uniform_agreement=True, agreement_traits=None,
        uses_retained_ids=False, expected_topics=None,
        protocol_tag=f'model={model}|dtype=float32|attn=eager|device={device}',
    )
    with np.load(folder / 'directions.npz', allow_pickle=False) as bank:
        check(bank['traits'].tolist() == traits, 'bank trait order')
        check(bank['layers'].tolist() == summary['layers'] == list(range(23)), 'layers')
        check(bank['method'] == 'orepe' and bank['model_key'] == key and not bank['centered'], 'metadata')
        vectors, norms = bank['directions'], bank['norms']
    check(vectors.shape == (23, 20, 896) and np.isfinite(vectors).all(), 'direction array')
    check(norms.shape == (23, 20) and np.all(norms > 0), 'magnitudes')
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=-1), 1, atol=1e-6)
    total = 0
    for i, trait in enumerate(traits):
        with np.load(folder / 'checkpoints' / f'{trait}.npz', allow_pickle=False) as c:
            check(c['trait'] == trait and c['protocol_fingerprint'] == fingerprint, trait + ' protocol')
            check(summary['candidate_stories'][trait] == entries[trait]['count'] == 1200, trait)
            counts = c['topic_counts']
            check(np.all((counts > 0) & (counts <= 12)), trait + ' topic counts')
            check(len(counts) == len(set(c['topic_ids'])) == summary['retained_topics_by_trait'][trait] <= 100, trait)
            check(counts.sum() == c['n_stories'] == summary['retained_stories_by_trait'][trait], trait)
            total += int(counts.sum())
            mean = c['mean']
            mag = np.linalg.norm(mean, axis=1)
            np.testing.assert_allclose(mag, norms[:, i], rtol=1e-6)
            np.testing.assert_allclose(mean / mag[:, None], vectors[:, i], atol=1e-7)
            if args.stories_dir:
                rows = read_trait(args.stories_dir / f'{trait}.jsonl', entries[trait])
                check(_compute_trait_source_fingerprint(rows, None) == c['source_fingerprint'], trait + ' input')
    if folder.resolve() == (ROOT / 'results').resolve():
        check(total == 10058, 'reference total')
    print(f'OK | 20 traits | {total:,} / 24,000 retained | 460 unit vectors | shape {vectors.shape}')
    if args.stories_dir:
        print('OK | 20 input files and checkpoint source fingerprints match')


if __name__ == '__main__':
    main()
