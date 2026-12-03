"""Frozen-prompt alignment tests; no actual requests or responses."""
import unittest
from types import SimpleNamespace
from scripts import audit_tonglun_fidelity_pilot_v2 as audit


class PromptLimitsTests(unittest.TestCase):
    def setUp(self):
        self.runtime=SimpleNamespace(locate_quote=lambda *a,**k:[dict(claim_accepted=True)])
        self.packet=dict(sources=[dict(source_id='T1',code='example')])

    def inspect(self,claims):
        return audit.inspect_answer(self.runtime,{},self.packet,dict(status='answered',claims=claims),arm='rag')

    def test_long_literal_quote_not_rejected_by_unrequested_upper_limit(self):
        result=self.inspect([dict(text_zh='长引句',citations=[dict(source_id='T1',quote='字'*1001)])])
        self.assertTrue(result['schema_valid'])
        self.assertEqual(result['claims'][0]['citations'][0]['errors'],[])
        self.assertIsNone(result['semantic_accuracy'])

    def test_more_than_ten_citations_has_no_invented_schema_limit(self):
        result=self.inspect([dict(text_zh='同一主张',citations=[dict(source_id='T1',quote='至少六个字引句')for _ in range(11)])])
        self.assertTrue(result['schema_valid'])
        self.assertEqual(len(result['claims'][0]['citations']),11)

    def test_frozen_minimum_six_nonwhitespace_characters_still_applies(self):
        result=self.inspect([dict(text_zh='短引句',citations=[dict(source_id='T1',quote='一 二 三 四 五')])])
        self.assertIn('quote_length_or_type_invalid',result['claims'][0]['citations'][0]['errors'])

    def test_frozen_four_claim_maximum_still_applies(self):
        result=self.inspect([dict(text_zh='一项主张',citations=[])for _ in range(5)])
        self.assertFalse(result['schema_valid'])


if __name__=='__main__':unittest.main()
