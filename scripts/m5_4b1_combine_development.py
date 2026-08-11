#!/usr/bin/env python3
import argparse, csv, hashlib, json
from pathlib import Path

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, required=True)
    args = ap.parse_args()
    root = args.root.resolve()
    out = root / 'artifacts/m5_4b1'
    out.mkdir(parents=True, exist_ok=True)
    d2 = [json.loads(x) for x in (out / 'd2_manifest.jsonl').read_text().splitlines() if x.strip()]
    d1 = [json.loads(x) for x in (root / 'artifacts/m5_3a/fresh_manifest.jsonl').read_text().splitlines() if x.strip()]
    d0 = [json.loads(x) for x in (root / 'artifacts/m5_0b_v2/benchmark_manifest.jsonl').read_text().splitlines() if x.strip()]
    groups = []
    for source, original, current, label in [
        (d0, 'historical_development', 'development', 'D0'),
        (d1, 'consumed_confirmation', 'development_only', 'D1'),
        (d2, 'new_large_development', 'development', 'D2'),
    ]:
        for group in source:
            item = dict(group)
            item.update(dataset_source=label, original_status=original, current_use=current)
            groups.append(item)
    manifest = out / 'combined_development_manifest.jsonl'
    manifest.write_text(''.join(json.dumps(x, sort_keys=True) + '\n' for x in groups), encoding='utf-8')
    lock = {
        'groups': len(groups),
        'candidates': sum(len(x.get('candidates', [])) for x in groups),
        'manifest_sha256': sha(manifest),
        'sources': {'D0': len(d0), 'D1': len(d1), 'D2': len(d2)},
        'm5_3_status_preserved': all(x['original_status'] == 'consumed_confirmation' for x in groups if x['dataset_source'] == 'D1'),
    }
    lock['fingerprint'] = hashlib.sha256(json.dumps(lock, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    (out / 'combined_development_lock.json').write_text(json.dumps(lock, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    with (root / 'reports/m5_4b1_combined_summary.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['dataset_source', 'original_status', 'current_use', 'groups', 'candidates'])
        writer.writeheader()
        writer.writerows([
            {'dataset_source': 'D0', 'original_status': 'historical_development', 'current_use': 'development', 'groups': len(d0), 'candidates': sum(len(x.get('candidates', [])) for x in d0)},
            {'dataset_source': 'D1', 'original_status': 'consumed_confirmation', 'current_use': 'development_only', 'groups': len(d1), 'candidates': sum(len(x.get('candidates', [])) for x in d1)},
            {'dataset_source': 'D2', 'original_status': 'new_large_development', 'current_use': 'development', 'groups': len(d2), 'candidates': sum(len(x.get('candidates', [])) for x in d2)},
        ])
    print(json.dumps(lock, sort_keys=True))

if __name__ == '__main__':
    main()
