"""Optional local whole-section candidate, developed after the fidelity pilot.

No prompt preparation, response generation, network, database writes, or state release.
Only ranking and budget selection change; all returned source records are unchanged.
"""
import argparse,hashlib,importlib.util,itertools,json,math,sqlite3
from contextlib import closing
from pathlib import Path

_spec=importlib.util.spec_from_file_location('current_aspect_source_reader',Path(__file__).with_name('aspect_current_theory_rag.py'))
current=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(current)
EXTRA_TERMS=('知识','认知','感受','参照','现在','说话时刻','分类','次类','反对','词义','状态','持续','后来')
QUERY_ALIASES=(('做过','概括事实意义'),('撤销','结果取消意义'))
GENERAL={'完成体','未完成体','动词','语法意义','体范畴','俄语','汉语','结果','现在','说话时刻','状态','持续','后来'}
CONFIG=dict(schema='aspect_fidelity_retrieval_candidate_algorithm_v4',baseline_anchor_policy='preserve_first_two_selected_when_baseline_has_at_least_two',detached_json_serializable_packets=True,extra_literal_terms=list(EXTRA_TERMS),query_alias_rules=list(QUERY_ALIASES),query_gate_specific_exemptions=['完成体','未完成体'],title_weight=3.0,whole_section_weight=1.0,best_window_weight=1.0,window_chars=700,overlap_chars=100,term_frequency_cap=3,general_term_weight_when_specific_present=0.2,candidate_pool_limit=12,coverage_utility_weight=1.0,score_utility_weight=0.15,whole_sections_only=True,semantic_intent_classifier=False,developed_after_known_pilot_failures=True,generation_calls_authorized=0)

def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
class Engine:
    def __init__(self,profile=current.DEFAULT):
        self.profile=Path(profile);self.paths,self.manifest,overlay=current.inputs(profile)
        self.pool={};self.states={}
        with closing(current.frozen.connect(self.paths['candidate_database']))as con:
            con.execute('BEGIN');self.states={r['code']:r['state']for r in con.execute('select code,state from aspect_candidate_sections')}
            for code,state in sorted(self.states.items()):
                if state in('original_source_ready','model_editorial_candidate'):
                    self.pool[code]=current.current_source(current.frozen.snapshot(con,code,True),overlay)
        current.require(len(self.pool)==93 and len(self.states)==100,'Unexpected visibility inventory')
        self.documents={code:(current.frozen.normal(s['title']),current.frozen.normal(s['body']))for code,s in self.pool.items()}
    def retrieve(self,request):
        spec=current.request_spec(request);current.require(spec['retriever']=='lexical','Candidate supports lexical request mode only')
        visible={code:s for code,s in self.pool.items()if spec['include_candidates']or self.states[code]=='original_source_ready'}
        result=dict(schema='aspect_fidelity_local_retrieval_candidate_v4',request=spec,profile_sha256=current.sha(self.profile),current_reader_sha256=current.sha(Path(current.__file__)),implementation_sha256=current.sha(Path(__file__)),algorithm=CONFIG,algorithm_sha256=digest(canonical(CONFIG)),sources=[],ranked_matches=[],omitted_sections=[],context_characters=0,prompt_package=None,generation_called=False,semantic_correctness_assessed=False,source_relevance_assessed=False,question_intent_classified=False)
        if spec['evidence_goal']!='book_reference':
            result.update(status='insufficient_evidence_for_goal',reason='Explicit goal requires unavailable external evidence');return json.loads(canonical(result))
        if spec['code']:
            code=spec['code'];source=visible.get(code)
            if source is None:result.update(status='no_evidence',omitted_sections=[dict(code=code,reason='excluded_or_unavailable')]);return json.loads(canonical(result))
            if len(source['body'])>spec['max_context_chars']:result.update(status='no_evidence',omitted_sections=[dict(code=code,reason='whole_section_exceeds_budget')]);return json.loads(canonical(result))
            result.update(status='retrieved',sources=[dict(source_id='A1',**source)],context_characters=len(source['body']),retrieval_terms=[code],selection=dict(mode='explicit_whole_section'));return json.loads(canonical(result))
        question=current.frozen.normal(spec['question']);aliases=[dict(surface=surface,topic=topic)for surface,topic in QUERY_ALIASES if surface in question];terms=list(dict.fromkeys(current.frozen.question_terms(question)+[t for t in EXTRA_TERMS if t in question]+[a['topic']for a in aliases]));result['matched_query_alias_rules']=aliases
        result['retrieval_terms']=terms
        if not set(terms)-(GENERAL-{'完成体','未完成体'}):result.update(status='no_evidence',selection=dict(mode='no_specific_surface_terms'));return json.loads(canonical(result))
        counts={code:{t:(current.frozen.occurrences(t,self.documents[code][0]),current.frozen.occurrences(t,self.documents[code][1]))for t in terms}for code in visible}
        weights={t:1+math.log((len(visible)+1)/(1+sum(any(c[t])for c in counts.values())))for t in terms}
        if set(terms)-GENERAL:weights={t:w*(0.2 if t in GENERAL else 1)for t,w in weights.items()}
        ranked=[]
        for code,s in visible.items():
            cs=counts[code];hit=[t for t in terms if any(cs[t])]
            if not hit:continue
            title=sum(weights[t]for t in terms if cs[t][0]);whole=sum(weights[t]*(1+min(cs[t][1],3)/3)for t in hit)
            windows=current.frozen.section_passages(self.documents[code][1],700,100)
            best=max((sum(weights[t]for t in terms if current.frozen.occurrences(t,window))for window in windows),default=0)
            score=3*title+whole+best
            ranked.append(dict(code=code,score=round(score,9),title_weighted_coverage=round(title,9),best_window_weighted_coverage=round(best,9),matched_terms=hit,body_characters=len(s['body'])))
        ranked.sort(key=lambda x:(-x['score'],x['code']));candidates=ranked[:12]
        baseline=current.prepare(spec,profile=self.profile);anchor_codes=[s['code']for s in baseline['sources'][:2]]if len(baseline['sources'])>=2 else[]
        for code in anchor_codes:
            if code not in{r['code']for r in candidates}:candidates.append(next(r for r in ranked if r['code']==code))
        anchor_indices={i for i,r in enumerate(candidates)if r['code']in anchor_codes}
        feasible=[(i,r)for i,r in enumerate(candidates)if r['body_characters']<=spec['max_context_chars']]
        best_key=None;chosen=();best_coverage=[]
        for count in range(1,min(spec['limit'],len(feasible))+1):
            for subset in itertools.combinations(feasible,count):
                size=sum(r['body_characters']for _,r in subset)
                if size>spec['max_context_chars']:continue
                covered=set(t for _,r in subset for t in r['matched_terms']);utility=sum(weights[t]for t in sorted(covered))+0.15*sum(r['score']for _,r in subset)
                indices=tuple(i for i,_ in subset)
                if not anchor_indices<=set(indices):continue
                key=(round(utility,9),-size,tuple(-i for i in indices))
                if best_key is None or key>best_key:best_key=key;chosen=indices;best_coverage=sorted(covered)
        selected_codes=[candidates[i]['code']for i in chosen]
        sources=[dict(source_id=f'A{i+1}',**visible[code])for i,code in enumerate(selected_codes)]
        result.update(status='retrieved'if sources else'no_evidence',sources=sources,context_characters=sum(len(s['body'])for s in sources),ranked_matches=ranked,omitted_sections=[dict(code=r['code'],reason='whole_section_exceeds_budget'if r['body_characters']>spec['max_context_chars']else'not_selected_by_budget_utility')for r in candidates if r['code']not in selected_codes],selection=dict(mode='top12_plus_baseline_anchors_whole_section_budget_search',baseline_anchor_codes=anchor_codes,candidate_codes=[r['code']for r in candidates],selected_codes=selected_codes,utility=best_key[0]if best_key else None,covered_terms=best_coverage,query_target_codes_not_used=True))
        return json.loads(canonical(result))
    def validate(self,result,expected_request):
        current.require(result==self.retrieve(expected_request),'Candidate packet differs from independent-request replay')
        return dict(valid=True,deterministic_replay=True,semantic_correctness_assessed=False,generation_called=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description='独立本地检索候选，只有资料结果，没有生成提示或模型调用。');p.add_argument('action',choices=['retrieve','validate']);p.add_argument('--request',type=Path,required=True);p.add_argument('--packet',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();engine=Engine();request=current.read(a.request)
    if a.action=='retrieve':result=engine.retrieve(request)
    else:
        current.require(a.packet is not None,'validate requires packet');result=engine.validate(current.read(a.packet),request)
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(text,'utf8')
    else:print(text)
