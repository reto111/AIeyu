"""Optional empty-term fallback. Existing nonempty baseline source lists are preserved.

Research retrieval only: no prompt, response generation, network, or database writes.
"""
import argparse,hashlib,importlib.util,json
from pathlib import Path
_spec=importlib.util.spec_from_file_location('aspect_empty_fallback_ranker',Path(__file__).with_name('aspect_fidelity_retrieval_candidate_v3.py'))
ranker=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ranker)
current=ranker.current
CONFIG=dict(schema='aspect_empty_term_fallback_algorithm_v1',existing_nonempty_sources='preserve_all_records_and_order',trigger='book_reference and no explicit code and original lexical term list empty',fallback_algorithm='frozen_local_candidate_v3',source_state_upgrades=0,generation_calls_authorized=0,developed_after_known_failures=True)
def clone(v):return json.loads(json.dumps(v,ensure_ascii=False,sort_keys=True))
class Engine:
    def __init__(self,profile=current.DEFAULT):self.profile=Path(profile);self.ranker=ranker.Engine(profile)
    def retrieve(self,request):
        spec=current.request_spec(request);current.require(spec['retriever']=='lexical','Fallback supports lexical request mode only')
        base=current.prepare(spec,profile=self.profile);sources=base['sources'];mode='baseline_nonempty_preserved'if sources else'baseline_empty';extra=None
        terms=current.frozen.question_terms(spec['question'])
        if not sources and spec['evidence_goal']=='book_reference'and spec['code']is None and not terms:
            extra=self.ranker.retrieve(spec);sources=extra['sources'];mode='empty_term_fallback'if sources else'empty_term_fallback_no_evidence'
        result=dict(schema='aspect_optional_empty_term_retrieval_v1',request=spec,profile_sha256=current.sha(self.profile),implementation_sha256=current.sha(Path(__file__)),baseline_reader_sha256=current.sha(Path(current.__file__)),fallback_reader_sha256=current.sha(Path(ranker.__file__)),algorithm=CONFIG,baseline_status=base['status'],baseline_selected_codes=[s['code']for s in base['sources']],baseline_body_pins={s['code']:s['body_sha256']for s in base['sources']},baseline_omitted_sections=base['omitted_sections'],original_retrieval_terms=terms,mode=mode,sources=sources,context_characters=sum(len(s['body'])for s in sources),fallback_retrieval_terms=extra['retrieval_terms']if extra else None,fallback_selection=extra.get('selection')if extra else None,baseline_sources_preserved=(sources==base['sources'])if base['sources']else None,prompt_package=None,generation_called=False,source_relevance_assessed=False,question_intent_classified=False,semantic_correctness_assessed=False)
        result['status']='insufficient_evidence_for_goal'if spec['evidence_goal']!='book_reference'else('retrieved'if sources else'no_evidence')
        return clone(result)
    def validate(self,packet,expected_request):
        current.require(packet==self.retrieve(expected_request),'Fallback packet differs from independently supplied request replay')
        return dict(valid=True,deterministic_replay=True,generation_called=False,semantic_correctness_assessed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser(description='独立空词面补查；原非空来源保持，仅检索无生成。');p.add_argument('action',choices=['retrieve','validate']);p.add_argument('--request',type=Path,required=True);p.add_argument('--packet',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();engine=Engine();req=current.read(a.request)
    if a.action=='retrieve':result=engine.retrieve(req)
    else:current.require(a.packet is not None,'validate requires packet');result=engine.validate(current.read(a.packet),req)
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(text,'utf8')
    else:print(text)
