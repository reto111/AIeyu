"""Current corrected group view with frozen local marker and scope sidecars."""
import argparse
import collections
import json
from pathlib import Path

import aspect_research_lookup as base
from aspect_attribution_citation_bridge import projection as author_projection
from aspect_book_marker_lookup import load as load_markers
from aspect_corpus_marker_lookup import join_markers
from aspect_corpus_search import local, select, search
from aspect_fragment_scope_lookup import load as load_fragments
from aspect_judgment_scope_lookup import boundary, digest, read, sha, visible
from aspect_scope_union_lookup import load as load_scope, require

DEFAULT = Path(__file__).resolve().parents[1]/'data/processed/aspect_reference/research_query_profile_20261028_002.json'
KEYS = {'base_profile', 'scope_union_profile', 'fragments', 'marker_manifest'}
WARNING = '检索对象仍为教材来源组，不是独立自然句；范围侧表为原印局部标记和助手阅读。普通问号不作存疑标记，同段限制或片段判断不继承到整组；没有侧表记录也不表示正例。115范围词串含1对重叠和旧误命中，不累计成独立判断。'


def load(profile):
    profile = Path(profile).resolve()
    config = read(profile)
    require(config['schema'] == 'aspect_research_query_v2' and set(config['inputs']) == KEYS, 'Research v2 profile inventory differs')
    require(config['source_state_upgrades'] == 0 and config['independent_expert_reviews'] == 0 and config['pending_name_candidates_applied'] is False and config['natural_frequency_assessed'] is False, 'Unsupported research v2 certification')
    paths = {}
    for key, pin in config['inputs'].items():
        path = local(profile.parent, pin['path'])
        require(sha(path) == pin['sha256'], 'Research v2 input fingerprint differs: '+key)
        paths[key] = path
    core = base.load(paths['base_profile'])
    scope = load_scope(paths['scope_union_profile'])
    require(scope['units'] == core['units'], 'Research v2 scope source edition differs')
    parent = core['paths']['judgment_manifest'].parent
    fragments, fragment_paragraphs, fragment_events = load_fragments(parent, paths['fragments'])
    marker_root = paths['marker_manifest'].parent
    markers, marker_contexts, marker_scope = load_markers(marker_root)
    marker_units = read(marker_root/'source_units.json')
    require(len(marker_units) == 17 and set(marker_units) <= set(core['units']), 'Research v2 marker unit inventory differs')
    for code, unit in marker_units.items():
        require(all(unit[key] == core['units'][code][key] for key in ['source_text', 'candidate_text', 'source_unit_sha256', 'candidate_unit_sha256', 'state']), 'Research v2 marker source edition differs')
    marker_links = join_markers(core['rows'], markers, marker_units)
    scope_links, fragment_links = collections.defaultdict(list), collections.defaultdict(list)
    for group in core['rows']:
        for record in scope['records']:
            paragraph = scope['paragraphs'][record['residual_id']]
            if group['source_unit'] == paragraph['source_unit'] and max(group['source_start'], paragraph['source_start']) < min(group['source_end'], paragraph['source_end']):
                require(record['state'] == group['state'], 'Research v2 scope/group state differs')
                scope_links[group['example_id']].append(record)
    for fragment in fragments:
        for link in fragment['existing_group_links']:
            fragment_links[link['example_id']].append(fragment)
    return dict(profile_sha256=sha(profile), core=core, scope=scope, scope_links=dict(scope_links), fragment_links=dict(fragment_links), fragment_paragraphs=fragment_paragraphs, fragment_events=fragment_events, marker_links=marker_links, marker_contexts=marker_contexts, marker_scope=marker_scope)


def span_projection(data, code, start, end):
    core = data['core']
    if code in core['overlay']['source_units']:
        return author_projection(core['overlay']['source_units'][code], start, end)
    unit = core['units'][code]
    a, b = boundary(start, unit['edits']), boundary(end, unit['edits'])
    return dict(source_start=start, source_end=end, frozen_candidate_start=a, frozen_candidate_end=b, corrected_candidate_start=a, corrected_candidate_end=b, source_text=unit['source_text'][start:end], frozen_candidate_text=unit['candidate_text'][a:b], corrected_candidate_text=unit['candidate_text'][a:b])


def contexts(data, group, include_candidates=False, details=False):
    key = group['example_id']
    records = visible(data['scope_links'].get(key, []), include_candidates)
    fragments = visible(data['fragment_links'].get(key, []), include_candidates)
    markers = visible(data['marker_links'].get(key, []), include_candidates)
    ids = {r['record_id']for r in records}
    overlap = [edge for edge in data['scope']['overlaps'] if edge['left_record_id'] in ids and edge['right_record_id'] in ids]
    result = dict(scope_cue_records=len(records), scope_paragraphs=len({r['residual_id']for r in records}), scope_record_kinds=dict(collections.Counter(r['kind']for r in records)), scope_overlapping_cue_pairs=overlap, unstarred_exact_fragments=len(fragments), book_marker_records=len(markers), whole_group_acceptability_inferred=False)
    if details:
        result['scope_contexts'] = []
        for record in records:
            paragraph = data['scope']['paragraphs'][record['residual_id']]
            original_links = [link for link in data['core']['links']if link['event_id'] == record['record_id']and link['example_id'] == key]
            result['scope_contexts'].append(dict(record=record, paragraph=paragraph, projection=span_projection(data, record['source_unit'], paragraph['source_start'], paragraph['source_end']), relation='legacy_local_link_as_recorded'if original_links else'same_paragraph_background', legacy_links=original_links, semantic_judgment_inherited=False))
        result['unstarred_fragment_contexts'] = [dict(fragment=f, projection=span_projection(data, f['source_unit'], f['source_start'], f['source_end']), supporting_event=data['fragment_events'][f['supporting_event_id']], source_paragraph=data['fragment_paragraphs'][f['residual_id']], whole_group_acceptability_inferred=False)for f in fragments]
        result['book_marker_contexts'] = []
        for marker in markers:
            context = data['marker_contexts'][marker['context_collection']][marker['context_id']]
            result['book_marker_contexts'].append(dict(record=marker, context=context, marker_projection=span_projection(data, marker['source_code'], marker['source_start'], marker['source_end']), context_projection=span_projection(data, marker['source_code'], context['source_start'], context['source_end']), ordinary_question_punctuation_inherited_as_judgment=False))
    return result


def citation(data, group, layer, include_candidates):
    row = base.citation(data['core'], group, layer, include_candidates)
    # The legacy events are already present in scope_contexts; preserve target links there once.
    row['supplements'].pop('judgment_contexts', None)
    row['local_contexts'] = contexts(data, group, include_candidates, True)
    row['local_context_warning_zh'] = WARNING
    return row


def main():
    parser = argparse.ArgumentParser(description='当前例组查询002：署名纠偏、局部范围、原印标记及精确无星片段。')
    parser.add_argument('command', choices=['stats', 'show', 'search'])
    parser.add_argument('--profile', type=Path, default=DEFAULT)
    parser.add_argument('--include-candidates', action='store_true')
    parser.add_argument('--layer', choices=base.LAYERS, default='current_corrected_candidate_text')
    parser.add_argument('--id', action='append')
    parser.add_argument('--term', action='append')
    parser.add_argument('--match', choices=['substring','cyrillic_form'], default='substring')
    parser.add_argument('--only-with-context', action='store_true')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    if args.offset < 0 or not 1 <= args.limit <= 100:
        parser.error('offset must be nonnegative; limit must be 1–100')
    if args.command == 'show' and (not args.id or any(not key.strip()for key in args.id)):
        parser.error('show requires nonempty --id')
    if args.command == 'search' and (not args.term or any(not term.strip()for term in args.term)):
        parser.error('search requires nonempty --term')
    try:
        data = load(args.profile)
        eligible = select(data['core']['rows'], args.include_candidates)
        summaries = {g['example_id']:contexts(data,g,args.include_candidates)for g in eligible}
        selected = [g for g in eligible if not args.only_with_context or any(summaries[g['example_id']][key]for key in ['scope_cue_records','unstarred_exact_fragments','book_marker_records'])]
        value = dict(profile_sha256=data['profile_sha256'], frozen_source_groups=2178, eligible_groups=len(eligible), selected_groups=len(selected), groups_with_scope_context=sum(summaries[g['example_id']]['scope_cue_records']>0 for g in selected), groups_with_unstarred_fragments=sum(summaries[g['example_id']]['unstarred_exact_fragments']>0 for g in selected), groups_with_book_markers=sum(summaries[g['example_id']]['book_marker_records']>0 for g in selected), selected_layer=args.layer, pending_strekhnin_name_proposals_applied=False, source_state_upgrades=0, independent_expert_reviews=0, natural_frequency_assessed=False, warning_zh=WARNING)
        if args.command != 'stats':
            if args.command == 'show':
                chosen = [g for g in selected if g['example_id'] in set(args.id)]
            else:
                found = search([dict(g,candidate_text=g[args.layer])for g in selected], args.term, 'candidate_text', args.match)
                by_id = {g['example_id']:g for g in selected}
                chosen = [by_id[g['example_id']]for g in found]
                value.update(query_terms=args.term, match_mode=args.match, search_scope='selected_group_text_only_not_context_notes')
            value.update(matching_groups=len(chosen), records=[citation(data,g,args.layer,args.include_candidates)for g in chosen[args.offset:args.offset+args.limit]])
            if args.command == 'search':
                matches = {g['example_id']:g['literal_matches']for g in found}
                for row in value['records']:
                    row['literal_matches'] = matches[row['example_id']]
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f'Research v2 verification failed: {exc}\n')
    print(json.dumps(value,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
