"""Read-only lookup over actually read scholarly pages; search text is not a clean edition."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
DEFAULT=HERE if(HERE/'manifest.json').exists()else HERE.parent/'data/processed/aspect_reference/research_exports/aspect_theory_page_index_20261101_001'
def require(ok,message):
    if not ok:raise ValueError(message)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
def read(path):return json.loads(path.read_text('utf8'))
def load(root=DEFAULT):
    root=Path(root).resolve();m=read(root/'manifest.json');require(m['schema']=='actual_theory_page_index_v1','Unknown index schema')
    require(set(m['files'])=={'pages.jsonl','aspect_theory_reading_lookup.py','README.md'},'Unexpected package inventory')
    require({p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==set(m['files'])|{'manifest.json'},'Package files differ')
    for name,pin in m['files'].items():require(sha(root/name)==pin['sha256'],'Package file differs: '+name)
    rows=[json.loads(line)for line in(root/'pages.jsonl').read_text('utf8').splitlines()];require(len(rows)==224 and len({r['page_id']for r in rows})==224,'Read-page inventory differs')
    require(Counter(r['material_id']for r in rows)==dict(galnaityte1978=14,paducheva2010=209,vinogradov1986=1),'Material read scope differs')
    expected={'galnaityte1978':set(range(1,15)),'paducheva2010':set(range(9,192))|set(range(194,220)),'vinogradov1986':{425}}
    for material,pages in expected.items():require({r['pdf_page']for r in rows if r['material_id']==material}==pages,'Read page set differs')
    for r in rows:
        require(r['page_id']==r['material_id']+f"-P{r['pdf_page']:03}",'Page identifier differs')
        require(r['coverage_role']=='body_actually_read'and r['original_print_verbatim_certified']is False,'Unsupported certification')
        require(digest(r['raw_embedded_text'])==r['raw_text_sha256']and digest(r['search_text'])==r['search_text_sha256'],'Page text hash differs')
        require(r['edition_year']=={'galnaityte1978':1978,'paducheva2010':2010,'vinogradov1986':1986}[r['material_id']],'Edition mismatch')
    return rows,m
def verify_sources(rows,workspace):
    workspace=Path(workspace).resolve();pins={}
    for r in rows:
        for path,pin in[(r['source_pdf_path'],r['source_pdf_sha256']),(r['image_path'],r['image_sha256'])]:
            require(path not in pins or pins[path]==pin,'Conflicting source pin');pins[path]=pin
    for rel,pin in pins.items():
        path=(workspace/rel).resolve();require(path.is_relative_to(workspace)and sha(path)==pin,'External source differs: '+rel)
    return len(pins)
def metadata(r):return {k:v for k,v in r.items()if k not in('raw_embedded_text','search_text')}
def search(rows,terms,material=None,year=None,limit=10):
    require(1<=len(terms)<=5 and all(isinstance(t,str)and 1<=len(t.strip())<=120 for t in terms),'Provide one to five nonempty literal terms')
    require(type(limit)is int and 1<=limit<=50,'Limit must be 1..50');matches=[]
    for r in rows:
        if material and r['material_id']!=material or year and r['edition_year']!=year:continue
        hits=[[(m.start(),m.end())for m in re.finditer(re.escape(t),r['search_text'],re.IGNORECASE)]for t in terms]
        if not all(hits):continue
        start=max(0,min(a for h in hits for a,b in h)-100);end=min(len(r['search_text']),max(b for h in hits for a,b in h)+140)
        matches.append(dict(**metadata(r),term_spans=[dict(term=t,spans=h)for t,h in zip(terms,hits)],preview_start=start,preview_end=end,preview=r['search_text'][start:end]))
    return dict(matching_read_pages=len(matches),returned_pages=min(limit,len(matches)),count_unit='matching_indexed_pages_not_natural_occurrences',literal_matching='AND with Python re.IGNORECASE; no stemming or e/yo folding',results=matches[:limit],semantic_relevance_assessed=False)
def locate(rows,page_id,quote):
    require(isinstance(quote,str)and len(''.join(quote.split()))>=6,'Quote needs six non-whitespace characters')
    r=next((r for r in rows if r['page_id']==page_id),None);require(r is not None,'Page is outside actual reading scope')
    spans=[dict(start=m.start(),end=m.end())for m in re.finditer(re.escape(quote),r['search_text'])]
    require(spans,'Quote is absent from this search-text layer')
    return dict(page=metadata(r),quote=quote,spans=spans,located_in_search_layer=True,original_print_verbatim_certified=False,requires_visual_check=True,semantic_support_assessed=False)
def main():
    for stream in(sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser(description='实际核读学术页查询；搜索文字未校净，不认证原印逐字引文。');p.add_argument('command',choices=['verify','stats','search','show','locate']);p.add_argument('--root',type=Path,default=DEFAULT);p.add_argument('--workspace',type=Path);p.add_argument('--material',choices=['galnaityte1978','paducheva2010','vinogradov1986']);p.add_argument('--year',type=int);p.add_argument('--term',action='append',default=[]);p.add_argument('--limit',type=int,default=10);p.add_argument('--id');p.add_argument('--quote');a=p.parse_args()
    try:
        rows,m=load(a.root)
        if a.command=='verify':result=dict(index_verified=True,read_body_pages=len(rows),source_files_present_and_verified=verify_sources(rows,a.workspace)if a.workspace else None,verification_scope='index_bytes_and_declared_text_hashes'if not a.workspace else'index_plus_external_source_pdf_and_read_images',semantic_correctness_assessed=False)
        elif a.command=='stats':result=dict(read_body_pages=len(rows),by_material=dict(Counter(r['material_id']for r in rows)),editions={r['material_id']:r['edition_year']for r in rows},whole_books_read={'paducheva2010':False,'vinogradov1986':False},metadata_or_boundary_pages_indexed=0,generation_called=False)
        elif a.command=='search':result=search(rows,a.term,a.material,a.year,a.limit)
        elif a.command=='locate':result=locate(rows,a.id,a.quote)
        else:
            r=next((r for r in rows if r['page_id']==a.id),None);require(r is not None,'Page is outside actual reading scope');result=dict(**metadata(r),search_text=r['search_text'],raw_text_preserved_in_index=True,requires_visual_check=True)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except(ValueError,KeyError,TypeError,OSError)as exc:p.exit(2,'Theory page index rejected: '+str(exc)+'\n')
if __name__=='__main__':main()
