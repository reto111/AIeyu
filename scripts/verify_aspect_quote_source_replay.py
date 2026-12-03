"""Verify every eligible source character through the existing quote locator.

This checks replay and page provenance, never linguistic correctness or printed glyphs.
"""
import argparse,hashlib,json
from contextlib import closing
from pathlib import Path
from aspect_current_quote_locations import Locator,project_occurrence

def verify():
    locator=Locator();current=__import__('aspect_current_quote_locations').current
    with closing(current.frozen.connect(locator.paths['candidate_database']))as con:
        inventory={row['code']:row['state']for row in con.execute('SELECT code,state FROM aspect_candidate_sections ORDER BY code')}
    assert len(inventory)==100
    units=[];held=[];source_pdf_hashes=set()
    for code,state in inventory.items():
        if state not in {'original_source_ready','model_editorial_candidate'}:
            try:locator._load(code)
            except ValueError:held.append(dict(code=code,state=state,rejected=True))
            else:raise AssertionError('Excluded source was loaded: '+code)
            assert code not in locator.cache
            continue
        unit=locator._load(code);raw=unit['raw'];text=unit['text'];tokens=unit['tokens'];events=unit['events'];fragments=unit['fragments'];source_pdf_hashes.add(unit['source']['source_sha256'])
        assert len(text)==len(tokens)>0
        assert fragments[0]['raw_span'][0]==0 and fragments[-1]['raw_span'][1]==len(raw)
        assert all(a['raw_span'][1]==b['raw_span'][0]for a,b in zip(fragments,fragments[1:]))
        event_ids={e['event_id']for e in events};origins=[];introduced=0
        for index,token in enumerate(tokens):
            lo,hi=token['raw_support'];assert 0<=lo<=hi<=len(raw)
            assert any((lo<f['raw_span'][1]and f['raw_span'][0]<hi)or(lo==hi and f['raw_span'][0]<=lo<=f['raw_span'][1])for f in fragments)
            origin=token['origin']
            if origin is None:
                introduced+=1;assert token['introduced_by']in event_ids
            else:
                assert 0<=origin<len(raw) and raw[origin]==text[index]
                assert token['raw_support']==[origin,origin+1]
                origins.append(origin)
        assert all(a<b for a,b in zip(origins,origins[1:]))
        spans=[];start=0
        for i in range(1,len(tokens)+1):
            if i<len(tokens):
                previous=tokens[i-1];following=tokens[i]
                if previous['origin']is not None and following['origin']==previous['origin']+1:continue
                if previous['origin']is None and following['origin']is None and previous['introduced_by']==following['introduced_by']:continue
            projected=project_occurrence(raw,text,tokens,start,i,fragments,events)
            assert projected['projected_page_context']
            if projected['raw_contiguous']:
                lo,hi=projected['raw_exact_span'];assert raw[lo:hi]==text[start:i]
            spans.append(dict(current_span=[start,i],raw_contiguous=projected['raw_contiguous'],raw_exact_span=projected['raw_exact_span'],raw_context_span=projected['projected_raw_context_span'],introduced_characters=projected['introduced_characters'],pdf_pages=[p['pdf_page']for p in projected['projected_page_context']],introducing_stages=projected['introducing_stages']))
            start=i
        assert start==len(text) and sum(s['current_span'][1]-s['current_span'][0]for s in spans)==len(text)
        units.append(dict(code=code,state=state,raw_characters=len(raw),current_characters=len(text),mapped_original_characters=len(origins),introduced_or_replaced_characters=introduced,raw_positions_absent_from_current=len(raw)-len(origins),replayed_edits=len(events),raw_body_sha256=hashlib.sha256(raw.encode()).hexdigest(),current_body_sha256=hashlib.sha256(text.encode()).hexdigest(),pdf_pages=[f['pdf_page']for f in fragments],source_runs=spans))
        locator.cache.clear()
    assert len(units)==93 and len(held)==7 and sum(u['state']=='original_source_ready'for u in units)==40 and len(source_pdf_hashes)==1
    keys=['raw_characters','current_characters','mapped_original_characters','introduced_or_replaced_characters','raw_positions_absent_from_current','replayed_edits']
    return dict(passed=True,scope='all current eligible theory units; archived page transcription replay, not printed glyph certification',source_units=93,default_units=40,explicit_candidate_units=53,held_units_rejected=7,totals={k:sum(u[k]for u in units)for k in keys},source_unit_records=units,held_checks=held,source_pdf_sha256=next(iter(source_pdf_hashes)),profile_sha256=current.sha(locator.profile),candidate_database_sha256=current.sha(locator.paths['candidate_database']),literal_positions_are_unit_local=True,linguistic_errors_counted=False,semantic_support_certified=False,independent_expert_results=0,new_model_calls=0)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():parser.error('Output exists; choose a new evidence file')
    result=verify();args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps({k:v for k,v in result.items()if k not in {'source_unit_records','held_checks'}},ensure_ascii=False))
