"""Page projection of current research quotes through frozen editorial operations.

Locations refer to archived page transcriptions, never automatic original-glyph proof.
All current occurrences and raw literal occurrences are retained within the cited unit.
"""
import argparse,copy,difflib,hashlib,importlib.util,json
from contextlib import closing
from pathlib import Path
_spec=importlib.util.spec_from_file_location('aspect_quote_current_reader',Path(__file__).with_name('aspect_current_theory_rag.py'))
current=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(current)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def clone(v):return json.loads(json.dumps(v,ensure_ascii=False))
def occurrences(text,quote):
    out=[];start=0
    while True:
        index=text.find(quote,start)
        if index<0:return out
        out.append([index,index+len(quote)]);start=index+1
def initial_tokens(text):return [dict(origin=i,raw_support=[i,i+1],introduced_by=None)for i in range(len(text))]
def apply_edits(text,tokens,edits,stage):
    end=0
    for e in sorted(edits,key=lambda e:e['start']):
        start=e['start'];current.require(e['old']and start>=end and text[start:start+len(e['old'])]==e['old'],'Edit conflicts with current stage');end=start+len(e['old'])
    events=[]
    for index,e in reversed(list(enumerate(sorted(edits,key=lambda e:e['start'])))):
        start=e['start'];old=e['old'];new=e['new'];segment=tokens[start:start+len(old)];event_id=f"{stage}:{e.get('issue_id',index)}:{index}";support=[min(t['raw_support'][0]for t in segment),max(t['raw_support'][1]for t in segment)];replacement=[]
        for tag,i,j,a,b in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
            if tag=='equal':replacement.extend(copy.deepcopy(segment[i:j]));continue
            local=segment[i:j]
            if local:span=[min(t['raw_support'][0]for t in local),max(t['raw_support'][1]for t in local)]
            else:
                point=segment[i]['raw_support'][0]if i<len(segment)else segment[-1]['raw_support'][1];span=[point,point]
            replacement.extend(dict(origin=None,raw_support=span,introduced_by=event_id)for _ in new[a:b])
        text=text[:start]+new+text[start+len(old):];tokens=tokens[:start]+replacement+tokens[start+len(old):]
        events.append(dict(event_id=event_id,stage=stage,stage_input_start=start,old=old,new=new,raw_support=support,issue_id=e.get('issue_id')))
    current.require(len(text)==len(tokens),'Trace length differs');return text,tokens,list(reversed(events))
def project_occurrence(raw,text,tokens,lo,hi,fragments,events):
    selected=tokens[lo:hi];origins=[t['origin']for t in selected];all_mapped=all(i is not None for i in origins);contiguous=all_mapped and origins==list(range(origins[0],origins[0]+len(origins)))
    support=[min(t['raw_support'][0]for t in selected),max(t['raw_support'][1]for t in selected)]
    pages=[dict(pdf_page=f['pdf_page'],printed_page=f['printed_page'],fragment_raw_span=f['raw_span'],review_sha256=f.get('review_sha256'),historical_render_sha256=f.get('render_sha256'))for f in fragments if(support[0]<f['raw_span'][1]and f['raw_span'][0]<support[1])or(support[0]==support[1]and f['raw_span'][0]<=support[0]<=f['raw_span'][1])]
    if contiguous:current.require(raw[origins[0]:origins[-1]+1]==text[lo:hi],'Claimed raw-contiguous quote differs')
    introduced={t['introduced_by']for t in selected if t['introduced_by']}
    related=[e for e in events if e['event_id']in introduced or(not contiguous and e['raw_support'][0]<support[1]and support[0]<e['raw_support'][1])]
    return dict(current_span=[lo,hi],raw_contiguous=contiguous,raw_exact_span=[origins[0],origins[-1]+1]if contiguous else None,projected_raw_context_span=support,introduced_characters=sum(i is None for i in origins),source_indices_have_gaps=all_mapped and not contiguous,introducing_stages=sorted({e['stage']for e in related}),related_edits=related,projected_page_context=pages,original_print_glyph_certified=False,alignment_scope='computed character replay; repeated original literals may have multiple possible locations')
class Locator:
    def __init__(self,profile=current.DEFAULT):self.profile=Path(profile);self.paths,self.manifest,self.overlay=current.inputs(profile);self.cache={}
    def _load(self,code):
        if code in self.cache:return self.cache[code]
        with closing(current.frozen.connect(self.paths['candidate_database']))as con:
            con.execute('BEGIN');source=current.current_source(current.frozen.snapshot(con,code,True),self.overlay);row=con.execute('select * from chunks where code=?',(code,)).fetchone();candidate=con.execute('select * from aspect_candidate_sections where code=?',(code,)).fetchone();meta=json.loads(candidate['metadata_json']);raw=row['body'];fragments=[];parts=[];cursor=0
            for page in meta['pdf_pages']:
                p=con.execute('select * from pages where pdf_page=?',(page,)).fetchone();data=json.loads(p['review_json']);hits=[f for f in data['fragments']if f['code']==code];current.require(len(hits)==1,'Page fragment missing or duplicate');part=hits[0]['body'];current.require(digest(p['review_json'])==p['review_sha256'],'Page review pin differs');current.require(str(p['printed_page'])==str(data['printed_page']),'Printed page labels differ')
                fragments.append(dict(pdf_page=page,printed_page=p['printed_page'],raw_span=[cursor,cursor+len(part)],review_sha256=p['review_sha256'],render_sha256=data['render_sha256']));parts.append(part);cursor+=len(part)
        current.require(''.join(parts)==raw and digest(raw)==meta['source_body_sha256'],'Original page composition differs')
        text,tokens,events=apply_edits(raw,initial_tokens(raw),meta['edits'],'frozen_editorial')
        current.require(text==candidate['body']and digest(text)==meta['body_sha256'],'Frozen editorial replay differs')
        fix=self.overlay['source_units'].get(code)
        if fix:
            text,tokens,added=apply_edits(text,tokens,fix['attribution_overlay_edits'],'current_author_correction');events.extend(added)
        current.require(text==source['body']and digest(text)==source['body_sha256'],'Current layer replay differs')
        unit=dict(code=code,source=source,raw=raw,text=text,tokens=tokens,events=events,fragments=fragments);self.cache[code]=unit;return unit
    def trace(self,source,quote):
        current.require(isinstance(source,dict)and isinstance(quote,str)and len(''.join(quote.split()))>=6,'Invalid source or short quote');unit=self._load(source['code']);core={k:v for k,v in source.items()if k!='source_id'};current.require(core==unit['source'],'Supplied source differs from pinned current source')
        hits=occurrences(unit['text'],quote);out=dict(source_id=source.get('source_id'),code=source['code'],quote=quote,current_body_sha256=digest(unit['text']),raw_source_body_sha256=digest(unit['raw']),source_pdf_sha256=source['source_sha256'],profile_sha256=current.sha(self.profile),original_print_glyph_certified=False,semantic_support_assessed=False)
        if not hits:
            serialized=json.dumps(source,ensure_ascii=False);positions=occurrences(serialized,quote);current.require(positions,'Quote absent from body and supplied source record');out.update(origin='source_metadata_only',current_body_occurrences=[],raw_literal_occurrences=[],serialized_source_occurrences=positions,quoted_printed_pages=[],unit_page_range_is_context_only=source['pdf_pages']);return clone(out)
        traces=[project_occurrence(unit['raw'],unit['text'],unit['tokens'],lo,hi,unit['fragments'],unit['events'])for lo,hi in hits];raw_hits=[]
        for lo,hi in occurrences(unit['raw'],quote):raw_hits.append(dict(raw_span=[lo,hi],pages=[dict(pdf_page=f['pdf_page'],printed_page=f['printed_page'])for f in unit['fragments']if lo<f['raw_span'][1]and f['raw_span'][0]<hi]))
        n=sum(t['raw_contiguous']for t in traces);out.update(origin='raw_page_transcription_contiguous'if n==len(traces)else('mixed_raw_and_derived_occurrences'if n else'current_research_derivation'),current_body_occurrences=traces,raw_literal_occurrences=raw_hits,quoted_printed_pages=sorted({str(p['printed_page'])for t in traces if t['raw_contiguous']for p in t['projected_page_context']}),fragment_ranges=unit['fragments']);return clone(out)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--quote',required=True);p.add_argument('--output',type=Path);a=p.parse_args();r=Locator().trace(current.read(a.source),a.quote);s=json.dumps(r,ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(s,'utf8')
    else:print(s)
