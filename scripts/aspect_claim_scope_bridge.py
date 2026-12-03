"""Bind 350 frozen model claims to local scope contexts by source coordinates."""
import argparse
import collections
import json
from pathlib import Path

from aspect_judgment_scope_lookup import boundary, digest, read, sha, visible
from aspect_scope_union_lookup import DEFAULT_PROFILE, load as load_union, require

W = Path(__file__).resolve().parents[1] / 'data/processed/aspect_reference'
C = W / 'research_exports/aspect_study_cards_20261023_002'
REPORT = W / 'reviews/claim_scope_bridge_20261028_001.json'
WARNING = '坐标相交只提供局部回查入口，不证明主张被支持、遗漏限定语或应改为负例；无相交也不证明安全。38条同段提示词在引句外不是38项错误。原主张与冻结候选002保持不变，署名纠偏须另查当前例组查询。独立专家评价0。'


def derive(profile, cards_root):
    data = load_union(profile)
    manifest = read(cards_root / 'manifest.json')
    for name in ['cards.jsonl', 'claims.jsonl']:
        require(sha(cards_root / name) == manifest['files'][name], 'Claim collection fingerprint differs')
    cards = [json.loads(line) for line in (cards_root / 'cards.jsonl').read_text('utf8').splitlines()]
    claims = [json.loads(line) for line in (cards_root / 'claims.jsonl').read_text('utf8').splitlines()]
    require(len(cards) == len({c['code'] for c in cards}) == 100 and {c['code'] for c in cards} == set(data['units']), 'Claim card inventory differs')
    expected = [dict(code=card['code'], title=card['title'], state=card['state'], claim_number=index, content_kind='model_paraphrase_with_original_quote', **claim) for card in cards for index, claim in enumerate(card['claims'], 1)]
    require(claims == expected and len(claims) == 350 and manifest['claim_count'] == 350 and manifest['card_count'] == 100, 'Expanded claim inventory differs')
    for card in cards:
        unit = data['units'][card['code']]
        require(card['state'] == unit['state'] and card['source_body_sha256'] == unit['source_unit_sha256'] and card['candidate_body_sha256'] == unit['candidate_unit_sha256'], 'Claim card unit binding differs')
        require(card['independent_semantic_review'] is False, 'Unsupported independent claim certification')
    rows = []
    for claim in claims:
        unit = data['units'][claim['code']]
        start, end = claim['source_start'], claim['source_end']
        require(0 <= start < end <= len(unit['source_text']) and unit['source_text'][start:end] == claim['quote'] and digest(claim['quote']) == claim['quote_sha256'], 'Claim original quote differs')
        require(claim['state'] == unit['state'] and claim['independent_semantic_review'] is False, 'Claim state or review differs')
        bindings = []
        for record in data['records']:
            paragraph = data['paragraphs'][record['residual_id']]
            if claim['code'] != record['source_unit'] or max(start, paragraph['source_start']) >= min(end, paragraph['source_end']):
                continue
            a, b = record['cue']['source_start'], record['cue']['source_end']
            relation = 'fully_quoted_cue' if start <= a < b <= end else 'partially_quoted_cue' if max(start, a) < min(end, b) else 'same_paragraph_cue_outside_quote'
            target_relation = 'no_selected_target_anchor'
            if record['kind'] == 'legacy_judgment':
                original = record['original_record']
                if original['target_anchor_kind'] == 'selected_target_text':
                    ta, tb = original['target_source_start'], original['target_source_end']
                    target_relation = 'selected_target_text_overlaps_quote' if max(start, ta) < min(end, tb) else 'selected_target_text_outside_quote'
                else:
                    target_relation = 'cue_only_not_example_target'
            bindings.append(dict(record_id=record['record_id'], residual_id=record['residual_id'], record_kind=record['kind'], state=record['state'], cue=record['cue'], relation=relation, legacy_target_relation=target_relation, paragraph_quote_overlap_start=max(start, paragraph['source_start']), paragraph_quote_overlap_end=min(end, paragraph['source_end']), claim_error_inferred=False, semantic_support_certified=False, global_grammar_label_assigned=False))
        a, b = boundary(start, unit['edits']), boundary(end, unit['edits'])
        rows.append(dict(claim_id=claim['code'] + ':' + str(claim['claim_number']), source_unit=claim['code'], state=claim['state'], old_claim=claim, source_unit_sha256=unit['source_unit_sha256'], frozen_candidate_unit_sha256=unit['candidate_unit_sha256'], frozen_candidate_start=a, frozen_candidate_end=b, frozen_candidate_quote=unit['candidate_text'][a:b], scope_bindings=bindings, no_intersection_means='not_covered_by_this_paragraph_intersection_screen', claim_paraphrase_changed=False, independent_semantic_review=False, source_isolation_lifted=False))
    bindings = [binding for row in rows for binding in row['scope_bindings']]
    require(len(bindings) == 46 and sum(bool(row['scope_bindings']) for row in rows) == 36, 'Claim scope intersection inventory differs')
    return dict(union_profile_sha256=sha(profile), card_manifest_sha256=sha(cards_root/'manifest.json'), cards_sha256=sha(cards_root/'cards.jsonl'), claims_sha256=sha(cards_root/'claims.jsonl'), claims=rows, archived_claims=350, linked_claims=36, no_paragraph_intersection_claims=314, coordinate_bindings=46, cue_relations=dict(collections.Counter(b['relation'] for b in bindings)), kinds=dict(collections.Counter(b['record_kind'] for b in bindings)), source_state_upgrades=0, independent_expert_reviews=0, natural_frequency_assessed=False, warning_zh=WARNING), data


def output(bridge, data, command='stats', include_candidates=False, claim_id=None, only_linked=False, offset=0, limit=10):
    rows = visible(bridge['claims'], include_candidates)
    if claim_id:
        rows = [row for row in rows if row['claim_id'] == claim_id]
    if only_linked:
        rows = [row for row in rows if row['scope_bindings']]
    bindings = [binding for row in rows for binding in row['scope_bindings']]
    value = dict(archived_claims=350, visible_claims=len(rows), visible_linked_claims=sum(bool(row['scope_bindings']) for row in rows), visible_coordinate_bindings=len(bindings), cue_relations=dict(collections.Counter(b['relation'] for b in bindings)), source_state_upgrades=0, independent_expert_reviews=0, natural_frequency_assessed=False, warning_zh=WARNING)
    if command == 'show':
        value['records'] = []
        by_id = {r['record_id']: r for r in data['records']}
        for row in rows[offset:offset+limit]:
            records = [by_id[b['record_id']] for b in row['scope_bindings']]
            paragraphs = {r['residual_id']: data['paragraphs'][r['residual_id']] for r in records}
            value['records'].append(dict(binding=row, scope_records=records, paragraphs=paragraphs))
        value['returned_claims'] = len(value['records'])
    return value


def main():
    parser = argparse.ArgumentParser(description='350项主张与92段范围说明的坐标桥接，不自动评价概括正确性。')
    parser.add_argument('command', choices=['stats', 'show'])
    parser.add_argument('--union-profile', type=Path, default=DEFAULT_PROFILE)
    parser.add_argument('--cards', type=Path, default=C)
    parser.add_argument('--bridge', type=Path, default=REPORT)
    parser.add_argument('--id')
    parser.add_argument('--only-linked', action='store_true')
    parser.add_argument('--include-candidates', action='store_true')
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--limit', type=int, default=10)
    args = parser.parse_args()
    if args.offset < 0 or not 1 <= args.limit <= 100:
        parser.error('offset must be nonnegative; limit must be 1–100')
    if args.command == 'show' and not args.id and not args.only_linked:
        parser.error('show requires --id or --only-linked')
    try:
        derived, data = derive(args.union_profile, args.cards)
        require(read(args.bridge) == derived, 'Stored claim scope bridge differs from derivation')
        value = output(derived, data, args.command, args.include_candidates, args.id, args.only_linked, args.offset, args.limit)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f'Claim scope verification failed: {exc}\n')
    print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
