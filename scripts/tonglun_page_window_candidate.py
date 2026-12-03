"""Optional page-window context candidate for the immutable302 snapshot.

Unit retrieval is unchanged. Smaller contexts may omit essential semantics.
This module never calls an external service or writes a source database.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

VERSION='tonglun.page_window_context.20261102.001'
BUNDLE_MANIFEST_SHA256='23ac3059fb7ccbfc60dfa5bd2b63e4b84656d55d04529b1ac05307de4e7d3989'

def require(ok,message):
    if not ok:raise ValueError(message)

def load_runtime(folder):
    folder=Path(folder).resolve()
    manifest_path=folder/'manifest.json'
    require(hashlib.sha256(manifest_path.read_bytes()).hexdigest()==BUNDLE_MANIFEST_SHA256,'Unexpected frozen302 manifest')
    manifest=json.loads(manifest_path.read_text(encoding='utf8'))
    for item in manifest['files']:
        require(Path(item['name']).name==item['name'],'Unsafe dependency name')
        require(hashlib.sha256((folder/item['name']).read_bytes()).hexdigest()==item['sha256'],'Changed dependency: '+item['name'])
    spec=importlib.util.spec_from_file_location('tonglun_window_frozen302',folder/'rag302.py')
    runtime=importlib.util.module_from_spec(spec);spec.loader.exec_module(runtime)
    return runtime,runtime.load_bundle(folder)

def map_interval(bundle,code,start,end):
    """Map exact snapshot offsets; derived spans retain full original support."""
    row=next((x for x in bundle['rows']if x['code']==code),None)
    require(row is not None,'Unknown unit')
    require(type(start)is int and type(end)is int and 0<=start<end<=len(row['body']),'Invalid snapshot interval')
    mapping=bundle['ranges'][code];segments=[];pages={}
    for run in mapping['runs']:
        lo=max(start,run['candidate_start']);hi=min(end,run['candidate_end'])
        if lo>=hi:continue
        derived=run['kind']=='editorial_replacement_span'
        a=run['original_start']if derived else run['original_start']+lo-run['candidate_start']
        b=run['original_end']if derived else a+hi-lo
        source_parts=[]
        for part in mapping['parts']:
            left=max(a,part['body_start']);right=min(b,part['body_end'])
            if left>=right:continue
            item=dict(pdf_page=part['pdf_page'],printed_page=part['printed_page'],original_start=left,original_end=right,review_sha256=part['review_sha256'],image=copy.deepcopy(part['image']))
            source_parts.append(item)
            pages[part['pdf_page']]=dict(pdf_page=part['pdf_page'],printed_page=part['printed_page'])
        segments.append(dict(kind=run['kind'],snapshot_start=lo,snapshot_end=hi,original_start=a,original_end=b,source_parts=source_parts))
    require(sum(s['snapshot_end']-s['snapshot_start']for s in segments)==end-start,'Incomplete fragment provenance')
    return dict(segments=segments,source_pages=[pages[k]for k in sorted(pages)],contains_editorial_replacement=any(s['kind']=='editorial_replacement_span'for s in segments),original_print_certified=False)

def project_pages(bundle,row):
    mapping=bundle['ranges'][row['code']];result=[]
    for index,part in enumerate(mapping['parts']):
        intervals=[]
        for run in mapping['runs']:
            lo=max(part['body_start'],run['original_start']);hi=min(part['body_end'],run['original_end'])
            if lo>=hi:continue
            if run['kind']=='editorial_replacement_span':a,b=run['candidate_start'],run['candidate_end']
            else:a=run['candidate_start']+lo-run['original_start'];b=a+hi-lo
            intervals.append((a,b))
        require(bool(intervals),'Page projection is empty')
        start=min(a for a,b in intervals);end=max(b for a,b in intervals)
        result.append(dict(part_index=index,pdf_page=part['pdf_page'],printed_page=part['printed_page'],snapshot_start=start,snapshot_end=end,body=row['body'][start:end],body_sha256=hashlib.sha256(row['body'][start:end].encode('utf8')).hexdigest()))
    require(result[0]['snapshot_start']==0 and result[-1]['snapshot_end']==len(row['body']),'Projection misses unit edge')
    for a,b in zip(result,result[1:]):require(b['snapshot_start']<=a['snapshot_end'],'Projection gap')
    return result

def choose_window(runtime,bundle,row,terms):
    pages=project_pages(bundle,row);scored=[]
    for p in pages:
        normalized=runtime.lexical.norm(p['body'])
        counts={t:runtime.lexical.term_count(t,normalized,bundle['forms'])for t in terms}
        score=sum(bool(n)+min(n,3)/3 for n in counts.values())
        scored.append(dict(part_index=p['part_index'],pdf_page=p['pdf_page'],score=round(score,8),term_counts=counts))
    center=max(scored,key=lambda x:(x['score'],-x['part_index']))
    first=max(0,center['part_index']-1);last=min(len(pages),center['part_index']+2)
    selected=pages[first:last];start=min(p['snapshot_start']for p in selected);end=max(p['snapshot_end']for p in selected)
    mapping=map_interval(bundle,row['code'],start,end)
    source=dict(code=row['code'],volume=row['volume'],title=row['title'],source_kind=row['source_kind'],default_retrievable=row['default_retrievable'],snapshot_source_id=row['source_id'],unit_snapshot_body_sha256=row['body_sha256'],unit_original_body_sha256=row['original_body_sha256'],window_id=f"{row['code']}@{start}:{end}",snapshot_start=start,snapshot_end=end,body=row['body'][start:end],body_sha256=hashlib.sha256(row['body'][start:end].encode('utf8')).hexdigest(),selected_center=center,planned_pdf_pages=[p['pdf_page']for p in selected],pdf_pages=[p['pdf_page']for p in mapping['source_pages']],printed_pages=[p['printed_page']for p in mapping['source_pages']],mapping=mapping,starts_at_unit_boundary=start==0,ends_at_unit_boundary=end==len(row['body']),source_approval_changed=False,independent_review_completed=row.get('independent_review_completed'),independent_review_field_present='independent_review_completed'in row,citation_warning='页级研究窗口；可能省略前提、指代对象、条件、反例及其他观点。快照片段不代表原印认证，未批准层保持原状态。')
    return source

def prepare(runtime,bundle,question,*,allow_editorial=False,allow_normalized=False,max_context_chars=16000):
    require(type(max_context_chars)is int and 0<max_context_chars<=16000,'Window budget must be1–16000 codepoints')
    hits,terms=runtime.search(bundle,question,allow_editorial,allow_normalized,limit=3)
    lookup={r['code']:r for r in bundle['rows']};sources=[];omitted=[];used=0
    for hit in hits:
        window=choose_window(runtime,bundle,lookup[hit['code']],terms)
        if used+len(window['body'])>max_context_chars:
            omitted.append(dict(code=hit['code'],window_id=window['window_id'],window_codepoints=len(window['body']),reason='whole_window_exceeds_budget'));continue
        window['source_id']='W'+str(len(sources)+1);sources.append(window);used+=len(window['body'])
    assessment=runtime.assess(question,sources)
    status='evidence_requirement_unsupported'if assessment['requirement_blocked']else'prepared'if sources else'context_over_budget'if omitted else'no_evidence'
    # Kept separate from the frozen generation pilot; there is no sender here.
    return dict(candidate_version=VERSION,question=question.strip(),bundle_manifest_sha256=bundle['manifest_sha256'],options=dict(allow_editorial=allow_editorial,allow_normalized=allow_normalized,max_context_chars=max_context_chars),unit_retrieval=dict(hits=hits,terms=terms,unit_scoring_changed=False),sources=sources,omitted_windows=omitted,context_codepoints=used,assessment=assessment,status=status,prompt_package=None,generation_executed=False,limits='Context-packaging candidate only. Window selection is lexical, not a guarantee of semantic sufficiency or faithful answers. Frozen generation inputs unchanged.')

def validate_packet(runtime,bundle,packet):
    require(isinstance(packet,dict)and isinstance(packet.get('options'),dict),'Invalid window packet')
    require(packet==prepare(runtime,bundle,packet['question'],**packet['options']),'Window packet was changed')
    return dict(status='packet_replayed',source_count=len(packet['sources']),semantic_sufficiency_verified=False)

def locate_quote(runtime,bundle,packet,source_id,quote,claim_origin='snapshot_text'):
    validate_packet(runtime,bundle,packet)
    source=next((s for s in packet['sources']if s['source_id']==source_id),None)
    require(source is not None,'Source not supplied in this packet')
    require(isinstance(quote,str)and quote and quote in source['body'],'Quote not inside supplied window')
    locations=runtime.locate_quote(bundle,source['code'],quote,version='snapshot',claim_origin=claim_origin)
    return [dict(**x,window_id=source['window_id'])for x in locations if source['snapshot_start']<=x['start']and x['end']<=source['snapshot_end']]

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--bundle',required=True,type=Path);sub=ap.add_subparsers(dest='action',required=True)
    p=sub.add_parser('prepare');p.add_argument('--question',required=True);p.add_argument('--allow-editorial',action='store_true');p.add_argument('--allow-normalized',action='store_true');p.add_argument('--output',required=True,type=Path)
    p=sub.add_parser('validate');p.add_argument('--packet',required=True,type=Path)
    p=sub.add_parser('locate');p.add_argument('--packet',required=True,type=Path);p.add_argument('--source-id',required=True);p.add_argument('--quote',required=True);p.add_argument('--claim-origin',choices=['snapshot_text','original_transcription','original_print'],default='snapshot_text')
    a=ap.parse_args();runtime,bundle=load_runtime(a.bundle)
    if a.action=='prepare':
        result=prepare(runtime,bundle,a.question,allow_editorial=a.allow_editorial,allow_normalized=a.allow_normalized)
        with a.output.open('x',encoding='utf8')as f:json.dump(result,f,ensure_ascii=False,indent=2)
        result=dict(status=result['status'],source_count=len(result['sources']),context_codepoints=result['context_codepoints'],output=str(a.output),generation_executed=False)
    elif a.action=='validate':result=validate_packet(runtime,bundle,json.loads(a.packet.read_text(encoding='utf8')))
    else:result=locate_quote(runtime,bundle,json.loads(a.packet.read_text(encoding='utf8')),a.source_id,a.quote,a.claim_origin)
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
