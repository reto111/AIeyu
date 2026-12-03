import copy
import json
from pathlib import Path
import unittest
from scripts import tonglun_page_window_candidate as c

BUNDLE=Path('data/processed/tonglun_reference/research_exports/traceable302_local_20261101_001')

class PageWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime,cls.bundle=c.load_runtime(BUNDLE)

    def test_all_original_page_parts_project_without_gaps(self):
        count=0
        for row in self.bundle['rows']:
            pages=c.project_pages(self.bundle,row)
            self.assertEqual(len(pages),len(row['pdf_pages']))
            for page in pages:
                self.assertEqual(page['body'],row['body'][page['snapshot_start']:page['snapshot_end']])
                self.assertGreater(len(page['body']),0)
            mapped=c.map_interval(self.bundle,row['code'],0,len(row['body']))
            self.assertEqual([p['pdf_page']for p in mapped['source_pages']],row['pdf_pages'])
            self.assertFalse(mapped['original_print_certified'])
            count+=len(pages)
        self.assertEqual(count,933)

    def test_all_editorial_runs_keep_original_support_and_derived_identity(self):
        edits=0
        for row in self.bundle['rows']:
            for run in self.bundle['ranges'][row['code']]['runs']:
                if run['kind']!='editorial_replacement_span':continue
                mapped=c.map_interval(self.bundle,row['code'],run['candidate_start'],run['candidate_end'])
                self.assertTrue(mapped['contains_editorial_replacement'])
                self.assertEqual(len(mapped['segments']),1)
                segment=mapped['segments'][0]
                self.assertEqual((segment['original_start'],segment['original_end']),(run['original_start'],run['original_end']))
                self.assertTrue(segment['source_parts'])
                edits+=1
        self.assertEqual(edits,93)

    def test_cross_page_replacement_is_whole_and_window_merge_never_duplicates(self):
        row=dict(code='synthetic',body='abcXYZfgh')
        mapping=dict(parts=[dict(pdf_page=1,printed_page='1',body_start=0,body_end=4),dict(pdf_page=2,printed_page='2',body_start=4,body_end=8)],runs=[dict(kind='original_transcription_span',original_start=0,original_end=3,candidate_start=0,candidate_end=3),dict(kind='editorial_replacement_span',original_start=3,original_end=5,candidate_start=3,candidate_end=6),dict(kind='original_transcription_span',original_start=5,original_end=8,candidate_start=6,candidate_end=9)])
        bundle=dict(ranges={'synthetic':mapping})
        pages=c.project_pages(bundle,row)
        self.assertEqual([(p['snapshot_start'],p['snapshot_end'])for p in pages],[(0,6),(3,9)])
        merged=row['body'][min(p['snapshot_start']for p in pages):max(p['snapshot_end']for p in pages)]
        self.assertEqual(merged,'abcXYZfgh')
        self.assertNotEqual(merged,''.join(p['body']for p in pages))

    def test_default_layer_gate_and_empty_terms_are_preserved(self):
        p=c.prepare(self.runtime,self.bundle,'按本书，俄罗斯标准语的口头与书面形式为什么不能与功能语体简单等同？')
        self.assertEqual(p['sources'],[])
        self.assertEqual(p['status'],'no_evidence')
        p=c.prepare(self.runtime,self.bundle,'名词的格和数怎样表示？')
        self.assertTrue(p['sources'])
        self.assertTrue(all(s['source_kind']=='baseline_ready'for s in p['sources']))
        self.assertTrue(all(s['independent_review_completed']is None and not s['independent_review_field_present']for s in p['sources']))
        self.assertIsNone(p['prompt_package'])

    def test_packet_replay_rejects_changed_source_offsets_layer_and_prompt(self):
        p=c.prepare(self.runtime,self.bundle,'名词的格和数怎样表示？',allow_editorial=True,allow_normalized=True)
        self.assertEqual(c.validate_packet(self.runtime,self.bundle,p)['status'],'packet_replayed')
        for mutate in [lambda x:x['sources'][0].update(snapshot_start=999),lambda x:x['sources'][0].update(body='modified'),lambda x:x['options'].update(allow_editorial=False),lambda x:x.update(prompt_package={})]:
            q=copy.deepcopy(p);mutate(q)
            with self.assertRaises(ValueError):c.validate_packet(self.runtime,self.bundle,q)

    def test_window_quotes_retain_original_print_rejection(self):
        p=c.prepare(self.runtime,self.bundle,'名词的格和数怎样表示？')
        s=p['sources'][0];quote=s['body'][:12]
        locations=c.locate_quote(self.runtime,self.bundle,p,s['source_id'],quote,'original_print')
        self.assertTrue(locations)
        self.assertTrue(all(not x['claim_accepted']and not x['original_print_certified']for x in locations))
        with self.assertRaises(ValueError):c.locate_quote(self.runtime,self.bundle,p,s['source_id'],'NOT_IN_WINDOW_123')
        with self.assertRaises(ValueError):c.locate_quote(self.runtime,self.bundle,p,'W99',quote)

    def test_budget_and_unsupported_measurements_are_preserved(self):
        p=c.prepare(self.runtime,self.bundle,'名词的格和数怎样表示？',max_context_chars=1)
        self.assertEqual(p['status'],'context_over_budget')
        self.assertEqual(p['sources'],[])
        self.assertTrue(p['omitted_windows'])
        p=c.prepare(self.runtime,self.bundle,'请给出俄语名词在近十年真实语料库出现多少次。')
        self.assertEqual(p['status'],'evidence_requirement_unsupported')
        with self.assertRaises(ValueError):c.prepare(self.runtime,self.bundle,'名词',max_context_chars=True)
        with self.assertRaises(ValueError):c.prepare(self.runtime,self.bundle,'名词',allow_editorial='yes')
        with self.assertRaises(ValueError):c.map_interval(self.bundle,self.bundle['rows'][0]['code'],-1,4)

if __name__=='__main__':unittest.main()
