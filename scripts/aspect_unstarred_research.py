"""Run frozen judgment002 with the exact-fragment overlay in temporary storage."""
import hashlib,json,runpy,sys,tempfile,zipfile
from pathlib import Path
sys.dont_write_bytecode=True
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    root=Path(__file__).resolve().parent;m=json.loads((root/'manifest.json').read_text('utf8'))
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    if actual!=set(m['files'])|{'manifest.json'}:raise ValueError('Fragment wrapper file inventory differs')
    for name,h in m['files'].items():
        p=(root/name).resolve()
        if not p.is_relative_to(root.resolve())or sha(p)!=h:raise ValueError('Changed or outside fragment wrapper payload')
    if m['independent_expert_reviews']!=0 or m['natural_frequency_assessed']:raise ValueError('Unsupported wrapper certification')
    if any(a.split('=')[0]in ['--parent','--fragments']for a in sys.argv[1:]):raise ValueError('Frozen wrapper rejects parent or fragment overrides')
    with tempfile.TemporaryDirectory(prefix='aspect-unstarred-offline-')as temp:
        parent=Path(temp)/'judgments';parent.mkdir()
        with zipfile.ZipFile(root/'judgments002.zip')as archive:
            if any(not(parent/n).resolve().is_relative_to(parent.resolve())for n in archive.namelist()):raise ValueError('Archive extraction path escapes root')
            archive.extractall(parent)
        if sha(parent/'manifest.json')!=m['parent_manifest_sha256']:raise ValueError('Embedded judgment edition differs')
        previous_path=sys.path[:];previous_argv=sys.argv[:]
        try:
            sys.path[:0]=[str(root),str(parent)];sys.argv=[str(root/'aspect_fragment_scope_lookup.py'),*previous_argv[1:],'--parent',str(parent),'--fragments',str(root/'fragments.json')];runpy.run_path(sys.argv[0],run_name='__main__')
        finally:sys.path[:]=previous_path;sys.argv=previous_argv
if __name__=='__main__':main()
