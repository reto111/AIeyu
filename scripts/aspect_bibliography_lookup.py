"""Read-only lookup of textbook backmatter, separate from theoretical evidence."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import sqlite3

WORK = Path(__file__).resolve().parents[1] / 'data/processed/aspect_reference'
DEFAULT = WORK / 'bibliography_query_profile_20261030_001.json'
WARNING = ('原书著录查询：158条参考文献与23条主要出处分别计数，不代表181部已读原著；'
           '目录建议独立列出，不回填原书，不认证例句出处、理论主张或自然语料频率。')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text('utf8'))


def load(profile=DEFAULT):
    profile = Path(profile).resolve()
    base = profile.parent
    spec = read(profile)
    require(spec['schema'] == 'aspect_bibliography_query_v1', 'Wrong profile schema')
    require(set(spec['inputs']) == {'references', 'example_sources', 'catalog_sidecar', 'database'},
            'Input inventory differs')
    paths = {}
    for key, pin in spec['inputs'].items():
        path = (base / pin['path']).resolve()
        require(path.is_relative_to(base), 'Input path escapes profile directory')
        require(sha(path) == pin['sha256'], 'Input hash differs: ' + key)
        paths[key] = path
    refs = read(paths['references'])
    examples = read(paths['example_sources'])
    sidecar = read(paths['catalog_sidecar'])
    require(refs['schema'] == 'book_listed_bibliography_v1' and len(refs['entries']) == 158,
            'Reference inventory differs')
    require(examples['schema'] == 'book_major_example_source_catalog_v1' and len(examples['entries']) == 23,
            'Example-source inventory differs')
    require(sidecar['source_index_sha256'] == sha(paths['references']), 'Sidecar parent differs')
    require(sidecar['schema'] == 'bibliography_catalog_sidecar_v1' and len(sidecar['records']) == 1,
            'Sidecar inventory differs')
    sc = sidecar['records'][0]
    require(sc['entry_id'] == 'AS-REF-061' and sc['catalog_year'] == '1996', 'Catalog suggestion differs')
    require(sc['original_book_body_read'] is False and sc['semantic_claim_support_assessed'] is False
            and sidecar['literal_index_modified'] is False, 'Catalog boundary differs')
    rows = []
    # A single read transaction binds every literal slice to the frozen source unit.
    con = sqlite3.connect(paths['database'].as_uri() + '?mode=ro', uri=True)
    try:
        con.execute('BEGIN')
        for kind, catalog, text_key, hash_key, unit, expected_pages, prefix in [
            ('references', refs, 'entry_as_transcribed', 'entry_sha256', 'aspect.bibliography',
             list(range(468,479)), 'AS-REF-'),
            ('example_sources', examples, 'entry_verbatim', 'entry_verbatim_sha256', 'aspect.example_sources',
             [479,480], 'AS-ESRC-')]:
            body, state = con.execute('SELECT body,status FROM chunks WHERE code=?', (unit,)).fetchone()
            require(state == 'unresolved', 'Backmatter isolation changed')
            previous = 0
            for seq, r in enumerate(catalog['entries'],1):
                require(r['entry_id'] == f'{prefix}{seq:03}' and r['source_unit'] == unit,
                        'Entry identity differs')
                text = r[text_key]
                a,b = r['source_start'],r['source_end']
                require(previous <= a < b <= len(body) and body[a:b] == text, 'Literal slice differs')
                require(digest(text) == r[hash_key] and digest(body) == r['source_unit_body_sha256'],
                        'Literal digest differs')
                require(r['source_unit_status'] == 'unresolved' and r['source_state_upgrade'] is False,
                        'Entry isolation changed')
                pp = r['source_pdf_pages']
                require(pp and pp == sorted(set(pp)) and all(p in expected_pages for p in pp),
                        'Page range differs')
                require(r['source_printed_pages'] == [str(p-20) for p in pp], 'Printed pages differ')
                years = sorted(set(re.findall(r'(?<!\d)(?:18|19|20)\d{2}(?!\d)', text)))
                if kind == 'references':
                    require(years == r['unique_year_texts'], 'Literal year index differs')
                else:
                    require(str(r['publication_year_as_printed']) in years, 'Printed year differs')
                supplement = sc if r['entry_id'] == sc['entry_id'] else None
                if supplement:
                    require(supplement['original_entry'] == r, 'Sidecar original differs')
                rows.append(dict(entry_id=r['entry_id'],catalog_kind=kind,literal_text=text,
                                 source_unit=unit,source_unit_status=state,source_start=a,source_end=b,
                                 literal_sha256=r[hash_key],source_pdf_pages=pp,
                                 source_printed_pages=r['source_printed_pages'],year_texts=years,
                                 year_filter_is_literal_not_catalog_year=True,catalog_suggestion=supplement,
                                 original_body_read_certified_by_this_query=False,
                                 exact_example_work_link_certified_by_this_query=False,
                                 semantic_support_certified_by_this_query=False))
                previous = b
    finally:
        con.close()
    require(len({r['entry_id'] for r in rows}) == 181, 'Duplicate entry identifiers')
    return rows


def main():
    parser = argparse.ArgumentParser(description=WARNING)
    parser.add_argument('--profile', type=Path, default=DEFAULT)
    commands = parser.add_subparsers(dest='command',required=True)
    commands.add_parser('stats')
    show = commands.add_parser('show'); show.add_argument('--id',required=True)
    search = commands.add_parser('search')
    search.add_argument('--term',action='append',required=True)
    search.add_argument('--catalog',choices=['references','example_sources','all'],default='all')
    search.add_argument('--year',help='只匹配原书条目中的四位年份字串')
    search.add_argument('--limit',type=int,default=20)
    args = parser.parse_args()
    try:
        rows = load(args.profile)
        out = dict(warning=WARNING)
        if args.command == 'stats':
            out.update(catalog_entries=dict(collections.Counter(r['catalog_kind'] for r in rows)),
                       entries_with_catalog_suggestion=sum(r['catalog_suggestion'] is not None for r in rows),
                       original_body_pages_read_by_query=0,source_state_upgrades=0)
        elif args.command == 'show':
            matches = [r for r in rows if r['entry_id'] == args.id]
            require(bool(matches), 'Unknown bibliography entry ID')
            out['entry'] = matches[0]
        else:
            require(1 <= args.limit <= 181, 'Limit must be between 1 and 181')
            require(all(t.strip() for t in args.term), 'Search terms must be nonblank')
            require(args.year is None or re.fullmatch(r'(?:18|19|20)\d{2}',args.year),
                    'Year must be a four-digit literal')
            terms = [t.casefold() for t in args.term]
            matches = [r for r in rows if (args.catalog == 'all' or r['catalog_kind'] == args.catalog)
                       and (args.year is None or args.year in r['year_texts'])
                       and all(t in r['literal_text'].casefold() for t in terms)]
            out.update(search_scope='literal_entry_only; suggestions_not_searched',
                       match_count=len(matches),returned_count=min(len(matches),args.limit),
                       entries=matches[:args.limit])
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,sqlite3.Error) as exc:
        parser.exit(2,'Bibliography lookup rejected: '+str(exc)+'\n')


if __name__ == '__main__':
    main()
