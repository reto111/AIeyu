"""Optional title-only fallback for empty Tonglun lexical query extraction.

This is a development retrieval candidate, not a default RAG packet provider.
Nonempty original term extraction delegates unchanged to the frozen runtime.
"""
from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
import json
import math
from pathlib import Path
import re

VERSION = 'tonglun.title_bigram_empty_fallback.20261101.001'
CJK = re.compile(r'[\u4e00-\u9fff]+')
MAX_DF_FRACTION = 0.15
MIN_SHARED = 2


def grams(text):
    """Punctuation, whitespace and non-CJK characters remain boundaries."""
    return {run[i:i + 2] for run in CJK.findall(text) for i in range(len(run) - 1)}


def build_index(bundle):
    catalog = bundle['rows'] + bundle['excluded']
    if not catalog or len({row['code'] for row in catalog}) != len(catalog):
        raise ValueError('Catalog must be nonempty and have unique codes')
    titles = {}
    df = Counter()
    for row in catalog:
        full = grams(row['title'])
        leaf = grams(row['title'].split('/')[-1])
        titles[row['code']] = dict(full=full, leaf=leaf)
        df.update(full)
    n = len(catalog)
    weights = {g: 1 + math.log((n + 1) / (count + 1))
               for g, count in df.items() if count <= MAX_DF_FRACTION * n}
    return dict(titles=titles, weights=weights, catalog_size=n)


def search(runtime, bundle, question, *, allow_editorial=False,
           allow_normalized=False, limit=5, index=None):
    if not isinstance(question, str) or not 1 <= len(question.strip()) <= 2000:
        raise ValueError('Question must contain 1–2000 characters')
    if type(allow_editorial) is not bool or type(allow_normalized) is not bool:
        raise ValueError('Layer switches must be booleans')
    if type(limit) is not int or not 1 <= limit <= 10:
        raise ValueError('Limit must be 1–10')
    terms = runtime.lexical.extract_terms(question, bundle['forms'])
    if terms:
        hits, delegated_terms = runtime.search(
            bundle, question, allow_editorial=allow_editorial,
            allow_normalized=allow_normalized, limit=limit)
        return dict(hits=hits, route='original_nonempty_terms',
                    original_terms=delegated_terms, fallback_grams=[])
    index = build_index(bundle) if index is None else index
    # Select bodies/layers through the existing gate. Fallback itself reads titles only.
    allowed = runtime.gate.select(bundle['rows'], bundle['provenance'],
                                  allow_editorial, allow_normalized)
    query = grams(question) & index['weights'].keys()
    hits = []
    if len(query) >= MIN_SHARED:
        for row in allowed:
            title = index['titles'][row['code']]
            shared = query & title['full']
            if len(shared) < MIN_SHARED:
                continue
            score = sum(index['weights'][g] ** 2 *
                        (3 * (g in title['leaf']) + (g in title['full']))
                        for g in sorted(shared)) / math.sqrt(max(1, len(title['full'])))
            hits.append(dict(volume=row['volume'], code=row['code'],
                             score=round(score, 8), source_kind=row['source_kind']))
    hits.sort(key=lambda x: (-x['score'], x['volume'], x['code']))
    return dict(hits=hits[:limit], route='title_bigram_empty_fallback',
                original_terms=[], fallback_grams=sorted(query))


def load_runtime(folder):
    folder = Path(folder).resolve()
    spec = importlib.util.spec_from_file_location('tonglun_bigram_original', folder / 'rag302.py')
    runtime = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runtime)
    return runtime, runtime.load_bundle(folder)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bundle', required=True, type=Path)
    ap.add_argument('--question', required=True)
    ap.add_argument('--allow-editorial', action='store_true')
    ap.add_argument('--allow-normalized', action='store_true')
    ap.add_argument('--limit', type=int, default=5)
    args = ap.parse_args()
    runtime, bundle = load_runtime(args.bundle)
    result = search(runtime, bundle, args.question,
                    allow_editorial=args.allow_editorial,
                    allow_normalized=args.allow_normalized, limit=args.limit)
    result.update(candidate_version=VERSION, independent_acceptance=False,
                  integrated_into_packet_preparation=False)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
