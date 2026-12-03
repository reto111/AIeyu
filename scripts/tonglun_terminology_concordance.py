"""Research-only literal term/main-text links, with two independent version axes."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

VERSION = 'tonglun.literal_term_main_concordance.20261101.001'
TERM_MODES = ('firstpass', 'proposal')
BODY_VERSIONS = ('original_transcription', 'snapshot')


def form_id(text):
    return 'F' + hashlib.sha256(text.encode('utf8')).hexdigest()[:24]


def offsets(text, form):
    if not form:
        raise ValueError('Empty term form')
    result = []
    start = 0
    while True:
        at = text.find(form, start)
        if at < 0:
            return result
        result.append(at)
        start = at + len(form)


def descriptors(term):
    result = [dict(field='Chinese', text=term['chinese'], declared_language='Chinese')]
    result += [dict(field='original_correspondence', text=text,
                    declared_language=term.get('original_correspondence_language', 'Russian'))
               for text in term['russian_alternatives']]
    seen = set()
    unique = []
    for row in result:
        key = (row['field'], row['text'])
        if key in seen:
            continue
        seen.add(key)
        unique.append(dict(field=row['field'], declared_language=row['declared_language'],
                           form_id=form_id(row['text'])))
    return unique


def build_data(bundle, appendix_rows):
    terms = []
    texts = {}
    for row in appendix_rows:
        if row['kind'] != 'terminology':
            continue
        modes = {}
        for mode, key in [('firstpass', 'original'), ('proposal', 'proposal')]:
            term = row[key]
            for text in [term['chinese'], *term['russian_alternatives']]:
                fid = form_id(text)
                if fid in texts and texts[fid] != text:
                    raise ValueError('Form identifier collision')
                texts[fid] = text
            modes[mode] = descriptors(term)
        terms.append(dict(row_id=row['id'], appendix=row, modes=modes))
    if len({x['row_id'] for x in terms}) != len(terms):
        raise ValueError('Repeated source row id')
    forms = {}
    for fid, text in sorted(texts.items()):
        matches = {}
        for version, key in [('original_transcription', 'original_body'), ('snapshot', 'body')]:
            matches[version] = {}
            for row in sorted(bundle['rows'], key=lambda x: x['code']):
                found = offsets(row[key], text)
                if found:
                    matches[version][row['code']] = found
        forms[fid] = dict(text=text, matches=matches)
    return dict(version=VERSION, terms=terms, forms=forms,
                method='Case-sensitive literal nonoverlapping substrings; no normalization, morphology or equivalence inference')


def summarize(data, bundle):
    bycode = {x['code']: x for x in bundle['rows']}
    result = {}
    for mode in TERM_MODES:
        for version in BODY_VERSIONS:
            occurrences = pairs = 0
            with_ready = with_research = without = 0
            for row in data['terms']:
                units = set()
                for d in row['modes'][mode]:
                    matches = data['forms'][d['form_id']]['matches'][version]
                    pairs += len(matches)
                    occurrences += sum(map(len, matches.values()))
                    units.update(matches)
                with_ready += any(bycode[c]['source_kind'] == 'baseline_ready' for c in units)
                with_research += any(bycode[c]['source_kind'] != 'baseline_ready' for c in units)
                without += not units
            result[mode + '__' + version] = dict(term_rows=len(data['terms']),
                form_unit_pairs=pairs, literal_offsets_counted_per_source_row=occurrences,
                rows_with_ready_match=with_ready, rows_with_unapproved_match=with_research,
                rows_without_literal_match=without)
    return result


def lookup(runtime, bundle, data, *, research_appendix=False, query=None, row_id=None,
           term_mode='firstpass', body_version='snapshot', allow_editorial=False,
           allow_normalized=False, claim_origin='snapshot_text', limit=10):
    if not research_appendix:
        return dict(status='research_appendix_flag_required', rows=[])
    if term_mode not in TERM_MODES or body_version not in BODY_VERSIONS:
        raise ValueError('Unknown term or body layer')
    if (query is None) == (row_id is None) or (query is not None and not query):
        raise ValueError('Use exactly one nonempty query or row id')
    if type(limit) is not int or not 1 <= limit <= 1000:
        raise ValueError('Limit must be 1–1000')
    allowed = {x['code'] for x in runtime.gate.select(bundle['rows'], bundle['provenance'],
                                                    allow_editorial, allow_normalized)}
    bycode = {x['code']: x for x in bundle['rows']}
    selected = []
    for row in data['terms']:
        forms = row['modes'][term_mode]
        if row_id is not None:
            match = row['row_id'] == row_id
        else:
            match = any(query in data['forms'][d['form_id']]['text'] for d in forms)
        if match:
            selected.append(row)
    results = []
    for row in selected[:limit]:
        forms = []
        for desc in row['modes'][term_mode]:
            indexed = data['forms'][desc['form_id']]
            units = []
            for code, expected in indexed['matches'][body_version].items():
                if code not in allowed:
                    continue
                locations = runtime.locate_quote(bundle, code, indexed['text'],
                                                 version=body_version,
                                                 claim_origin=claim_origin)
                if [x['start'] for x in locations] != expected:
                    raise ValueError('Indexed positions differ from source replay')
                units.append(dict(code=code, volume=bycode[code]['volume'],
                                  source_kind=bycode[code]['source_kind'], locations=locations))
            forms.append(dict(field=desc['field'], declared_language=desc['declared_language'],
                              text=indexed['text'], main_units=units))
        results.append(dict(appendix_row=row['appendix'], term_mode=term_mode,
                            body_version=body_version, linked_forms=forms,
                            term_formally_approved=False, semantic_correspondence_verified=False))
    return dict(status='research_literal_links', matched_term_rows=len(selected),
                returned_term_rows=len(results), omitted_term_rows=max(0, len(selected)-limit),
                default_main_units=175, rows=results,
                limits='Source rows retained independently; literal links are not translation judgments or natural-corpus frequencies; original_print never certified automatically')


def load(folder):
    root = Path(folder).resolve()
    manifest = json.loads((root/'manifest.json').read_text(encoding='utf8'))
    for x in manifest['files']:
        p = root/x['relative_path']
        if hashlib.sha256(p.read_bytes()).hexdigest() != x['sha256']:
            raise ValueError('Changed concordance file: '+x['relative_path'])
    spec = importlib.util.spec_from_file_location('term_main_runtime', root/'runtime/rag302.py')
    runtime = importlib.util.module_from_spec(spec); spec.loader.exec_module(runtime)
    bundle = runtime.load_bundle(root/'runtime')
    data = json.loads((root/'form_index.json').read_text(encoding='utf8'))
    return runtime, bundle, data


def main():
    import sys
    sys.dont_write_bytecode = True
    sys.stdout.reconfigure(encoding='utf8')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--folder', type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument('--research-appendix', action='store_true')
    ap.add_argument('--query'); ap.add_argument('--row-id')
    ap.add_argument('--term-mode', choices=TERM_MODES, default='firstpass')
    ap.add_argument('--body-version', choices=BODY_VERSIONS, default='snapshot')
    ap.add_argument('--allow-editorial', action='store_true')
    ap.add_argument('--allow-normalized', action='store_true')
    ap.add_argument('--claim-origin', choices=['snapshot_text','original_transcription','original_print'], default='snapshot_text')
    ap.add_argument('--limit', type=int, default=10)
    ap.add_argument('--rebuild-check', action='store_true')
    args = ap.parse_args()
    if not args.research_appendix:
        print(json.dumps(dict(status='research_appendix_flag_required', rows=[])))
        return
    runtime, bundle, data = load(args.folder)
    if args.rebuild_check:
        if not args.allow_editorial or not args.allow_normalized:
            raise ValueError('Full-layer rebuild audit requires both research body switches')
        raw = [json.loads(s) for s in (args.folder/'appendix_rows.jsonl').read_text(encoding='utf8').splitlines()]
        rebuilt = build_data(bundle, raw)
        if rebuilt != data:
            raise ValueError('Literal index rebuild differs')
        result = dict(status='index_rebuild_equal', summaries=summarize(rebuilt,bundle),
                      independent_reviews=0, semantic_correspondence_verified=False)
    else:
        result = lookup(runtime,bundle,data,research_appendix=True,query=args.query,row_id=args.row_id,
                        term_mode=args.term_mode,body_version=args.body_version,
                        allow_editorial=args.allow_editorial,allow_normalized=args.allow_normalized,
                        claim_origin=args.claim_origin,limit=args.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
