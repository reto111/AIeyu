"""No-network transport tests; no real generation records are written."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts import run_tonglun_fidelity_pilot as runner


class ExecutionBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='tonglun_api_test_')
        root = Path(self.temp.name).resolve()
        self.assertEqual(root.parent, Path(tempfile.gettempdir()).resolve())
        self.assertTrue(root.name.startswith('tonglun_api_test_'))
        self.study = root / 'study'
        shutil.copytree(runner.DEFAULT_STUDY, self.study)
        self.protocol = runner.verify_inputs(self.study)
        self.approval = dict(confirmed_by_user=True, maximum_attempts=20,
                             provider_base_url=runner.PROVIDER,
                             model=self.protocol['config']['model'],
                             allow_textbook_excerpt_transmission=True,
                             freeze_manifest_sha256=runner.digest(self.study/'freeze_manifest.json'),
                             user_authorization_text='TEST FIXTURE ONLY: not real user authorization')
        self.calls = []

    def tearDown(self):
        self.temp.cleanup()

    def send(self, body):
        self.calls.append(body)
        return {'choices': [{'finish_reason': 'stop', 'message': {
            'content': '{"status":"insufficient_evidence","message_zh":"transport test fixture"}'}}]}

    def execute(self, approval=None, **kwargs):
        with redirect_stdout(io.StringIO()):
            return runner.execute(self.study, self.approval if approval is None else approval,
                                  self.send, **kwargs)

    def test_missing_authorization_prevents_any_attempt_or_send(self):
        with self.assertRaises(PermissionError):
            runner.execute(self.study, None, self.send)
        self.assertFalse(self.calls)
        self.assertFalse((self.study/'attempts').exists())

    def test_budget_and_excerpt_scope_are_both_required(self):
        for field, value in [('maximum_attempts', 21), ('allow_textbook_excerpt_transmission', False)]:
            approval = dict(self.approval); approval[field] = value
            with self.assertRaises(PermissionError): self.execute(approval)
        self.assertFalse(self.calls)

    def test_changed_request_is_rejected_before_sending(self):
        request = self.study/self.protocol['request_order'][0]['request_file']
        request.write_bytes(request.read_bytes()+b' ')
        with self.assertRaises(ValueError): self.execute(max_new=1)
        self.assertFalse(self.calls)

    def test_resume_uses_next_request_without_resending_consumed_one(self):
        first = self.execute(max_new=1)
        second = self.execute(max_new=1)
        self.assertEqual((first['consumed_attempts'], second['consumed_attempts']), (1, 2))
        self.assertEqual(self.calls, [(self.study/x['request_file']).read_bytes()
                                     for x in self.protocol['request_order'][:2]])

    def test_failed_attempt_consumed_and_not_automatically_retried(self):
        calls = []
        def fail(body):
            calls.append(body)
            raise RuntimeError('transport fixture failure')
        with redirect_stdout(io.StringIO()): result = runner.execute(self.study, self.approval, fail)
        self.assertEqual(len(calls), 1)
        self.assertEqual(result['consumed_attempts'], 1)
        with self.assertRaises(ValueError): self.execute(max_new=1)
        self.assertFalse(self.calls)
        failed = self.protocol['request_order'][0]['request_id']
        result = self.execute(max_new=1, acknowledge_failures=[failed])
        self.assertEqual(result['consumed_attempts'], 2)
        self.assertEqual(len(self.calls), 1)

    def test_twenty_started_markers_exhaust_cap_even_without_responses(self):
        attempts = self.study/'attempts'; attempts.mkdir()
        for x in self.protocol['request_order']:
            runner.write_new(attempts/(x['request_id']+'.json'), dict(
                request_id=x['request_id'], request_sha256=x['request_sha256'],
                counts_toward_authorized_cap=True))
        result = self.execute()
        self.assertEqual(result['new_attempts'], 0)
        self.assertEqual(result['remaining_attempts'], 0)
        self.assertFalse(self.calls)

    def test_existing_lock_prevents_send_and_is_not_removed(self):
        lock = self.study/'execution.lock'; lock.write_text('another test worker', encoding='utf8')
        with self.assertRaises(FileExistsError): self.execute(max_new=1)
        self.assertFalse(self.calls)
        self.assertTrue(lock.exists())


if __name__ == '__main__':
    unittest.main()
