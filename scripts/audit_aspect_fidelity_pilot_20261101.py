"""Read-only audit of the capped pilot; exports are append-only, no network."""
import collections,csv,hashlib,json
from pathlib import Path

ROOT=Path('data/processed/aspect_reference/rag/fidelity_pilot_20261101_001')
MAT=Path('data/processed/aspect_reference/research_exports/aspect_fidelity_pilot_materials_20261101_002')
OUT=ROOT/'audit001'
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):return [json.loads(x)for x in p.read_text('utf8').splitlines()]
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
def jsonl(p,rows):p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n'for x in rows),'utf8')
def check_manifest(root,name):
    for rel,h in read(root/name)['files'].items():assert sha(root/rel)==h,rel
def audit():
    assert not OUT.exists(),'Do not overwrite an existing audit'
    check_manifest(ROOT,'freeze_manifest.json');check_manifest(ROOT/'json_format_revision002','freeze_manifest.json')
    protocol=read(ROOT/'json_format_revision002/protocol.json')
    packets={r['question_id']:r for r in lines(MAT/'prepared_packets.jsonl')}
    targets={r['question_id']:r['source']for r in lines(MAT/'evaluation_references.jsonl')}
    attempts=list((ROOT/'attempts').glob('*.json'));responses=list((ROOT/'responses').glob('*.json'))
    assert len(attempts)==len(responses)==24 and not(ROOT/'execution.lock').exists()
    claims=[];quotes=[];answers=[];pools=[];usage=collections.Counter();models=collections.Counter()
    for qid,p in packets.items():
        pool={s['code']:s for s in p['packet']['sources']}
        if qid in targets:pool[targets[qid]['code']]=targets[qid]
        pools.append(dict(question_id=qid,sources=list(pool.values()),rule='preselected target union actual selected sources; not injected after generation'))
    for item in protocol['request_order']:
        rid=item['request_id'];req=ROOT/item['request_file'];marker=read(ROOT/'attempts'/(rid+'.json'));r=read(ROOT/'responses'/(rid+'.json'))
        assert sha(req)==item['request_sha256']==marker['request_sha256']==r['request_sha256']
        assert marker['counts_toward_authorized_cap']is True
        qid=item['question_id'];arm=item['arm'];payload=read(req);usertext=payload['messages'][1]['content'];user=json.loads(usertext)
        src={s['source_id']:s for s in user['retrieved_sources']}
        assert list(src.values())==(packets[qid]['packet']['sources']if arm=='rag'else [])
        row=dict(request_id=rid,question_id=qid,arm=arm,response_sha256=sha(ROOT/'responses'/(rid+'.json')),claim_count=0)
        if 'error'in r:
            assert rid=='01_AS-FID-01_rag'and r['error']['http_status']==400
            row.update(status='http_error',error=r['error'])
        else:
            raw=r['raw_response'];parsed=r['parsed'];assert r['finish_reason']=='stop'and parsed==json.loads(raw['choices'][0]['message']['content'])
            models[raw['model']]+=1
            usage.update({k:raw['usage'][k]for k in ['prompt_tokens','completion_tokens','total_tokens']})
            assert parsed['status']in['answered','insufficient_evidence']
            row.update(status=parsed['status'],model=raw['model'],message_zh=parsed.get('message_zh'),claim_count=len(parsed.get('claims',[])))
            if parsed['status']=='answered':assert parsed['claims']
            else:assert parsed['message_zh']and not parsed.get('claims')
            for i,c in enumerate(parsed.get('claims',[]),1):
                cid=f'{rid}.C{i:02}';assert c['basis']in['provided_source','general_knowledge']and isinstance(c['text_zh'],str)
                # Offsets refer to the decoded text_zh value, never an invented raw-response span.
                claims.append(dict(claim_id=cid,request_id=rid,question_id=qid,arm=arm,claim_index=i,claim_text=c['text_zh'],decoded_text_span=[0,len(c['text_zh'])],basis=c['basis'],citations=c['citations'],unit='model-provided compound claim; atomic splitting pending'))
                for j,q in enumerate(c['citations'],1):
                    s=src.get(q['source_id']);quote=q['quote'];body=s['body']if s else '';meta={k:v for k,v in s.items()if k!='body'}if s else {}
                    fields=[]
                    def visit(v,path):
                        if isinstance(v,str)and quote in v:fields.append(path)
                        elif isinstance(v,dict):
                            for k,w in v.items():visit(w,path+'.'+k)
                        elif isinstance(v,list):
                            for k,w in enumerate(v):visit(w,path+f'[{k}]')
                    visit(meta,'source')
                    in_serialized=bool(s and quote in json.dumps(s,ensure_ascii=False))
                    in_body=bool(quote and quote in body);minimum=len(''.join(quote.split()))>=6
                    valid=bool(s and quote and minimum and(in_body or fields or in_serialized))
                    quotes.append(dict(claim_id=cid,quote_index=j,source_id=q['source_id'],source_code=s['code']if s else None,quote=quote,minimum_six_nonspace=minimum,in_source_body=in_body,body_start=body.find(quote)if in_body else None,metadata_fields=fields,in_actual_serialized_source=in_serialized,serialized_source_exactly_in_request=bool(s and json.dumps(s,ensure_ascii=False)in usertext),literal_pass=valid,semantic_support_certified=False))
    OUT.mkdir()
    jsonl(OUT/'claims.jsonl',claims);jsonl(OUT/'quotes.jsonl',quotes)
    # Reconstruct answer inventory without changing any responses.
    for f in sorted(responses):
        r=read(f);p=r.get('parsed',{});answers.append(dict(request_id=r['request_id'],question_id=r['question_id'],arm=r['arm'],status=p.get('status','http_error'),claim_count=len(p.get('claims',[])),message_zh=p.get('message_zh'),response_sha256=sha(f)))
    jsonl(OUT/'answers.jsonl',answers);jsonl(OUT/'reference_pools.jsonl',pools)
    paired=[qid for qid in packets if all(any(a['question_id']==qid and a['arm']==arm and a['status']!='http_error'for a in answers)for arm in ['rag','no_rag'])]
    summary=dict(attempts=24,authorization_cap=24,remaining_authorized_calls=0,successful_responses=23,http_failures=1,automatic_retries=0,complete_pairs=len(paired),paired_question_ids=paired,complete_content_pairs=sum(int(q[-2:])<=10 for q in paired),complete_pressure_pairs=sum(int(q[-2:])>=11 for q in paired),model_reported_names=dict(models),provider_usage=dict(usage),claims=len(claims),model_claim_units_by_arm=dict(collections.Counter(c['arm']for c in claims)),citations=len(quotes),literal_pass=sum(q['literal_pass']for q in quotes),body_quotes=sum(q['in_source_body']for q in quotes),metadata_only_quotes=sum(q['literal_pass']and not q['in_source_body']for q in quotes),literal_failed=[q for q in quotes if not q['literal_pass']],answer_status_by_arm={arm:dict(collections.Counter(a['status']for a in answers if a['arm']==arm))for arm in ['rag','no_rag']},semantic_correctness_certified=False,independent_expert_reviews=0)
    assert all(q['serialized_source_exactly_in_request']for q in quotes if q['in_actual_serialized_source'])
    write(OUT/'summary.json',summary)
    with(OUT/'independent_review_blank.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['claim_id','reviewer_slot','atomic_claim_text','book_content_consistency','support_label','evidence','reviewer_identity','date'])
        for c in claims:
            for slot in ['A','B']:w.writerow([c['claim_id'],slot,'','','','','',''])
    write(OUT/'manifest.json',dict(files={p.name:sha(p)for p in OUT.iterdir()if p.is_file()},source_pins={p.as_posix():sha(p)for p in [*attempts,*responses,ROOT/'json_format_revision002/freeze_manifest.json',MAT/'manifest.json',Path(__file__)]}))
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':audit()
