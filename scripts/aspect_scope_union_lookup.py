"""Read the frozen union of local judgment and qualifier contexts, without labels."""
import argparse
import collections
import json
import re
from pathlib import Path

from aspect_judgment_scope_lookup import boundary, digest, load as load_parent, read, sha, visible
from aspect_scope_qualifier_lookup import load as load_qualifiers

DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / 'data/processed/aspect_reference/scope_union_profile_20261028_001.json'
if Path(__file__).with_name('scope_union_profile.json').is_file():
    DEFAULT_PROFILE = Path(__file__).with_name('scope_union_profile.json')
KEYS = {'parent', 'inventory', 'qualifier_packet', 'qualifier_review', 'nearby_review'}
NEARBY_PATTERNS = ['远非所有', '不都是', '不全是', '并不是所有', '并不是说', '不等于说']
PARAGRAPH_FIELDS = ['residual_id', 'source_unit', 'unit_title', 'state', 'source_start', 'source_end', 'source_text', 'source_text_sha256', 'candidate_text', 'candidate_text_sha256', 'source_unit_sha256', 'candidate_unit_sha256', 'edits', 'page_evidence']
WARNING = '这是教材局部观点及助手范围说明；115条词串记录、114个重叠区间簇均不是独立判断或负例数，含旧字面误命中。无记录不表示正例。候选文本为冻结002层，已确认署名纠偏另见当前版例组查询；不解除隔离，不统计自然频率。'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(profile_path):
    profile_path = Path(profile_path).resolve()
    if profile_path.name == 'scope_union_profile.json':
        manifest = read(profile_path.parent / 'manifest.json')
        actual = {p.relative_to(profile_path.parent).as_posix() for p in profile_path.parent.rglob('*') if p.is_file()}
        require(actual == set(manifest['files']) | {'manifest.json'}, 'Union bundle payload differs')
        for name, expected in manifest['files'].items():
            path = (profile_path.parent / name).resolve()
            require(path.is_relative_to(profile_path.parent) and sha(path) == expected, 'Union bundle fingerprint differs')
    profile = read(profile_path)
    require(profile['schema'] == 'aspect_scope_union_v1' and set(profile['sources']) == KEYS, 'Union profile inventory differs')
    require(profile['source_state_upgrades'] == 0 and profile['independent_expert_reviews'] == 0 and profile['natural_frequency_assessed'] is False, 'Unsupported union certification')
    paths = {}
    for key, entry in profile['sources'].items():
        relative = Path(entry['path'])
        require(not relative.is_absolute() and '..' not in relative.parts, 'Outside union source path')
        path = (profile_path.parent / relative).resolve()
        require(path.is_relative_to(profile_path.parent), 'Outside union source path')
        pin = path / 'manifest.json' if key == 'parent' else path
        require(sha(pin) == entry['sha256'], 'Union source fingerprint differs')
        paths[key] = path
    events, old_paragraphs, groups, links, units = load_parent(paths['parent'])
    qualifiers, qualifier_paragraphs, windows = load_qualifiers(paths['parent'], paths['qualifier_packet'], paths['qualifier_review'], paths['inventory'])
    nearby = read(paths['nearby_review'])
    require(nearby['inventory_sha256'] == sha(paths['inventory']) and nearby['old_25_packet_sha256'] == sha(paths['qualifier_packet']) and nearby['old_25_review_sha256'] == sha(paths['qualifier_review']), 'Nearby source binding differs')
    require(nearby['patterns'] == NEARBY_PATTERNS and nearby['source_state_upgrades'] == 0 and nearby['independent_expert_reviews'] == 0 and nearby['natural_frequency_assessed'] is False, 'Unsupported nearby scope')
    inventory_rows = [json.loads(line) for line in paths['inventory'].read_text('utf8').splitlines()]
    inventory = {row['residual_id']: row for row in inventory_rows}
    require(len(inventory) == len(inventory_rows) == 1333, 'Residual inventory differs')
    expected_nearby = {key for key, row in inventory.items() if any(term in row['source_text'] for term in NEARBY_PATTERNS)}
    records = []
    paragraphs = {}

    def add_paragraph(row):
        projection = {key: row[key] for key in PARAGRAPH_FIELDS}
        key = projection['residual_id']
        require(key not in paragraphs or paragraphs[key] == projection, 'Overlapping union paragraph differs')
        u = units[row['source_unit']]
        a, b = row['source_start'], row['source_end']
        require(0 <= a < b <= len(u['source_text']) and u['source_text'][a:b] == row['source_text'] and digest(row['source_text']) == row['source_text_sha256'] and row['state'] == u['state'], 'Union source paragraph differs')
        local_edits = [edit for edit in u['edits'] if a <= edit['start'] and edit['start'] + len(edit['old']) <= b]
        require(row['source_unit_sha256'] == u['source_unit_sha256'] and row['candidate_unit_sha256'] == u['candidate_unit_sha256'] and row['edits'] == local_edits, 'Union paragraph unit binding differs')
        require(u['candidate_text'][boundary(a, u['edits']):boundary(b, u['edits'])] == row['candidate_text'] and digest(row['candidate_text']) == row['candidate_text_sha256'], 'Union candidate projection differs')
        paragraphs[key] = projection

    def add_record(kind, original, row, record_id):
        cue = original['cue']
        term = cue.get('term', cue.get('cue'))
        a, b = cue['source_start'], cue['source_end']
        require(row['source_start'] <= a < b <= row['source_end'] and units[row['source_unit']]['source_text'][a:b] == term, 'Union cue differs')
        records.append(dict(record_id=record_id, kind=kind, residual_id=row['residual_id'], source_unit=row['source_unit'], state=row['state'], cue=dict(term=term, source_start=a, source_end=b), original_record=original))

    for row in old_paragraphs.values():
        add_paragraph(row)
    for event in events:
        add_record('legacy_judgment', event, old_paragraphs[event['residual_id']], event['event_id'])
    for row in qualifier_paragraphs.values():
        add_paragraph(row)
    for record in qualifiers:
        add_record('scope_qualifier', record, qualifier_paragraphs[record['residual_id']], record['record_id'])
    near_ids = []
    for index, record in enumerate(nearby['records'], 1):
        row = record['paragraph']
        key = row['residual_id']
        near_ids.append(key)
        require(key in inventory and row == inventory[key], 'Nearby inventory paragraph differs')
        hits = [dict(term=term, source_start=row['source_start'] + match.start(), source_end=row['source_start'] + match.end()) for term in NEARBY_PATTERNS for match in re.finditer(re.escape(term), row['source_text'])]
        require(hits == [record['cue']] and record['record_id'] == f'AS-NEARBY-QUANTIFIER-{index:03}', 'Nearby cue inventory differs')
        overlap = [q['record_id'] for q in qualifiers if q['source_unit'] == row['source_unit'] and max(hits[0]['source_start'], q['cue']['source_start']) < min(hits[0]['source_end'], q['cue']['source_end'])]
        require(overlap == record['overlapping_old_25_record_ids'], 'Nearby cue overlap differs')
        require(all(record[key] is False for key in ['independent_judgment_count_inferred', 'global_grammar_label_assigned', 'independent_expert_review', 'source_state_upgraded']), 'Unsupported nearby certification')
        add_paragraph(row)
        add_record('nearby_quantifier', record, row, record['record_id'])
    require(len(near_ids) == len(set(near_ids)) == 4 and set(near_ids) == expected_nearby, 'Nearby paragraph inventory differs')
    require(len(paragraphs) == 92 and len(records) == len({r['record_id'] for r in records}) == 115, 'Union inventory differs')
    require(nearby['combined_with_old70_distinct_paragraphs'] == len(paragraphs) and nearby['new_paragraphs_over_old90'] == len(set(near_ids) - (set(old_paragraphs) | set(qualifier_paragraphs))) == 2, 'Nearby union count differs')
    overlaps = []
    for index, left in enumerate(records):
        for right in records[index + 1:]:
            if left['residual_id'] == right['residual_id'] and max(left['cue']['source_start'], right['cue']['source_start']) < min(left['cue']['source_end'], right['cue']['source_end']):
                overlaps.append(dict(left_record_id=left['record_id'], right_record_id=right['record_id'], residual_id=left['residual_id'], independent_judgment_inferred=False))
    require(len(overlaps) == 1 and overlaps[0]['left_record_id'] == 'AS-SCOPE-QUALIFIER-023' and overlaps[0]['right_record_id'] == 'AS-NEARBY-QUANTIFIER-004', 'Union overlap inventory differs')
    return dict(records=records, paragraphs=paragraphs, groups=groups, legacy_links=links, overlaps=overlaps, qualifier_windows=windows, units=units)


def result(data, command='stats', include_candidates=False, record_id=None, query=None, example_id=None, offset=0, limit=10):
    selected = visible(data['records'], include_candidates)
    groups = {g['example_id']: g for g in visible(data['groups'], include_candidates)}
    if example_id:
        group = groups.get(example_id)
        selected = [r for r in selected if group and r['source_unit'] == group['source_unit'] and max(data['paragraphs'][r['residual_id']]['source_start'], group['source_start']) < min(data['paragraphs'][r['residual_id']]['source_end'], group['source_end'])]
    if record_id:
        selected = [r for r in selected if record_id in (r['record_id'], r['residual_id'])]
    if query:
        terms = query.casefold().split()
        selected = [r for r in selected if all(term in json.dumps(dict(record=r, paragraph=data['paragraphs'][r['residual_id']]), ensure_ascii=False).casefold() for term in terms)]
    ids = {r['record_id'] for r in selected}
    overlap = [edge for edge in data['overlaps'] if edge['left_record_id'] in ids and edge['right_record_id'] in ids]
    output = dict(archived_paragraphs=92, archived_cue_records=115, archived_overlap_components=114, visible_paragraphs=len({r['residual_id'] for r in selected}), visible_cue_records=len(selected), record_kinds=dict(collections.Counter(r['kind'] for r in selected)), visible_overlapping_cue_pairs=overlap, source_state_upgrades=0, independent_expert_reviews=0, natural_frequency_assessed=False, warning_zh=WARNING)
    if command != 'stats':
        output['records'] = []
        for record in selected[offset:offset + limit]:
            paragraph = data['paragraphs'][record['residual_id']]
            nearby_groups = []
            for gid, group in groups.items():
                if group['source_unit'] != record['source_unit'] or max(paragraph['source_start'], group['source_start']) >= min(paragraph['source_end'], group['source_end']):
                    continue
                relations = [l for l in data['legacy_links'] if l['event_id'] == record['record_id'] and l['example_id'] == gid]
                nearby_groups.append(dict(example_id=gid, state=group['state'], relation='legacy_link_as_recorded' if relations else 'same_paragraph_background', legacy_links=relations, semantic_judgment_inherited=False))
            unit = data['units'][paragraph['source_unit']]
            output['records'].append(dict(record=record, paragraph=paragraph, candidate_start=boundary(paragraph['source_start'], unit['edits']), candidate_end=boundary(paragraph['source_end'], unit['edits']), related_groups=nearby_groups, qualifier_windows=[w for w in data['qualifier_windows'] if w['residual_id'] == paragraph['residual_id']]))
        output['returned_records'] = len(output['records'])
    return output


def main():
    parser = argparse.ArgumentParser(description='92段局部判断与限定语联合回查；词串位置不等于独立判断。')
    parser.add_argument('command', choices=['stats', 'show', 'lookup'])
    parser.add_argument('--profile', type=Path, default=DEFAULT_PROFILE)
    parser.add_argument('--include-candidates', action='store_true')
    parser.add_argument('--id')
    parser.add_argument('--query')
    parser.add_argument('--example-id')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    if args.offset < 0 or not 1 <= args.limit <= 100:
        parser.error('offset must be nonnegative; limit must be 1–100')
    if args.command == 'show' and not args.id:
        parser.error('show requires --id')
    if args.command == 'lookup' and not (args.query or args.example_id):
        parser.error('lookup requires --query or --example-id')
    try:
        data = load(args.profile)
        output = result(data, args.command, args.include_candidates, args.id, args.query, args.example_id, args.offset, args.limit)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f'Scope union verification failed: {exc}\n')
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
