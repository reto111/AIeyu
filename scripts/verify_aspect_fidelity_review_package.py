"""Offline integrity/replay checks; no API, credentials, or semantic grading."""
import argparse,collections,csv,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def lines(p):return [json.loads(x)for x in p.read_text('utf8').splitlines()]
def verify(root):
    root=root.resolve();manifest=read(root/'manifest.json')
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()and p!=root/'manifest.json'}
    assert actual==set(manifest['files']),'Package inventory differs'
    for rel,pin in manifest['files'].items():
        p=(root/rel).resolve();assert p.is_relative_to(root)and sha(p)==pin,rel
    execution=root/'execution';protocol=read(execution/'json_format_revision002/protocol.json')
    markers=list((execution/'attempts').glob('*.json'));responses=list((execution/'responses').glob('*.json'))
    assert len(markers)==len(responses)==24
    literal=[];answers=[];models=collections.Counter();usage=collections.Counter()
    for item in protocol['request_order']:
        rid=item['request_id'];req=execution/item['request_file'];r=read(execution/'responses'/(rid+'.json'));marker=read(execution/'attempts'/(rid+'.json'))
        assert sha(req)==item['request_sha256']==r['request_sha256']==marker['request_sha256']and marker['counts_toward_authorized_cap']is True
        if 'error'in r:
            assert rid=='01_AS-FID-01_rag'and r['error']['http_status']==400;continue
        raw=r['raw_response'];parsed=r['parsed'];assert parsed==json.loads(raw['choices'][0]['message']['content'])and r['finish_reason']=='stop'
        answers.append(r);models[raw['model']]+=1;usage.update({k:raw['usage'][k]for k in['prompt_tokens','completion_tokens','total_tokens']})
        sources=json.loads(read(req)['messages'][1]['content'])['retrieved_sources'];src={s['source_id']:s for s in sources}
        for c in parsed.get('claims',[]):
            assert c['basis']in['provided_source','general_knowledge']
            if c['basis']=='provided_source':assert c['citations']
            for q in c['citations']:
                s=src[q['source_id']];quote=q['quote'];assert len(''.join(quote.split()))>=6
                # All quotes in this pilot also occur in the actual serialized source.
                assert quote in s['body']or quote in json.dumps(s,ensure_ascii=False)
                assert json.dumps(s,ensure_ascii=False)in read(req)['messages'][1]['content']
                literal.append(quote in s['body'])
    claims=lines(execution/'audit001/claims.jsonl');notes=lines(execution/'assistant_reading001/model_claim_unit_reading.jsonl')
    assert len(claims)==len(notes)==75
    pools={p['question_id']:{s['code']:s for s in p['sources']}for p in lines(execution/'audit001/reference_pools.jsonl')}
    for c,n in zip(claims,notes):
        assert c['claim_id']==n['claim_id']and c['claim_text']==n['claim_text']
        assert not n['independent_review']and not n['atomic_splitting_complete']and n['support_label']is None
        for e in n['pre_frozen_reference_evidence']:
            body=pools[n['question_id']][e['code']]['body'];assert body[e['anchor_start']:].startswith(e['anchor'])and e['excerpt']in body
    blank=list(csv.DictReader((execution/'audit001/independent_review_blank.csv').open(encoding='utf-8-sig',newline='')))
    assert len(blank)==150 and all(not any(r[k]for k in ['atomic_claim_text','book_content_consistency','support_label','evidence','reviewer_identity','date'])for r in blank)
    result=dict(package_integrity_passed=True,files=len(actual),attempts=24,successful_responses=len(answers),complete_pairs=11,compound_model_units=75,quotes=len(literal),body_quotes=sum(literal),metadata_only_quotes=len(literal)-sum(literal),empty_independent_review_slots=150,model_names=dict(models),provider_usage=dict(usage),primary_atomic_metric_completed=False,semantic_correctness_certified=False,network_calls=0)
    assert result['successful_responses']==23 and result['quotes']==50 and result['body_quotes']==42
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);a=p.parse_args();print(json.dumps(verify(a.root),ensure_ascii=False,indent=2))
