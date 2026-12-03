"""Extract and exercise the quote-enabled research package outside the workspace."""
import argparse,hashlib,json,subprocess,sys,tempfile,zipfile
from pathlib import Path

RUNNER=r'''
import contextlib,hashlib,io,json,os,runpy,sys
from pathlib import Path
from urllib.parse import parse_qs,unquote,urlsplit
from urllib.request import url2pathname
root=Path(sys.argv[1]).resolve();forbidden=Path(sys.argv[2]).resolve();sql=[]
def guard(event,args):
    if event.startswith('socket.')or event=='urllib.Request':raise RuntimeError('Network forbidden by audit hook')
    if event in {'open','sqlite3.connect'}and args and isinstance(args[0],(str,bytes)):
        value=os.fsdecode(args[0])
        if event=='sqlite3.connect':
            assert value.startswith('file:'),'Only read-only package SQLite allowed'
            uri=urlsplit(value);assert parse_qs(uri.query).get('mode')==['ro'];target=Path(url2pathname(unquote(uri.path))).resolve();assert target.is_relative_to(root);sql.append(str(target))
        else:
            target=Path(value).resolve()
        if target==forbidden or target.is_relative_to(forbidden):raise RuntimeError('Original workspace forbidden by audit hook')
sys.addaudithook(guard);sys.path.insert(0,str(root/'scripts'))
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=read(root/'manifest.json')
for rel,pin in manifest['files'].items():assert sha(root/rel)==pin['sha256']
from aspect_current_quote_locations import Locator
from verify_aspect_quote_source_replay import verify
from locate_aspect_research_quote import locate
expected=read(root/'all_source_replay_expected.json');actual=verify();assert actual==expected
sources=read(root/'quoted_sources.json');locator=Locator();rows=[json.loads(s)for s in(root/'locations.jsonl').read_text('utf8').splitlines()];assert len(rows)==50
for r in rows:
    t=r['trace'];source=dict(source_id=t['source_id'],**sources[t['code']]);actual_trace=locator.trace(source,t['quote']);assert actual_trace==t,dict(claim=r['claim_id'],different_keys=[k for k in set(actual_trace)|set(t)if actual_trace.get(k)!=t.get(k)])
sample=next(r['trace']for r in rows if r['trace']['origin']=='current_research_derivation')
looked=locate(sample['code'],sample['quote'],True);assert looked['origin']=='current_research_derivation'and looked['current_body_occurrences']==sample['current_body_occurrences']
try:locate(sample['code'],sample['quote'],False)
except ValueError:pass
else:raise AssertionError('Default lookup exposed candidate')
held=expected['held_checks'][0]['code']
try:locate(held,'不应加载隔离研究正文',True)
except ValueError:pass
else:raise AssertionError('Held source exposed')
oldargv=sys.argv[:];stdout=io.StringIO()
with contextlib.redirect_stdout(stdout):
    sys.argv=['locate_aspect_research_quote.py','--code',sample['code'],'--include-candidates','--quote',sample['quote']]
    runpy.run_path(str(root/'scripts/locate_aspect_research_quote.py'),run_name='__main__')
sys.argv=oldargv;assert json.loads(stdout.getvalue())==looked
probe=root/'data/processed/aspect_reference/current_theory_rag_profile_20261030_001.json';before=probe.read_bytes();probe.write_bytes(before+b' ')
assert sha(probe)!=manifest['files'][probe.relative_to(root).as_posix()]['sha256']
# Whitespace changes are a package byte-pin concern, not altered source semantics.
Locator();bad=json.loads(before);bad['inputs']['candidate_database']['sha256']='0'*64;probe.write_text(json.dumps(bad),'utf8')
try:Locator()
except ValueError:pass
else:raise AssertionError('Tampered profile accepted')
probe.write_bytes(before)
for rel,pin in manifest['files'].items():assert sha(root/rel)==pin['sha256']
print(json.dumps(dict(passed=True,all_93_source_replays_match=True,all_50_quote_traces_match=True,quoted_source_units=len(sources),default_candidate_rejected=True,held_source_rejected=True,lookup_cli_executed=True,changed_source_pin_rejected=True,profile_whitespace_change_detected_by_package_byte_pin=True,whitespace_alone_not_a_source_semantic_error=True,package_bytes_restored_and_unchanged=True,sqlite_connections=len(sql),sqlite_only_package_read_only=True,original_project_and_network_forbidden_by_python_audit=True,not_os_sandbox=True,new_model_calls=0,independent_expert_results=0)))
'''

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--archive',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args();assert not a.output.exists()
    with tempfile.TemporaryDirectory(prefix='aspect_quote_portable_')as td:
        root=Path(td)/'package';root.mkdir()
        with zipfile.ZipFile(a.archive)as z:
            for name in z.namelist():assert not Path(name).is_absolute()and'..'not in Path(name).parts
            z.extractall(root)
            members=z.namelist()
        result=subprocess.run([sys.executable,'-I','-B','-c',RUNNER,str(root),str(Path.cwd())],cwd=tempfile.gettempdir(),capture_output=True,text=True,encoding='utf8')
        if result.returncode:raise RuntimeError(result.stderr or result.stdout)
        data=json.loads(result.stdout);assert data['passed'];data.update(zip_path=a.archive.as_posix(),zip_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),zip_bytes=a.archive.stat().st_size,zip_files=len(members),isolated_python=True,working_directory_outside_project=True)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8');print(json.dumps(data,ensure_ascii=False))

if __name__=='__main__':main()
