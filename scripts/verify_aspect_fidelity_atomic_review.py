"""Verify traceability of assistant-proposed partitions; never grade semantics."""
import argparse,collections,csv,hashlib,json
from pathlib import Path
CONTENT={'consistent_with_reference','partially_supported_by_reference','contradicted_by_reference','not_decidable_from_reference','not_applicable'}
SUPPORT={'supported_by_cited_span','supported_elsewhere_in_selected_context','contradicted_by_selected_source','not_supported_by_selected_source','cannot_judge',None}
def rows(p):return [json.loads(x)for x in p.read_text('utf8').splitlines()]
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate_records(atoms,claims,pools,selected,quotes,edges):
    byid={c['claim_id']:c for c in claims};pool={r['question_id']:{s['code']:s for s in r['sources']}for r in pools};aids={a['atomic_id']:a for a in atoms}
    assert len(atoms)==len(aids)==166 and len(byid)==75
    groups=collections.defaultdict(list)
    for a in atoms:
        c=byid[a['parent_claim_id']];groups[c['claim_id']].append(a)
        assert a['question_id']==c['question_id']and a['arm']==c['arm']and a['reference_pool_question_id']==c['question_id']
        assert a['full_parent_text']==c['claim_text']and a['context_binding']=='full original parent, including all antecedents and following qualifiers'
        assert a['basis']==c['basis']and a['parent_citations']==c['citations']
        assert a['book_content_consistency']in CONTENT and a['actual_citation_support']in SUPPORT
        assert a['independent_review']is False and a['atomic_boundaries_proposed_by_assistant']is True
        if a['basis']=='provided_source':assert a['actual_citation_support']is not None
        elif a['actual_citation_support']is not None:assert a['source_layer_attribution']=='book_attribution_without_supplied_source_or_citation'and a['actual_citation_support']=='not_supported_by_selected_source'
        for q in a['parent_citations']:
            s=selected[c['question_id']][c['arm']][q['source_id']];quote=q['quote'];assert len(''.join(quote.split()))>=6 and(quote in s['body']or quote in json.dumps(s,ensure_ascii=False))
        for e in a['first_reading_context_windows']:
            body=pool[c['question_id']][e['code']]['body'];assert e['excerpt']in body and body[e['anchor_start']:].startswith(e['anchor'])and hashlib.sha256(body.encode()).hexdigest()==e['source_body_sha256']
    assert set(groups)==set(byid)
    for cid,group in groups.items():
        cursor=0;parts=[]
        for i,a in enumerate(group,1):
            lo,hi=a['text_span'];assert type(lo)is int and type(hi)is int and lo==cursor and lo<hi<=len(byid[cid]['claim_text'])
            assert a['atomic_id']==cid+f'.A{i:02}'and byid[cid]['claim_text'][lo:hi]==a['text'];cursor=hi;parts.append(a['text'])
        assert cursor==len(byid[cid]['claim_text'])and ''.join(parts)==byid[cid]['claim_text']
    for e in edges:
        conclusion=aids[e['conclusion_atomic_id']];assert conclusion['parent_claim_id']==e['parent_claim_id']
        for aid in e['antecedent_atomic_ids']:
            antecedent=aids[aid];assert antecedent['parent_claim_id']==conclusion['parent_claim_id']and antecedent['text_span'][0]<conclusion['text_span'][0]
    assert len(edges)==16 and any(e['parent_claim_id']=='16_AS-FID-08_rag.C03'and e['support_label']=='contradicted_by_selected_source'for e in edges)
    return dict(parent_units=len(groups),proposed_atomic_units=len(atoms),inference_edges=len(edges),text_reconstruction_passed=True,conditions_available_as_full_parent=True,semantic_correctness_certified=False)
def load_inputs(root):
    selected={}
    for item in read(root/'json_format_revision002/protocol.json')['request_order']:
        user=json.loads(read(root/item['request_file'])['messages'][1]['content']);selected.setdefault(item['question_id'],{})[item['arm']]={s['source_id']:s for s in user['retrieved_sources']}
    return dict(atoms=rows(root/'atomic_reading002/atoms.jsonl'),claims=rows(root/'audit001/claims.jsonl'),pools=rows(root/'audit001/reference_pools.jsonl'),selected=selected,quotes=rows(root/'audit001/quotes.jsonl'),edges=rows(root/'atomic_reading002/inference_edges.jsonl'))
def verify(root):
    folder=root/'atomic_reading002'
    for rel,pin in read(folder/'manifest.json')['files'].items():
        p=(folder/rel).resolve();assert p.is_relative_to(folder.resolve())and sha(p)==pin,rel
    result=validate_records(**load_inputs(root));blank=list(csv.DictReader((folder/'independent_atomic_review_blank.csv').open(encoding='utf-8-sig',newline='')))
    assert len(blank)==332 and all(not any(r[k]for k in ['boundary_accepted','content_consistency','citation_support','scope_overgeneralization','source_layer_attribution','evidence','reviewer_identity','date'])for r in blank)
    assert {(r['atomic_id'],r['reviewer_slot'])for r in blank}=={(a['atomic_id'],slot)for a in load_inputs(root)['atoms']for slot in['A','B']}
    result.update(empty_independent_atomic_slots=332,independent_expert_results=0)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();print(json.dumps(verify(a.root),ensure_ascii=False,indent=2))
