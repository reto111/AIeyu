"""Replay current material facts and the bundled claim-context collection offline."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text('utf8'))


def local(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Outside evidence package')
    return path


def evaluate(expression, sources):
    op = expression['op']
    if op == 'field':
        value = sources[expression['source']]
        for key in expression['path']:
            value = value[key]
        return value
    values = [evaluate(e, sources) for e in expression['args']]
    if op == 'len' and len(values) == 1:
        return len(values[0])
    if op == 'sum':
        return sum(values)
    if op == 'product':
        result = 1
        for value in values:
            result *= value
        return result
    if op == 'literal' and not values:
        return expression['value']
    raise ValueError('Unsupported derivation')


def verify(root):
    manifest = read(root / 'manifest.json')
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if actual != set(manifest['files']) | {'manifest.json'}:
        raise ValueError('Evidence package file inventory differs')
    for name, expected in manifest['files'].items():
        if sha(local(root, name)) != expected:
            raise ValueError('Changed evidence file: ' + name)
    facts = read(local(root, manifest['facts']))
    sources = {}
    for key, pin in facts['sources'].items():
        path = local(root, pin['path'])
        if sha(path) != pin['sha256']:
            raise ValueError('Changed fact source: ' + key)
        sources[key] = read(path)
    ids = [r['fact_id'] for r in facts['facts']]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate fact ID')
    for row in facts['facts']:
        if evaluate(row['derivation'], sources) != row['value']:
            raise ValueError('Derived fact mismatch: ' + row['fact_id'])
    catalog = sources['catalog']
    payload = 0
    for package in catalog['packages']:
        pin = facts['sources']['package:' + package['key']]
        if pin['sha256'] != package['manifest_sha256']:
            raise ValueError('Catalog manifest binding differs')
        payload += len(sources['package:' + package['key']]['files'])
    table = {r['fact_id']: r['value'] for r in facts['facts']}
    if table['catalog_payload_files'] != payload:
        raise ValueError('Catalog payload count differs')
    if table['inline_groups'] != table['inline_bilingual_groups'] + table['inline_ru_only'] + table['inline_zh_only']:
        raise ValueError('Inline language partition differs')
    if table['source_groups'] != table['explicit_groups'] + table['numbered_held']:
        raise ValueError('Source state partition differs')
    if sources['delivery']['catalog_sha256'] != facts['sources']['catalog']['sha256']:
        raise ValueError('Delivery catalog binding differs')
    if sources['delivery_check']['delivery_manifest_sha256'] != facts['sources']['delivery']['sha256']:
        raise ValueError('Delivery verification binding differs')
    if facts['independent_semantic_review'] is not False or facts['natural_corpus_frequency_assessed'] is not False:
        raise ValueError('Unrecorded semantic certification')
    collection = local(root, manifest['claim_context_collection'])
    spec = importlib.util.spec_from_file_location('aspect_bundled_claim_reader', collection / 'aspect_claim_context_lookup.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    claims, ledger, reports, totals = module.load(collection)
    for key in ['total_claims', 'targeted_context_review_events', 'distinct_targeted_claims', 'without_targeted_context_record', 'supplemental_range_replays']:
        if table['claims_' + key] != totals[key]:
            raise ValueError('Claim coverage differs: ' + key)
    if len(module.select(claims, ledger)) != table['claims_default'] or len(module.select(claims, ledger, True)) != table['claims_explicit']:
        raise ValueError('Claim source policy differs')
    if any(r['state'] == 'withheld' for r in module.select(claims, ledger, True)):
        raise ValueError('Withheld claim visible')
    return dict(verified=True, facts=len(ids), source_json_files=len(sources),
                catalog_packages=len(catalog['packages']), catalog_payload_files=payload,
                corpus_source_groups=table['source_groups'], corpus_default_groups=table['default_groups'],
                corpus_explicit_groups=table['explicit_groups'], claim_coverage=totals,
                claim_collection_files=len(read(collection / 'manifest.json')['files']) + 1,
                independent_semantic_review=False, natural_corpus_frequency_assessed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    print(json.dumps(verify(args.root), ensure_ascii=False))
