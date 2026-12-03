"""Routing and layer separation checks; not semantic acceptance tests."""
from types import SimpleNamespace
import unittest
from scripts import tonglun_title_bigram_candidate as candidate


class ExplodingBody:
    def __str__(self):
        raise AssertionError('Title fallback read body content')


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(code=f'base{i:02}', volume=1, title=f'普通教材{i}',
                          source_kind='baseline_ready', body=ExplodingBody()) for i in range(19)]
        self.rows.append(dict(code='held', volume=2, title='边际音节',
                              source_kind='normalized_visual_preview', body=ExplodingBody()))
        self.bundle = dict(rows=self.rows, excluded=[], provenance={}, forms={})
        self.hits = [dict(code='untouched', score=2.125)]
        self.calls = []
        def original(bundle, question, **kwargs):
            self.calls.append(kwargs)
            return self.hits, ['KNOWN']
        self.runtime = SimpleNamespace(
            lexical=SimpleNamespace(extract_terms=lambda q, f: ['KNOWN'] if q.startswith('KNOWN') else []),
            search=original,
            gate=SimpleNamespace(select=lambda rows, p, e, n: [x for x in rows if x['source_kind']=='baseline_ready' or n]))

    def test_nonempty_terms_delegate_without_altering_hitlists_or_switches(self):
        result = candidate.search(self.runtime, self.bundle, 'KNOWN question', allow_normalized=True, limit=3)
        self.assertIs(result['hits'], self.hits)
        self.assertEqual(self.calls, [dict(allow_editorial=False, allow_normalized=True, limit=3)])

    def test_title_fallback_respects_gate_and_never_reads_body(self):
        self.assertEqual(candidate.search(self.runtime, self.bundle, '边际音节研究')['hits'], [])
        result = candidate.search(self.runtime, self.bundle, '边际音节研究', allow_normalized=True)
        self.assertEqual([x['code']for x in result['hits']], ['held'])
        self.assertFalse(self.calls)

    def test_metadata_only_excluded_title_cannot_be_returned(self):
        self.bundle['excluded'] = [dict(code='excluded', title='界外密语')]
        result = candidate.search(self.runtime, self.bundle, '界外密语', allow_normalized=True)
        self.assertEqual(result['hits'], [])

    def test_punctuation_does_not_join_and_one_shared_gram_is_insufficient(self):
        self.assertEqual(candidate.search(self.runtime, self.bundle, '边，际音', allow_normalized=True)['hits'], [])
        self.assertEqual(candidate.search(self.runtime, self.bundle, '音节', allow_normalized=True)['hits'], [])

    def test_catalog_order_does_not_change_fallback(self):
        before = candidate.search(self.runtime, self.bundle, '边际音节', allow_normalized=True)
        self.bundle['rows'] = list(reversed(self.rows))
        self.assertEqual(before, candidate.search(self.runtime, self.bundle, '边际音节', allow_normalized=True))

    def test_invalid_options_are_rejected_before_search(self):
        with self.assertRaises(ValueError):candidate.search(self.runtime, self.bundle, '', allow_normalized=True)
        with self.assertRaises(ValueError):candidate.search(self.runtime, self.bundle, 'KNOWN', allow_normalized=1)
        self.assertFalse(self.calls)


if __name__ == '__main__':
    unittest.main()
