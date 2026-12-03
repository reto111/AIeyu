"""Standard-library reader for a frozen group snapshot; no network or project imports."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import sys

LAYERS = {
    'source': ('source', 'source_unit_sha256', 'source'),
    'frozen': ('frozen_candidate', 'frozen_candidate_unit_sha256', 'frozen_candidate'),
    'current': ('current_corrected_candidate', 'current_candidate_unit_sha256', 'corrected_candidate'),
}
WARNING = ('教材来源组快照，不是独立自然句或频率样本。来源提示只及目标片段，'
           '不认证整组原作原句、语义正确或传播方向；无提示不证明无外证。'
           '本包不含完整单元正文和外部原件，不能重放全部上游审核。')


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def local(root, name):
    path = (root / name).resolve()
    require(path.is_relative_to(root), 'File path escapes snapshot')
    return path


def load(root):
    root = Path(root).resolve()
    manifest = json.loads((root / 'manifest.json').read_text('utf8'))
    require(manifest['schema'] == 'aspect_portable_group_snapshot_v1', 'Snapshot schema differs')
    require(manifest['natural_frequency_assessed'] is False
            and manifest['independent_expert_reviews'] == manifest['source_state_upgrades'] == 0,
            'Snapshot certification boundary differs')
    for name, pin in manifest['files'].items():
        path = local(root, name)
        require(path.stat().st_size == pin['bytes'] and sha(path) == pin['sha256'],
                'Snapshot input differs: ' + name)
    payload = local(root, manifest['group_payload'])
    require(manifest['group_payload'] in manifest['files'], 'Unpinned group payload')
    rows = [json.loads(line) for line in payload.read_text('utf8').splitlines()]
    require(len(rows) == 2178 and len({r['example_id'] for r in rows}) == 2178,
            'Group inventory differs')
    require(collections.Counter(r['state'] for r in rows) == {
        'original_source_ready': 511, 'model_editorial_candidate': 1550, 'withheld': 117},
        'Group state counts differ')
    relation_count = 0
    for row in rows:
        state = row['state']
        require(row['eligible_default'] is (state == 'original_source_ready')
                and row['eligible_including_candidates'] is (state != 'withheld')
                and row['withheld'] is (state == 'withheld'), 'Eligibility differs')
        require(row['independent_semantic_gold'] is False
                and row['unmodified_fiction_sentence_certified'] is False
                and row['independent_natural_event_count'] is None, 'Group certification differs')
        for prefix, unit_hash_key, _ in LAYERS.values():
            text = row[prefix + '_text']
            require(len(text) == row[prefix + '_end'] - row[prefix + '_start']
                    and digest(text) == row[prefix + '_text_sha256'], 'Layer text or length differs')
            require(len(row[unit_hash_key]) == 64, 'Unit hash missing')
        relations = row['source_provenance']
        require(row['source_provenance_record_count'] == len(relations)
                and row['source_provenance_roles'] == sorted({r['role'] for r in relations}),
                'Provenance inventory differs')
        require(row['external_relation_status'] == (
            'target_scoped_relationship_recorded' if relations else 'not_assessed_by_this_overlay'),
            'Provenance assessment status differs')
        if relations:
            relation_count += 1
        for rel in relations:
            require(rel['example_id'] == row['example_id'] and rel['source_unit'] == row['source_unit']
                    and rel['state'] == state, 'Provenance identity differs')
            require(rel['whole_group_original_sentence_certified'] is False
                    and rel['independent_semantic_review'] is False
                    and rel['independent_natural_observation_added'] is False,
                    'Provenance certification differs')
            projection = rel['target_projection']
            for prefix, _, target_prefix in LAYERS.values():
                a = projection[target_prefix + '_start'] - row[prefix + '_start']
                b = projection[target_prefix + '_end'] - row[prefix + '_start']
                require(0 <= a < b <= len(row[prefix + '_text'])
                        and row[prefix + '_text'][a:b] == projection[target_prefix + '_text'],
                        'Provenance target projection differs')
            require(rel['target_source_start'] == projection['source_start']
                    and rel['target_source_end'] == projection['source_end']
                    and rel['target_source_text'] == projection['source_text']
                    and digest(rel['target_source_text']) == rel['target_source_text_sha256'],
                    'Provenance source target differs')
    require(relation_count == 15, 'Selected provenance coverage differs')
    return rows


def visible(rows, scope):
    return [r for r in rows if scope == 'archive' or
            r['eligible_including_candidates' if scope == 'candidates' else 'eligible_default']]


def present(row, layer):
    prefix, unit_hash_key, target_prefix = LAYERS[layer]
    provenance = []
    for rel in row['source_provenance']:
        projection = rel['target_projection']
        whole = (projection[target_prefix + '_start'] == row[prefix + '_start']
                 and projection[target_prefix + '_end'] == row[prefix + '_end'])
        provenance.append(dict(rel, projection_scope='whole_group_record' if whole else 'subgroup_record',
                               projection_scope_is_not_quote_work_attribution=True))
    return dict(example_id=row['example_id'], source_unit=row['source_unit'], state=row['state'],
                layer=layer, text=row[prefix + '_text'],
                unit_start=row[prefix + '_start'], unit_end=row[prefix + '_end'],
                text_sha256=row[prefix + '_text_sha256'], unit_sha256=row[unit_hash_key],
                group_pdf_pages_not_quote_glyph_bounds=row['book_pdf_pages'],
                group_printed_pages=row['book_printed_pages'],
                external_relation_status=row['external_relation_status'],
                source_provenance=provenance,
                selected_provenance_projection_prefix=target_prefix,
                semantic_gold=False, natural_event_count=None,
                coordinate_system='zero_based_codepoint_half_open_in_selected_unit_layer')


def quote_locations(text, quote):
    positions = []
    at = 0
    while True:
        at = text.find(quote, at)
        if at < 0:
            return positions
        positions.append((at, at + len(quote)))
        at += 1


def main():
    # Stable UTF-8 for Windows pipes as well as interactive terminals.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=WARNING)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--scope', choices=['default', 'candidates', 'archive'], default='default')
    parser.add_argument('--layer', choices=list(LAYERS), default='current')
    parser.add_argument('--only-with-provenance', action='store_true')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('verify'); sub.add_parser('stats')
    show = sub.add_parser('show'); show.add_argument('--id', required=True)
    search = sub.add_parser('search'); search.add_argument('--term', action='append', required=True)
    search.add_argument('--limit', type=int, default=10)
    cite = sub.add_parser('check-citation'); cite.add_argument('--id', required=True)
    cite.add_argument('--quote', required=True); cite.add_argument('--occurrence', type=int)
    args = parser.parse_args()
    try:
        allrows = load(args.root)
        rows = visible(allrows, args.scope)
        if args.only_with_provenance:
            rows = [r for r in rows if r['source_provenance']]
        output = dict(warning=WARNING, scope=args.scope, layer=args.layer)
        if args.command in ['stats', 'verify']:
            output.update(archive_groups_verified=len(allrows), selected_textbook_groups=len(rows),
                          selected_groups_with_provenance=sum(bool(r['source_provenance']) for r in rows),
                          selected_states=dict(collections.Counter(r['state'] for r in rows)),
                          group_layer_hashes_checked=6534, upstream_unit_bodies_replayed=False,
                          source_state_upgrades=0, independent_expert_reviews=0,
                          natural_frequency_assessed=False)
        elif args.command == 'search':
            require(1 <= args.limit <= 2178, 'Limit must be between 1 and 2178')
            require(all(t.strip() for t in args.term), 'Search terms must be nonblank')
            terms = [t.casefold() for t in args.term]
            key = LAYERS[args.layer][0] + '_text'
            matches = [r for r in rows if all(t in r[key].casefold() for t in terms)]
            output.update(search_scope='selected_group_text_only; provenance_notes_not_searched',
                          matched_textbook_groups=len(matches), returned_groups=min(len(matches),args.limit),
                          results=[present(r,args.layer) for r in matches[:args.limit]])
        else:
            selected = [r for r in rows if r['example_id'] == args.id]
            require(bool(selected), 'ID unavailable in selected scope')
            result = present(selected[0],args.layer)
            if args.command == 'check-citation':
                require(bool(args.quote.strip()), 'Quote must be nonblank')
                found = quote_locations(result['text'],args.quote)
                require(bool(found), 'Quote not verbatim in selected layer')
                require(args.occurrence is not None or len(found) == 1,
                        'Quote is ambiguous; select a one-based --occurrence')
                number = 1 if args.occurrence is None else args.occurrence
                require(1 <= number <= len(found), 'Occurrence outside quote matches')
                a,b = found[number-1]
                quote_start = result['unit_start'] + a
                quote_end = result['unit_start'] + b
                projection_prefix = LAYERS[args.layer][2]
                overlaps = []
                for rel in result['source_provenance']:
                    projection = rel['target_projection']
                    left = max(quote_start, projection[projection_prefix + '_start'])
                    right = min(quote_end, projection[projection_prefix + '_end'])
                    if left < right:
                        overlaps.append(dict(record_id=rel['record_id'], role=rel['role'],
                                             projection_scope=rel['projection_scope'],
                                             overlap_unit_start=left, overlap_unit_end=right,
                                             overlap_is_not_semantic_support=True))
                result.update(quote=args.quote, quote_occurrence=number, exact_match_count=len(found),
                              quote_group_start=a, quote_group_end=b,
                              quote_unit_start=result['unit_start']+a,
                              quote_unit_end=result['unit_start']+b,
                              quote_overlapping_provenance_records=overlaps,
                              result_scope='verbatim_group_membership_only_not_semantic_support')
            output['result'] = result
        print(json.dumps(output,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,TypeError) as exc:
        parser.exit(2,'Snapshot rejected: '+str(exc)+'\n')


if __name__ == '__main__':
    main()
