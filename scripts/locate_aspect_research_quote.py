"""Locate a quote in an explicitly requested current theory source, without generation."""
import argparse,json
from pathlib import Path
from aspect_current_quote_locations import Locator,current

def locate(code,quote,include_candidates=False):
    packet=current.prepare(dict(question='定位已明确指定研究单元中的引句',evidence_goal='book_reference',code=code,include_candidates=include_candidates,limit=1,max_context_chars=100000))
    if not packet['sources']:raise ValueError('Source excluded or unavailable in requested visibility')
    return Locator().trace(packet['sources'][0],quote)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--code',required=True);p.add_argument('--quote',required=True);p.add_argument('--include-candidates',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args()
    try:
        result=locate(a.code,a.quote,a.include_candidates);text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if a.output:
            with a.output.open('x',encoding='utf8')as f:f.write(text)
        else:print(text)
    except(ValueError,KeyError,OSError)as e:p.exit(2,f'Quote lookup rejected: {e}\n')
