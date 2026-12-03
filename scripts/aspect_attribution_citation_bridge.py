"""Derive exact citation projections into the attribution-only corrected edition."""
import argparse,json
from pathlib import Path
from aspect_attribution_lookup import load as load_overlay
from aspect_judgment_scope_lookup import load as load_parent,read,sha,digest,boundary,visible

def projection(unit,start,end):
    a=boundary(start,unit['edits']);b=boundary(end,unit['edits']);na=boundary(a,unit['attribution_overlay_edits']);nb=boundary(b,unit['attribution_overlay_edits'])
    return dict(source_start=start,source_end=end,frozen_candidate_start=a,frozen_candidate_end=b,corrected_candidate_start=na,corrected_candidate_end=nb,source_text=unit['source_text'][start:end],frozen_candidate_text=unit['candidate_text'][a:b],corrected_candidate_text=unit['corrected_candidate_text'][na:nb])

def derive(parent,overlay,claims_path,cards_path):
    corrections,review=load_overlay(parent,overlay);_,_,groups,_,_=load_parent(parent);data=read(overlay);units=data['source_units'];claims=[json.loads(line)for line in claims_path.read_text('utf8').splitlines()];cards=[json.loads(line)for line in cards_path.read_text('utf8').splitlines()];bycard={c['code']:c for c in cards};result=[];group_rows=[]
    for c in claims:
        code=c['code']
        if code not in units:continue
        u=units[code];card=bycard[code];p=projection(u,c['source_start'],c['source_end'])
        if p['source_text']!=c['quote'] or digest(c['quote'])!=c['quote_sha256']:raise ValueError('Old claim quote anchor differs')
        if card['source_body_sha256']!=u['source_unit_sha256'] or card['candidate_body_sha256']!=u['candidate_unit_sha256'] or c['state']!=u['state'] or card['state']!=u['state']:raise ValueError('Old claim unit edition differs')
        unchanged=p['source_text']==p['frozen_candidate_text']==p['corrected_candidate_text']
        if not unchanged:raise ValueError('Unexpected direct quote change; manual review required')
        result.append(dict(claim_id=code+':'+str(c['claim_number']),source_unit=code,state=c['state'],claim_number=c['claim_number'],old_claim=c,projection=p,direct_quote_unchanged=True,direct_quote_contains_corrected_author=False,source_unit_sha256=u['source_unit_sha256'],frozen_candidate_unit_sha256=u['candidate_unit_sha256'],corrected_candidate_unit_sha256=u['corrected_candidate_unit_sha256'],related_attribution_records=[r['record_id']for r in corrections if r['source_unit']==code],relation='same_source_unit_edition_binding_only',claim_paraphrase_reassessed=False,primary_attribution_proves_claim_semantics=False,source_isolation_lifted=False,independent_expert_review=False))
    for g in groups:
        if g['source_unit']not in units:continue
        u=units[g['source_unit']];p=projection(u,g['source_start'],g['source_end'])
        if digest(p['source_text'])!=g['source_text_sha256'] or digest(p['frozen_candidate_text'])!=g['candidate_text_sha256']:raise ValueError('Old group anchor differs')
        changed=p['frozen_candidate_text']!=p['corrected_candidate_text'];own=[r['record_id']for r in corrections if r['example_id']==g['example_id']]
        if changed!=bool(own):raise ValueError('Attribution edit affects an unexpected source group')
        group_rows.append(dict(example_id=g['example_id'],source_unit=g['source_unit'],state=g['state'],projection=p,corrected_candidate_text_sha256=digest(p['corrected_candidate_text']),text_changed=changed,candidate_coordinates_changed=(p['frozen_candidate_start'],p['frozen_candidate_end'])!=(p['corrected_candidate_start'],p['corrected_candidate_end']),direct_attribution_records=own,other_group_author_attribution_inherited=False,source_isolation_lifted=False))
    if len(result)!=8 or len(group_rows)!=59:raise ValueError('Citation bridge inventory differs')
    return dict(parent_manifest_sha256=sha(parent/'manifest.json'),overlay_sha256=sha(overlay),claims_sha256=sha(claims_path),cards_sha256=sha(cards_path),claims=result,groups=group_rows,claim_direct_quotes_changed=0,group_text_changes=sum(g['text_changed']for g in group_rows),group_coordinate_changes=sum(g['candidate_coordinates_changed']for g in group_rows),source_state_upgrades=0,new_source_groups=0,independent_expert_reviews=0,natural_frequency_assessed=False,limitations_zh='只重放署名修正版本的坐标及来源指纹；8条主张语义未重新评审，59组不等于59处署名错，原卡及旧包均未覆盖。')

def main():
    w=Path(__file__).resolve().parents[1]/'data/processed/aspect_reference';x=w/'research_exports';c=x/'aspect_study_cards_20261023_002'
    p=argparse.ArgumentParser(description='项目内运行的署名修正引用坐标桥接，不覆盖旧卡。');p.add_argument('command',choices=['stats','show']);p.add_argument('--parent',type=Path,default=x/'aspect_judgment_scope_support_20261028_002');p.add_argument('--overlay',type=Path,default=x/'aspect_primary_attribution_support_20261028_001/overlay.json');p.add_argument('--claims',type=Path,default=c/'claims.jsonl');p.add_argument('--cards',type=Path,default=c/'cards.jsonl');p.add_argument('--bridge',type=Path,default=w/'reviews/attribution_citation_bridge_20261028_001.json');p.add_argument('--id');p.add_argument('--include-candidates',action='store_true');args=p.parse_args()
    expected=derive(args.parent,args.overlay,args.claims,args.cards)
    if read(args.bridge)!=expected:raise ValueError('Citation bridge differs from exact source projection')
    claims=visible(expected['claims'],args.include_candidates);groups=visible(expected['groups'],args.include_candidates)
    if args.id:claims=[c for c in claims if c['claim_id']==args.id];groups=[g for g in groups if g['example_id']==args.id]
    if args.command=='show'and not args.id:p.error('show requires --id')
    out=dict(frozen_claim_bindings=8,frozen_group_bindings=59,visible_claim_bindings=len(claims),visible_group_bindings=len(groups),group_text_changes=expected['group_text_changes'],group_coordinate_changes=expected['group_coordinate_changes'],source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False,scope_zh=expected['limitations_zh'])
    if args.command=='show':out.update(claims=claims,groups=groups)
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
