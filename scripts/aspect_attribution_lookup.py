"""Read a separate primary-source attribution correction without rewriting history."""
import argparse,json
from pathlib import Path
from aspect_judgment_scope_lookup import load as load_parent,read,sha,digest,boundary,visible

def load(parent,path):
    _,_,groups,_,units=load_parent(parent);data=read(path);review=read(path.parent/'primary_review.json');rows=data['records']
    if data['parent_manifest_sha256']!=sha(parent/'manifest.json') or data['parent_source_units_sha256']!=sha(parent/'source_units.json') or data['primary_review_sha256']!=sha(path.parent/'primary_review.json'):raise ValueError('Attribution parent or review binding differs')
    expected={'aspect.ch02.s04.03','aspect.ch05.s03.01'}
    if len(rows)!=2 or len({r['record_id']for r in rows})!=2 or {r['source_unit']for r in rows}!=expected or set(data['source_units'])!=expected:raise ValueError('Attribution inventory differs')
    if data['source_state_upgrades'] or data['independent_expert_reviews'] or not data['old_source_and_candidate002_unchanged'] or not data['old_119_proposals_not_rewritten']:raise ValueError('Unsupported attribution certification')
    if review['author_attribution']!='А. Платонов' or review['withdrawn_old_proposal']['issue_id']!='AS-TI-038':raise ValueError('Primary attribution identity differs')
    if any(review[k]for k in ['source_state_upgrades','original_7_held_issues_resolved','new_source_groups','natural_corpus_counts_computed','independent_expert_reviews']):raise ValueError('Unsupported primary review certification')
    witnesses=[w['sha256']for w in review['primary_witnesses']]
    if len(witnesses)!=2 or len(set(witnesses))!=2:raise ValueError('Primary witness inventory differs')
    bygroup={g['example_id']:g for g in groups}
    for code,u in data['source_units'].items():
        original=units[code]
        if {k:u[k]for k in original}!=original or not u['source_state_unchanged']:raise ValueError('Frozen attribution source unit differs')
        edits=u['attribution_overlay_edits']
        if len(edits)!=1:raise ValueError('Attribution edit inventory differs')
        e=edits[0];a=e['start'];old=original['candidate_text']
        if e['old']!='Б. Полевой' or e['new']!='А. Платонов' or old[a:a+len(e['old'])]!=e['old'] or e['primary_witnesses']!=witnesses:raise ValueError('Attribution edit anchor differs')
        corrected=old[:a]+e['new']+old[a+len(e['old']):]
        if corrected!=u['corrected_candidate_text'] or digest(corrected)!=u['corrected_candidate_unit_sha256']:raise ValueError('Corrected attribution unit differs')
    for r in rows:
        g=bygroup[r['example_id']];u=data['source_units'][r['source_unit']];a=r['source_start'];b=r['source_end']
        if any(r[k]!=g[k]for k in ['source_unit','state','source_start','source_end','page_evidence']):raise ValueError('Attribution group or state differs')
        if u['source_text'][a:b]!=r['source_text'] or digest(r['source_text'])!=r['source_text_sha256'] or r['source_text_sha256']!=g['source_text_sha256']:raise ValueError('Attribution raw source differs')
        ca=boundary(a,u['edits']);cb=boundary(b,u['edits'])
        if u['candidate_text'][ca:cb]!=r['frozen_candidate_text'] or digest(r['frozen_candidate_text'])!=r['frozen_candidate_text_sha256'] or r['frozen_candidate_text_sha256']!=g['candidate_text_sha256']:raise ValueError('Frozen attribution projection differs')
        na=boundary(ca,u['attribution_overlay_edits']);nb=boundary(cb,u['attribution_overlay_edits'])
        if (na,nb)!=(r['corrected_candidate_start'],r['corrected_candidate_end']) or u['corrected_candidate_text'][na:nb]!=r['corrected_candidate_text'] or digest(r['corrected_candidate_text'])!=r['corrected_candidate_text_sha256']:raise ValueError('Corrected attribution projection differs')
        e=u['attribution_overlay_edits'][0]
        if r['primary_supported_author']!=review['author_attribution'] or r['frozen_candidate_author']!=e['old'] or r['action']!=e['action'] or not ca<=e['start']<cb:raise ValueError('Attribution author or action differs')
        expected_action='correct_book_source_misattribution' if r['source_unit']=='aspect.ch02.s04.03' else 'withdraw_previous_editorial_miscorrection'
        if r['action']!=expected_action or r['withdraws_old_proposal']!=(None if expected_action=='correct_book_source_misattribution' else 'AS-TI-038'):raise ValueError('Attribution withdrawal differs')
        if r['book_source_author']!=('Б. Полевой' if expected_action=='correct_book_source_misattribution' else 'А. Платонов') or '('+r['book_source_author']+')' not in r['source_text']:raise ValueError('Book attribution differs')
        if any(r[k]for k in ['independent_expert_review','source_isolation_lifted','whole_source_unit_or_claim_semantics_certified']):raise ValueError('Unsupported record certification')
    return rows,review

def main():
    p=argparse.ArgumentParser(description='原作署名修正层；保留原转录和旧候选。');p.add_argument('command',choices=['stats','show','lookup']);p.add_argument('--parent',type=Path,required=True);p.add_argument('--overlay',type=Path,required=True);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--query');args=p.parse_args()
    rows,review=load(args.parent,args.overlay);selected=visible(rows,args.include_candidates)
    if args.command=='show' and not args.id:p.error('show requires --id')
    if args.command=='lookup' and not args.query:p.error('lookup requires --query')
    if args.id:selected=[r for r in selected if args.id in [r['record_id'],r['example_id']]]
    if args.query:selected=[r for r in selected if all(t in json.dumps(r,ensure_ascii=False).casefold()for t in args.query.casefold().split())]
    result=dict(frozen_corrections=len(rows),visible_corrections=len(selected),withdrawn_old_proposal='AS-TI-038',source_state_upgrades=0,new_source_groups=0,independent_expert_reviews=0,natural_frequency_assessed=False,original_primary_pdfs_embedded=False,warning_zh='旧002及旧卡未改；两处署名应为普拉东诺夫。修正不认证整句理论，也不解除隔离。仅查两条修正记录，不是全语料或频率检索。原作PDF未嵌入，离线包保留页码、网址及指纹。')
    if args.command!='stats':result.update(records=selected,primary_witness_locators=review['primary_witnesses'])
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
