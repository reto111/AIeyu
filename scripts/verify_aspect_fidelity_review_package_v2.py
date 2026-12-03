"""Portable driver for original pilot evidence plus complete assistant atomic reading."""
import argparse,importlib.util,json
from pathlib import Path
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify(root):
    root=root.resolve();base=module(root/'verify_base.py','pilot_base');atoms=module(root/'verify_atoms.py','pilot_atoms')
    result=base.verify(root);result['atomic_reading']=atoms.verify(root/'execution');result['current_reading']='atomic_reading002';result['independent_expert_results']=0;result['assistant_reading_complete_for_proposed_partition']=True;return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);a=p.parse_args();print(json.dumps(verify(a.root),ensure_ascii=False,indent=2))
