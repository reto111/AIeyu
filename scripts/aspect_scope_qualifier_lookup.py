"""Read textbook scope qualifiers without assigning whole-group acceptability."""
import argparse,collections,json,re
from pathlib import Path
from aspect_judgment_scope_lookup import load as load_parent,read,sha,digest,boundary,visible
W=Path(__file__).resolve().parents[1]/'data/processed/aspect_reference';R=W/'reviews';P=W/'research_exports/aspect_judgment_scope_support_20261028_002';I=W/'research_exports/aspect_residual_inventory_20261024_001/residual_paragraphs.jsonl'

def load(parent,packet_path,review_path,inventory_path):
    _,_,_,_,units=load_parent(parent);packet=read(packet_path);review=read(review_path)
    if packet['parent_manifest_sha256']!=sha(parent/'manifest.json') or packet['inventory_sha256']!=sha(inventory_path) or review['packet_sha256']!=sha(packet_path):raise ValueError('Qualifier source binding differs')
    inventory={r['residual_id']:r for r in map(json.loads,inventory_path.read_text('utf8').splitlines())};paragraphs={r['residual_id']:r for r in packet['paragraphs']};selected={key for key,r in inventory.items()if any(t in r['source_text']for t in packet['patterns'])}
    if len(paragraphs)!=25 or set(paragraphs)!=selected or len(review['records'])!=25 or len({r['record_id']for r in review['records']})!=25 or {r['residual_id']for r in review['records']}!=selected:raise ValueError('Qualifier inventory differs')
    for key,row in paragraphs.items():
        original=inventory[key];u=units[row['source_unit']];a=row['source_start'];b=row['source_end']
        if {k:row[k]for k in original}!=original or u['source_text'][a:b]!=row['source_text'] or row['state']!=u['state']:raise ValueError('Qualifier original paragraph differs')
        if u['candidate_text'][boundary(a,u['edits']):boundary(b,u['edits'])]!=row['candidate_text']:raise ValueError('Qualifier candidate projection differs')
        hits=sorted([dict(term=t,paragraph_start=m.start(),paragraph_end=m.end(),source_start=a+m.start(),source_end=a+m.end())for t in packet['patterns']for m in re.finditer(re.escape(t),row['source_text'])],key=lambda h:h['source_start'])
        if hits!=row['qualifier_hits'] or len(hits)!=1:raise ValueError('Qualifier cue differs')
    for record in review['records']:
        row=paragraphs[record['residual_id']]
        if record['source_unit']!=row['source_unit'] or record['state']!=row['state'] or record['cue']!=row['qualifier_hits'][0]:raise ValueError('Qualifier record source or state differs')
        if any(record[k]for k in ['whole_paragraph_grammar_judgment_inherited','global_ungrammaticality_certified','source_state_upgraded','independent_expert_review']):raise ValueError('Unsupported qualifier certification')
    if review['source_state_upgrades'] or review['independent_expert_reviews'] or review['natural_frequency_assessed']:raise ValueError('Unsupported qualifier review scope')
    for window in packet['reading_windows']:
        u=units[window['source_unit']]
        if window['source_unit_sha256']!=u['source_unit_sha256'] or window['source_text']!=u['source_text'][window['source_start']:window['source_end']]:raise ValueError('Qualifier reading window differs')
    return review['records'],paragraphs,packet['reading_windows']

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['stats','show','lookup']);p.add_argument('--parent',type=Path,default=P);p.add_argument('--packet',type=Path,default=R/'scope_qualifier_reading_packet_20261028_001.json');p.add_argument('--review',type=Path,default=R/'scope_qualifier_review_20261028_001.json');p.add_argument('--inventory',type=Path,default=I);p.add_argument('--include-candidates',action='store_true');p.add_argument('--id');p.add_argument('--query');a=p.parse_args();records,paragraphs,windows=load(a.parent,a.packet,a.review,a.inventory);selected=visible(records,a.include_candidates)
    if a.command=='show'and not a.id:p.error('show requires --id')
    if a.command=='lookup'and not a.query:p.error('lookup requires --query')
    if a.id:selected=[r for r in selected if a.id in [r['record_id'],r['residual_id']]]
    if a.query:selected=[r for r in selected if all(t in json.dumps(dict(record=r,paragraph=paragraphs[r['residual_id']]),ensure_ascii=False).casefold()for t in a.query.casefold().split())]
    out=dict(frozen_records=25,visible_records=len(selected),logical_scope_roles=dict(collections.Counter(r['logical_scope_role']for r in selected)),source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False,warning_zh='限定语及助手范围说明，不是正负例或全段理论认证；候选文本仍绑定原冻结版本，7处隔离段不返回。')
    if a.command!='stats':out['records']=[dict(record=r,paragraph=paragraphs[r['residual_id']],reading_windows=[w for w in windows if w['residual_id']==r['residual_id']])for r in selected]
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
