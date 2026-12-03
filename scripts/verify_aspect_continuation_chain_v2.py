"""Verify immutable research pins; shared state may change outside the pinned owned section."""
import argparse,hashlib,json
from pathlib import Path

SHARED='docs/CURRENT_STATE.md'
HEADING='## 2026-10-23现代俄语体学知识库（持续）'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(text):return hashlib.sha256(text.encode('utf8')).hexdigest()
def section(text):
    if text.count(HEADING)!=1:raise ValueError('Shared owned heading missing or duplicated')
    a=text.index(HEADING);b=text.find('\n## ',a+len(HEADING));return text[a:]if b<0 else text[a:b]
def verify(workspace,work):
    workspace=workspace.resolve();work=work.resolve();cp=json.loads((work/'checkpoint.json').read_text('utf8'));path=(work/cp['delivery_addendum']).resolve()
    if not path.is_relative_to(work)or sha(path)!=cp['delivery_addendum_sha256']:raise ValueError('Checkpoint head mismatch')
    byhash={sha(p):p for p in work.glob('delivery_addendum_*.json')};seen=set();pins={};policies={};chain=[];historical=0;superseded=0
    while path is not None:
        if path.name in seen:raise ValueError('Repeated predecessor')
        seen.add(path.name);d=json.loads(path.read_text('utf8'));chain.append(dict(path=path.name,sha256=sha(path),file_pins=len(d.get('files',{}))))
        declared=d.get('mutable_shared_file_policies',{})
        if not isinstance(declared,dict)or set(declared)-{SHARED}:raise ValueError('Unsupported shared-file policy')
        if declared and SHARED not in d.get('files',{}):raise ValueError('Shared policy has no same-node pin')
        for relative,h in d.get('files',{}).items():
            target=(workspace/relative).resolve()
            if not target.is_relative_to(workspace)or not isinstance(h,str):raise ValueError('Invalid historical file pin')
            historical+=1;name=target.relative_to(workspace).as_posix()
            if name not in pins:
                pins[name]=dict(sha256=h,latest_pin_file=path.name)
                if name in declared:policies[name]=declared[name]
            elif pins[name]['sha256']!=h:superseded+=1
        oldhash=d.get('previous_addendum_sha256')
        if oldhash:
            previous=byhash.get(oldhash)
            if previous is None:raise ValueError('Unresolved predecessor hash')
            if d.get('previous_addendum')and previous.name!=Path(d['previous_addendum']).name:raise ValueError('Predecessor name/hash mismatch')
            path=previous
        else:path=None
    shared=[];all_bytes=True
    for name,pin in pins.items():
        target=workspace/name
        if name not in policies:
            if not target.is_file()or sha(target)!=pin['sha256']:raise ValueError('Current file differs from latest pin: '+name)
            continue
        p=policies[name]
        if set(p)!={'schema','snapshot_path','snapshot_sha256','owned_heading','owned_section_sha256'}or p['schema']!='shared_state_owned_section_v1'or p['owned_heading']!=HEADING:raise ValueError('Invalid shared policy schema')
        snapshot=(workspace/p['snapshot_path']).resolve()
        if not snapshot.is_relative_to(work)or snapshot==target:raise ValueError('Invalid shared snapshot path')
        snapshot_name=snapshot.relative_to(workspace).as_posix()
        if snapshot_name not in pins or pins[snapshot_name]['sha256']!=p['snapshot_sha256']or p['snapshot_sha256']!=pin['sha256']or sha(snapshot)!=p['snapshot_sha256']:raise ValueError('Shared snapshot is not immutably pinned')
        if digest(section(snapshot.read_text('utf8')))!=p['owned_section_sha256']or digest(section(target.read_text('utf8')))!=p['owned_section_sha256']:raise ValueError('Current shared owned section differs')
        matched=sha(target)==pin['sha256'];all_bytes=all_bytes and matched
        shared.append(dict(path=name,whole_file_bytes_still_match_snapshot=matched,owned_section_matches=True,snapshot_sha256=p['snapshot_sha256'],verification_scope='owned_section_logical_text_plus_immutable_full_snapshot; other_sections_may_change'))
    return dict(checkpoint_head=cp['delivery_addendum'],checkpoint_head_sha256=cp['delivery_addendum_sha256'],chain_nodes=len(chain),chain=chain,current_pinned_files=len(pins),current_file_pins=pins,historical_file_pin_records=historical,superseded_historical_version_records=superseded,all_predecessor_hashes_resolved=True,all_current_file_contracts_matched=True,all_current_latest_pins_matched=all_bytes,shared_file_checks=shared,interpretation_zh='普通文件按最新字节指纹严格检查。仅显式声明的共享CURRENT_STATE允许其他段落变化；体学段逻辑文字与同节点固定的完整字节快照均须匹配。旧无此声明节点仍按原严格规则，不回写历史，不认证语义。')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args();result=verify(a.workspace,a.work)
    if a.output:
        if a.output.exists():raise FileExistsError('Immutable chain report')
        a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps({k:v for k,v in result.items()if k not in('chain','current_file_pins')},ensure_ascii=False))
