import json
from pathlib import Path
import shutil
import tempfile
import unittest
from scripts import tonglun_page_window_candidate as c

BUNDLE=Path('data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001')

class WindowQuoteBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rt,cls.bundle=c.load_runtime(BUNDLE)
        cls.packet=c.prepare(cls.rt,cls.bundle,'动词的体',allow_editorial=True,allow_normalized=True)

    def test_derived_quote_is_not_promoted_to_original_transcription(self):
        s=next(s for s in self.packet['sources']if s['mapping']['contains_editorial_replacement'])
        run=next(x for x in s['mapping']['segments']if x['kind']=='editorial_replacement_span')
        a,b=run['snapshot_start'],run['snapshot_end'];quote=s['body'][a-s['snapshot_start']:b-s['snapshot_start']]
        locations=c.locate_quote(self.rt,self.bundle,self.packet,s['source_id'],quote,'original_transcription')
        derived=[x for x in locations if x['start']==a and x['end']==b]
        self.assertTrue(derived)
        self.assertTrue(all(x['contains_editorial_replacement']and not x['claim_accepted']for x in derived))
        same=c.locate_quote(self.rt,self.bundle,self.packet,s['source_id'],quote,'snapshot_text')
        self.assertTrue(any(x['start']==a and x['claim_accepted']for x in same))

    def test_quote_elsewhere_in_same_unit_is_not_supplied_evidence(self):
        s=next(s for s in self.packet['sources']if not s['ends_at_unit_boundary'])
        row=next(x for x in self.bundle['rows']if x['code']==s['code'])
        outside=next(row['body'][i:i+20]for i in range(s['snapshot_end'],len(row['body'])-20)if row['body'][i:i+20]not in s['body'])
        self.assertIn(outside,row['body'])
        with self.assertRaisesRegex(ValueError,'not inside supplied window'):c.locate_quote(self.rt,self.bundle,self.packet,s['source_id'],outside)
        expected=[x for x in self.rt.locate_quote(self.bundle,s['code'],'动词')if s['snapshot_start']<=x['start']and x['end']<=s['snapshot_end']]
        actual=c.locate_quote(self.rt,self.bundle,self.packet,s['source_id'],'动词')
        self.assertGreater(len(actual),1)
        self.assertEqual([(x['start'],x['end'])for x in expected],[(x['start'],x['end'])for x in actual])

    def test_changed_runtime_is_rejected_before_import(self):
        parent=Path('tmp').resolve()
        with tempfile.TemporaryDirectory(prefix='tonglun_window_dependency_test_',dir=parent)as tmp:
            dest=Path(tmp).resolve();self.assertTrue(dest.is_relative_to(parent))
            for p in BUNDLE.iterdir():
                if p.is_file():shutil.copyfile(p,dest/p.name)
            (dest/'rag302.py').write_text('raise RuntimeError("must_not_execute")',encoding='utf8')
            with self.assertRaisesRegex(ValueError,'Changed dependency: rag302.py'):c.load_runtime(dest)

if __name__=='__main__':unittest.main()
