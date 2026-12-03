"""Recompute supplementary method facts; this is not a linguistic evaluation."""
import argparse,hashlib,json
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text('utf8'))
def local(root,name):
    path=(root/name).resolve()
    if not path.is_relative_to(root.resolve()):raise ValueError('Outside methods evidence package')
    return path
def evaluate(e,sources):
    if e['op']=='field':
        value=sources[e['source']]
        for key in e['path']:value=value[key]
        return value
    if e['op']=='len':return len(evaluate(e['arg'],sources))
    if e['op']=='count_state':return sum(r['state']in e['states']for r in evaluate(e['arg'],sources))
    raise ValueError('Unsupported methods fact derivation')
def verify(root):
    root=root.resolve();m=read(root/'manifest.json');actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    if actual!=set(m['files'])|{'manifest.json'}:raise ValueError('Methods file inventory differs')
    if m['independent_expert_reviews']or m['natural_frequency_assessed']or m['original_source_releases']:raise ValueError('Unsupported methods certification')
    for name,h in m['files'].items():
        if sha(local(root,name))!=h:raise ValueError('Changed methods evidence file')
    facts=read(local(root,m['facts']));sources={}
    for key,pin in facts['sources'].items():
        path=local(root,pin['path'])
        if sha(path)!=pin['sha256']:raise ValueError('Changed methods fact source')
        sources[key]=[json.loads(line)for line in path.read_text('utf8').splitlines()]if path.suffix=='.jsonl'else read(path)
    groups=sources['groups']
    if len(groups)!=2178 or len({r['example_id']for r in groups})!=2178:raise ValueError('Methods source group inventory differs')
    if len(facts['facts'])!=31 or len({r['fact_id']for r in facts['facts']})!=31:raise ValueError('Methods fact inventory differs')
    for fact in facts['facts']:
        if evaluate(fact['derivation'],sources)!=fact['value']:raise ValueError('Methods fact recomputation differs: '+fact['fact_id'])
    return dict(files=len(actual),facts_recomputed=len(facts['facts']),source_files=len(sources),independent_expert_reviews=0,natural_frequency_assessed=False,original_source_releases=0,verification_scope='supplemental_fact_values_and_file_integrity_only',warning_zh='仅复算本补充包的资料规模与方法事实；不重放所有旧包、不嵌入文学全文或原PDF，不认证语言学理论、语义正确率或自然样本独立性。')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);args=p.parse_args();print(json.dumps(verify(args.root),ensure_ascii=False,indent=2))
