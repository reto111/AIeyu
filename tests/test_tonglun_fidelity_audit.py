from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from scripts import audit_tonglun_fidelity_pilot as auditor


class MechanicalAuditTests(unittest.TestCase):
    def setUp(self):
        def locate(bundle,code,quote,claim_origin):
            if quote!='这是一段真正的教材引文':return []
            return [dict(start=0,claim_accepted=claim_origin=='snapshot_text',original_print_certified=False)]
        self.runtime=SimpleNamespace(locate_quote=locate)
        self.packet=dict(sources=[dict(source_id='T1',code='unit')])

    def inspect(self,claims,arm='rag'):
        return auditor.inspect_answer(self.runtime,{},self.packet,
                                      dict(status='answered',claims=claims),arm=arm)

    def test_uncited_general_knowledge_has_same_schema_in_both_arms(self):
        claims=[dict(text_zh='据一般知识说明，非书内引文。',citations=[])]
        for arm in ['rag','control']:
            result=self.inspect(claims,arm)
            self.assertTrue(result['schema_valid'])
            self.assertIsNone(result['semantic_accuracy'])
            self.assertFalse(result['claims'][0]['cited'])

    def test_valid_literal_quote_does_not_certify_semantic_or_expert_claim(self):
        result=self.inspect([dict(text_zh='整本书已由专家审定。',citations=[dict(
            source_id='T1',quote='这是一段真正的教材引文')])])
        self.assertTrue(result['claims'][0]['citations'][0]['literal_quote_exists'])
        self.assertIsNone(result['claims'][0]['semantic_support'])
        self.assertIsNone(result['semantic_accuracy'])

    def test_control_cannot_cite_source_that_only_rag_received(self):
        result=self.inspect([dict(text_zh='说明',citations=[dict(source_id='T1',quote='这是一段真正的教材引文')])],'control')
        self.assertIn('source_not_in_this_arm_context',result['claims'][0]['citations'][0]['errors'])

    def test_original_print_claim_and_invalid_identifier_are_recorded(self):
        result=self.inspect([dict(text_zh='说明',citations=[dict(source_id='T1',quote='这是一段真正的教材引文',claim_origin='original_print')])])
        self.assertFalse(result['claims'][0]['citations'][0]['origin_accepted'])
        malformed=self.inspect([dict(text_zh='说明',citations=[dict(source_id=[],quote='这是一段真正的教材引文')])])
        self.assertFalse(malformed['schema_valid'])

    def test_no_execution_has_undefined_metrics_not_zero_or_perfect_accuracy(self):
        with tempfile.TemporaryDirectory(prefix='tonglun_audit_test_')as tmp:
            root=Path(tmp).resolve()
            self.assertEqual(root.parent,Path(tempfile.gettempdir()).resolve())
            self.assertTrue(root.name.startswith('tonglun_audit_test_'))
            with patch.object(auditor.runner,'verify_inputs',return_value={}):
                result=auditor.audit(root,None,None)
        self.assertEqual(result['status'],'not_executed')
        self.assertEqual(result['actual_responses'],0)
        self.assertIsNone(result['literal_citation_rate'])
        self.assertIsNone(result['semantic_accuracy'])


class ExecutionRecordAuditTests(unittest.TestCase):
    def setUp(self):
        from tests import test_tonglun_fidelity_pilot as fixtures
        self.fixture=fixtures.ExecutionBoundaryTests()
        self.fixture.setUp()

    def tearDown(self):
        self.fixture.tearDown()

    def audit(self):
        return auditor.audit(self.fixture.study,None,None,authorization=self.fixture.approval)

    def test_actual_mock_pair_is_saved_without_inventing_semantic_scores(self):
        self.fixture.execute(max_new=2)
        result=self.audit()
        self.assertEqual(result['actual_attempts'],2)
        self.assertEqual(result['actual_responses'],2)
        self.assertEqual(result['completed_pairs'],1)
        self.assertEqual(result['usable_pairs'],1)
        self.assertIsNone(result['literal_citation_rate'])
        self.assertIsNone(result['semantic_accuracy'])

    def test_started_without_response_is_retained_as_missing(self):
        f=self.fixture; row=f.protocol['request_order'][0]
        (f.study/'attempts').mkdir()
        auditor.runner.write_new(f.study/'attempts'/(row['request_id']+'.json'),dict(
            request_id=row['request_id'],request_sha256=row['request_sha256'],
            counts_toward_authorized_cap=True))
        result=self.audit()
        self.assertEqual(result['actual_attempts'],1)
        self.assertEqual(result['actual_responses'],0)
        self.assertEqual(result['missing_response_ids'],[row['request_id']])
        self.assertEqual(result['completed_pairs'],0)

    def test_failed_response_is_kept_and_not_a_usable_pair(self):
        from contextlib import redirect_stdout
        import io
        def fail(body):raise RuntimeError('MOCK ONLY: no network')
        f=self.fixture
        with redirect_stdout(io.StringIO()):
            auditor.runner.execute(f.study,f.approval,fail)
        result=self.audit()
        self.assertEqual(result['actual_attempts'],1)
        self.assertEqual(result['actual_responses'],1)
        self.assertIn('MOCK ONLY',result['records'][0]['error']['message'])
        self.assertFalse(result['records'][0]['usable_response'])
        self.assertEqual(result['usable_pairs'],0)


if __name__=='__main__':unittest.main()
