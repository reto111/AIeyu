"""Bounded, resumable two-provider review; interrupted attempts are never resent."""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
import os
import threading
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'data/processed/aspect_reference/rag/dual_review_remaining185_20261109_002'
def read(p): return json.loads(p.read_text('utf8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f: f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def schema_errors(value,schema,path='$'):
    errors=[]
    typ=schema.get('type')
    types={'object':dict,'array':list,'string':str}
    if typ in types and not isinstance(value,types[typ]): return [path+': wrong type']
    if 'const' in schema and value!=schema['const']: errors.append(path+': wrong const')
    if 'enum' in schema and value not in schema['enum']: errors.append(path+': invalid enum')
    if typ=='object':
        for key in schema.get('required',[]):
            if key not in value: errors.append(path+': missing '+key)
        if schema.get('additionalProperties') is False:
            errors.extend(path+': unexpected '+key for key in value if key not in schema['properties'])
        for key,sub in schema.get('properties',{}).items():
            if key in value: errors.extend(schema_errors(value[key],sub,path+'.'+key))
    if typ=='array':
        for i,item in enumerate(value): errors.extend(schema_errors(item,schema['items'],path+f'[{i}]'))
    return errors

def run(folder=DEFAULT,max_new=370,send=None):
    folder=Path(folder);protocol=read(folder/'protocol.json');auth=read(folder/'authorization.json')
    assert auth['maximum_calls']==370 and Decimal(auth['maximum_cost_cny'])==150
    assert auth['user_statement']=='授权：最多370次、总计150元'
    assert sha(Path(__file__))==protocol['implementation_sha256']
    for rel,pin in read(folder/'manifest.json')['files'].items(): assert sha(folder/rel)==pin,rel
    config={}
    if send is None:
        for line in (ROOT/'.env.review').read_text('utf-8-sig').splitlines():
            if line.strip() and not line.lstrip().startswith('#'):
                key,value=line.split('=',1);config[key.strip()]=value.strip().strip('"\'')
        for provider,model in protocol['models'].items():
            assert config[provider+'_MODEL']==model
            assert config[provider+'_BASE_URL'].rstrip('/')==protocol['base_urls'][provider]
            assert config.get(provider+'_API_KEY')
    attempts=folder/'attempts';attempts.mkdir(exist_ok=True)
    mutex=threading.Lock();stop=threading.Event();new=0
    def ledger():
        markers=list(attempts.glob('*.json'));total=Decimal(0)
        for marker in markers:
            result=folder/'responses'/marker.name
            total+=Decimal(read(result).get('charged_upper_bound_cny',read(marker)['reserve_cny'])) if result.exists() else Decimal(read(marker)['reserve_cny'])
        assert len(markers)<=370 and total<=150
        return len(markers),total
    ledger()
    lock=folder/'run.lock'
    with lock.open('x') as f: f.write(str(os.getpid()))
    def worker(items):
        nonlocal new
        for item in items:
            if stop.is_set(): return
            with mutex:
                count,total=ledger();marker=attempts/(item['id']+'.json')
                if marker.exists(): continue
                if new>=max_new or count>=370 or total+Decimal(item['reserve_cny'])>150:
                    stop.set();return
                request_path=folder/'requests'/(item['id']+'.json')
                assert sha(request_path)==item['request_sha256']
                write(marker,dict(**item,started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),counts_toward_cap=True))
                new+=1
            result=dict(id=item['id'],task_id=item['task_id'],provider=item['provider'],reserve_cny=item['reserve_cny'])
            try:
                started=datetime.datetime.now(datetime.timezone.utc)
                req=urllib.request.Request(protocol['base_urls'][item['provider']]+'/chat/completions',
                    data=request_path.read_bytes(),headers={'Content-Type':'application/json',
                    'Authorization':'Bearer '+config.get(item['provider']+'_API_KEY','offline-test')},method='POST')
                if send is None:
                    with urllib.request.urlopen(req,timeout=180) as response: raw=json.load(response)
                else: raw=send(req)
                result['elapsed_seconds']=(datetime.datetime.now(datetime.timezone.utc)-started).total_seconds()
                result['raw_response']=raw
                usage=raw.get('usage',{});pt=usage.get('prompt_tokens');ct=usage.get('completion_tokens')
                if type(pt) is int and type(ct) is int and 0<=pt<=item['input_byte_bound_with_margin'] and 0<=ct<=6144 and usage.get('total_tokens')==pt+ct:
                    rin,rout=map(Decimal,protocol['conservative_rates_cny_per_million'][item['provider']])
                    charge=(pt*rin+ct*rout)/1000000
                    assert charge<=Decimal(item['reserve_cny'])
                    result['charged_upper_bound_cny']=str(charge)
                else: result['usage_unverifiable']=True
                choice=raw['choices'][0];result['finish_reason']=choice.get('finish_reason')
                result['parsed']=json.loads(choice['message']['content'])
                payload=read(request_path);packet=json.loads(payload['messages'][1]['content'])
                errors=schema_errors(result['parsed'],packet['expected_review_schema'])
                if result['parsed'].get('task_id')!=item['task_id']: errors.append('task_id mismatch')
                result['schema_errors']=errors
            except Exception as exc:
                message=exc.read().decode('utf8',errors='replace') if isinstance(exc,urllib.error.HTTPError) else str(exc)
                for key in ['QWEN_API_KEY','KIMI_API_KEY']:
                    if config.get(key): message=message.replace(config[key],'[REDACTED]')
                result['error']=dict(type=type(exc).__name__,status=getattr(exc,'code',None),message=message[:1200])
                if getattr(exc,'code',None) in [401,402,403,404,429]: stop.set()
            # One atomic write and budget update under the same lock as new reservations.
            with mutex:
                write(folder/'responses'/(item['id']+'.json'),result);count,total=ledger()
                print(json.dumps(dict(id=item['id'],task_id=item['task_id'],attempts=count,
                    conservative_cost_cny=str(total),finish_reason=result.get('finish_reason'),
                    error=result.get('error',{}).get('type'),schema_errors=len(result.get('schema_errors',[]))),ensure_ascii=False),flush=True)
                if result.get('usage_unverifiable'): stop.set()
    try:
        for batch in protocol['batches']:
            if stop.is_set(): break
            items=[item for item in protocol['order'] if item['batch_id']==batch]
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                futures=[pool.submit(worker,[i for i in items if i['provider']==provider]) for provider in ['QWEN','KIMI']]
                for future in futures: future.result()
            with mutex:
                count,total=ledger()
                print(json.dumps(dict(batch_finished=batch,attempts=count,conservative_cost_cny=str(total)),ensure_ascii=False),flush=True)
    finally: lock.unlink()
    count,total=ledger()
    result=dict(attempts=count,new_attempts=new,conservative_cost_cny=str(total),automatic_retries=0,stopped=stop.is_set())
    print(json.dumps(result),flush=True);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,default=DEFAULT);p.add_argument('--max-new',type=int,default=370)
    args=p.parse_args();run(args.folder,args.max_new)
