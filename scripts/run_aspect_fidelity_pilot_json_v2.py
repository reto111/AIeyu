"""Format-only amendment after one consumed HTTP400; shares the original 24-attempt ledger."""
import argparse,json,os,time,urllib.error
from pathlib import Path
import run_aspect_fidelity_pilot as base

ROOT=base.OUT
REV=ROOT/'json_format_revision002'
def check_manifest(root,name):
    m=base.read(root/name)
    for rel,pin in m['files'].items():
        path=(root/rel).resolve()
        if not path.is_relative_to(root.resolve())or base.sha(path)!=pin:raise ValueError('Frozen revision file differs: '+rel)
    return m
def has_json_instruction(body):return any('json'in str(m.get('content','')).casefold()for m in body.get('messages',[]))
def freeze():
    if REV.exists():raise ValueError('Revision already frozen')
    check_manifest(ROOT,'freeze_manifest.json');p=base.read(ROOT/'protocol.json');attempts=list((ROOT/'attempts').glob('*.json'))
    if len(attempts)!=1 or attempts[0].name!=p['request_order'][0]['request_id']+'.json':raise ValueError('Expected only the first consumed attempt')
    error=base.read(ROOT/'responses'/attempts[0].name)
    if error.get('error',{}).get('http_status')!=400 or 'json'not in error['error']['body'].casefold():raise ValueError('Unexpected initial failure')
    rows=[]
    for i,item in enumerate(p['request_order']):
        body=base.read(ROOT/item['request_file'])
        if i:
            body['messages'][0]['content']+='\n请仅输出JSON。'
            if not has_json_instruction(body):raise ValueError('Missing JSON instruction')
        dest=REV/'requests'/(item['request_id']+'.json');base.write_new(dest,body);rows.append(dict(**{k:v for k,v in item.items()if k not in('request_file','request_sha256')},request_file=dest.relative_to(ROOT).as_posix(),request_sha256=base.sha(dest),previously_consumed=i==0))
    amendment=dict(schema='aspect_fidelity_json_format_amendment_v2',frozen_at=base.now(),prior_execution_protocol_sha256=base.sha(ROOT/'protocol.json'),prior_failed_response_sha256=base.sha(ROOT/'responses'/attempts[0].name),reason='API JSON-output lexical instruction requirement; add identical JSON-only instruction to both arms before first successful generation',content_questions_retrieval_and_scoring_unchanged=True,config=p['config'],authorization=p['authorization'],request_order=rows,original_first_attempt_consumed_not_retried=True,maximum_total_attempts=24,maximum_remaining_attempts=23,maximum_successful_pairs_after_initial_failure=11,implementation_sha256=base.sha(Path(__file__)))
    base.write_new(REV/'protocol.json',amendment);base.write_new(REV/'freeze_manifest.json',dict(files={path.relative_to(REV).as_posix():base.sha(path)for path in REV.rglob('*.json')}));print(json.dumps(dict(format_revision_frozen=True,consumed=1,remaining_maximum=23,no_failed_request_retry=True),ensure_ascii=False))
def execute(cfg,key,send,max_new=4):
    if type(max_new)is not int or not 1<=max_new<=24:raise ValueError('Invalid max_new')
    check_manifest(ROOT,'freeze_manifest.json');check_manifest(REV,'freeze_manifest.json');p=base.read(REV/'protocol.json')
    if cfg!=p['config']or p['authorization']['maximum_attempts']!=24 or p['implementation_sha256']!=base.sha(Path(__file__)):raise ValueError('Execution config/implementation differs')
    order=p['request_order'];by_id={r['request_id']:r for r in order}
    if len(by_id)!=24:raise ValueError('Expected24 fixed request identifiers')
    attempts=ROOT/'attempts';existing={x.name for x in attempts.iterdir()};allowed={rid+'.json'for rid in by_id}
    if existing-allowed or {x.name for x in(ROOT/'responses').glob('*.json')}-existing:raise ValueError('Invalid shared consumption ledger')
    for path in attempts.iterdir():
        marker=base.read(path);rid=path.stem
        if marker.get('request_id')!=rid or marker.get('request_sha256')!=by_id[rid]['request_sha256']or marker.get('counts_toward_authorized_cap')is not True:raise ValueError('Consumption marker differs')
    if not(ROOT/'attempts'/(order[0]['request_id']+'.json')).exists():raise ValueError('Initial consumed failure cannot be removed')
    lock=ROOT/'execution.lock';completed=[]
    with lock.open('x',encoding='utf8')as f:f.write(str(os.getpid()))
    try:
        for item in order:
            marker=attempts/(item['request_id']+'.json')
            if marker.exists():continue
            if len(list(attempts.glob('*.json')))>=24 or len(completed)>=max_new:break
            path=ROOT/item['request_file'];body=base.read(path)
            if base.sha(path)!=item['request_sha256']or not has_json_instruction(body):raise ValueError('Request changed or lacks JSON instruction')
            base.write_new(marker,dict(started_at=base.now(),request_id=item['request_id'],question_id=item['question_id'],arm=item['arm'],request_sha256=base.sha(path),counts_toward_authorized_cap=True,format_revision=2));start=time.monotonic();result=dict(request_id=item['request_id'],question_id=item['question_id'],arm=item['arm'],request_sha256=base.sha(path),format_revision=2)
            try:
                raw=send(cfg['base_url']+'/chat/completions',path.read_bytes(),key);result['raw_response']=raw;choice=raw['choices'][0];result['finish_reason']=choice.get('finish_reason')
                try:result['parsed']=json.loads(choice['message']['content'])
                except(ValueError,TypeError,KeyError)as e:result['parse_error']=str(e)
            except urllib.error.HTTPError as e:result['error']=dict(http_status=e.code,body=e.read().decode('utf8',errors='replace')[:1500].replace(key,'[REDACTED]'))
            except Exception as e:result['error']=dict(type=type(e).__name__,message=str(e).replace(key,'[REDACTED]'))
            result.update(elapsed_seconds=round(time.monotonic()-start,3),finished_at=base.now());base.write_new(ROOT/'responses'/(item['request_id']+'.json'),result);completed.append(result['request_id']);print(json.dumps(dict(id=result['request_id'],seconds=result['elapsed_seconds'],finish_reason=result.get('finish_reason'),error=result.get('error'),parse_error=result.get('parse_error'),model=result.get('raw_response',{}).get('model'),usage=result.get('raw_response',{}).get('usage')),ensure_ascii=False),flush=True)
            if result.get('error')or result.get('parse_error')or result.get('finish_reason')!='stop':break
    finally:lock.unlink()
    return dict(new_attempts=len(completed),consumed_attempts=len(list(attempts.glob('*.json'))),authorized_cap=24,responses=len(list((ROOT/'responses').glob('*.json'))),automatic_retries=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run']);p.add_argument('--max-new',type=int,default=4);a=p.parse_args()
    if a.action=='freeze':freeze()
    else:
        cfg=base.config();key=os.getenv('DEEPSEEK_API_KEY')
        if not key:raise ValueError('Missing credential')
        print(json.dumps(execute(cfg,key,base.send_request,a.max_new),ensure_ascii=False))
