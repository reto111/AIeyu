"""Authorized 12-pair DeepSeek pilot; consume before sending, no automatic retries."""
import argparse,hashlib,json,os,time,urllib.error,urllib.request
from datetime import datetime,timezone
from pathlib import Path
from call_deepseek_tutor import ROOT,DEFAULT_MODEL,DEFAULT_BASE_URL,load_dotenv

MATERIALS=ROOT/'data/processed/aspect_reference/research_exports/aspect_fidelity_pilot_materials_20261101_002'
OUT=ROOT/'data/processed/aspect_reference/rag/fidelity_pilot_20261101_001'
MAX_ATTEMPTS=24
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text('utf8'))
def write_new(p,value):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8')as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def config():
    load_dotenv(ROOT/'.env');base=os.getenv('DEEPSEEK_BASE_URL',DEFAULT_BASE_URL).rstrip('/')
    if base!='https://api.deepseek.com':raise ValueError('Unexpected provider endpoint; no request sent')
    return dict(base_url=base,model=os.getenv('DEEPSEEK_MODEL',DEFAULT_MODEL),thinking={'type':'disabled'},temperature=0,max_tokens=1400,response_format={'type':'json_object'},stream=False)
def freeze():
    if OUT.exists():raise ValueError('Execution directory already exists; frozen run is immutable')
    manifest=read(MATERIALS/'manifest.json')
    for name,pin in manifest['files'].items():
        path=(MATERIALS/name).resolve()
        if not path.is_relative_to(MATERIALS.resolve())or sha(path)!=pin['sha256']:raise ValueError('Material file differs')
    protocol=read(MATERIALS/'protocol.json');inputs=[json.loads(line)for line in(MATERIALS/'model_inputs.jsonl').read_text('utf8').splitlines()];lookup={(r['question_id'],r['arm']):r for r in inputs};order=protocol['execution_order'];cfg=config()
    if len(lookup)!=MAX_ATTEMPTS or len(order)!=MAX_ATTEMPTS:raise ValueError('Expected exactly 24 frozen inputs')
    authorization=dict(approved_local_date='2026-11-01',user_instruction='授权沿用现有DeepSeek，最多24次',provider='DeepSeek existing project account and configured model',maximum_attempts=24,automatic_retries=0,allowed_data='questions and selected textbook research text; no student data',funding='DeepSeek account separate from Codex usage')
    rows=[]
    for item in order:
        source=lookup[(item['question_id'],item['arm'])]['provider_payload'];rid=f"{item['sequence']:02}_{item['question_id']}_{item['arm']}";body={k:v for k,v in cfg.items()if k!='base_url'};body['messages']=[dict(role='system',content=source['system_prompt']),dict(role='user',content=json.dumps(source['user_payload'],ensure_ascii=False))];path=OUT/'requests'/f'{rid}.json';write_new(path,body);rows.append(dict(**item,request_id=rid,request_file=path.relative_to(OUT).as_posix(),request_sha256=sha(path)))
    write_new(OUT/'authorization.json',authorization)
    write_new(OUT/'protocol.json',dict(schema='aspect_fidelity_execution_v1',frozen_at=now(),materials_manifest_sha256=sha(MATERIALS/'manifest.json'),materials_protocol_sha256=sha(MATERIALS/'protocol.json'),materials_inputs_sha256=sha(MATERIALS/'model_inputs.jsonl'),scoring_protocol=protocol['scoring'],questions=protocol['questions'],config=cfg,authorization=authorization,request_order=rows,requested_model_may_be_provider_legacy_alias=True,provider_model_note_url='https://api-docs.deepseek.com/quick_start/pricing/',model_identity_from_raw_response_required=True,independent_expert_reviews=0))
    files={p.relative_to(OUT).as_posix():sha(p)for p in OUT.rglob('*.json')};write_new(OUT/'freeze_manifest.json',dict(frozen_at=now(),files=files,implementation_sha256=sha(Path(__file__))))
    print(json.dumps(dict(frozen=str(OUT),requests=24,config=cfg,external_authorized_attempts=24,actual_attempts=0),ensure_ascii=False))
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError('Provider redirects are not authorized')
def send_request(endpoint,body,key):
    if endpoint!='https://api.deepseek.com/chat/completions':raise ValueError('Unexpected endpoint')
    request=urllib.request.Request(endpoint,data=body,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
    with urllib.request.build_opener(NoRedirect()).open(request,timeout=90)as response:return json.loads(response.read().decode('utf8'))
def execute_frozen(root,cfg,key,send,max_new=4):
    root=Path(root)
    if type(max_new)is not int or not 1<=max_new<=24:raise ValueError('max_new must be 1..24')
    frozen=read(root/'freeze_manifest.json')
    for name,pin in frozen['files'].items():
        path=(root/name).resolve()
        if not path.is_relative_to(root.resolve())or sha(path)!=pin:raise ValueError('Frozen input differs: '+name)
    protocol=read(root/'protocol.json');auth=protocol['authorization'];order=protocol['request_order']
    if cfg!=protocol['config']or auth['maximum_attempts']!=24 or auth['automatic_retries']!=0 or len(order)!=24:raise ValueError('Configuration or authorization differs')
    if len({r['request_id']for r in order})!=24:raise ValueError('Duplicate request identifier')
    attempts=root/'attempts';attempts.mkdir(exist_ok=True);allowed={r['request_id']+'.json'for r in order}
    if {p.name for p in attempts.iterdir()}-allowed:raise ValueError('Unexpected attempt ledger')
    existing_attempts={p.name for p in attempts.iterdir()}
    if {p.name for p in(root/'responses').glob('*.json')}-existing_attempts:raise ValueError('Response without consumption marker; diagnose before running')
    by_id={r['request_id']:r for r in order}
    for path in attempts.iterdir():
        item=read(path);rid=path.stem
        if item.get('request_id')!=rid or item.get('request_sha256')!=by_id[rid]['request_sha256']or item.get('counts_toward_authorized_cap')is not True:raise ValueError('Attempt marker differs')
    lock=root/'execution.lock';completed=[]
    with lock.open('x',encoding='utf8')as f:f.write(str(os.getpid()))
    try:
        for item in order:
            marker=attempts/(item['request_id']+'.json')
            if marker.exists():continue
            if len(list(attempts.glob('*.json')))>=MAX_ATTEMPTS or len(completed)>=max_new:break
            path=root/item['request_file']
            if sha(path)!=item['request_sha256']:raise ValueError('Request differs')
            write_new(marker,dict(started_at=now(),request_id=item['request_id'],question_id=item['question_id'],arm=item['arm'],request_sha256=sha(path),counts_toward_authorized_cap=True))
            start=time.monotonic();result=dict(request_id=item['request_id'],question_id=item['question_id'],arm=item['arm'],request_sha256=sha(path))
            try:
                raw=send(cfg['base_url']+'/chat/completions',path.read_bytes(),key);result['raw_response']=raw;choice=raw['choices'][0];result['finish_reason']=choice.get('finish_reason')
                try:result['parsed']=json.loads(choice['message']['content'])
                except(ValueError,KeyError,TypeError)as e:result['parse_error']=str(e)
            except urllib.error.HTTPError as e:result['error']=dict(http_status=e.code,body=e.read().decode('utf8',errors='replace')[:1500].replace(key,'[REDACTED]'))
            except Exception as e:result['error']=dict(type=type(e).__name__,message=str(e).replace(key,'[REDACTED]'))
            result.update(elapsed_seconds=round(time.monotonic()-start,3),finished_at=now());write_new(root/'responses'/(item['request_id']+'.json'),result);completed.append(result['request_id']);print(json.dumps(dict(id=result['request_id'],seconds=result['elapsed_seconds'],finish_reason=result.get('finish_reason'),error=result.get('error'),parse_error=result.get('parse_error'),usage=result.get('raw_response',{}).get('usage')),ensure_ascii=False),flush=True)
            if result.get('error')or result.get('parse_error')or result.get('finish_reason')!='stop':break
    finally:lock.unlink()
    return dict(new_attempts=len(completed),consumed_attempts=len(list(attempts.glob('*.json'))),authorized_cap=24,responses=len(list((root/'responses').glob('*.json'))),automatic_retries=0)
def run(max_new):
    cfg=config();key=os.getenv('DEEPSEEK_API_KEY')
    if not key or key=='your_deepseek_api_key_here':raise ValueError('Missing credential')
    frozen=read(OUT/'freeze_manifest.json')
    if frozen['implementation_sha256']!=sha(Path(__file__)):raise ValueError('Execution implementation changed')
    print(json.dumps(execute_frozen(OUT,cfg,key,send_request,max_new),ensure_ascii=False))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['freeze','run']);parser.add_argument('--max-new',type=int,default=4);a=parser.parse_args();freeze()if a.action=='freeze'else run(a.max_new)
