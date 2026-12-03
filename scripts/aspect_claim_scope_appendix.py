"""Run the frozen claim/scope appendix independently of the AIeyu project."""
import json
import contextlib
import io
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def verify(root):
    root = Path(root).resolve()
    sys.path.insert(0, str(root/'scope_union'))
    from aspect_judgment_scope_lookup import read, sha, digest
    from aspect_scope_union_lookup import require
    manifest = read(root/'manifest.json')
    require(manifest['schema'] == 'aspect_claim_scope_appendix_v1' and manifest['independent_expert_reviews'] == 0 and manifest['source_state_upgrades'] == 0, 'Unsupported claim appendix certification')
    actual = {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    require(actual == set(manifest['files']) | {'manifest.json'}, 'Claim appendix payload inventory differs')
    for name, expected in manifest['files'].items():
        path = (root/name).resolve()
        require(path.is_relative_to(root) and sha(path) == expected, 'Claim appendix fingerprint differs')
    original, relocated = read(root/'original_project_bridge.json'), read(root/'bridge.json')
    require({k:v for k,v in original.items()if k!='union_profile_sha256'} == {k:v for k,v in relocated.items()if k!='union_profile_sha256'}, 'Relocated claim bridge content differs')
    review = read(root/'reading_review.json')
    require(review['bridge_sha256'] == sha(root/'original_project_bridge.json') and review['independent_expert_reviews'] == 0 and review['source_state_upgrades'] == 0 and review['new_pdf_pages_visually_checked'] == 0 and review['whole_350_claims_semantics_reassessed'] is False, 'Claim appendix reading binding differs')
    linked = {row['claim_id']:row for row in relocated['claims']if row['scope_bindings']}
    require(len(review['records']) == len({row['claim_id']for row in review['records']}) == 36 and {row['claim_id']for row in review['records']} == set(linked), 'Claim appendix note inventory differs')
    for note in review['records']:
        row = linked[note['claim_id']]
        require(note['state'] == row['state'] and note['claim_text_sha256'] == digest(row['old_claim']['text_zh']) and note['quote_sha256'] == row['old_claim']['quote_sha256'] and note['scope_record_ids'] == [b['record_id']for b in row['scope_bindings']], 'Claim appendix note source differs')
        require(note['assistant_reading_not_independent_review'] is True and note['original_claim_modified'] is False and note['global_grammar_label_assigned'] is False, 'Unsupported claim appendix note certification')
    proposal = read(root/'publication_proposal.json')
    require(proposal['reading_review_sha256'] == sha(root/'reading_review.json') and proposal['previous_22_proposals_sha256'] == sha(root/'previous_publication_proposals.json') and proposal['original_cards_modified'] is False and proposal['independent_expert_reviews'] == 0 and proposal['proposal_count'] == len(proposal['records']) == 1, 'Claim appendix proposal binding differs')
    draft = proposal['records'][0]
    require(draft['claim_id'] == 'aspect.ch14.s02.01:2' and draft['original_claim'] == linked[draft['claim_id']]['old_claim'] and draft['proposed_author_wording_sha256'] == digest(draft['proposed_author_wording_zh']) and draft['proposal_status'] == 'assistant_draft_not_applied_to_original' and draft['independent_review'] is False, 'Claim appendix proposal source differs')
    require(not any(r['code']+':'+str(r['claim_number']) == draft['claim_id']for r in read(root/'previous_publication_proposals.json')['records']), 'Claim appendix proposal duplicates prior draft')
    return dict(files=len(actual), reading_notes=36, new_scope_only_publication_drafts=1, original_cards_modified=False)


def main():
    if any(arg.split('=')[0] in {'--cards', '--bridge', '--union-profile'}for arg in sys.argv[1:]):
        raise ValueError('Frozen appendix rejects external source overrides')
    verify(ROOT)
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT/'scope_union'))
    sys.argv = [str(ROOT/'aspect_claim_scope_bridge.py'), *sys.argv[1:], '--union-profile', str(ROOT/'scope_union/scope_union_profile.json'), '--cards', str(ROOT/'cards'), '--bridge', str(ROOT/'bridge.json')]
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer):
            runpy.run_path(sys.argv[0], run_name='__main__')
    except SystemExit:
        print(buffer.getvalue(), end='')
        raise
    value = json.loads(buffer.getvalue())
    notes = {row['claim_id']:row for row in json.loads((ROOT/'reading_review.json').read_text('utf8'))['records']}
    drafts = json.loads((ROOT/'publication_proposal.json').read_text('utf8'))['records']
    for row in value.get('records', []):
        claim_id = row['binding']['claim_id']
        row['assistant_reading_note'] = notes.get(claim_id)
        row['unapplied_publication_drafts'] = [draft for draft in drafts if draft['claim_id'] == claim_id]
    value['archived_assistant_reading_notes'] = 36
    print(json.dumps(value, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
