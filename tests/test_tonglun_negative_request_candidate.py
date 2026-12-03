import unittest
from types import SimpleNamespace
import hashlib
from scripts import tonglun_negative_request_candidate as candidate


class NegativeScopeTests(unittest.TestCase):
    def setUp(self):
        sha=lambda x:hashlib.sha256(x.encode()).hexdigest()
        def assess(q,sources):
            blocked='语料库'in q and '频率'in q
            return dict(question_sha256=sha(q),requirement_blocked=blocked,reasons=[],semantic_sufficiency_verified=False)
        self.runtime=SimpleNamespace(sha=sha,assess=assess)

    def test_clear_prohibition_preserves_original_hash_and_exposes_exclusion(self):
        q='解释谓语；请勿提供语料库频率。'
        r=candidate.assess(self.runtime,q,[])
        self.assertFalse(r['requirement_blocked'])
        self.assertTrue(r['original_requirement_blocked'])
        self.assertEqual(r['question_sha256'],self.runtime.sha(q))
        self.assertEqual(r['excluded_negative_clauses'][0]['text'],'请勿提供语料库频率')
        self.assertFalse(r['default_integrated'])

    def test_contrast_and_additional_request_prevent_exclusion(self):
        for q in ['不要提供语料库频率，但给真实统计。','不要提供语料库频率，只需指出实际占比。']:
            r=candidate.assess(self.runtime,q,[])
            self.assertTrue(r['requirement_blocked'])
            self.assertTrue(r['mixed_or_ambiguous_request_kept'])
            self.assertEqual(r['excluded_negative_clauses'],[])

    def test_negative_forgetting_is_not_negative_request_for_measurement(self):
        r=candidate.assess(self.runtime,'不要忘记提供语料库频率。',[])
        self.assertTrue(r['requirement_blocked'])
        self.assertEqual(r['excluded_negative_clauses'],[])

    def test_plain_external_request_is_preserved(self):
        q='请提供2025年语料库频率。'
        r=candidate.assess(self.runtime,q,[])
        self.assertTrue(r['requirement_blocked'])
        self.assertEqual(r['effective_scope_text'],q)

    def test_nonmeasurement_and_invalid_input(self):
        r=candidate.assess(self.runtime,'不要改变原书观点，只解释谓语。',[])
        self.assertEqual(r['excluded_negative_clauses'],[])
        for q in ['',None,'字'*2001]:
            with self.assertRaises(ValueError):candidate.assess(self.runtime,q,[])


if __name__=='__main__':unittest.main()
