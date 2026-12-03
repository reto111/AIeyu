"""Verify and query a three-layer textbook citation snapshot with local references."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

CSV_FIELDS = ['example_id','source_unit','state','collection_kind','pdf_pages','printed_pages','source_text','frozen_candidate_text','current_corrected_candidate_text','source_start','source_end','frozen_candidate_start','frozen_candidate_end','current_corrected_candidate_start','current_corrected_candidate_end','source_unit_sha256','frozen_candidate_unit_sha256','current_candidate_unit_sha256','author_correction_record_id','scope_record_ids','unstarred_fragment_ids','book_marker_record_ids','literary_excerpt_status']


def read(path): return json.loads(path.read_text('utf8'))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(text): return hashlib.sha256(text.encode('utf8')).hexdigest()
def require(value,message):
    if not value: raise ValueError(message)


def derive(root):
    root=Path(root).resolve();sys.path.insert(0,str(root/'scope_union'))
    from aspect_scope_union_lookup import load as load_scope
    from aspect_attribution_lookup import load as load_attribution
    from aspect_attribution_citation_bridge import projection as project_author
    from aspect_fragment_scope_lookup import load as load_fragments
    from aspect_book_marker_lookup import load as load_markers
    from aspect_judgment_scope_lookup import boundary
    scope=load_scope(root/'scope_union/scope_union_profile.json');parent=root/'scope_union/parent'
    corrections,_=load_attribution(parent,root/'attribution/overlay.json');overlay=read(root/'attribution/overlay.json');by_author={r['example_id']:r for r in corrections}
    fragments,_,_=load_fragments(parent,root/'fragments.json');markers,marker_contexts,_=load_markers(root/'markers')
    marker_units=read(root/'markers/source_units.json')
    for code,unit in marker_units.items():require(unit==scope['units'][code],'Snapshot marker unit edition differs')
    by_group={g['example_id']:g for g in scope['groups']};marker_links={}
    for marker in markers:
        for key in marker['example_ids']:
            require(key in by_group,'Snapshot marker references missing group');g=by_group[key]
            require(g['state']==marker['state'] and g['source_unit']==marker['source_code'] and g['source_start']<=marker['source_start']<marker['source_end']<=g['source_end'],'Snapshot marker/group source differs')
            marker_links.setdefault(key,[]).append(marker['record_id'])
    fragment_links={}
    for fragment in fragments:
        for link in fragment['existing_group_links']:fragment_links.setdefault(link['example_id'],[]).append(fragment['fragment_id'])
    literary=read(root/'literary_excerpt_review.json');literary_id=literary['example_id'];g=by_group[literary_id]
    require(literary['book_group_sha256']==g['source_text_sha256'] and literary['source_unit']==g['source_unit'] and literary['state']==g['state'] and literary['relation']=='non_contiguous_excerpt_relative_to_this_electronic_witness' and literary['single_contiguous_verbatim_original_sentence'] is False and literary['primary_original_print_body_pages_read']==0,'Snapshot literary excerpt binding differs')
    rows=[]
    for g in scope['groups']:
        key=g['example_id'];unit=scope['units'][g['source_unit']];a,b=g['source_start'],g['source_end'];ca,cb=boundary(a,unit['edits']),boundary(b,unit['edits'])
        p=dict(source_start=a,source_end=b,frozen_candidate_start=ca,frozen_candidate_end=cb,corrected_candidate_start=ca,corrected_candidate_end=cb,source_text=unit['source_text'][a:b],frozen_candidate_text=unit['candidate_text'][ca:cb],corrected_candidate_text=unit['candidate_text'][ca:cb])
        if g['source_unit']in overlay['source_units']:p=project_author(overlay['source_units'][g['source_unit']],a,b)
        require(digest(p['source_text'])==g['source_text_sha256'] and digest(p['frozen_candidate_text'])==g['candidate_text_sha256'],'Snapshot group source projection differs')
        scopes=[]
        for record in scope['records']:
            paragraph=scope['paragraphs'][record['residual_id']]
            if paragraph['source_unit']==g['source_unit'] and max(a,paragraph['source_start'])<min(b,paragraph['source_end']):scopes.append(record['record_id'])
        current_unit=overlay['source_units'].get(g['source_unit'],unit)
        rows.append(dict(example_id=key,source_unit=g['source_unit'],state=g['state'],collection_kind=g['collection_kind'],page_evidence=g['page_evidence'],source_start=a,source_end=b,frozen_candidate_start=p['frozen_candidate_start'],frozen_candidate_end=p['frozen_candidate_end'],current_corrected_candidate_start=p['corrected_candidate_start'],current_corrected_candidate_end=p['corrected_candidate_end'],source_text=p['source_text'],frozen_candidate_text=p['frozen_candidate_text'],current_corrected_candidate_text=p['corrected_candidate_text'],source_text_sha256=digest(p['source_text']),frozen_candidate_text_sha256=digest(p['frozen_candidate_text']),current_corrected_candidate_text_sha256=digest(p['corrected_candidate_text']),source_unit_sha256=unit['source_unit_sha256'],frozen_candidate_unit_sha256=unit['candidate_unit_sha256'],current_candidate_unit_sha256=current_unit.get('corrected_candidate_unit_sha256',unit['candidate_unit_sha256']),author_correction_record_id=by_author[key]['record_id']if key in by_author else None,scope_record_ids=scopes,unstarred_fragment_ids=fragment_links.get(key,[]),book_marker_record_ids=marker_links.get(key,[]),literary_excerpt_status='known_noncontiguous_relative_to_electronic_witness'if key==literary_id else'not_assessed_by_this_snapshot',whole_group_acceptability_inferred=False,independent_natural_observation_count_inferred=False))
    require(len(rows)==len({r['example_id']for r in rows})==2178,'Snapshot source group inventory differs')
    return rows,dict(scope=scope,fragments={f['fragment_id']:f for f in fragments},markers={m['record_id']:m for m in markers},marker_contexts=marker_contexts,literary=literary)


def csv_row(row):
    result={key:row.get(key)for key in CSV_FIELDS}
    result['pdf_pages']=';'.join(str(p)for p in sorted({p['pdf_page']for p in row['page_evidence']}))
    result['printed_pages']=';'.join(dict.fromkeys(str(p['printed_page'])for p in row['page_evidence']))
    for key in ['scope_record_ids','unstarred_fragment_ids','book_marker_record_ids']:result[key]=';'.join(row[key])
    return {key:''if value is None else str(value)for key,value in result.items()}


def select(rows,include_candidates=False):
    return [r for r in rows if r['state']=='original_source_ready'or(include_candidates and r['state']=='model_editorial_candidate')]


def verify(root):
    root=Path(root).resolve();manifest=read(root/'manifest.json')
    require(manifest['schema']=='aspect_citation_snapshot_v1' and manifest['source_state_upgrades']==0 and manifest['independent_expert_reviews']==0 and manifest['natural_frequency_assessed']is False,'Unsupported snapshot certification')
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    require(actual==set(manifest['files'])|{'manifest.json'},'Snapshot payload inventory differs')
    for name,expected in manifest['files'].items():
        p=(root/name).resolve();require(p.is_relative_to(root)and sha(p)==expected,'Snapshot file fingerprint differs')
    rows,data=derive(root)
    for name,expected in [('groups_archive.jsonl',rows),('original_ready.jsonl',select(rows)),('including_candidates.jsonl',select(rows,True))]:
        actual_rows=[json.loads(line)for line in(root/name).read_text('utf8').splitlines()];require(actual_rows==expected,'Snapshot JSONL projection differs: '+name)
    for name,expected in [('original_ready.csv',select(rows)),('including_candidates.csv',select(rows,True))]:
        with(root/name).open(encoding='utf-8-sig',newline='')as f:
            reader=csv.DictReader(f);require(reader.fieldnames==CSV_FIELDS and list(reader)==[csv_row(row)for row in expected],'Snapshot CSV projection differs: '+name)
    require(len(select(rows))==511 and len(select(rows,True))==2061 and sum(r['state']=='withheld'for r in rows)==117,'Snapshot eligibility differs')
    require(sum(r['source_text']!=r['frozen_candidate_text']for r in rows)>=2 and sum(r['frozen_candidate_text']!=r['current_corrected_candidate_text']for r in rows)==2,'Snapshot author overlay scope differs')
    return rows,data,dict(files=len(actual),archived_groups=2178,default_groups=511,explicit_groups=2061,withheld_groups=117,source_group_text_layers_replayed=6534,confirmed_author_group_text_changes=2,source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False)


def main():
    parser=argparse.ArgumentParser(description='三层教材引用快照：JSONL/CSV重放与离线回查。')
    parser.add_argument('command',choices=['verify','stats','show','search']);parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);parser.add_argument('--include-candidates',action='store_true');parser.add_argument('--id');parser.add_argument('--term',action='append');parser.add_argument('--limit',type=int,default=10);parser.add_argument('--offset',type=int,default=0);args=parser.parse_args()
    if args.offset<0 or not 1<=args.limit<=100:parser.error('offset must be nonnegative; limit must be 1–100')
    if args.command=='show'and not args.id:parser.error('show requires --id')
    if args.command=='search'and(not args.term or any(not term.strip()for term in args.term)):parser.error('search requires nonempty --term')
    try:
        rows,data,checks=verify(args.root);chosen=select(rows,args.include_candidates)
        out=dict(checks,visible_groups=len(chosen),warning_zh='教材来源组与原印局部范围，不是独立自然句、正负金标或测得词频。CSV两个可见范围相互包含，不能相加；无文学对应记录也不表示完整原作句。')
        if args.command in ['show','search']:
            if args.command=='show':chosen=[r for r in chosen if r['example_id']==args.id]
            else:chosen=[r for r in chosen if all(t.casefold()in r['current_corrected_candidate_text'].casefold()for t in args.term)]
            out.update(matching_groups=len(chosen),records=[])
            records={r['record_id']:r for r in data['scope']['records']}
            for row in chosen[args.offset:args.offset+args.limit]:
                scope_records=[records[key]for key in row['scope_record_ids']]
                out['records'].append(dict(citation=row,scope_records=scope_records,scope_paragraphs={r['residual_id']:data['scope']['paragraphs'][r['residual_id']]for r in scope_records},unstarred_fragments=[data['fragments'][key]for key in row['unstarred_fragment_ids']],book_markers=[dict(record=data['markers'][key],context=data['marker_contexts'][data['markers'][key]['context_collection']][data['markers'][key]['context_id']])for key in row['book_marker_record_ids']],literary_excerpt_review=data['literary']if row['example_id']==data['literary']['example_id']else None))
    except(ValueError,KeyError,TypeError,OSError)as exc:parser.exit(2,f'Citation snapshot verification failed: {exc}\n')
    print(json.dumps(out,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
