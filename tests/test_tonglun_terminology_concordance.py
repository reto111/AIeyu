from types import SimpleNamespace
import unittest
from scripts import tonglun_terminology_concordance as c


class TermMainConcordanceTests(unittest.TestCase):
    def setUp(self):
        original=dict(chinese='术语甲',russian_alternatives=['старый'])
        proposal=dict(chinese='术语甲',russian_alternatives=['новый'])
        self.appendix=[dict(kind='terminology',id='V1-row',original=original,proposal=proposal),
                       dict(kind='terminology',id='V2-row',original=original,proposal=original)]
        self.rows=[dict(code='held',volume=2,source_kind='normalized_visual_preview',
                        original_body='старый',body='новый')]
        self.bundle=dict(rows=self.rows,excluded=[],provenance={})
        self.data=c.build_data(self.bundle,self.appendix)
        def locate(bundle,code,text,version,claim_origin):
            row=next(x for x in bundle['rows']if x['code']==code)
            body=row['body'if version=='snapshot'else'original_body']
            return [dict(start=x)for x in c.offsets(body,text)]
        self.runtime=SimpleNamespace(gate=SimpleNamespace(select=lambda rows,p,e,n:rows if n else[]),locate_quote=locate)

    def test_two_version_axes_do_not_get_conflated(self):
        result=c.summarize(self.data,self.bundle)
        counts={k:v['literal_offsets_counted_per_source_row']for k,v in result.items()}
        self.assertEqual(counts,{'firstpass__original_transcription':2,'firstpass__snapshot':0,
                                 'proposal__original_transcription':1,'proposal__snapshot':1})

    def test_source_rows_retained_even_when_storage_shares_literal_form(self):
        self.assertEqual(len(self.data['terms']),2)
        self.assertEqual(len(self.data['forms']),3)
        self.assertNotEqual(self.data['terms'][0]['row_id'],self.data['terms'][1]['row_id'])

    def test_no_research_flag_returns_before_accessing_inputs(self):
        result=c.lookup(None,None,None,query='术语')
        self.assertEqual(result['status'],'research_appendix_flag_required')
        self.assertEqual(result['rows'],[])

    def test_main_body_gating_and_omitted_row_count_are_preserved(self):
        blocked=c.lookup(self.runtime,self.bundle,self.data,research_appendix=True,query='术语',limit=1)
        self.assertEqual(blocked['matched_term_rows'],2)
        self.assertEqual(blocked['omitted_term_rows'],1)
        self.assertTrue(all(not x['main_units']for x in blocked['rows'][0]['linked_forms']))
        allowed=c.lookup(self.runtime,self.bundle,self.data,research_appendix=True,row_id='V1-row',
                         term_mode='proposal',allow_normalized=True)
        self.assertEqual(allowed['rows'][0]['linked_forms'][1]['main_units'][0]['code'],'held')

    def test_literal_case_yo_and_declared_english_are_not_normalized(self):
        self.assertEqual(c.offsets('всё все всё','всё'),[0,8])
        self.assertEqual(c.offsets('Всё','всё'),[])
        self.assertEqual(c.offsets('все','всё'),[])
        desc=c.descriptors(dict(chinese='一般持续结果动词',russian_alternatives=['accomplishments'],
                                original_correspondence_language='English'))
        self.assertEqual(desc[1]['declared_language'],'English')


if __name__=='__main__':unittest.main()
