"""Find literal reoccurrences of already delimited Russian components, without merging."""
import argparse,collections,json,re
from pathlib import Path
from aspect_corpus_language_lookup import load
from aspect_corpus_search import local,sha,select
from aspect_judgment_scope_lookup import load as load_units,boundary,digest

def audit(catalog,parent):
    rows,pins,annotations=load(catalog);_,_,frozen_groups,_,units=load_units(parent);byid={r['example_id']:r for r in rows};frozen={r['example_id']:r for r in frozen_groups}
    if set(byid)!=set(frozen):raise ValueError('Component audit parent group inventory differs')
    for r in rows:
        g=frozen[r['example_id']]
        if any(r[k]!=g[k]for k in ['source_unit','state','source_start','source_end','source_text_sha256','candidate_text_sha256']):raise ValueError('Component audit parent edition differs')
    cat=json.loads(catalog.read_text('utf8'));item=next(p for p in cat['packages']if p['key']=='unnumbered_parallel_supplement');manifest=local(catalog.parent,item['manifest']);m=json.loads(manifest.read_text('utf8'))
    if sha(manifest)!=item['manifest_sha256']:raise ValueError('Inline pair manifest differs')
    for name,h in m['files'].items():
        if sha(local(manifest.parent,name))!=h:raise ValueError('Inline pair payload differs')
    inline=[json.loads(line)for line in (manifest.parent/'pairs.jsonl').read_text('utf8').splitlines()]
    if len(inline)!=m['statistics']['pairs']:raise ValueError('Inline component inventory differs')
    anchors=[]
    def add(group,component,cid,kind):
        u=units[group['source_unit']];a=component['source_start'];b=component['source_end'];ca=boundary(a,u['edits']);cb=boundary(b,u['edits'])
        if not group['source_start']<=a<b<=group['source_end'] or u['source_text'][a:b]!=component['source_text'] or u['candidate_text'][ca:cb]!=component['candidate_text']:raise ValueError('Russian component source projection differs')
        anchors.append(dict(component_id=cid,example_id=group['example_id'],source_unit=group['source_unit'],state=group['state'],component_kind=kind,source_start=a,source_end=b,candidate_start=ca,candidate_end=cb,source_text=component['source_text'],candidate_text=component['candidate_text']))
    for key,a in annotations.items():
        for pair in a['pairs']:add(byid[key],pair['ru'],pair['pair_id']+'.ru','numbered_pair_ru')
        for i,c in enumerate(a.get('language_components',[])):
            if c['role']=='ru':add(byid[key],c,key+'.ru.'+str(i+1),'numbered_monolingual_ru')
    for pair in inline:
        g=byid[pair['example_id']]
        if pair['source_unit']!=g['source_unit'] or pair['state']!=g['state']:raise ValueError('Inline component group differs')
        add(g,pair['ru'],pair['pair_id']+'.ru','inline_pair_ru')
    reports={};pool_stats={};scopes={'original_ready':{r['example_id']for r in select(rows)},'including_model_candidates':{r['example_id']for r in select(rows,True)},'archival_including_withheld_not_query_scope':set(byid)}
    for layer in ['source_text','candidate_text']:
        prefix='source'if layer=='source_text'else'candidate';pool=collections.defaultdict(list)
        for a in anchors:
            text=a[layer]
            if len(re.sub(r'\s','',text))>=20 and re.search('[А-Яа-яЁё]',text):pool[text].append(a)
        hits={};known={(a['source_unit'],a[prefix+'_start'],a[prefix+'_end'])for a in anchors}
        for text,aa in sorted(pool.items()):
            occurrences=[]
            for g in rows:
                start=0
                while True:
                    at=g[layer].find(text,start)
                    if at<0:break
                    unitbase=g['source_start']if prefix=='source'else boundary(g['source_start'],units[g['source_unit']]['edits']);left=unitbase+at;right=left+len(text)
                    if units[g['source_unit']][layer][left:right]!=text:raise ValueError('Literal match unit projection differs')
                    occurrences.append(dict(example_id=g['example_id'],source_unit=g['source_unit'],state=g['state'],group_local_start=at,group_local_end=at+len(text),unit_start=left,unit_end=right,exact_existing_ru_component_span=(g['source_unit'],left,right)in known,page_evidence=g['page_evidence']))
                    start=at+1
            hits[text]=occurrences
        pool_stats[layer]=dict(all_anchors=len(anchors),anchors_at_least_20_nonwhitespace=sum(len(v)for v in pool.values()),distinct_anchor_texts=len(pool))
        for scope,eligible in scopes.items():
            clusters=[]
            for text,aa in sorted(pool.items()):
                selected=[a for a in aa if a['example_id']in eligible]
                if not selected:continue
                occurrences=[o for o in hits[text]if o['example_id']in eligible];physical={(o['source_unit'],o['unit_start'],o['unit_end'])for o in occurrences}
                if len(physical)<2:continue
                clusters.append(dict(text_sha256=digest(text),comparison_text=text,anchors=selected,occurrences=occurrences,distinct_physical_spans=len(physical),distinct_source_groups=len({o['example_id']for o in occurrences}),cross_source_units=len({o['source_unit']for o in occurrences})>1,target_roles_require_context_review=any(not o['exact_existing_ru_component_span']for o in occurrences),semantic_equivalence_assessed=False,shared_literary_source_certified=False))
            reports.setdefault(scope,{})[layer]=dict(input_groups=len(eligible),eligible_anchors=sum(a['example_id']in eligible for a in anchors),repeated_text_keys=len(clusters),cross_unit_keys=sum(c['cross_source_units']for c in clusters),groups_in_repeated_keys=len({o['example_id']for c in clusters for o in c['occurrences']}),clusters=clusters)
    return dict(schema_version=1,script_sha256=sha(Path(__file__)),catalog_sha256=sha(catalog),parent_manifest_sha256=sha(parent/'manifest.json'),collection_pins=pins,inline_pair_manifest_sha256=sha(manifest),russian_component_anchors=len(anchors),anchor_kind_counts=dict(collections.Counter(a['component_kind']for a in anchors)),pool_statistics=pool_stats,minimum_nonwhitespace_characters=20,normalization='none; exact case, whitespace, punctuation, accents and ё retained',reports=reports,source_records_merged=0,source_state_upgrades=0,independent_expert_reviews=0,natural_frequency_assessed=False,interpretation_zh='既有俄文组成部分在整例组中的逐字重现候选。长句内包含、教学比较、元语言引用和不同话语语境仍需核对；相同字串不证明同一原作、同一意义或独立观测数。不新增俄文分句、不删除重引，不以不同字串证明语料独立。含隔离归档范围单列且不是查询可用范围。')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--catalog',type=Path,required=True);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():raise FileExistsError('Immutable component reuse audit')
    result=audit(a.catalog,a.parent);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8');print(json.dumps({scope:{layer:{k:v for k,v in r.items()if k!='clusters'}for layer,r in layers.items()}for scope,layers in result['reports'].items()},ensure_ascii=False))
