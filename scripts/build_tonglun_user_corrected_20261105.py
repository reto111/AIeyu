"""Create an append-only user-approved correction edition from frozen proposals."""
import collections,copy,hashlib,json,re,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'data/processed/tonglun_reference'
OUT=R/'research_exports/user_corrected_20261105_001'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):return dict(path=str(p.relative_to(ROOT)),sha256=sha(p.read_bytes()))
def write(p,v):
 with p.open('x',encoding='utf8')as f:f.write(v if isinstance(v,str)else json.dumps(v,ensure_ascii=False,indent=2))
def main():
 if OUT.exists():
  verify=read(OUT/'verification.json')
  for x in read(OUT/'manifest.json')['files']:assert sha((OUT/x['name']).read_bytes())==x['sha256']
  print(json.dumps(dict(status='already_built_verified',verification=verify),ensure_ascii=False));return
 checklist=R/'research_exports/human_review_checklist_20261103_001/checklist.json'
 source=R/'research_exports/traceable302_local_20261101_001/sources.jsonl'
 appendix=R/'research_exports/appendix895_preview_20261025_001/rows.jsonl'
 cp=read(R/'latest_evidence_checkpoint.json');pins={Path(x['path']).resolve():x['sha256']for x in cp['files']}
 for p in [checklist,source,appendix]:assert sha(p.read_bytes())==pins[p.resolve()],p
 inputs=[pin(p)for p in [checklist,source,appendix]]
 approval=dict(id='TL-USER-CORRECTIONS-20261105-001',date='2026-11-05',reviewer='用户（本会话）',review_method='用户自述粗略审核后采纳已有提案',verbatim_instruction='我粗略审核过后均可根据已有提案进行更正修改 按要求更正 并保留此次校对记录 方便后期论文写作使用',scope='人工清单中已有的确定修改提案；不为无唯一改法项目补造改法',independent_expert_review=False,full_unit_release_approved=False)
 data=read(checklist);units=list(map(json.loads,source.read_text(encoding='utf8').splitlines()));rows=list(map(json.loads,appendix.read_text(encoding='utf8').splitlines()))
 bycode={x['code']:x for x in units};byid={x['id']:x for x in rows};ledger=[];decisions=[]
 for c in data['body_issues']:
  u=bycode[c['code']]
  for index,e in enumerate(c['proposals'],1):
   assert u['original_body'][e['start']:e['start']+len(e['old'])]==e['old']
   assert {k:e[k]for k in ['start','old','new']} in [dict((k,z[k])for k in ['start','old','new'])for z in u['edits']]
   ledger.append(dict(edit_id=c['issue_id']+f'.E{index:02}',issue_id=c['issue_id'],layer='body',code=c['code'],volume=c['volume'],pdf_pages=c['unit_pdf_pages'],printed_pages=c['unit_printed_pages'],original_offset=e['start'],old=e['old'],new=e['new'],reason=c['existing_reason'],approval_id=approval['id'],status='user_approved_applied_in_corrected_edition',source_original_sha256=u['original_body_sha256'],source_corrected_sha256=u['body_sha256']))
  decisions.append(dict(issue_id=c['issue_id'],layer='body',decision='existing_proposals_accepted'if c['proposals']else'no_patch_preserve_pending',approved_edits=len(c['proposals']),whole_unit_resolved=False,independent_expert_review=False,approval_id=approval['id']if c['proposals']else None))
 for u in units:
  cursor=0;pieces=[]
  for e in sorted(u['edits'],key=lambda e:e['start']):
   assert e['start']>=cursor and u['original_body'][e['start']:e['start']+len(e['old'])]==e['old']
   pieces.extend([u['original_body'][cursor:e['start']],e['new']]);cursor=e['start']+len(e['old'])
  pieces.append(u['original_body'][cursor:]);assert ''.join(pieces)==u['body']
  assert sha(u['body'].encode())==u['body_sha256']
  u['correction_approval']=dict(approval_id=approval['id']if u['edits']else None,approved_edit_count=len(u['edits']),status='user_corrected_edition'if u['edits']else'unchanged',independent_expert_review=False,whole_unit_release_approved=False)
 for a in data['appendix_issues']:
  changes=0
  for ident in a['source_ids']:
   row=byid[ident];row['corrected']=copy.deepcopy(row['original'])
   for e in row['field_edits']:
    assert row['original'][e['field']]==e['old']
    assert any(p['old']==e['old']and p['new']==e['new']for p in a['proposals'])
    row['corrected'][e['field']]=copy.deepcopy(e['new']);changes+=1
    ledger.append(dict(edit_id=a['issue_id']+'.'+ident,issue_id=a['issue_id'],layer='appendix',source_id=ident,field=e['field'],volume=row['volume'],pdf_pages=row['pdf_pages'],printed_pages=row['printed_pages'],old=e['old'],new=e['new'],reason=a['existing_reason'],approval_id=approval['id'],status='user_approved_applied_in_corrected_edition'))
   if row['kind']=='bibliography':row['corrected']['citation_sha256']=sha(row['corrected']['citation_text'].encode())
   assert row['corrected']==row['proposal']
   row['correction_approval']=dict(approval_id=approval['id']if row['field_edits']else None,approved_edit_count=len(row['field_edits']),whole_entry_formally_reviewed=False,independent_expert_review=False)
  assert changes==len(a['proposals'])
  decisions.append(dict(issue_id=a['issue_id'],layer='appendix',decision='existing_proposals_accepted'if changes else'no_patch_preserve_pending',approved_edits=changes,whole_unit_resolved=False,approval_id=approval['id']if changes else None))
 for row in rows:
  if 'corrected'not in row:row['corrected']=copy.deepcopy(row['original']);assert not row['field_edits']
 assert len(units)==302 and len(rows)==895 and len(ledger)==98 and len(decisions)==144
 assert collections.Counter(x['layer']for x in ledger)=={'body':93,'appendix':5}
 assert sum(x['decision']=='existing_proposals_accepted'for x in decisions)==87
 OUT.mkdir();backup=OUT/'baseline';backup.mkdir()
 for p in [checklist,source,appendix]:
  target=backup/('checklist.json'if p==checklist else'body_before.jsonl'if p==source else'appendix_before.jsonl')
  target.write_bytes(p.read_bytes());assert target.read_bytes()==p.read_bytes()
 write(OUT/'approval.json',approval);write(OUT/'edit_ledger.json',ledger);write(OUT/'issue_decisions.json',decisions)
 write(OUT/'sources.jsonl',''.join(json.dumps(u,ensure_ascii=False)+'\n'for u in units))
 write(OUT/'appendix.jsonl',''.join(json.dumps(x,ensure_ascii=False)+'\n'for x in rows))
 db=sqlite3.connect(OUT/'corrected.sqlite')
 with db:
  db.executescript('CREATE TABLE units(code TEXT PRIMARY KEY,volume INTEGER,title TEXT,original_body TEXT,corrected_body TEXT,pdf_pages_json TEXT,original_sha256 TEXT,corrected_sha256 TEXT,approved_edits INTEGER); CREATE TABLE appendix(id TEXT PRIMARY KEY,volume INTEGER,kind TEXT,original_json TEXT,corrected_json TEXT,pdf_pages_json TEXT); CREATE TABLE edits(edit_id TEXT PRIMARY KEY,issue_id TEXT,record_json TEXT); CREATE TABLE review_decisions(issue_id TEXT PRIMARY KEY,record_json TEXT); CREATE TABLE approval(id TEXT PRIMARY KEY,record_json TEXT);')
  db.executemany('INSERT INTO units VALUES(?,?,?,?,?,?,?,?,?)',[(u['code'],u['volume'],u['title'],u['original_body'],u['body'],json.dumps(u['pdf_pages']),u['original_body_sha256'],u['body_sha256'],len(u['edits']))for u in units])
  db.executemany('INSERT INTO appendix VALUES(?,?,?,?,?,?)',[(x['id'],x['volume'],x['kind'],json.dumps(x['original'],ensure_ascii=False),json.dumps(x['corrected'],ensure_ascii=False),json.dumps(x['pdf_pages']))for x in rows])
  db.executemany('INSERT INTO edits VALUES(?,?,?)',[(e['edit_id'],e['issue_id'],json.dumps(e,ensure_ascii=False))for e in ledger])
  db.executemany('INSERT INTO review_decisions VALUES(?,?)',[(x['issue_id'],json.dumps(x,ensure_ascii=False))for x in decisions]);db.execute('INSERT INTO approval VALUES(?,?)',(approval['id'],json.dumps(approval,ensure_ascii=False)))
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close()
 # Reopen committed data and compare actual corrected and archived values, not only counts.
 db=sqlite3.connect((OUT/'corrected.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
 for code,original,corrected,edits in db.execute('SELECT code,original_body,corrected_body,approved_edits FROM units'):
  u=bycode[code];assert (original,corrected,edits)==(u['original_body'],u['body'],len(u['edits']))
 for ident,original,corrected in db.execute('SELECT id,original_json,corrected_json FROM appendix'):
  assert json.loads(original)==byid[ident]['original']and json.loads(corrected)==byid[ident]['corrected']
 db.close()
 write(OUT/'read_corrected.py','''import argparse,json,sqlite3
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--query',required=True);p.add_argument('--limit',type=int,default=10);a=p.parse_args()
if not a.query.strip()or not 1<=a.limit<=100:p.error('query required; limit 1..100')
db=sqlite3.connect((Path(__file__).resolve().parent/'corrected.sqlite').as_uri()+'?mode=ro',uri=True);db.row_factory=sqlite3.Row
body=[dict(x)for x in db.execute('SELECT code,volume,title,corrected_body,pdf_pages_json,approved_edits FROM units WHERE instr(corrected_body,?)>0 OR instr(title,?)>0 LIMIT ?',(a.query,a.query,a.limit))]
appendix=[dict(x)for x in db.execute('SELECT id,volume,kind,corrected_json,pdf_pages_json FROM appendix WHERE instr(corrected_json,?)>0 LIMIT ?',(a.query,a.limit))]
print(json.dumps(dict(body=body,appendix=appendix,mode='explicit_corrected_research_lookup',independent_expert_review=False),ensure_ascii=False,indent=2))
''')
 write(OUT/'README.md','''# 通论人工校对版 2026-11-05

用户在本会话自述粗略审核后批准现有提案。正式采纳正文93处、附录5字段，共98处，87组记录。正文302单元，附录895行。正文内容与旧研究快照相同，批准身份改变；附录corrected字段应用5处已有提案。没有对旧快照重复替换。

corrected.sqlite为新建校对版数据库；units.corrected_body及appendix.corrected_json是当前校对文本，原值并列保留。sources.jsonl与appendix.jsonl提供完整来源记录。baseline目录为更正前输入的逐字备份。approval.json保存用户原指令及范围；edit_ledger.json逐处保存原值、新值、理由、卷页和批准编号；issue_decisions.json列144组记录的此次决定。

运行 python -I -X utf8 read_corrected.py --query 雪花莲 可查校对正文与附录。该入口为显式研究查阅，不改变旧RAG默认范围、实验输入或学生库。整单元放行与内容改动批准分开；无唯一改法的正文55项、局部保留1项及书目版次1组仍无可执行修订。不得把“粗略审核采纳提案”写成独立专家逐字审定、全书定本或正确率证明。旧记录和教材PDF不改。
''')
 report=dict(status='passed',date='2026-11-05',body_units=302,appendix_rows=895,body_approved_edits=93,appendix_approved_fields=5,total_edits=98,accepted_issue_groups=87,no_executable_patch_groups=57,body_changed_units=73,body_codepoints=sum(len(u['body'])for u in units),original_inputs=inputs,sqlite_integrity_check='ok',committed_records_reopened_compared=True,original_inputs_unchanged=all(pin(ROOT/x['path'])==x for x in inputs),new_paid_calls=0,independent_expert_reviews=0)
 assert report['original_inputs_unchanged']
 write(OUT/'verification.json',report)
 files=sorted(p for p in OUT.rglob('*')if p.is_file())
 write(OUT/'manifest.json',dict(version='user_corrected_20261105_001',files=[dict(name=p.relative_to(OUT).as_posix(),sha256=sha(p.read_bytes()))for p in files],inputs=inputs,approval_id=approval['id']))
 print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
