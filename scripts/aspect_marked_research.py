"""Run a frozen corpus ZIP and marker ZIP together without changing either archive."""
import hashlib,json,runpy,sys,tempfile,zipfile
from pathlib import Path
sys.dont_write_bytecode=True

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def extract(archive,target):
    target.mkdir()
    with zipfile.ZipFile(archive)as bundle:
        if any(not(target/name).resolve().is_relative_to(target.resolve())for name in bundle.namelist()):raise ValueError('Archive path escapes extraction root')
        bundle.extractall(target)

def main():
    root=Path(__file__).resolve().parent;m=json.loads((root/'manifest.json').read_text('utf8'))
    actual={p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
    if actual!=set(m['files'])|{'manifest.json'}:raise ValueError('Combined package file inventory differs')
    for name,h in m['files'].items():
        path=(root/name).resolve()
        if not path.is_relative_to(root.resolve())or sha(path)!=h:raise ValueError('Changed or outside combined payload')
    if m['independent_semantic_review']or m['natural_corpus_frequency_assessed']:raise ValueError('Unrecorded combined certification')
    if any(arg.split('=')[0]in ['--catalog','--markers']for arg in sys.argv[1:]):raise ValueError('Frozen wrapper does not accept catalog or marker overrides')
    with tempfile.TemporaryDirectory(prefix='aspect-marked-offline-')as temp:
        mainroot=Path(temp)/'main';markerroot=Path(temp)/'markers';extract(root/'main004.zip',mainroot);extract(root/'markers001.zip',markerroot)
        if sha(mainroot/'research_catalog_20261026_004.json')!=m['corpus_catalog_sha256']or sha(markerroot/'manifest.json')!=m['marker_manifest_sha256']:raise ValueError('Embedded collection binding differs')
        previous_argv=sys.argv[:];previous_path=sys.path[:]
        try:
            sys.path[:0]=[str(root),str(mainroot)]
            sys.argv=[str(root/'aspect_corpus_marker_lookup.py'),*previous_argv[1:],'--catalog',str(mainroot/'research_catalog_20261026_004.json'),'--markers',str(markerroot)]
            runpy.run_path(str(root/'aspect_corpus_marker_lookup.py'),run_name='__main__')
        finally:sys.argv=previous_argv;sys.path[:]=previous_path

if __name__=='__main__':main()
